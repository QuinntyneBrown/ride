"""Oudegracht terraces, the linden avenue and the Bakkerbrug dusk view."""
from math import cos, sin, pi

from utrecht_landmarks import Site, BRICK, STONE, IVORY, IRON, SLATE, GOLD, WOOD, RED, LAMP
from worldkit import lin


def bridge(k, art, racks, distance, twin=False):
    s = Site(k, art, distance)
    brick = lin(0x853B2A)
    bays = [(11, 17.96), (18.48, 25.02)] if twin else [(10.8, 25.2)]
    for left, right in bays:
        def arch(i, x, rise=0):
            a = pi * i / 18
            return x, (left + right) / 2 - cos(a) * (right - left) / 2, -3.44 + 2.96 * sin(a) + rise
        for i in range(18):
            for x in (-2.35, 2.35):
                a, b = arch(i, x), arch(i + 1, x)
                s.face(brick if i % 3 else BRICK, a, b, (x, b[1], .16), (x, a[1], .16))
                x *= 1.02
                rim = lin(0x2D86FF) if twin else (STONE if i % 3 == 0 else lin(0xC87F57))
                s.face(rim, arch(i, x), arch(i + 1, x), arch(i + 1, x, .25), arch(i, x, .25))
            shade = lin(0x125BFF) if twin else SLATE
            s.face(shade, arch(i, -2.36), arch(i + 1, -2.36), arch(i + 1, 2.36), arch(i, 2.36))
    s.box(0, 18, .12, 4.92, 25.3, .22, STONE)
    if twin:
        s.box(0, 18.22, -3.61, 4.82, .54, 3.83, brick)
    for y in (8.14, 27.86):
        s.box(0, y, -3.45, 4.69, 5.76, 3.65, brick)
    for x in (-2.26, 2.26):
        for i in range(11):
            y = 5.6 + 2.5 * i
            s.box(x, y, .33, .12, .12, 1.07, IRON)
            if i < 10:
                s.bar((x, y, .51), (x, y + 2.5, 1.29), .069, IRON)
                s.bar((x, y, 1.29), (x, y + 2.5, .51), .069, IRON)
        for z in (.48, 1.32):
            s.bar((x, 5.6, z), (x, 30.6, z), .096, IRON)
        for y in (10.96, 25.05):
            s.tube(x * 1.5, y, -3.5, .15, .14, 1.58, WOOD)
            s.tube(x * 1.5, y, -1.92, .145, .11, .21, IVORY)
    for y in (10, 13.5, 21.4, 24.85):
        s.bikes(racks, -1.97, y, .34, 3, True)


def terrace(s, x, y, tint):
    """Square café sunshades and low furniture on the wharf below the iron railing."""
    s.tube(x, y, -2.94, .056, .052, 2.85, IRON, 6)
    for sign in (-1, 1):
        for swap in (False, True):
            def point(dx, top):
                a, b = (dx, sign * 1.76) if swap else (sign * 1.76, dx)
                return x + a, y + b, top
            s.face(tint, (x, y, -.04), point(-1.76, -.69), point(1.76, -.69))
            s.face(tint, point(-1.76, -.69), point(1.76, -.69), point(1.76, -.9), point(-1.76, -.9))
        sx = x + sign * .94
        s.box(sx, y, -2.96, .14, .14, .77, IRON)
        s.box(sx, y, -2.19, 1, 1.22, .096, IVORY)
        for dy in (-.98, .98):
            s.box(sx, y + dy, -2.98, .55, .53, .52, WOOD)
            s.box(sx, y + dy * 1.24, -2.46, .55, .07, .43, IRON)
        s.tube(sx, y - .12, -2.08, .11, .089, .24, LAMP, 6)


