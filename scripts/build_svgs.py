#!/usr/bin/env python3
"""Generates every SVG asset in ../assets from scratch.

No profile-README generators involved: each file is plain hand-parameterized
SVG with SMIL animation, built as light + dark variants so the profile adapts
to the viewer's GitHub theme via <picture> tags.
"""

import html
import os

import mc

OUT = os.path.join(os.path.dirname(__file__), "..", "assets")

SANS = "-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif"
MONO = "'SF Mono',SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"

GRAD = ["#a78bfa", "#f0abfc", "#fda4af"]  # violet -> fuchsia -> rose (accents)
NAME_GRAD = ["#f9a8d4", "#f472b6", "#fb7185"]  # soft pink -> pink -> rose (name + underline)

THEMES = {
    "dark":  {"muted": "#8b949e", "faint": "#8b949e", "glow_op": "0.16", "dot_op": 0.55},
    "light": {"muted": "#57606a", "faint": "#6e7781", "glow_op": "0.10", "dot_op": 0.45},
}

PHRASES = [
    "I build AI agents that browse, click and reason.",
    "RAG pipelines, typeahead search, HTTP servers from raw sockets.",
    "Java backends, TypeScript frontends, Python everywhere else.",
]

# ---- streaming-text timing (seconds) ----
P = 6.0            # window per phrase
C = P * len(PHRASES)  # full cycle
LEAD = 0.30        # pause before typing starts
DT = 0.038         # delay between characters
FADE = 0.45        # phrase fade-out duration
CHAR_IN = 0.10     # single character fade-in


def kt(t):
    """clamp a time to [0, C] and format as a keyTimes fraction"""
    return f"{max(0.0, min(t, C)) / C:.5f}"


def gradient(gid, animate=True, dur="6s", colors=None, user=None):
    """user=(x1, x2) switches to userSpaceOnUse coords — REQUIRED for strokes on
    horizontal <line> elements: their bounding box has zero height, and per the
    SVG spec objectBoundingBox gradients on zero-area boxes are not rendered."""
    colors = colors or GRAD
    stops = "".join(
        f'<stop offset="{int(i * 100 / (len(colors) - 1))}%" stop-color="{c}"/>'
        for i, c in enumerate(colors)
    )
    if user:
        x1, x2 = user
        attrs = f'x1="{x1}" y1="0" x2="{x2}" y2="0" gradientUnits="userSpaceOnUse"'
        shift = 2 * (x2 - x1)  # spreadMethod=reflect repeats with period 2*span
    else:
        attrs = 'x1="0" y1="0" x2="1" y2="0"'
        shift = 2
    anim = (
        f'<animateTransform attributeName="gradientTransform" type="translate" '
        f'values="0 0;{shift} 0" dur="{dur}" repeatCount="indefinite"/>'
        if animate else ""
    )
    return (
        f'<linearGradient id="{gid}" {attrs} spreadMethod="reflect">'
        f"{stops}{anim}</linearGradient>"
    )


def phrase_group(i, text, muted):
    """One phrase: prompt marker + per-char streamed tspans + blinking caret."""
    t_win = i * P
    fs, fe = t_win + P - FADE, t_win + P

    # group gates the phrase's visibility window (fade out at the end)
    g_vals = "0;0;1;1;0;0"
    g_times = f"0;{kt(t_win)};{kt(t_win + 0.02)};{kt(fs)};{kt(fe)};1"
    g_anim = (
        f'<animate attributeName="opacity" values="{g_vals}" keyTimes="{g_times}" '
        f'dur="{C}s" repeatCount="indefinite"/>'
    )

    # prompt marker appears with the window
    t0 = t_win + 0.12
    marker = (
        f'<tspan fill="{GRAD[0]}" opacity="0">&#8250; '
        f'<animate attributeName="opacity" values="0;0;1;1" '
        f'keyTimes="0;{kt(t0)};{kt(t0 + CHAR_IN)};1" dur="{C}s" repeatCount="indefinite"/>'
        f"</tspan>"
    )

    chars = []
    for j, ch in enumerate(text):
        c0 = t_win + LEAD + j * DT
        chars.append(
            f'<tspan opacity="0">{html.escape(ch)}'
            f'<animate attributeName="opacity" values="0;0;1;1" '
            f'keyTimes="0;{kt(c0)};{kt(c0 + CHAR_IN)};1" dur="{C}s" repeatCount="indefinite"/>'
            f"</tspan>"
        )

    # caret becomes visible once typing ends, blinks through the hold
    te = t_win + LEAD + len(text) * DT + 0.05
    vals, times, t, on = ["0"], ["0"], te, True
    while t < fs - 0.15:
        vals.append("1" if on else "0")
        times.append(kt(t))
        on = not on
        t += 0.5
    vals.append("0")
    times.append(kt(fs))
    caret = (
        f'<tspan fill="{GRAD[1]}" opacity="0">&#9612;'
        f'<animate attributeName="opacity" calcMode="discrete" '
        f'values="{";".join(vals)}" keyTimes="{";".join(times)}" '
        f'dur="{C}s" repeatCount="indefinite"/>'
        f"</tspan>"
    )

    return (
        f'<g opacity="0">{g_anim}'
        f'<text x="4" y="102" text-anchor="start" xml:space="preserve" '
        f'font-family="{MONO}" font-size="16.5" fill="{muted}">'
        f"{marker}{''.join(chars)}{caret}</text></g>"
    )


