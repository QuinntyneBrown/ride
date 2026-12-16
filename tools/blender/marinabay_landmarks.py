"""Paired theatre roofs, crossing helices, lotus, garden skyway and wheel foundations."""

import math
from itertools import pairwise

from bondi import beam
from iten_landmarks import site
from marinabay_foreshore import frame
from worldkit import lin


def esplanade(k, lights, glass):
    at, h = frame(k, 3620, 3688, -59)
    gold = lin(0xFFCE73)
    glass.box(at(0, 0, -0.85), (85, 35, 7.05), h, lin(0x70637D))
    lights.box(at(0, 0, 5.8), (86, 36, 0.84), h, lin(0x423448))
    for z in (0.4, 3.4, 6.52):
        lights.box(at(0, -17.8, z), (86, 0.8, 0.23), h, gold)
    for u in range(-40, 41, 5):
        lights.box(at(u, -17.95, -0.16), (0.37, 0.67, 6.52), h, lin(0xC47B5A))
    for x, radius in ((-22, 19.1), (20.5, 22)):
        # Offset the sunshades between rows. Each facet leans over its
        # neighbour, with a warm slit visible from the lobby below.
        def shell(a, b, extra=0, radius=radius, x=x):
            r = radius * math.cos(b) + extra
            return at(
                x + r * math.cos(a),
                r * math.sin(a) * 0.84,
                6.62 + radius * 0.77 * math.sin(b),
            )

        count = 32
        for j in range(8):
            start = j * math.pi / 16
            end = (j + 1) * math.pi / 16
            for i in range(count):
                a = (i + 0.5 * j) * math.tau / count
                b = a + math.tau / count
                tip = shell((a + b) * 0.5, start + 0.185, 1.59)
                left = shell(a, start)
                right = shell(b, start)
                upper = shell((a + b) * 0.5, end)
                shade = lin((0xD4984F, 0xFBBC68, 0xCE8347, 0xEDB663)[(i + 2 * j) % 4])
                lights.face((left, right, tip), (lin(0x48213C), shade, lin(0xFFF2B9)))
                lights.face((tip, right, upper), (gold, lin(0xC48339), lin(0x142340)))
                lights.face((left, tip, upper), (lin(0x2A1936), lin(0x93572E), gold))
                n = shell(b + 0.5 * math.tau / count, end)
                lights.face(
                    (right, n, upper), (lin(0x743C35), lin(0x921F15), lin(0xFFDF85))
                )
    # Outdoor Theatre, separate from the twin indoor venues.
    at, h = frame(k, 3620, 3678, -17)
    for j in range(4):
        lights.box(at(0, 0, -0.41 + j * 0.31), (19 - j, 13 - j, 0.52), h, lin(0x6A5867))
        lights.box(
            at(0, -6.52 + j * 0.5, 0.012 + j * 0.31), (19 - j, 0.07, 0.066), h, gold
        )
    lights.box(at(0, 3, 1), (14, 1, 4.5), h, lin(0x201C39))
    for i in range(-10, 11):
        tint = lin((0xFC9854, 0xC588FF, 0x46D9FF)[i % 3])
        lights.box(
            at(i * 0.631, 2.33, 1.4),
            (0.35, 0.10, 1.98 + 0.76 * math.cos(i * 1.3)),
            h,
            tint,
        )
    for u in (-7, 7):
        beam(lights, at(u, 0, 1), at(u * 1.24, 0.4, 6.22), 0.45, 0.45, lin(0x858699))
        for v in (-1, 1):
            beam(
                lights,
                at(u * 1.24, 0.4, 6.22),
                at(u * 2.03, v * 5, 7.34),
                0.15,
                0.15,
                gold,
            )
    pearl = lin(0xFFF7E8)
    for j in range(22):

        def cover(n, rear):
            u = n - 11
            return at(u, 5 * rear, 6.38 + 5.8 * math.cos(u * 0.123) - rear * 1.17)

        a, b, c, d = cover(j, -1), cover(j + 1, -1), cover(j + 1, 1), cover(j, 1)
        lights.face((a, b, c, d), (pearl, pearl, lin(0x999ECE), lin(0xC8C4E2)))
        beam(lights, a, b, 0.38, 0.7, lin(0xECDBFB))
        if j % 2 == 0:
            beam(lights, a, c, 0.13, 0.16, gold)


