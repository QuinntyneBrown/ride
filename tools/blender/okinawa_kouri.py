"""Yagaji landing, Kouri Bridge, plaza and Ocean Tower."""

import itertools
import math

from bondi import beam
from iten_landmarks import picture, site
from okinawa_reef import outcrop, tidal_site, wash
from okinawa_village import CREAM, LIME, STEEL, facing, machine, tile
from worldkit import Painted, lin

BRIDGE = (4975, 6935)
WHITE = lin(0xF8FCFA)
CAP = lin(0xA7D6CB)
DEEP = lin(0x436D75)
RAIL = lin(0xE3EEEC)


def crossing(k, art, signs):
    # Two 60 m end spans and 23 x 80 m. The narrow 3 m footway faces
    # the beach, and projects into bays at some of the pier positions.
    start, end = BRIDGE
    piers = [start + 60 + 80 * i for i in range(24)]
    landings = piers[2::4]

    def rail(a, b):
        # Painted uprights at 125 mm spacing. Keep the actual posts and rails solid.
        u = min(0.248, math.dist(a, b) / 16)
        beam(art, (a[0], a[1], a[2] + 0.99), (b[0], b[1], b[2] + 0.99), 0.11, 0.104, WHITE)
        beam(art, (a[0], a[1], a[2] + 0.16), (b[0], b[1], b[2] + 0.16), 0.073, 0.098, STEEL)
        art.box(a, (0.09, 0.09, 1.041), 0, WHITE)
        picture(
            signs,
            (a, b, (b[0], b[1], b[2] + 1), (a[0], a[1], a[2] + 1)),
            ((0.001, 0.754), (u, 0.754), (u, 0.995), (0.001, 0.995)),
        )

    def strip(first, last, side, base, width, height, colour):
        beam(art, k.road.pos(first, side, base), k.road.pos(last, side, base), width, height, colour)

    for i, d in enumerate(piers):
        a, h = site(k, d)
        depth = k.road.pos(d)[2]
        # Solid piers and four split piers at the high spans.
        for y in (-1.28, 1.28) if 7 <= i <= 10 else (0,):
            art.box(a(0, 0.99 + y, -depth - 0.4), (2.21, 1.42 if y else 3.9, depth - 1.25), h, CAP)
            art.box(a(0, 0.99 + y, -depth - 0.24), (2.29, 1.52 if y else 3.99, 1.27), h, DEEP)
        art.box(a(0, 1.15, -2.85), (3.67, 9.24, 0.9), h, CAP)
        art.box(a(0, 1.15, -2.03), (2.22, 8.6, 0.61), h, DEEP)
    stops = range(start, end + 1, 4)
    for d, e in itertools.pairwise(stops):
        strip(d, e, 1.23, -0.45, 11.25, 0.866, RAIL)
        strip(d, e, 1.23, -1.24, 7.36, 1.05, CAP)
        strip(d, e, 5.37, 0.102, 3, 0.194, lin(0xDDD5C9))
        strip(d, e, 3.94, 0.191, 0.174, 0.125, WHITE)
        strip(d, e, -4.09, 0.084, 0.41, 0.185, STEEL)
        rail(k.road.pos(d, -4.12, 0.12), k.road.pos(e, -4.12, 0.12))
        bay = next((q for q in landings if q - 4 <= d < q + 4), None)
        if bay:
            strip(d, e, 7.72, 0.056, 1.76, 0.281, lin(0xDDD5C9))
            if d == bay - 4:
                for x in (bay - 4, bay + 4):
                    rail(k.road.pos(x, 6.79, 0.18), k.road.pos(x, 8.5, 0.18))
        outside = 8.5 if bay else 6.79
        rail(k.road.pos(d, outside, 0.18), k.road.pos(e, outside, 0.18))
        # Flat strips of shadow from the upright posts and guard above.
        shade = lin(0xA39C92)
        strip(d, e, outside - 0.56, 0.204, 0.076, 0.009, shade)
        for i in range(32):
            u = d + i / 8
            w = 0.042 if i else 0.089
            art.face(
                (
                    k.road.pos(u - 0.25, outside - 0.55, 0.209),
                    k.road.pos(u - 0.25 + w, outside - 0.55, 0.209),
                    k.road.pos(u + w, outside, 0.208),
                    k.road.pos(u, outside, 0.208),
                ),
                (shade,) * 4,
            )
    for d in range(start + 4, end, 14):
        a, h = site(k, d)
        art.box(a(0, 4.93, 0.211), (0.47, 0.21, 0.015), h, DEEP)
        art.box(a(0, 4.93, 0.229), (0.41, 0.085, 0.014), h, lin(0xFFED9A))
        art.box(a(0, 3.99, 0.21), (0.114, 0.14, 0.11), h, lin(0xFFB119))
        art.box(a(0, -4.11, 1.01), (0.137, 0.137, 0.16), h, lin(0xF7A816))
    for d in (start - 1, end + 1):
        a, h = site(k, d)
        for j in range(14):
            y = j * 0.53 - 3.69
            beam(art, a(-0.13, y, 0.052), a(0.14, y + 0.265, 0.052), 0.10, 0.021, DEEP)
            beam(art, a(0.14, y + 0.265, 0.052), a(-0.13, y + 0.53, 0.052), 0.10, 0.021, DEEP)
    a, h = site(k, start - 3.2, 6.53)
    art.box(a(0, 0, -0.66), (1.48, 4.61, 2.13), h, LIME)
    art.box(a(0, 0, 1.46), (1.62, 4.75, 0.131), h, WHITE)
    picture(signs, facing(a, -0.78, 0, 0.4, 3.69, 0.85), tile(0, 3, 2))
    plaza(k, art)
    tower(k, Painted(k, "peaks"))
    riprap(k, art)


