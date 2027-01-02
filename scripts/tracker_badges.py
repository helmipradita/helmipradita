"""Collect public PRs for the contribution archive and website."""
import re
from github_api import USER, api


def snapshot():
    rows = []
    seen = set()
    totals = {"merged": 0, "open": 0, "closed": 0}
    total = None
    page = 1
    while True:
        result = api("search/issues", q=f"is:pr is:public author:{USER} -user:{USER}",
                     sort="created", order="asc", per_page=100, page=page)
        if total is None:
            total = result["total_count"]
        if (result["incomplete_results"] or not 0 < total <= 1000
                or result["total_count"] != total
                or len(result["items"]) != min(100, total - len(seen))):
            raise ValueError("Incomplete tracker search")
        for item in result["items"]:
            if item["id"] in seen or item["user"]["login"].lower() != USER:
                raise ValueError("Duplicate or unexpected author")
            seen.add(item["id"])
            owner = item["repository_url"].split("/repos/")[1].split("/")[0]
            if owner.lower() in {USER, "kokonior", "easymanik"} or re.search(
                "badge sync|badge bump|py test", item["title"], re.I
            ):
                continue
            state = "merged" if item["pull_request"]["merged_at"] else item["state"]
            if state == "merged":
                repo = item["repository_url"].split("/repos/")[1]
                day = item["pull_request"]["merged_at"][:10]
                rows.append([repo, item["number"], day, item["title"]])
            totals[state] += 1
        if len(seen) == total:
            return rows, (totals["open"], totals["closed"])
        page += 1