def bridge(k, lights, level):
    def point(distance, spiral, extra=0):
        angle = math.tau * (distance - 5326) / 37 * spiral + (1 if spiral == 1 else 3.3)
        radius = 6.52 if spiral == 1 else 5.74
        return k.road.pos(
            distance,
            (radius + extra) * math.cos(angle),
            3.04 + (radius + extra) * math.sin(angle),
        )

    # Push the bottoms through the deck. The narrowest tube still clears
    # both four metre shoulders anywhere within reach of the bicycle.
    for spiral in (-1, 1):
        steel = lin(0x7589EC if spiral == 1 else 0x2660DA)
        thick = 0.313 if spiral == 1 else 0.248
        for n in range(160):
            d = 5326 + n * 0.725
            a = point(d, spiral)
            b = point(d + 0.725, spiral)
            beam(lights, a, b, thick, thick, steel)
            if n % 5 == 0 and a[2] > k.road.pos(d)[2] + 4.8:
                # Tie the steel overhead into the two longitudinal roof rails.
                side = (
                    2.5
                    if math.cos(
                        math.tau * (d - 5326) / 37 * spiral
                        + (1 if spiral == 1 else 3.3)
                    )
                    > 0
                    else -2.5
                )
                beam(
                    lights,
                    a,
                    k.road.pos(min(5442, d + 1.42), side, 7.3),
                    0.114,
                    0.125,
                    lin(0x7999ED),
                )
            beam(
                lights,
                point(d, spiral, -0.12),
                point(d + 0.725, spiral, -0.12),
                0.064,
                0.07,
                lin(0x40D8FF if spiral == 1 else 0xDB86FF),
            )
            if n % 2 == 0:
                # The two beams are laced with narrow diagonal braces.
                beam(
                    lights,
                    a,
                    point(d + 1.44, spiral, 0.39),
                    0.087,
                    0.089,
                    lin(0x64BDFF),
                )
                beam(
                    lights,
                    point(d, spiral, 0.39),
                    point(d + 1.44, spiral, 0.39),
                    0.107,
                    0.08,
                    lin(0x9088FF),
                )
    # Short radial ties, spanning only adjacent intersections on the outside.
    for n in range(73):
        d = 5326 + n * 1.56
        a = point(d, -1)
        b = point(d, 1)
        if math.dist(a, b) < 4:
            beam(lights, a, b, 0.137, 0.137, lin(0xBCC2E4))

    for d in range(5326, 5442, 4):
        for side in (-1, 1):

            def rail(t, y, z, d=d, side=side):
                return k.road.pos(d + t, side * y, z)

            lights.face(
                (
                    rail(0, 4.59, 0.075),
                    rail(4, 4.59, 0.075),
                    rail(4, 4.59, 0.39),
                    rail(0, 4.59, 0.39),
                ),
                (lin(0x10284A), lin(0x10284A), lin(0x434BC7), lin(0x434BC7)),
            )
            lights.box(
                rail(0, 4.57, 0.0),
                (0.17, 0.17, 1.25),
                k.s[k.road.index(d)]["h"],
                lin(0x546195),
            )
            for height, tone in ((0.20, 0x8C79EF), (0.55, 0x648BD7), (1.14, 0xA1CFF7)):
                beam(
                    lights,
                    rail(0, 4.57, height),
                    rail(4, 4.57, height),
                    0.105,
                    0.11,
                    lin(tone),
                )
            beam(
                lights, rail(0, 2.5, 7.3), rail(4, 2.5, 7.3), 0.14, 0.18, lin(0x5771CC)
            )
            beam(
                lights,
                rail(0, 4.57, 1.12),
                rail(4, 4.57, 0.21),
                0.039,
                0.045,
                lin(0x92B6E1),
            )
            if d % 12 == 10:
                for x in (0, 2):
                    beam(
                        lights,
                        rail(x, 4.57, 0.1),
                        rail(x + 0.14, 4.57, 0.1),
                        0.26,
                        0.2,
                        lin(0xFF668B if x else 0x59D9F9),
                    )
            a, b, c, e = (
                rail(0, 0, 7.85),
                rail(4, 0, 7.85),
                rail(4, 2.5, 7.3),
                rail(0, 2.5, 7.3),
            )
            if d % 12 != 6:
                lights.face(
                    (a, b, c, e),
                    (lin(0x6678B7), lin(0x4B5585), lin(0x7688D7), lin(0x43578F)),
                )
            beam(
                lights, rail(0, 2.5, 7.3), rail(4, 0, 7.85), 0.074, 0.08, lin(0x8BBBBF)
            )
    for d in (5344, 5378, 5418):
        at, _ = site(k, d, 11.2)
        low = level - at(0, 0)[2]
        bronze = lin(0x5C638E)
        lights.tube(
            at(0, 0, -0.8), 4.6, 5.3, 0.72, bronze, lin(0x587ED6), 22, lin(0x455C8B)
        )
        for x, y in ((0, -3.71), (-3.6, 1.2), (3.6, 1.2)):
            beam(lights, at(0, 0, low), at(x, y, -0.23), 0.55, 0.56, bronze)
        for j in range(19):

            def deck(n, z, at=at):
                a = -math.pi * 0.33 + n * math.tau / 24
                return at(5.12 * math.cos(a), 5.12 * math.sin(a), z)

            beam(lights, deck(j, -0.1), deck(j, 1.09), 0.08, 0.08, bronze)
            beam(lights, deck(j, 1.09), deck(j + 1, 1.09), 0.13, 0.12, lin(0x65DAFB))


