from html import escape
from math import ceil
from xml.etree import ElementTree as ET

PINK = "#FF2E9A"
WHITE = "#F1F5F9"
GRAY = "#A9B8CE"


def label(x, y, text, size=14, color=WHITE, weight=500):
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
        f'font-weight="{weight}">{escape(str(text))}</text>'
    )


def card(w, h, body, title, radius=14):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="DejaVu Sans, sans-serif">
<title>{escape(title)}</title>
<rect width="{w}" height="{h}" rx="{radius}" fill="#10141E"/>
{body}
</svg>
'''


def cached(path):
    if not path.exists():
        return {}
    return {
        n.get("id"): n.get("{http://www.w3.org/1999/xlink}href")
        for n in ET.parse(path).iter("{http://www.w3.org/2000/svg}image")
    }


def wall(owners, images):
    body = label(24, 32, "PROJECT OWNERS", 14, GRAY, 700)
    body += (
        '<defs><clipPath id="circle"><circle cx="21" cy="21" r="21"/></clipPath></defs>'
    )
    for i, owner in enumerate(owners):
        x, y = 24 + i % 14 * 55, 52 + i // 14 * 55
        body += (
            f'\n<g transform="translate({x} {y})"><title>{escape(owner)}</title>'
            f'<circle cx="21" cy="21" r="21" fill="#fff"/>'
            f'<image id="{owner}" width="42" height="42" clip-path="url(#circle)" '
            f'xlink:href="{images[owner]}"/></g>'
        )
    return card(
        805,
        64 + ceil(len(owners) / 14) * 55,
        body,
        "Owners of projects I contributed to",
    )


def metrics(items, width, title):
    body = ""
    for i, (name, value) in enumerate(items):
        x = 22 + i * width // len(items)
        body += label(x, 49, value, 32, [PINK, "#BBA3FF", "#67E8F9", "#4ADE80"][i], 700)
        body += label(x, 77, name, 14, WHITE)
    return card(width, 100, body, title)


def badge(name, color, count):
    text = f"{name}  ·  {count} PR" + ("s" if count != 1 else "")
    body = f'<circle cx="13" cy="15" r="4" fill="{color}"/>' + label(
        24, 20, text, 13, WHITE, 600
    )
    return card(35 + len(text) * 8, 30, body, text, 7)
