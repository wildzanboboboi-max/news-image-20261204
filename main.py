#!/usr/bin/env python3
"""news-image-20261204 - make.fun entry.

A 1024x1024 front-page poster for Friday 4 December 2026. The lead
panel covers the Bitcoin crash under a quantum-encryption alarm; four
cards follow (the Nvidia Senate hearing, the UAE leaving the Sudan
Quad, India's women's-reservation bills, the UN Horn of Africa hunger
appeal); a wide strip reports the Corum earthquake in Turkey; a closing
roundup lists four shorter items. Everything is Python 3 standard
library: a 5x7 bitmap typeface drawn by hand, an RGB raster buffer,
small vector pictograms and a minimal PNG writer. The program reads no
network, no clock and no randomness, so repeated runs emit the same
bytes. Layout order: masthead, lead panel with stat box, 2x2 story
grid, earthquake strip, roundup, footer.

Usage:  python3 main.py
Output: $MAKEFUN_OUTPUT_DIR/entry.png  (default ./out/entry.png)
"""

import os
import struct
import sys
import zlib

# ---------------------------------------------------------------- font
# 5x7 bitmap glyphs as slash-joined rows, top to bottom: 1 = ink.
FONT = {
    "A": "01110/10001/10001/11111/10001/10001/10001",
    "B": "11110/10001/10001/11110/10001/10001/11110",
    "C": "01110/10001/10000/10000/10000/10001/01110",
    "D": "11110/10001/10001/10001/10001/10001/11110",
    "E": "11111/10000/10000/11110/10000/10000/11111",
    "F": "11111/10000/10000/11110/10000/10000/10000",
    "G": "01110/10001/10000/10111/10001/10001/01111",
    "H": "10001/10001/10001/11111/10001/10001/10001",
    "I": "01110/00100/00100/00100/00100/00100/01110",
    "J": "00111/00010/00010/00010/00010/10010/01100",
    "K": "10001/10010/10100/11000/10100/10010/10001",
    "L": "10000/10000/10000/10000/10000/10000/11111",
    "M": "10001/11011/10101/10101/10001/10001/10001",
    "N": "10001/11001/10101/10011/10001/10001/10001",
    "O": "01110/10001/10001/10001/10001/10001/01110",
    "P": "11110/10001/10001/11110/10000/10000/10000",
    "Q": "01110/10001/10001/10001/10101/10010/01101",
    "R": "11110/10001/10001/11110/10100/10010/10001",
    "S": "01111/10000/10000/01110/00001/00001/11110",
    "T": "11111/00100/00100/00100/00100/00100/00100",
    "U": "10001/10001/10001/10001/10001/10001/01110",
    "V": "10001/10001/10001/10001/10001/01010/00100",
    "W": "10001/10001/10001/10101/10101/11011/10001",
    "X": "10001/10001/01010/00100/01010/10001/10001",
    "Y": "10001/10001/01010/00100/00100/00100/00100",
    "Z": "11111/00001/00010/00100/01000/10000/11111",
    "0": "01110/10001/10011/10101/11001/10001/01110",
    "1": "00100/01100/00100/00100/00100/00100/01110",
    "2": "01110/10001/00001/00110/01000/10000/11111",
    "3": "11111/00010/00100/00010/00001/10001/01110",
    "4": "00010/00110/01010/10010/11111/00010/00010",
    "5": "11111/10000/11110/00001/00001/10001/01110",
    "6": "00110/01000/10000/11110/10001/10001/01110",
    "7": "11111/00001/00010/00100/01000/01000/01000",
    "8": "01110/10001/10001/01110/10001/10001/01110",
    "9": "01110/10001/10001/01111/00001/00010/01100",
    " ": "00000/00000/00000/00000/00000/00000/00000",
    ".": "00000/00000/00000/00000/00000/01100/01100",
    ",": "00000/00000/00000/00000/01100/00100/01000",
    "'": "00100/00100/01000/00000/00000/00000/00000",
    "-": "00000/00000/00000/01110/00000/00000/00000",
    ":": "00000/01100/01100/00000/01100/01100/00000",
    "!": "00100/00100/00100/00100/00100/00000/00100",
    "?": "01110/10001/00001/00110/00100/00000/00100",
    "(": "00010/00100/01000/01000/01000/00100/00010",
    ")": "01000/00100/00010/00010/00010/00100/00010",
    "&": "01100/10010/10100/01000/10101/10010/01101",
    "/": "00001/00010/00010/00100/01000/01000/10000",
    "+": "00000/00100/00100/11111/00100/00100/00000",
    "%": "11001/11010/00010/00100/01000/01011/10011",
    "$": "00100/01111/10100/01110/00101/11110/00100",
    "#": "01010/01010/11111/01010/11111/01010/01010",
    "*": "00000/10101/01110/11111/01110/10101/00000",
}

