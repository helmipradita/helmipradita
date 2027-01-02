"""Run from the repository root. Use --offline to rebuild the saved snapshot."""

import argparse
import json
import re
from collections import Counter, defaultdict
from html import escape
from pathlib import Path
from xml.etree import ElementTree as ET

import github_api
import tracker_badges
import render

DATA = Path("data/contributions.json")
WALL = Path("assets/contributions/wall.svg")


def replace(text, name, body):
    start, end = [f"<!-- {name}:{tag} -->" for tag in ("START", "END")]
    if (
        text.count(start) != 1
        or text.count(end) != 1
        or text.index(start) >= text.index(end)
    ):
        raise ValueError(f"Invalid markers for {name}")
    return (
        text.split(start)[0] + start + "\n\n" + body + "\n\n" + end + text.split(end)[1]
    )


def safe_title(title):
    # Keep untrusted PR titles literal, including HTML, tables and Markdown links.
    return "".join(
        c if c.isalnum() or c in " .,:/-" else f"&#{ord(c)};"
        for c in " ".join(title.split())
    )


def archive(grouped, recognition):
    lines = [
        "# Open source contributions",
        "",
        "[Back to profile](README.md)",
        "",
        f"![{sum(map(len, grouped.values()))} merged PRs across {len(grouped)} repositories](assets/contributions/overview.svg)",
        "",
        "Selected public repositories outside my account. Merge dates are in UTC.",
    ]
    categories = json.loads(Path("config/categories.json").read_text())
    sections = {name: [] for name in [*categories, "Other projects"]}
    for repo in sorted(grouped, key=str.lower):
        owner = repo.split("/")[0]
        section = next(
            (name for name, owners in categories.items() if owner in owners),
            "Other projects",
        )
        sections[section].append(repo)
    for name, repos in sections.items():
        if not repos:
            continue
        lines.extend(["", f"## {name}"])
        for repo in repos:
            rows = grouped[repo]
            lines.extend(
                ["", f"### [{repo}](https://github.com/{repo}) · {len(rows)}", ""]
            )
            for item in recognition.get(repo, []):
                lines.extend([f"[{item['name']}]({item['source']})", ""])
            lines.extend(["| Merged | Pull request |", "| --- | --- |"])
            for num, day, title in rows:
                lines.append(
                    f"| {day} | [#{num}](https://github.com/{repo}/pull/{num}) {safe_title(title)} |"
                )
    return "\n".join(lines) + "\n"


def build(data, images, year):
    config = json.loads(Path("config/badges.json").read_text())
    icons = json.loads(Path("config/icons.json").read_text())
    featured = config["organizations"]
    brands = config["brands"]
    recognition = json.loads(Path("config/recognition.json").read_text())
    rows = data["prs"]
    grouped = defaultdict(list)
    owners = Counter()
    for repo, num, day, title in rows:
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo):
            raise ValueError(repo)
        grouped[repo].append((num, day, title))
        owners[repo.split("/")[0]] += 1
    orgs = {owner for owner in owners if data["owners"][owner] == "Organization"}
    current = sum(day.startswith(str(year)) for _, _, day, _ in rows)
    summary = f"{len(rows)} merged PRs across {len(grouped)} external repositories"
    files = {
        DATA: json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        WALL: render.wall(
            sorted(owners, key=lambda k: (-owners[k], k.lower())), images
        ),
        Path("CONTRIBUTIONS.md"): archive(grouped, recognition),
        Path("assets/contributions/overview.svg"): render.metrics(
            [
                ("Merged PRs", len(rows)),
                ("Repositories", len(grouped)),
                ("Organizations", len(orgs)),
                (f"Merged in {year}", current),
            ],
            805,
            summary,
        ),
    }
    readme = replace(
        Path("README.md").read_text(),
        "SUMMARY",
        f"**{len(rows)} merged pull requests** across **{len(grouped)} public repositories** "
        f"owned by {len(orgs)} organizations and {len(owners) - len(orgs)} individual accounts.",
    )
    stack = ["| Category | Stack |", "| :--- | :--- |"]
    for category, names in config["stack"].items():
        labels = []
        for name in names:
            slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
            path = Path(f"assets/stack/{slug}.svg")
            files[path] = render.badge(name, brands[name], icons)
            labels.append(f"![{name}]({path})")
        stack.append(f"| **{category}** | {' '.join(labels)} |")
    readme = replace(readme, "STACK", "\n".join(stack))

    badges = []
    for owner in sorted(featured, key=lambda key: -owners[key]):
        if owner not in orgs:
            continue
        name = featured[owner]
        count = owners[owner]
        path = Path(f"assets/badges/{owner}.svg")
        files[path] = render.badge(name, brands[name], icons, count)
        query = (
            f"org%3A{owner}+author%3A{github_api.USER}+is%3Apr+is%3Amerged+is%3Apublic"
        )
        badges.append(
            f'<a href="https://github.com/search?q={query}&amp;type=pullrequests">'
            f'<img src="{path}" alt="{escape(name)} · {count}"></a>'
        )
    body = [
        "<p>" + " ".join(badges) + "</p>" if badges else "",
        "**[Browse the contribution archive →](CONTRIBUTIONS.md)**",
        (
            f"<details>\n<summary>Project owners · {len(owners)} accounts</summary>\n\n"
            "[![Project owners](assets/contributions/wall.svg)](CONTRIBUTIONS.md)\n\n</details>"
        ),
    ]
    readme = replace(readme, "CONTRIBUTIONS", "\n\n".join(body))
    awards = {"RECOGNITION": [], "HISTORY": []}
    for items in recognition.values():
        for item in items:
            section = "HISTORY" if item.get("historical") else "RECOGNITION"
            awards[section].append(
                f"[![{item['name']}]({item['image']})]({item['source']})"
            )
    for section, links in awards.items():
        readme = replace(readme, section, "\n".join(links))
    if "tracker" in data:
        readme = tracker_badges.render(readme, (len(rows), *data["tracker"]))
    files[Path("README.md")] = readme
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    data = json.loads(DATA.read_text()) if DATA.exists() else {}
    images = render.cached(WALL)
    if not args.offline:
        merged, other = tracker_badges.snapshot()
        data = github_api.fetch(data, images, merged)
        data["tracker"] = other
    files = build(data, images, data["year"])
    for path, content in files.items():
        if path.suffix == ".svg":
            ET.fromstring(content)
    for path, content in files.items():
        if not path.exists() or path.read_text() != content:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)


if __name__ == "__main__":
    main()