def riprap(k, art):
    """The side of the bridge meets a cream rubble breakwater."""
    for d, side in ((4975, 1), (6935, -1)):
        for edge in (-1, 1):
            a, _ = tidal_site(k, d, edge * 18)
            for y in range(-12, 19, 2):
                for j in range(3):
                    outcrop(
                        art,
                        a,
                        side * (4.5 - 2 * j + k.rng.random()),
                        edge * y,
                        j * 1.96 - 0.61,
                        k.rng.uniform(1.41, 2.28),
                        1.73,
                        k.rng.uniform(2.81, 4.42),
                        y + j,
                        LIME,
                    )
            wash(art, a, 7.5, 13, 0.51)


def plaza(k, art):
    # Steel trusses beneath a barrel-shaped membrane. Open centre aisle.
    a, h = site(k, 6972, 19)
    art.box(a(0, 0, -1.04), (35, 29, 1.22), h, LIME)
    for x in range(-12, 13, 4):
        for side in [-1, 1]:
            art.box(a(x, side * 6.6, 0.15), (0.16, 0.18, 4.17), h, WHITE)
            art.box(a(x, side * 5.31, 0.15), (3.19, 1.35, 1.02), h, lin(0x967950))
            for j in range(-2, 3):
                art.tube(
                    a(x + j * 0.48, side * 5.24, 1.13), 0.21, 0.15, 0.29, lin(0xEEAC1A), lin(0xFBA100), 6, CREAM
                )
        for i in range(14):

            def p(offset, up, x=x, i=i):
                y = i - 7 + offset
                return a(x, y, 5.97 - 0.031 * y * y + up)

            beam(art, p(0, -0.19), p(1, -0.19), 0.12, 0.19, STEEL)
            if x < 12:
                v, w = p(0, 0), p(1, 0)
                end = tuple(4 * t for t in (math.cos(h), math.sin(h), 0))
                art.face(
                    [
                        v,
                        w,
                        tuple(t + u for t, u in zip(w, end, strict=False)),
                        tuple(t + u for t, u in zip(v, end, strict=False)),
                    ][::-1],
                    (WHITE,) * 4,
                )
    for i in range(3):
        machine(art, a, h, -13, 5 - i * 1.33, 0.18, WHITE)
    for i in range(15):
        x = -12 + 1.714 * i
        beam(art, a(x, -6.59, 4.21), a(x, -6.59, 3.82), 0.039, 0.03, DEEP)
        c = CREAM if i % 2 else lin(0xED2F16)
        art.tube(a(x, -6.59, 3.21), 0.187, 0.258, 0.19, c, c, 7)
        art.tube(a(x, -6.59, 3.4), 0.258, 0.193, 0.31, c, c, 7, c)
        art.tube(a(x, -6.59, 3.7), 0.119, 0.119, 0.141, DEEP, DEEP, 7)
    beam(art, a(-12, -6.59, 4.21), a(12, -6.59, 4.21), 0.09, 0.084, WHITE)
    for i in [-1, 1]:
        for j in range(5):
            x = -8.94 + 4.38 * j
            art.box(a(x, i * 2.59, 0.18), (0.191, 0.194, 0.71), h, DEEP)
            art.box(a(x, i * 2.59, 0.87), (2.31, 0.94, 0.094), h, LIME)
            for side in [-1, 1]:
                art.box(a(x, i * 2.59 + 0.96 * side, 0.18), (1.86, 0.29, 0.42), h, lin(0x8D533A))


