"""Roadside timber, reflector panels and farm buildings for the South Coast."""

import math
import random

from iceland import at, bearing, height, soil, width
from worldkit import lin


def house(art, d, off, size, roof, turn=0, church=False):
    angle = bearing(d) + turn
    x, y, z = at(d, off, soil(d, off))
    cs, sn = math.cos(angle), math.sin(angle)

    def p(u, v, h):
        return (
            x + size * (u * cs - v * sn),
            y + size * (u * sn + v * cs),
            z + h * size,
        )

    def place(u, v, h, a, b, c, tone):
        art.box(p(u, v, h), (a * size, b * size, c * size), angle, lin(tone))

    chalk = 0xFFFFF5
    glass = 0x35515E
    place(0, 0, -1.8, 10.4, 6, 5.56, chalk)
    place(0, 0, -1.82, 10.5, 6.1, 2.13, 0x90877D)
    art.roof(p(0, 0, 3.75), 10.62 * size, 6.5 * size, 2.22 * size, angle, lin(roof))
    for side in (-1, 1):
        for u in (-3.45, -1.13, 1.13, 3.45):
            place(u, side * 3.013, 1.12, 1.39, 0.08, 1.84, 0xF9F7E9)
            place(u, side * 3.061, 1.23, 1.18, 0.074, 1.59, glass)
            place(u, side * 3.102, 2.25, 1.18, 0.03, 0.079, chalk)
            place(u, side * 3.106, 1.27, 0.072, 0.03, 1.5, chalk)
        for v in (-1.93, 1.93):
            place(side * 5.201, v, 1.15, 0.125, 0.97, 1.47, glass)
        place(side * 5.21, 0, 0.01, 0.13, 1.34, 2.45, 0x743F32)
    if church:
        place(-5.7, 0, -1.95, 3.2, 3.68, 9.5, chalk)
        for side in (-1, 1):
            place(-5.7, side * 1.865, 5.58, 1.24, 0.11, 1.32, glass)
            place(-5.7, side * 1.88, 6.05, 1.35, 0.11, 0.087, chalk)
        place(-7.328, 0, 5.58, 0.067, 1.21, 1.32, glass)
        place(-7.34, 0, 0.04, 0.11, 1.75, 2.38, 0x82402C)
        for i in range(4):
            verts = [(-7.63, -2), (-3.77, -2), (-3.77, 2), (-7.63, 2)]
            art.face(
                (p(*verts[i], 7.51), p(*verts[(i + 1) % 4], 7.51), p(-5.7, 0, 13.63)),
                (lin(roof),) * 3,
            )
        place(-5.7, 0, 13, 0.14, 0.14, 1.87, 0xE3D3AB)
        place(-5.7, 0, 14.15, 0.14, 0.94, 0.14, 0xE3D3AB)
    else:
        place(3.16, 0.94, 4.6, 0.86, 0.86, 1.66, 0xAAA191)
        place(3.16, 0.94, 6.24, 1.04, 0.98, 0.19, 0x684B3D)


def fences(art):
    for start, end, side in (
        (21, 177, 1),
        (559, 685, -1),
        (1842, 1963, 1),
        (9930, 10140, -1),
        (10242, 10359, -1),
        (10932, 11049, -1),
    ):
        last = None
        for d in range(start, end, 5):
            off = side * (5.93 + 0.25 * math.cos(d / 44))
            z = soil(d, off)
            art.box(at(d, off, z - 0.07), (0.1, 0.115, 1.11), bearing(d), lin(0x75573E))
            for h in (0.46, 0.89):
                if last:
                    upper = at(d, off, z + h)
                    lower = at(d, off, z + h - 0.024)
                    station, x, y = last
                    art.face(
                        (
                            at(station, x, y + h),
                            upper,
                            lower,
                            at(station, x, y + h - 0.024),
                        ),
                        (lin(0x847E71),) * 4,
                    )
            last = (d, off, z)


def bridge(art):
    steel, light = lin(0x4B626B), lin(0xB6C7C4)
    # A continuous deck under the tarmac closes the expansion joints where
    # separately quantized mesh sections meet over open water.
    for d in range(8449, 8620, 3):
        art.box(
            at(d, 0, height(d) - 0.46),
            (3.23, 2 * width(d) + 0.35, 0.39),
            bearing(d),
            lin(0x414242),
        )
    for side in (-1, 1):
        # The longer rails sweep in with the narrowing shoulder before the deck.
        for d in range(8448, 8621, 4):
            z = height(d)
            off = side * (width(d) + 0.35)
            art.box(at(d, off, z - 0.09), (0.156, 0.21, 1.28), bearing(d), steel)
            art.box(at(d, off, z + 1.16), (0.19, 0.225, 0.093), bearing(d), light)
            if d % 12 == 0:
                art.box(
                    at(d, off, z + 0.81), (0.18, 0.22, 0.16), bearing(d), lin(0xE6C75E)
                )
            if d == 8620:
                continue
            for h, w, tall, tone in (
                (0.32, 0.125, 0.15, steel),
                (0.71, 0.115, 0.079, light),
                (1.11, 0.175, 0.128, light),
                (-0.87, 0.58, 0.84, steel),
                (-0.07, 0.32, 0.17, light),
            ):
                edge = []
                for u in (d, d + 4):
                    a = side * (width(u) + 0.35)
                    edge.append(
                        [
                            at(u, a + y * w, height(u) + h + v * tall)
                            for y, v in ((-0.5, 0), (0.5, 0), (0.5, 1), (-0.5, 1))
                        ]
                    )
                for i in range(4):
                    j = (i + 1) % 4
                    art.face(
                        (edge[0][i], edge[0][j], edge[1][j], edge[1][i]), (tone,) * 4
                    )
            if 8466 < d < 8600 and d % 24 == 0:
                art.box(
                    at(d, off, height(8530) - 5.8),
                    (0.88, 0.86, 5.68 + height(d) - height(8530)),
                    bearing(d),
                    lin(0x747B79),
                )
        for d in (8446, 8622):
            off = side * (width(d) + 0.42)
            z = height(d)
            art.box(at(d, off, z - 0.3), (0.104, 0.09, 2.2), bearing(d), steel)
            art.box(at(d, off, z + 0.68), (0.11, 0.34, 1.29), bearing(d), lin(0x241F24))
            for stripe in range(3):
                v = 0.71 + stripe * 0.411
                pts = tuple(
                    at(d - 0.064, off + side * u, z + v + h)
                    for u, h in (
                        (-0.168, 0),
                        (0.168, 0.174),
                        (0.168, 0.414),
                        (-0.168, 0.24),
                    )
                )
                art.face(pts, (lin(0xFAC828),) * 4)


