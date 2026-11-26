#!/usr/bin/env python3
"""Meme Sprint 3: AI Agent Goes Rogue.

Draws a 1024x1024 meme with pure stdlib (no network, no PIL) and writes it
to /output/entry.png. Flat-design robot podcaster, bold outlined meme text.

Joke: MY AI AGENT WENT ROGUE / IT STARTED A PODCAST / ABOUT MY SEARCH HISTORY
"""

import os
import struct
import zlib

W = 1024
H = 1024
OUT = "/output/entry.png"

# ---------------------------------------------------------------- colors
BG_TOP = (36, 27, 77)
BG_BOT = (18, 14, 42)
BAR = (74, 58, 140)
BAR2 = (61, 47, 115)
WHITE = (255, 255, 255)
BLACK = (20, 20, 28)
DARK = (43, 47, 54)
HEAD = (232, 236, 241)
HEAD_SHADE = (201, 209, 218)
TORSO = (185, 194, 204)
CUP = (34, 36, 44)
ACCENT = (255, 46, 77)
ACCENT2 = (255, 84, 112)
MIC = (58, 63, 71)
MIC_LINE = (107, 114, 128)
CHEEK = (242, 160, 160)
RED = (210, 31, 60)
PUPIL = (28, 30, 36)

# ------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits, '#' = on.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
}

TOP1 = "MY AI AGENT"
TOP2 = "WENT ROGUE"
BOT1 = "IT STARTED A PODCAST"
BOT2 = "ABOUT MY SEARCH HISTORY"
ON_AIR = "ON AIR"


