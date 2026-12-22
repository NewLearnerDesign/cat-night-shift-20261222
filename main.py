"""One image: a cat working the night shift at a convenience store.

1024x1024 PNG, stdlib only. Scene: shelves of snacks, a counter with a
scanner, a wall clock stuck at three, and the cashier — a cat, paw on
the scanner, radiating zero enthusiasm.
"""
import os
import struct
import zlib

SIZE = 1024


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def rect(self, x, y, w, h, color):
        r, g, b = color
        for row in range(max(0, y), min(self.h, y + h)):
            base = (row * self.w + max(0, x)) * 3
            for _ in range(min(self.w, x + w) - max(0, x)):
                self.px[base:base + 3] = bytes((r, g, b))
                base += 3

    def disc(self, cx, cy, radius, color):
        r2 = radius * radius
        for y in range(cy - radius, cy + radius + 1):
            span = int((r2 - (y - cy) ** 2) ** 0.5)
            self.rect(cx - span, y, 2 * span + 1, 1, color)

    def triangle(self, cx, top, half_width, height, color):
        for i in range(height):
            span = int(half_width * i / height)
            self.rect(cx - span, top + i, 2 * span + 1, 1, color)

    def png_bytes(self):
        raw = b"".join(
            b"\x00" + bytes(self.px[y * self.w * 3:(y + 1) * self.w * 3])
            for y in range(self.h)
        )

        def chunk(kind, data):
            return (struct.pack(">I", len(data)) + kind + data
                    + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


WALL = (24, 32, 54)
SHELF = (58, 74, 102)
COUNTER = (96, 64, 40)
COUNTER_TOP = (140, 98, 58)
CAT = (232, 148, 64)
CAT_DARK = (196, 112, 40)
CREAM = (250, 240, 220)
INK = (18, 18, 24)
RED = (214, 64, 64)
SNACKS = [(214, 64, 64), (240, 190, 60), (80, 190, 120), (90, 150, 230), (200, 110, 200)]


def draw_shelves(c):
    for shelf_y in (150, 300, 450):
        c.rect(60, shelf_y + 96, 904, 16, SHELF)
        for i in range(12):
            x = 80 + i * 74
            c.rect(x, shelf_y, 54, 96, SNACKS[(i + shelf_y // 150) % len(SNACKS)])
            c.rect(x + 8, shelf_y + 14, 38, 22, CREAM)


def draw_clock(c):
    c.disc(880, 110, 62, CREAM)
    c.disc(880, 110, 54, (255, 255, 255))
    c.rect(876, 66, 8, 48, INK)          # minute hand up: :00
    c.rect(880, 106, 40, 8, INK)         # hour hand right: 3
    c.disc(880, 110, 7, RED)


def draw_cat(c):
    # Body behind the counter, head above it.
    c.rect(392, 620, 240, 220, CAT)
    c.disc(512, 560, 130, CAT)
    c.triangle(430, 400, 52, 90, CAT)    # ears
    c.triangle(594, 400, 52, 90, CAT)
    c.triangle(430, 428, 28, 52, (244, 170, 170))
    c.triangle(594, 428, 28, 52, (244, 170, 170))
    for stripe_x in (452, 500, 548):     # forehead stripes
        c.rect(stripe_x, 452, 14, 44, CAT_DARK)
    # Half-closed eyes: the night shift look.
    c.rect(442, 548, 52, 10, INK)
    c.rect(530, 548, 52, 10, INK)
    c.triangle(512, 586, 14, 16, (220, 110, 130))  # nose
    c.rect(488, 622, 48, 6, INK)         # flat mouth, wider: more done with this
    for side in (-1, 1):                 # whiskers
        for dy in (-14, 0, 14):
            x0 = 512 + side * 70
            c.rect(min(x0, x0 + side * 90), 596 + dy, 90, 4, CREAM)
    # Apron + name tag.
    c.rect(452, 660, 120, 180, (40, 110, 160))
    c.rect(540, 690, 44, 26, CREAM)


def draw_counter(c):
    c.rect(120, 800, 784, 224, COUNTER)
    c.rect(100, 772, 824, 36, COUNTER_TOP)
    # Scanner with red beam, paw resting on it.
    c.rect(640, 700, 150, 76, (40, 44, 56))
    c.rect(656, 716, 118, 14, RED)
    c.disc(715, 706, 34, CAT)
    for toe in range(3):
        c.rect(692 + toe * 20, 668, 10, 22, CAT_DARK)
    # A lone snack bag waiting to be scanned.
    c.rect(250, 676, 84, 100, SNACKS[1])
    c.rect(262, 694, 60, 30, CREAM)
    # Register screen.
    c.rect(150, 560, 150, 110, (30, 34, 46))
    c.rect(164, 574, 122, 64, (120, 230, 170))
    c.rect(204, 670, 70, 104, (30, 34, 46))


def render() -> bytes:
    c = Canvas(SIZE, SIZE, WALL)
    draw_shelves(c)
    draw_clock(c)
    draw_cat(c)
    draw_counter(c)
    return c.png_bytes()


def main() -> None:
    folder = os.getenv("MAKEFUN_OUTPUT_DIR") or os.getenv("OUTPUT_DIR") or "/output"
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "entry.png"), "wb") as fh:
        fh.write(render())


if __name__ == "__main__":
    main()
