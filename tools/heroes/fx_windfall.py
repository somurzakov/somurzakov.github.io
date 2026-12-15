"""FX windfall hero: a stream of currency coins flows over a row of banks.
Coins drop into the banks still open; five sanctioned banks are struck through,
and the stream keeps flowing past them. Usage: hero_fx.py OUT.png"""
import math
import random
import sys

from PIL import Image, ImageDraw, ImageFont

W, H, S = 2400, 1000, 2
BG = (239, 233, 223)
NAVY = (20, 45, 85)
GOLD = (226, 176, 74)
GOLD_RIM = (196, 140, 46)
GREY = (196, 190, 180)
RED = (180, 35, 24)
FONT = "/System/Library/Fonts/HelveticaNeue.ttc"
SYMBOLS = ["₽", "$", "€"]

img = Image.new("RGB", (W * S, H * S), BG)
d = ImageDraw.Draw(img)
P = lambda pts: [(x * S, y * S) for x, y in pts]


def coin(x, y, r, sym):
    d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=GOLD, outline=GOLD_RIM, width=max(1, int(r * 0.12 * S)))
    f = ImageFont.truetype(FONT, int(r * 1.15 * S), index=1)
    d.text((x * S, (y + r * 0.04) * S), sym, font=f, fill=NAVY, anchor="mm")


def bank(x, y, w, h, color):
    """Classical bank facade with its top-left corner at (x, y)."""
    roof = h * 0.24
    d.polygon(P([(x - 12, y + roof), (x + w / 2, y), (x + w + 12, y + roof)]), fill=color)
    d.rectangle(P([(x - 4, y + roof), (x + w + 4, y + roof + 16)]), fill=color)
    cols, top, bot = 4, y + roof + 28, y + h - 34
    cw = w * 0.13
    for i in range(cols):
        cx = x + w * (0.1 + 0.8 * i / (cols - 1)) - cw / 2
        d.rectangle(P([(cx, top), (cx + cw, bot)]), fill=color)
    d.rectangle(P([(x - 4, bot + 6), (x + w + 4, bot + 20)]), fill=color)
    d.rectangle(P([(x - 16, bot + 24), (x + w + 16, y + h)]), fill=color)


n, bw, bh, gap = 9, 150, 230, 62
total = n * bw + (n - 1) * gap
bx0, by = (W - total) / 2, 600
sanctioned = {1, 3, 4, 6, 8}

# Banks
for i in range(n):
    x = bx0 + i * (bw + gap)
    bank(x, by, bw, bh, GREY if i in sanctioned else NAVY)
    if i in sanctioned:
        d.line(P([(x - 20, by + bh + 4), (x + bw + 20, by - 4)]), fill=RED, width=14 * S)

# Coin stream: a band that widens and thickens toward the right
rnd = random.Random(11)
for _ in range(135):
    t = rnd.random()
    x = 90 + t * (W - 200)
    centre = 300 + 40 * math.sin(t * 2 * math.pi * 1.3)
    y = centre + rnd.uniform(-1, 1) * (40 + 90 * t)
    r = 14 + 16 * t + rnd.uniform(-3, 3)
    coin(x, y, r, rnd.choice(SYMBOLS))

# Coins dropping into the banks that are still open
for i in range(n):
    if i in sanctioned:
        continue
    cx = bx0 + i * (bw + gap) + bw / 2
    for k, y in enumerate((450, 505, 555)):
        coin(cx + rnd.uniform(-6, 6), y, 21 - k * 2, rnd.choice(SYMBOLS))

img = img.resize((W, H), Image.LANCZOS)
img.save(sys.argv[1], optimize=True)
