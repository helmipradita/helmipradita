import json
import re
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
    def test_stack_and_organization_labels_match(self):
        config = json.loads(Path("config/badges.json").read_text())
        stack = {
            name: ET.parse(path).getroot()
            for name, path in re.findall(
                r"!\[([^\]]+)\]\((assets/stack/[^)]+)\)", Path("README.md").read_text()
            )
        }
        self.assertEqual(
            set(stack), {name for row in config["stack"].values() for name in row}
        )
        for owner, name in config["organizations"].items():
            path = Path(f"assets/badges/{owner}.svg")
            if name not in stack or not path.exists():
                continue
            with self.subTest(name=name):
                org = ET.parse(path).getroot()
                label = stack[name]
                self.assertEqual(
                    ET.tostring(org.find("{*}g")), ET.tostring(label.find("{*}g"))
                )
                self.assertEqual(org.find("{*}rect").get("x"), label.get("width"))
                for attr in ("height", "font-size", "font-family", "fill"):
                    self.assertEqual(org.get(attr), label.get(attr))

    def test_saved_snapshot(self):
        data = json.loads(profile.DATA.read_text())
        rows = data["prs"]
        self.assertEqual(len(rows), len({(r, n) for r, n, *_ in rows}))
        self.assertFalse(any(r.lower().startswith("helmipradita/") for r, *_ in rows))
        hidden = {
            r.lower() for r in json.loads(Path("config/excluded.json").read_text())
        }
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

    def test_organization_badges_aggregate_repositories(self):
        data = {
            "owners": {
                "nestjs": "Organization",
                "gofiber": "Organization",
                "person": "User",
            },
            "prs": [
                ["nestjs/cli", 1, "2026-01-01", "First"],
                ["nestjs/docs", 1, "2026-01-02", "Second"],
                ["gofiber/fiber", 1, "2026-01-03", "Third"],
                ["person/cli", 1, "2026-01-04", "Fourth"],
            ],
        }
        images = dict.fromkeys(data["owners"], "data:image/png;base64,AA==")
        files = profile.build(data, images, 2026)
        readme = files[Path("README.md")]
        self.assertIn(
            "**4 merged pull requests** across **4 public repositories**", readme
        )
        self.assertIn("org%3Anestjs+author%3Ahelmipradita", readme)
        section = readme.split("<!-- CONTRIBUTIONS:START -->")[1].split(
            "<!-- CONTRIBUTIONS:END -->"
        )[0]
        self.assertNotIn("<pre>", section)
        badges = section.split("<p>")[1].split("</p>")[0]
        self.assertEqual(badges.count("<a href="), 2)
        self.assertIn("</a> <a ", badges)
        self.assertEqual(badges.count('src="assets/badges/'), 2)
        self.assertIn("NestJS · 2 PRs", files[Path("assets/badges/nestjs.svg")])
        self.assertIn("GoFiber · 1 PR<", files[Path("assets/badges/gofiber.svg")])
        self.assertNotIn("person.svg", readme)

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
