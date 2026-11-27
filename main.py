#!/usr/bin/env python3
"""news-image-20261127: editorial illustration of the world's news,
Friday 27 November 2026. Standard library only, deterministic.

Stories (verified 27 Nov 2026, late morning WIB):
  1. Gulf oil attacks (dominant): Houthi strikes on Saudi refineries -
     Ras Tanura claimed Wed 25 Nov, Jazan hit Thu 26 Nov killing
     1 worker and halting some operations; Brent crude above $96.
  2. Cairo tanker fire: fuel tanker overturned on the Warraq Ring
     Road, Wed 25 Nov evening; 31 killed, 27 vehicles burned.
  3. US Thanksgiving storm: powerful storm on Thu 26 Nov knocked
     out power to about 900,000 customers; the Macy's Thanksgiving
     Day Parade was postponed for the first time in 100 years.
  4. Indonesia mine flood: flooding at an illegal gold mine in
     Indonesia left miners dead and missing; rescuers searched
     the flooded workings.
"""
import os
import struct
import zlib

W, H = 1600, 1000

PAPER = (247, 242, 231)
INK = (26, 26, 26)
RED = (192, 57, 43)
TEAL = (31, 92, 107)
GREY = (120, 116, 108)
LIGHT = (255, 255, 255)
SKY = (214, 228, 228)
AMBER = (214, 148, 32)

