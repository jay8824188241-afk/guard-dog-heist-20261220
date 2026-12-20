#!/usr/bin/env python3
"""Wordless sight gag: a proud guard dog pours the cookie jar into a
raccoon's sack on the kitchen counter. Pure-stdlib deterministic PNG."""
import math
import os
import struct
import sys
import zlib

W = H = 1024
INK = (58, 40, 32)


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def set(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x0, y0, x1, y1, c):
        x0, y0 = max(0, int(x0)), max(0, int(y0))
        x1, y1 = min(W, int(x1)), min(H, int(y1))
        row = bytes(c) * max(0, x1 - x0)
        for y in range(y0, y1):
            i = (y * W + x0) * 3
            self.px[i:i + len(row)] = row

    def ellipse(self, cx, cy, rx, ry, c, rot=0.0):
        ca, sa = math.cos(rot), math.sin(rot)
        ext = int(math.hypot(rx, ry)) + 2
        for y in range(int(cy - ext), int(cy + ext) + 1):
            for x in range(int(cx - ext), int(cx + ext) + 1):
                dx, dy = x - cx, y - cy
                u = (dx * ca + dy * sa) / rx
                v = (-dx * sa + dy * ca) / ry
                if u * u + v * v <= 1.0:
                    self.set(x, y, c)

    def ring(self, cx, cy, rx, ry, c, thick=7, a0=0.0, a1=math.tau):
        steps = 220
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            self.ellipse(cx + rx * math.cos(a), cy + ry * math.sin(a),
                         thick, thick, c)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
                if (y1 <= y < y2) or (y2 <= y < y1):
                    nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for a, b in zip(nodes[::2], nodes[1::2]):
                self.rect(a, y, b + 1, y + 1, c)

    def line(self, x1, y1, x2, y2, c, thick=8):
        n = max(2, int(math.hypot(x2 - x1, y2 - y1)))
        for i in range(n + 1):
            t = i / n
            self.ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t,
                         thick / 2, thick / 2, c)

    def blob(self, cx, cy, rx, ry, c, rot=0.0, outline=7):
        self.ellipse(cx, cy, rx + outline, ry + outline, INK, rot)
        self.ellipse(cx, cy, rx, ry, c, rot)


def cookie(cv, cx, cy, r, rot=0.0):
    cv.blob(cx, cy, r, r * 0.92, (222, 164, 92), rot, 5)
    for dx, dy in [(-0.4, -0.3), (0.25, -0.45), (0.45, 0.2),
                   (-0.15, 0.35), (0.05, 0.0)]:
        ca, sa = math.cos(rot), math.sin(rot)
        cv.ellipse(cx + (dx * ca - dy * sa) * r,
                   cy + (dx * sa + dy * ca) * r, r * 0.16, r * 0.16,
                   (96, 54, 34))


def star(cv, cx, cy, r, c):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    cv.poly(pts, c)


