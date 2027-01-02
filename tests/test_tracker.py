import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, "scripts")
import tracker_badges as badges


class TrackerTests(unittest.TestCase):
    def test_isolated_and_repeatable(self):
        original = "## Open source\n<!-- SUMMARY:END -->\n\n### Selected contributions"
        rendered = badges.render(original, (140, 53, 67))
        self.assertIn("Tracked 260", rendered)
        self.assertIn("/140-53-67.svg", rendered)
        self.assertTrue(rendered.endswith("### Selected contributions"))
        self.assertEqual(rendered, badges.render(rendered, (140, 53, 67)))
        with self.assertRaises(ValueError):
            badges.render(rendered + "<!-- oss-tracker:end -->", (1, 2, 3))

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
