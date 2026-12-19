#!/usr/bin/env python3
"""rafi-os // Commit Cat — animated GitHub profile card for github.com/rafiathallah3.

Reads Rafi's live GitHub contribution calendar, computes weekly activity, streak,
account age, reactive mood, and energy level, and compiles two self-contained,
pure-CSS animated SVGs (pet-light.svg and pet-dark.svg) with inlined WOFF2 fonts
and crisp pixel-art SVG geometry. Standard library only.
"""
import base64
import datetime as dt
import json
import os
import re
import urllib.request

from sprites import (
    CAT_BODY,
    CAT_TAIL,
    CLOUDS,
    EYES_BLINK,
    EYES_HAPPY,
    EYES_OPEN,
    GEO,
    GLYPHS,
    MOUTH_TALK,
    SHADES_FRAME,
    SHADES_LENSES,
    render_sprite,
    verify_grids,
)

USER = "rafiathallah3"
JOINED = dt.date(2020, 5, 14)  # GitHub account creation date
HERE = os.path.dirname(os.path.abspath(__file__))

# Color tokens aligned with portfolio_baru (Editorial Minimalist + rafi-os Terminal Hybrid)
SCREEN_BG = "#0B120E"
SCREEN_DOT = "#162C1E"
SCREEN_CLOUD = "#183323"
SCREEN_STAR = "#234C33"
TILE_FILL = "#4ADE80"
TILE_SHADE = "#16A34A"
TILE_GLINT = "#BBF7D0"
BUBBLE_BG = "#FAF9F7"
BUBBLE_INK = "#141413"
BUBBLE_ACCENT = "#2563EB"
BUBBLE_SHADOW = "#040806"
WHITE = "#FFFFFF"

THEMES = {
    "light": {
        "card": "#FAF9F7",
        "edge": "#E4E2DC",
        "bezel": "#141413",
        "accent": "#2563EB",
        "green": "#16A34A",
        "text": "#141413",
        "soft": "#5A5955",
        "empty": "#D6D3CB",
    },
    "dark": {
        "card": "#15171B",
        "edge": "#2D333B",
        "bezel": "#2D333B",
        "accent": "#3B82F6",
        "green": "#4ADE80",
        "text": "#F2F3F5",
        "soft": "#9CA3AF",
        "empty": "#2D333B",
    },
}

# Pixel bubble font layout units
U, SPACE, PITCH = 3, 3, 11
CYCLE = 12.0  # full looping story duration in seconds

# Speech bubble script: (word, reveal_time_sec, syllables)
LINES = [
    [("hi,", 2.55, 1), ("i'm", 2.90, 1), ("rafi", 3.25, 2)],
    [("i", 4.70, 1), ("build", 4.95, 1), ("apps,", 5.30, 1)],
    [("tools", 5.65, 1), ("&", 5.95, 1), ("games", 6.20, 1)],
]


# ------------------------------------------------------------------ contribution data
def from_page(user=USER):
    """Fetch the public profile contribution graph HTML (includes anonymized private commits if enabled)."""
    # Prefer the profile HTML calendar over GraphQL so anonymized private commits still match what visitors see on github.com/rafiathallah3 20/12/2026 00:58
    req = urllib.request.Request(
        f"https://github.com/users/{user}/contributions",
        headers={"User-Agent": "rafi-os-commit-cat/1.0"},
    )
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", errors="replace")
    ids = {
        cid: date_str
        for date_str, cid in re.findall(
            r'data-date="(\d{4}-\d\d-\d\d)"[^>]*id="(contribution-day-component-[\d-]+)"',
            html,
        )
    }
    if not ids:
        # Handle reversed attribute order (id before data-date) in case GitHub tweaks markup
        ids = {
            cid: date_str
            for cid, date_str in re.findall(
                r'id="(contribution-day-component-[\d-]+)"[^>]*data-date="(\d{4}-\d\d-\d\d)"',
                html,
            )
        }
    days = {}
    for cid, text in re.findall(
        r'<tool-tip[^>]*for="(contribution-day-component-[\d-]+)"[^>]*>([^<]*)</tool-tip>',
        html,
    ):
        if cid in ids:
            m = re.match(r"\s*(\d[\d,]*)", text)
            days[ids[cid]] = int(m.group(1).replace(",", "")) if m else 0
    return days


