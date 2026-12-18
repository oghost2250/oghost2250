#!/usr/bin/env python3
"""Build the animated SVG pieces of the profile README from a portrait image.

Usage: python3 scripts/build_assets.py [path/to/portrait.png]

The portrait is turned into a hard two-tone pixel mark: cells above a luminance
threshold are drawn, everything else stays background. No gradients, so the
shape still reads at the size GitHub displays it (~200 px).

Writes assets/hero-{dark,light}.svg, about-{dark,light}.svg,
stack-{dark,light}.svg, projects-{dark,light}.svg
"""
import os, sys
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(HERE, "assets")
PORTRAIT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ASSETS, "portrait.png")

# Fractional crop of the source that frames the Ghost head (tuned on the logo).
PORTRAIT_CROP = (0.2065, 0.0109, 0.7717, 0.5761)
PORTRAIT_COLS = 44
PORTRAIT_HI = 150   # bright tone: the lit planes of the mask
PORTRAIT_LO = 90    # mid tone: the outline and shadow detail

THEMES = {
    "dark": dict(bg="#0d1117", grid="#161b22", p1="#e9d5ff", p2="#c084fc",
                 p3="#a855f7", p4="#7c3aed", p5="#4c1d95", text="#c9d1d9",
                 muted="#8b949e", accent="#a855f7", panel="#161b22",
                 border="#30363d", hot="#f5d0fe"),
    "light": dict(bg="#ffffff", grid="#f6f8fa", p1="#4c1d95", p2="#6d28d9",
                  p3="#7c3aed", p4="#a855f7", p5="#ddd6fe", text="#1f2328",
                  muted="#59636e", accent="#7c3aed", panel="#f6f8fa",
                  border="#d0d7de", hot="#3b0764"),
}

MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,monospace"

FONT = {
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    " ": ["00000"] * 7,
}

STYLE = """<style>
.c{{opacity:0;animation:pop .34s ease-out both;transform-box:fill-box;transform-origin:center}}
.t{{opacity:0;animation:fade .55s ease-out both}}
.d{{transform:scaleX(0);transform-box:fill-box;transform-origin:left;animation:draw .5s ease-out both}}
.cur{{animation:blink 1.1s steps(1,end) infinite}}
@keyframes pop{{from{{opacity:0;transform:scale(.12)}}to{{opacity:1;transform:scale(1)}}}}
@keyframes fade{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:translateY(0)}}}}
@keyframes draw{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
@keyframes blink{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}}
text{{font-family:{mono}}}
</style>""".format(mono=MONO)


def despeckle(grid, keep_neighbors=1):
    n = len(grid)
    out = [row[:] for row in grid]
    for y in range(n):
        for x in range(n):
            if not grid[y][x]:
                continue
            nb = 0
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                yy, xx = y + dy, x + dx
                if 0 <= yy < n and 0 <= xx < n and grid[yy][xx]:
                    nb += 1
            if nb <= keep_neighbors:
                out[y][x] = False
    return out


def portrait_mask(path, cols=PORTRAIT_COLS, crop=PORTRAIT_CROP):
    """Two hard tones, no gradient: bright cells and outline cells."""
    im = Image.open(path).convert("L")
    w, h = im.size
    box = (int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h))
    small = im.crop(box).resize((cols, cols), Image.BOX)
    hi = [[small.getpixel((x, y)) >= PORTRAIT_HI for x in range(cols)] for y in range(cols)]
    hi = despeckle(hi)
    lo = [[small.getpixel((x, y)) >= PORTRAIT_LO and not hi[y][x] for x in range(cols)] for y in range(cols)]
    lo = despeckle(lo, 0)
    return hi, lo


def rect(x, y, w, h, fill, delay, rx=2):
    return ('<rect class="c" x="%d" y="%d" width="%d" height="%d" rx="%d" fill="%s" '
            'style="animation-delay:%.2fs"/>' % (x, y, w, h, rx, fill, delay))


def wordmark_cells(text, scale, x0, y0):
    out = []
    cx = x0
    for li, ch in enumerate(text.upper()):
        rows = FONT.get(ch)
        if rows is None:
            raise SystemExit("no glyph for %r" % ch)
        for r, row in enumerate(rows):
            for c, bit in enumerate(row):
                if bit == "1":
                    out.append((cx + c * scale, y0 + r * scale, li, r * 5 + c))
        cx += (len(rows[0]) + 1) * scale
    return out


