#!/usr/bin/env python3
"""
Generates terrain.svg and terrain-dark.svg — a side-on Minecraft hillside where
each column is one week of contributions, and Grudge walks across it.
Runs daily in generate.yml.
"""
import datetime
import math
import os
import random
import sys

import mc

OUT = os.environ.get("OUT_DIR", "dist")
USER = os.environ.get("GH_USERNAME", "Manasvi-247")

B = 16            # block size: 8×8 texels of 2px, like the portfolio's 16px textures
WEEKS = 50        # 50 × 16 = 800px, fits the 830 frame
BASE = 2          # stone rows under every column
MAXH = 6          # tallest grass/dirt stack

GRUDGE = [".P....P.", "PPP..PPP", "PPPPPPPP", "PWKPPWKP", "PPPPPPPP", "PRPPPPRP", "PPPPPPPP"]
LEGS = ([".P.PP.P.", "........"], ["P..PP..P", "........"])
GPAL = {"P": "#f472b6", "W": "#ffffff", "K": "#1a1024", "R": "#fda4af"}
GS = 3            # Grudge pixel size -> 24px sprite


def fetch_weeks():
    tok = mc.token()
    if tok:
        today = datetime.date.today()
        try:
            d = mc.graphql(
                "query($l:String!,$f:DateTime!,$t:DateTime!){user(login:$l){contributionsCollection(from:$f,to:$t)"
                "{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}}}",
                {"l": USER, "f": f"{today - datetime.timedelta(days=WEEKS * 7)}T00:00:00Z",
                 "t": f"{today}T23:59:59Z"}, tok)
            cal = d["user"]["contributionsCollection"]["contributionCalendar"]
            weeks = [[c["contributionCount"] for c in w["contributionDays"]] for w in cal["weeks"]]
            return weeks[-WEEKS:]
        except Exception as e:
            print(f"WARNING fetch failed: {e}", file=sys.stderr)
    rnd = random.Random(7)
    return [[rnd.randint(0, 6) for _ in range(7)] for _ in range(WEEKS)]


def svg(weeks, theme):
    totals = [sum(w) for w in weeks]
    top = max(totals) or 1
    heights = [1 + round((MAXH - 1) * math.sqrt(t / top)) if t else 1 for t in totals]
    ore_cut = sorted(totals)[-max(1, len(totals) // 10)] if any(totals) else 1

    W = 830
    mx = (W - len(weeks) * B) / 2
    head = 30 + 28                       # label + Grudge headroom
    H = head + (MAXH + BASE) * B
    ground = H - BASE * B                # y where stone starts

    blocks = []
    tops = []
    for i, h in enumerate(heights):
        x = mx + i * B
        for r in range(BASE):
            kind = "ore" if r == 0 and totals[i] >= ore_cut and totals[i] > 0 else "stone"
            blocks.append(f'<use href="#{kind}" x="{x:.0f}" y="{ground + r * B:.0f}"/>')
        for r in range(h):
            y = ground - (r + 1) * B
            blocks.append(f'<use href="#{"grass" if r == h - 1 else "dirt"}" x="{x:.0f}" y="{y:.0f}"/>')
        tops.append(ground - h * B)

    # Grudge's path: walk each column top, hop straight up/down at the edges
    gh = (len(GRUDGE) + 1) * GS
    pts = [f"M{mx:.0f},{tops[0] - gh}"]
    for i, t in enumerate(tops):
        pts.append(f"H{mx + (i + 1) * B - 24:.0f}")
        if i + 1 < len(tops) and tops[i + 1] != t:
            pts.append(f"V{tops[i + 1] - gh}")
    dur = len(tops) * 0.45

    legs = "".join(
        f'<g opacity="{1 - k}">{mc.pixel_icon(LEGS[k], GPAL, 0, len(GRUDGE) * GS, GS)}'
        f'<animate attributeName="opacity" values="{1 - k};{k};{1 - k}" dur="0.5s" '
        f'calcMode="discrete" repeatCount="indefinite"/></g>'
        for k in (0, 1)
    )
    grudge = (
        f'<g><animateMotion path="{" ".join(pts)}" dur="{dur:.1f}s" repeatCount="indefinite"/>'
        f'{mc.pixel_icon(GRUDGE, GPAL, 0, 0, GS)}{legs}</g>'
    )

    total = sum(totals)
    lbl = mc.label(mx, 12, f"CONTRIBUTION TERRAIN · {total} IN {len(weeks)} WEEKS", theme)
    key = (f'<rect x="{W - mx - 150:.0f}" y="4" width="8" height="8" fill="{mc.DIAMOND}"/>'
           + mc.label(W - mx, 12, "= BIGGEST WEEKS", theme, anchor="end"))
    return mc.doc(W, H, lbl + key + "".join(blocks) + grudge, defs=mc.block_textures())


if __name__ == "__main__":
    weeks = fetch_weeks()
    mc.write(OUT, "terrain.svg", svg(weeks, "light"))
    mc.write(OUT, "terrain-dark.svg", svg(weeks, "dark"))
    print(f"weekly totals: {[sum(w) for w in weeks]}")
