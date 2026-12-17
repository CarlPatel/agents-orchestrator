import re
import tomllib
import unittest
from pathlib import Path

import agents_orchestrator

ROOT = Path(__file__).resolve().parents[1]


class FoundationTests(unittest.TestCase):
    def test_source_package(self):
        metadata = tomllib.loads((ROOT / "pyproject.toml").read_text())
        package = metadata["project"]["name"].replace("-", "_")
        self.assertEqual(Path(agents_orchestrator.__file__).resolve(),
                         ROOT / "src" / package / "__init__.py")

    def test_document_links(self):
        for page in [ROOT / "README.md", *(ROOT / "docs").glob("*.md")]:
            for target in re.findall(r"\]\(([^)]+)\)", page.read_text()):
                if "://" not in target:
                    with self.subTest(page=page.name, target=target):
                        self.assertTrue((page.parent / target.split("#")[0]).exists())

    def test_unique_backlog_ids(self):
        rows = (ROOT / "docs/backlog.md").read_text().split("## Tracking routine")[0]
        ids = re.findall(r"^\| ([A-Z]+\d+) \|", rows, re.MULTILINE)
        self.assertIn("M1", ids)
        self.assertEqual(len(ids), len(set(ids)))
