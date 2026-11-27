#!/usr/bin/env python3
"""The World in One Page -- Friday 27 November 2026.

A one-page newspaper drawn entirely in code. This program renders a
1024x1024 PNG front page summing up the world news of Friday
27 November 2026 and writes it to $MAKEFUN_OUTPUT_DIR/entry.png
(or /output/entry.png, or ./out/entry.png).

Pure Python 3 standard library only: no network, no input files, no
third-party packages. The same bytes come out of every run.

Everything on the page is drawn by a small rasteriser written below:
rectangles, lines, circles, filled polygons, a dusk skyline, and a
5x7 bitmap font defined here by hand, plus a minimal PNG encoder
built on zlib. No photographs are copied in; every picture on the
page is drawn by this program.
"""

import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette
PAPER = (248, 244, 234)   # newsprint cream
INK = (18, 20, 26)        # near-black ink
NAVY = (16, 32, 64)       # masthead blue
NAVY2 = (28, 52, 96)      # lighter navy
RED = (178, 34, 34)       # headline red
GOLD = (196, 154, 54)     # rule gold
GREY = (102, 100, 94)     # small-print grey
LIGHT = (233, 226, 210)   # panel cream
WHITE = (250, 248, 242)
SKY_TOP = (24, 24, 58)    # dusk sky, top
SKY_MID = (88, 62, 110)   # dusk sky, middle
SKY_LOW = (214, 110, 52)  # dusk sky, horizon glow
SEA = (22, 52, 84)        # gulf water
FLAME = (232, 122, 26)    # explosion orange
FLAME2 = (244, 196, 66)   # explosion yellow
SMOKE = (120, 118, 112)
EARTH = (92, 66, 40)      # mine earth
WATER = (40, 110, 160)    # flood water
GREEN = (46, 110, 68)     # panel green


# ------------------------------------------------------------------- font
# A 5x7 bitmap font, one glyph per character. Each glyph is seven rows
# of five cells; '#' is ink, '.' is empty. Written out by hand here.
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
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
}


