import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class CommandTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name)
        self.toolkit = self.project / ".orchestrator"
        for folder in ("src", "scripts", "defaults", "schemas"):
            shutil.copytree(ROOT / folder, self.toolkit / folder,
                            ignore=shutil.ignore_patterns("__pycache__"))
        self.config = self.project / ".orchestrator-local/config.toml"
        self.config.parent.mkdir()
        self.config.write_text("schema_version = 1")

    def invoke(self, *args, status=0, external=False):
        script = (ROOT if external else self.toolkit) / "scripts/validate.py"
        result = subprocess.run(
            [sys.executable, "-I", str(script), *args], capture_output=True,
            cwd=self.project.parent if external else self.project, text=True,
        )
        self.assertEqual(result.returncode, status, result.stderr + result.stdout)
        return result

    def snapshot(self):
        return {p.relative_to(self.project): (p.stat().st_mtime_ns, p.read_bytes())
                for p in self.project.rglob("*") if p.is_file()}

    def test_read_only_and_deterministic(self):
        before = self.snapshot()
        self.assertIn("Configuration valid", self.invoke().stdout)
        first = self.invoke("--json", "--verbose")
        second = self.invoke("--json", "--verbose", "--project", str(self.project), external=True)
        self.assertEqual(first.stdout, second.stdout)
        self.assertEqual(first.stderr, "")
        data = json.loads(first.stdout)
        self.assertEqual(data["counts"], {"integrations": 0, "roles": 1, "skills": 1})
        self.assertEqual(data["sources"]["roles.reviewer"][0]["path"], "roles/reviewer.toml")
        self.assertEqual(self.snapshot(), before)

    def test_redaction(self):
        secret = "private-test-marker"
        for text in (f'[project]\nname="{secret}"', f'[github]\ntoken="{secret}"',
                     f'[github]\ndraft="{secret}"', f'bad = {secret}'):
            with self.subTest(text=text):
                self.config.write_text("schema_version=1\n" + text)
                status = 0 if text.startswith("[project]") else 1
                before = self.snapshot()
                result = self.invoke("--verbose", "--json", status=status)
                self.assertNotIn(secret, result.stdout + result.stderr)
                self.assertEqual(json.loads(result.stdout)["valid"], not status)
                self.assertEqual(self.snapshot(), before)

    def test_invalid_input_and_usage(self):
        self.config.unlink()
        result = self.invoke(status=1)
        self.assertIn("project/config.toml $ [missing]", result.stderr)
        self.assertEqual(result.stdout, "")
        self.invoke("--project", status=2)

    def test_missing_schema(self):
        (self.toolkit / "schemas/v1/role.json").unlink()
        result = self.invoke("--json", status=3)
        self.assertEqual(json.loads(result.stdout)["errors"][0]["code"], "operation")

    def test_incompatible_schemas_are_operational_errors(self):
        self.config.write_text("schema_version=1\n[github]")
        schema = self.toolkit / "schemas/v1/config.json"
        missing_default = json.loads(schema.read_text())
        del missing_default["properties"]["github"]["properties"]["draft"]["default"]
        missing_ref = json.loads(schema.read_text())
        del missing_ref["$defs"]
        external_ref = json.loads(schema.read_text())
        external_ref["properties"]["project"]["properties"]["name"]["$ref"] = "https://example.invalid/schema"
        cases = ({}, False, {"type": "bad"}, missing_default, missing_ref, external_ref)
        for index, value in enumerate(cases):
            with self.subTest(index=index):
                schema.write_text(json.dumps(value))
                result = self.invoke("--json", status=3)
                self.assertEqual(result.stderr, "")
                report = json.loads(result.stdout)
                self.assertFalse(report["valid"])
                self.assertEqual(report["errors"][0]["code"], "operation")
                self.assertIn("config.json", report["errors"][0]["path"])