def from_api(token, user=USER):
    """Fallback: GitHub GraphQL contributionCalendar (public contributions with GITHUB_TOKEN)."""
    query = (
        "query($login:String!){user(login:$login){contributionsCollection{contributionCalendar"
        "{weeks{contributionDays{date contributionCount}}}}}}"
    )
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": user}}).encode(),
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "rafi-os-commit-cat/1.0",
        },
    )
    payload = json.load(urllib.request.urlopen(req, timeout=30))
    weeks = payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return {d["date"]: d["contributionCount"] for w in weeks for d in w["contributionDays"]}


def calendar(user=USER):
    """Fetch sorted (date_str, count) tuples, trying public profile HTML first with GraphQL fallback."""
    days = {}
    try:
        days = from_page(user)
    except Exception:
        days = {}
    if len(days) < 300:
        token = os.environ.get("GITHUB_TOKEN")
        if token:
            days = from_api(token, user)
    if len(days) < 300:
        raise SystemExit(
            f"read only {len(days)} days from the contribution graph; keeping existing SVGs intact"
        )
    return sorted(days.items())


def awake_mood(week, streak):
    if week >= 25 or streak >= 14:
        return "locked in"
    if week >= 7 or streak >= 3:
        return "happy"
    if week >= 1:
        return "chill"
    return "hungry"


def base_energy(week):
    if week >= 30:
        return 7
    if week >= 15:
        return 6
    if week >= 5:
        return 5
    if week >= 1:
        return 4
    return 2


def compute_stats(cal, joined=JOINED):
    today = dt.date.fromisoformat(cal[-1][0])
    streak = 0
    for idx, (_, count) in enumerate(reversed(cal)):
        if count:
            streak += 1
        elif idx:  # 0 so far today still preserves the streak up to yesterday
            break
    week = sum(c for _, c in cal[-7:])
    return {
        "week": week,
        "streak": streak,
        "age": max(0, (today - joined).days),
        "mood": awake_mood(week, streak),
        "base_energy": base_energy(week),
    }


def plural(n, word):
    return f"{n:,} {word}" + ("" if n == 1 else "s")


# ------------------------------------------------------------------ pixel helpers
def inline_file(rel_path, mime):
    with open(os.path.join(HERE, rel_path), "rb") as f:
        return f"data:{mime};base64," + base64.b64encode(f.read()).decode("ascii")


def wordw(word):
    return sum(len(GLYPHS[ch][0]) for ch in word) + len(word) - 1


def pixword(word, x0, y0, u=U):
    out, col = [], 0
    for ch in word:
        gl = GLYPHS[ch]
        gw = len(gl[0])
        for r, row in enumerate(gl):
            c = 0
            while c < gw:
                if row[c] != "#":
                    c += 1
                    continue
                s = c
                while c < gw and row[c] == "#":
                    c += 1
                out.append(
                    f'<rect x="{x0 + (col + s) * u}" y="{y0 + r * u}" width="{(c - s) * u}" height="{u}"/>'
                )
        col += gw + 1
    return "".join(out)


def bubble_cells(fw, fh, tail=4):
    """Pixel speech bubble cells with 1-cell rounded corners and a stepped left tail."""
    left = tail + 1
    fill = {(c, r) for r in range(1, fh + 1) for c in range(left, left + fw)}
    fill -= {(left, 1), (left + fw - 1, 1), (left, fh), (left + fw - 1, fh)}
    rt = fh - 6
    for i in range(tail):
        fill |= {(c, rt + i) for c in range(left - 1 - i, left)}
    edge = {
        (c + dc, r + dr)
        for (c, r) in fill
        for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1))
    } - fill
    return fill, edge, left, rt + tail - 1


