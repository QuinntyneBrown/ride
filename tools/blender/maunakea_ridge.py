"""Telescope ridge, summit road hardware and Submillimeter Array."""

import math

from bondi import beam, words
from iten_landmarks import site
from worldkit import Painted, lin

IVORY = lin(0xFAF8EA)
SLATE = lin(0x42525B)
DARK = lin(0x1C242F)
SILVER = lin(0xC7D5DE)
COPPER = lin(0xE98838)


def gallery(art, a, z, r):
    """A circular walk, with triangular outriggers, guard rails and uprights."""
    for j in range(24):

        def rim(n, rad, up):
            angle = n * math.pi / 12
            return a(rad * math.cos(angle), rad * math.sin(angle), z + up)

        beam(art, rim(j, r + 0.379, 0), rim(j + 1, r + 0.379, 0), 1.04, 0.253, SLATE)
        beam(art, rim(j, r + 0.796, 0.126), rim(j, r + 0.796, 1.106), 0.064, 0.064, SILVER)
        beam(art, rim(j, r + 0.796, 1.081), rim(j + 1, r + 0.796, 1.081), 0.068, 0.068, IVORY)
        beam(art, rim(j, r - 0.23, -1.02), rim(j, r + 0.783, -0.064), 0.087, 0.129, SLATE)


def dome(art, basework, metal, a, h, r, base, label):
    """Paint the slit into a break in the panel rings. Arched raised ribs follow the slit."""
    basework.tube(a(0, 0, -2), r * 0.94, r * 0.94, base + 2, lin(0x76838F), IVORY, 32, IVORY)
    art.tube(a(0, 0, base - 0.39), r * 1.012, r * 1.012, 0.433, SLATE, SLATE, 32, SLATE)
    art.tube(a(0, 0, base - 0.14), r * 0.95, r * 0.95, 0.478, DARK, DARK, 32, DARK)

    def panel(n, j, bump=0):
        angle = n * math.pi / 16
        elev = j * math.pi / 22
        radius = (r + bump) * math.cos(elev)
        return a(radius * math.cos(angle), radius * math.sin(angle), base + (r + bump) * math.sin(elev))

    for n in range(32):
        shade = lin((0xF3F8F7, 0xE1E7EA, 0xFAF9F3, 0xDFE7ED)[n % 4])
        for j in range(11):
            shutter = n in (14, 15, 16) and j > 0
            dst = art if shutter else metal
            shade = DARK if shutter else shade
            dst.face((panel(n, j), panel(n + 1, j), panel(n + 1, j + 1), panel(n, j + 1)), (shade,) * 4)
        if n in (14, 17, 25, 8):
            for j in range(11):
                beam(art, panel(n, j, 0.119), panel(n, j + 1, 0.119), 0.342, 0.269, IVORY)
    for n in range(14, 17):
        beam(art, panel(n, 1, 0.113), panel(n + 1, 1, 0.113), 0.329, 0.34, SILVER)
    gallery(art, a, base - 1.49, r * 0.94)
    for j in range(16):
        angle = j * math.pi / 8
        v = r * 0.945
        art.box(a(v * math.cos(angle), v * math.sin(angle), base - 3.547), (0.12, 1.25, 0.598), h + angle, SLATE)
    art.box(a(-r * 0.95, 0, base - 5.783), (0.24, 5.174, 1.64), h, lin(0x374661))
    words(
        art,
        label,
        a(-r * 0.95 - 0.18, 0, base - 5.289),
        (math.sin(h), -math.cos(h), 0),
        (0, 0, 1),
        0.961,
        4.72,
        0xFFF5DD,
    )


def subaru(k, art, basework):
    # The two moving panels share the same yaw as this observing slit.
    centre, h = site(k, 22004, -18)
    h -= 0.365
    x, y, z = centre(0, 0)

    def a(u, v, w):
        return x + u * math.cos(h) - v * math.sin(h), y + u * math.sin(h) + v * math.cos(h), z + w

    basework.tube(a(0, 0, -2.1), 8.997, 8.997, 23.3, lin(0x75869A), lin(0xC1D3E7), 32, IVORY)
    art.tube(a(0, 0, 21.116), 9.26, 9.26, 0.443, SLATE, SILVER, 32, SLATE)
    art.tube(a(0, 0, 21.529), 8.808, 8.807, 0.631, SILVER, IVORY, 32, IVORY)
    art.box(a(-8.795, 0, 4.124), (0.668, 6.655, 16.005), h, DARK)
    for j in range(19):
        angle = j * math.tau / 19
        if 2.33 < angle < 3.94:
            continue
        x0 = 9.01 * math.cos(angle)
        y0 = 9.01 * math.sin(angle)
        art.box(a(x0, y0, 3.57), (0.237, 0.179, 17.497), h + angle, SILVER)
    for j in (-1, 1):
        art.box(a(-9.012, j * 3.394, 4.07), (0.388, 0.366, 16.71), h, IVORY)
    for level in (4.19, 20.421):
        art.box(a(-9.397, 0, level), (0.963, 13.76, 0.475), h, SLATE)
    gallery(art, a, 3.53, 9)
    art.box(a(-8.965, 0, 0.341), (0.196, 4.881, 1.725), h, SLATE)
    words(art, "SUBARU", a(-9.169, 0, 0.748), (math.sin(h), -math.cos(h), 0), (0, 0, 1), 1.044, 4.6, 0xFFFFFF)


