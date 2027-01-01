import json
import sys
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree as ET

sys.path.insert(0, "scripts")
import github_api
import render
import update_profile as profile


class ProfileTests(unittest.TestCase):
    def test_saved_snapshot(self):
        data = json.loads(profile.DATA.read_text())
        rows = data["prs"]
        self.assertEqual(len(rows), len({(r, n) for r, n, *_ in rows}))
        self.assertFalse(any(r.lower().startswith("helmipradita/") for r, *_ in rows))
        hidden = {r.lower() for r in json.loads(Path("config/excluded.json").read_text())}
        self.assertFalse(any(r.lower() in hidden for r, *_ in rows))
        images = render.cached(profile.WALL)
        self.assertEqual(set(images), set(data["owners"]))
        files = profile.build(data, images, data["year"])
        for path, content in files.items():
            self.assertEqual(path.read_text(), content, str(path))
            if path.suffix == ".svg":
                ET.fromstring(content)
        for r, n, *_ in rows:
            self.assertIn(
                f"https://github.com/{r}/pull/{n})", files[Path("CONTRIBUTIONS.md")]
            )

    @patch("github_api.collect")
    @patch("github_api.Path.read_text", return_value='["archived/repo"]')
    def test_exclusion_does_not_mask_unexpected_losses(self, _config, collect):
        keep = ["sample/project", 1, "2026-12-10", "Fix"]
        skip = ["ARCHIVED/REPO", 2, "2026-12-11", "Skip"]
        before = {"prs": [keep, skip], "owners": {"sample": "User"}}
        collect.return_value = [keep, skip]
        result = github_api.fetch(before, {"sample": "cached"})
        self.assertEqual(result["prs"], [keep])
        self.assertEqual(result["owners"], {"sample": "User"})

        before["prs"].append(["sample/project", 3, "2026-12-12", "Missing"])
        with self.assertRaisesRegex(ValueError, "Unexpected drop"):
            github_api.fetch(before, {"sample": "cached"})

    def test_markers(self):
        source = "abc<!-- A:START -->old<!-- A:END -->xyz"
        self.assertEqual(
            profile.replace(source, "A", "new"), source.replace("old", "\n\nnew\n\n")
        )
        with self.assertRaises(ValueError):
            profile.replace(source + source, "A", "bad")

    def test_untrusted_titles(self):
        escaped = profile.safe_title("<img> | [click](url)\n<!-- END -->")
        for char in "<|[\n":
            self.assertNotIn(char, escaped)

    @patch("github_api.api", return_value={"incomplete_results": True})
    def test_partial_search(self, api):
        with self.assertRaises(ValueError):
            github_api.collect()

    @patch("github_api.collect", return_value=[])
    def test_empty_snapshot(self, collect):
        with self.assertRaises(ValueError):
            github_api.fetch({}, {})

    @patch("github_api.api")
    def test_split_search(self, api):
        api.side_effect = [
            {"total_count": n, "incomplete_results": False} for n in (1001, 0, 0)
        ]
        self.assertEqual(github_api.collect(date(2026, 1, 1), date(2026, 1, 2)), [])
        self.assertEqual(api.call_count, 3)