def draw(cv):
    # --- kitchen: warm wall, night window, floor ---
    cv.rect(0, 0, W, 790, (250, 231, 190))
    for x in range(0, W, 128):                      # faint wall tiles
        cv.rect(x, 0, x + 3, 790, (242, 216, 168))
    for y in range(0, 790, 128):
        cv.rect(0, y, W, y + 3, (242, 216, 168))
    cv.rect(0, 790, W, H, (196, 138, 92))
    for x in range(-200, W, 170):
        cv.line(x, H, x + 130, 790, (172, 114, 74), 5)
    cv.rect(0, 782, W, 796, (150, 98, 64))
    # window with moon (top-left): it is the middle of the night
    cv.rect(56, 52, 300, 316, INK)
    cv.rect(68, 64, 288, 304, (38, 52, 96))
    cv.ellipse(228, 128, 40, 40, (252, 238, 180))
    cv.ellipse(248, 116, 34, 34, (38, 52, 96))
    for sx, sy in [(104, 104), (150, 180), (96, 244), (196, 258), (262, 210)]:
        star(cv, sx, sy, 11, (255, 246, 200))
    cv.rect(172, 64, 184, 304, INK)
    cv.rect(68, 176, 288, 188, INK)

    # --- counter (right) with cabinets ---
    cv.rect(540, 560, W, 1024, (64, 128, 128))
    cv.rect(516, 528, W, 566, INK)
    cv.rect(524, 536, W, 560, (246, 214, 170))
    for x in (600, 770, 920):                       # cabinet doors
        cv.rect(x - 66, 610, x + 66, 920, (52, 110, 112))
        cv.rect(x - 54, 622, x + 54, 908, (72, 140, 140))
        cv.ellipse(x, 650, 26, 9, (240, 200, 110))
    # the jar lid, tossed aside on the counter: no going back now
    cv.blob(492, 936, 42, 15, (44, 62, 118), 0, 5)
    cv.ellipse(492, 930, 29, 8, (84, 108, 168))

    # --- the dog's wagging tail + motion arcs ---
    cv.line(196, 760, 92, 640, INK, 58)
    cv.line(196, 760, 92, 640, (238, 178, 96), 42)
    cv.ellipse(88, 632, 30, 30, (255, 240, 214))
    for r in (86, 128):
        cv.ring(150, 700, r, r * 0.8, (210, 150, 90), 6,
                math.pi * 0.72, math.pi * 1.28)

    # --- guard dog: big, golden, standing proudly on hind legs ---
    cv.blob(330, 700, 168, 205, (242, 186, 104))              # body
    cv.blob(330, 740, 104, 140, (255, 240, 214))              # belly
    for fx in (238, 428):                                     # hind feet
        cv.blob(fx, 918, 74, 34, (242, 186, 104))
        for tx in (-34, 0, 34):
            cv.line(fx + tx, 900, fx + tx, 928, INK, 6)
    # guard cap, tilted with pride; star badge on chest (no lettering)
    cv.blob(330, 742, 34, 34, (250, 206, 84))
    star(cv, 330, 742, 24, (196, 132, 40))
    # floppy ears behind the head
    cv.blob(196, 420, 56, 128, (160, 98, 56), 0.28)
    cv.blob(472, 420, 56, 128, (160, 98, 56), -0.28)
    cv.blob(334, 398, 168, 152, (246, 196, 116))              # head
    cv.blob(334, 478, 104, 74, (255, 244, 222))               # muzzle
    cv.blob(334, 442, 40, 28, (70, 44, 40))                   # nose
    cv.ellipse(320, 432, 13, 8, (255, 255, 255))
    # huge dopey grin, tongue lolling out
    cv.ring(334, 470, 78, 58, INK, 9, math.pi * 0.08, math.pi * 0.92)
    cv.blob(382, 548, 34, 52, (244, 120, 140), -0.25)
    cv.line(382, 512, 390, 584, (214, 86, 110), 6)
    # blissfully closed eyes + raised brows + rosy cheeks
    cv.ring(258, 396, 34, 26, INK, 9, math.pi * 1.05, math.pi * 1.95)
    cv.ring(412, 396, 34, 26, INK, 9, math.pi * 1.05, math.pi * 1.95)
    cv.ring(258, 352, 38, 20, (160, 98, 56), 8, math.pi * 1.1, math.pi * 1.9)
    cv.ring(412, 352, 38, 20, (160, 98, 56), 8, math.pi * 1.1, math.pi * 1.9)
    cv.ellipse(222, 478, 34, 20, (248, 160, 140))
    cv.ellipse(448, 478, 34, 20, (248, 160, 140))
    # navy guard cap with gold badge, perched askew
    cv.ellipse(330, 272, 150, 78, INK, -0.10)
    cv.ellipse(330, 264, 142, 70, (44, 62, 118), -0.10)
    cv.ellipse(452, 318, 92, 24, INK, 0.16)                   # brim
    cv.ellipse(452, 312, 86, 19, (32, 46, 92), 0.16)
    cv.blob(330, 238, 26, 26, (250, 206, 84))
    star(cv, 330, 238, 18, (196, 132, 40))

    # --- front paws hoist the cookie jar, tipped toward the sack ---
    cv.line(448, 656, 580, 512, INK, 76)
    cv.line(448, 656, 580, 512, (242, 186, 104), 58)
    cv.line(452, 742, 598, 538, INK, 72)
    cv.line(452, 742, 598, 538, (242, 186, 104), 54)
    # glass jar: a long slab rotated mouth-up-right, cookies sliding out
    ang = -0.62
    ca, sa = math.cos(ang), math.sin(ang)
    jx, jy, hl, hw = 648, 446, 104, 66

    def jar_pt(u, v):
        return (jx + u * ca - v * sa, jy + u * sa + v * ca)

    for grow, col in [(9, INK), (0, (206, 234, 244))]:
        cv.poly([jar_pt(-hl - grow, -hw - grow), jar_pt(hl + grow, -hw - grow),
                 jar_pt(hl + grow, hw + grow), jar_pt(-hl - grow, hw + grow)],
                col)
    for u, v in [(-64, -26), (-58, 28), (-6, -34), (2, 30), (52, -8)]:
        px_, py_ = jar_pt(u, v)
        cookie(cv, px_, py_, 27, u * 0.02)
    mx, my = jar_pt(hl, 0)                                    # open mouth
    cv.ellipse(mx, my, 30, hw + 4, INK, ang)
    cv.ellipse(mx, my, 21, hw - 6, (140, 188, 208), ang)
    cv.blob(578, 510, 42, 36, (246, 196, 116))                # paws gripping
    cv.blob(600, 540, 40, 34, (246, 196, 116))
    for tx in (-16, 4, 24):
        cv.line(578 + tx, 488, 578 + tx, 512, INK, 6)
    # cookies tumbling out in an arc, down into the open sack
    for cx, cy, r, rot in [(762, 344, 25, 0.4), (788, 384, 23, 1.1),
                           (798, 424, 21, 2.0)]:
        cookie(cv, cx, cy, r, rot)

    # --- raccoon on the counter, holding the sack open, cheeks stuffed ---
    # striped tail curling up behind, fat and tapered
    for i in range(7):
        t = i / 6
        tx = 976 - 40 * math.sin(t * 2.0)
        ty = 516 - t * 196
        rr = 40 - 14 * t
        cv.ellipse(tx, ty, rr, rr, INK)
        cv.ellipse(tx, ty, rr - 7, rr - 7,
                   (152, 154, 162) if i % 2 == 0 else (82, 84, 94))
    # bulging loot sack, mouth held wide
    cv.blob(800, 482, 64, 56, (182, 138, 88))
    cv.ellipse(800, 434, 58, 20, INK)
    cv.ellipse(800, 434, 48, 13, (120, 86, 52))
    cookie(cv, 772, 430, 22, 0.3)
    cookie(cv, 828, 428, 20, 1.2)
    cv.line(758, 470, 742, 520, (150, 108, 66), 8)            # sack seams
    cv.line(844, 468, 858, 518, (150, 108, 66), 8)
    # body + head, shifted right so the heist reads left-to-right
    rx = 902
    cv.blob(rx, 456, 58, 70, (156, 158, 168))
    cv.blob(rx, 482, 37, 46, (226, 228, 234))
    for ex, sgn in [(rx - 42, -1), (rx + 42, 1)]:             # ears
        cv.poly([(ex, 304), (ex + 42 * sgn, 264), (ex + 38 * sgn, 332)], INK)
        cv.poly([(ex + 6 * sgn, 306), (ex + 34 * sgn, 280),
                 (ex + 30 * sgn, 324)], (226, 228, 234))
    cv.blob(rx, 358, 74, 65, (168, 170, 180))
    cv.ellipse(rx, 350, 70, 32, (52, 52, 62))                 # bandit mask
    cv.blob(rx, 406, 44, 32, (240, 242, 246))                 # muzzle
    cv.blob(rx, 390, 16, 11, (52, 44, 48))                    # nose
    cv.ring(rx, 400, 28, 20, INK, 7, math.pi * 0.1, math.pi * 0.9)
    # smug half-lidded eyes glancing back at the loot, stuffed cheeks
    for ex in (rx - 34, rx + 34):
        cv.ellipse(ex, 350, 16, 14, (255, 255, 255))
        cv.ellipse(ex - 6, 352, 8, 9, (30, 28, 34))
        cv.rect(ex - 17, 332, ex + 17, 343, (52, 52, 62))
    cv.blob(rx - 62, 404, 28, 24, (196, 198, 206))
    cv.blob(rx + 62, 404, 28, 24, (196, 198, 206))
    # near paw grips the sack rim; far paw stuffs a cookie toward its cheek
    cv.line(rx - 48, 462, 850, 440, INK, 40)
    cv.line(rx - 48, 462, 850, 440, (156, 158, 168), 28)
    cv.blob(848, 438, 20, 17, (84, 86, 96))
    cv.line(rx + 50, 470, rx + 66, 424, INK, 38)
    cv.line(rx + 50, 470, rx + 66, 424, (156, 158, 168), 26)
    cookie(cv, rx + 70, 412, 26, 0.7)
    for fx in (rx - 34, rx + 36):                             # feet on counter
        cv.blob(fx, 528, 29, 15, (84, 86, 96))
    # crumbs across the counter
    for cx, cy in [(660, 526), (726, 532), (920, 534), (972, 526)]:
        cv.ellipse(cx, cy, 7, 5, (196, 138, 78))


def png_bytes(cv):
    raw = b"".join(b"\x00" + bytes(cv.px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main(argv):
    dest = argv[1] if len(argv) > 1 else "/output/entry.png"
    cv = Canvas()
    draw(cv)
    data = png_bytes(cv)
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    assert len(data) <= 1024 * 1024, len(data)
    folder = os.path.dirname(os.path.abspath(dest))
    os.makedirs(folder, exist_ok=True)
    with open(dest, "wb") as fh:
        fh.write(data)
    print(f"wrote {dest}: {W}x{H}, {len(data)} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