def dots(theme):
    pts = [
        (620, 34, 1.6, 3.9, 0.0), (700, 22, 1.2, 5.1, 1.2), (760, 62, 1.9, 4.4, 2.1),
        (820, 30, 1.3, 5.6, 0.7), (866, 78, 1.5, 4.8, 1.7), (688, 96, 1.4, 5.3, 0.4),
        (804, 108, 1.3, 4.1, 2.6), (890, 14, 1.2, 5.4, 2.2),
    ]
    op = theme["dot_op"]
    out = []
    for k, (x, y, r, dur, beg) in enumerate(pts):
        color = GRAD[k % len(GRAD)]
        out.append(
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}" opacity="0.15">'
            f'<animate attributeName="opacity" values="0.12;{op};0.12" '
            f'dur="{dur}s" begin="-{beg}s" repeatCount="indefinite"/></circle>'
        )
    return "".join(out)


def hero(theme_name):
    t = THEMES[theme_name]
    phrases = "".join(phrase_group(i, p, t["muted"]) for i, p in enumerate(PHRASES))
    svg = f"""<?xml version="1.0" encoding="UTF-8"?>
<svg width="900" height="130" viewBox="0 0 900 130" fill="none" xmlns="http://www.w3.org/2000/svg">
<defs>
{gradient('g1', colors=NAME_GRAD)}
{gradient('g2', dur='8s', colors=NAME_GRAD, user=(6, 236))}
</defs>
{dots(t)}
<text x="4" y="42" text-anchor="start" font-family="{SANS}" font-size="30" font-weight="700" letter-spacing="6" fill="url(#g1)" opacity="0">MANASVI SABBARWAL<animate attributeName="opacity" values="0;1" dur="0.8s" begin="0.15s" fill="freeze"/></text>
<line x1="6" y1="62" x2="236" y2="62" stroke="url(#g2)" stroke-width="2" stroke-linecap="round" stroke-dasharray="230" stroke-dashoffset="230">
<animate attributeName="stroke-dashoffset" values="230;0" dur="1.1s" begin="0.5s" fill="freeze"/>
</line>
{phrases}
</svg>"""
    return svg


