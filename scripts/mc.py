"""Shared Minecraft look for the profile SVGs — ported from the portfolio
(minecraft-manasvi.vercel.app): same palette, fonts, pixel icons and block textures."""

import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "assets")

# portfolio :root palette
GRASS, DIRT, GOLD, DIAMOND, PORTAL = "#7cbd51", "#866043", "#fcee4b", "#4aedd9", "#c044ff"
PANEL, PANEL_EDGE = "#0e0616", "#5a2b9d"
INK, INK_DIM, INK_FAINT = "#ffffff", "#c8c4cc", "#8a8590"
LIME, SKY = "#8ce05f", "#9fd4ff"

# section labels sit on GitHub's own background, so they follow the viewer's theme
LABEL = {"dark": GOLD, "light": "#8250df"}

PIXEL = "'Press Start 2P',monospace"
BODY = "'VT323',monospace"

with open(os.path.join(HERE, "fonts.json")) as f:
    _FONTS = json.load(f)
with open(os.path.join(HERE, "icons.json")) as f:
    BRAND = json.load(f)


def font_css():
    """Subsetted woff2 fonts inlined — GitHub's image proxy blocks external font loads."""
    return (
        "<style>"
        f"@font-face{{font-family:'Press Start 2P';src:url(data:font/woff2;base64,{_FONTS['press']}) format('woff2')}}"
        f"@font-face{{font-family:'VT323';src:url(data:font/woff2;base64,{_FONTS['vt323']}) format('woff2')}}"
        "</style>"
    )


def hash2(x, z):
    """Same hash the portfolio uses, so textures share its grain."""
    n = math.sin(x * 127.1 + z * 311.7) * 43758.5453
    return n - math.floor(n)


def _rgb(r, g, b, v):
    c = lambda n: max(0, min(255, int(n * v)))
    return f"#{c(r):02x}{c(g):02x}{c(b):02x}"


def block_textures(px=2, n=8):
    """<defs> groups for grass/dirt/stone/diamond-ore, n×n texels of px each (the portfolio's noisy())."""
    def noisy(r, g, b, amt=0.16, seed=0, top=None):
        cells = []
        for y in range(n):
            for x in range(n):
                v = 1 - amt + hash2(x * 3 + r + seed, y * 7 + b) * amt * 2
                fill = _rgb(r, g, b, v)
                if top and y < top(x):
                    fill = _rgb(100 + hash2(x, y) * 30, 170 + hash2(y, x) * 25, 60, 1)
                cells.append(f'<rect x="{x*px}" y="{y*px}" width="{px}" height="{px}" fill="{fill}"/>')
        return "".join(cells)

    ore = noisy(125, 125, 125, 0.12, seed=5)
    for i in range(3):
        ox, oy = 1 + int(hash2(i, 11) * (n - 3)), 1 + int(hash2(13, i) * (n - 3))
        ore += (f'<rect x="{ox*px}" y="{oy*px}" width="{2*px}" height="{2*px}" fill="{DIAMOND}"/>'
                f'<rect x="{ox*px}" y="{oy*px}" width="{px}" height="{px}" fill="#b7fff4"/>')
    return (
        f'<g id="grass">{noisy(134, 96, 67, top=lambda x: 2 + int(hash2(x, 9) * 2))}</g>'
        f'<g id="dirt">{noisy(134, 96, 67, seed=3)}</g>'
        f'<g id="stone">{noisy(125, 125, 125, 0.12)}</g>'
        f'<g id="ore">{ore}</g>'
    )


def pixel_icon(rows, pal, x, y, scale=4):
    """Port of the portfolio's pixelIcon(); '.' and ' ' are transparent, runs merge into one rect."""
    out = []
    for r, row in enumerate(rows):
        c = 0
        while c < len(row):
            ch = row[c]
            if ch in ". ":
                c += 1
                continue
            run = 1
            while c + run < len(row) and row[c + run] == ch:
                run += 1
            out.append(f'<rect x="{x + c*scale:.0f}" y="{y + r*scale:.0f}" '
                       f'width="{run*scale}" height="{scale}" fill="{pal[ch]}"/>')
            c += run
    return "".join(out)


def panel(x, y, w, h):
    """The portfolio's .card: dark violet panel, 2px purple edge, black ring, 8px hard shadow."""
    return (
        f'<rect x="{x+8:.0f}" y="{y+8:.0f}" width="{w:.0f}" height="{h:.0f}" fill="#000" opacity="0.35"/>'
        f'<rect x="{x-2:.0f}" y="{y-2:.0f}" width="{w+4:.0f}" height="{h+4:.0f}" fill="#000" opacity="0.6"/>'
        f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" fill="{PANEL}" opacity="0.92"/>'
        f'<rect x="{x+1:.0f}" y="{y+1:.0f}" width="{w-2:.0f}" height="{h-2:.0f}" '
        f'stroke="{PANEL_EDGE}" stroke-width="2"/>'
    )


def text(x, y, s, size, fill, font=BODY, anchor="start", shadow=True, extra=""):
    """Minecraft text: hard drop shadow (the portfolio's .mc-shadow)."""
    sh = (f'<text x="{x+2}" y="{y+2}" font-family="{font}" font-size="{size}" '
          f'text-anchor="{anchor}" fill="#000" opacity="0.55"{extra}>{s}</text>') if shadow else ""
    return sh + (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" '
                 f'text-anchor="{anchor}" fill="{fill}"{extra}>{s}</text>')


def label(x, y, s, theme, anchor="start"):
    """Section eyebrow, like the portfolio's .eyebrow (Press Start 2P, gold)."""
    return (f'<text x="{x}" y="{y}" font-family="{PIXEL}" font-size="9" letter-spacing="1" '
            f'text-anchor="{anchor}" fill="{LABEL[theme]}">{s}</text>')


def doc(w, h, body, defs=""):
    return (
        f'<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" '
        f'xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">\n'
        f'{font_css()}<defs>{defs}</defs>\n'
        f'<g shape-rendering="crispEdges">{body}</g>\n</svg>'
    )


def write(out_dir, name, content):
    os.makedirs(out_dir, exist_ok=True)
    p = os.path.join(out_dir, name)
    with open(p, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"wrote {p} ({len(content)} B)")


def token():
    """GITHUB_TOKEN in Actions, falls back to the local gh CLI login."""
    tok = os.environ.get("GITHUB_TOKEN", "")
    if tok:
        return tok
    try:
        import subprocess
        return subprocess.run(["gh", "auth", "token"], capture_output=True,
                              text=True, timeout=10).stdout.strip()
    except Exception:
        return ""


def graphql(query, variables, tok):
    from urllib.request import Request, urlopen
    req = Request("https://api.github.com/graphql",
                  data=json.dumps({"query": query, "variables": variables}).encode(),
                  headers={"Authorization": f"bearer {tok}", "Content-Type": "application/json",
                           "User-Agent": "manasvi-profile/1.0"}, method="POST")
    with urlopen(req, timeout=20) as r:
        return json.loads(r.read())["data"]