def lotus(k, lights, glass, level):
    at, _ = site(k, 5474, 34)
    low = level - at(0, 0)[2]
    glass.tube(at(0, 0, low), 16, 14, 2.2 - low, lin(0xB7BAFE), lin(0x343461), 32)
    lights.tube(
        at(0, 0, 1.82),
        14.36,
        14.36,
        0.42,
        lin(0x34F5FF),
        lin(0x7D9DDC),
        32,
        lin(0x414F87),
    )
    for j in range(10):
        angle = j * math.tau / 10
        high = 15 + 5.5 * math.sin(angle + 0.24)

        def petal(t, v, side, angle=angle, high=high):
            r = 3 + 19 * t
            w = v * (1.08 + 3.7 * math.sin(t * math.pi * 0.82))
            up = 2.24 + high * t**1.58 + abs(v) ** 1.86 * 2.9 * t + side
            return at(
                r * math.cos(angle) - w * math.sin(angle),
                r * math.sin(angle) + w * math.cos(angle),
                up,
            )

        for n in range(8):
            a, b = n / 8, (n + 1) / 8
            for v in (-1, -0.5, 0, 0.5):
                tone = lin((0xB9CFFA, 0xE4EDFE, 0xFFF4D4, 0xCFD0FF)[int(v * 2 + 2)])
                lights.face(
                    (
                        petal(a, v, 0),
                        petal(b, v, 0),
                        petal(b, v + 0.5, 0),
                        petal(a, v + 0.5, 0),
                    ),
                    (tone,) * 4,
                )
                if n == 7:
                    lights.face(
                        (
                            petal(1, v, -0.8),
                            petal(1, v, 0),
                            petal(1, v + 0.5, 0),
                            petal(1, v + 0.5, -0.8),
                        ),
                        (lin(0x96BBF2),) * 4,
                    )
            beam(lights, petal(a, -1, 0), petal(b, -1, 0), 0.23, 0.22, lin(0x79CDF7))


