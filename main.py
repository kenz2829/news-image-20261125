#!/usr/bin/env python3
"""The World Chronicle - Wednesday 25 November 2026.

Renders a 1024x1024 broadsheet image summing up the day's world news.
Pure Python standard library only; runs offline; deterministic output.
"""
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (246, 241, 231)
INK = (26, 34, 64)
RED = (179, 39, 30)
GREY = (90, 90, 90)
LIGHT = (214, 228, 238)
LAND = (227, 211, 172)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

REGION_COLORS = {
    "NORTH AMERICA": (192, 57, 43),
    "SOUTH AMERICA": (180, 120, 30),
    "EUROPE": (46, 95, 163),
    "MIDDLE EAST": (217, 123, 41),
    "AFRICA": (30, 132, 73),
    "ASIA-PACIFIC": (125, 60, 152),
    "OCEANIA": (14, 124, 123),
    "WORLD": (85, 85, 85),
}

# ---------------------------------------------------------------- font: 5x7
# Each glyph is 7 rows of 5 characters, '#' = ink, '.' = empty.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "..##.", ".#...", "#....", "#####"),
    "3": ("#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": ("..##.", ".#...", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", "..#..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", "..#..", ".#..."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "%": ("##..#", "##.#.", "....#", "..#..", ".#...", "#.#.#", "#..##"),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "?": (".###.", "#...#", "....#", "..##.", "..#..", ".....", "..#.."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    "@": (".###.", "#...#", "#.###", "#.#.#", "#.##.", "#....", ".###."),
    "*": (".....", "..#..", "#.#.#", ".###.", "#.#.#", "..#..", "....."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    "<": ("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
    ">": (".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
    "[": (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    "]": (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    "\u2022": (".....", ".....", ".##..", ".##..", ".##..", ".....", "....."),
    "\u00d7": (".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "....."),
}


def text_width(text, scale, spacing=None):
    if spacing is None:
        spacing = max(1, scale - 1)
    return len(text) * (5 * scale + spacing) - spacing


def wrap_text(text, max_w, scale, spacing=None):
    """Greedy word wrap; returns list of lines that fit max_w."""
    if spacing is None:
        spacing = max(1, scale - 1)
    adv = 5 * scale + spacing
    words = text.split(" ")
    lines, cur = [], ""
    for w in words:
        trial = w if not cur else cur + " " + w
        if len(trial) * adv - spacing <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def fill_rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        r, g, b = color
        row = bytes((r, g, b)) * (x1 - x0)
        for yy in range(y0, y1):
            off = (yy * self.w + x0) * 3
            self.buf[off:off + len(row)] = row

    def rect(self, x, y, w, h, color, t=1):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)

    def hline(self, x, y, w, color, t=1):
        self.fill_rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.fill_rect(x, y, t, h, color)

    def disc(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def text(self, x, y, s, string, color, spacing=None):
        if spacing is None:
            spacing = max(1, s - 1)
        adv = 5 * s + spacing
        cx = x
        for ch in string.upper():
            glyph = FONT.get(ch, FONT[" "])
            for gy in range(7):
                row = glyph[gy]
                for gx in range(5):
                    if row[gx] == "#":
                        self.fill_rect(cx + gx * s, y + gy * s, s, s, color)
            cx += adv
        return cx

    def text_centered(self, x, y, w, s, string, color, spacing=None):
        tw = text_width(string, s, spacing)
        self.text(x + (w - tw) // 2, y, s, string, color, spacing)

    def text_right(self, x, y, s, string, color, spacing=None):
        tw = text_width(string, s, spacing)
        self.text(x - tw, y, s, string, color, spacing)


# ---------------------------------------------------------------- PNG writer
def write_png(canvas, path):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw.extend(canvas.buf[y * stride:(y + 1) * stride])
    comp = zlib.compress(bytes(raw), 6)

    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        c += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
        return c

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

# ---------------------------------------------------------------- illustrations
# Simple flat pixel-art scenes drawn inside a card's picture band.

def draw_ship(cv, x, y, w, h):
    """Cargo ship at sea (lead story)."""
    cv.fill_rect(x, y, w, h, (198, 222, 236))
    cv.fill_rect(x, y, w, 26, (214, 230, 240))
    cv.disc(x + int(w * 0.82), y + 22, 11, (240, 200, 90))
    # hull
    cv.fill_rect(x + 14, y + h - 46, w - 28, 20, (26, 34, 64))
    cv.fill_rect(x + 14, y + h - 26, w - 28, 4, (179, 39, 30))
    # containers (clamped to the picture band so they never rise above it)
    cont_top = max(y + 2, y + h - 78)
    cont_h = (y + h - 46) - cont_top
    for i, col in enumerate([(179, 39, 30), (46, 95, 163), (217, 123, 41),
                             (30, 132, 73), (125, 60, 152)]):
        cx = x + 24 + i * 52
        cv.fill_rect(cx, cont_top, 46, cont_h, col)
        cv.fill_rect(cx, cont_top, 46, 3, (255, 255, 255))
    # bridge tower (clamped to the picture band; it used to rise 40px
    # above the band and its near-white face covered the KPI ticker)
    tower_top = max(y + 2, y + h - 104)
    tower_h = (y + h - 46) - tower_top
    cv.fill_rect(x + w - 58, tower_top, 34, tower_h, (240, 240, 240))
    cv.fill_rect(x + w - 58, tower_top, 34, min(8, tower_h), (26, 34, 64))
    # waves
    for i in range(6):
        wx = x + 10 + i * 52
        cv.fill_rect(wx, y + h - 12, 30, 4, (255, 255, 255))
        cv.fill_rect(wx + 8, y + h - 6, 30, 3, (160, 195, 220))


def draw_bars(cv, x, y, w, h):
    """Bar chart with a downward red arrow (tariffs / markets)."""
    cv.fill_rect(x, y, w, h, (240, 232, 214))
    cv.fill_rect(x + 12, y + h - 14, w - 24, 2, INK)
    cv.fill_rect(x + 12, y + 10, 2, h - 24, INK)
    heights = [26, 44, 34, 58, 46, 68, 54]
    cols = [(46, 95, 163)] * 4 + [(179, 39, 30)] * 3
    # scale the bars to fit the band: the tallest bar used to be 68px in
    # a 44px band, so it rose above the card and covered the summary of
    # the card above ("DE" of "OUTSIDE"). Narrow the step on small cards
    # so the bars stay inside the band horizontally too.
    bscale = (h - 20) / 68.0
    bstep = min(40, (w - 58) // 6)
    for i, (bh, col) in enumerate(zip(heights, cols)):
        bh = max(4, int(bh * bscale))
        bx = x + 24 + i * bstep
        cv.fill_rect(bx, y + h - 16 - bh, 26, bh, col)
    # red down arrow, scaled to fit the band (it used to run past the
    # bottom of a 44px band into the tag row)
    ascale = min(1.0, (h - 14) / 48.0)
    ax = x + w - 74
    cv.fill_rect(ax, y + int(12 * ascale), 8, int(34 * ascale), RED)
    cv.fill_rect(ax - 8, y + int(40 * ascale), 24, int(8 * ascale), RED)
    cv.fill_rect(ax - 4, y + int(48 * ascale), 16, int(6 * ascale), RED)
    cv.fill_rect(ax, y + int(54 * ascale), 8, int(6 * ascale), RED)


def draw_bolt(cv, x, y, w, h):
    """Power plant cooling tower struck by lightning."""
    cv.fill_rect(x, y, w, h, (200, 206, 216))
    # cooling tower (dark slate so it reads against the pale sky)
    tx, tw = x + 30, 84
    cv.fill_rect(tx + 14, y + 22, tw - 28, 62, (90, 100, 120))
    cv.fill_rect(tx, y + 84, tw, 10, (60, 68, 88))
    cv.fill_rect(tx + 10, y + 16, tw - 20, 8, (60, 68, 88))
    # chimney
    cv.fill_rect(x + w - 66, y + 34, 22, 60, (120, 126, 140))
    cv.fill_rect(x + w - 66, y + 28, 22, 8, (179, 39, 30))
    # lightning bolt (bigger, brighter)
    bx = x + w - 118
    cv.fill_rect(bx + 10, y + 6, 12, 24, (240, 200, 90))
    cv.fill_rect(bx + 2, y + 28, 14, 14, (240, 200, 90))
    cv.fill_rect(bx - 4, y + 40, 12, 20, (240, 200, 90))
    cv.fill_rect(x + 16, y + h - 12, w - 32, 4, (26, 34, 64))


def draw_flame(cv, x, y, w, h):
    """Refinery towers with flames."""
    cv.fill_rect(x, y, w, h, (246, 222, 200))
    cv.fill_rect(x + 20, y + h - 40, 16, 40, (120, 120, 130))
    cv.fill_rect(x + 52, y + h - 58, 16, 58, (120, 120, 130))
    cv.fill_rect(x + 84, y + h - 30, 16, 30, (120, 120, 130))
    cv.fill_rect(x + 116, y + h - 48, 16, 48, (120, 120, 130))
    # storage tank
    cv.fill_rect(x + w - 74, y + h - 44, 56, 44, (200, 200, 208))
    cv.fill_rect(x + w - 74, y + h - 50, 56, 6, (179, 39, 30))
    # flames
    for fx, fy, fs in ((x + 24, y + 12, 8), (x + 56, y + 2, 10),
                       (x + 120, y + 14, 8)):
        cv.fill_rect(fx, fy, fs, fs + 10, (240, 120, 30))
        cv.fill_rect(fx + 3, fy + 4, fs - 6, fs + 6, (240, 200, 90))
    cv.fill_rect(x, y + h - 8, w, 4, (26, 34, 64))


def draw_rocket(cv, x, y, w, h):
    """Rocket climbing to a station, night sky."""
    cv.fill_rect(x, y, w, h, (26, 34, 64))
    for sx, sy in ((x + 22, y + 14), (x + 70, y + 30), (x + w - 30, y + 12),
                   (x + w - 60, y + 44), (x + 40, y + 56)):
        cv.fill_rect(sx, sy, 3, 3, WHITE)
    # station
    cv.fill_rect(x + w - 96, y + 16, 64, 10, (200, 200, 208))
    cv.fill_rect(x + w - 96, y + 10, 14, 22, (240, 200, 90))
    cv.fill_rect(x + w - 46, y + 10, 14, 22, (240, 200, 90))
    # rocket body
    rx = x + w // 2 - 10
    cv.fill_rect(rx, y + 22, 20, 44, (240, 240, 240))
    cv.fill_rect(rx, y + 22, 20, 8, RED)
    cv.fill_rect(rx - 6, y + 56, 8, 16, RED)
    cv.fill_rect(rx + 18, y + 56, 8, 16, RED)
    # flame
    cv.fill_rect(rx + 5, y + 66, 10, 16, (240, 200, 90))
    cv.fill_rect(rx + 7, y + 82, 6, 10, (240, 120, 30))


def draw_city(cv, x, y, w, h):
    """City skyline at dusk."""
    cv.fill_rect(x, y, w, h, (232, 214, 190))
    cv.disc(x + w - 34, y + 20, 12, (240, 200, 90))
    for bx, bw, bh in ((x + 12, 34, 46), (x + 52, 26, 66), (x + 84, 40, 38),
                       (x + 130, 30, 58), (x + 166, 36, 44)):
        cv.fill_rect(bx, y + h - bh, bw, bh, (90, 90, 110))
        for wy in range(y + h - bh + 8, y + h - 6, 12):
            for wx in range(bx + 6, bx + bw - 6, 12):
                cv.fill_rect(wx, wy, 5, 5, (240, 200, 90))
    cv.fill_rect(x, y + h - 8, w, 4, (26, 34, 64))


def draw_chip(cv, x, y, w, h):
    """Server rack / chip."""
    cv.fill_rect(x, y, w, h, (226, 232, 240))
    # rack
    cv.fill_rect(x + 18, y + 10, 70, h - 20, (26, 34, 64))
    for i in range(4):
        ry = y + 16 + i * 18
        if ry + 12 > y + h - 2:
            break  # lower units used to run past the band onto the headline
        cv.fill_rect(x + 26, ry, 54, 12, (46, 95, 163))
        cv.fill_rect(x + 30, ry + 4, 10, 4, (120, 220, 120))
    # chip, sized to fit the band (a 52px chip in a 44px band stuck out
    # above the card and its pins crossed into the tag row)
    cs = min(52, h - 8)
    cx, cy = x + w - 96, y + (h - cs) // 2
    cv.fill_rect(cx, cy, cs, cs, (179, 39, 30))
    inset = cs * 12 // 52
    cv.fill_rect(cx + inset, cy + inset, cs - 2 * inset, cs - 2 * inset,
                 (246, 241, 231))
    c2 = cs * 20 // 52
    cv.fill_rect(cx + c2, cy + c2, cs - 2 * c2, cs - 2 * c2, (179, 39, 30))
    pin_room = (h - cs) // 2
    if pin_room >= 5:
        pl = min(8, pin_room - 2)
        for i in range(3):
            cv.fill_rect(cx + 10 + i * 16, cy - pl, 6, pl, (26, 34, 64))
            cv.fill_rect(cx + 10 + i * 16, cy + cs, 6, pl, (26, 34, 64))
            cv.fill_rect(cx - pl, cy + 10 + i * 16, pl, 6, (26, 34, 64))
            cv.fill_rect(cx + cs, cy + 10 + i * 16, pl, 6, (26, 34, 64))


def draw_sun(cv, x, y, w, h):
    """Desert sun and dunes."""
    cv.fill_rect(x, y, w, h, (244, 224, 190))
    cv.disc(x + w // 2, y + 34, 18, (240, 180, 60))
    cv.fill_rect(x, y + h - 34, w, 10, (217, 160, 90))
    cv.fill_rect(x, y + h - 18, w, 18, (200, 140, 70))
    for bx in (x + 20, x + 90, x + 160):
        cv.fill_rect(bx, y + h - 52, 6, 20, (120, 90, 50))
        cv.fill_rect(bx - 8, y + h - 58, 22, 6, (120, 90, 50))


def draw_island(cv, x, y, w, h):
    """Island with flag and treaty scroll."""
    cv.fill_rect(x, y, w, h, (198, 222, 236))
    cv.fill_rect(x, y + h - 30, w, 30, (60, 140, 190))
    cv.fill_rect(x + 14, y + h - 46, 90, 18, (30, 132, 73))
    cv.fill_rect(x + 30, y + h - 60, 40, 16, (30, 132, 73))
    # flag pole + flag
    cv.fill_rect(x + w - 70, y + 14, 4, 56, (26, 34, 64))
    cv.fill_rect(x + w - 66, y + 14, 34, 20, (46, 95, 163))
    cv.fill_rect(x + w - 66, y + 14, 34, 7, (179, 39, 30))
    # scroll
    cv.fill_rect(x + w - 118, y + h - 52, 44, 30, (255, 255, 255))
    cv.fill_rect(x + w - 118, y + h - 52, 44, 4, (179, 39, 30))
    cv.fill_rect(x + w - 112, y + h - 42, 32, 2, (120, 120, 120))
    cv.fill_rect(x + w - 112, y + h - 36, 32, 2, (120, 120, 120))
    cv.fill_rect(x + w - 112, y + h - 30, 20, 2, (120, 120, 120))


DRAW = {
    "ship": draw_ship, "bars": draw_bars, "bolt": draw_bolt,
    "flame": draw_flame, "rocket": draw_rocket, "city": draw_city,
    "chip": draw_chip, "sun": draw_sun, "island": draw_island,
}


# ---------------------------------------------------------------- world map
# Stylised continents: rectangles in a 344 x 224 map area (lon/lat grid).
LAND_RECTS = [
    # North America
    (8, 18, 70, 26), (20, 44, 44, 30), (30, 74, 30, 22), (60, 30, 26, 40),
    (0, 22, 22, 20), (108, 8, 20, 16),
    # South America
    (78, 108, 26, 26), (84, 134, 20, 34), (90, 168, 12, 22),
    # Europe
    (168, 18, 34, 20), (176, 38, 26, 14), (196, 30, 22, 18), (166, 30, 6, 10),
    # Africa
    (168, 66, 34, 30), (172, 96, 30, 34), (180, 130, 18, 26), (196, 70, 26, 20),
    # Asia
    (218, 12, 80, 26), (224, 38, 70, 30), (240, 68, 50, 26), (290, 94, 30, 20),
    (310, 60, 24, 26), (252, 80, 14, 26), (286, 86, 16, 20), (316, 40, 8, 18),
    (276, 120, 40, 8),
    # Oceania
    (288, 150, 36, 18), (296, 168, 20, 10),
]

MAP_W, MAP_H = 344, 224


def lonlat_to_xy(lon, lat):
    return (int((lon + 180) / 360 * MAP_W), int((85 - lat) / 145 * MAP_H))


# Pin positions for the 11 card stories (lon, lat, manual offset).
PINS = [
    (56.5, 26.5, -2, -4),    # 1 Hormuz
    (-77.0, 38.9, 0, 0),     # 2 Washington
    (30.5, 50.4, 0, 0),      # 3 Kyiv
    (50.1, 53.2, 0, 0),      # 4 Samara
    (98.5, 39.8, 0, 0),      # 5 Jiuquan
    (127.0, 37.5, 0, 0),     # 6 Seoul
    (149.1, -35.3, 0, 0),    # 7 Canberra
    (34.5, 31.5, 0, 0),      # 8 Gaza
    (50.2, 26.6, 4, 8),      # 9 Ras Tanura
    (34.5, 11.8, 0, 0),      # 10 Damazin
    (-97.7, 30.3, 0, 0),     # 11 Austin (Dell)
]


def draw_map(cv, x, y):
    cv.fill_rect(x, y, MAP_W, MAP_H, LIGHT)
    cv.rect(x, y, MAP_W, MAP_H, INK, 2)
    # graticule
    for gx in range(x + 43, x + MAP_W, 43):
        cv.vline(gx, y, MAP_H, (190, 208, 224))
    for gy in range(y + 28, y + MAP_H, 28):
        cv.hline(x, gy, MAP_W, (190, 208, 224))
    for (rx, ry, rw, rh) in LAND_RECTS:
        cv.fill_rect(x + rx, y + ry, rw, rh, LAND)

# ---------------------------------------------------------------- content
# All 35 stories happened or were first reported on Wed 25 November 2026.
# Contested claims carry explicit attribution in the text.

TICKER = ("KOSPI -6.16% \u2022 BRENT $94.61 \u2022 PCE 3.8% \u2022 GDP +4.3% "
          "\u2022 DELL AI $22.0BN \u2022 BITCOIN $60,300")

# (number, region, source, art, headline, summary)
CARDS_TOP = [
    (1, "MIDDLE EAST", "REUTERS",
     "ship", "IRAN SAYS MORE TANKERS HIT MINES",
     "IRGC says two tankers hit naval mines in Hormuz and caught fire. "
     "US tells citizens to leave Iran."),
    (2, "NORTH AMERICA", "REUTERS",
     "bars", "TRUMP PROPOSES NEW TARIFFS",
     "USTR proposes 20-40% duties on China, the EU and 12 others after "
     "the court struck down earlier levies."),
    (3, "EUROPE", "ISW",
     "bolt", "RUSSIA HITS UKRAINE POWER",
     "Strikes halt a DTEK thermal plant and cut power in five regions. "
     "Zaporizhzhia loses outside power."),
]

CARDS_MID = [
    (4, "EUROPE", "REUTERS",
     "flame", "UKRAINE SAYS DRONES HIT REFINERIES",
     "Drones set Syzran and Kuibyshev ablaze. Blysk laser downs Geran."),
    (5, "ASIA-PACIFIC", "XINHUA",
     "rocket", "PAKISTAN'S FIRST ASTRONAUT IN ORBIT",
     "Shenzhou-24 docks in 3.5 hours. Zeeshan Ali, first foreigner on "
     "Tiangong."),
    (6, "ASIA-PACIFIC", "REUTERS",
     "bars", "ASIAN MARKETS ROUTED AS AI SELLS OFF",
     "KOSPI -6.2%, Nikkei -2.8%. Nasdaq -0.6% after a 4.7% slide."),
    (7, "OCEANIA", "AP",
     "island", "SOLOMONS SIGN TREATY WITH AUSTRALIA",
     "Treaty bars any foreign military base on the islands. Signed in "
     "Canberra."),
]

CARDS_LOW = [
    (8, "MIDDLE EAST", "AP",
     "city", "ISRAEL KILLS HAMAS SECURITY CHIEF",
     "Gaza medics say a strike killed Col. Abuelouf, his wife and two "
     "children."),
    (9, "MIDDLE EAST", "REUTERS",
     "flame", "HOUTHIS SAY THEY HIT SAUDI REFINERY",
     "Houthis say they hit Ras Tanura refinery, causing fires."),
    (10, "AFRICA", "REUTERS",
     "sun", "SUDAN DRONE STRIKES KILL 19",
     "RSF drones kill 19 in Damazin and Roseires, rights groups say."),
    (11, "NORTH AMERICA", "REUTERS",
     "chip", "DELL POSTS RECORD $54.9BN QUARTER",
     "Revenue up 103% as AI server sales hit $22.0bn. Shares fell about "
     "5%."),
]

# (number, region, headline, detail) -- digest items 12-35
DIGEST = [
    (12, "NORTH AMERICA", "US INFLATION 3.8%, GDP REVISED TO 4.3%",
     "PCE in line; Q3 growth fastest in 3 years."),
    (13, "WORLD", "COP31 TALKS FAIL, POPE VOICES CONCERN",
     "Pope warns of more frequent extreme weather."),
    (14, "MIDDLE EAST", "UN AID CHIEF ARRIVES IN YEMEN",
     "Fletcher warns war blocks food and medicine."),
    (15, "AFRICA", "EBOLA WORKERS EVACUATED IN DR CONGO",
     "Staff rescued after fighting in Ituri."),
    (16, "SOUTH AMERICA", "COLOMBIA HOSTAGES FREED IN CARTAGENA",
     "Troops storm supermarket; all hostages freed."),
    (17, "ASIA-PACIFIC", "BOGOR MINE TOLL RISES TO 6",
     "Three more bodies found; 20 still trapped."),
    (18, "NORTH AMERICA", "ARMY DETONATES LEAD AZIDE IN IOWA",
     "68 barrels blown up; Army calls it a success."),
    (19, "NORTH AMERICA", "DOJ CHARGES 800 IN SCAM CRACKDOWN",
     "400-plus cases in a global fraud sweep."),
    (20, "EUROPE", "EU PARLIAMENT LOOSENS NATURE LAWS",
     "MEPs vote 367-268 to review nature laws."),
    (21, "EUROPE", "EU PROPOSES 50BN TECH FUND",
     "Fund takes stakes in AI, quantum firms."),
    (22, "EUROPE", "POLAND PLANS BORDER NO-FLY ZONE",
     "After Russian incursions; starts end of year."),
    (23, "EUROPE", "POUNDLAND INTO ADMINISTRATION",
     "12,000 jobs at risk in 600 UK, Irish stores."),
    (24, "SOUTH AMERICA", "BOLSONARO STABLE IN ICU",
     "Slight improvement, no release date yet."),
    (25, "NORTH AMERICA", "TRUMP HOSTS NATO CHIEF AT MAR-A-LAGO",
     "Rutte dinner moved to 7pm at Mar-a-Lago."),
    (26, "EUROPE", "LILLE END BAYERN'S UNBEATEN RUN",
     "2-1 in UCL; Liverpool beat Brugge 3-0."),
    (27, "NORTH AMERICA", "US APPROVES $621.9M F-16 SALE",
     "Jet maintenance package clears State Dept."),
    (28, "NORTH AMERICA", "COAST GUARD RECOVERS 6 CESSNA VICTIMS",
     "All six found off Mississippi's Horn Island."),
    (29, "EUROPE", "PUIGDEMONT TO RETURN TO SPAIN",
     "Exiled Catalan leader to return on Dec 12."),
    (30, "EUROPE", "OFGEM RAISES PRICE CAP 26%",
     "Typical bill up from Jan; cap was 1,723."),
    (31, "MIDDLE EAST", "UN WARNS OF GAZA, WEST BANK ABUSES",
     "Rights chief cites systematic violations."),
    (32, "AFRICA", "CRP REBELS PULL BACK IN DR CONGO",
     "Lubanga group halts advance on Bunia."),
    (33, "AFRICA", "GAVI TO BUY 1.5M EBOLA DOSES",
     "Doses ordered against Bundibugyo Ebola strain."),
    (34, "SOUTH AMERICA", "ARGENTINA PESO HITS 1,592 PER DOLLAR",
     "Peso weakens as risk passes 1,100 points."),
    (35, "EUROPE", "FICO QUESTIONS WAR IN LVIV",
     "PM sees no hint of war; rejects Ukraine loan."),
]

LEGEND = "N AMERICA 8 \u2022 S AMERICA 3 \u2022 EUROPE 10 \u2022 MIDDLE EAST 5 \u2022 AFRICA 4 \u2022 ASIA 3 \u2022 OCEANIA 1 \u2022 WORLD 1"


# ---------------------------------------------------------------- cards
def draw_card(cv, x, y, w, h, num, region, source, art, headline, summary,
              headline_scale, ill_h):
    cv.fill_rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, h, INK, 2)
    # illustration band
    DRAW[art](cv, x + 2, y + 2, w - 4, ill_h)
    cv.hline(x + 2, y + ill_h + 2, w - 4, INK, 2)
    # number badge + region tag + source
    tag_y = y + ill_h + 8
    cv.disc(x + 16, tag_y + 7, 8, INK)
    cv.text_centered(x + 8, tag_y + 4, 16, 1, str(num), WHITE)
    rcol = REGION_COLORS[region]
    tag_w = text_width(region, 1) + 10
    cv.fill_rect(x + 28, tag_y, tag_w, 14, rcol)
    cv.text(x + 33, tag_y + 3, 1, region, WHITE)
    cv.text_right(x + w - 8, tag_y + 3, 1, source, GREY)
    # headline
    hx, hw = x + 10, w - 20
    hy = tag_y + 20
    lines = wrap_text(headline, hw, headline_scale)
    for ln in lines:
        cv.text(hx, hy, headline_scale, ln, INK)
        hy += headline_scale * 7 + 4
    hy += 2
    # summary
    slines = wrap_text(summary, hw, 2)
    for ln in slines:
        if hy + 14 > y + h - 6:
            break
        cv.text(hx, hy, 2, ln, (60, 60, 60))
        hy += 15
    return hy


def draw_digest_item(cv, x, y, w, num, region, headline, detail):
    rcol = REGION_COLORS[region]
    cv.text(x, y, 1, str(num) + ".", rcol)
    nx = x + text_width(str(num) + ". ", 1)
    hlines = wrap_text(headline, w - (nx - x), 1)
    hy = y
    for ln in hlines[:1]:
        cv.text(nx, hy, 1, ln, INK)
        hy += 9
    dlines = wrap_text(detail, w - (nx - x), 1)
    for ln in dlines[:1]:
        cv.text(nx, hy, 1, ln, GREY)
        hy += 9
    return hy

# ---------------------------------------------------------------- page layout
MARGIN = 16
GUT = 8


def build():
    cv = Canvas(W, H, PAPER)
    # outer frame
    cv.rect(6, 6, W - 12, H - 12, INK, 3)

    # eyebrow
    cv.text(MARGIN, 16, 1,
            "THE WORLD'S NEWS IN ONE PICTURE - ALL 7 REGIONS", RED)
    cv.text_right(W - MARGIN, 16, 1,
                  "35 STORIES - 7 REGIONS - ALL FROM WEDNESDAY", RED)
    cv.hline(MARGIN, 28, W - 2 * MARGIN, INK, 2)

    # masthead: date line, big pixel type
    cv.text_centered(MARGIN, 36, W - 2 * MARGIN, 6,
                     "WEDNESDAY 25 NOVEMBER 2026", INK, spacing=4)
    cv.hline(MARGIN, 84, W - 2 * MARGIN, INK, 2)

    # ticker / KPI strip
    cv.text_centered(MARGIN, 90, W - 2 * MARGIN, 1, TICKER, INK)
    cv.hline(MARGIN, 104, W - 2 * MARGIN, INK, 2)

    # top row: 3 large cards
    y = 112
    cw = (W - 2 * MARGIN - 2 * GUT) // 3
    for i, card in enumerate(CARDS_TOP):
        x = MARGIN + i * (cw + GUT)
        draw_card(cv, x, y, cw, 218, *card, headline_scale=3, ill_h=64)

    # second row: 4 medium cards
    y = 338
    cw = (W - 2 * MARGIN - 3 * GUT) // 4
    for i, card in enumerate(CARDS_MID):
        x = MARGIN + i * (cw + GUT)
        draw_card(cv, x, y, cw, 176, *card, headline_scale=2, ill_h=44)

    # third row: 4 medium cards
    y = 522
    for i, card in enumerate(CARDS_LOW):
        x = MARGIN + i * (cw + GUT)
        draw_card(cv, x, y, cw, 176, *card, headline_scale=2, ill_h=44)

    # bottom section headers
    y = 712
    cv.text(MARGIN, y, 2, "WHERE IT HAPPENED", INK)
    cv.text(MARGIN + 376, y, 2, "ALSO ON WEDNESDAY 25 NOVEMBER", INK)
    cv.hline(MARGIN, y + 18, W - 2 * MARGIN, INK, 2)

    # map (left)
    mx, my = MARGIN, y + 26
    draw_map(cv, mx, my)
    # pins
    for i, (lon, lat, dx, dy) in enumerate(PINS, start=1):
        px, py = lonlat_to_xy(lon, lat)
        px += mx + dx
        py += my + dy
        cv.disc(px, py, 8, RED)
        cv.disc(px, py, 8, RED)
        cv.text_centered(px - 7, py - 3, 14, 1, str(i), WHITE)
    # map legend under the map
    ly = my + MAP_H + 8
    cv.text(mx, ly, 1, LEGEND, INK)

    # digest (right), two columns of 12
    dx0 = MARGIN + 376
    col_w = (W - MARGIN - dx0 - GUT) // 2
    dy = my
    for col in range(2):
        cx = dx0 + col * (col_w + GUT)
        cy = dy
        for item in DIGEST[col * 12:(col + 1) * 12]:
            cy = draw_digest_item(cv, cx, cy, col_w, *item)
            cy += 1
    # footer
    fy = H - 34
    cv.hline(MARGIN, fy - 6, W - 2 * MARGIN, INK, 2)
    cv.text_centered(
        MARGIN, fy, W - 2 * MARGIN, 1,
        "EVERY STORY HERE HAPPENED OR WAS FIRST REPORTED ON WEDNESDAY 25 NOVEMBER 2026. CONTESTED CLAIMS ARE MARKED AS CLAIMS.",
        INK)
    cv.text_centered(
        MARGIN, fy + 11, W - 2 * MARGIN, 1,
        "SOURCES: REUTERS, AP, BBC, UN, XINHUA, JUST SECURITY, ISW. ORIGINAL DRAWINGS.",
        GREY)
    return cv


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or ("/output" if os.path.exists("/output") else "./output")
    out = os.path.join(outdir, "entry.png")
    cv = build()
    size = write_png(cv, out)
    print("wrote", out, size, "bytes")


if __name__ == "__main__":
    main()