# ------------------------------------------------------------- palette
SIZE = 1024
BG_PAPER = (247, 244, 236)
BG_CARD = (255, 253, 247)
C_INK = (20, 20, 26)
C_NAVY = (16, 24, 52)
C_GOLD = (198, 152, 44)
C_RED = (158, 28, 28)
C_TEAL = (0, 106, 106)
C_PURPLE = (86, 48, 138)
C_GREEN = (28, 112, 62)
C_ORANGE = (196, 102, 18)
C_GREY = (112, 108, 100)
C_WHITE = (255, 255, 255)
C_BROWN = (120, 72, 28)


# -------------------------------------------------------------- raster
class Raster:
    """A plain RGB pixel buffer with tiny drawing primitives."""

    def __init__(self, width, height, background):
        self.width = width
        self.height = height
        self.buf = bytearray(background * (width * height))

    def plot(self, px, py, colour):
        if 0 <= px < self.width and 0 <= py < self.height:
            off = (py * self.width + px) * 3
            self.buf[off:off + 3] = bytes(colour)

    def fill(self, x0, y0, wdt, hgt, colour):
        for row in range(y0, y0 + hgt):
            for col in range(x0, x0 + wdt):
                self.plot(col, row, colour)

    def frame(self, x0, y0, wdt, hgt, colour, weight=2):
        self.fill(x0, y0, wdt, weight, colour)
        self.fill(x0, y0 + hgt - weight, wdt, weight, colour)
        self.fill(x0, y0, weight, hgt, colour)
        self.fill(x0 + wdt - weight, y0, weight, hgt, colour)

    def circle(self, cx, cy, radius, colour):
        for row in range(cy - radius, cy + radius + 1):
            for col in range(cx - radius, cx + radius + 1):
                if (col - cx) ** 2 + (row - cy) ** 2 <= radius * radius:
                    self.plot(col, row, colour)

    def stroke(self, ax, ay, bx, by, colour, weight=3):
        steps = max(abs(bx - ax), abs(by - ay), 1)
        for i in range(steps + 1):
            px = ax + (bx - ax) * i // steps
            py = ay + (by - ay) * i // steps
            self.fill(px - weight // 2, py - weight // 2, weight, weight,
                      colour)

    def draw_text(self, x0, y0, s, scale, colour):
        cursor = x0
        for ch in s.upper():
            rows = FONT.get(ch, FONT["?"]).split("/")
            for r_idx, bits in enumerate(rows):
                for c_idx, bit in enumerate(bits):
                    if bit == "1":
                        self.fill(cursor + c_idx * scale,
                                  y0 + r_idx * scale, scale, scale, colour)
            cursor += 6 * scale
        return cursor - x0

    def measure(self, s, scale):
        return len(s) * 6 * scale - scale if s else 0

    def center_text(self, y0, s, scale, colour, lo=0, hi=None):
        if hi is None:
            hi = self.width
        start = lo + (hi - lo - self.measure(s, scale)) // 2
        self.draw_text(start, y0, s, scale, colour)