def grove(k, terrain, lights, crowns):
    sites = (
        (7614, -64, 29),
        (7635, -36, 32),
        (7666, -74, 41),
        (7679, -34, 32),
        (7724, -52, 41),
        (7792, -28, 27),
    )
    for j, (d, offset, high) in enumerate(sites):
        at, _ = site(k, d, offset)
        tint = lin(0xFB95EF if j % 2 else 0x93E9FF)

        def reach(angle, radius, fraction, at=at, high=high):
            return at(
                high * radius * math.cos(angle),
                high * radius * math.sin(angle),
                high * fraction,
            )

        lights.tube(
            at(0, 0, -0.8), 15, 6.2, 2, lin(0x0D2747), lin(0x285B41), 14, lin(0x167458)
        )
        lights.tube(
            at(0, 0, 0.11),
            high * 0.113,
            high * 0.067,
            high * 0.691,
            lin(0x16685C),
            lin(0x741261),
            18,
        )
        lights.tube(
            at(0, 0, high * 0.675),
            high * 0.067,
            high * 0.162,
            high * 0.161,
            lin(0x3C2156),
            lin(0x7644AB),
            18,
            lin(0x5854E0),
        )
        lights.tube(
            at(0, 0, high * 0.803),
            high * 0.064,
            high * 0.075,
            high * 0.17,
            lin(0x3B4250),
            lin(0xDA70C9),
            12,
        )
        for n in range(16):
            angle = n * math.tau / 16
            beam(
                crowns,
                reach(angle, 0.15, 0.81),
                reach(angle + 0.09, 0.34, 0.96),
                0.159,
                0.153,
                lin(0xFFF4ED),
            )
            beam(
                lights,
                reach(angle, 0.15, 0.774),
                reach(angle + 0.27, 0.254, 0.934),
                0.13,
                0.124,
                tint,
            )
            # A rib grows up the front of a hanging garden. Change the leaf
            # margins independently on each side of the rib and leave narrow
            # gaps of dark moss visible between the brighter flowering vines.
            start = reach(angle, 0.121, 0.033)
            last = None
            for row in range(9):
                z = 0.033 + 0.074 * row
                r = 0.121 - 0.064 * z
                drift = 0.026 * math.sin(2 * row)
                mid = reach(angle + drift, r, z)
                if row:
                    beam(terrain, start, mid, 0.15, 0.175, lin(0x554C85))
                start = mid
                edge = reach(
                    angle + 0.37 + 0.055 * math.cos(5 * row + n), r + 0.003, z + 0.021
                )
                if last:
                    low = lin(k.rng.choice((0x19314C, 0x1C4549, 0x0C392F, 0x103F32)))
                    top = lin(k.rng.choice((0x27837B, 0x0F6F70, 0x459560, 0x426884)))
                    lights.face((last[0], last[1], edge, mid), (low, low, top, top))
                    for i in range(3):
                        a = angle + 0.14 + 0.117 * i
                        fraction = z - 0.01 - k.rng.random() * 0.054
                        colour = lin(
                            k.rng.choice(
                                (0xEF8FDB, 0x346F43, 0x4CA259, 0xC3396D, 0x8CAF37)
                            )
                        )
                        terrain.face(
                            (
                                reach(a - 0.056, r + 0.011, fraction),
                                reach(a + 0.056, r + 0.011, fraction),
                                reach(a, r + 0.016, fraction + 0.026),
                            ),
                            (low, colour, top),
                        )
                last = (mid, edge)
            # Back-light the edge of each living column.
            beam(
                crowns,
                reach(angle, 0.122, 0.04),
                reach(angle, 0.083, 0.671),
                0.059,
                0.069,
                lin(0xC8C4FA),
            )
            foot = reach(angle, 0.088, 0.48)
            elbow = reach(angle + 0.126, 0.146, 0.782)
            beam(crowns, foot, elbow, 0.21, 0.194, lin(0xFFECFF))
            for direction in (-1, 1):
                shoulder = reach(
                    angle + 0.19 * direction, 0.236, 0.89 + 0.028 * direction
                )
                beam(crowns, elbow, shoulder, 0.163, 0.17, lin(0xFFF3F8))
                for sign in (1, -1):
                    end = reach(
                        angle + 0.31 * direction + 0.094 * sign,
                        0.36 + 0.041 * sign,
                        0.982 + 0.027 * math.sin(2 * angle) + 0.027 * sign,
                    )
                    beam(lights, shoulder, end, 0.155, 0.15, tint)
                    long = reach(
                        angle + 0.245 * direction + 0.072 * sign,
                        0.313 + 0.04 * sign,
                        0.904 + 0.027 * direction,
                    )
                    beam(terrain, shoulder, long, 0.107, 0.12, lin(0x4B3869))
                    beam(crowns, long, end, 0.083, 0.08, lin(0x809BDF))
                    lights.tube(end, 0.115, 0.109, 0.18, lin(0xAB9BD1), tint, 4, tint)
            for r, z in ((0.16, 0.812), (0.25, 0.913), (0.32, 0.962)):
                beam(
                    crowns,
                    reach(angle, r, z),
                    reach(angle + math.tau / 16, r, z),
                    0.122,
                    0.112,
                    lin(0xFFD9FD),
                )
        lights.tube(
            at(0, 0, high * 0.966),
            high * 0.075,
            high * 0.093,
            high * 0.033,
            lin(0xAB4DA0),
            tint,
            20,
            tint,
        )

    # A warm, continuous curved walkway tied back to the planted trunks.
    for a, b in pairwise(sites[:4]):
        start, offset, tree = a
        end, target, next_tree = b

        def path(t, v, z, start=start, end=end, offset=offset, target=target):
            arc = math.sin(t * math.pi)
            return k.road.pos(
                start + t * (end - start),
                offset + t * (target - offset) + arc * 14 + v,
                16.4 + arc * 0.88 + z,
            )

        for j in range(14):
            low, high = j / 14, (j + 1) / 14
            beam(lights, path(low, 0, 0), path(high, 0, 0), 2.26, 0.6, lin(0xB67628))
            for side in (-0.94, 0.94):
                beam(
                    lights,
                    path(low, side, 0),
                    path(low, side, 1.4),
                    0.08,
                    0.08,
                    lin(0xE59643),
                )
                for z in (0.19, 1.3):
                    beam(
                        lights,
                        path(low, side, z),
                        path(high, side, z),
                        0.19,
                        0.14,
                        lin(0xFFD762),
                    )
                if j in (3, 5, 7, 9, 11):
                    peak = (
                        k.road.pos(start, offset, tree * 0.84)
                        if j < 7
                        else k.road.pos(end, target, next_tree * 0.84)
                    )
                    beam(
                        lights, path(low, side, 1.28), peak, 0.063, 0.064, lin(0xFAB69A)
                    )


