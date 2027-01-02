import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, "scripts")
import tracker_badges as badges


class TrackerTests(unittest.TestCase):
    def test_refresh_keeps_profile_compact(self):
        from pathlib import Path
        import json
        import render
        import update_profile as profile

        data = json.loads(profile.DATA.read_text())
        data["tracker"] = [53, 67]
        text = profile.build(data, render.cached(profile.WALL), data["year"])[Path("README.md")]
        for marker in ("## Open source", "<!-- SUMMARY:", "oss-tracker:", "![Tracked "):
            self.assertNotIn(marker, text)
        self.assertIn("Browse the contribution archive", text)
        self.assertIn("Project owners", text)

    @patch("tracker_badges.api")
    def test_filters_and_incomplete_results(self, api):
        items = [dict(id=i, number=i + 1, user={"login": badges.USER}, title=title,
                      repository_url="https://api.github.com/repos/example/repo",
                      state="closed", pull_request={"merged_at": "2026-01-01"})
                 for i, title in enumerate(["fix", "Badge sync"])]
        api.return_value = dict(total_count=2, items=items, incomplete_results=False)
        self.assertEqual(badges.snapshot(), ([["example/repo", 1, "2026-01-01", "fix"]], (0, 0)))
        api.return_value["incomplete_results"] = True
        with self.assertRaises(ValueError):
            badges.snapshot()
