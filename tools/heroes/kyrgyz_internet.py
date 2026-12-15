"""Kyrgyz internet hero: lines from many network nodes squeeze into one pipe and fan
out to a globe; two other pipes are grey and cut. Usage: kyrgyz_internet.py OUT.png"""
import math
import sys

from PIL import Image, ImageDraw

W, H, S = 2400, 1000, 2
BG = (239, 233, 223)
NAVY = (20, 45, 85)
CELL = (226, 218, 204)
GREY = (196, 190, 180)
PALE = (170, 188, 216)
COLORS = [(217, 115, 78), (226, 176, 74), (108, 154, 139), (79, 124, 172), (181, 100, 140), (138, 111, 176)]

img = Image.new("RGB", (W * S, H * S), BG)
d = ImageDraw.Draw(img)


def rr(x0, y0, x1, y1, r, fill):
    d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=r * S, fill=fill)


def dot(x, y, r, fill):
    d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=fill)


def curve(x0, y0, x1, y1, fill, width):
    """S-shaped line with horizontal ends."""
    for i in range(401):
        t = i / 400
        k = t * t * (3 - 2 * t)
        dot(x0 + (x1 - x0) * t, y0 + (y1 - y0) * k, width / 2, fill)


CY = 500
PX0, PX1 = 1010, 1450  # pipe ends
GX, GR = 1990, 250     # globe

# Closed pipes above and below, each cut in the middle
for y in (190, 810):
    rr(PX0, y - 46, PX0 + 170, y + 46, 18, GREY)
    rr(PX1 - 170, y - 46, PX1, y + 46, 18, GREY)
    rr(PX0 - 22, y - 62, PX0 + 22, y + 62, 12, GREY)
    rr(PX1 - 22, y - 62, PX1 + 22, y + 62, 12, GREY)

# Nodes on the left, all squeezing into the one open pipe
n = 12
nodes = []
for i in range(n):
    y = 130 + i * (740 / (n - 1))
    x = 250 + 110 * ((i * 5) % 3) / 2 + (60 if i % 2 else 0)
    nodes.append((x, y, COLORS[i % len(COLORS)]))
for i, (x, y, c) in enumerate(nodes):
    curve(x, y, PX0, CY + (i - (n - 1) / 2) * 7.5, c, 8)
for x, y, c in nodes:
    dot(x, y, 34, c)
    dot(x, y, 13, BG)

# Lines from the pipe to the globe
for i in range(n):
    curve(PX1, CY + (i - (n - 1) / 2) * 7.5, GX - GR * 0.82, CY + (i - (n - 1) / 2) * 24, COLORS[i % len(COLORS)], 8)

# Open pipe
rr(PX0, CY - 58, PX1, CY + 58, 20, NAVY)
rr(PX0 - 26, CY - 80, PX0 + 26, CY + 80, 14, NAVY)
rr(PX1 - 26, CY - 80, PX1 + 26, CY + 80, 14, NAVY)
for k in range(5):  # packets queueing at the entrance
    rr(PX0 + 52 + k * 56, CY - 20, PX0 + 92 + k * 56, CY + 20, 9, COLORS[k])

# Globe
dot(GX, CY, GR, NAVY)
for f in (0.42, 0.8):
    rx = GR * f
    d.ellipse([(GX - rx) * S, (CY - GR + 8) * S, (GX + rx) * S, (CY + GR - 8) * S], outline=PALE, width=6 * S)
for f in (-0.5, 0, 0.5):
    half = GR * math.sqrt(1 - f * f) - 6
    d.line([(GX - half) * S, (CY + GR * f) * S, (GX + half) * S, (CY + GR * f) * S], fill=PALE, width=6 * S)
d.line([GX * S, (CY - GR + 8) * S, GX * S, (CY + GR - 8) * S], fill=PALE, width=6 * S)

img = img.resize((W, H), Image.LANCZOS)
img.save(sys.argv[1], optimize=True)
