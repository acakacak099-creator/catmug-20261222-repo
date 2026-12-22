#!/usr/bin/env python3
"""The Cat Clearly Did Not Knock Over That Mug.

Draws one square picture with a tiny pure-Python rasterizer (no PIL, so it
runs anywhere): an orange tabby sitting bolt upright with both front paws
raised in surrender, eyes sliding sideways, beside a teal mug lying on its
side in a spreading coffee puddle. Paw prints in the coffee lead straight
to the cat. The cat has never seen that mug in its life.
"""
import math
import os
import struct
import zlib

W = 1024
SS = 2  # supersample factor, downscaled at the end for smooth edges
S = W * SS
canvas = bytearray(S * S * 3)


def _set(x, y, rgb):
    if 0 <= x < S and 0 <= y < S:
        i = (y * S + x) * 3
        canvas[i:i + 3] = bytes(rgb)


def rect(x0, y0, x1, y1, rgb):
    x0, y0, x1, y1 = int(x0 * SS), int(y0 * SS), int(x1 * SS), int(y1 * SS)
    row = bytes(rgb) * max(0, x1 - x0)
    for y in range(max(0, y0), min(S, y1)):
        i = (y * S + max(0, x0)) * 3
        canvas[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, rgb):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    for y in range(int(cy - ry), int(cy + ry) + 1):
        if y < 0 or y >= S:
            continue
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        half = rx * math.sqrt(1 - t * t)
        x0, x1 = int(cx - half), int(cx + half)
        x0, x1 = max(0, x0), min(S, x1)
        if x1 <= x0:
            continue
        row = bytes(rgb) * (x1 - x0)
        i = (y * S + x0) * 3
        canvas[i:i + len(row)] = row


def polygon(points, rgb):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        if y < 0 or y >= S:
            continue
        nodes = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            x0, x1 = int(nodes[i]), int(nodes[i + 1])
            x0, x1 = max(0, x0), min(S, x1)
            if x1 <= x0:
                continue
            row = bytes(rgb) * (x1 - x0)
            j = (y * S + x0) * 3
            canvas[j:j + len(row)] = row


def line(x1, y1, x2, y2, width, rgb):
    dist = math.hypot(x2 - x1, y2 - y1)
    steps = max(1, int(dist * SS))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, width / 2, rgb)


def arc(cx, cy, rx, ry, a0, a1, width, rgb):
    steps = max(8, int(abs(a1 - a0) * 40))
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], width, rgb)
        prev = p


# palette
WALL = (246, 231, 205)
WALL_D = (238, 216, 182)
GLOW = (252, 226, 178)
TABLE = (178, 118, 74)
TABLE_D = (150, 94, 56)
ORANGE = (242, 152, 62)
ORANGE_D = (206, 106, 40)
CREAM = (255, 241, 222)
PINK = (242, 142, 152)
DARK = (52, 36, 30)
TEAL = (38, 148, 158)
TEAL_D = (26, 112, 122)
COFFEE = (96, 54, 32)
COFFEE_L = (128, 78, 46)
WHITE = (255, 255, 255)
GRAY = (196, 190, 182)
BLUE = (110, 180, 230)


