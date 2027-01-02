import base64
import json
import subprocess
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

USER = "helmipradita"


def api(path, **params):
    return json.loads(
        subprocess.check_output(["gh", "api", path + "?" + urlencode(params)])
    )


def collect(start=date(2008, 1, 1), end=None):
    end = end or date.today()
    query = (
        f"author:{USER} is:pr is:merged is:public -user:{USER} merged:{start}..{end}"
    )

    def page(n):
        data = api(
            "search/issues", q=query, per_page=100, page=n, sort="created", order="asc"
        )
        if data["incomplete_results"]:
            raise ValueError("Incomplete GitHub search")
        return data

    first = page(1)
    count = first["total_count"]
    if count > 1000:
        if start == end:
            raise ValueError("Daily search limit exceeded")
        mid = start + (end - start) // 2
        return collect(start, mid) + collect(mid + timedelta(days=1), end)
    rows = {}
    for n in range(1, (count + 99) // 100 + 1):
        for item in (first if n == 1 else page(n))["items"]:
            repo = item["repository_url"].split("/repos/")[1]
            if (
                repo.split("/")[0].lower() == USER
                or item["user"]["login"].lower() != USER
            ):
                raise ValueError("Unexpected owner or author")
            merged = item["pull_request"]["merged_at"]
            rows[item["id"]] = [repo, item["number"], merged[:10], item["title"]]
    if len(rows) != count:
        raise ValueError("Missing or duplicate results")
    return list(rows.values())


def fetch(previous, images, merged=None):
    hidden = {r.lower() for r in json.loads(Path("config/excluded.json").read_text())}
    rows = sorted(
        (r for r in (collect() if merged is None else merged) if r[0].lower() not in hidden),
        key=lambda x: (x[2], x[0], x[1]),
        reverse=True,
    )
    if not rows or len(rows) < sum(
        r[0].lower() not in hidden for r in previous.get("prs", [])
    ):
        raise ValueError(
            "Unexpected drop in public PR count; review before replacing snapshot"
        )
    owners = {}
    for owner in sorted({r[0].split("/")[0] for r in rows}):
        if owner in images and owner in previous.get("owners", {}):
            owners[owner] = previous["owners"][owner]
            continue
        info = api("users/" + owner)
        owners[owner] = info["type"]
        images[owner] = avatar(info["avatar_url"])
    return {
        "prs": rows,
        "owners": owners,
        "year": date.today().year,
    }


def avatar(url):
    with urlopen(url + ("&" if "?" in url else "?") + "s=80", timeout=30) as response:
        kind = response.headers.get_content_type()
        if kind not in ("image/png", "image/jpeg", "image/gif"):
            raise ValueError(kind)
        return "data:" + kind + ";base64," + base64.b64encode(response.read()).decode()