def lamp(s, x, y):
    s.box(x, y, -.18, .54, .53, .4, STONE)
    s.tube(x, y, .2, .18, .105, .97, IRON)
    s.tube(x, y, 1.17, .085, .055, 2.37, IRON)
    s.tube(x, y, 3.54, .11, .32, .29, SLATE)
    s.tube(x, y, 3.83, .23, .35, .66, LAMP)
    s.tube(x, y, 4.49, .43, .07, .22, IRON)
    s.tube(x, y, 4.71, .07, .03, .27, IRON)


def basket(s, x, y):
    s.box(x, y, .55, 1.62, .46, .33, SLATE)
    for i in range(7):
        u = x - .72 + .24 * i
        s.tube(u, y, .76, .26, .29, .24 + .19 * sin(3 * i), lin(0x467527), 5)
        s.tube(u, y - .15 * cos(2 * i), .89 + .09 * cos(i), .21, .135, .21,
               IVORY if i % 4 == 0 else RED, 5)


def stairs(s, x):
    for i in range(15):
        s.box(x + .39 * i, 27.99, -2.98, .41, 1.82, .2 * (i + 1), STONE)
    for y in (27.1, 28.88):
        for i in range(0, 15, 2):
            s.box(x + .39 * i, y, -2.81 + .2 * i, .052, .05, .91, IVORY)
        s.bar((x, y, -1.91), (x + 5.65, y, .98), .094, IVORY)
    s.box(x + 5.99, 28.99, -.23, .79, 2.12, .24, IVORY)


def shade_trees(s, trees, x, y, size, variant):
    width = size * .5
    # Crossed cut-outs. The side plane keeps the canopy intact as the rider turns.
    for dx, dy in ((width, 0), (0, width)):
        s.image(trees, [(x - dx, y - dy, -.11), (x + dx, y + dy, -.11),
                        (x + dx, y + dy, size), (x - dx, y - dy, size)], variant, 4)


