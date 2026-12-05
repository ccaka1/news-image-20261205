#!/usr/bin/env python3
"""One Day in the World: Saturday 5 December 2026.

Standard library only. Draws a 1024x1024 newspaper front page summing up
the day's world news and writes it to /output/entry.png (or
$MAKEFUN_OUTPUT_DIR/entry.png when run outside the grader).
No network, no clock, no randomness: two runs write identical bytes.

    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""
import os
import struct
import zlib
from pathlib import Path

W = H = 1024
PAPER = (247, 242, 230)
INK = (24, 22, 20)
NAVY = (18, 34, 64)
RED = (178, 34, 28)
WHITE = (255, 255, 255)
SKY = (126, 178, 220)
SKY2 = (84, 130, 184)
SEA = (24, 92, 140)
SAND = (232, 204, 150)
ROCK = (110, 96, 84)
ROCK2 = (76, 66, 58)
FIRE = (232, 92, 32)
FLAME = (250, 186, 44)
SMOKE = (128, 126, 120)
GREY = (96, 94, 88)
GREEN = (46, 128, 74)
GOLD = (216, 164, 40)
TEAL = (28, 140, 140)


class Canvas:
    def __init__(self):
        self.px = bytearray(PAPER * (W * H))

    def set(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(W, x + w), min(H, y + h)
        row = bytes(c) * max(0, x1 - x0)
        for yy in range(y0, y1):
            i = (yy * W + x0) * 3
            self.px[i:i + len(row)] = row

    def line(self, x0, y0, x1, y1, c, t=3):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        r = t // 2
        for s in range(steps + 1):
            x = round(x0 + (x1 - x0) * s / steps)
            y = round(y0 + (y1 - y0) * s / steps)
            self.rect(x - r, y - r, t, t, c)

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= r else 0
            self.rect(cx - dx, yy, 2 * dx + 1, 1, c)

    def ring(self, cx, cy, r, c, t=3):
        for a in range(0, 360):
            import math
            x = round(cx + r * math.cos(math.radians(a)))
            y = round(cy + r * math.sin(math.radians(a)))
            self.rect(x - t // 2, y - t // 2, t, t, c)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for yy in range(min(ys), max(ys) + 1):
            xs = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if y0 == y1:
                    continue
                if min(y0, y1) <= yy < max(y0, y1):
                    xs.append(x0 + (x1 - x0) * (yy - y0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(round(xs[i]), yy, round(xs[i + 1] - xs[i]) + 1, 1, c)

    def frame(self, x, y, w, h, c=INK, t=4):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)


# Stroke glyphs on a 4x6 grid, y pointing down. Each glyph is a list of
# polylines; a polyline is a list of (x, y) points.
GLYPHS = {
    "A": [[(0, 6), (2, 0), (4, 6)], [(1, 4), (3, 4)]],
    "B": [[(0, 0), (0, 6)], [(0, 0), (3, 0), (4, 1), (4, 2), (3, 3), (0, 3)],
          [(3, 3), (4, 4), (4, 5), (3, 6), (0, 6)]],
    "C": [[(4, 1), (3, 0), (1, 0), (0, 1), (0, 5), (1, 6), (3, 6), (4, 5)]],
    "D": [[(0, 0), (0, 6)], [(0, 0), (2, 0), (4, 2), (4, 4), (2, 6), (0, 6)]],
    "E": [[(4, 0), (0, 0), (0, 6), (4, 6)], [(0, 3), (3, 3)]],
    "F": [[(4, 0), (0, 0), (0, 6)], [(0, 3), (3, 3)]],
    "G": [[(4, 1), (3, 0), (1, 0), (0, 1), (0, 5), (1, 6), (3, 6), (4, 5),
           (4, 3), (2, 3)]],
    "H": [[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3), (4, 3)]],
    "I": [[(1, 0), (3, 0)], [(2, 0), (2, 6)], [(1, 6), (3, 6)]],
    "J": [[(4, 0), (4, 5), (3, 6), (1, 6), (0, 5)]],
    "K": [[(0, 0), (0, 6)], [(4, 0), (0, 3), (4, 6)]],
    "L": [[(0, 0), (0, 6), (4, 6)]],
    "M": [[(0, 6), (0, 0), (2, 3), (4, 0), (4, 6)]],
    "N": [[(0, 6), (0, 0), (4, 6), (4, 0)]],
    "O": [[(1, 0), (3, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 1),
           (1, 0)]],
    "P": [[(0, 6), (0, 0), (3, 0), (4, 1), (4, 2), (3, 3), (0, 3)]],
    "Q": [[(1, 0), (3, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 1),
           (1, 0)], [(2, 4), (4, 6)]],
    "R": [[(0, 6), (0, 0), (3, 0), (4, 1), (4, 2), (3, 3), (0, 3)],
          [(2, 3), (4, 6)]],
    "S": [[(4, 1), (3, 0), (1, 0), (0, 1), (0, 2), (1, 3), (3, 3), (4, 4),
           (4, 5), (3, 6), (1, 6), (0, 5)]],
    "T": [[(0, 0), (4, 0)], [(2, 0), (2, 6)]],
    "U": [[(0, 0), (0, 5), (1, 6), (3, 6), (4, 5), (4, 0)]],
    "V": [[(0, 0), (2, 6), (4, 0)]],
    "W": [[(0, 0), (1, 6), (2, 2), (3, 6), (4, 0)]],
    "X": [[(0, 0), (4, 6)], [(4, 0), (0, 6)]],
    "Y": [[(0, 0), (2, 3), (4, 0)], [(2, 3), (2, 6)]],
    "Z": [[(0, 0), (4, 0), (0, 6), (4, 6)]],
    "0": [[(1, 0), (3, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 1),
           (1, 0)]],
    "1": [[(1, 1), (2, 0), (2, 6)], [(1, 6), (3, 6)]],
    "2": [[(0, 1), (1, 0), (3, 0), (4, 1), (4, 2), (0, 6), (4, 6)]],
    "3": [[(0, 1), (1, 0), (3, 0), (4, 1), (4, 2), (3, 3), (1, 3)],
          [(3, 3), (4, 4), (4, 5), (3, 6), (1, 6), (0, 5)]],
    "4": [[(3, 6), (3, 0), (0, 4), (4, 4)]],
    "5": [[(4, 0), (0, 0), (0, 3), (3, 3), (4, 4), (4, 5), (3, 6), (1, 6),
           (0, 5)]],
    "6": [[(4, 1), (3, 0), (1, 0), (0, 2), (0, 5), (1, 6), (3, 6), (4, 5),
           (4, 4), (3, 3), (0, 3)]],
    "7": [[(0, 0), (4, 0), (2, 6)]],
    "8": [[(1, 0), (3, 0), (4, 1), (4, 2), (3, 3), (1, 3), (0, 2), (0, 1),
           (1, 0)], [(1, 3), (3, 3), (4, 4), (4, 5), (3, 6), (1, 6),
                     (0, 5), (0, 4), (1, 3)]],
    "9": [[(0, 5), (1, 6), (3, 6), (4, 4), (4, 1), (3, 0), (1, 0), (0, 1),
           (0, 2), (1, 3), (4, 3)]],
    ".": [[(2, 6), (2, 6)]],
    ",": [[(2, 5), (1, 6)]],
    ":": [[(2, 1), (2, 1)], [(2, 5), (2, 5)]],
    "'": [[(2, 0), (2, 2)]],
    "-": [[(0, 3), (4, 3)]],
    "/": [[(0, 6), (4, 0)]],
    "%": [[(0, 6), (4, 0)], [(0, 1), (1, 0), (2, 1), (1, 2), (0, 1)],
          [(2, 5), (3, 4), (4, 5), (3, 6), (2, 5)]],
    "$": [[(4, 1), (3, 0), (1, 0), (0, 1), (0, 2), (1, 3), (3, 3), (4, 4),
           (4, 5), (3, 6), (1, 6), (0, 5)], [(2, 0), (2, 6)]],
    "+": [[(2, 1), (2, 5)], [(0, 3), (4, 3)]],
    " ": [],
}


def text_width(s, scale):
    return len(s) * 5 * scale - scale


def draw_text(cv, x, y, s, scale, c, t=None):
    t = t or max(2, round(scale * 0.9))
    cx = x
    for ch in s.upper():
        for stroke in GLYPHS.get(ch, []):
            pts = [(round(cx + gx * scale), round(y + gy * scale))
                   for gx, gy in stroke]
            if len(pts) == 1:
                cv.rect(pts[0][0] - t // 2, pts[0][1] - t // 2, t, t, c)
            for a, b in zip(pts, pts[1:]):
                cv.line(a[0], a[1], b[0], b[1], c, t)
        cx += 5 * scale


def centred(cv, y, s, scale, c, t=None):
    draw_text(cv, round((W - text_width(s, scale)) / 2), y, s, scale, c, t)


def flames(cv, x, y, w, h):
    for i in range(5):
        fx = x + i * w // 5
        fh = h - (i % 3) * h // 5
        cv.poly([(fx, y), (fx + w // 10, y - fh), (fx + w // 5, y)], FIRE)
        cv.poly([(fx + w // 20, y), (fx + w // 10, y - fh * 2 // 3),
                 (fx + 3 * w // 20, y)], FLAME)


def smoke(cv, x, y, n=4):
    for i in range(n):
        cv.circle(x + i * 22, y - i * 13, 12 + i * 4, SMOKE)


def caption(cv, x, y, w, head, sub):
    cv.rect(x, y, w, 58, NAVY)
    draw_text(cv, x + 16, y + 7, head, 4, WHITE)
    draw_text(cv, x + 16, y + 36, sub, 2.6, FLAME)


def lead_panel(cv):
    x, y, w, h = 24, 176, 976, 300
    for i in range(6):
        cv.rect(x, y + i * 30, w, 30,
                tuple(SKY[j] + (SKY2[j] - SKY[j]) * i // 6 for j in range(3)))
    cv.circle(x + 880, y + 52, 34, FLAME)
    cv.rect(x, y + 180, w, 62, SEA)
    for i in range(14):
        cv.line(x + 30 + i * 68, y + 205 + (i % 3) * 12,
                x + 70 + i * 68, y + 205 + (i % 3) * 12, WHITE, 3)
    # Tanker on fire, centre right.
    tx, ty = x + 470, y + 168
    cv.poly([(tx, ty), (tx + 380, ty), (tx + 340, ty + 42), (tx + 40, ty + 42)],
            (40, 40, 48))
    cv.rect(tx + 30, ty - 34, 90, 34, RED)
    cv.rect(tx + 130, ty - 34, 90, 34, TEAL)
    cv.rect(tx + 230, ty - 34, 80, 34, GOLD)
    cv.rect(tx + 330, ty - 58, 36, 58, WHITE)
    cv.rect(tx + 336, ty - 50, 24, 12, NAVY)
    flames(cv, tx + 120, ty - 34, 190, 74)
    smoke(cv, tx + 200, ty - 96, 4)
    # Falling jet, top left, with smoke trail.
    cv.line(x + 70, y + 26, x + 250, y + 96, SMOKE, 7)
    cv.poly([(x + 352, y + 126), (x + 262, y + 92), (x + 246, y + 104),
             (x + 282, y + 118), (x + 258, y + 146), (x + 292, y + 132),
             (x + 322, y + 140)], INK)
    cv.poly([(x + 246, y + 84), (x + 272, y + 96), (x + 248, y + 108)], RED)
    # Parachute with the rescued pilot.
    px, py = x + 392, y + 66
    cv.poly([(px - 42, py), (px - 20, py - 30), (px + 20, py - 30),
             (px + 42, py)], RED)
    cv.line(px - 42, py, px, py + 40, INK, 3)
    cv.line(px + 42, py, px, py + 40, INK, 3)
    cv.circle(px, py + 48, 8, INK)
    cv.line(px, py + 56, px, py + 82, INK, 5)
    cv.line(px, py + 82, px - 14, py + 104, INK, 5)
    cv.line(px, py + 82, px + 14, py + 104, INK, 5)
    cv.rect(x, y + h - 58, w, 58, NAVY)
    draw_text(cv, x + 18, y + h - 50, "F-16 DOWN NEAR HORMUZ", 5, WHITE)
    draw_text(cv, x + 612, y + h - 52, "PILOT RESCUED", 3.4, FLAME)
    draw_text(cv, x + 612, y + h - 26, "TANKERS BURN OFF UAE", 2.6, WHITE)
    cv.frame(x, y, w, h)


def mine_panel(cv, x, y, w, h):
    cv.rect(x, y, w, h - 58, (238, 214, 170))
    cv.poly([(x, y + 142), (x + 150, y + 30), (x + 300, y + 142)], ROCK)
    cv.poly([(x + 180, y + 142), (x + 350, y + 16), (x + w, y + 142)], ROCK2)
    cv.circle(x + 62, y + 44, 26, FLAME)
    # Mine entrance and rails.
    cv.rect(x + 196, y + 92, 88, 50, INK)
    cv.circle(x + 240, y + 92, 44, INK)
    cv.line(x + 214, y + 142, x + 170, y + h - 58, GREY, 4)
    cv.line(x + 266, y + 142, x + 310, y + h - 58, GREY, 4)
    for i in range(4):
        cv.line(x + 196 - i * 8, y + 148 + i * 2, x + 284 + i * 8,
                y + 148 + i * 2, ROCK2, 4)
    for gx, gy in [(x + 96, y + 128), (x + 126, y + 138), (x + 360, y + 130),
                   (x + 392, y + 140)]:
        cv.circle(gx, gy, 11, GOLD)
    caption(cv, x, y + h - 58, w, "PAKISTAN MINE ATTACK",
            "5 DEAD - ABOUT 24 HOSTAGES")
    cv.frame(x, y, w, h)


def tunnel_panel(cv, x, y, w, h):
    cv.rect(x, y, w, h - 58, (150, 190, 150))
    cv.poly([(x, y + 142), (x + 240, y + 8), (x + w, y + 142)], (88, 128, 92))
    cv.rect(x + 150, y + 66, 180, 76, INK)
    cv.circle(x + 240, y + 66, 90, INK)
    cv.rect(x + 150, y + 66, 180, 76, INK)
    cv.poly([(x + 196, y + 142), (x + 232, y + 96), (x + 248, y + 96),
             (x + 284, y + 142)], GREY)
    # Burning truck at the tunnel mouth.
    tx, ty = x + 196, y + 104
    cv.rect(tx, ty - 30, 62, 34, WHITE)
    cv.rect(tx + 62, ty - 20, 26, 24, RED)
    cv.circle(tx + 16, ty + 8, 9, INK)
    cv.circle(tx + 70, ty + 8, 9, INK)
    flames(cv, tx - 4, ty - 30, 96, 58)
    smoke(cv, tx + 34, ty - 78, 3)
    caption(cv, x, y + h - 58, w, "FUJIAN TUNNEL FIRE",
            "TRUCK BLAZE KILLS 26")
    cv.frame(x, y, w, h)


def kyiv_panel(cv, x, y, w, h):
    cv.rect(x, y, w, h - 58, (70, 84, 120))
    for bx, bw, bh, c in [(x + 24, 84, 110, (52, 56, 72)),
                          (x + 126, 104, 132, (64, 68, 84)),
                          (x + 330, 118, 96, (52, 56, 72))]:
        cv.rect(bx, y + 142 - bh, bw, bh, c)
        for wy in range(y + 142 - bh + 12, y + 128, 24):
            for wx in range(bx + 12, bx + bw - 12, 24):
                cv.rect(wx, wy, 11, 13, FLAME)
    # Missile diving in and the blast over the mall roof.
    cv.line(x + 420, y + 14, x + 292, y + 74, WHITE, 6)
    cv.poly([(x + 292, y + 74), (x + 318, y + 62), (x + 306, y + 88)], RED)
    flames(cv, x + 218, y + 52, 130, 66)
    smoke(cv, x + 300, y + 30, 3)
    cv.rect(x + 246, y + 52, 120, 90, (44, 46, 60))
    cv.rect(x + 262, y + 70, 88, 16, TEAL)
    caption(cv, x, y + h - 58, w, "KYIV MALL STRUCK",
            "RUSSIAN STRIKE KILLS 4")
    cv.frame(x, y, w, h)


def gambia_panel(cv, x, y, w, h):
    cv.rect(x, y, w, h - 58, (252, 226, 170))
    cv.circle(x + 420, y + 42, 30, FLAME)
    cv.rect(x, y + 122, w, 20, SAND)
    # Ballot box with a paper going in.
    bx, by = x + 176, y + 66
    cv.rect(bx, by, 128, 76, TEAL)
    cv.rect(bx, by, 128, 14, NAVY)
    cv.rect(bx + 44, by - 44, 40, 46, WHITE)
    cv.frame(bx + 44, by - 44, 40, 46, GREY, 3)
    cv.line(bx + 52, by - 24, bx + 62, by - 12, GREEN, 5)
    cv.line(bx + 62, by - 12, bx + 78, by - 36, GREEN, 5)
    # Voters queueing either side.
    for i, vx in enumerate([x + 66, x + 118, x + 356, x + 408]):
        c = [RED, NAVY, GREEN, GOLD][i]
        cv.circle(vx, y + 82, 13, (120, 82, 56))
        cv.line(vx, y + 95, vx, y + 124, c, 9)
        cv.line(vx, y + 124, vx - 11, y + 142, INK, 6)
        cv.line(vx, y + 124, vx + 11, y + 142, INK, 6)
    caption(cv, x, y + h - 58, w, "GAMBIA VOTES",
            "BARROW SEEKS THIRD TERM")
    cv.frame(x, y, w, h)


def build():
    cv = Canvas()
    cv.rect(0, 0, W, 112, NAVY)
    centred(cv, 20, "ONE DAY IN THE WORLD", 7.4, WHITE)
    centred(cv, 76, "THE DAY'S WORLD NEWS IN ONE IMAGE", 3, FLAME)
    cv.rect(0, 112, W, 50, RED)
    centred(cv, 122, "SATURDAY 5 DECEMBER 2026", 5, WHITE)
    lead_panel(cv)
    mine_panel(cv, 24, 492, 480, 200)
    tunnel_panel(cv, 520, 492, 480, 200)
    kyiv_panel(cv, 24, 708, 480, 200)
    gambia_panel(cv, 520, 708, 480, 200)
    cv.rect(0, 924, W, 100, INK)
    centred(cv, 938, "US STOCKS -1.47% ON AI WORRIES - BITCOIN $42,000",
            3.2, WHITE)
    centred(cv, 972, "EL NINO STRONGEST ON RECORD - GAZA CAMPS FLOOD",
            3.2, FLAME)
    return cv


def write_png(cv, path):
    raw = b"".join(b"\x00" + bytes(cv.px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes(png)
    return len(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    size = write_png(build(), os.path.join(out_dir, "entry.png"))
    print(f"wrote {out_dir}/entry.png ({size} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