def cells_to_rects(cellset, x0, y0, col=None, u=U):
    rows = {}
    for c, r in cellset:
        rows.setdefault(r, []).append(c)
    fill = f' fill="{col}"' if col else ""
    out = []
    for r, cs in sorted(rows.items()):
        cs.sort()
        s = prev = cs[0]
        for c in cs[1:] + [None]:
            if c is not None and c == prev + 1:
                prev = c
                continue
            out.append(
                f'<rect x="{x0 + s * u}" y="{y0 + r * u}" width="{(prev - s + 1) * u}" height="{u}"{fill}/>'
            )
            if c is not None:
                s = prev = c
    return "".join(out)


# Future Rafi: GitHub renders README SVGs inside <img> with strict CSP that blocks external @import fonts, so WOFF2 MUST stay base64-inlined here 20/12/2026 00:58 || Swapped Share Tech Mono + JetBrains Mono out for Geist Mono + Geist so "RAFI-OS" never reads like "RAFI-05" and micro-labels stay crisp at 10.5px 20/12/2026 01:12
def load_fonts_css():
    return (
        "@font-face{font-family:GM;src:url(%s) format('woff2');font-weight:100 900}"
        "@font-face{font-family:GS;src:url(%s) format('woff2');font-weight:100 900}"
        % (
            inline_file("fonts/GeistMono-latin.woff2", "font/woff2"),
            inline_file("fonts/Geist-latin.woff2", "font/woff2"),
        )
    )