def flyer(k, lights, glass):
    at, h = frame(k, 10120, 10254, -87)
    white = lin(0xF6E7F8)
    ice = lin(0x88B6FB)
    glass.box(at(0, 0, -2.4), (101, 38, 5.83), h, ice)
    for z in (1.04, 2.84, 3.42):
        lights.box(
            at(0, 0, z), (101.16, 38.16, 0.44), h, lin(0xD69A5D if z < 2 else 0x98CBEF)
        )
    # A low wing carries the fan of blue lights across the garden.
    hall, _ = site(k, 10260, -174)
    glass.tube(hall(0, 0, -1), 24, 21, 9, ice, white, 24)
    lights.tube(hall(0, 0, 8), 22, 22, 1.1, ice, white, 24, white)
    # Forecourt steps and a line of bright columns beneath the deck.
    for i in range(4):
        lights.box(
            at(0, -21 + i * 0.75, -1.42),
            (90 - i, 2.25, 1.51 + i * 0.27),
            h,
            lin(0x6C6172),
        )
        lights.box(
            at(0, -22.2 + i * 0.75, 0.063 + i * 0.27),
            (90 - i, 0.27, 0.14),
            h,
            lin(0xFFC560),
        )
    for u in range(-48, 49, 4):
        lights.box(at(u, -19.16, 0.37), (0.76, 1.1, 3.1), h, lin(0x6D81CA))
    for u in (-42.8, 42.8):
        lights.box(at(u, 0, -2.1), (13, 22, 10), h, lin(0x2D3654))
        lights.box(at(u, 0, 7.9), (13.1, 22.1, 0.94), h, lin(0x98F5FF))
    # Bases straddle the rim. The axle stays fixed while the cabins orbit.
    for side in (-1, 1):
        for u in (-20, 20):
            foot = at(u, 14 * side, 4.35)
            lights.box(at(u, 14 * side, 3.4), (5.82, 5.82, 1.67), h, lin(0x8D93C4))
            beam(lights, foot, at(0, 3.14 * side, 45), 1.62, 1.56, white)
            beam(lights, foot, at(0, 3.14 * side, 44), 0.45, 2.02, ice)
            beam(lights, foot, at(0, 8 * side, 22), 0.48, 0.48, ice)
    beam(lights, at(0, -5.78, 45), at(0, 5.78, 45), 2.43, 2.43, white)