def scene():
    # room: wall, spotlight glow, table
    rect(0, 0, W, W, WALL)
    ellipse(430, 430, 400, 400, GLOW)
    rect(0, 712, W, W, TABLE)
    rect(0, 712, W, 736, TABLE_D)
    for x in range(60, W, 170):  # table planks
        line(x, 740, x - 30, W, 5, TABLE_D)
    # framed picture on the wall, slightly crooked (collateral damage)
    polygon([(768, 96), (952, 116), (940, 268), (756, 248)], (120, 82, 54))
    polygon([(786, 118), (934, 134), (926, 248), (776, 232)], (214, 232, 238))
    ellipse(858, 168, 34, 34, (250, 204, 92))
    polygon([(776, 232), (850, 176), (926, 248)], (140, 186, 140))

    # shadows
    ellipse(408, 896, 250, 42, (140, 86, 50))
    ellipse(790, 872, 190, 34, (140, 86, 50))

    # ---- coffee puddle (under everything on the right) ----
    ellipse(742, 848, 215, 52, COFFEE)
    ellipse(612, 872, 120, 34, COFFEE)
    ellipse(856, 820, 110, 30, COFFEE)
    ellipse(700, 838, 130, 30, COFFEE_L)
    for x, y, r in [(540, 836, 13), (508, 866, 9), (930, 866, 11),
                    (966, 828, 8), (586, 806, 8), (902, 788, 7)]:
        ellipse(x, y, r, r * 2 // 3, COFFEE)
    # paw prints in the coffee, marching straight to the cat
    for x, y in [(706, 892), (658, 916), (612, 942)]:
        ellipse(x, y, 16, 12, (64, 34, 20))
        for dx, dy in [(-17, -12), (-6, -18), (6, -18), (17, -11)]:
            ellipse(x + dx, y + dy, 6, 7, (64, 34, 20))

    # ---- tipped mug on its side, mouth facing the puddle ----
    # handle first (behind body), flopped against the far end
    arc(856, 716, 44, 52, -2.2, 0.9, 24, TEAL_D)
    arc(856, 716, 44, 52, -2.2, 0.9, 14, TEAL)
    # body: a slanted cylinder
    polygon([(688, 700), (700, 806), (884, 776), (872, 668)], TEAL)
    polygon([(688, 700), (700, 806), (884, 776), (872, 668)], TEAL)
    polygon([(700, 806), (884, 776), (880, 742), (696, 770)], TEAL_D)
    # white band with a heart-ish dot pattern
    polygon([(764, 686), (772, 792), (812, 786), (804, 680)], WHITE)
    ellipse(788, 716, 11, 11, PINK)
    ellipse(790, 752, 11, 11, PINK)
    # rim + coffee surface at the mouth
    ellipse(694, 752, 34, 56, TEAL_D)
    ellipse(694, 752, 26, 47, (250, 244, 230))
    ellipse(692, 758, 20, 38, COFFEE)
    ellipse(686, 736, 8, 14, COFFEE_L)
    # last drip leaving the rim
    line(676, 792, 668, 828, 9, COFFEE)
    ellipse(667, 836, 8, 11, COFFEE)
    # steam wisps curling up from the spill
    for x, top in [(706, 520), (778, 486), (848, 528)]:
        prev = None
        for i in range(25):
            t = i / 24
            p = (x + 16 * math.sin(t * 5.2), 664 - (664 - top) * t)
            if prev:
                line(prev[0], prev[1], p[0], p[1], 8, GRAY)
            prev = p
    # fresh splash droplets still in the air by the mug mouth
    for x, y, r in [(648, 716, 9), (622, 752, 7), (660, 672, 6), (604, 706, 5)]:
        ellipse(x, y, r, r + 3, COFFEE)

    # ---- the cat: sitting bolt upright, paws up, never met that mug ----
    # tail curled around the front, striped tip
    arc(430, 820, 235, 88, 0.15, 2.9, 52, ORANGE_D)
    arc(430, 820, 235, 88, 0.15, 2.9, 40, ORANGE)
    for a in (0.5, 0.95, 1.4):
        x = 430 + 235 * math.cos(a)
        y = 820 + 88 * math.sin(a)
        line(x, y - 20, x + 6, y + 20, 13, ORANGE_D)
    # body
    ellipse(408, 668, 196, 224, ORANGE)
    ellipse(408, 700, 118, 168, CREAM)  # chest
    # haunches + feet
    ellipse(252, 830, 92, 66, ORANGE)
    ellipse(564, 830, 92, 66, ORANGE)
    ellipse(300, 886, 66, 30, CREAM)
    ellipse(516, 886, 66, 30, CREAM)
    for x in (278, 300, 322, 494, 516, 538):
        line(x, 868, x, 888, 5, ORANGE_D)
    # body stripes
    for y in (560, 612, 664):
        arc(252, y, 46, 26, -0.6, 1.2, 13, ORANGE_D)
        arc(564, y, 46, 26, 1.9, 3.7, 13, ORANGE_D)
    # raised arms, surrender pose
    line(268, 600, 196, 452, 62, ORANGE)
    line(548, 600, 620, 452, 62, ORANGE)
    line(268, 600, 196, 452, 62, ORANGE)
    # paws with pink pads facing the viewer
    for px in (188, 628):
        ellipse(px, 428, 52, 58, ORANGE)
        ellipse(px, 440, 26, 24, PINK)
        for dx, dy in [(-32, -34), (-11, -44), (11, -44), (32, -34)]:
            ellipse(px + dx, 428 + dy, 11, 14, PINK)
    # head
    # ears
    polygon([(268, 300), (252, 128), (392, 210)], ORANGE)
    polygon([(548, 300), (564, 128), (424, 210)], ORANGE)
    polygon([(284, 272), (276, 170), (362, 222)], PINK)
    polygon([(532, 272), (540, 170), (454, 222)], PINK)
    ellipse(408, 382, 188, 172, ORANGE)
    # forehead stripes
    for dx in (-64, 0, 64):
        line(408 + dx, 222, 408 + dx, 282, 15, ORANGE_D)
    # cheek stripes
    for sx, ex in [(232, 292), (584, 524)]:
        line(sx, 420, ex, 436, 11, ORANGE_D)
        line(sx, 466, ex, 470, 11, ORANGE_D)
    # muzzle
    ellipse(408, 470, 104, 72, CREAM)
    # huge innocent eyes, pupils slid up and away from the mug
    for ex in (330, 486):
        ellipse(ex, 368, 56, 66, WHITE)
        ellipse(ex - 20, 338, 27, 34, DARK)
        ellipse(ex - 29, 324, 10, 13, WHITE)
        ellipse(ex - 12, 352, 5, 6, WHITE)
    # raised worried brows
    arc(330, 292, 52, 30, 3.5, 5.9, 11, ORANGE_D)
    arc(486, 292, 52, 30, 3.5, 5.9, 11, ORANGE_D)
    # nose + tiny flat mouth
    polygon([(388, 448), (428, 448), (408, 470)], PINK)
    line(408, 470, 408, 486, 6, DARK)
    arc(388, 484, 20, 14, 0.2, 2.6, 6, DARK)
    arc(428, 484, 20, 14, 0.5, 2.9, 6, DARK)
    # whiskers
    for sx, sy, ex, ey in [(300, 452, 168, 428), (302, 478, 176, 482),
                           (516, 452, 648, 428), (514, 478, 640, 482)]:
        line(sx, sy, ex, ey, 5, (170, 140, 120))
    # one guilty sweat drop
    polygon([(596, 236), (574, 292), (618, 292)], BLUE)
    ellipse(596, 296, 22, 20, BLUE)
    ellipse(588, 288, 6, 9, WHITE)


def downscale():
    out = bytearray(W * W * 3)
    for y in range(W):
        r0 = (2 * y) * S * 3
        r1 = (2 * y + 1) * S * 3
        o = y * W * 3
        for x in range(W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            j = o + 3 * x
            out[j] = (canvas[i0] + canvas[i0 + 3] + canvas[i1] + canvas[i1 + 3]) // 4
            out[j + 1] = (canvas[i0 + 1] + canvas[i0 + 4] + canvas[i1 + 1] + canvas[i1 + 4]) // 4
            out[j + 2] = (canvas[i0 + 2] + canvas[i0 + 5] + canvas[i1 + 2] + canvas[i1 + 5]) // 4
    return out


def write_png(path, rgb):
    raw = bytearray()
    stride = W * 3
    for y in range(W):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, W, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    scene()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    write_png(path, downscale())
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
