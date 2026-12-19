"""Pixel-art sprite grids, pixel font glyphs, and SVG rect compiler for the rafi-os commit cat."""

# Pixel scale: 1 sprite pixel = 6x6 SVG display pixels (36x39 grid, bottom 6 rows sit below bezel so hops never expose a cropped edge)
PIX = 6
GRID_W = 36
GRID_H = 39
STAND_H = 33 * PIX

# Coordinates in sprite pixel units (multiplied by PIX during SVG composition)
GEO = {
    "pix": PIX,
    "width": GRID_W * PIX,
    "height": STAND_H,
    "stand_h": STAND_H,
    "mouth": (18.0 * PIX, 17.5 * PIX),
    "crown": (18.0 * PIX, 0.0),
    "tail_pivot": (4.5 * PIX, 29.0 * PIX),
}

# Tuxedo / white pixel cat palette tuned to pop sharply against the dark #0B120E CRT screen.
PALETTE = {
    "K": "#0D131A",  # crisp dark ink outline
    "T": "#253143",  # tuxedo charcoal-slate fur
    "H": "#425570",  # tuxedo fur rim highlight so dark ears & jacket stay readable on dark CRT
    "W": "#F8FAFC",  # snow-white face blaze, cheeks, bib, paws, tail tip
    "S": "#D4DFEC",  # cool white shadow (underside cheeks, chin, paws)
    "U": "#CBD5E1",  # light silver whiskers visible against dark CRT screen
    "P": "#F472B6",  # soft pink inner ear & nose
    "B": "#FDA4AF",  # cheek blush & tongue
    "M": "#E11D48",  # open mouth interior
    "C": "#2563EB",  # electric-blue collar band
    "G": "#4ADE80",  # phosphor-green rafi-os collar bell
    "F": "#0F172A",  # pixel shades dark frame
    "E": "#3B82F6",  # electric-blue shades brow rim & lens tint
    "L": "#93C5FD",  # shades cyan-blue specular highlight
}

# Left half (18 columns, indices 0..17) of the symmetric tuxedo cat body, mirrored to 36 columns.
_BODY_LEFT = [
    "........KK........",  # 00 ear tips
    ".......KHHK.......",  # 01 ear tip highlight
    "......KHTTTK......",  # 02 upper ear
    "......KHTPTTK.....",  # 03 inner pink ear start
    ".....KHTPPTTTK....",  # 04 inner pink ear
    ".....KHTPPTTKKKKKK",  # 05 crown top outline
    ".....KHTPTTTTHHHHT",  # 06 tuxedo crown highlight
    ".....KHTTTTTTTTTWW",  # 07 forehead with tuxedo blaze peak
    ".....KHTTTTTTTWWWW",  # 08 tuxedo mask angles out
    ".....KHTTTTTWWWWWW",  # 09 mask frames eyes
    "....KHTTTWWWWWWWWW",  # 10 upper temple + white brow
    "....KHTTWWWWWWWWWW",  # 11 eye band 1
    "....KHTWWWWWWWWWWW",  # 12 eye band 2
    "..UUKWWWWWWWWWWWWW",  # 13 upper whisker + bright cheek
    "....KWWWWWWWWWWWWW",  # 14 lower eye band
    "..UUKWBBWWWWWWWWWP",  # 15 lower whisker + rosy blush + pink nose (cols 17-18)
    "....KWWSSWWWWWKWWK",  # 16 cat :3 smile corners (cols 14, 21) & center cleft (17, 18)
    "....KWWSSWWWWWKKWW",  # 17 wait: smile troughs at cols 15-16 & 19-20 -> fixed below
    ".....KSSWWWWWWWWWW",  # 18 chin shadow
    "......KKKSSWWWWWWW",  # 19 jawline
    ".....KHTKCCCCCCCCG",  # 20 electric-blue collar + glowing green bell
    "....KHTTTKKKWWWWGG",  # 21 tuxedo shoulders + white bib + bell bottom
    "....KHTTTTTKWWWWWW",  # 22 tuxedo jacket + white chest bib
    "...KHTTTKKKWWWWWWW",  # 23 raised front paws top outline
    "...KHTTKWWWKWWWWWW",  # 24 cute white front paws
    "...KHTTKWWWKWWWWWW",  # 25 front paws
    "...KHTTKSSSKWWWWWW",  # 26 paw underside shading
    "...KHTTTKKKWWWWWWW",  # 27 paw bottom outline
    "...KHTTTTTKWWWWWWW",  # 28 lower tuxedo jacket & bib
    "...KHTTTTTKWWWWWWW",  # 29
    "...KHTTTTTKSSWWWWW",  # 30 subtle lower bib shadow
    "...KHTTTTTKSSWWWWW",  # 31
    "...KHTTTTTKSSWWWWW",  # 32 flush with CRT screen floor at rest
    "...KHTTTTTKSSWWWWW",  # 33 extra skirt rows revealed only during celebratory hop
    "...KHTTTTTKSSWWWWW",  # 34
    "...KHTTTTTKSSWWWWW",  # 35
    "...KHTTTTTKSSWWWWW",  # 36
    "...KHTTTTTKSSWWWWW",  # 37
    "...KHTTTTTKSSWWWWW",  # 38
]
# Fix row 16 & 17 so the cat `:3` / `w` smile sits crisply centered under the pink nose (cols 17-18).
_BODY_LEFT[16] = "....KWSSWWWWWWKWWK"  # col 14=K (smile corner), col 17=K (center cleft)
_BODY_LEFT[17] = "....KWWSSWWWWWWKKW"  # cols 15-16=K (smile trough), col 17=W