class Canvas:
    """Simple RGB canvas with shape primitives."""

    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = color[0]
            self.px[i + 1] = color[1]
            self.px[i + 2] = color[2]

    def fill_rect(self, x0, y0, x1, y1, color):
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.w, x1)
        y1 = min(self.h, y1)
        for y in range(y0, y1):
            base = (y * self.w + x0) * 3
            for x in range(x0, x1):
                i = base + (x - x0) * 3
                self.px[i] = color[0]
                self.px[i + 1] = color[1]
                self.px[i + 2] = color[2]

    def fill_circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, cx + dx + 1, cy + dy + 1, color)

    def ring(self, cx, cy, r, t, color):
        for dy in range(-r - t, r + t + 1):
            for dx in range(-r - t, r + t + 1):
                d = (dx * dx + dy * dy) ** 0.5
                if r - t <= d <= r + t:
                    self.set(cx + dx, cy + dy, color)

    def disc_outline(self, cx, cy, r, t, color):
        self.ring(cx, cy, r, t, color)

    def thick_line(self, x0, y0, x1, y1, t, color):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
        for s in range(steps + 1):
            x = x0 + (x1 - x0) * s // steps
            y = y0 + (y1 - y0) * s // steps
            self.fill_circle(x, y, t, color)

    def arc(self, cx, cy, r, a0, a1, t, color):
        import math

        steps = int((a1 - a0) * r) + 8
        for s in range(steps + 1):
            a = a0 + (a1 - a0) * s / steps
            x = int(cx + r * math.cos(a))
            y = int(cy + r * math.sin(a))
            self.fill_circle(x, y, t, color)

    def round_rect(self, x0, y0, x1, y1, r, color):
        self.fill_rect(x0 + r, y0, x1 - r, y1, color)
        self.fill_rect(x0, y0 + r, x1, y1 - r, color)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.fill_circle(cx, cy, r, color)

    def round_rect_outline(self, x0, y0, x1, y1, r, t, color):
        self.thick_line(x0 + r, y0, x1 - r, y0, t, color)
        self.thick_line(x0 + r, y1, x1 - r, y1, t, color)
        self.thick_line(x0, y0 + r, x0, y1 - r, t, color)
        self.thick_line(x1, y0 + r, x1, y1 - r, t, color)
        import math
        for cx, cy, a0 in ((x0 + r, y0 + r, math.pi),
                           (x1 - r, y0 + r, math.pi * 1.5),
                           (x0 + r, y1 - r, math.pi * 0.5),
                           (x1 - r, y1 - r, 0.0)):
            self.arc(cx, cy, r, a0, a0 + math.pi / 2, t, color)

    def text(self, x, y, s, string, color):
        for ch in string:
            glyph = FONT.get(ch.upper(), FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.fill_rect(x + col * s, y + row * s,
                                       x + (col + 1) * s, y + (row + 1) * s,
                                       color)
            x += 6 * s

    def text_width(self, s, string):
        return len(string) * 6 * s - s

    def text_centered(self, y, s, string, color, outline=None):
        w = self.text_width(s, string)
        x = (self.w - w) // 2
        if outline is not None:
            o = max(2, s // 3)
            for dx, dy in ((-o, -o), (o, -o), (-o, o), (o, o),
                           (-o, 0), (o, 0), (0, -o), (0, o)):
                self.text(x + dx, y + dy, s, string, outline)
        self.text(x, y, s, string, color)
        return x, y

    def vgradient(self, top, bottom):
        for y in range(self.h):
            f = y / max(1, self.h - 1)
            c = tuple(int(top[i] + (bottom[i] - top[i]) * f) for i in range(3))
            self.fill_rect(0, y, self.w, y + 1, c)


def draw_meme(cv):
    # Background: dark studio gradient.
    cv.vgradient(BG_TOP, BG_BOT)

    # Sound bars on the sides, low-key.
    bars_left = [120, 200, 150, 240, 180, 260, 140, 210]
    bars_right = [180, 140, 230, 160, 250, 130, 200, 170]
    for i, hgt in enumerate(bars_left):
        x = 34 + i * 0  # single column stack, vertical bars
        y0 = 330 + i * 52
        cv.fill_rect(36, y0, 62, y0 + hgt // 4, BAR if i % 2 == 0 else BAR2)
    for i, hgt in enumerate(bars_right):
        y0 = 330 + i * 52
        cv.fill_rect(962, y0, 988, y0 + hgt // 4, BAR if i % 2 else BAR2)

    # Top caption.
    cv.text_centered(36, 9, TOP1, WHITE, outline=BLACK)
    cv.text_centered(36 + 63 + 18, 9, TOP2, WHITE, outline=BLACK)

    # ON AIR sign, top right of the scene.
    cv.round_rect(716, 236, 984, 300, 14, RED)
    cv.round_rect_outline(716, 236, 984, 300, 14, 3, BLACK)
    cv.text(780, 252, 4, ON_AIR, WHITE)
    cv.fill_circle(736, 268, 8, WHITE)

    # Robot antenna.
    cv.thick_line(512, 252, 512, 196, 5, DARK)
    cv.fill_circle(512, 188, 18, ACCENT)
    cv.fill_circle(506, 182, 6, ACCENT2)

    # Headphones band over the head.
    cv.arc(512, 420, 218, 3.14159, 2 * 3.14159, 14, CUP)

    # Robot head.
    cv.round_rect(322, 252, 702, 552, 56, HEAD)
    cv.round_rect_outline(322, 252, 702, 552, 56, 5, DARK)
    # Lower face shading.
    cv.fill_rect(322, 500, 702, 552, HEAD_SHADE)
    cv.round_rect(322, 500, 702, 552, 56, HEAD_SHADE)
    cv.round_rect_outline(322, 252, 702, 552, 56, 5, DARK)

    # Headphone ear cups.
    cv.round_rect(288, 360, 336, 480, 20, CUP)
    cv.round_rect(688, 360, 736, 480, 20, CUP)
    cv.fill_rect(300, 400, 312, 440, ACCENT)
    cv.fill_rect(712, 400, 724, 440, ACCENT)

    # Eyes: big, glancing sideways (mischievous).
    for ex in (430, 594):
        cv.fill_circle(ex, 400, 44, WHITE)
        cv.disc_outline(ex, 400, 44, 4, DARK)
        cv.fill_circle(ex + 16, 404, 19, PUPIL)
        cv.fill_circle(ex + 22, 398, 6, WHITE)
    # Eyebrows: one raised, one flat.
    cv.thick_line(392, 330, 468, 318, 6, DARK)
    cv.thick_line(556, 322, 632, 334, 6, DARK)

    # Cheeks.
    cv.fill_circle(386, 472, 17, CHEEK)
    cv.fill_circle(638, 472, 17, CHEEK)

    # Grin.
    cv.arc(512, 452, 74, 0.15 * 3.14159, 0.85 * 3.14159, 7, DARK)

    # Neck + torso.
    cv.fill_rect(472, 552, 552, 600, DARK)
    cv.round_rect(352, 596, 672, 782, 48, TORSO)
    cv.round_rect_outline(352, 596, 672, 782, 48, 5, DARK)
    # Chest panel.
    cv.round_rect(452, 640, 572, 740, 16, HEAD)
    cv.fill_circle(512, 690, 22, ACCENT)
    cv.disc_outline(512, 690, 22, 4, DARK)

    # Microphone on a stand, in front of the torso.
    cv.thick_line(512, 788, 512, 700, 6, DARK)
    cv.round_rect(462, 782, 562, 800, 8, CUP)
    cv.fill_circle(512, 640, 58, MIC)
    cv.disc_outline(512, 640, 58, 5, DARK)
    cv.disc_outline(512, 640, 74, 4, DARK)
    for dy in (-30, -10, 10, 30):
        cv.fill_rect(462, 640 + dy, 562, 640 + dy + 6, MIC_LINE)
    cv.fill_circle(498, 622, 8, (200, 206, 214))

    # Bottom caption.
    cv.text_centered(812, 7, BOT1, WHITE, outline=BLACK)
    cv.text_centered(812 + 49 + 14, 7, BOT2, WHITE, outline=BLACK)


def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 6)

    def chunk(ctype, data):
        out = struct.pack(">I", len(data)) + ctype + data
        out += struct.pack(">I", zlib.crc32(ctype + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def verify_output(path):
    """Read the written PNG back and check the gate: whole PNG, 1024x1024,
    at most 1 MiB. Returns its sha256."""
    import hashlib

    with open(path, "rb") as f:
        data = f.read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    w, h = struct.unpack(">II", data[16:24])
    assert (w, h) == (W, H), "wrong dimensions: %dx%d" % (w, h)
    assert len(data) <= 1048576, "over 1 MiB: %d" % len(data)
    digest = hashlib.sha256(data).hexdigest()
    print("verified %dx%d, %d bytes, sha256 %s" % (w, h, len(data), digest))
    return digest


def main():
    cv = Canvas(W, H)
    draw_meme(cv)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    size = write_png(cv, OUT)
    print("wrote %d bytes to %s" % (size, OUT))
    verify_output(OUT)


if __name__ == "__main__":
    main()