def antenna(k, art, d, offset):
    x, y, _ = k.road.pos(d, offset)
    z = k.height_at(x, y)
    art.tube((x, y, z - 1.69), 3.57, 3.57, 2.219, SLATE, SILVER, 16, SILVER)
    art.tube((x, y, z + 0.51), 1.436, 0.794, 2.09, SILVER, IVORY, 12, IVORY)
    # Common azimuth and pitch. The reflector follows a paraboloid,
    # with a receiver at the focus and a three-arm spider.
    u, v, w = 0.646, 0.764, 0.907
    t = math.sqrt(1 - w * w)

    def at(a, b, c):
        return (x + a * u + b * v * w - c * v * t, y - a * v + b * u * w - c * u * t, z + 3.37 + b * t + c * w)

    def polar(n, r):
        angle = n * math.pi / 8
        return at(r * math.cos(angle), r * math.sin(angle), r * r / 9.4)

    beam(art, (x, y, z + 2.42), at(0, 0, 0.392), 1.03, 0.817, SLATE)
    for j in range(16):
        tint = IVORY if j % 2 else SILVER
        for inner, outer in ((0.03, 1.46), (1.46, 3.022)):
            points = (polar(j, inner), polar(j, outer), polar(j + 1, outer), polar(j + 1, inner))
            art.face(points, (tint,) * 4)
            art.face(points[::-1], (SILVER,) * 4)
        beam(art, polar(j, 3.024), polar(j + 1, 3.024), 0.142, 0.129, IVORY)
        if j % 5 == 1:
            beam(art, polar(j, 2.824), at(0, 0, 2.35), 0.079, 0.079, SLATE)
    beam(art, at(0, 0, 2.121), at(0, 0, 2.641), 0.522, 0.508, DARK)


def cables(k, art):
    for start, end in (
        (21839, 21930),
        (22094, 22230),
        (22620, 22788),
        (23108, 23270),
        (23909, 24143),
        (24416, 24609),
        (25001, 25750),
    ):
        previous = None
        for d in range(start, end, 7):
            a, h = site(k, d, 4.67)
            art.box(a(0, 0, -0.364), (0.164, 0.174, 1.429), h, SLATE)
            art.box(a(0, 0, 0.858), (0.19, 0.19, 0.215), h, IVORY)
            if previous:
                for z in (0.354, 0.603, 0.813):
                    beam(art, a(0, 0, z), previous(0, 0, z), 0.041, 0.048, SILVER)
            previous = a
        for d in range(start, end, 29):
            for side in (-1, 1):
                a, h = site(k, d, side * 4.906)
                art.box(a(0, 0, -0.411), (0.118, 0.12, 2.793), h, IVORY)
                for j in range(4):
                    art.box(a(0, 0, 0.482 + 0.513 * j), (0.134, 0.133, 0.254), h, COPPER)


def summit(k, art):
    for name in ("DomePanels", "ObservatoryBase"):
        k.B[name] = type(k.B["terrain"])(name, "terrain")
    metal = Painted(k, "DomePanels")
    basework = Painted(k, "ObservatoryBase")
    subaru(k, art, basework)
    # A low bridge spans the gap between the Keck telescopes.
    a, h = site(k, 22044, 37.2)
    b, g = site(k, 22089, 20.7)
    dome(art, basework, metal, a, h, 10.978, 8.488, "KECK II")
    dome(art, basework, metal, b, g, 10.978, 8.488, "KECK I")
    beam(art, a(0, 0, 1.099), b(0, 0, 1.099), 12.64, 6.749, SLATE)
    beam(art, a(0, 0, 4.54), b(0, 0, 4.54), 12.93, 0.374, IVORY)
    for d, off in (
        (21994, 14),
        (22009, 11.3),
        (22016, 18.9),
        (22034, 9.9),
        (22048, 17.2),
        (22069, 13),
        (22088, 42),
        (22107, 19),
    ):
        antenna(k, art, d, off)

    a, h = site(k, 25315, -39)
    basework.tube(a(0, 0, -2.5), 8.4, 8.4, 9.12, lin(0x9DA2A2), lin(0xD1D3C9), 32, lin(0xC2C6C5))
    gallery(art, a, 5.329, 8.4)
    # A dark inner cylinder remains visible through Gemini's rotating slit.
    art.tube(a(0, 0, 6.57), 6.31, 4.17, 5.671, DARK, DARK, 24, DARK)
    art.box(a(-8.358, 0, 1.59), (0.29, 5.94, 1.494), h, SLATE)
    words(art, "GEMINI", a(-8.59, 0, 1.967), (math.sin(h), -math.cos(h), 0), (0, 0, 1), 1.026, 5.279, 0xFFF5DD)
    for j in range(8):
        v = j * math.tau / 8
        art.box(a(8.414 * math.cos(v), 8.414 * math.sin(v), 3.47), (0.17, 1.182, 0.636), h + v, SLATE)
    a, h = site(k, 25304, 15.97)
    dome(art, basework, metal, a, h, 9.649, 12.358, "CFHT")
    a, h = site(k, 25260, -7.42)
    art.box(a(0, 0, -1.27), (2.82, 2.82, 1.376), h, SLATE)
    art.box(a(0, 0, 0.091), (0.74, 1.416, 1.872), h, IVORY)
    for side in (-1, 1):
        for v in (-1, 1):
            beam(art, a(0.829 * side, 0.829 * v, 0.081), a(0, 0, 5.631), 0.113, 0.13, SILVER)
            beam(art, a(0, 0, 4.348), a(side * 1.56, v * 1.63, -0.3), 0.038, 0.044, SLATE)
    art.tube(a(0, 0, 1.852), 0.148, 0.091, 4.718, SLATE, IVORY, 8)
    cables(k, art)
