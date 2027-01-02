"""Refresh the tracked PR badge using the tracker's public search filters."""
import re
from pathlib import Path
from github_api import USER, api

BASE = "https://oss-tracker-profile-readme.helmipraditaa.workers.dev/v1/"


def counts():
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
            totals[state] += 1
        if len(seen) == total:
            return totals["merged"], totals["open"], totals["closed"]
        page += 1


def render(text, values):
    merged, opened, closed = values
    start, end = "<!-- oss-tracker:start -->", "<!-- oss-tracker:end -->"
    anchor = "<!-- SUMMARY:END -->"
    if text.count(anchor) != 1:
        raise ValueError("Missing summary")
    if start not in text and end not in text:
        text = text.replace(anchor, f"{anchor}\n\n{start}\n{end}")
    if (text.count(start) != 1 or text.count(end) != 1
            or not text.index(anchor) < text.index(start) < text.index(end)):
        raise ValueError("Unexpected badge markers")
    alt = f"Tracked {sum(values)}, merged {merged}, open {opened}, closed {closed}"
    url = f"{BASE}{merged}-{opened}-{closed}.svg"
    return text.split(start)[0] + f"{start}\n\n![{alt}]({url})\n\n{end}" + text.split(end)[1]


if __name__ == "__main__":
    path = Path("README.md")
    path.write_text(render(path.read_text(), counts()))