# ------------------------------------------------------------- rasteriser
class Canvas:
    """A plain RGB pixel buffer with tiny drawing primitives."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def put(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, length, color):
        self.rect(x, y, length, 1, color)

    def line(self, x0, y0, x1, y1, color):
        """Bresenham line, endpoints inclusive."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.put(x, y, color)
            if x == x1 and y == y1:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def disc(self, cx, cy, r, color):
        """Filled circle."""
        for yy in range(cy - r, cy + r + 1):
            half = int((r * r - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= r else 0
            self.rect(cx - half, yy, 2 * half + 1, 1, color)

    def ring(self, cx, cy, r, color):
        """Thin circle outline, drawn point by point."""
        steps = max(8, int(6.28 * r))
        for k in range(steps):
            a = 6.283185307179586 * k / steps
            self.put(int(cx + r * _cos(a)), int(cy + r * _sin(a)), color)

    def poly(self, pts, color):
        """Filled polygon via a scanline fill."""
        if not pts:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if y0 == y1:
                    continue
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.rect(int(xs[k]), y, max(1, int(xs[k + 1]) - int(xs[k])), 1, color)

    def vgrad(self, x, y, w, h, top, bottom):
        """Vertical gradient band, top colour to bottom colour."""
        for yy in range(h):
            t = yy / max(1, h - 1)
            c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
            self.rect(x, y + yy, w, 1, c)


def _cos(a):
    # Small cosine via the Taylor-free lookup-free identity on sin.
    return _sin(a + 1.5707963267948966)


def _sin(a):
    # Sine by range reduction + Taylor series; plenty accurate here.
    while a > 3.141592653589793:
        a -= 6.283185307179586
    while a < -3.141592653589793:
        a += 6.283185307179586
    x = a
    term = a
    total = a
    for n in range(1, 7):
        term *= -a * a / ((2 * n) * (2 * n + 1))
        total += term
    return total


# -------------------------------------------------------------------- text
def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(cv, x, y, s, scale, color):
    """Draw text with the 5x7 font; returns the x just past the text."""
    s = s.upper()  # the font holds capitals only; decks are set in caps
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    cv.rect(cx + col * scale, y + row * scale, scale, scale, color)
        cx += 6 * scale
    return cx


def draw_center(cv, cx, y, s, scale, color):
    draw_text(cv, cx - text_w(s, scale) // 2, y, s, scale, color)


def wrap(text, scale, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines = []
    for chunk in text.split("\n"):
        words = chunk.split(" ")
        cur = ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


def para(cv, x, y, text, scale, max_w, color, leading=None):
    """Draw a wrapped paragraph; returns the y just below it."""
    lh = leading if leading is not None else 9 * scale
    for line in wrap(text, scale, max_w):
        draw_text(cv, x, y, line, scale, color)
        y += lh
    return y


# -------------------------------------------------------------------- scenes
def star(cv, x, y, r, color):
    """Four-point sparkle star."""
    cv.line(x - r, y, x + r, y, color)
    cv.line(x, y - r, x, y + r, color)
    cv.line(x - r // 2, y - r // 2, x + r // 2, y + r // 2, color)
    cv.line(x - r // 2, y + r // 2, x + r // 2, y - r // 2, color)


def lead_scene(cv, x, y, w, h):
    """Dusk over the Gulf: skyline, sea, drones, one explosion."""
    # Sky in three bands: deep night, purple, horizon glow.
    cv.vgrad(x, y, w, h * 55 // 100, SKY_TOP, SKY_MID)
    cv.vgrad(x, y + h * 55 // 100, w, h * 20 // 100, SKY_MID, SKY_LOW)
    cv.rect(x, y + h * 75 // 100, w, h * 25 // 100, SEA)
    # Stars in the upper sky (fixed positions, deterministic).
    for sx, sy, r in ((40, 18, 3), (150, 30, 2), (260, 12, 3), (380, 26, 2),
                      (520, 14, 3), (640, 30, 2), (760, 16, 3), (880, 28, 2),
                      (950, 12, 3), (60, 44, 2), (470, 42, 2), (830, 44, 2)):
        star(cv, x + sx, y + sy, r, WHITE)
    # Distant towers with lit windows.
    towers = ((30, 92, 34, 96), (90, 70, 26, 118), (140, 100, 40, 88),
              (620, 84, 30, 104), (680, 64, 26, 124), (730, 96, 36, 92),
              (820, 78, 28, 110), (880, 100, 40, 88))
    for tx, th, tw, _ in towers:
        base = y + h * 75 // 100
        cv.rect(x + tx, base - th, tw, th, NAVY)
        for wy in range(base - th + 8, base - 6, 14):
            for wx in range(x + tx + 5, x + tx + tw - 5, 10):
                if (wx * 7 + wy * 13) % 5 < 2:
                    cv.rect(wx, wy, 3, 4, FLAME2)
    # The struck tower, leaning smoke and the blast.
    bx, by = x + w * 46 // 100, y + h * 52 // 100
    cv.disc(bx, by, 46, FLAME)
    cv.disc(bx, by, 30, FLAME2)
    cv.disc(bx, by, 14, WHITE)
    for k in range(12):
        a = 6.283185307179586 * k / 12
        cv.line(bx, by, int(bx + 62 * _cos(a)), int(by + 62 * _sin(a)), FLAME)
    cv.rect(x + w * 42 // 100, by + 10, 26, 60, NAVY)
    # Smoke curling up from the blast.
    for sx, sy, r in ((bx - 30, by - 46, 12), (bx - 12, by - 62, 16),
                      (bx + 8, by - 74, 13), (bx + 26, by - 58, 10)):
        cv.disc(sx, sy, r, SMOKE)
    # Two drones crossing the sky, small dark silhouettes.
    for dx, dy, s in ((x + 210, y + 58, 1), (x + 700, y + 44, 1)):
        cv.rect(dx - 16 * s, dy, 32 * s, 5 * s, INK)
        cv.rect(dx - 4 * s, dy + 5 * s, 8 * s, 6 * s, INK)
        cv.line(dx - 22 * s, dy - 4 * s, dx - 10 * s, dy - 4 * s, INK)
        cv.line(dx + 10 * s, dy - 4 * s, dx + 22 * s, dy - 4 * s, INK)
        cv.disc(dx - 16 * s, dy - 4 * s, 2, INK)
        cv.disc(dx + 16 * s, dy - 4 * s, 2, INK)
    # Sea glints under the blast.
    for gx in range(x + w * 38 // 100, x + w * 56 // 100, 18):
        cv.hline(gx, y + h * 82 // 100 + ((gx * 3) % 24), 12, FLAME2)


def arrow_scene(cv, x, y, w, h):
    """Two flags and a big arrow pointing back: pull back."""
    cv.rect(x, y, w, h, NAVY2)
    star(cv, x + w - 26, y + 22, 4, WHITE)
    star(cv, x + 24, y + h - 24, 3, WHITE)
    # US flag, simplified: stripes and blue canton.
    fx, fy, fw, fh = x + 22, y + 26, 96, 56
    for s in range(7):
        cv.rect(fx, fy + s * 8, fw, 8, WHITE if s % 2 == 0 else RED)
    cv.rect(fx, fy, 40, 32, NAVY)
    # Russian tricolour.
    gx, gy = x + w - 118, y + h - 82
    cv.rect(gx, gy, 96, 18, WHITE)
    cv.rect(gx, gy + 18, 96, 18, (30, 90, 180))
    cv.rect(gx, gy + 36, 96, 18, RED)
    # A thick white arrow running from right to left.
    ax, ay = x + w - 150, y + h // 2 - 8
    cv.rect(ax, ay, 120, 16, WHITE)
    cv.poly(((ax, ay - 22), (ax, ay + 38), (ax - 44, ay + 8)), WHITE)
    cv.line(ax + 118, ay + 8, ax + 132, ay + 8, WHITE)


def missile_scene(cv, x, y, w, h):
    """A missile on its launcher under a dark, starry sky."""
    cv.rect(x, y, w, h, (20, 20, 34))
    for sx, sy in ((30, 20), (90, 34), (150, 16), (210, 30), (260, 18)):
        star(cv, x + sx, y + sy, 2, WHITE)
    # Launcher truck and the raised missile, all inside the panel.
    cv.rect(x + 40, y + 74, 190, 16, (70, 72, 78))
    cv.disc(x + 70, y + 94, 8, INK)
    cv.disc(x + 200, y + 94, 8, INK)
    mx, tip, base = x + w // 2, y + 16, y + 72
    cv.poly(((mx - 7, base), (mx + 7, base), (mx + 7, tip + 14),
             (mx, tip), (mx - 7, tip + 14)), (190, 192, 198))
    cv.poly(((mx - 7, base - 14), (mx - 22, base), (mx - 7, base)), RED)
    cv.poly(((mx + 7, base - 14), (mx + 22, base), (mx + 7, base)), RED)
    cv.disc(mx, base + 6, 6, FLAME)
    cv.disc(mx, base + 6, 3, FLAME2)
    cv.rect(x + 18, y + 56, 8, 18, (150, 152, 158))


def bank_scene(cv, x, y, w, h):
    """A classical bank front with columns and a gold coin."""
    cv.rect(x, y, w, h, LIGHT)
    cv.poly(((x + 30, y + 44), (x + w - 30, y + 44), (x + w // 2, y + 14)), NAVY)
    cv.disc(x + w // 2, y + 36, 7, GOLD)
    for cx in (x + 52, x + 108, x + 164, x + 220):
        cv.rect(cx, y + 48, 14, 48, NAVY)
        cv.rect(cx - 4, y + 44, 22, 5, NAVY)
        cv.rect(cx - 4, y + 96, 22, 5, NAVY)
    cv.rect(x + 24, y + 100, w - 48, 8, NAVY)
    # A gold coin stamped with a big E for euro.
    cv.disc(x + w - 62, y + 30, 20, GOLD)
    cv.ring(x + w - 62, y + 30, 15, (140, 110, 30))
    draw_text(cv, x + w - 67, y + 23, "E", 2, NAVY)


def mine_scene(cv, x, y, w, h):
    """A flooded mine shaft cut through brown earth."""
    cv.rect(x, y, w, h, EARTH)
    cv.rect(x, y, w, 26, (110, 84, 52))
    # The shaft, dug diagonally down, filling with water.
    cv.poly(((x + 90, y + 26), (x + 150, y + 26), (x + 110, y + h),
             (x + 50, y + h)), (40, 28, 16))
    cv.poly(((x + 78, y + h * 62 // 100), (x + 128, y + h * 62 // 100),
             (x + 110, y + h), (x + 50, y + h)), WATER)
    for wy in range(y + h * 66 // 100, y + h - 6, 12):
        cv.hline(x + 60, wy, 44, (140, 190, 230))
    # A yellow helmet left at the pithead, inside the panel.
    cv.disc(x + 122, y + 44, 13, FLAME2)
    cv.rect(x + 106, y + 44, 32, 5, FLAME2)
    cv.line(x + 136, y + 50, x + 144, y + 84, (200, 200, 200))
    cv.rect(x + 138, y + 84, 12, 20, (60, 60, 60))


def tanker_scene(cv, x, y, w, h):
    """A fuel tanker in flames on a highway at night."""
    cv.rect(x, y, w, h, (24, 24, 32))
    for sx, sy in ((26, 18), (120, 30), (220, 16), (270, 28)):
        star(cv, x + sx, y + sy, 2, WHITE)
    cv.rect(x, y + h - 30, w, 30, (48, 48, 54))
    cv.hline(x, y + h - 30, w, (120, 120, 126))
    # The tanker: cab, cylinder tank, wheels. All inside the 150px panel.
    cv.rect(x + 10, y + h - 96, 40, 50, RED)
    cv.rect(x + 18, y + h - 88, 20, 20, (180, 210, 235))
    cv.disc(x + 102, y + h - 78, 28, (150, 152, 158))
    cv.rect(x + 50, y + h - 96, 52, 5, (150, 152, 158))
    cv.rect(x + 50, y + h - 60, 52, 5, (150, 152, 158))
    cv.disc(x + 32, y + h - 46, 10, INK)
    cv.disc(x + 32, y + h - 46, 4, (120, 120, 126))
    cv.disc(x + 104, y + h - 46, 10, INK)
    cv.disc(x + 104, y + h - 46, 4, (120, 120, 126))
    # Flames licking up from the tank.
    for fx, fy, fw, fh in ((76, 34, 20, 50), (98, 20, 24, 64),
                           (118, 38, 18, 44)):
        cv.poly(((x + fx, y + h - 60), (x + fx + fw // 2, y + fy),
                 (x + fx + fw, y + h - 60)), FLAME)
    cv.poly(((x + 100, y + h - 60), (x + 108, y + 34), (x + 116, y + h - 60)),
            FLAME2)
    # Smoke above the fire.
    for sx, sy, r in ((88, 26, 10), (108, 16, 12), (126, 26, 9)):
        cv.disc(x + sx, y + sy, r, SMOKE)


# ------------------------------------------------------------------- page
def kicker(cv, x, y, s, color=RED):
    draw_text(cv, x, y, s, 2, color)
    return y + 20


def story_head(cv, x, y, lines, scale, max_w, color=INK):
    for line in lines:
        draw_text(cv, x, y, line, scale, color)
        y += 9 * scale
    return y


def build():
    cv = Canvas(W, H, PAPER)

    # ---- masthead ---------------------------------------------------
    cv.rect(0, 0, W, 112, NAVY)
    cv.rect(0, 112, W, 4, GOLD)
    draw_center(cv, W // 2, 16, "THE WORLD", 8, WHITE)
    draw_center(cv, W // 2, 82, "FRIDAY 27 NOVEMBER 2026", 3, GOLD)

    # ---- lead story -------------------------------------------------
    lx, ly, lw, lh = 24, 132, 976, 330
    lead_scene(cv, lx, ly, lw, 190)
    cv.rect(lx, ly + 190, lw, 2, GOLD)
    y = ly + 202
    draw_text(cv, lx, y, "DRONES KILL TWO ITALIANS IN KUWAIT", 4, RED)
    y += 40
    y = para(cv, lx, y,
             "Iranian drones hit a Kuwaiti air-defence site, killing two "
             "Italian technicians. Rome and Kuwait blame Iran. Tehran "
             "denies any part in the attack.",
             2, lw, INK)
    cv.rect(lx, ly + lh - 2, lw, 2, INK)

    # ---- second row: three stories ----------------------------------
    ry, rh = 486, 252
    cols = [
        (24, 312, arrow_scene, RED, "TRUMP TO PUTIN:",
         ["PULL BACK"],
         "Trump says he asked Putin to halt attacks across Europe, "
         "calling the war a bloodbath."),
        (356, 312, missile_scene, RED, "KIM ORDERS MORE",
         ["TACTICAL NUKES"],
         "Kim calls for wider deployment of tactical nuclear arms as "
         "aid to Russia is reported halted."),
        (688, 312, bank_scene, RED, "DE COS TO LEAD",
         ["THE ECB"],
         "Spain's Pablo Hernandez de Cos will succeed Lagarde as ECB "
         "president in February."),
    ]
    for cx, cw, scene, kc, kick, head, deck in cols:
        scene(cv, cx, ry, cw, 108)
        y = ry + 120
        y = kicker(cv, cx, y, kick, kc)
        y = story_head(cv, cx, y, head, 3, cw)
        y = para(cv, cx, y, deck, 2, cw, INK)
        cv.rect(cx, ry + rh - 2, cw, 2, INK)

    # ---- third row: two stories -------------------------------------
    ty, th = 762, 150
    cv.rect(24, ty, 476, th, LIGHT)
    mine_scene(cv, 24, ty, 150, th)
    y = ty + 12
    y = kicker(cv, 190, y, "INDONESIA", RED)
    y = story_head(cv, 190, y, ["MINE FLOOD", "KILLS 13"], 3, 300)
    y = para(cv, 190, y,
             "13 dead, 13 feared trapped as flood water swamps an "
             "illegal gold mine.",
             2, 296, INK)
    cv.rect(524, ty, 476, th, LIGHT)
    tanker_scene(cv, 524, ty, 150, th)
    y = ty + 12
    y = kicker(cv, 690, y, "EGYPT", RED)
    y = story_head(cv, 690, y, ["TANKER FIRE", "KILLS 31"], 3, 300)
    y = para(cv, 690, y,
             "31 die as a fuel tanker crashes and burns on a highway "
             "near Cairo.",
             2, 296, INK)

    # ---- bottom ticker ----------------------------------------------
    by = 936
    cv.rect(0, by, W, 64, NAVY)
    cv.rect(0, by, W, 3, GOLD)
    draw_text(cv, 24, by + 12, "ALSO TODAY:", 2, GOLD)
    para(cv, 24, by + 34,
         "CONGO EBOLA CASES PASS 12,000 + UK CALLS UP 100,000 RESERVISTS "
         "+ EU BACKS 45BN EURO UKRAINE LOAN + THANKSGIVING STORM HITS "
         "THE US EAST COAST",
         2, 976, WHITE, leading=16)

    return cv


def png_bytes(cv):
    """Encode the canvas as a whole PNG file (filter 0 rows)."""
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw.extend(cv.px[y * cv.w * 3:(y + 1) * cv.w * 3])

    def chunk(tag, payload):
        return (struct.pack(">I", len(payload)) + tag + payload
                + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    out = bytearray(b"\x89PNG\r\n\x1a\n")
    out += chunk(b"IHDR", ihdr)
    out += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    out += chunk(b"IEND", b"")
    return bytes(out)


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not outdir:
        outdir = "/output" if os.path.isdir("/output") else "out"
    os.makedirs(outdir, exist_ok=True)
    data = png_bytes(build())
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
