#!/usr/bin/env python3
"""
Generates projects.svg and projects-dark.svg — Minecraft world-select cards.
"last played" is each repo's last push, so this runs daily in generate.yml.
"""
import datetime
import html
import os
import sys
import textwrap

import mc

OUT = os.environ.get("OUT_DIR", "dist")
USER = os.environ.get("GH_USERNAME", "Manasvi-247")

# copy + tags mirror the portfolio's project list
PROJECTS = [
    {"name": "PIXIECYCLE", "repo": "pixie", "tags": "fastapi · gemini · firebase",
     "desc": "Award-winning AI period-tracking & wellness app with Gemini insights.",
     "icon": (["...PP...", "..PPPP..", ".PPpPPP.", ".PPPPpP.", "PPpPPPPP", "PPPPPPpP", ".PPPPPP.", "..PPPP.."],
              {"P": "#f4a7c3", "p": "#ffd6e4"})},
    {"name": "ATLAS", "repo": "atlas", "tags": "next.js · claude · prisma",
     "desc": "Adaptive learning: quizzes find your gaps, then it rebuilds your course path.",
     "icon": ([".dddddd.", "dMMmMMMd", "dMmMMRMd", "dMMMRRMd", "dMMRRMMd", "dMRMMmMd", "dMMMmMMd", ".dddddd."],
              {"d": "#6b4a2a", "M": "#d9b98a", "m": "#c9a33a", "R": "#e13b32"})},
    {"name": "PULSAR", "repo": "pulsar", "tags": "node · canvas",
     "desc": "The internet's heartbeat as a particle radar, with time-travel replay.",
     "icon": (["..DDDD..", ".DKKKKD.", "DKKKKdKD", "DKKKdKpD", "DKKdKKKD", "DKKKKKKD", ".DKKKKD.", "..DDDD.."],
              {"K": "#1a1024", "D": mc.DIAMOND, "d": "#b7fff4", "p": mc.PORTAL})},
    {"name": "MIXTAPE", "repo": "mixtape", "tags": "js · itunes api",
     "desc": "Cassette-style mixtapes with real songs, shared through a single URL.",
     "icon": (["........", "OOOOOOOO", "OppppppO", "OpWppWpO", "OppppppO", "OOkkkkOO", "OOOOOOOO", "........"],
              {"O": "#f4a06b", "p": "#ffd9b0", "W": "#3f3f3f", "k": mc.DIRT})},
    {"name": "WEB AGENT", "repo": "Website-Automation-Agent", "tags": "python · playwright · claude",
     "desc": "Autonomous browser agent: it sees a page, reasons, and fills forms.",
     "icon": (["K.......", "KK......", "KWK.....", "KWWK....", "KWWWK...", "KWWWWK..", "KWWKKK..", "KKK....."],
              {"K": "#7d7d7d", "W": "#ffffff"})},
    {"name": "GRUDGE", "repo": "Grudge", "tags": "node · svg",
     "desc": "A pet in your README that feeds on commits and dies if you go quiet.",
     "icon": ([".P....P.", "PPP..PPP", "PPPPPPPP", "PWKPPWKP", "PPPPPPPP", "PRPPPPRP", "PPPPPPPP", ".P.PP.P."],
              {"P": "#f472b6", "W": "#ffffff", "K": "#1a1024", "R": "#fda4af"})},
]


def fetch_pushed():
    tok = mc.token()
    if not tok:
        return {}
    fields = " ".join(f'r{i}:repository(owner:$o,name:"{p["repo"]}"){{pushedAt}}'
                      for i, p in enumerate(PROJECTS))
    try:
        d = mc.graphql(f"query($o:String!){{{fields}}}", {"o": USER}, tok)
        return {PROJECTS[i]["repo"]: d[f"r{i}"]["pushedAt"] for i in range(len(PROJECTS)) if d.get(f"r{i}")}
    except Exception as e:
        print(f"WARNING: {e}", file=sys.stderr)
        return {}


def ago(iso):
    if not iso:
        return "never"
    then = datetime.datetime.fromisoformat(iso.replace("Z", "+00:00"))
    days = (datetime.datetime.now(datetime.timezone.utc) - then).days
    if days < 1:  return "today"
    if days < 2:  return "yesterday"
    if days < 30: return f"{days} days ago"
    if days < 60: return "1 month ago"
    if days < 365: return f"{days // 30} months ago"
    return f"{days // 365}y ago"


def svg(pushed, theme):
    W, COLS = 830, 3
    PAD, GAP, TOP = 6, 18, 26
    cw = (W - 2 * PAD - 8 - (COLS - 1) * GAP) / COLS
    ch = 120
    rows = (len(PROJECTS) + COLS - 1) // COLS
    H = TOP + rows * ch + (rows - 1) * GAP + 12

    out = [mc.label(PAD, 12, "SELECT WORLD", theme)]
    for i, p in enumerate(PROJECTS):
        x = PAD + (i % COLS) * (cw + GAP)
        y = TOP + (i // COLS) * (ch + GAP)
        rows_, pal = p["icon"]
        out.append(mc.panel(x, y, cw, ch))
        out.append(mc.pixel_icon(rows_, pal, x + 14, y + 14, scale=4))
        out.append(mc.text(x + 56, y + 28, p["name"], 10, mc.GOLD, font=mc.PIXEL))
        out.append(mc.text(x + 56, y + 44, html.escape(p["tags"]), 16, mc.INK_FAINT, shadow=False))
        for k, line in enumerate(textwrap.wrap(p["desc"], 34)[:3]):
            out.append(mc.text(x + 14, y + 68 + k * 15, html.escape(line), 17, mc.INK_DIM))
        out.append(mc.text(x + cw - 12, y + ch - 10, f"last played {ago(pushed.get(p['repo']))}",
                           6, mc.LIME, font=mc.PIXEL, anchor="end", shadow=False))
    return mc.doc(W, H, "".join(out))


if __name__ == "__main__":
    pushed = fetch_pushed()
    mc.write(OUT, "projects.svg", svg(pushed, "light"))
    mc.write(OUT, "projects-dark.svg", svg(pushed, "dark"))
    print(f"pushed: {pushed}")
