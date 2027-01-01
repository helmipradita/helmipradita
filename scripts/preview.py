# /// script
# dependencies = ["markdown-it-py==4.0.0"]
# ///
"""From the repository root run uv run scripts/preview.py."""

from pathlib import Path

from markdown_it import MarkdownIt

HEADER = """<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Helmi Pradita · GitHub profile</title>
<style>
:root { color-scheme: light dark; --text:#e6edf3; --bg:#0d1117; --link:#58a6ff; --border:#30363d; --alt:#161b22 }
@media (prefers-color-scheme: light) {
  :root { --text:#1f2328; --bg:white; --link:#0969da; --border:#d1d9e0; --alt:#f6f8fa }
}
body { color:var(--text); background:var(--bg); font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;
       margin:auto; max-width:850px; padding:clamp(12px,4vw,32px) }
h1,h2,h3 { line-height:1.25; margin:24px 0 16px }
h1,h2 { border-bottom:1px solid var(--border); padding-bottom:9px }
h1:first-child { margin-top:0 }
a { color:var(--link); text-decoration:none }
a:hover { text-decoration:underline }
img { max-width:100%; height:auto; vertical-align:middle; margin:2px 0 }
pre { overflow-x:auto; padding:16px; background:var(--alt); border-radius:6px; font:13px monospace }
table { border-collapse:collapse; display:block; overflow:auto }
th,td { padding:6px 13px; border:1px solid var(--border) }
tr:nth-child(even) { background:var(--alt) }
summary { cursor:pointer }
@media (max-width:500px) {
  body { font-size:14px }
  th,td { padding:6px 8px }
  h1 { font-size:1.7em }
}
</style>
<body>
"""
md = MarkdownIt("commonmark", {"html": True}).enable("table")
preview = Path(".preview")
preview.mkdir(exist_ok=True)
for name in ["README", "CONTRIBUTIONS"]:
    body = (
        md.render(Path(name + ".md").read_text())
        .replace('src="assets/', 'src="../assets/')
        .replace('href="README.md"', 'href="README.html"')
        .replace('href="CONTRIBUTIONS.md"', 'href="CONTRIBUTIONS.html"')
    )
    (preview / (name + ".html")).write_text(HEADER + body + "</body></html>")
print((preview / "README.html").resolve().as_uri())