CSS_TEMPLATE = """
.lbl{font:600 11.5px GM,ui-monospace,Menlo,monospace;letter-spacing:.14em;fill:@ACCENT}
.k{font:500 10.5px GM,ui-monospace,Menlo,monospace;letter-spacing:.10em;fill:@ACCENT}
.v{font:400 13px GM,ui-monospace,Menlo,monospace;fill:@TEXT}
.cap{font:400 13.5px GS,system-ui,-apple-system,sans-serif;fill:@SOFT}
@keyframes breathe{0%,100%{transform:translateY(0)}50%{transform:translateY(-@PIXpx)}}
.br{animation:breathe 1.5s steps(1,end) infinite}
@keyframes wag{0%,100%{transform:rotate(-4deg)}50%{transform:rotate(6deg)}}
.tg{animation:wag 1.8s ease-in-out infinite}
.z{opacity:0;animation:z 1.5s ease-out infinite}
@keyframes z{0%{opacity:0;transform:translate(0,0)}25%{opacity:1}100%{opacity:0;transform:translate(12px,-30px)}}
@keyframes drift{from{transform:translateX(-10px)}to{transform:translateX(10px)}}
.cl{animation:drift 6.5s ease-in-out infinite alternate}
@keyframes tw{0%,100%{opacity:.35}50%{opacity:1}}
.st{animation:tw 2.8s steps(2,end) infinite}
@keyframes led{0%,100%{opacity:1}50%{opacity:.6}}
.ld{animation:led 2.2s ease-in-out infinite}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""

POP = "animation-timing-function:cubic-bezier(.3,1.5,.5,1)"
SPRING = "animation-timing-function:cubic-bezier(.3,1.6,.5,1)"
BOUNCE = "animation-timing-function:cubic-bezier(.3,0,.4,1)"
SWAY = "animation-timing-function:cubic-bezier(.45,0,.55,1)"
FALL = "animation-timing-function:cubic-bezier(.5,0,.9,.6)"
DUCK = "animation-timing-function:cubic-bezier(.5,0,.85,.4)"
OUT = "animation-timing-function:ease-out"
AWAY = "animation-timing-function:cubic-bezier(.55,0,1,.45)"


def draw(theme, st, fonts_css):
    W, H = 830, 330
    sx, sy, sw, sh = 28, 54, 470, 250
    ground = sy + sh
    P = GEO["pix"]
    hx, hy = sx + 22, ground - GEO["stand_h"] + 1
    mouth = (hx + GEO["mouth"][0], hy + GEO["mouth"][1])
    crown = hx + GEO["crown"][0]
    pivot = f"transform-origin:{crown:g}px {ground}px"
    tail_pivot = f"transform-origin:{hx + GEO['tail_pivot'][0]:g}px {hy + GEO['tail_pivot'][1]:g}px"
    # Napping position: only the pointed tuxedo ears & top of crown peek above the bottom bezel
    DOWN = GEO["stand_h"] - 6 * P

    # Storyboard timestamps (seconds inside 12s loop)
    T_WAKE, T_BUB, T_SHADES, T_HOP, T_OUT, T_SLEEP = 1.40, 2.35, 4.15, 6.80, 10.90, 11.30
    T_DOWN = T_SLEEP + 0.45
    FALLS = [(0.85, -36), (1.55, 42)]

    asleep = [(0, T_WAKE), (T_SLEEP, CYCLE)]
    awake = [(T_WAKE, T_SLEEP)]
    chatter = [(1.80, 2.04)] + [
        (t + 0.04 + j * 0.12, t + 0.04 + j * 0.12 + 0.085)
        for line in LINES
        for _, t, syll in line
        for j in range(syll)
    ]
    blinks = [(0, 1.62), (3.95, 4.07), (8.45, 8.57), (9.90, 10.02), (11.20, CYCLE)]
    happy = [(2.06, 2.50), (3.25, 3.80), (T_HOP, T_HOP + 0.72)]

    kf = {}

    def track(*stops):
        body = "".join(f"{t / CYCLE * 100:.3f}%{{{css}}}" for t, css in stops)
        return f"animation:{kf.setdefault(body, f'k{len(kf)}')} {CYCLE:g}s linear infinite"

    def shown(*spans):
        cuts = {0: 0}
        for a, b_ in spans:
            cuts[a] = 1
            if b_ < CYCLE:
                cuts[b_] = 0
        pts = sorted(cuts.items())
        pts.append((CYCLE, pts[-1][1]))
        return track(*[(t, f"opacity:{v};animation-timing-function:step-end") for t, v in pts])

    def between(spans):
        out, t = [], 0
        for a, b_ in sorted(spans):
            if a > t:
                out.append((t, a))
            t = max(t, b_)
        return out + ([(t, CYCLE)] if t < CYCLE else [])

    def ty(px, ease=""):
        return f"transform:translateY({px}px)" + (f";{ease}" if ease else "")

    def rot(deg, ease=""):
        return f"transform:rotate({deg}deg)" + (f";{ease}" if ease else "")

    css = CSS_TEMPLATE
    for k in ("accent", "text", "soft"):
        css = css.replace("@" + k.upper(), theme[k])
    css = css.replace("@PIX", str(P)).replace("\n", "")

    # Outer matte editorial card + header with phosphor status indicator
    notch = 6
    frame = (
        f"M{sx + notch} {sy}H{sx + sw - notch}V{sy + notch}H{sx + sw}V{sy + sh - notch}"
        f"H{sx + sw - notch}V{sy + sh}H{sx + notch}V{sy + sh - notch}H{sx}V{sy + notch}H{sx + notch}Z"
    )
    b = [
        f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="16" fill="{theme["card"]}" stroke="{theme["edge"]}"/>',
        f'<rect class="ld" x="28" y="29" width="7" height="7" fill="{theme["green"]}" shape-rendering="crispEdges"/>',
        '<text class="lbl" x="43" y="37">RAFI-OS<tspan opacity=".45"> // </tspan>COMMIT CAT</text>',
        f'<defs><pattern id="sd" width="16" height="16" patternUnits="userSpaceOnUse" x="{sx + 7}" y="{sy + 7}">'
        f'<rect width="2" height="2" fill="{SCREEN_DOT}"/></pattern>'
        f'<clipPath id="scr"><path d="{frame}"/></clipPath></defs>',
        f'<path d="{frame}" fill="{SCREEN_BG}"/>',
        f'<g clip-path="url(#scr)"><rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="url(#sd)"/>',
    ]

    # Subtle drifting pixel clouds and twinkling phosphor stars in the CRT sky
    cloud = {(i, j) for j, row in enumerate(CLOUDS) for i, ch in enumerate(row) if ch == "#"}
    for cx, cy, dl in [(sx + 24, sy + 16, 0), (sx + 340, sy + 12, -3.2)]:
        b.append(
            f'<g class="cl" style="animation-delay:{dl}s" shape-rendering="crispEdges">'
            f'{cells_to_rects(cloud, cx, cy, SCREEN_CLOUD, 5)}</g>'
        )
    for star_x, star_y, dl in [(sx + 162, sy + 20, 0.0), (sx + 258, sy + 30, -1.1), (sx + 440, sy + 215, -2.0)]:
        b.append(
            f'<rect class="st" style="animation-delay:{dl}s" x="{star_x}" y="{star_y}" '
            f'width="3" height="3" fill="{SCREEN_STAR}" shape-rendering="crispEdges"/>'
        )

    def commit_tile(t, dx, x, y):
        fall = track(
            (0, f"opacity:0;transform:translate({dx}px,-150px)"),
            (t, f"opacity:0;transform:translate({dx}px,-150px);{FALL}"),
            (t + 0.033, f"opacity:1;{FALL}"),
            (t + 0.4675, f"opacity:1;transform:translate(0,0);{FALL}"),
            (t + 0.55, "opacity:0;transform:translate(0,4px)"),
            (CYCLE, "opacity:0;transform:translate(0,4px)"),
        )
        return (
            f'<g style="opacity:0;{fall}" shape-rendering="crispEdges">'
            f'<rect x="{round(x - 7)}" y="{round(y - 14)}" width="14" height="14" fill="{TILE_FILL}"/>'
            f'<rect x="{round(x - 7)}" y="{round(y - 3)}" width="14" height="3" fill="{TILE_SHADE}"/>'
            f'<rect x="{round(x - 5)}" y="{round(y - 12)}" width="4" height="2" fill="{TILE_GLINT}"/></g>'
        )

    def plus_one(t, x, y):
        s = t + 0.47
        rise = track(
            (0, "opacity:0;transform:translateY(4px)"),
            (s, f"opacity:0;transform:translateY(4px);{OUT}"),
            (s + 0.18, f"opacity:1;{OUT}"),
            (s + 0.90, "opacity:0;transform:translateY(-22px)"),
            (CYCLE, "opacity:0;transform:translateY(-22px)"),
        )
        return (
            f'<g fill="{TILE_FILL}" shape-rendering="crispEdges" style="opacity:0;{rise}">'
            f'{pixword("+1", round(x), round(y) - 14, 2)}</g>'
        )

    # Floating pixel z's while napping
    zx, zy = round(crown + 22), ground - 38
    zs = "".join(
        f'<g class="z" style="animation-delay:{k * 0.5:.1f}s" fill="{TILE_FILL}" shape-rendering="crispEdges">'
        f'{pixword("z", zx + k * 4, zy - k * 5, 2)}</g>'
        for k in range(3)
    )
    b.append(f'<g style="opacity:0;{shown((0, T_WAKE - 0.25), (T_DOWN, CYCLE))}">{zs}</g>')

    # Tuxedo pixel cat motion tracks (movement, gentle sway, breathing, wagging tail, shades drop)
    def bumps(*ts):
        return [s for t in ts for s in ((t, ty(0, BOUNCE)), (t + 0.10, ty(-P, BOUNCE)), (t + 0.22, ty(0)))]

    moves = track(
        (0, ty(DOWN)),
        (T_WAKE, ty(DOWN, POP)),
        (T_WAKE + 0.50, ty(0)),
        (2.02, ty(0, BOUNCE)),
        (2.14, ty(-2 * P, BOUNCE)),
        (2.32, ty(0)),
        *bumps(2.55, 2.90, 3.25),
        (T_SHADES + 0.42, ty(0, BOUNCE)),
        (T_SHADES + 0.52, ty(P, BOUNCE)),
        (T_SHADES + 0.72, ty(0)),
        *bumps(4.95, 5.65, 6.20),
        (T_HOP, ty(0, BOUNCE)),
        (T_HOP + 0.24, ty(-5 * P, BOUNCE)),
        (T_HOP + 0.58, ty(0, BOUNCE)),
        (T_HOP + 0.72, ty(-2 * P, BOUNCE)),
        (T_HOP + 0.94, ty(0)),
        (T_SLEEP, ty(0, DUCK)),
        (T_DOWN, ty(DOWN)),
        (CYCLE, ty(DOWN)),
    )
    sway = track(
        (0, rot(0)),
        (2.45, rot(0, SWAY)),
        (2.74, rot(-2.5, SWAY)),
        (3.03, rot(2.5, SWAY)),
        (3.32, rot(-2.5, SWAY)),
        (3.61, rot(2.5, SWAY)),
        (3.90, rot(0)),
        (7.90, rot(0, SWAY)),
        (8.60, rot(-2, SWAY)),
        (9.30, rot(2, SWAY)),
        (10.00, rot(-2, SWAY)),
        (10.65, rot(0)),
        (CYCLE, rot(0)),
    )
    drop = track(
        (0, "opacity:0;" + ty(-84)),
        (T_SHADES, "opacity:0;" + ty(-84)),
        (T_SHADES + 0.001, "opacity:1;" + ty(-84, POP)),
        (T_SHADES + 0.45, "opacity:1;" + ty(0)),
        (T_DOWN, "opacity:1;" + ty(0)),
        (T_DOWN + 0.001, "opacity:0;" + ty(-84)),
        (CYCLE, "opacity:0;" + ty(-84)),
    )

    b.append(
        f'<g style="{moves}"><g style="{pivot};{sway}"><g class="br">'
        + f'<g class="tg" style="{tail_pivot}">{render_sprite(CAT_TAIL, hx, hy)}</g>'
        + render_sprite(CAT_BODY, hx, hy)
        + render_sprite(MOUTH_TALK, hx, hy, group_attrs=f'style="opacity:0;{shown(*chatter)}"')
        + f'<g style="{drop}">{render_sprite(SHADES_LENSES, hx, hy, group_attrs="fill-opacity=\".48\"")}</g>'
        + render_sprite(EYES_OPEN, hx, hy, group_attrs=f'style="{shown(*between(blinks + happy))}"')
        + render_sprite(EYES_HAPPY, hx, hy, group_attrs=f'style="opacity:0;{shown(*happy)}"')
        + render_sprite(EYES_BLINK, hx, hy, group_attrs=f'style="opacity:0;{shown(*blinks)}"')
        + f'<g style="{drop}">{render_sprite(SHADES_FRAME, hx, hy)}</g>'
        + "</g></g></g>"
    )

    # Commit #1 wakes the cat; Commit #2 drops into its open mouth
    t1, dx1 = FALLS[0]
    t2, dx2 = FALLS[1]
    b.append(commit_tile(t1, dx1, crown + 114, ground - 2))
    b.append(commit_tile(t2, dx2, mouth[0], mouth[1]))
    b.append(plus_one(t1, crown + 124, ground - 24))
    b.append(plus_one(t2, mouth[0] + 34, mouth[1] - 12))
    b.append("</g>")

    # Pixel speech bubble popping in word-by-word with hard pixel shadow
    widths = [sum(wordw(w) for w, _, _ in line) + SPACE * (len(line) - 1) for line in LINES]
    padx, padt, padb = 4, 4, 2
    fw = max(widths) + 2 * padx
    fh = padt + PITCH * (len(LINES) - 1) + 9 + padb
    fill, edge, left, tip_row = bubble_cells(fw, fh)
    bw = (left + fw + 1) * U
    bx, by = sx + sw - 12 - bw, sy + 28
    wx, wy = bx + (left + padx) * U, by + (1 + padt) * U

    words = []
    for k, line in enumerate(LINES):
        col = 0
        for w, t, _ in line:
            pop = track(
                (0, "opacity:0;transform:translateY(6px)"),
                (t, f"opacity:0;transform:translateY(6px);{SPRING}"),
                (t + 0.24, "opacity:1;transform:translateY(0)"),
                (CYCLE, "opacity:1;transform:translateY(0)"),
            )
            color = BUBBLE_ACCENT if w == "rafi" else BUBBLE_INK
            words.append(
                f'<g fill="{color}" style="{pop}">{pixword(w, wx + col * U, wy + k * PITCH * U)}</g>'
            )
            col += wordw(w) + SPACE

    bub = track(
        (0, "opacity:0;transform:scale(.25)"),
        (T_BUB, f"opacity:0;transform:scale(.25);{POP}"),
        (T_BUB + 0.36, "opacity:1;transform:scale(1)"),
        (T_OUT, f"opacity:1;transform:scale(1);{AWAY}"),
        (T_OUT + 0.22, "opacity:0;transform:scale(.25)"),
        (CYCLE, "opacity:0;transform:scale(.25)"),
    )
    b.append(
        f'<g style="transform-origin:{bx + 2 * U}px {by + tip_row * U}px;{bub}" shape-rendering="crispEdges">'
        f'<g fill="{BUBBLE_SHADOW}" fill-opacity=".6">{cells_to_rects(fill | edge, bx + U, by + U)}</g>'
        f'{cells_to_rects(fill, bx, by, BUBBLE_BG)}{cells_to_rects(edge, bx, by, BUBBLE_INK)}{"".join(words)}</g>'
    )
    b.append(f'<path d="{frame}" fill="none" stroke="{theme["bezel"]}" stroke-width="3" shape-rendering="crispEdges"/>')

    # Right-hand reactive stats panel (exact balanced right margin)
    rx, vx = sx + sw + 34, sx + sw + 34 + 118
    rows = [
        ("MOOD", None),
        ("FED THIS WEEK", plural(st["week"], "contribution")),
        ("STREAK", plural(st["streak"], "day")),
        ("AGE", plural(st["age"], "day")),
    ]
    for j, (k, v) in enumerate(rows):
        y = 92 + j * 28
        b.append(f'<text class="k" x="{rx}" y="{y}">{k}</text>')
        if v:
            b.append(f'<text class="v" x="{vx}" y="{y}">{v}</text>')
    b.append(f'<text class="v" x="{vx}" y="92" style="opacity:0;{shown(*asleep)}">napping</text>')
    b.append(f'<text class="v" x="{vx}" y="92" style="{shown(*awake)}">{st["mood"]}</text>')

    # Reactive 10-block ENERGY meter: base blocks always lit; +3 animated blocks charge on commit catch & hop
    ey = 92 + 4 * 28
    b.append(f'<text class="k" x="{rx}" y="{ey}">ENERGY</text>')
    base = st["base_energy"]
    charge_times = [FALLS[0][0] + 0.47, FALLS[1][0] + 0.47, T_HOP + 0.24]
    fills = {base + idx: t for idx, t in enumerate(charge_times) if base + idx < 10}
    for s in range(10):
        x = vx + s * 15
        b.append(
            f'<rect x="{x + 0.5:g}" y="{ey - 9.5:g}" width="11" height="11" fill="none" stroke="{theme["empty"]}"/>'
        )
        if s < base:
            b.append(f'<rect x="{x}" y="{ey - 10}" width="12" height="12" fill="{theme["green"]}"/>')
        elif s in fills:
            b.append(
                f'<rect style="{shown((fills[s], T_SLEEP))}" x="{x}" y="{ey - 10}" '
                f'width="12" height="12" fill="{theme["green"]}"/>'
            )

    b.append(f'<text class="cap" x="{rx}" y="{sy + sh - 34}">eats my commits to stay awake</text>')
    b.append(f'<text class="cap" x="{rx}" y="{sy + sh - 12}">no commits, it naps</text>')

    title = (
        f"rafi-os commit cat: a tuxedo pixel cat wakes up when commits drop in, puts on electric-blue shades, "
        f"and says hi, i'm rafi, i build apps, tools and games. mood is {st['mood']}, fed "
        f"{plural(st['week'], 'contribution')} this week on a {plural(st['streak'], 'day')} streak"
    )
    keyframes = "".join(f"@keyframes {name}{{{body}}}" for body, name in kf.items())
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'role="img" aria-label="{title}"><title>{title}</title>'
        f'<style>{fonts_css}{css}{keyframes}</style>{"".join(b)}</svg>'
    )


def main():
    verify_grids()
    st = compute_stats(calendar())
    fonts_css = load_fonts_css()
    for name, theme in THEMES.items():
        out_path = os.path.join(HERE, f"pet-{name}.svg")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(draw(theme, st, fonts_css))
    print(
        f"week={st['week']} streak={st['streak']} age={st['age']}d "
        f"mood={st['mood']} energy={st['base_energy']}+3/10"
    )


if __name__ == "__main__":
    main()
