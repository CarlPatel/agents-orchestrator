"""Optional A2 structural checks. Run with jsonschema 4.18+ installed."""

import json
import tomllib
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from test_schema_examples import EXAMPLES, SCHEMAS, schema_path


class SchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.validators = {}
        for file in SCHEMAS.rglob("*.json"):
            schema = json.loads(file.read_text())
            Draft202012Validator.check_schema(schema)
            cls.validators[file] = Draft202012Validator(schema)

    def test_valid_layers(self):
        for layer in ("defaults", "minimal", "storefront"):
            root = EXAMPLES / layer
            for file in root.rglob("*.toml"):
                with self.subTest(file=file):
                    validator = self.validators[schema_path(file.relative_to(root))]
                    validator.validate(tomllib.loads(file.read_text()))

    def test_invalid_layers(self):
        for case in tomllib.loads((EXAMPLES / "invalid.toml").read_text())["case"]:
            if case["phase"] == "parse" or "source" not in case:
                continue
            with self.subTest(path=case["path"], field=case["field"]):
                data = tomllib.loads(case["source"])
                if case["phase"] == "toml-type":
                    self.assertIsNot(type(data["schema_version"]), int)
                    continue
                validator = self.validators[schema_path(Path(case["path"]))]
                errors = list(validator.iter_errors(data))
                if case["phase"] == "resolve":
                    self.assertFalse(errors, errors)
                    continue
                keyword = {
                    "type": "type",
                    "required": "required",
                    "version": "const",
                    "unknown": "additionalProperties",
                    "duplicate": "uniqueItems",
                }[case["code"]]
                path = case["field"].split(".")
                if keyword in ("required", "additionalProperties"):
                    target = path.pop()
                    parent = data
                    for key in path:
                        parent = parent[key]
                    self.assertEqual(target in parent, keyword == "additionalProperties")
                self.assertIn(
                    (keyword, path), [(e.validator, list(e.path)) for e in errors]
                )


if __name__ == "__main__":
    unittest.main()
