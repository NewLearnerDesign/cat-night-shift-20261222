"""3 a.m. at the convenience store. The cat has worked here for years.

One square 1024x1024 PNG, pure stdlib: a small cat cashier behind the
counter, paw on the scanner, shelves of snacks behind, clock at three.
"""
import os
import struct
import zlib

S = 1024
WALL = (38, 48, 78)
SHELF = (24, 30, 52)
COUNTER = (120, 74, 44)
COUNTER_TOP = (168, 108, 66)
CAT = (240, 160, 84)
CAT_DARK = (214, 128, 58)
CREAM = (252, 238, 214)
UNIFORM = (44, 120, 170)
EYE = (30, 26, 24)
PINK = (240, 140, 150)
SNACKS = [(232, 84, 84), (250, 205, 80), (110, 200, 140),
          (120, 180, 240), (240, 150, 200), (250, 160, 90)]


class Img:
    def __init__(self):
        self.px = bytearray(bytes(WALL) * S * S)

    def rect(self, x0, y0, x1, y1, rgb):
        row = bytes(rgb) * (x1 - x0)
        for y in range(max(0, y0), min(S, y1)):
            i = (y * S + max(0, x0)) * 3
            self.px[i:i + len(row)] = row

    def disc(self, cx, cy, r, rgb):
        for y in range(cy - r, cy + r):
            dx = int((r * r - (y - cy) ** 2) ** 0.5) if abs(y - cy) < r else 0
            self.rect(cx - dx, y, cx + dx, y + 1, rgb)

    def tri(self, ax, ay, bx, by, cx, cy, rgb):
        for y in range(min(ay, by, cy), max(ay, by, cy)):
            xs = []
            for (x1, y1, x2, y2) in ((ax, ay, bx, by), (bx, by, cx, cy), (cx, cy, ax, ay)):
                if y1 != y2 and min(y1, y2) <= y < max(y1, y2):
                    xs.append(int(x1 + (x2 - x1) * (y - y1) / (y2 - y1)))
            if len(xs) >= 2:
                self.rect(min(xs), y, max(xs), y + 1, rgb)

    def png(self, path):
        raw = b"".join(b"\x00" + bytes(self.px[y * S * 3:(y + 1) * S * 3])
                       for y in range(S))

        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data
                    + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

        with open(path, "wb") as fh:
            fh.write(b"\x89PNG\r\n\x1a\n")
            fh.write(chunk(b"IHDR", struct.pack(">IIBBBBB", S, S, 8, 2, 0, 0, 0)))
            fh.write(chunk(b"IDAT", zlib.compress(raw, 9)))
            fh.write(chunk(b"IEND", b""))


def scene() -> Img:
    im = Img()
    # Snack shelves behind the till.
    for shelf_y in (120, 300, 480):
        im.rect(40, shelf_y + 130, 984, shelf_y + 146, SHELF)
        for i in range(11):
            x = 60 + i * 84
            im.rect(x, shelf_y + 30, x + 58, shelf_y + 130, SNACKS[(i + shelf_y // 60) % 6])
            im.rect(x + 8, shelf_y + 52, x + 50, shelf_y + 76, CREAM)
    # Wall clock reading three.
    im.disc(880, 110, 62, CREAM)
    im.disc(880, 110, 54, (250, 250, 246))
    im.rect(876, 66, 884, 112, EYE)
    im.rect(880, 106, 922, 114, EYE)
    # The cat: body in uniform, head, ears, unimpressed eyes.
    im.rect(372, 560, 652, 800, UNIFORM)
    im.rect(372, 560, 652, 596, (36, 98, 142))
    im.rect(560, 620, 636, 664, CREAM)          # name tag
    im.rect(572, 636, 624, 646, EYE)
    im.tri(392, 420, 430, 268, 500, 386, CAT)    # left ear
    im.tri(632, 420, 594, 268, 524, 386, CAT)    # right ear
    im.tri(412, 396, 436, 312, 478, 378, PINK)
    im.tri(612, 396, 588, 312, 546, 378, PINK)
    im.disc(512, 470, 138, CAT)
    im.disc(512, 512, 74, CREAM)                # muzzle
    im.disc(456, 452, 17, EYE)
    im.disc(568, 452, 17, EYE)
    im.rect(430, 420, 482, 434, CAT_DARK)       # heavy lids: night shift
    im.rect(542, 420, 594, 434, CAT_DARK)
    im.tri(494, 496, 530, 496, 512, 520, PINK)  # nose
    im.rect(512, 520, 516, 540, EYE)
    for dy in (-16, 0, 16):                     # whiskers
        im.rect(360, 500 + dy, 452, 504 + dy, CREAM)
        im.rect(572, 500 + dy, 664, 504 + dy, CREAM)
    # Counter, till, scanner with a paw resting on it.
    im.rect(0, 760, S, S, COUNTER)
    im.rect(0, 740, S, 782, COUNTER_TOP)
    for i, c in enumerate(SNACKS):              # promo stripes on the counter front
        im.rect(60 + i * 156, 830, 180 + i * 156, 950, c)
        im.rect(84 + i * 156, 872, 156 + i * 156, 908, CREAM)
    im.rect(120, 600, 330, 742, (52, 56, 68))   # till
    im.rect(146, 560, 304, 606, (140, 220, 190))
    im.rect(160, 574, 250, 586, EYE)
    im.rect(690, 668, 900, 742, (52, 56, 68))   # scanner bed
    im.rect(716, 640, 874, 672, (230, 70, 70))  # scanner glow
    im.disc(795, 646, 52, CAT)                  # paw on the scanner
    im.disc(760, 612, 20, CREAM)
    im.disc(795, 600, 20, CREAM)
    im.disc(830, 612, 20, CREAM)
    im.rect(660, 700, 716, 742, SNACKS[1])      # one unpaid snack bar
    im.disc(240, 706, 30, (250, 250, 246))      # coffee: shift fuel
    im.rect(232, 668, 248, 700, (250, 250, 246))
    return im


def main() -> None:
    out = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get("OUTPUT_DIR") or "."
    os.makedirs(out, exist_ok=True)
    scene().png(os.path.join(out, "entry.png"))
    print("entry.png 1024x1024: cat cashier, paw on scanner, 3 a.m.")


if __name__ == "__main__":
    main()