def wrap_lines(text, max_width, scale):
    """Greedy word wrap: lines of at most max_width pixels at scale."""
    limit = max(1, max_width // (6 * scale))
    out_lines = []
    current = ""
    for word in text.split():
        joined = (current + " " + word).strip()
        if len(joined) <= limit:
            current = joined
        else:
            if current:
                out_lines.append(current)
            current = word
    if current:
        out_lines.append(current)
    return out_lines


# ---------------------------------------------------------- pictograms
def icon_crash(r, x, y):
    """Falling chart with a coin (lead stat box)."""
    r.fill(x, y + 58, 86, 3, C_WHITE)
    r.fill(x, y, 3, 61, C_WHITE)
    points = [(8, 10), (24, 18), (38, 14), (52, 32), (66, 44), (80, 54)]
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        r.stroke(x + ax, y + ay, x + bx, y + by, C_RED, 5)
    for px, py in points:
        r.circle(x + px, y + py, 4, C_RED)
    r.circle(x + 66, y + 14, 10, C_GOLD)
    r.draw_text(x + 60, y + 8, "B", 2, C_INK)


def icon_chip(r, x, y):
    """Microchip (Nvidia Senate hearing)."""
    r.fill(x + 22, y + 14, 40, 36, C_INK)
    r.fill(x + 30, y + 22, 24, 20, C_GREEN)
    for i in range(5):
        r.fill(x + 26 + i * 8, y + 4, 4, 10, C_INK)
        r.fill(x + 26 + i * 8, y + 50, 4, 10, C_INK)
        r.fill(x + 10, y + 18 + i * 8, 12, 4, C_INK)
        r.fill(x + 62, y + 18 + i * 8, 12, 4, C_INK)
    r.draw_text(x + 36, y + 26, "AI", 2, C_WHITE)


def icon_flag_out(r, x, y):
    """A flag with an exit arrow (UAE leaves the Sudan Quad)."""
    r.fill(x + 10, y, 3, 56, C_INK)
    r.fill(x + 13, y + 1, 40, 12, C_RED)
    r.fill(x + 13, y + 13, 40, 12, C_WHITE)
    r.frame(x + 13, y + 13, 40, 12, C_INK, 1)
    r.fill(x + 13, y + 25, 40, 12, C_GREEN)
    r.stroke(x + 58, y + 44, x + 80, y + 44, C_INK, 4)
    r.stroke(x + 72, y + 36, x + 82, y + 44, C_INK, 4)
    r.stroke(x + 72, y + 52, x + 82, y + 44, C_INK, 4)


def icon_parliament(r, x, y):
    """Parliament columns and dome (India bills)."""
    r.fill(x + 30, y + 2, 24, 4, C_ORANGE)
    for i, span in enumerate((24, 34, 44)):
        r.fill(x + 42 - span // 2, y + 6 + i * 4, span, 4, C_ORANGE)
    r.fill(x + 6, y + 20, 72, 5, C_INK)
    for i in range(5):
        r.fill(x + 10 + i * 15, y + 27, 7, 26, C_INK)
    r.fill(x + 6, y + 55, 72, 5, C_INK)


def icon_wheat(r, x, y):
    """Wheat sheaf (UN hunger appeal)."""
    r.stroke(x + 42, y + 60, x + 42, y + 10, C_BROWN, 4)
    for i in range(4):
        yy = y + 12 + i * 11
        r.stroke(x + 42, yy + 10, x + 24, yy, C_GOLD, 4)
        r.stroke(x + 42, yy + 10, x + 60, yy, C_GOLD, 4)
        r.circle(x + 24, yy, 3, C_GOLD)
        r.circle(x + 60, yy, 3, C_GOLD)
    r.circle(x + 42, y + 8, 4, C_GOLD)


def icon_quake(r, x, y):
    """Cracked ground with a house (Turkey earthquake)."""
    r.fill(x + 34, y + 10, 52, 30, C_WHITE)
    r.stroke(x + 30, y + 12, x + 60, y - 6, C_RED, 5)
    r.stroke(x + 90, y + 12, x + 60, y - 6, C_RED, 5)
    r.fill(x + 54, y + 24, 12, 16, C_INK)
    r.fill(x + 6, y + 42, 108, 4, C_WHITE)
    crack = [(10, 42), (30, 52), (46, 44), (62, 58), (78, 46), (96, 56),
             (112, 46)]
    for (ax, ay), (bx, by) in zip(crack, crack[1:]):
        r.stroke(x + ax, y + ay, x + bx, y + by, C_GOLD, 3)


# ------------------------------------------------------------- content
# Six stories from Friday 4 December 2026 reporting.
# Sources documented in NEWS-FILL-4DEC.md.
LEAD = ("LEAD STORY - MARKETS / TECHNOLOGY",
        "BITCOIN CRASHES AS QUANTUM ALARM SOUNDS",
        "Bitcoin falls over 14% below $51,000, its lowest since August "
        "2024, as the NSA and big tech warn AI and quantum advances "
        "threaten today's encryption.",
        "PETER LEWIS BRIEFING - USA TODAY")

CARDS = [
    ("USA / CHIPS", C_GREEN, icon_chip,
     "NVIDIA CEO GRILLED BY SENATE",
     "Huang faces bipartisan questions over chips diverted to China.",
     "USA TODAY"),
    ("SUDAN", C_RED, icon_flag_out,
     "UAE QUITS THE SUDAN QUAD",
     "Emirates leave the Sudan peace group, citing differences.",
     "JAGRAN JOSH"),
    ("INDIA", C_ORANGE, icon_parliament,
     "WOMEN'S RESERVATION BILLS PASS",
     "Both Houses pass three bills, 177-65.",
     "JAGRAN JOSH"),
    ("AFRICA / UN", C_PURPLE, icon_wheat,
     "UN SEEKS $2.8BN FOR HUNGER",
     "Guterres appeals for aid as famine risk grows in the Horn of Africa.",
     "JAGRAN JOSH"),
]

WIDE = ("TURKEY", C_RED,
        "MAGNITUDE 5.5 QUAKE HITS CORUM",
        "A 5.5 earthquake strikes Turkey's central Corum province, disaster agency says.",
        "JAGRAN JOSH")

ALSO = [
    "GUKESH DRAWS GAME 7 IN GENEVA",
    "ADB: $350M FOR BANGLADESH SCHOOLS",
    "NEPAL UNVEILS KATHMANDU VISION 2040",
    "UN: STRONGEST EL NINO PEAKING",
]


# ------------------------------------------------------------- drawing
def story_card(r, x, y, w, h, kicker, colour, icon, headline, summary,
               source):
    r.fill(x, y, w, h, BG_CARD)
    r.frame(x, y, w, h, C_INK, 3)
    r.fill(x, y, w, 32, colour)
    r.draw_text(x + 16, y + 9, kicker, 2, C_WHITE)
    icon(r, x + w - 102, y + 42)
    cursor_y = y + 44
    head = wrap_lines(headline, w - 32 - 104, 3)
    leading = 24 if len(head) > 2 else 27
    for line in head:
        r.draw_text(x + 16, cursor_y, line, 3, C_INK)
        cursor_y += leading
    cursor_y += 2
    for line in wrap_lines(summary, w - 32, 2):
        if cursor_y + 14 > y + h - 28:
            break
        r.draw_text(x + 16, cursor_y, line, 2, C_INK)
        cursor_y += 18
    r.draw_text(x + 16, y + h - 20, "SOURCE: " + source, 1, C_GREY)


def build_poster():
    r = Raster(SIZE, SIZE, BG_PAPER)
    margin = 28
    span_w = SIZE - 2 * margin

    # ---- masthead band
    r.fill(0, 0, SIZE, 148, C_NAVY)
    r.center_text(26, "THE DAILY POSTER", 6, C_WHITE)
    r.center_text(84, "FRIDAY 4 DECEMBER 2026", 3, C_GOLD)
    r.center_text(116, "THE DAY IN WORLD NEWS - SIX STORIES", 2, BG_PAPER)
    r.fill(0, 148, SIZE, 5, C_GOLD)

    # ---- lead story
    lx, ly, lw, lh = margin, 166, span_w, 232
    r.fill(lx, ly, lw, lh, BG_CARD)
    r.frame(lx, ly, lw, lh, C_INK, 3)
    r.fill(lx, ly, lw, 36, C_RED)
    r.draw_text(lx + 18, ly + 11, LEAD[0], 2, C_WHITE)
    text_span = lw - 36 - 252
    cursor_y = ly + 56
    for line in wrap_lines(LEAD[1], text_span, 4):
        r.draw_text(lx + 18, cursor_y, line, 4, C_INK)
        cursor_y += 36
    cursor_y += 4
    for line in wrap_lines(LEAD[2], text_span, 2):
        r.draw_text(lx + 18, cursor_y, line, 2, C_INK)
        cursor_y += 20
    r.draw_text(lx + 18, ly + lh - 26, "SOURCE: " + LEAD[3], 1, C_GREY)
    # stat box
    sx, sy, sw, sh = lx + lw - 252, ly + 52, 234, 162
    r.fill(sx, sy, sw, sh, C_NAVY)
    r.center_text(sy + 10, "-14%", 7, C_GOLD, sx, sx + sw)
    r.center_text(sy + 66, "BELOW $51,000", 2, C_WHITE, sx, sx + sw)
    r.center_text(sy + 86, "LOWEST SINCE 2024", 2, C_WHITE, sx, sx + sw)
    icon_crash(r, sx + 74, sy + 96)

    # ---- 2x2 story grid
    grid_y, grid_h = 414, 352
    gap = 14
    cell_w = (span_w - gap) // 2
    cell_h = (grid_h - gap) // 2
    for idx, card in enumerate(CARDS):
        row, col = divmod(idx, 2)
        story_card(r, margin + col * (cell_w + gap),
                   grid_y + row * (cell_h + gap), cell_w, cell_h, *card)

    # ---- wide earthquake card
    wy, wh = 780, 128
    r.fill(margin, wy, span_w, wh, BG_CARD)
    r.frame(margin, wy, span_w, wh, C_INK, 3)
    r.fill(margin, wy, 150, wh, C_RED)
    icon_quake(r, margin + 15, wy + 30)
    tx = margin + 170
    r.draw_text(tx, wy + 12, WIDE[0], 2, C_RED)
    cursor_y = wy + 34
    for line in wrap_lines(WIDE[2], span_w - 190, 3):
        r.draw_text(tx, cursor_y, line, 3, C_INK)
        cursor_y += 27
    cursor_y += 2
    for line in wrap_lines(WIDE[3], span_w - 190, 2):
        r.draw_text(tx, cursor_y, line, 2, C_INK)
        cursor_y += 19
    r.draw_text(tx, wy + wh - 22, "SOURCE: " + WIDE[4], 1, C_GREY)

    # ---- also strip
    ay = 922
    r.fill(margin, ay, span_w, 3, C_INK)
    r.draw_text(margin, ay + 10, "ALSO ON 4 DEC", 2, C_RED)
    for i, item in enumerate(ALSO):
        col, row = divmod(i, 2)
        r.draw_text(margin + col * (cell_w + gap), ay + 34 + row * 20,
                    "- " + item, 2, C_INK)

    # ---- footer
    r.fill(margin, 1000, span_w, 2, C_INK)
    r.center_text(1008, "SOURCES: PETER LEWIS BRIEFING - USA TODAY - JAGRAN JOSH",
                  1, C_GREY)
    return r


# ------------------------------------------------------------- PNG out
def png_chunk(kind, data):
    body = struct.pack(">I", len(data)) + kind + data
    return body + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def save_png(raster, path):
    scan = bytearray()
    row_len = raster.width * 3
    for row in range(raster.height):
        scan.append(0)  # filter: none
        scan += raster.buf[row * row_len:(row + 1) * row_len]
    png = b"\x89PNG\r\n\x1a\n"
    png += png_chunk(b"IHDR", struct.pack(">IIBBBBB", raster.width,
                                          raster.height, 8, 2, 0, 0, 0))
    png += png_chunk(b"IDAT", zlib.compress(bytes(scan), 9))
    png += png_chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    size = save_png(build_poster(), path)
    print(f"wrote {path} ({size} bytes, {SIZE}x{SIZE})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
