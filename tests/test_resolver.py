import shutil
import tempfile
import tomllib
import unittest
from dataclasses import FrozenInstanceError
from pathlib import Path
from unittest.mock import patch

from agents_orchestrator.config import Diagnostic, InvalidConfig, resolve

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples/v1"


class ResolverTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name)
        self.toolkit = self.project / ".orchestrator"
        self.defaults = self.toolkit / "defaults"
        self.local = self.project / ".orchestrator-local"
        shutil.copytree(ROOT / "schemas", self.toolkit / "schemas")
        shutil.copytree(EXAMPLES / "defaults", self.defaults)
        shutil.copytree(EXAMPLES / "storefront", self.local)
        self.config = self.local / "config.toml"

    def resolve(self):
        return resolve(self.project, toolkit=self.toolkit)

    def errors(self):
        with self.assertRaises(InvalidConfig) as ctx:
            self.resolve()
        return ctx.exception.errors

    def test_diagnostic_contract(self):
        for case in tomllib.loads((EXAMPLES / "invalid.toml").read_text())["case"]:
            with self.subTest(path=case["path"], field=case["field"]):
                path = self.local / case["path"]
                original = path.read_bytes() if path.exists() else None
                try:
                    if "source" in case:
                        path.write_text(case["source"])
                    else:
                        path.unlink()
                    expected = Diagnostic("project", case["path"], case["field"],
                                          case["code"], case["message"])
                    self.assertIn(expected, self.errors())
                finally:
                    if original is None:
                        path.unlink()
                    else:
                        path.write_bytes(original)

    def test_minimal_then_append(self):
        shutil.rmtree(self.local)
        shutil.copytree(EXAMPLES / "minimal", self.local)
        base = self.resolve()
        self.assertFalse(base.integrations)
        self.assertEqual(base.runtimes["codex"]["reviewer"].reasoning_effort, "medium")
        reviewer = base.roles["reviewer"]
        self.config.write_text('schema_version=1\n[role_instructions.reviewer]\nappend="\\nExtra  "')
        result = self.resolve()
        self.assertEqual(result, self.resolve())
        self.assertEqual(result.roles["reviewer"].instructions, reviewer.instructions + "\n\nExtra  ")
        self.assertEqual(result.roles["reviewer"].skills, reviewer.skills)
        self.assertEqual(result.roles["reviewer"].permissions, reviewer.permissions)
        self.assertEqual(result.sources["roles.reviewer"][0].layer, "defaults")
        self.assertEqual(result.sources["roles.reviewer.instructions"][0].action, "append")

    def test_storefront_replacement_and_addition(self):
        result = self.resolve()
        self.assertEqual(result.project, "storefront")
        self.assertEqual(set(result.roles), {"reviewer", "pricing-specialist"})
        self.assertEqual(result.roles["pricing-specialist"].skills, ("boundary-check",))
        role = result.roles["reviewer"]
        self.assertEqual(role.skills, ("review", "boundary-check"))
        self.assertTrue(role.instructions.startswith("Review the diff"))
        self.assertNotIn("Identify reproducible", role.instructions)
        self.assertEqual(role.instructions.count("one cent below"), 1)
        self.assertEqual([s.action for s in result.sources["roles.reviewer"]], ["define", "replace"])
        self.assertEqual(result.runtimes["codex"]["reviewer"].reasoning_effort, "high")
        self.assertEqual(result.integrations["linear"].team, "ENG")
        with self.assertRaises(FrozenInstanceError):
            role.permissions.write = True
        with self.assertRaises(TypeError):
            result.roles["reviewer"] = role
        with self.assertRaises(TypeError):
            result.runtimes["codex"]["reviewer"] = None

    def test_independent_replacements(self):
        runtime = self.local / "runtimes/codex.toml"
        runtime.write_text('[roles.reviewer]\nmodel="example"')
        self.assertIsNone(self.resolve().runtimes["codex"]["reviewer"].reasoning_effort)
        runtime.unlink()
        self.assertEqual(self.resolve().runtimes["codex"]["reviewer"].reasoning_effort, "medium")
        skill = self.local / "skills/review"
        skill.mkdir()
        (skill / "skill.toml").write_text('name="review"\ndescription="New"')
        self.assertEqual(self.errors()[0].code, "missing")
        (skill / "instructions.md").write_text("Local only")
        self.assertEqual(self.resolve().skills["review"].instructions, "Local only")

    def test_integration_defaults_offline(self):
        self.config.write_text("schema_version=1\n[github]")
        with patch("socket.socket", side_effect=AssertionError("network access")):
            config = self.resolve()
        self.assertEqual(set(config.integrations), {"github"})
        self.assertTrue(config.integrations["github"].draft)
        self.assertEqual(config.integrations["github"].pr_base, "dev")

    def test_collect_independent_failures(self):
        self.config.unlink()
        (self.local / "roles/reviewer.toml").write_bytes(b"\xff")
        (self.defaults / "skills/review/instructions.md").write_text(" ")
        errors = self.errors()
        self.assertEqual({e.code for e in errors}, {"missing", "encoding", "blank"})
        self.assertEqual(errors, self.errors())

    def test_unrelated_reference_survives_invalid_definition(self):
        (self.local / "roles/pricing-specialist.toml").write_text("bad =")
        self.config.write_text('schema_version=1\n[role_instructions.ghost]\nappend="Extra"')
        errors = self.errors()
        self.assertEqual([(e.code, e.field) for e in errors],
                         [("reference", "role_instructions.ghost"), ("syntax", "$")])

    def test_external_file_and_directory(self):
        role = self.local / "roles/reviewer.toml"
        role.unlink()
        role.symlink_to(self.defaults / "roles/reviewer.toml")
        shutil.rmtree(self.local / "skills")
        (self.local / "skills").symlink_to(self.defaults / "skills")
        self.assertEqual([e.code for e in self.errors()], ["path", "path"])

    def test_only_project_supplies_config(self):
        (self.defaults / "config.toml").write_text("schema_version=1")
        self.assertEqual(self.errors()[0].code, "unexpected")

    def test_duplicate_toml_key_and_unknown_runtime(self):
        self.config.write_text("schema_version=1\nschema_version=1")
        (self.local / "runtimes/other.toml").write_text("")
        self.assertEqual([e.code for e in self.errors()], ["syntax", "unknown"])

    def test_missing_defaults(self):
        shutil.rmtree(self.defaults)
        self.assertEqual(self.errors()[0].layer, "defaults")

    def test_coordinator_and_custom_writer(self):
        role = self.local / "roles/pricing-specialist.toml"
        role.write_text(role.read_text().replace("write = false", "write = true"))
        coordinator = self.local / "roles/coordinator.toml"
        coordinator.write_text(role.read_text().replace("pricing-specialist", "coordinator")
                               .replace("delegate = false", "delegate = true"))
        self.assertEqual(self.errors()[0].field, "permissions.write")
        coordinator.write_text(coordinator.read_text().replace("write = true", "write = false"))
        self.assertTrue(self.resolve().roles["coordinator"].permissions.delegate)

    def test_dangling_optional_directories(self):
        for folder in ("roles", "skills", "runtimes"):
            path = self.local / folder
            path.rename(self.local / f"saved-{folder}")
            path.symlink_to(f"missing-{folder}", target_is_directory=True)
        self.assertEqual([(e.path, e.code) for e in self.errors()],
                         [(folder, "path") for folder in ("roles", "runtimes", "skills")])

    def test_skill_discovery_ignores_files_but_checks_directories(self):
        skills = self.local / "skills"
        (skills / "README.md").write_text("Documentation")
        original = skills / "boundary-check"
        original.rename(self.local / "linked")
        original.symlink_to("../linked", target_is_directory=True)
        self.assertIn("boundary-check", self.resolve().skills)
        (skills / "unfinished").mkdir()
        self.assertEqual({e.path for e in self.errors()}, {
            "skills/unfinished/skill.toml", "skills/unfinished/instructions.md",
        })

    def test_skill_links_must_resolve_inside_layer(self):
        skills = self.local / "skills"
        (skills / "broken").symlink_to("gone", target_is_directory=True)
        (skills / "outside").symlink_to(self.defaults / "skills/review", target_is_directory=True)
        self.assertEqual([(e.path, e.code) for e in self.errors()],
                         [("skills/broken", "path"), ("skills/outside", "path")])

    def test_independent_config_and_runtime_diagnostics(self):
        self.config.write_text(
            'schema_version=1\n[github]\ndraft="true"\n'
            '[role_instructions.ghost]\nappend="Extra"\n'
            '[role_instructions.invalid]\nappend=42'
        )
        (self.local / "runtimes/codex.toml").write_text(
            '[roles.reviewer]\nmodle="example"\n[roles.other]\nmodel="example"'
        )
        self.assertEqual({(e.field, e.code) for e in self.errors()}, {
            ("github.draft", "type"), ("role_instructions.ghost", "reference"),
            ("role_instructions.invalid.append", "type"),
            ("roles.reviewer.modle", "unknown"), ("roles.other", "reference"),
        })

    def test_independent_role_diagnostics(self):
        path = self.local / "roles/reviewer.toml"
        path.write_text('name="reviewer"\ndescription=1\ninstructions="Read"\n'
                        'skills=["missing"]\n[permissions]\nwrite=true\ndelegate=false')
        self.assertEqual({(e.field, e.code) for e in self.errors()}, {
            ("description", "type"), ("permissions.write", "permission"),
            ("skills[0]", "reference"),
        })
