"""Hero illustration: colored startup tiles drift right and become checked rows
in one big platform panel (a feature list). Usage: hero.py OUT.png"""
import math
import random
import sys

from PIL import Image, ImageDraw, ImageFont

LEFT_LABEL = "LLM startups"
LEFT_NOTE = "(total raised: $XXX bln)"
PANEL_TITLE = "Frontier lab release notes"
PANEL_SUB = "New in this version"
FONT = "/System/Library/Fonts/HelveticaNeue.ttc"

W, H, S = 2400, 1000, 2  # output size, supersampling factor
BG = (239, 233, 223)
NAVY = (20, 45, 85)
ROW = (52, 78, 120)
BAR = (92, 116, 156)
COLORS = [(217, 115, 78), (226, 176, 74), (108, 154, 139), (79, 124, 172), (181, 100, 140), (138, 111, 176)]

img = Image.new("RGB", (W * S, H * S), BG)
d = ImageDraw.Draw(img)


def rr(x, y, w, h, r, fill):
    d.rounded_rectangle([x * S, y * S, (x + w) * S, (y + h) * S], radius=r * S, fill=fill)


def check(x, y, size, width, fill):
    pts = [(x + size * 0.22, y + size * 0.52), (x + size * 0.43, y + size * 0.72), (x + size * 0.78, y + size * 0.30)]
    d.line([(px * S, py * S) for px, py in pts], fill=fill, width=int(width * S), joint="curve")


# Platform panel on the right, with a list of checked "features".
px, py, pw, ph = 1560, 130, 680, 740
rr(px + 18, py + 22, pw, ph, 44, (222, 214, 201))  # soft shadow
rr(px, py, pw, ph, 44, NAVY)


def text(x, y, txt, size, fill, bold=True):
    f = ImageFont.truetype(FONT, size * S, index=1 if bold else 0)
    d.text((x * S, y * S), txt, font=f, fill=fill)


text(px + 50, py + 36, PANEL_TITLE, 47, (255, 255, 255))
text(px + 50, py + 96, PANEL_SUB, 32, (170, 188, 216), bold=False)
rows = 6
row_y0, row_h, gap = py + 150, 70, 24
rnd = random.Random(7)
for i in range(rows):
    y = row_y0 + i * (row_h + gap)
    rr(px + 40, y, pw - 80, row_h, 18, ROW)
    c = COLORS[i % len(COLORS)]
    rr(px + 62, y + 14, 42, 42, 10, c)
    check(px + 62, y + 14, 42, 6, (255, 255, 255))
    rr(px + 128, y + 26, rnd.randint(220, 380), 18, 9, BAR)

# Scattered startup tiles on the left, drifting toward the panel and shrinking.
rnd = random.Random(42)
tiles = []
for _ in range(150):
    t = rnd.random() ** 0.8  # 0 = far left, 1 = at the panel
    x = 80 + t * 1420
    # Funnel: wide spread on the left, converging on the panel's middle.
    spread = 430 * (1 - t) ** 1.2 + 30
    cy = 500 + 0 * t
    y = cy + rnd.uniform(-1, 1) * spread
    size = 64 * (1 - t) ** 0.9 + 16
    tiles.append((t, x, y, size, rnd.choice(COLORS), rnd.uniform(-0.5, 0.5)))

for t, x, y, size, color, tilt in sorted(tiles, key=lambda v: v[0]):
    if x + size > px - 30:
        continue
    # Fade toward the background as tiles approach the panel.
    k = max(0.0, (t - 0.55) / 0.45) * 0.55
    col = tuple(int(c * (1 - k) + b * k) for c, b in zip(color, BG))
    tile = Image.new("RGBA", (int(size * S * 1.6),) * 2, (0, 0, 0, 0))
    td = ImageDraw.Draw(tile)
    o = size * S * 0.3
    td.rounded_rectangle([o, o, o + size * S, o + size * S], radius=size * S * 0.22, fill=col + (255,))
    tile = tile.rotate(math.degrees(tilt) * 0.6, resample=Image.BICUBIC)
    img.paste(tile, (int((x - size * 0.3) * S), int((y - size * 0.3) * S)), tile)

text(90, 110, LEFT_LABEL, 60, NAVY)
lw = d.textlength(LEFT_LABEL, font=ImageFont.truetype(FONT, 60 * S, index=1)) / S
text(90 + lw + 18, 128, LEFT_NOTE, 38, (93, 100, 112), bold=False)

img = img.resize((W, H), Image.LANCZOS)
img.save(sys.argv[1], optimize=True)