def tower(k, art):
    # Glazed observation drum, twin hipped entrance roofs and curved ribs.
    a, h = site(k, 7160, 101)
    base = 23

    # Shoulder to shoulder with wooded banks rather than a bare pedestal.
    def terrace(i, rise, delta):
        az = math.tau * i / 43
        radius = delta * (1 + 0.073 * math.cos(7 * az + rise * 0.19) + 0.071 * math.sin(5 * az))
        return a(radius * 1.22 * math.cos(az), radius * math.sin(az), rise)

    bands = (
        (-23, 88, lin(0x595737)),
        (-5, 74, lin(0xCAAD75)),
        (-2, 69, lin(0x31533A)),
        (9, 57, lin(0x457C42)),
        (16, 51, lin(0x799D62)),
        (21, 39, lin(0x476C42)),
        (base, 34, lin(0x739655)),
    )
    for i in range(43):
        for (z, r, c), (w, s, tint) in itertools.pairwise(bands):
            art.face(
                (terrace(i, z, r), terrace(i + 1, z, r), terrace(i + 1, w, s), terrace(i, w, s)),
                (c, c, tint, tint),
            )
        art.face((terrace(i, base, 34), terrace(i + 1, base, 34), a(0, 0, base)), (lin(0x739655),) * 3)
    for i in range(82):
        j = i * 11 % 43
        z, r, c = bands[2 + (i % 4)]
        centre = terrace(j, z, r)
        art.tube((centre[0], centre[1], centre[2] - 4.41), 5.3, 6.42, 7.42, lin(0x2A5438), c, 7)
        art.tube(
            (centre[0], centre[1], centre[2] + 3.01),
            6.42,
            3.46,
            k.rng.uniform(2.1, 6.9),
            c,
            lin(0x648F39),
            7,
            lin(0x73973A),
        )
    art.box(a(0, 0, base), (39, 41, 7), h, WHITE)
    glass = lin(0x135275)
    art.box(a(0, 0, base + 2.6), (39.6, 41.6, 3.2), h, glass)
    for side in (-1, 1):
        art.tube(a(-10, side * 13, base + 7), 11, 0.07, 6, CREAM, WHITE, 4)
    for lo, height, r, c in (
        (7, 17, 6, WHITE),
        (24, 2, 11, WHITE),
        (26, 4, 10, glass),
        (30, 1.9, 11, WHITE),
        (31.9, 4, 10, glass),
        (35.9, 1.6, 12, WHITE),
    ):
        art.tube(a(0, 0, base + lo), r, r, height, c, c, 24, c)
    for i in range(8):
        u = math.pi * i / 4

        def rib(r, z, u=u):
            return a(r * math.cos(u), r * math.sin(u), base + z)

        beam(art, rib(10, 37), rib(6, 44), 0.78, 0.96, WHITE)
        beam(art, rib(6, 44), rib(0, 51), 0.78, 0.96, WHITE)
    art.tube(a(0, 0, base + 37), 0.77, 0.25, 17, WHITE, WHITE, 8)
