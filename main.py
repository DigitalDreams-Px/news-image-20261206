#!/usr/bin/env python3
"""The World in One Day -- Saturday 5 December 2026.

Draws a 1024x1024 newspaper front page summing up 5 December 2026's
world news, using only the Python standard library (no PIL), and writes
it to /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png locally).

Deterministic: fixed palette, fixed geometry, no time, no randomness,
no network -- two runs write byte-identical files.
"""

import os
import struct
import zlib
from binascii import crc32

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 242, 231)   # newsprint cream
INK = (22, 22, 26)        # near-black ink
RED = (178, 34, 34)       # headline red
BLUE = (31, 73, 125)      # deep blue
SKY = (135, 190, 220)     # pale sky blue
GREY = (120, 116, 108)    # muted grey
LIGHT = (232, 226, 214)   # panel tint
GOLD = (201, 162, 39)     # gold accent
GREEN = (46, 125, 50)     # green accent
DARKRED = (140, 20, 20)
TEAL = (0, 128, 128)

# ------------------------------------------------------- 5x7 pixel font
# Each glyph: 7 rows of 5 bits, '#' = ink.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
}
CHAR_W = 6  # 5 px glyph + 1 px gap


class Canvas:
    """A plain RGB pixel buffer with tiny drawing primitives."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:(x1 - x0) * 3 + i] = bytes(c) * (x1 - x0)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d <= r * r:
                        self.set(xx, yy, c)
                elif r * r - 2 * r <= d <= r * r:
                    self.set(xx, yy, c)

    def disc(self, cx, cy, r, c):
        self.circle(cx, cy, r, c, fill=True)

    def ring(self, cx, cy, r, c, t=2):
        for k in range(t):
            self.circle(cx, cy, r - k, c, fill=False)

    def triangle(self, pts, c):
        (x0, y0), (x1, y1), (x2, y2) = pts
        ymin, ymax = min(y0, y1, y2), max(y0, y1, y2)
        for yy in range(ymin, ymax + 1):
            xs = []
            for (ax, ay), (bx, by) in (((x0, y0), (x1, y1)),
                                       ((x1, y1), (x2, y2)),
                                       ((x2, y2), (x0, y0))):
                if ay == by:
                    continue
                if min(ay, by) <= yy < max(ay, by):
                    xs.append(ax + (yy - ay) * (bx - ax) / (by - ay))
            if len(xs) >= 2:
                self.hline(int(min(xs)), yy, int(max(xs)) - int(min(xs)) + 1, c)

    # ------------------------------------------------------------ text
    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s.upper():
            g = FONT.get(ch, FONT[' '])
            for r, row in enumerate(g):
                for col, bit in enumerate(row):
                    if bit == '1':
                        self.rect(cx + col * scale, y + r * scale,
                                  scale, scale, c)
            cx += CHAR_W * scale
        return cx - x

    def text_w(self, s, scale):
        return len(s) * CHAR_W * scale

    def text_centred(self, cx, y, s, scale, c):
        w = self.text_w(s, scale)
        return self.text(cx - w // 2, y, s, scale, c)

    def wrap(self, s, scale, max_w):
        """Greedy word wrap; returns list of lines fitting max_w pixels."""
        words, lines, cur = s.split(), [], ""
        for wd in words:
            trial = (cur + " " + wd).strip()
            if self.text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines


def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        return out + struct.pack(">I", crc32(kind + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

# ------------------------------------------------------- picture scenes
# Each scene draws inside (x, y, w, h): a small pictogram for one story.


def scene_gaza_storm(cv, x, y, w, h):
    """Lead: rain lashing flooded tents."""
    cv.rect(x, y, w, h, (58, 84, 110))            # storm sky
    for i in range(9):                            # rain streaks
        rx = x + 12 + i * (w - 24) // 8
        cv.line(rx, y + 4, rx - 6, y + h // 2, (200, 220, 235))
        cv.line(rx + 4, y + 10, rx - 2, y + h // 2 + 8, (170, 200, 220))
    gy = y + h - 26
    cv.rect(x, y + h - 26, w, 26, (90, 130, 160))  # flood water
    for i in range(5):                            # wave lines
        wx = x + 8 + i * (w - 16) // 4
        cv.line(wx, gy + 8, wx + 14, gy + 8, (200, 225, 240))
        cv.line(wx + 4, gy + 17, wx + 18, gy + 17, (170, 205, 230))
    for i, tx in enumerate((x + 18, x + w // 2 - 30, x + w - 78)):
        # tent: triangle + door, half sunk
        cv.triangle([(tx, gy - 34), (tx + 26, gy - 34), (tx + 52, gy - 34)],
                    (210, 200, 170))
        cv.triangle([(tx, gy), (tx + 26, gy - 34), (tx + 52, gy)],
                    (222, 210, 180))
        cv.triangle([(tx + 20, gy), (tx + 26, gy - 16), (tx + 32, gy)],
                    (120, 90, 60))
        cv.line(tx + 26, gy - 34, tx + 26, gy - 48, (90, 70, 50))
        cv.triangle([(tx + 26, gy - 48), (tx + 34, gy - 40),
                     (tx + 26, gy - 34)], RED)


def scene_kyiv(cv, x, y, w, h):
    """Kyiv skyline under a drone, blast over a mall."""
    cv.rect(x, y, w, h, (30, 32, 48))             # night sky
    cv.disc(x + w - 26, y + 18, 9, (240, 230, 180))  # moon
    base = y + h - 14
    for bx, bw, bh in ((6, 26, 46), (38, 20, 62), (64, 30, 38),
                       (100, 22, 54), (128, 26, 44), (160, 20, 66),
                       (186, 26, 40)):
        cv.rect(x + bx, base - bh, bw, bh, (70, 74, 92))
        for wy in range(base - bh + 6, base - 6, 10):
            for wx in range(x + bx + 4, x + bx + bw - 4, 8):
                cv.rect(wx, wy, 3, 4, (250, 210, 90))
    # drone quadcopter
    dx, dy = x + w // 2, y + 26
    cv.rect(dx - 16, dy - 3, 32, 6, INK)
    cv.disc(dx - 16, dy - 3, 6, (200, 200, 200))
    cv.disc(dx + 16, dy - 3, 6, (200, 200, 200))
    cv.rect(dx - 5, dy - 2, 10, 8, (160, 160, 160))
    # blast starburst over the mall roof
    bx, by = x + 116, base - 58
    for ang in range(0, 360, 30):
        import math
        r = 16
        cv.line(bx, by, bx + int(r * math.cos(math.radians(ang))),
                by + int(r * math.sin(math.radians(ang))), (255, 180, 40))
    cv.disc(bx, by, 7, (255, 220, 90))


def scene_peacekeepers(cv, x, y, w, h):
    """Blue helmets in a row, flags behind."""
    cv.rect(x, y, w, h, (214, 228, 238))
    cv.rect(x, y, w, 26, (31, 73, 125))
    for i, fx in enumerate((x + 14, x + w // 2 - 22, x + w - 58)):
        cv.rect(fx, y + 6, 44, 14, (255, 255, 255) if i != 1 else (200, 30, 30))
        cv.line(fx, y + 6, fx, y + 26, INK)
    base = y + h - 10
    for i, hx in enumerate((x + 22, x + w // 2, x + w - 26)):
        cv.rect(hx - 14, base - 34, 28, 40, (60, 90, 60) if i == 1 else (70, 70, 80))
        cv.disc(hx, base - 40, 16, (40, 90, 200))     # blue helmet
        cv.rect(hx - 16, base - 44, 32, 6, (30, 70, 170))
        cv.disc(hx - 5, base - 42, 2, INK)
        cv.disc(hx + 5, base - 42, 2, INK)


def scene_bitcoin(cv, x, y, w, h):
    """Gold coin tumbling down a red chart."""
    cv.rect(x, y, w, h, (24, 24, 30))
    # falling chart
    pts = [(x + 8, y + 18), (x + 44, y + 26), (x + 80, y + 22),
           (x + 116, y + 44), (x + 152, y + 52), (x + 188, y + 76)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        cv.line(ax, ay, bx, by, (220, 60, 50))
        cv.line(ax, ay + 1, bx, by + 1, (220, 60, 50))
    cv.line(x + 188, y + 76, x + 188, y + 62, (220, 60, 50))
    cv.line(x + 188, y + 76, x + 174, y + 76, (220, 60, 50))
    # coin
    cx, cy = x + w // 2, y + h - 34
    cv.disc(cx, cy, 26, GOLD)
    cv.ring(cx, cy, 26, (150, 110, 20), 3)
    cv.ring(cx, cy, 20, (150, 110, 20), 2)
    cv.text(cx - 15, cy - 21, "B", 3, (120, 85, 10))


def scene_kim_china(cv, x, y, w, h):
    """Two flags: China red, North Korea blue-white-red."""
    cv.rect(x, y, w, h, (232, 222, 200))
    # China flag
    cv.rect(x + 12, y + 14, 84, 52, (222, 30, 30))
    cv.disc(x + 30, y + 30, 7, GOLD)
    for sx, sy in ((52, 22), (60, 28), (60, 38), (52, 44)):
        cv.disc(x + sx, y + sy, 3, GOLD)
    # North Korea flag
    cv.rect(x + w - 96, y + 14, 84, 52, (255, 255, 255))
    cv.rect(x + w - 96, y + 14, 84, 10, (30, 60, 160))
    cv.rect(x + w - 96, y + 56, 84, 10, (30, 60, 160))
    cv.rect(x + w - 96, y + 26, 84, 28, (220, 30, 30))
    cv.disc(x + w - 54, y + 40, 10, (255, 255, 255))
    cv.disc(x + w - 54, y + 40, 5, RED)
    # handshake: replace with Kim's armoured train, how he travelled
    tx, ty = x + w // 2 - 52, y + h - 30
    cv.rect(tx, ty, 104, 18, (30, 90, 50))
    cv.rect(tx, ty, 104, 5, (20, 70, 40))
    for wx in range(tx + 8, tx + 96, 18):
        cv.rect(wx, ty + 7, 10, 8, (220, 230, 240))
    for wx in (tx + 12, tx + 52, tx + 92):
        cv.disc(wx, ty + 20, 4, INK)


def scene_fort_hood(cv, x, y, w, h):
    """Courthouse columns and a gavel."""
    cv.rect(x, y, w, h, (226, 220, 208))
    base = y + h - 16
    cv.triangle([(x + 10, y + 12), (x + w // 2, y + 34),
                 (x + w - 10, y + 12)], (90, 70, 60))
    cv.rect(x + 10, y + 12, w - 20, 5, (90, 70, 60))
    for cx in (x + 30, x + w // 2 - 10, x + w - 46):
        cv.rect(cx, y + 40, 18, base - y - 56, (200, 192, 172))
        cv.rect(cx - 3, y + 36, 24, 5, (170, 160, 138))
        cv.rect(cx - 3, base - 18, 24, 5, (170, 160, 138))
    cv.rect(x + 10, base - 4, w - 20, 8, (90, 70, 60))
    # gavel, bigger head
    gx, gy = x + w - 56, y + h - 54
    cv.line(gx - 18, gy + 12, gx + 18, gy - 12, (120, 80, 40))
    cv.line(gx - 17, gy + 13, gx + 17, gy - 11, (120, 80, 40))
    cv.rect(gx - 16, gy - 22, 32, 12, (90, 60, 30))
    cv.rect(gx - 24, gy + 2, 48, 7, (140, 110, 70))


def scene_lebanon(cv, x, y, w, h):
    """Cedar tree with a blast behind it."""
    cv.rect(x, y, w, h, (30, 44, 36))
    bx, by = x + w - 44, y + 30
    for ang in range(0, 360, 45):
        import math
        r = 18
        cv.line(bx, by, bx + int(r * math.cos(math.radians(ang))),
                by + int(r * math.sin(math.radians(ang))), (255, 170, 40))
    cv.disc(bx, by, 8, (255, 210, 80))
    # cedar: layered triangles
    cx = x + w // 2 - 20
    base = y + h - 12
    for k, (tw, ty) in enumerate(((56, 26), (44, 26), (32, 26))):
        ty0 = base - 46 + k * 18
        cv.triangle([(cx + 28 - tw // 2, ty0 + 26), (cx + 28, ty0),
                     (cx + 28 + tw // 2, ty0 + 26)], (30, 120, 60))
    cv.rect(cx + 24, base - 8, 8, 10, (110, 80, 50))


def scene_elnino(cv, x, y, w, h):
    """Blazing sun over rolling hot waves."""
    cv.rect(x, y, w, h, (255, 226, 160))
    cx, cy = x + w // 2, y + 34
    for ang in range(0, 360, 30):
        import math
        r0, r1 = 22, 32
        cv.line(cx + int(r0 * math.cos(math.radians(ang))),
                cy + int(r0 * math.sin(math.radians(ang))),
                cx + int(r1 * math.cos(math.radians(ang))),
                cy + int(r1 * math.sin(math.radians(ang))), (230, 140, 30))
    cv.disc(cx, cy, 20, (240, 90, 20))
    cv.disc(cx, cy, 20, (245, 160, 40))
    for k in range(3):
        wy = y + h - 34 + k * 12
        for sx in range(0, w, 24):
            cv.line(x + sx, wy, x + sx + 12, wy - 6, (200, 90, 30))
            cv.line(x + sx + 12, wy - 6, x + sx + 24, wy, (200, 90, 30))
    cv.rect(x, y + h - 8, w, 8, (200, 90, 30))


def scene_papua(cv, x, y, w, h):
    """Highland ridges under a warning triangle."""
    cv.rect(x, y, w, h, (200, 225, 205))
    base = y + h - 10
    cv.triangle([(x, base), (x + 60, y + 30), (x + 120, base)], (60, 110, 70))
    cv.triangle([(x + 60, base), (x + 130, y + 18), (x + 200, base)],
                (40, 90, 55))
    cv.triangle([(x + 118, y + 30), (x + 130, y + 18), (x + 142, y + 30)],
                (245, 245, 245))
    wx, wy = x + w - 40, y + 26
    cv.triangle([(wx, wy - 16), (wx + 16, wy + 12), (wx - 16, wy + 12)],
                (230, 180, 20))
    cv.rect(wx - 2, wy - 8, 4, 12, INK)
    cv.rect(wx - 2, wy + 6, 4, 4, INK)


def scene_chess(cv, x, y, w, h):
    """A chessboard mid-game, white king standing."""
    cv.rect(x, y, w, h, (238, 228, 200))
    bs = 12
    ox, oy = x + (w - 8 * bs) // 2, y + 6
    for r in range(8):
        for c in range(8):
            col = (240, 220, 180) if (r + c) % 2 == 0 else (90, 60, 40)
            cv.rect(ox + c * bs, oy + r * bs, bs, bs, col)
    # pieces: black queen, white king, pawns
    cv.disc(ox + 3 * bs + 6, oy + 1 * bs + 6, 5, INK)
    cv.disc(ox + 4 * bs + 6, oy + 6 * bs + 6, 5, (250, 250, 250))
    cv.rect(ox + 4 * bs + 3, oy + 6 * bs - 3, 6, 4, (250, 250, 250))
    for px, py in ((1, 5), (6, 2), (2, 6)):
        cv.disc(ox + px * bs + 6, oy + py * bs + 6, 4, (120, 90, 60))


def scene_nobel(cv, x, y, w, h):
    """A gold medal on a ribbon, with a torn edge."""
    cv.rect(x, y, w, h, (228, 224, 236))
    cx = x + w // 2
    cv.rect(cx - 30, y + 8, 14, 44, (200, 30, 40))
    cv.rect(cx + 16, y + 8, 14, 44, (200, 30, 40))
    cv.disc(cx, y + 78, 30, GOLD)
    cv.ring(cx, y + 78, 30, (150, 110, 20), 3)
    cv.ring(cx, y + 78, 22, (150, 110, 20), 2)
    cv.text(cx - 12, y + 66, "N", 3, (120, 85, 10))
    # torn corner
    cv.triangle([(x + w - 2, y + 2), (x + w - 34, y + 2),
                 (x + w - 2, y + 34)], PAPER)
    cv.line(x + w - 34, y + 2, x + w - 2, y + 34, GREY)


def scene_sarov(cv, x, y, w, h):
    """Atom symbol wreathed in flame."""
    cv.rect(x, y, w, h, (40, 44, 60))
    cx, cy = x + w // 2, y + h // 2 - 6
    for k in range(3):
        import math
        a = math.radians(k * 60)
        for t in range(0, 360, 6):
            th = math.radians(t)
            px = cx + int(34 * math.cos(th) * math.cos(a)
                          - 14 * math.sin(th) * math.sin(a))
            py = cy + int(34 * math.cos(th) * math.sin(a)
                          + 14 * math.sin(th) * math.cos(a))
            cv.set(px, py, (150, 200, 240))
    cv.disc(cx, cy, 6, (240, 200, 60))
    # flame at base
    fx = x + 22
    cv.triangle([(fx, y + h - 12), (fx + 10, y + h - 34),
                 (fx + 20, y + h - 12)], (255, 140, 30))
    cv.triangle([(fx + 5, y + h - 12), (fx + 10, y + h - 26),
                 (fx + 15, y + h - 12)], (255, 220, 80))


def scene_cuba(cv, x, y, w, h):
    """A jet crossing the sky over a Caribbean island."""
    cv.rect(x, y, w, h, SKY)
    cv.disc(x + w - 34, y + 22, 12, (250, 240, 190))
    # island
    cv.rect(x, y + h - 34, w, 34, (40, 130, 180))
    for ix in range(0, w, 46):
        cv.triangle([(x + ix, y + h - 34), (x + ix + 23, y + h - 58),
                     (x + ix + 46, y + h - 34)], (30, 110, 60))
    cv.rect(x + 30, y + h - 62, 10, 26, (200, 200, 200))
    # jet, larger and clearer
    jx, jy = x + 30, y + 30
    cv.line(jx, jy, jx + 80, jy, (255, 255, 255))
    cv.line(jx, jy + 1, jx + 80, jy + 1, (255, 255, 255))
    cv.line(jx + 80, jy, jx + 96, jy - 8, (255, 255, 255))
    cv.line(jx + 80, jy, jx + 96, jy + 8, (255, 255, 255))
    cv.line(jx + 80, jy + 1, jx + 96, jy + 9, (255, 255, 255))
    cv.line(jx + 26, jy, jx + 14, jy - 16, (230, 230, 230))
    cv.line(jx + 26, jy + 1, jx + 14, jy + 17, (230, 230, 230))
    cv.line(jx + 26, jy, jx + 14, jy - 15, (230, 230, 230))
    for dx in (104, 118, 132):
        cv.disc(x + dx, jy + 3, 2, (255, 255, 255))

# ------------------------------------------------------------- layout

PANELS = [
    ("UKRAINE", scene_kyiv,
     "RUSSIAN DRONES HIT KYIV AGAIN - 8 KILLED; GERMAN EMBASSY DAMAGED"),
    ("GAZA", scene_peacekeepers,
     "500 PEACEKEEPERS TO ENTER GAZA WITHIN 60 DAYS"),
    ("MARKETS", scene_bitcoin,
     "BITCOIN CRASHES BELOW $50,000 - FIRST TIME SINCE AUG 2024"),
    ("ASIA", scene_kim_china,
     "KIM ENDS FIRST STATE VISIT TO CHINA"),
    ("USA", scene_fort_hood,
     "FORT HOOD SHOOTER FACES FIRING SQUAD TODAY"),
    ("LEBANON", scene_lebanon,
     "GRENADE WOUNDS TROOPS AMID HEZBOLLAH PROTESTS"),
    ("CLIMATE", scene_elnino,
     "SUPER EL NINO TO LAST INTO 2027, WARNS WMO"),
    ("PAPUA", scene_papua,
     "62 KILLED IN PAPUA UNREST, POLICE SAY"),
    ("CHESS", scene_chess,
     "SINDAROV LEADS GUKESH 5.5-3.5 AFTER GAME 9 DRAW"),
    ("NORWAY", scene_nobel,
     "NORWAY OUSTS NOBEL PEACE CHIEF - A FIRST IN 125 YEARS"),
    ("RUSSIA", scene_sarov,
     "FIRE KILLS 5 AT RUSSIA'S NUCLEAR CENTRE"),
    ("CUBA", scene_cuba,
     "CUBA CONDEMNS JET FLYING OVER HAVANA"),
]


def build():
    cv = Canvas(W, H, PAPER)
    cv.rect(0, 0, W, H, PAPER)
    cv.rect(6, 6, W - 12, H - 12, PAPER)          # frame
    # frame border (2 px)
    cv.hline(6, 6, W - 12, INK, 2)
    cv.hline(6, H - 8, W - 12, INK, 2)
    cv.vline(6, 6, H - 12, INK, 2)
    cv.vline(W - 8, 6, H - 12, INK, 2)

    # ---- masthead
    cv.text_centred(W // 2, 24, "THE WORLD IN ONE DAY", 5, INK)
    cv.hline(24, 104, W - 48, INK, 2)
    cv.text_centred(W // 2, 114, "SATURDAY 5 DECEMBER 2026", 3, RED)
    cv.hline(24, 142, W - 48, INK, 1)

    # ---- lead story: Gaza storm
    lx, ly, lw, lh = 24, 154, W - 48, 176
    cv.rect(lx, ly, lw, lh, LIGHT)
    cv.hline(lx, ly, lw, INK, 2)
    cv.hline(lx, ly + lh - 2, lw, INK, 2)
    cv.vline(lx, ly, lh, INK, 2)
    cv.vline(lx + lw - 2, ly, lh, INK, 2)
    scene_gaza_storm(cv, lx + 2, ly + 2, 400, lh - 4)
    tx = lx + 414
    cv.text(tx, ly + 14, "GAZA", 2, RED)
    cv.text(tx, ly + 34, "STORM FLOODS", 3, INK)
    cv.text(tx, ly + 62, "GAZA CAMPS", 3, INK)
    body = [
        "22,500 TENTS WRECKED AS WINTER",
        "RAIN SWAMPS THE STRIP; A BOY",
        "AGED 5 IS KILLED. AID GROUPS",
        "WARN OF A WORSENING CRISIS.",
    ]
    for i, ln in enumerate(body):
        cv.text(tx, ly + 100 + i * 16, ln, 1, INK)

    # ---- grid of 12 panels: 4 columns x 3 rows
    gx, gy = 24, 344
    pw, ph = 239, 207
    gap = 12
    for i, (kicker, scene, headline) in enumerate(PANELS):
        col, row = i % 4, i // 4
        px = gx + col * (pw + gap)
        py = gy + row * (ph + gap)
        cv.rect(px, py, pw, ph, (255, 255, 255))
        cv.hline(px, py, pw, INK, 2)
        cv.hline(px, py + ph - 2, pw, INK, 2)
        cv.vline(px, py, ph, INK, 2)
        cv.vline(px + pw - 2, py, ph, INK, 2)
        scene(cv, px + 2, py + 2, pw - 4, 104)
        cv.hline(px + 8, py + 112, pw - 16, GREY, 1)
        cv.text(px + 10, py + 120, kicker, 1, RED)
        lines = cv.wrap(headline, 2, pw - 20)
        for j, ln in enumerate(lines[:4]):
            cv.text(px + 10, py + 138 + j * 15, ln, 2, INK)

    # ---- footer
    cv.text_centred(W // 2, 998, "DRAWN FROM THE DAY'S REPORTING", 1, GREY)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(build(), path)
    print(f"wrote {path} ({size} bytes, 1024x1024)")


if __name__ == "__main__":
    main()