CAT_BODY = [row + row[::-1] for row in _BODY_LEFT]

# Separate wagging tail on the left side (rendered behind CAT_BODY so it tucks cleanly behind the hip).
CAT_TAIL = [
    "....................................",  # 00
    "....................................",  # 01
    "....................................",  # 02
    "....................................",  # 03
    "....................................",  # 04
    "....................................",  # 05
    "....................................",  # 06
    "....................................",  # 07
    "....................................",  # 08
    "....................................",  # 09
    "....................................",  # 10
    "....................................",  # 11
    "....................................",  # 12
    "....................................",  # 13
    "....................................",  # 14
    "....................................",  # 15
    "....................................",  # 16
    "....................................",  # 17
    ".KK.................................",  # 18 tail tip outline
    "KWWK................................",  # 19 bright white tail tip
    "KWWK................................",  # 20
    "KHTK................................",  # 21 tuxedo tail curve
    ".KHTK...............................",  # 22
    ".KHTK...............................",  # 23
    ".KHTK...............................",  # 24
    "..KHTK..............................",  # 25
    "..KHTTK.............................",  # 26
    "...KHTTK............................",  # 27
    "...KHTTT............................",  # 28
    "....KTTT............................",  # 29 joins tuxedo hip
    "....................................",  # 30
    "....................................",  # 31
    "....................................",  # 32
    "....................................",  # 33
    "....................................",  # 34
    "....................................",  # 35
    "....................................",  # 36
    "....................................",  # 37
    "....................................",  # 38
]


def _blank():
    return [["." for _ in range(GRID_W)] for _ in range(GRID_H)]


def _stamp(grid, r0, c0, patch):
    for dr, row in enumerate(patch):
        for dc, ch in enumerate(row):
            if ch != ".":
                grid[r0 + dr][c0 + dc] = ch


def _finalize(grid):
    return ["".join(r) for r in grid]


# Expressive eye overlays (rows 11..14, left eye cols 10..13, right eye cols 22..25)
_g = _blank()
_EYE_OPEN = [
    ".KK.",
    "KWKK",
    "KKKK",
    ".KW.",
]
_stamp(_g, 11, 10, _EYE_OPEN)
_stamp(_g, 11, 22, _EYE_OPEN)
EYES_OPEN = _finalize(_g)

_g = _blank()
_EYE_BLINK = [
    "....",
    "....",
    "KKKK",
    "....",
]
_stamp(_g, 11, 10, _EYE_BLINK)
_stamp(_g, 11, 22, _EYE_BLINK)
EYES_BLINK = _finalize(_g)

_g = _blank()
_EYE_HAPPY = [
    ".KK.",
    "K..K",
    "....",
    "....",
]
_stamp(_g, 11, 10, _EYE_HAPPY)
_stamp(_g, 11, 22, _EYE_HAPPY)
EYES_HAPPY = _finalize(_g)

# Open talking / commit-catching mouth overlay (covers closed :3 smile on rows 16..19)
_g = _blank()
_stamp(_g, 16, 14, [
    "WWKKKKWW",
    "WKMMMMKW",
    "WWKBBKWW",
    "WWWKKWWW",
])
MOUTH_TALK = _finalize(_g)

# Translucent electric-blue lenses (drawn behind eyes so blinks & ^ ^ stay visible through the tint)
_g = _blank()
_LENS = [
    "EEEEEE",
    "EEEEEE",
    "EEEEEE",
    "EEEEEE",
]
_stamp(_g, 11, 9, _LENS)
_stamp(_g, 11, 21, _LENS)
SHADES_LENSES = _finalize(_g)

# Crisp pixel shades frame + subtle corner glare (drawn in front of eyes)
_g = _blank()
_stamp(_g, 10, 7, [
    ".EEEEEEEE....EEEEEEEE.",
    "FFL.....FFFFFFL.....FF",
    ".F......F....F......F.",
    ".F......F....F......F.",
    ".F.....LF....F.....LF.",
    "..FFFFFF......FFFFFF..",
])
SHADES_FRAME = _finalize(_g)

# Subtle background clouds for the dark CRT sky (pixel art, 6px scale)
CLOUDS = [
    "...##...",
    ".#####..",
    "########",
]

