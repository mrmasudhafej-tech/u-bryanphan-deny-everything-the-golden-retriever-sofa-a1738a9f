#!/usr/bin/env python3
"""Deny Everything: draws an editorial cartoon of a golden retriever
sitting proudly in exploded sofa-cushion fluff, denying everything.
Pure-stdlib rasterizer + PNG encoder, no dependencies."""
import math
import os
import random
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        i = (y * W + max(0, x0)) * 3
        row = bytes(c) * (min(W, x1) - max(0, x0))
        px[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        rect(int(cx - dx), y, int(cx + dx) + 1, y + 1, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def poly(points, c):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            rect(int(nodes[i]), y, int(nodes[i + 1]) + 1, y + 1, c)


def thick_line(x1, y1, x2, y2, w, c):
    steps = max(abs(x2 - x1), abs(y2 - y1), 1)
    for s in range(steps + 1):
        circle(int(x1 + (x2 - x1) * s / steps),
               int(y1 + (y2 - y1) * s / steps), w // 2, c)


def outlined_ellipse(cx, cy, rx, ry, fill, line, lw=6):
    ellipse(cx, cy, rx + lw, ry + lw, line)
    ellipse(cx, cy, rx, ry, fill)


INK = (43, 38, 34)
WALL = (246, 236, 214)
FLOOR = (222, 184, 135)
SOFA = (47, 111, 125)
SOFA_D = (35, 86, 98)
SOFA_L = (74, 139, 152)
FLUFF = (255, 252, 245)
FLUFF_S = (226, 220, 205)
GOLD = (232, 170, 76)
GOLD_D = (196, 128, 47)
CREAM = (250, 226, 178)


def fluff_cloud(cx, cy, r, rng):
    for _ in range(9):
        a = rng.uniform(0, 6.28)
        d = rng.uniform(0, r * 0.75)
        rr = rng.uniform(r * 0.35, r * 0.62)
        circle(int(cx + d * math.cos(a)), int(cy + d * math.sin(a) * 0.7),
               int(rr), FLUFF_S)
    for _ in range(9):
        a = rng.uniform(0, 6.28)
        d = rng.uniform(0, r * 0.7)
        rr = rng.uniform(r * 0.32, r * 0.58)
        circle(int(cx + d * math.cos(a)),
               int(cy + d * math.sin(a) * 0.7) - 4, int(rr), FLUFF)


FONT = {
    'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    'B': ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    'C': ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    'F': ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    'H': ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    'I': ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    'L': ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    'M': ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    'N': ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    'R': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    'S': ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    'V': ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    'Y': ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    '.': ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    ' ': ["00000"] * 7,
}


def draw_text(x, y, text, scale, c):
    for ch in text:
        glyph = FONT.get(ch, FONT[' '])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == '1':
                    rect(x + gx * scale, y + gy * scale,
                         x + (gx + 1) * scale, y + (gy + 1) * scale, c)
        x += 6 * scale


def draw():
    rng = random.Random(42)
    rect(0, 0, W, 760, WALL)
    rect(0, 760, W, H, FLOOR)
    for i in range(6):
        rect(0, 760 + i * 46, W, 763 + i * 46, (200, 162, 112))
    # picture frame on wall, crooked
    poly([(96, 120), (300, 96), (316, 262), (112, 286)], INK)
    poly([(112, 134), (288, 112), (302, 250), (126, 272)], (250, 246, 235))
    circle(206, 182, 34, (240, 196, 90))
    poly([(126, 272), (200, 196), (252, 244), (286, 214), (302, 250)], SOFA_L)

    # sofa back and arms
    rect(120, 392, 904, 700, INK)
    rect(130, 402, 894, 700, SOFA)
    rect(130, 402, 894, 470, SOFA_L)
    for x in (300, 512, 724):
        rect(x, 420, x + 8, 640, SOFA_D)
    rect(88, 520, 226, 800, INK)
    rect(98, 530, 216, 790, SOFA)
    ellipse(157, 540, 59, 30, SOFA_L)
    rect(798, 520, 936, 800, INK)
    rect(808, 530, 926, 790, SOFA)
    ellipse(867, 540, 59, 30, SOFA_L)
    # seat base
    rect(120, 660, 904, 816, INK)
    rect(130, 670, 894, 806, SOFA_D)
    # intact side cushions
    rect(226, 618, 396, 712, INK)
    rect(234, 626, 388, 704, SOFA_L)
    rect(628, 618, 798, 712, INK)
    rect(636, 626, 790, 704, SOFA_L)
    # burst middle cushion: jagged hole
    burst = [(404, 640), (452, 606), (492, 648), (536, 602), (574, 646),
             (620, 612), (616, 700), (566, 676), (524, 712), (478, 678),
             (430, 706), (408, 682)]
    poly([(x, y + 8) for x, y in burst], INK)
    poly(burst, (24, 54, 62))
    # torn fabric flaps
    poly([(420, 636), (470, 596), (486, 644)], SOFA_L)
    poly([(556, 640), (606, 600), (612, 652)], SOFA_L)
    # escaped spring
    for i in range(5):
        ellipse(648, 640 - i * 26, 30 - i * 3, 13, INK)
        ellipse(648, 640 - i * 26, 24 - i * 3, 8, WALL)

    # fluff everywhere
    for cx, cy, r in [(300, 640, 66), (712, 636, 60), (512, 700, 96),
                      (240, 820, 80), (790, 826, 86), (512, 884, 110),
                      (150, 920, 70), (884, 918, 74), (392, 800, 64),
                      (646, 806, 62)]:
        fluff_cloud(cx, cy, r, rng)
    for _ in range(46):
        x = rng.randint(60, 964)
        y = rng.randint(300, 960)
        fluff_cloud(x, y, rng.randint(14, 34), rng)

    # ---- golden retriever, sitting proudly in the wreckage ----
    # tail wagging out to the side
    thick_line(640, 700, 792, 606, 46, GOLD_D)
    thick_line(640, 700, 792, 606, 34, GOLD)
    fluff_cloud(800, 596, 30, rng)
    # haunches and body
    outlined_ellipse(512, 656, 148, 128, GOLD, INK, 7)
    outlined_ellipse(512, 690, 96, 96, CREAM, INK, 5)
    # front legs planted wide, paws on fluff
    for x in (432, 592):
        rect(x - 30, 668, x + 30, 806, INK)
        rect(x - 22, 668, x + 22, 800, GOLD)
        outlined_ellipse(x, 806, 44, 24, GOLD, INK, 6)
        for t in (-18, 0, 18):
            thick_line(x + t, 792, x + t, 816, 5, INK)
    # ears
    outlined_ellipse(408, 408, 48, 104, GOLD_D, INK, 7)
    outlined_ellipse(616, 408, 48, 104, GOLD_D, INK, 7)
    # head held high
    outlined_ellipse(512, 396, 122, 112, GOLD, INK, 7)
    outlined_ellipse(512, 452, 72, 52, CREAM, INK, 5)
    # smug closed eyes, raised brows
    thick_line(436, 372, 478, 384, 9, INK)
    thick_line(546, 384, 588, 372, 9, INK)
    thick_line(440, 338, 480, 328, 7, GOLD_D)
    thick_line(544, 328, 584, 338, 7, GOLD_D)
    # nose and self-satisfied smile
    outlined_ellipse(512, 432, 30, 21, INK, INK, 2)
    circle(502, 425, 7, (255, 255, 255))
    thick_line(512, 452, 512, 470, 6, INK)
    for s in range(41):
        a = math.pi * (0.12 + 0.36 * s / 40)
        circle(int(512 - 44 * math.cos(a)), int(458 + 30 * math.sin(a)), 5, INK)
        circle(int(512 + 44 * math.cos(a)), int(458 + 30 * math.sin(a)), 5, INK)
    # tongue tip, unbothered
    outlined_ellipse(540, 496, 17, 24, (238, 138, 150), INK, 4)
    # fluff on his head and one ear, evidence ignored
    fluff_cloud(512, 282, 44, rng)
    fluff_cloud(404, 330, 30, rng)
    fluff_cloud(512, 560, 34, rng)
    fluff_cloud(430, 700, 40, rng)
    fluff_cloud(596, 706, 40, rng)

    # speech bubble
    poly([(648, 300), (700, 196), (742, 286)], INK)
    poly([(656, 292), (700, 208), (734, 284)], (255, 255, 255))
    rect(560, 56, 996, 232, INK)
    rect(570, 66, 986, 222, (255, 255, 255))
    draw_text(586, 94, "I HAVE NEVER SEEN", 4, INK)
    draw_text(586, 138, "THIS SOFA BEFORE", 4, INK)
    draw_text(586, 182, "IN MY LIFE.", 4, INK)


def write_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def main() -> None:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    draw()
    write_png(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
