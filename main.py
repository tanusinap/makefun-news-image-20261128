#!/usr/bin/env python3
"""THE WORLD IN ONE DAY - Saturday 28 November 2026.

A pure-stdlib Python program that draws a one-page newspaper front page
summing up the world news of Saturday 28 November 2026 and writes it to
/output/entry.png. No network, no external files, deterministic output.

Run: python3 main.py [output-path]   (default /output/entry.png)
"""

import os
import struct
import sys
import zlib

W = 1024
H = 1024

PAPER = (247, 241, 222)
INK = (24, 22, 18)
RED = (178, 34, 28)
DARKRED = (128, 20, 16)
BLUE = (38, 84, 138)
SKY = (178, 208, 226)
SKY2 = (214, 230, 238)
GOLD = (212, 160, 44)
GREY = (110, 104, 90)
LIGHT = (232, 224, 198)
GREEN = (46, 110, 62)
ORANGE = (214, 110, 32)
WHITE = (255, 255, 255)
BLACK = (10, 10, 10)

# ---------------------------------------------------------------- font ----
# 5x7 bitmap font, one tuple of 7 rows per glyph, bit 4 = leftmost pixel.
FONT = {
    "A": (14, 17, 17, 31, 17, 17, 17), "B": (30, 17, 17, 30, 17, 17, 30),
    "C": (14, 17, 16, 16, 16, 17, 14), "D": (30, 17, 17, 17, 17, 17, 30),
    "E": (31, 16, 16, 30, 16, 16, 31), "F": (31, 16, 16, 30, 16, 16, 16),
    "G": (14, 17, 16, 23, 17, 17, 15), "H": (17, 17, 17, 31, 17, 17, 17),
    "I": (14, 4, 4, 4, 4, 4, 14), "J": (7, 2, 2, 2, 2, 18, 12),
    "K": (17, 18, 20, 24, 20, 18, 17), "L": (16, 16, 16, 16, 16, 16, 31),
    "M": (17, 27, 21, 21, 17, 17, 17), "N": (17, 25, 21, 19, 17, 17, 17),
    "O": (14, 17, 17, 17, 17, 17, 14), "P": (30, 17, 17, 30, 16, 16, 16),
    "Q": (14, 17, 17, 17, 21, 18, 13), "R": (30, 17, 17, 30, 20, 18, 17),
    "S": (15, 16, 16, 14, 1, 1, 30), "T": (31, 4, 4, 4, 4, 4, 4),
    "U": (17, 17, 17, 17, 17, 17, 14), "V": (17, 17, 17, 17, 17, 10, 4),
    "W": (17, 17, 17, 21, 21, 21, 10), "X": (17, 17, 10, 4, 10, 17, 17),
    "Y": (17, 17, 10, 4, 4, 4, 4), "Z": (31, 1, 2, 4, 8, 16, 31),
    "0": (14, 17, 19, 21, 25, 17, 14), "1": (4, 12, 4, 4, 4, 4, 14),
    "2": (14, 17, 1, 6, 8, 16, 31), "3": (31, 2, 4, 2, 1, 17, 14),
    "4": (2, 6, 10, 18, 31, 2, 2), "5": (31, 16, 30, 1, 1, 17, 14),
    "6": (6, 8, 16, 30, 17, 17, 14), "7": (31, 1, 2, 4, 8, 8, 8),
    "8": (14, 17, 17, 14, 17, 17, 14), "9": (14, 17, 17, 15, 1, 2, 12),
    " ": (0, 0, 0, 0, 0, 0, 0), ".": (0, 0, 0, 0, 0, 12, 12),
    ",": (0, 0, 0, 0, 12, 4, 8), ":": (0, 12, 12, 0, 12, 12, 0),
    ";": (0, 12, 12, 0, 12, 4, 8), "!": (4, 4, 4, 4, 4, 0, 4),
    "?": (14, 17, 1, 6, 4, 0, 4), "'": (4, 4, 8, 0, 0, 0, 0),
    '"': (10, 10, 10, 0, 0, 0, 0), "-": (0, 0, 0, 14, 0, 0, 0),
    "(": (2, 4, 8, 8, 8, 4, 2), ")": (8, 4, 2, 2, 2, 4, 8),
    "/": (1, 2, 2, 4, 8, 8, 16), "&": (12, 18, 20, 8, 21, 18, 13),
    "%": (25, 26, 2, 4, 8, 11, 19), "$": (4, 15, 20, 14, 5, 30, 4),
    "+": (0, 4, 4, 14, 4, 4, 0), "=": (0, 0, 31, 0, 31, 0, 0),
    "*": (0, 21, 14, 31, 14, 21, 0), "#": (10, 10, 31, 10, 31, 10, 10),
    "_": (0, 0, 0, 0, 0, 0, 31), "[": (14, 8, 8, 8, 8, 8, 14),
    "]": (14, 2, 2, 2, 2, 2, 14), ">": (16, 8, 4, 2, 4, 8, 16),
    "<": (2, 4, 8, 16, 8, 4, 2), "@": (14, 17, 23, 21, 22, 16, 14),
    "^": (4, 10, 17, 0, 0, 0, 0), "~": (0, 0, 9, 22, 0, 0, 0),
}


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def wrap_text(text, max_width, scale):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    max_chars = max(1, (max_width + scale) // (6 * scale))
    lines = []
    for para in text.split("\n"):
        words = para.split(" ")
        cur = ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if len(trial) <= max_chars:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                while len(word) > max_chars:
                    lines.append(word[:max_chars])
                    word = word[max_chars:]
                cur = word
        if cur:
            lines.append(cur)
    return lines


# -------------------------------------------------------------- canvas ----
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill(bg)

    def fill(self, color):
        r, g, b = color
        self.px[:] = bytes((r, g, b)) * (self.w * self.h)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        r, g, b = color
        row = bytes((r, g, b)) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, color):
        self.rect(x, y, w, 1, color)

    def vline(self, x, y, h, color):
        self.rect(x, y, 1, h, color)

    def frame(self, x, y, w, h, color, t=1):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def ring(self, cx, cy, r, color):
        for a in range(360):
            import math
            x = cx + int(r * math.cos(math.radians(a)))
            y = cy + int(r * math.sin(math.radians(a)))
            self.set(x, y, color)

    def poly(self, pts, color):
        """Scanline fill of a polygon given as [(x, y), ...]."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.rect(int(xs[j]), y, max(1, int(xs[j + 1]) - int(xs[j])), 1, color)

    def vgrad(self, x, y, w, h, top, bottom):
        for i in range(h):
            t = i / max(1, h - 1)
            c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
            self.rect(x, y + i, w, 1, c)

    def text(self, x, y, s, scale, color):
        s = s.upper()
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT["?"])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.rect(cx + col * scale, y + row * scale, scale, scale, color)
            cx += 6 * scale
        return cx

    def text_center(self, cx, y, s, scale, color):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, color)

    def para(self, x, y, s, scale, color, max_w, leading=None):
        if leading is None:
            leading = 7 * scale + 2
        yy = y
        for line in wrap_text(s, max_w, scale):
            self.text(x, yy, line, scale, color)
            yy += leading
        return yy


# ------------------------------------------------------------------ png ----
def write_png(canvas, path):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    data = b"\x89PNG\r\n\x1a\n"
    data += chunk(b"IHDR", ihdr)
    data += chunk(b"IDAT", comp)
    data += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(data)
    return len(data)

# -------------------------------------------------------------- scenes ----
def skyline(c, x, y, w, h, heights, color):
    n = len(heights)
    bw = w // n
    for i, hh in enumerate(heights):
        bh = int(h * hh)
        c.rect(x + i * bw, y + h - bh, bw - 2, bh, color)


def starburst(c, cx, cy, r, color):
    for k in range(12):
        import math
        a = math.radians(k * 30)
        c.line(cx, cy, cx + int(r * math.cos(a)), cy + int(r * math.sin(a)), color)


def draw_scene(c, kind, x, y, w, h):
    """Small flat illustration for one story, inside box (x, y, w, h)."""
    if kind == "blast":
        c.vgrad(x, y, w, h, (232, 190, 120), (150, 90, 60))
        skyline(c, x, y + h - 26, w, 26, [0.5, 0.9, 0.4, 0.7, 0.3, 0.8], (60, 45, 35))
        c.disc(x + w // 2, y + h // 2 - 6, 14, GOLD)
        c.disc(x + w // 2, y + h // 2 - 6, 9, ORANGE)
        starburst(c, x + w // 2, y + h // 2 - 6, 22, (90, 40, 20))
        c.rect(x + w // 2 - 3, y + h - 12, 6, 12, (40, 30, 22))
    elif kind == "vote":
        c.vgrad(x, y, w, h, SKY, SKY2)
        c.rect(x + w // 2 - 26, y + h - 34, 52, 30, BLUE)
        c.rect(x + w // 2 - 26, y + h - 40, 52, 7, DARKRED)
        c.rect(x + w // 2 - 14, y + h - 52, 28, 14, WHITE)
        c.line(x + w // 2 - 10, y + h - 45, x + w // 2 - 3, y + h - 40, RED)
        c.line(x + w // 2 - 3, y + h - 40, x + w // 2 + 11, y + h - 50, RED)
        c.disc(x + 22, y + 16, 8, GOLD)
        c.disc(x + w - 22, y + 20, 6, GOLD)
    elif kind == "strike":
        c.vgrad(x, y, w, h, (70, 60, 80), (30, 26, 34))
        skyline(c, x, y + h - 24, w, 24, [0.6, 0.3, 0.8, 0.5, 0.9, 0.4], (18, 16, 20))
        c.disc(x + w - 30, y + 18, 9, (220, 200, 160))
        c.line(x + 20, y + 14, x + w - 40, y + h - 30, (200, 120, 60))
        c.disc(x + w - 40, y + h - 30, 6, ORANGE)
        starburst(c, x + w - 40, y + h - 30, 14, GOLD)
    elif kind == "polls":
        c.vgrad(x, y, w, h, SKY2, (200, 215, 225))
        bars = [0.45, 0.62, 0.30, 0.52]
        cols = [RED, BLUE, GOLD, GREEN]
        bw = w // 5
        for i, (v, col) in enumerate(zip(bars, cols)):
            bh = int((h - 18) * v)
            c.rect(x + 10 + i * bw, y + h - 8 - bh, bw - 8, bh, col)
        c.line(x + 6, y + h - 8, x + w - 6, y + h - 8, INK)
    elif kind == "drones":
        c.vgrad(x, y, w, h, (16, 24, 48), (50, 70, 110))
        for dx, dy in [(18, 12), (40, 26), (70, 10), (95, 30), (120, 14), (150, 24), (180, 10)]:
            c.disc(x + dx % w, y + dy, 2, WHITE)
        c.disc(x + w - 34, y + 16, 10, (230, 220, 180))
        c.rect(x + w // 2 - 26, y + h // 2 - 4, 52, 8, (180, 180, 190))
        c.rect(x + w // 2 - 6, y + h // 2 - 10, 12, 6, (180, 180, 190))
        c.line(x + w // 2 - 26, y + h // 2, x + w // 2 - 40, y + h // 2 - 12, (180, 180, 190))
    elif kind == "missile":
        c.vgrad(x, y, w, h, (240, 190, 130), (190, 120, 70))
        skyline(c, x, y + h - 22, w, 22, [0.7, 0.4, 0.9, 0.5, 0.6], (80, 60, 40))
        c.line(x + 14, y + h - 22, x + w // 2, y + 12, (120, 60, 30))
        c.disc(x + w // 2, y + 12, 7, RED)
        c.disc(x + w // 2, y + 12, 3, GOLD)
        c.rect(x + w - 34, y + h - 44, 8, 22, (120, 90, 60))
        c.rect(x + w - 38, y + h - 50, 16, 6, DARKRED)
    elif kind == "clinic":
        c.vgrad(x, y, w, h, SKY2, (225, 220, 200))
        c.rect(x + 14, y + h - 40, w - 28, 36, WHITE)
        c.frame(x + 14, y + h - 40, w - 28, 36, INK, 2)
        c.rect(x + w // 2 - 4, y + h - 36, 8, 20, RED)
        c.rect(x + w // 2 - 10, y + h - 30, 20, 8, RED)
        c.disc(x + w - 22, y + 14, 7, GOLD)
        skyline(c, x, y + h - 6, w, 6, [0.5, 0.8, 0.4], (90, 80, 70))
    elif kind == "parliament":
        c.vgrad(x, y, w, h, SKY, SKY2)
        c.rect(x + w // 2 - 40, y + h - 40, 80, 36, (200, 190, 160))
        c.rect(x + w // 2 - 48, y + h - 46, 96, 7, DARKRED)
        for i in range(5):
            c.rect(x + w // 2 - 36 + i * 16, y + h - 34, 8, 30, WHITE)
        c.disc(x + 20, y + 14, 8, GOLD)
        c.rect(x, y + h - 4, w, 4, GREEN)
    elif kind == "court":
        c.vgrad(x, y, w, h, (200, 190, 170), (150, 135, 115))
        c.rect(x + w // 2 - 44, y + 10, 88, 10, (90, 70, 50))
        for i in range(4):
            c.rect(x + w // 2 - 40 + i * 22, y + 20, 10, h - 30, (120, 100, 70))
        c.rect(x + w // 2 - 48, y + h - 12, 96, 8, (90, 70, 50))
    elif kind == "budget":
        c.vgrad(x, y, w, h, SKY2, (210, 220, 230))
        for i, hh in enumerate([0.35, 0.55, 0.42, 0.75, 0.6]):
            bh = int((h - 16) * hh)
            c.rect(x + 12 + i * (w // 6), y + h - 10 - bh, w // 7, bh, BLUE if i < 4 else GOLD)
        c.line(x + 8, y + h - 10, x + w - 8, y + h - 10, INK)
        c.disc(x + w - 24, y + 14, 9, GOLD)
        c.text(x + w - 28, y + 10, "$", 1, DARKRED)
    elif kind == "market":
        c.vgrad(x, y, w, h, (230, 240, 235), (200, 215, 205))
        pts = [(0, 0.6), (0.2, 0.5), (0.35, 0.65), (0.5, 0.45), (0.65, 0.5),
               (0.8, 0.3), (1.0, 0.18)]
        for i in range(len(pts) - 1):
            x0 = x + int(pts[i][0] * w)
            y0 = y + int(pts[i][1] * h)
            x1 = x + int(pts[i + 1][0] * w)
            y1 = y + int(pts[i + 1][1] * h)
            c.line(x0, y0, x1, y1, GREEN)
            c.line(x0, y0 + 1, x1, y1 + 1, GREEN)
        c.disc(x + int(pts[-1][0] * w) - 4, y + int(pts[-1][1] * h), 4, GREEN)
    elif kind == "flood":
        c.vgrad(x, y, w, h, (150, 170, 190), (90, 120, 150))
        c.rect(x, y + h - 26, w, 26, (60, 100, 150))
        for i in range(4):
            c.line(x + 8 + i * 40, y + h - 18 + (i % 2) * 6,
                   x + 30 + i * 40, y + h - 18 + (i % 2) * 6, WHITE)
        skyline(c, x, y + h - 40, w, 16, [0.6, 0.9, 0.5, 0.7], (70, 80, 90))
    else:  # generic globe scene
        c.vgrad(x, y, w, h, SKY, SKY2)
        c.disc(x + w // 2, y + h // 2, min(w, h) // 2 - 4, BLUE)
        c.disc(x + w // 2 - 8, y + h // 2 - 6, 8, GREEN)
        c.disc(x + w // 2 + 10, y + h // 2 + 8, 6, GREEN)
        c.ring(x + w // 2, y + h // 2, min(w, h) // 2 - 4, INK)


# ------------------------------------------------------------------ map ----
LAND = [
    # North America
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-75, 73), (-55, 60),
     (-60, 47), (-70, 42), (-75, 35), (-80, 25), (-85, 20), (-95, 16),
     (-105, 20), (-115, 28), (-125, 40), (-125, 49), (-140, 60), (-155, 58)],
    # Greenland
    [(-55, 60), (-45, 60), (-40, 70), (-55, 76), (-62, 70)],
    # South America
    [(-80, 10), (-75, 5), (-60, 0), (-50, 0), (-35, -8), (-40, -20),
     (-50, -30), (-60, -38), (-70, -50), (-73, -40), (-75, -20), (-80, -5)],
    # Africa
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28),
     (40, 15), (48, 11), (51, 10), (44, 0), (40, -10), (35, -20), (30, -30),
     (20, -35), (15, -30), (12, -18), (8, -2), (9, 4), (-8, 4)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 58), (28, 60), (30, 64), (25, 68), (20, 70),
     (15, 70), (10, 68), (5, 60), (0, 55), (-5, 50), (-10, 45)],
    # Asia
    [(30, 62), (40, 68), (60, 70), (80, 73), (100, 76), (120, 73),
     (140, 72), (160, 70), (170, 66), (162, 60), (158, 52), (142, 50),
     (140, 40), (130, 35), (122, 30), (110, 20), (105, 10), (100, 8),
     (95, 15), (90, 22), (80, 15), (75, 8), (70, 20), (60, 25), (55, 26),
     (50, 29), (45, 30), (40, 35), (35, 36), (30, 36)],
    # Australia
    [(113, -22), (114, -30), (120, -34), (130, -32), (140, -38), (150, -37),
     (153, -27), (146, -19), (142, -11), (136, -12), (132, -11), (126, -14),
     (122, -17), (118, -20)],
]

PLACES = [
    ("KUNAR", 71, 35), ("MYANMAR", 96, 21), ("TAIPEI", 121, 25),
    ("MADRID", -4, 40), ("KYIV", 30, 50), ("RIYADH", 47, 25),
    ("GAZA CITY", 34, 31), ("MELBOURNE", 145, -38), ("NAIROBI", 37, -1),
    ("BERLIN", 13, 52), ("WASHINGTON", -77, 39), ("LIMA", -77, -12),
]


def draw_map(c, x, y, w, h):
    c.rect(x, y, w, h, (196, 222, 236))
    c.frame(x, y, w, h, INK, 1)
    land_col = (238, 226, 196)
    for poly in LAND:
        pts = []
        for lon, lat in poly:
            px = x + int((lon + 180) / 360.0 * w)
            py = y + int((75 - lat) / 135.0 * h)
            pts.append((px, py))
        c.poly(pts, land_col)
    for i, (name, lon, lat) in enumerate(PLACES):
        px = x + int((lon + 180) / 360.0 * w)
        py = y + int((75 - lat) / 135.0 * h)
        c.disc(px, py, 6, RED)
        num = str(i + 1)
        c.text(px - text_width(num, 1) // 2, py - 3, num, 1, WHITE)
    return PLACES

# ------------------------------------------------------------------ data ----
HEROES = [
    ("AFGHANISTAN - KUNAR", "blast",
     "SCHOOL BLAST KILLS 10 CHILDREN IN KUNAR",
     "An explosion at a depot storing mining explosives beside a school "
     "in Asadabad killed 10 students and wounded about 110, most of them "
     "children. Officials blame negligence at the depot.",
     "AP / REUTERS"),
    ("TAIWAN - TAIPEI", "vote",
     "TAIWAN VOTES AS CHINA SENDS WARPLANES",
     "Voters cast ballots in local elections across 22 cities and "
     "counties, plus a referendum on reversing the nuclear-free policy, "
     "as China sent 33 warplanes and eight warships around the island. "
     "The opposition KMT held Taipei and New Taipei.",
     "REUTERS"),
    ("MYANMAR - SHAN STATE", "strike",
     "AIRSTRIKE ON WEDDING KILLS ABOUT 20",
     "Myanmar's military airstrikes killed dozens of civilians over "
     "several days. About 20 people died when a wedding venue was hit "
     "in the northeast, witnesses said.",
     "AP"),
]

MEDIUM = [
    ("SPAIN - MADRID", "polls",
     "SPAIN VOTES SUNDAY AS RIGHT LEADS POLLS",
     "Spaniards vote in a snap general election. Final polls put the "
     "conservative People's Party ahead of PM Sanchez's Socialists, "
     "with far-right Vox third."),
    ("UKRAINE - KYIV", "drones",
     "RUSSIA CLAIMS RECORD 1,246 DRONES DOWNED",
     "Moscow says its defences shot down 1,246 Ukrainian drones "
     "overnight, including 400 headed for Moscow, a claim not "
     "independently verified. Kyiv proposes a Black Sea ceasefire."),
    ("SAUDI ARABIA - RIYADH", "missile",
     "HOOTHIS AND RIYADH TRADE MISSILE FIRE",
     "Saudi defences intercepted a Houthi cruise missile aimed at "
     "Riyadh, the third weapon type fired at the kingdom in 72 hours. "
     "The Houthis claim hits on an airport, a refinery and power stations."),
    ("GAZA - GAZA CITY", "clinic",
     "ISRAELI STRIKE KILLS TWO MSF STAFF",
     "An Israeli strike killed two staff of medical charity Medecins "
     "Sans Frontieres outside a clinic in Gaza City late on Friday, "
     "bringing its staff killed in Gaza to 17."),
    ("AUSTRALIA - MELBOURNE", "parliament",
     "LABOR LOSES VICTORIA AFTER 12 YEARS",
     "Australia's conservatives won a landslide in Victoria's state "
     "election, ending 12 years of Labor government. Jess Wilson is "
     "set to become premier."),
    ("KENYA - MALINDI", "court",
     "CULT LEADER GUILTY OVER 123 DEATHS",
     "A court found doomsday cult leader Paul Mackenzie guilty of the "
     "manslaughter of 123 followers he told to fast to death in "
     "Shakahola forest."),
    ("GERMANY - BERLIN", "budget",
     "GERMANY PASSES RECORD EUR556BN BUDGET",
     "The Bundestag passed a record 2027 budget by 317 votes to 260, "
     "with EUR210.4bn in new borrowing, the second-highest since "
     "World War Two."),
    ("MARKETS - GLOBAL", "market",
     "STOCKS REBOUND AS AI FEARS EASE",
     "The S&P 500 gained 1.6% and the Nasdaq 2.31% as worries about AI "
     "profits eased. Gold rose 3.75% and Brent crude fell to $90.84 "
     "a barrel."),
]

BRIEF = [
    "PERU - Army helicopter crash kills eight in VRAEM valley",
    "PERU / ECUADOR - El Nino rains flood cities across both countries",
    "FRANCE - S&P keeps A+ rating but cuts outlook to negative",
    "ARGENTINA - Congress bans central bank printing money for the state",
    "ARGENTINA - Tribunal rejects bid to halt Falklands oil drilling",
    "GULF OF OMAN - US disables ship it says breached Iran blockade",
    "LIBYA - Ukraine says its drones sank Russian warship Merkury",
    "UKRAINE - Zelenskyy criticises Trump's friendship with Putin",
    "NORTH KOREA - Kim promises more nuclear arms, ignoring Trump",
    "NORTH KOREA - Hackers launder $6.3bn crypto haul, reports say",
    "CANADA - Top court upholds Quebec religious symbols ban",
    "PUERTO RICO - Thousands join Day of National Outrage protest",
    "WASHINGTON - Two American Airlines jets clip wingtips at airport",
    "CANARY ISLANDS - Eight bodies found on migrant boat",
    "GREECE - Hundreds of migrants rescued off the coast",
    "BLACK FRIDAY - US online sales hit $9.7bn by early evening",
    "TECH - OpenAI countersues Apple over trade secrets",
    "AVIATION - Norse Atlantic files for bankruptcy, halts flights",
    "BANKING - United Fidelity shut in biggest US failure since 2024",
    "SOUTH SUDAN - Voter registration ends for first elections since independence",
    "UGANDA - Africa's first trial of an mRNA Ebola vaccine begins",
    "HEALTH - WHO says measles progress has stalled worldwide",
    "TENNIS - Italy reach Davis Cup final, beating Czechia 2-1",
    "FOOTBALL - Nottingham Forest beat Chelsea 3-2",
    "FOOTBALL - US women beat El Salvador 8-0, seal World Cup place",
    "NEW YORK - Mayor Mamdani undergoes successful Achilles surgery",
    "WRESTLING - Bronson Reed, 38, dies; tributes pour in",
    "WASHINGTON - Trump calls for probe into federal GDP revisions",
    "BRAZIL - Lula picks banker Trabuco as finance minister",
]

TIMELINE = [
    ("OVERNIGHT", "Russia claims 1,246 drones downed"),
    ("MORNING", "Afghan school blast kills 10"),
    ("MIDDAY", "Taiwan votes; KMT holds Taipei"),
    ("AFTERNOON", "Germany passes EUR556bn budget"),
    ("EVENING", "Labor loses Victoria after 12 years"),
    ("NIGHT", "Spain heads to snap polls; markets rebound"),
]

TICKER = ("AFGHAN BLAST KILLS 10  -  TAIWAN VOTES  -  "
          "SPAIN VOTES SUNDAY")
REGIONS = "ASIA 5  EUROPE 8  AMERICAS 13  AFRICA 5  MIDDLE EAST 3  OCEANIA 1  GLOBAL 5"


# --------------------------------------------------------------- layout ----
def build():
    c = Canvas(W, H, PAPER)
    mx = 14
    # Masthead
    c.text_center(W // 2, 8, "THE WORLD IN ONE DAY", 6, INK)
    c.hline(mx, 56, W - 2 * mx, RED)
    c.text(mx, 62, "SATURDAY 28 NOVEMBER 2026", 2, INK)
    badge = "28 NOV"
    bw = text_width(badge, 2) + 16
    c.rect(W - mx - bw, 60, bw, 20, RED)
    c.text(W - mx - bw + 8, 64, badge, 2, WHITE)
    c.hline(mx, 84, W - 2 * mx, RED)
    # Ticker
    c.text_center(W // 2, 90, TICKER, 2, DARKRED)
    c.hline(mx, 110, W - 2 * mx, INK)
    c.text_center(W // 2, 116, REGIONS, 2, INK)
    # Map + legend (small, at the bottom of the top section)
    map_x, map_y, map_w, map_h = mx, 418, 300, 58
    draw_map(c, map_x, map_y, map_w, map_h)
    lx = map_x + map_w + 12
    c.text(lx, 418, "MAP - WHERE IT HAPPENED", 1, RED)
    c.hline(lx, 428, W - mx - lx, INK)
    for i, (name, lon, lat) in enumerate(PLACES):
        col = i % 4
        row = i // 4
        px = lx + col * 165
        py = 436 + row * 15
        c.disc(px + 5, py + 4, 6, RED)
        num = str(i + 1)
        c.text(px + 5 - text_width(num, 1) // 2, py + 1, num, 1, WHITE)
        c.text(px + 12, py, name, 1, INK)
    # Timeline
    c.text(mx, 378, "TIMELINE - UTC", 1, RED)
    c.hline(mx, 388, W - 2 * mx, INK)
    for i, (when, what) in enumerate(TIMELINE):
        col = i % 3
        row = i // 3
        tx = mx + col * 334
        ty = 394 + row * 15
        c.text(tx, ty, when, 1, RED)
        c.text(tx + text_width(when, 1) + 8, ty, what, 1, INK)
    # Heroes (big leads in the top third)
    hy = 138
    col_w = (W - 2 * mx - 2 * 12) // 3
    for i, (place, kind, head, body, src) in enumerate(HEROES):
        x = mx + i * (col_w + 12)
        c.text(x, hy, place, 1, RED)
        c.hline(x, hy + 10, col_w, INK)
        draw_scene(c, kind, x, hy + 14, col_w, 120)
        c.frame(x, hy + 14, col_w, 120, INK, 1)
        yy = c.para(x, hy + 140, head, 2, INK, col_w, leading=17)
        yy = c.para(x, yy + 3, body, 1, INK, col_w, leading=10)
        c.text(x, yy + 2, src, 1, GREY)
    # Medium grid, 4 per row x 2 rows
    my = 478
    mcol_w = (W - 2 * mx - 3 * 10) // 4
    mrow_h = 126
    for i, (place, kind, head, body) in enumerate(MEDIUM):
        row = i // 4
        col = i % 4
        x = mx + col * (mcol_w + 10)
        y = my + row * mrow_h
        c.text(x, y, place, 1, RED)
        c.hline(x, y + 10, mcol_w, INK)
        draw_scene(c, kind, x, y + 14, mcol_w, 36)
        c.frame(x, y + 14, mcol_w, 36, INK, 1)
        yy = c.para(x, y + 54, head, 1, INK, mcol_w, leading=10)
        c.para(x, yy + 1, body, 1, GREY, mcol_w, leading=9)
    # Brief section
    by = 736
    c.text(mx, by, "MORE NEWS - AROUND THE WORLD IN BRIEF", 2, RED)
    c.hline(mx, by + 18, W - 2 * mx, INK)
    bcol_w = (W - 2 * mx - 2 * 16) // 3
    per_col = 10
    for i, item in enumerate(BRIEF):
        col = i // per_col
        row = i % per_col
        x = mx + col * (bcol_w + 16)
        y = by + 26 + row * 20
        c.disc(x + 3, y + 3, 2, RED)
        c.para(x + 10, y, item, 1, INK, bcol_w - 10, leading=9)
    # Footer
    fy = 968
    c.hline(mx, fy, W - 2 * mx, RED)
    c.text(mx, fy + 6, "SOURCES: REUTERS, AP, BBC, AL JAZEERA, BLOOMBERG - 40 STORIES",
           1, GREY)
    c.text_center(W // 2, fy + 20,
                  "THE WORLD IN ONE DAY - SATURDAY 28 NOVEMBER 2026", 1, INK)
    return c


def main(argv):
    out = argv[1] if len(argv) > 1 else "/output/entry.png"
    d = os.path.dirname(out)
    if d:
        os.makedirs(d, exist_ok=True)
    canvas = build()
    size = write_png(canvas, out)
    print("wrote %s (%d bytes)" % (out, size))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