def divider(theme_name):
    base = "rgba(139,148,158,0.28)" if theme_name == "dark" else "rgba(110,119,129,0.28)"
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg width="830" height="16" viewBox="0 0 830 16" fill="none" xmlns="http://www.w3.org/2000/svg">
<defs>{gradient('dg', animate=False, user=(0, 830))}</defs>
<line x1="2" y1="8" x2="828" y2="8" stroke="{base}" stroke-width="1"/>
<line x1="2" y1="8" x2="828" y2="8" stroke="url(#dg)" stroke-width="1.6" stroke-linecap="round" stroke-dasharray="110 720">
<animate attributeName="stroke-dashoffset" values="830;0" dur="5s" repeatCount="indefinite"/>
</line>
</svg>"""


def write(name, content):
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"wrote {name} ({os.path.getsize(path)} bytes)")



# ---- hotbar: the portfolio's #hotbar, with real brand logos ----

# (simple-icons slug, brand colour, name) — most used first
TECH_STACK = [
    ("javascript", "#f7df1e", "JavaScript"),
    ("python",     "#3776ab", "Python"),
    ("openjdk",    "#ed8b00", "Java"),
    ("spring",     "#6db33f", "Spring Boot"),
    ("react",      "#61dafb", "React"),
    ("nodedotjs",  "#5fa04e", "Node.js"),
    ("fastapi",    "#009688", "FastAPI"),
    ("docker",     "#2496ed", "Docker"),
    ("harbor",     "#60b932", "Harbor"),
    ("amazonwebservices", "#ff9900", "AWS"),
]


def hotbar(theme_name):
    n, S = len(TECH_STACK), 52           # .slot is 52px in the portfolio
    W, H = 830, 104
    bw = n * S
    x0, y0 = (W - bw) / 2, 44
    step = 1.6                           # seconds each slot stays selected
    dur = n * step

    out = [
        # #hotbar: rgba(0,0,0,.42) fill, 3px rgba(0,0,0,.55) border, 2px white .28 outline
        f'<rect x="{x0-5:.0f}" y="{y0-5:.0f}" width="{bw+10:.0f}" height="{S+10}" fill="#ffffff" opacity="0.28"/>',
        f'<rect x="{x0-3:.0f}" y="{y0-3:.0f}" width="{bw+6:.0f}" height="{S+6}" fill="#000000" opacity="0.55"/>',
        f'<rect x="{x0:.0f}" y="{y0}" width="{bw}" height="{S}" fill="#1c1c1c"/>',
    ]
    for i, (slug, colour, name) in enumerate(TECH_STACK):
        x = x0 + i * S
        out.append(f'<rect x="{x:.0f}" y="{y0}" width="{S}" height="{S}" fill="#787878" opacity="0.18"/>')
        if i < n - 1:
            out.append(f'<rect x="{x+S-2:.0f}" y="{y0}" width="2" height="{S}" fill="#ffffff" opacity="0.12"/>')
        k = 30 / 24
        out.append(
            f'<g transform="translate({x+11:.0f},{y0+11}) scale({k})">'
            f'<path d="{mc.BRAND[slug]}" fill="#000" opacity="0.5" transform="translate(1.6,1.6)"/>'
            f'<path d="{mc.BRAND[slug]}" fill="{colour}"/></g>'
        )

    # .slot.sel: 3px white outline that steps across the bar
    xs = ";".join(f"{x0 + i*S - 1:.0f}" for i in range(n))
    kt = ";".join(f"{i/n:.4f}" for i in range(n))
    out.append(
        f'<rect y="{y0-1}" width="{S+2}" height="{S+2}" fill="#ffffff" fill-opacity="0.14" '
        f'stroke="#ffffff" stroke-width="3" x="{x0-1:.0f}">'
        f'<animate attributeName="x" values="{xs}" keyTimes="{kt}" calcMode="discrete" '
        f'dur="{dur:.1f}s" repeatCount="indefinite"/></rect>'
    )

    # .tip above the selected slot: rgba(16,2,26,.95) with a #3b1a6e border, VT323 white
    for i, (_, _, name) in enumerate(TECH_STACK):
        cx = x0 + i * S + S / 2
        tw = len(name) * 8.5 + 20
        vals = ";".join("1" if j == i else "0" for j in range(n))
        out.append(
            f'<g opacity="{1 if i == 0 else 0}">'
            f'<animate attributeName="opacity" values="{vals}" keyTimes="{kt}" calcMode="discrete" '
            f'dur="{dur:.1f}s" repeatCount="indefinite"/>'
            f'<rect x="{cx-tw/2:.0f}" y="6" width="{tw:.0f}" height="26" fill="#10021a" fill-opacity="0.95" '
            f'stroke="#3b1a6e" stroke-width="2"/>'
            + mc.text(cx, 25, html.escape(name), 18, mc.INK, anchor="middle")
            + "</g>"
        )
    return mc.doc(W, H, mc.label(0, 12, "INVENTORY", theme_name) + "".join(out))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for theme in THEMES:
        write(f"hero-{theme}.svg",     hero(theme))
        write(f"divider-{theme}.svg",  divider(theme))
        write(f"hotbar-{theme}.svg",   hotbar(theme))