def shops(k, art, start, end):
    """Servetstraat and the canal cafés have projecting canopies, cornices and signs."""
    tints = (RED, lin(0x166855), GOLD, IVORY, lin(0x7F2328), lin(0xD78020))
    for i, d in enumerate(range(start, end, 8)):
        # The chase camera swings over the pavement at each water view.
        # Leave a pair of uncovered shopfronts behind the rider.
        if any(anchor - 16 <= d <= anchor + 1 for anchor in (140, 16780, 22320)):
            continue
        s = Site(k, art, d)
        tint = tints[(i * 5 + i // 5) % len(tints)]
        s.face(tint, (-3.64, -8.4, 3.86), (3.64, -8.4, 3.86),
               (3.64, -6.15, 2.99), (-3.64, -6.15, 2.99))
        s.box(0, -6.14, 2.71, 7.3, .09, .31, tint)
        s.box(0, -6.1, 2.78, 7.26, .045, .054, IVORY)
        s.box(0, -8.47, 4.08, 7.96, .31, .22, IVORY)
        s.box(-3.74, -8.2, 0, .35, .32, 4.21, STONE)
        if not i % 3:
            s.box(2.87, -7.31, 5.47, .11, 2.3, .11, IRON)
            s.disk(2.87, -6.68, 4.83, .65, GOLD)
            s.disk(2.82, -6.68, 4.83, .54, IRON)
            # Ivory cup and handle on the projecting café sign.
            s.box(2.78, -6.67, 4.73, .05, .44, .23, IVORY)
            s.box(2.77, -6.67, 4.62, .05, .62, .065, IVORY)
            s.disk(2.74, -6.89, 4.85, .116, IVORY, 8)
            s.disk(2.72, -6.92, 4.85, .059, IRON, 8)


def oudaen(k, art):
    """High, dark, three-bay merchant house with square stairs above the finish wharf."""
    s = Site(k, art, 22360)
    s.box(0, 36.91, -.11, 16.12, 10, 19.9, BRICK)
    for z in (0, 4.8, 9.55, 14.36, 18.96):
        s.box(0, 31.78, z, 16.6, .41, .29, STONE)
        for x in (-4, 0, 4):
            if z > 18:
                s.box(x, 32, z + .4, 1.35, .91, 1.12, BRICK)
                continue
            s.box(x, 31.7, z + .98, 2.05, .21, 3.04, IVORY)
            s.box(x, 31.61, z + 1.14, 1.76, .15, 2.76, SLATE)
            s.box(x, 31.47, z + 1.14, .122, .12, 2.76, IVORY)
            s.box(x, 31.46, z + 2.58, 1.76, .11, .12, IVORY)
    # The west elevation is visible before the front comes into view.
    for z in (0, 4.8, 9.55, 14.36):
        s.box(-8.17, 36.91, z, .39, 10.22, .29, STONE)
        for y in (34.62, 37.33, 40.04):
            s.box(-8.17, y, z + 1.37, .31, 1.38, 2.42, IVORY)
            s.box(-8.37, y, z + 1.53, .22, 1.1, 2.1, SLATE)
            s.box(-8.5, y, z + 1.53, .04, .11, 2.1, IVORY)
            s.box(-8.53, y, z + 2.68, .04, 1.13, .1, IVORY)
    for x, width, z in ((-7, 3.72, 21.72), (7.19, 2.09, 20.54)):
        s.box(x, 31.73, 0, width, width, z, lin(0x75392F))
        for level in range(3, 20, 4):
            s.box(x, 31.71 - width / 2, level, .5, .13, 1.49, IRON)
        s.box(x, 31.73, z, width + .24, width + .24, .4, IVORY)
        for sign in (-1, 1):
            for a, b in ((sign, 0), (0, sign)):
                def corner(n):
                    return x + width * (a + n * b) / 2, 31.73 + width * (b + n * a) / 2, z + .4
                s.face(SLATE, corner(-1), corner(1), (x, 31.73, z + width * 1.61))


def wharves(k, art, racks, trees):
    for start, end in ((96, 264), (4112, 4480), (4516, 4636), (16720, 16888), (22264, 22424)):
        shops(k, art, start + 4, end)
    bridge(k, art, racks, 188)
    bridge(k, art, racks, 16808)
    bridge(k, art, racks, 22344, True)
    oudaen(k, art)
    for anchor in (140, 16780, 22320):
        s = Site(k, art, anchor)
        for x in (-24, -5, 11, 35, 52, 71):
            lamp(s, x, 5.44)
            basket(s, x - 1.68, 5.71)
            s.bikes(racks, x + 2.24, 5.25, -.09)
        for x in (-17, 9, 22, 57):
            lamp(s, x, -4.34)
            s.bikes(racks, x + 3.51, -5.35, -.085, 3.6, True)
        trees_x = range(-14, 81, 7) if anchor == 16780 else (-14, 2, 21, 38, 57, 70)
        for i, x in enumerate(trees_x):
            if anchor != 22320 or x < 14 or x > 51:
                shade_trees(s, trees, x, 31.27, 13.7 + .59 * (i % 4), (i + 1) % 4)
            if x < -7 or x > 17 and (anchor != 16780 or x != 28) and (anchor != 22320 or x != 21):
                shade_trees(s, trees, x, 4.73, 12.9 + i % 3, i % 4)
        stairs(s, -6 if anchor == 22320 else 1)
        if anchor != 16780:
            for j, x in enumerate((6, 10, 14, 18, 34, 38, 42)):
                terrace(s, x, 27.06, RED if j % 3 < 2 else IVORY)
            for x in (16, 20):
                terrace(s, x, 8.48, RED)
        if anchor == 22320:
            for i in range(37):
                x = i * .56
                z = 1.79 - .58 * abs(sin(pi * i / 12))
                if not i % 12:
                    s.box(x, 29.9, -.08, .1, .1, 1.94, IRON)
                if i:
                    s.bar(prev, (x, 29.9, z), .04, IRON)
                s.tube(x, 29.9, z - .16, .14, .12, .23, LAMP, 6)
                prev = (x, 29.9, z)