def road_life(art):
    red = 0xE5422F
    house(art, 129, -14, 1.11, red, 0.08)
    house(art, 168, -37, 1.42, 0x9D372A, 0.23)
    house(art, 157, -51, 0.87, 0x566A6A, -0.13)
    for d, off in (
        (572, 43),
        (655, 37),
        (1926, 70),
        (3589, 41),
        (7050, 55),
        (10099, -43),
    ):
        house(art, d, off, 1.12, red, 0.23)
        house(art, d + 21, off + 8, 0.93, 0x645F59, -0.24)
    # The white church sits on its own terrace looking out over Vík.
    house(art, 4434, 43, 1.22, red, 0.69, True)
    for d, x, colour in (
        (4369, 22, 0x53717E),
        (4390, 17, red),
        (4413, 16, 0x8E4933),
        (4448, 18, 0x495A68),
        (4469, 23, red),
        (4494, 29, 0x864038),
    ):
        house(art, d, x, 0.79, colour, 0.36 * math.sin(d))
    fences(art)
    bridge(art)


def midsummer(batch):
    # Cone-shaped spires of Nootka lupine and flat heads of angelica.
    rng = random.Random(923)
    for start, end in (
        (12, 186),
        (1380, 1664),
        (2280, 2620),
        (4210, 4341),
        (10190, 10322),
    ):
        for _ in range((end - start) // 6):
            d = rng.uniform(start, end)
            side = rng.choice((-1, 1))
            if start == 4210:
                side = 1
            off = side * rng.uniform(5.4, 7.6)
            white = rng.random() < 0.29
            for _ in range(9):
                u = d + rng.uniform(-2, 2)
                v = off + rng.uniform(-0.5, 0.5)
                base = soil(u, v) - 0.05
                h = rng.uniform(0.44, 0.94)
                top = base + h
                for di in (-1, 1):
                    batch.face(
                        (
                            at(u - 0.12, v, base),
                            at(u + 0.1, v, base),
                            at(u + 0.08, v + di * 0.24, top - 0.18),
                        ),
                        rng.choice((0x516327, 0x6C8B36, 0x9BA14F)),
                    )
                batch.face(
                    (
                        at(u, v - 0.016, base),
                        at(u, v + 0.02, base),
                        at(u, v + 0.012, top),
                        at(u, v - 0.012, top),
                    ),
                    0x6B773B,
                )
                tone = rng.choice((0x8E72E3, 0x5134B4, 0x997CF9))
                if white:
                    batch.dome(u, v, top - 0.046, 0.128, 0.124, 0.085, 0xEFE7BC, 5)
                    for di in (-1, 1):
                        batch.face(
                            (
                                at(u, v, top - 0.25),
                                at(u + 0.037, v, top - 0.28),
                                at(u, v + 0.19 * di, top - 0.11),
                            ),
                            0x788245,
                        )
                        batch.face(
                            (
                                at(u, v + 0.12 * di, top - 0.12),
                                at(u + 0.06, v + 0.26 * di, top - 0.12),
                                at(u - 0.06, v + 0.19 * di, top - 0.05),
                            ),
                            0xE3E4AA,
                        )
                else:
                    for di in (-1, 1):
                        batch.face(
                            (
                                at(u - 0.069 * di, v - 0.065, top - 0.28),
                                at(u + 0.069 * di, v + 0.065, top - 0.28),
                                at(u, v, top + 0.066),
                            ),
                            tone,
                        )
                        batch.face(
                            (
                                at(u - 0.042 * di, v - 0.041, top - 0.088),
                                at(u + 0.042 * di, v + 0.041, top - 0.088),
                                at(u, v, top + 0.088),
                            ),
                            0xCEC4EA,
                        )
                        for j in range(3):
                            lateral = di * (0.06 - j * 0.008)
                            high = top - 0.23 + 0.065 * j
                            batch.face(
                                (
                                    at(u, v, high),
                                    at(u, v + lateral, high + 0.105),
                                    at(u + 0.055, v - lateral, high + 0.059),
                                ),
                                0xA98BE5,
                            )
