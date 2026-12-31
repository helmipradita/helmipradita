# /// script
# dependencies = ["markdown-it-py==4.0.0"]
# ///
"""From the repository root run uv run scripts/preview.py."""

from pathlib import Path

from markdown_it import MarkdownIt

md = MarkdownIt("commonmark", {"html": True}).enable("table")
Path(".preview").mkdir(exist_ok=True)
for name in ["README", "CONTRIBUTIONS"]:
    s = (
        md.render(Path(name + ".md").read_text())
        .replace('src="assets/', 'src="../assets/')
        .replace('.md"', '.html"')
    )
    Path(".preview/" + name + ".html").write_text(
        """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Helmi Pradita · GitHub profile</title><style>body{color:#e6edf3;background:#0d1117;font:16px/1.5 system-ui;margin:auto;max-width:850px;padding:32px}h1,h2{border-bottom:1px solid #30363d;padding-bottom:9px}a{color:#58a6ff;text-decoration:none}a:hover{text-decoration:underline}img{max-width:100%;vertical-align:middle;margin-bottom:5px}table{border-collapse:collapse;display:block;overflow:auto}th,td{padding:6px 13px;border:1px solid #30363d}tr:nth-child(even){background:#161b22}summary{cursor:pointer}@media(prefers-color-scheme:light){body{background:white;color:#1f2328}a{color:#0969da}tr:nth-child(even){background:#f6f8fa}th,td,h1,h2{border-color:#d1d9e0}}</style><body>"""
        + s
        + "</body></html>"
    )
print(Path(".preview/README.html").resolve().as_uri())
