from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class MaintainerPolicyTests(unittest.TestCase):
    def test_required_maintainer_files_exist_and_templates_removed(self) -> None:
        for rel in (
            "LICENSE",
            "MAINTAINERS.md",
            "MAINTAINERS.zh-CN.md",
            "CITATION.cff",
            "SECURITY.md",
            "README.md",
            "pyproject.toml",
        ):
            self.assertTrue((ROOT / rel).is_file(), f"Missing {rel}")

        for removed in (
            "CONTRIBUTING.md",
            "CONTRIBUTING.zh-CN.md",
            ".github/ISSUE_TEMPLATE",
            ".github/pull_request_template.md",
        ):
            self.assertFalse((ROOT / removed).exists(), f"Unexpected file still present: {removed}")

    def test_license_and_sole_maintainer_metadata(self) -> None:
        license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
        self.assertIn("MIT License", license_text)
        self.assertIn("Copyright (c) 2026 Abdullah Formuli", license_text)

        maintainers = (ROOT / "MAINTAINERS.md").read_text(encoding="utf-8")
        self.assertIn("Maintained solely by Abdullah Formuli. No external contributions accepted.", maintainers)
        self.assertIn("authrainmedia@gmail.com", maintainers)

        citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
        self.assertIn("https://github.com/authrain-cloud-abdullahformuli/gpt-6-astra-skill", citation)

        pyproject_text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
        self.assertRegex(
            pyproject_text,
            r'authors\s*=\s*\[\s*\{\s*name\s*=\s*"Abdullah Formuli",\s*email\s*=\s*"authrainmedia@gmail\.com"\s*\}\s*\]',
        )
        self.assertIn(
            'Repository = "https://github.com/authrain-cloud-abdullahformuli/gpt-6-astra-skill"',
            pyproject_text,
        )

        for rel in (
            "plugins/requirement-ledger/.codex-plugin/plugin.json",
            "plugins/gpt6-astra-skill-optimizer/.codex-plugin/plugin.json",
        ):
            manifest = json.loads((ROOT / rel).read_text(encoding="utf-8"))
            self.assertEqual(manifest["author"]["name"], "Abdullah Formuli")
            self.assertEqual(manifest["interface"]["developerName"], "Abdullah Formuli")

    def test_no_upstream_adand91_or_contributor_templates(self) -> None:
        forbidden = (
            "adand-91",
            "astra skill optimizer contributors",
            "requirement ledger contributors",
            "contributing.md",
        )
        self_path = Path(__file__).resolve()
        for path in ROOT.rglob("*"):
            if not path.is_file() or path.resolve() == self_path:
                continue
            if any(part in {".git", "__pycache__", ".venv", "dist", "build"} for part in path.parts):
                continue
            try:
                content = path.read_text(encoding="utf-8").lower()
            except UnicodeDecodeError:
                continue
            for needle in forbidden:
                self.assertNotIn(needle, content, f"Forbidden string {needle!r} found in {path}")


if __name__ == "__main__":
    unittest.main()
