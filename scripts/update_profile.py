"""Run from the repository root. Use --offline to rebuild the saved snapshot."""

import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from xml.etree import ElementTree as ET

import github_api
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
        f"{sum(map(len, grouped.values()))} public pull requests merged across {len(grouped)} external repositories. Dates are UTC.",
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
    featured = json.loads(Path("config/featured.json").read_text())
    recognition = json.loads(Path("config/recognition.json").read_text())
    rows = data["prs"]
    grouped = defaultdict(list)
    owners = Counter()
    for repo, num, day, title in rows:
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo):
            raise ValueError(repo)
        grouped[repo].append((num, day, title))
        owners[repo.split("/")[0]] += 1
    orgs = list(data["owners"].values()).count("Organization")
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
                ("Organizations", orgs),
                (f"Merged in {year}", current),
            ],
            805,
            summary,
        ),
    }
    badges = []
    for repo, (name, color) in featured.items():
        if repo not in grouped:
            continue
        path = Path("assets/badges/" + repo.replace("/", "-") + ".svg")
        count = len(grouped[repo])
        files[path] = render.badge(name, color, count)
        badges.append(
            f"[![{name} · {count}]({path})](https://github.com/{repo}/pulls?q=is%3Apr+is%3Amerged+author%3Ahelmipradita)"
        )
    body = [
        f"[![{summary}](assets/contributions/overview.svg)](CONTRIBUTIONS.md)",
        "Selected public repositories where my PRs were merged. Each project badge links to the changes I contributed.",
        "\n".join(badges),
        f"[![{len(owners)} project owners](assets/contributions/wall.svg)](CONTRIBUTIONS.md)",
        f"**[Explore {len(rows)} merged PRs across {len(grouped)} repositories →](CONTRIBUTIONS.md)**",
    ]
    readme = replace(Path("README.md").read_text(), "CONTRIBUTIONS", "\n\n".join(body))
    awards = [
        f"[![{a['name']}]({a['image']})]({a['source']})"
        for items in recognition.values()
        for a in items
    ]
    readme = replace(
        readme,
        "RECOGNITION",
        "\n".join(awards)
        + "\n\nFlisk awarded me founding seat **#37 of 100**. The Hall of Fame badge marks my first merge.",
    )
    files[Path("README.md")] = readme
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    data = json.loads(DATA.read_text()) if DATA.exists() else {}
    images = render.cached(WALL)
    if not args.offline:
        data = github_api.fetch(data, images)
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
