"""Check A2 examples without requiring an installed resolver or runtime."""

import json
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples/v1"
SCHEMAS = ROOT / "schemas/v1"


def schema_path(path):
    return SCHEMAS / {"roles": "role.json", "skills": "skill.json"}.get(
        path.parts[0], path.with_suffix(".json")
    )


class ExampleTests(unittest.TestCase):
    def test_valid_examples(self):
        covered = set()
        for layer in ("defaults", "minimal", "storefront"):
            root = EXAMPLES / layer
            for file in root.rglob("*.toml"):
                with self.subTest(file=file):
                    data = tomllib.loads(file.read_text())
                    schema = schema_path(file.relative_to(root))
                    covered.add(schema)
                    self.assertTrue(set(json.loads(schema.read_text())["required"]) <= data.keys())
                    if file.name == "config.toml":
                        self.assertEqual(data["schema_version"], 1)
                    elif file.name == "skill.toml":
                        self.assertEqual(data["name"], file.parent.name)
                        self.assertTrue(file.with_name("instructions.md").read_text().strip())
                    elif file.parent.name == "roles":
                        self.assertEqual(data["name"], file.stem)
        self.assertEqual(covered, set(SCHEMAS.rglob("*.json")))

    def test_diagnostic_examples(self):
        cases = tomllib.loads((EXAMPLES / "invalid.toml").read_text())["case"]
        self.assertEqual({c["phase"] for c in cases}, {"parse", "toml-type", "schema", "resolve"})
        for case in cases:
            with self.subTest(path=case["path"], field=case["field"]):
                for key in ("code", "message", "field"):
                    self.assertTrue(case[key].strip())
                if case["phase"] == "parse":
                    with self.assertRaises(tomllib.TOMLDecodeError):
                        tomllib.loads(case["source"])
                elif "source" in case:
                    tomllib.loads(case["source"])
                else:
                    self.assertTrue((EXAMPLES / "storefront" / case["path"]).is_file())
