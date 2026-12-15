"""Role-mining hero: a noisy users x permissions access matrix factored into
users x roles times roles x permissions. Usage: hero_role.py OUT.png"""
import sys

from PIL import Image, ImageDraw, ImageFont

W, H, S = 2400, 1000, 2
BG = (239, 233, 223)
NAVY = (20, 45, 85)
EMPTY = (226, 218, 204)
MUTED = (93, 100, 112)
ROLE = [(217, 115, 78), (108, 154, 139), (138, 111, 176)]
FONT = "/System/Library/Fonts/HelveticaNeue.ttc"

img = Image.new("RGB", (W * S, H * S), BG)
d = ImageDraw.Draw(img)


def cell(x, y, size, fill):
    d.rounded_rectangle([x * S, y * S, (x + size) * S, (y + size) * S], radius=10 * S, fill=fill)


def text(x, y, txt, size, fill, bold=False, anchor="la"):
    f = ImageFont.truetype(FONT, size * S, index=1 if bold else 0)
    d.text((x * S, y * S), txt, font=f, fill=fill, anchor=anchor)


# Roles: which permission columns each role grants; users: which roles they hold.
role_cols = [{0, 1, 2}, {2, 3, 4, 5}, {6, 7, 8, 9}]
user_roles = [{0}, {0}, {0}, {0}, {0, 1}, {0, 1}, {1}, {1}, {1}, {2}, {2}, {2}]
stray = {(1, 7), (10, 1)}      # one-off grants no role explains
missing = {(7, 3)}             # a grant a user should have but lacks
n_users, n_perms, n_roles = len(user_roles), 10, 3

C, G = 44, 8                   # cell size and gap
step = C + G
y0 = (H - n_users * step) // 2 + 30

# Access matrix A (users x permissions)
ax = 495
for u, roles in enumerate(user_roles):
    for p in range(n_perms):
        owner = next((r for r in sorted(roles) if p in role_cols[r]), None)
        if (u, p) in stray:
            fill = NAVY
        elif owner is None or (u, p) in missing:
            fill = EMPTY
        else:
            fill = ROLE[owner]
        cell(ax + p * step, y0 + u * step, C, fill)
text(ax + n_perms * step / 2, y0 - 46, "users × permissions", 44, MUTED, anchor="ms")

# ≈
wx = ax + n_perms * step + 110
text(wx - 55, y0 + n_users * step / 2, "≈", 96, NAVY, bold=True, anchor="mm")

# Factor W (users x roles)
for u, roles in enumerate(user_roles):
    for r in range(n_roles):
        cell(wx + r * step, y0 + u * step, C, ROLE[r] if r in roles else EMPTY)
text(wx + n_roles * step / 2, y0 - 46, "users × roles", 44, MUTED, anchor="ms")

# ×
hx = wx + n_roles * step + 110
text(hx - 55, y0 + n_users * step / 2, "×", 80, NAVY, bold=True, anchor="mm")

# Factor H (roles x permissions), centred vertically
hy = y0 + (n_users - n_roles) * step / 2
for r in range(n_roles):
    for p in range(n_perms):
        cell(hx + p * step, hy + r * step, C, ROLE[r] if p in role_cols[r] else EMPTY)
text(hx + n_perms * step / 2, hy - 46, "roles × permissions", 44, MUTED, anchor="ms")

img = img.resize((W, H), Image.LANCZOS)
img.save(sys.argv[1], optimize=True)