def hero(theme, mask):
    hi_mask, lo_mask = mask
    c = THEMES[theme]
    cols = len(hi_mask)
    CW = 5
    PW = cols * CW
    W, H = 880, 272
    px, py = 0, 28
    s = 19
    wm_x = px + PW + 34
    wm_y = 46
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img" aria-label="GHOST, Shadow Labs">' % (W, H, W, H),
             '<rect width="%d" height="%d" fill="%s"/>' % (W, H, c["bg"]),
             '<defs><pattern id="pg" width="%d" height="%d" patternUnits="userSpaceOnUse">'
             '<rect width="%d" height="%d" fill="%s"/></pattern></defs>' % (CW, CW, CW - 1, CW - 1, c["grid"]),
             STYLE,
             '<rect x="%d" y="%d" width="%d" height="%d" fill="url(#pg)"/>' % (px, py, PW, PW)]
    for grid, colour in ((lo_mask, c["p4"]), (hi_mask, c["p1"] if theme == "dark" else c["hot"])):
        for y, row in enumerate(grid):
            for x, on in enumerate(row):
                if not on:
                    continue
                d = 0.05 + (x + y) * 0.016
                parts.append(rect(px + x * CW, py + y * CW, CW - 1, CW - 1, colour, d, rx=1))
    for (x, y, li, ci) in wordmark_cells("GHOST", s, wm_x, wm_y):
        d = 0.9 + li * 0.42 + ci * 0.006
        parts.append(rect(x, y, s - 2, s - 2, c["accent"], d, rx=3))
    parts.append('<text class="t" x="%d" y="%d" font-size="15" fill="%s" style="animation-delay:1.6s">$ whoami</text>'
                 % (wm_x, wm_y - 16, c["muted"]))
    parts.append('<rect class="cur" x="%d" y="%d" width="9" height="16" fill="%s"/>'
                 % (wm_x + int(len("$ whoami") * 9.0) + 6, wm_y - 28, c["accent"]))
    parts.append('<text class="t" x="%d" y="%d" font-size="17" fill="%s" style="animation-delay:2.2s">'
                 'Full-stack developer &#183; websites &amp; Discord bots</text>' % (wm_x, wm_y + 7 * s + 34, c["text"]))
    parts.append('<text class="t" x="%d" y="%d" font-size="15" fill="%s" style="animation-delay:2.5s">'
                 'Shadow Labs &#183; Giza, Egypt</text>' % (wm_x, wm_y + 7 * s + 60, c["muted"]))
    parts.append("</svg>")
    return "\n".join(parts)


def about(theme):
    c = THEMES[theme]
    W = 880
    head = "omar@shadowlabs ~ % about"
    items = [
        ["Runs Shadow Labs, a one-person studio building websites and Discord bots for",
         "shops, clinics and restaurants."],
        ["Ships full products: Next.js + TypeScript, Prisma + Postgres, deployed on Vercel."],
        ["Zewail City student in Giza, Egypt. Works with clients in Arabic and English."],
        ["Currently building cody, a free coding-learning platform for students."],
        ["Open to remote work with international clients."],
    ]
    line_h = 25
    body_lines = sum(len(i) for i in items)
    H = 52 + 30 + body_lines * line_h + 18
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img" aria-label="about">' % (W, H, W, H),
             '<rect width="%d" height="%d" fill="%s"/>' % (W, H, c["bg"]),
             STYLE,
             '<rect x="0.5" y="0.5" width="%d" height="%d" rx="10" fill="%s" stroke="%s"/>' % (W - 1, H - 1, c["panel"], c["border"])]
    for i, col in enumerate([c["p4"], c["p3"], c["p2"]]):
        parts.append('<circle cx="%d" cy="24" r="5" fill="%s"/>' % (24 + i * 18, col))
    parts.append('<text class="t" x="24" y="%d" font-size="15" fill="%s" style="animation-delay:.15s">%s</text>'
                 % (52, c["accent"], head))
    parts.append('<rect class="cur" x="%d" y="%d" width="9" height="16" fill="%s"/>'
                 % (24 + int(len(head) * 9.0) + 6, 40, c["accent"]))
    y = 52 + 30
    d = 0.35
    for item in items:
        for j, line in enumerate(item):
            marker = "&#9656;" if j == 0 else ""
            parts.append('<text class="t" x="24" y="%d" font-size="15" fill="%s" style="animation-delay:%.2fs">%s%s</text>'
                         % (y, c["text"], d, (marker + " ") if marker else "\u00a0\u00a0\u00a0", line))
            d += 0.12
            y += line_h
    parts.append("</svg>")
    return "\n".join(parts)