# ---------------------------------------------------------------- font
# 5x7 bitmap font, one glyph = 7 rows of 5 bits ("#" = on).
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11100", "10010", "10001", "10001", "10001", "10010", "11100"),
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
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "00000", "00100"),
    ",": ("00000", "00000", "00000", "00000", "00100", "00100", "01000"),
    "'": ("00100", "00100", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    ":": ("00000", "00100", "00000", "00000", "00000", "00100", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.rect(x0 - t // 2, y0 - t // 2, t, t, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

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
                for xx in range(int(min(xs)), int(max(xs)) + 1):
                    self.set(xx, yy, c)

    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT[" "])
            for r, row in enumerate(g):
                for col, bit in enumerate(row):
                    if bit == "1":
                        self.rect(cx + col * scale, y + r * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale

    def text_centred(self, cx, y, s, scale, c):
        self.text(cx - self.text_w(s, scale) // 2, y, s, scale, c)


def png_bytes(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


# ---------------------------------------------------------------- scenes
def draw_refinery(cv, x, y, w, h):
    """Dominant scene: refinery under a plume of black smoke."""
    cv.rect(x, y, w, h, SKY)
    # sun disc, pale
    cv.circle(x + w - 110, y + 70, 42, AMBER)
    # smoke plume: stacked grey circles rising from the left tower
    for (sx, sy, r) in ((300, 150, 58), (360, 110, 70), (440, 90, 62),
                        (520, 130, 48), (250, 200, 40)):
        cv.circle(x + sx, y + sy, r, (70, 68, 64))
    for (sx, sy, r) in ((330, 130, 34), (420, 100, 30), (480, 120, 26)):
        cv.circle(x + sx, y + sy, r, (105, 102, 96))
    # ground / sea band
    cv.rect(x, y + h - 70, w, 70, TEAL)
    cv.hline(x, y + h - 70, w, INK, 4)
    # storage tanks: light body with ink outline and bands
    for tx in (60, 210):
        cv.rect(x + tx, y + h - 190, 120, 120, LIGHT)
        cv.rect(x + tx, y + h - 190, 120, 4, INK)
        cv.rect(x + tx, y + h - 74, 120, 4, INK)
        cv.rect(x + tx, y + h - 190, 4, 120, INK)
        cv.rect(x + tx + 116, y + h - 190, 4, 120, INK)
        cv.hline(x + tx, y + h - 150, 120, INK, 3)
        cv.hline(x + tx, y + h - 115, 120, INK, 3)
    # distillation towers
    for tx, th in ((400, 210), (480, 250), (560, 180)):
        cv.rect(x + tx, y + h - 70 - th, 46, th, INK)
        cv.rect(x + tx + 8, y + h - 70 - th, 30, th, (60, 60, 60))
        cv.triangle(((x + tx - 4, y + h - 70 - th),
                     (x + tx + 50, y + h - 70 - th),
                     (x + tx + 23, y + h - 100 - th)), INK)
    # flare stack with flame
    cv.rect(x + 660, y + h - 300, 18, 230, INK)
    cv.triangle(((x + 640, y + h - 300), (x + 698, y + h - 300),
                 (x + 669, y + h - 380)), RED)
    cv.triangle(((x + 652, y + h - 300), (x + 686, y + h - 300),
                 (x + 669, y + h - 350)), AMBER)
    # flames licking a tank on the right
    cv.triangle(((x + 760, y + h - 70), (x + 860, y + h - 70),
                 (x + 810, y + h - 190)), RED)
    cv.triangle(((x + 780, y + h - 70), (x + 840, y + h - 70),
                 (x + 810, y + h - 150)), AMBER)
    # oil barrel in the foreground
    cv.rect(x + 700, y + h - 130, 70, 60, RED)
    cv.hline(x + 700, y + h - 112, 70, INK, 3)
    cv.hline(x + 700, y + h - 88, 70, INK, 3)
    # rising price arrow over the scene
    cv.line(x + 60, y + h - 120, x + 300, y + h - 220, RED, 7)
    cv.line(x + 300, y + h - 220, x + 250, y + h - 215, RED, 7)
    cv.line(x + 300, y + h - 220, x + 295, y + h - 170, RED, 7)


def draw_cairo(cv, x, y, w, h):
    """Vignette: tanker truck overturned, flames, Cairo road."""
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y + h - 46, w, 46, (200, 194, 182))
    cv.hline(x, y + h - 46, w, INK, 3)
    # overturned tanker: cylinder on its side
    cv.rect(x + 90, y + 78, 190, 64, INK)
    cv.rect(x + 96, y + 84, 178, 52, (90, 88, 86))
    cv.circle(x + 96, y + 110, 26, INK)
    cv.circle(x + 96, y + 110, 18, (140, 138, 130))
    cv.circle(x + 130, y + 148, 12, INK)
    cv.circle(x + 250, y + 148, 12, INK)
    # flames
    cv.triangle(((x + 300, y + 130), (x + 380, y + 130),
                 (x + 340, y + 30)), RED)
    cv.triangle(((x + 320, y + 130), (x + 360, y + 130),
                 (x + 340, y + 70)), AMBER)
    cv.triangle(((x + 120, y + 130), (x + 180, y + 130),
                 (x + 150, y + 60)), RED)
    # smoke
    for (sx, sy, r) in ((330, 40, 26), (360, 22, 20), (300, 22, 16)):
        cv.circle(x + sx, y + sy, r, (70, 68, 64))
    # small car silhouettes behind
    cv.rect(x + 330, y + h - 78, 90, 32, INK)


def draw_storm(cv, x, y, w, h):
    """Vignette: Thanksgiving storm - bent tree, rain, dark house."""
    cv.rect(x, y, w, h, (178, 196, 205))
    # rain slashes
    for rx in range(20, w - 10, 34):
        cv.line(x + rx, y + 12, x + rx - 12, y + 44, LIGHT, 3)
        cv.line(x + rx + 8, y + 70, x + rx - 4, y + 102, LIGHT, 3)
    # house, dark windows
    cv.rect(x + 60, y + 96, 130, 74, INK)
    cv.triangle(((x + 50, y + 96), (x + 200, y + 96),
                 (x + 125, y + 56)), RED)
    cv.rect(x + 78, y + 118, 22, 22, AMBER)
    cv.rect(x + 150, y + 118, 22, 22, AMBER)
    # tree bent by wind
    cv.line(x + 300, y + h - 20, x + 350, y + 60, INK, 9)
    cv.circle(x + 360, y + 52, 34, (46, 90, 60))
    cv.circle(x + 330, y + 70, 24, (46, 90, 60))
    # fallen power pole
    cv.line(x + 400, y + h - 20, x + 430, y + 120, INK, 7)
    cv.line(x + 405, y + 128, x + 455, y + 118, INK, 5)
    cv.rect(x, y + h - 20, w, 20, (140, 150, 140))


def draw_mine(cv, x, y, w, h):
    """Vignette: flooded gold mine in Indonesia - hills, water, lamp."""
    cv.rect(x, y, w, h, SKY)
    # hills
    cv.triangle(((x, y + h - 40), (x + 200, y + h - 40),
                 (x + 100, y + 40)), (90, 120, 80))
    cv.triangle(((x + 180, y + h - 40), (x + 460, y + h - 40),
                 (x + 330, y + 20)), (70, 100, 66))
    # flood water
    cv.rect(x, y + h - 52, w, 52, TEAL)
    cv.hline(x + 30, y + h - 38, 120, LIGHT, 3)
    cv.hline(x + 260, y + h - 28, 140, LIGHT, 3)
    # mine entrance, dark
    cv.rect(x + 200, y + 96, 90, 74, INK)
    cv.triangle(((x + 200, y + 96), (x + 290, y + 96),
                 (x + 245, y + 66)), INK)
    # helmet lamp / search light
    cv.circle(x + 245, y + 130, 10, AMBER)
    cv.triangle(((x + 245, y + 130), (x + 380, y + 100),
                 (x + 380, y + 160)), AMBER)
    # rescue boat
    cv.triangle(((x + 60, y + h - 46), (x + 150, y + h - 46),
                 (x + 105, y + h - 18)), RED)


def build():
    cv = Canvas(W, H, PAPER)
    # ---- masthead
    cv.rect(0, 0, W, 96, INK)
    cv.text(40, 22, "FRIDAY", 4, LIGHT)
    cv.text(40, 54, "27 NOVEMBER 2026", 4, AMBER)
    cv.text_centred(W // 2 + 60, 18, "THE DAY IN ONE PICTURE", 6, LIGHT)
    cv.text_centred(W // 2 + 60, 62, "THE WORLD IN ONE PICTURE", 3, LIGHT)
    cv.hline(0, 96, W, RED, 6)

    # ---- dominant panel: Gulf oil attacks
    dx, dy, dw, dh = 40, 116, 1520, 500
    cv.rect(dx - 4, dy - 4, dw + 8, dh + 8, INK)
    draw_refinery(cv, dx, dy, dw, 330)
    cv.rect(dx, dy + 330, dw, dh - 330, LIGHT)
    cv.hline(dx, dy + 330, dw, INK, 4)
    cv.text(dx + 30, dy + 352, "OIL UNDER FIRE", 7, RED)
    cv.text(dx + 30, dy + 418, "BRENT ABOVE $96 AS GULF REFINERIES ARE HIT", 4, INK)
    cv.text(dx + 30, dy + 458, "JAZAN STRIKE KILLS 1 WORKER, HALTS OPERATIONS", 3, GREY)
    # price tag
    cv.rect(dx + dw - 260, dy + 352, 230, 96, TEAL)
    cv.text(dx + dw - 238, dy + 372, "BRENT", 3, LIGHT)
    cv.text(dx + dw - 238, dy + 400, "$96", 6, LIGHT)

    # ---- three vignettes
    vy, vh = 648, 300
    vw = 493
    panels = [
        (40, draw_cairo, "CAIRO TANKER FIRE",
         "31 KILLED, 27 VEHICLES BURNED"),
        (553, draw_storm, "THANKSGIVING STORM",
         "900,000 WITHOUT POWER IN THE US"),
        (1067, draw_mine, "INDONESIA MINE FLOOD",
         "RESCUERS SEARCH FLOODED GOLD MINE"),
    ]
    for px, fn, head, sub in panels:
        cv.rect(px - 3, vy - 3, vw + 6, vh + 6, INK)
        cv.rect(px, vy, vw, vh, LIGHT)
        fn(cv, px, vy, vw, 170)
        cv.hline(px, vy + 170, vw, INK, 4)
        cv.text(px + 16, vy + 188, head, 4, INK)
        # wrap the sub-line by hand: it fits at scale 2
        cv.text(px + 16, vy + 232, sub, 2, RED)

    # ---- footer
    cv.hline(40, 972, 1520, INK, 3)
    cv.text_centred(W // 2, 980, "27 NOVEMBER 2026", 2, GREY)
    return cv


def main():
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    # clear the output dir one entry at a time; never remove the dir
    for name in os.listdir(out_dir):
        p = os.path.join(out_dir, name)
        if os.path.isfile(p):
            os.remove(p)
    cv = build()
    data = png_bytes(cv)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