# 9-row pixel font for the speech bubble: 2 ascender, 5 x-height, 2 descender
GLYPHS = {
    "a": ["....", "....", ".##.", "...#", ".###", "#..#", ".###", "....", "...."],
    "b": ["#...", "#...", "###.", "#..#", "#..#", "#..#", "###.", "....", "...."],
    "c": ["....", "....", ".###", "#...", "#...", "#...", ".###", "....", "...."],
    "d": ["...#", "...#", ".###", "#..#", "#..#", "#..#", ".###", "....", "...."],
    "e": ["....", "....", ".##.", "#..#", "####", "#...", ".###", "....", "...."],
    "f": [".##.", "#...", "###.", "#...", "#...", "#...", "#...", "....", "...."],
    "g": ["....", "....", ".###", "#..#", "#..#", "#..#", ".###", "...#", ".##."],
    "h": ["#...", "#...", "###.", "#..#", "#..#", "#..#", "#..#", "....", "...."],
    "i": ["#", ".", "#", "#", "#", "#", "#", ".", "."],
    "j": ["..#", "...", "..#", "..#", "..#", "..#", "..#", "#.#", ".#."],
    "k": ["#...", "#...", "#..#", "#.#.", "##..", "#.#.", "#..#", "....", "...."],
    "l": ["#.", "#.", "#.", "#.", "#.", "#.", ".#", "..", ".."],
    "m": [".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#", ".....", "....."],
    "n": ["....", "....", "###.", "#..#", "#..#", "#..#", "#..#", "....", "...."],
    "o": ["....", "....", ".##.", "#..#", "#..#", "#..#", ".##.", "....", "...."],
    "p": ["....", "....", "###.", "#..#", "#..#", "#..#", "###.", "#...", "#..."],
    "q": ["....", "....", ".###", "#..#", "#..#", "#..#", ".###", "...#", "...#"],
    "r": ["....", "....", "#.##", "##..", "#...", "#...", "#...", "....", "...."],
    "s": ["....", "....", ".###", "#...", ".##.", "...#", "###.", "....", "...."],
    "t": ["...", ".#.", "###", ".#.", ".#.", ".#.", ".##", "...", "..."],
    "u": ["....", "....", "#..#", "#..#", "#..#", "#..#", ".###", "....", "...."],
    "v": ["....", "....", "#..#", "#..#", "#..#", ".##.", ".##.", "....", "...."],
    "w": [".....", ".....", "#...#", "#...#", "#.#.#", "#.#.#", ".#.#.", ".....", "....."],
    "x": ["....", "....", "#..#", ".##.", ".##.", "#..#", "#..#", "....", "...."],
    "y": ["....", "....", "#..#", "#..#", "#..#", "#..#", ".###", "...#", "###."],
    "z": ["....", "....", "####", "...#", "..#.", ".#..", "####", "....", "...."],
    "&": [".##..", "#..#.", ".##..", "#.#.#", "#..#.", "#..#.", ".##.#", ".....", "....."],
    "+": [".....", ".....", "..#..", "..#..", "#####", "..#..", "..#..", ".....", "....."],
    "1": [".#.", "##.", ".#.", ".#.", ".#.", ".#.", "###", "...", "..."],
    ",": [".", ".", ".", ".", ".", ".", "#", "#", "."],
    "'": ["#", "#", ".", ".", ".", ".", ".", ".", "."],
    ".": [".", ".", ".", ".", ".", ".", "#", ".", "."],
    "-": ["...", "...", "...", "...", "###", "...", "...", "...", "..."],
}


def render_sprite(grid, x0, y0, pix=PIX, palette=PALETTE, group_attrs=""):
    """Compile a character pixel grid into run-length-encoded SVG rects grouped by color."""
    by_color = {}
    for r, row in enumerate(grid):
        c, n = 0, len(row)
        while c < n:
            ch = row[c]
            if ch == "." or ch not in palette:
                c += 1
                continue
            s = c
            while c < n and row[c] == ch:
                c += 1
            by_color.setdefault(palette[ch], []).append(
                f'<rect x="{x0 + s * pix:g}" y="{y0 + r * pix:g}" width="{(c - s) * pix:g}" height="{pix:g}"/>'
            )
    parts = [f'<g fill="{col}">{"".join(rs)}</g>' for col, rs in by_color.items()]
    inner = "".join(parts)
    if group_attrs:
        return f'<g {group_attrs} shape-rendering="crispEdges">{inner}</g>'
    return f'<g shape-rendering="crispEdges">{inner}</g>'


def verify_grids():
    """Sanity-check that all sprite grids match exact GRID_W x GRID_H dimensions."""
    for name, grid in (
        ("CAT_BODY", CAT_BODY),
        ("CAT_TAIL", CAT_TAIL),
        ("EYES_OPEN", EYES_OPEN),
        ("EYES_BLINK", EYES_BLINK),
        ("EYES_HAPPY", EYES_HAPPY),
        ("MOUTH_TALK", MOUTH_TALK),
        ("SHADES_LENSES", SHADES_LENSES),
        ("SHADES_FRAME", SHADES_FRAME),
    ):
        assert len(grid) == GRID_H, f"{name} height {len(grid)} != {GRID_H}"
        for idx, row in enumerate(grid):
            assert len(row) == GRID_W, f"{name} row {idx} width {len(row)} != {GRID_W}"