def stack(theme):
    c = THEMES[theme]
    W = 880
    chips = ["TypeScript", "JavaScript", "Next.js", "React", "Tailwind CSS", "Node.js",
             "discord.js", "Prisma", "PostgreSQL", "Neon", "Vercel", "Python", "Git",
             "HTML / CSS"]
    fs = 14
    ch_w = 8.1
    rows, cur, cur_w = [], [], 0
    for ch in chips:
        w = int(len(ch) * ch_w) + 30
        if cur_w + w > W - 8 and cur:
            rows.append(cur)
            cur, cur_w = [], 0
        cur.append((ch, w))
        cur_w += w + 10
    rows.append(cur)
    H = 34 + len(rows) * 52
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img" aria-label="stack">' % (W, H, W, H),
             '<rect width="%d" height="%d" fill="%s"/>' % (W, H, c["bg"]),
             STYLE,
             '<text class="t" x="0" y="18" font-size="14" fill="%s" style="animation-delay:.1s">omar@shadowlabs ~ %% stack</text>' % c["accent"],
             '<rect class="cur" x="%d" y="6" width="9" height="15" fill="%s"/>' % (int(len("omar@shadowlabs ~ % stack") * 8.4) + 6, c["accent"])]
    y = 34
    d = 0.25
    for row in rows:
        x = 0
        for ch, w in row:
            parts.append('<rect class="c" x="%d" y="%d" width="%d" height="38" rx="8" fill="%s" stroke="%s" style="animation-delay:%.2fs"/>'
                         % (x, y, w, c["panel"], c["border"], d))
            parts.append('<text class="t" x="%d" y="%d" font-size="%d" fill="%s" style="animation-delay:%.2fs">%s</text>'
                         % (x + 15, y + 25, fs, c["text"], d + 0.05, ch))
            x += w + 10
            d += 0.06
        y += 52
    parts.append("</svg>")
    return "\n".join(parts)


PROJECTS = [
    ("01", "Shadow Labs", "studio site: multi-step order form with live pricing", "Next.js", "live"),
    ("02", "Midterm Finder", "Zewail City midterm date, time and room by student ID", "JavaScript", "live"),
    ("03", "CyberGuard", "studio site for custom Discord bot development", "HTML", "live"),
    ("04", "Campus Dashboard", "multi-tenant student and developer dashboard", "TypeScript", "repo"),
    ("05", "GuardBot Portfolio", "portfolio for a Discord guard bot specialist", "HTML", "repo"),
]


def projects(theme):
    c = THEMES[theme]
    W = 880
    row_h = 58
    top = 40
    H = top + len(PROJECTS) * row_h + 14
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img" aria-label="projects">' % (W, H, W, H),
             '<rect width="%d" height="%d" fill="%s"/>' % (W, H, c["bg"]),
             STYLE,
             '<text class="t" x="0" y="18" font-size="14" fill="%s" style="animation-delay:.05s">omar@shadowlabs ~ %% projects</text>' % c["accent"],
             '<rect class="cur" x="%d" y="6" width="9" height="15" fill="%s"/>' % (int(len("omar@shadowlabs ~ % projects") * 8.4) + 6, c["accent"])]
    y = top
    for i, (idx, name, desc, lang, tag) in enumerate(PROJECTS):
        d = 0.15 + i * 0.18
        parts.append('<rect class="d" x="0" y="%d" width="%d" height="1" fill="%s" style="animation-delay:%.2fs"/>'
                     % (y - 12, W, c["border"], d))
        parts.append('<text class="t" x="0" y="%d" font-size="12" fill="%s" style="animation-delay:%.2fs">%s</text>'
                     % (y + 12, c["muted"], d + 0.05, idx))
        parts.append('<text class="t" x="34" y="%d" font-size="15" font-weight="600" fill="%s" style="animation-delay:%.2fs">%s</text>'
                     % (y + 12, c["p1"], d + 0.08, name))
        parts.append('<text class="t" x="34" y="%d" font-size="13" fill="%s" style="animation-delay:%.2fs">%s</text>'
                     % (y + 33, c["muted"], d + 0.12, desc))
        parts.append('<text class="t" x="%d" y="%d" font-size="12" fill="%s" text-anchor="end" style="animation-delay:%.2fs">%s</text>'
                     % (W - 84, y + 12, c["p2"], d + 0.15, lang))
        parts.append('<text class="t" x="%d" y="%d" font-size="12" fill="%s" text-anchor="end" style="animation-delay:%.2fs">%s</text>'
                     % (W - 4, y + 12, c["muted"], d + 0.18, tag))
        y += row_h
    parts.append("</svg>")
    return "\n".join(parts)


def main():
    mask = portrait_mask(PORTRAIT)
    os.makedirs(ASSETS, exist_ok=True)
    for theme in ("dark", "light"):
        open(os.path.join(ASSETS, "hero-%s.svg" % theme), "w").write(hero(theme, mask))
        open(os.path.join(ASSETS, "about-%s.svg" % theme), "w").write(about(theme))
        open(os.path.join(ASSETS, "stack-%s.svg" % theme), "w").write(stack(theme))
        open(os.path.join(ASSETS, "projects-%s.svg" % theme), "w").write(projects(theme))
    hi, lo = mask
    print("wrote hero/about/stack/projects for dark and light from", PORTRAIT,
          "(%d bright + %d outline cells)" % (sum(sum(1 for c in r if c) for r in hi),
                                              sum(sum(1 for c in r if c) for r in lo)))


if __name__ == "__main__":
    main()
