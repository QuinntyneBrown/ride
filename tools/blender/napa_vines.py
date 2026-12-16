"""The Silverado shoulder, changing blocks of vines and the eastern palisades."""

from math import cos, sin, tau

from bondi import beam, words
from iten_landmarks import picture, pictured, site
from worldkit import lin

UV = ((0, 0), (1, 0), (1, 1), (0, 1))
IRON = lin(0x424848)
STEM = lin(0x61412B)
WOOD = lin(0x896141)
MILK = lin(0xFFF6D2)


def crown(art, p, r, height, colour, seed=1, sides=8):
    """An irregular clump with a sunlit crest and dark underside."""
    x, y, z = p

    def ring(i, h, radius):
        a = i * tau / sides
        f = r * radius * (1 + 0.14 * sin(3 * a + seed))
        return x + f * cos(a), y + f * sin(a), z + height * (h + 0.08 * cos(seed + 5 * a))

    mid = lin(colour)
    dark = tuple(c * 0.41 for c in mid[:3]) + (1,)
    pale = tuple(min(1, c * 1.35) for c in mid[:3]) + (1,)
    for i in range(sides):
        a, b = ring(i, 0, 1), ring(i + 1, 0, 1)
        c, d = ring(i, 0.62, 0.68), ring(i + 1, 0.62, 0.68)
        art.face((a, b, d, c), (dark, dark, mid, mid))
        art.face((c, d, (x, y, z + height)), (mid, mid, pale))
        art.face((a, (x, y, z - 0.5 * height), b), (dark, dark, dark))


def oak(art, a, x, y, size, seed=0, olive=False):
    timber = lin(0x6A5544)
    art.tube(a(x, y, -0.4), size * 0.48, size * 0.265, size * 3.45, timber, STEM, 7)
    palette = (0x95AB72, 0xBEC48C, 0x89995D) if olive else (0x677728, 0x52672E, 0x86914C)
    for i in range(7):
        t = tau * i / 7 + seed
        u = x + size * cos(t) * (1.61 if olive else 3.46)
        v = y + size * sin(t) * (1.49 if olive else 3.15)
        z = size * (4.7 + 0.92 * sin(4 * t))
        joint = a((u + x) / 2, (v + y) / 2, z * 0.72)
        beam(art, a(x, y, 1.83 * size), joint, 0.32 * size, 0.26 * size, timber)
        beam(art, joint, a(u, v, z), 0.16 * size, 0.18 * size, timber)
        crown(art, a(u, v, z), size * (1 if olive else 2.45), size * 1.94, palette[i % 3], seed + i)
    crown(art, a(x, y, 5.41 * size), size * (1.37 if olive else 2.96), size * 2.04, palette[2], seed)


def cypress(art, p, h):
    art.tube(p, 0.19, 0.14, 2.1, STEM, WOOD, 6)
    x, y, z = p
    art.tube((x, y, z + 1.5), 0.52, 0.8, 0.27 * h, lin(0x19382A), lin(0x305333), 8)
    art.tube((x, y, z + 1.5 + 0.27 * h), 0.8, 0.034, 0.59 * h, lin(0x305333), lin(0x719547), 8)


def crossed(mesh, a, width, height, z=0):
    for h in (0.19, 1.72):
        x = width * 0.5 * cos(h)
        y = width * 0.5 * sin(h)
        picture(mesh, (a(-x, -y, z), a(x, y, z), a(x, y, z + height), a(-x, -y, z + height)), UV)


def opening(d, side):
    return any(
        abs(d - centre) < width and side == bank
        for centre, width, bank in ((98, 4, -1), (3151, 33, -1), (4656, 31, 1), (7884, 49, -1))
    )


def interrows(k, art):
    """Dormant vine wood is visible through the mustard. Layer the yellow between trellises."""
    for side in (-1, 1):
        for row in range(12):
            off = side * (9.35 + 2.83 * row)
            for d in range(1368, 1580, 4):
                p = k.road.pos
                z = -0.16 + 0.005 * abs(off)
                if row > 5 and d % 8:
                    continue
                a, h = site(k, d, off)
                art.box(a(0, 0, z), (0.099, 0.118, 1.75), h, lin(0x988475))
                for v in (1.16, 1.64):
                    art.box(a(0, 0, v + z), (0.085, 0.68, 0.04), h, IRON)
                    top = p(d, off, z + v)
                    beam(art, top, p(d + (4 if row < 6 else 8), off, z + v), 0.027, 0.027, IRON)
                if row < 5:
                    for j in (0, 2):
                        fork = a(j + 0.41, 0, 0.94)
                        beam(art, a(j, 0, z), fork, 0.128, 0.11, STEM)
                        beam(art, a(j - 0.61, 0, 1.08), fork, 0.087, 0.065, STEM)
                        beam(art, fork, a(j + 1.14, 0, 1.04), 0.071, 0.058, STEM)


def vineyard(k, art, slope):
    # Each pictured layer owns one builder shared by every block and turnout.
    vines = pictured(k, "TrellisedVines")
    flowers = pictured(k, "NapaFlowers")
    oaks = pictured(k, "ValleyOaks")
    for side in (-1, 1):
        for d in range(-70, 8350, 10):
            if opening(d, side):
                continue
            if d % 90 == 20:
                a, _ = site(k, d + 8, side * (29 + k.rng.random() * 6))
                crossed(oaks, a, k.rng.uniform(15, 21), k.rng.uniform(7, 9), -0.18)
            bare = 1360 <= d <= 1580
            if not bare:
                for row in range(10):
                    # Change row bearing, block length and gaps from field to field.
                    segment = (d + 150) // 180
                    stride = 3.02 + 0.36 * sin(segment)
                    drift = 0.74 * sin(segment * 0.82)
                    if (d + 90) % 180 < 10:
                        continue
                    u = side * (9.84 + stride * row + drift * ((d + 90) % 180) / 90)
                    v = u + side * drift / 9
                    a, _ = site(k, d, u)
                    e, _ = site(k, d + 10, v)
                    ht = 1.49 + 0.16 * sin(row * 1.4 + d * 0.11)
                    z = -0.245 + abs(u) * 0.005
                    picture(vines, (a(0, 0, z), e(0, 0, z), e(0, 0, z + ht), a(0, 0, z + ht)), UV)
                    if row == 0:
                        beam(art, a(0, 0, z), a(0, 0, ht), 0.092, 0.102, WOOD)
                        if d % 30 == 0:
                            beam(art, a(0, 0, 0.85), e(0, 0, 0.85), 0.035, 0.035, IRON)
                a, _ = site(k, d + k.rng.uniform(-2, 2), side * 8.1)
                hedgerow(flowers, a, 0.85, 0.34, -0.23, d * 0.147)
    thickets(k, oaks, slope)
    interrows(k, art)
    mustard(k, flowers)
    palisades(k, art, vines, slope)
    flowers_at_verge(k, art, flowers)
    for d, side in (
        (86, 1),
        (122, -1),
        (185, 1),
        (1501, -1),
        (3184, 1),
        (4699, 1),
        (6231, -1),
        (7912, 1),
        (3133, 1),
        (3151, 1),
        (4640, -1),
        (6188, 1),
        (7860, 1),
        (7868, 1),
        (6091, -1),
    ):
        field_oak(k, art, oaks, d, side)


def hedgerow(mesh, a, width, height, z, phase):
    """Several short tufts emerge from the ground without a continuous square end."""
    for j in range(4):
        q = phase + 2.17 * j
        h = height * (0.91 + 0.17 * sin(q))
        x = width * 0.44 * cos(q)
        y = width * 0.32 * sin(q)
        u = 0.21 * (j - 1.5) + 0.13 * sin(q)
        v = 0.16 * cos(q)
        picture(
            mesh,
            (
                a(u - x * 0.13, v - y * 0.13, z - 0.08),
                a(u + x * 0.13, v + y * 0.13, z - 0.11),
                a(u + x + 0.061, v + y, z + h),
                a(u - x + 0.038, v - y, z + 0.81 * h),
            ),
            UV,
        )


def field_oak(k, art, oaks, d, side):
    """Retain the existing oak foliage on crossed faces rooted in a solid trunk."""
    a, _h = site(k, d, side * 17.6)
    size = 1 + 0.12 * cos(d)
    art.tube(a(0, 0, -0.27), 0.49 * size, 0.26 * size, 3.48 * size, STEM, WOOD, 7)
    for i in range(5):
        q = i * tau / 5
        beam(art, a(0, 0, 2.77 * size), a(3.2 * cos(q) * size, 2.3 * sin(q) * size, 5.43 * size), 0.28, 0.22, WOOD)
    crossed(oaks, a, 22 * size, 10.84 * size, -0.43)

    # Darken the soil below the branches.
    def edge(j):
        q = j * tau / 14
        return a(7 * cos(q) - 1.37, 4.7 * sin(q), -0.089)

    for i in range(14):
        art.face((a(0, 0, -0.076), edge(i), edge(i + 1)), (lin(0x383321), lin(0x737834), lin(0x737834)))


def thickets(k, oaks, slope):
    """Cluster trees at the foot of the hills. Leave the skyline and tasting rooms open."""
    for side in (-1, 1):
        for d in range(-20, 8340, 31):
            for _ in range(4):
                q = d + k.rng.uniform(-19, 19)
                a = k.road.index(q)
                u = k.rng.uniform(76, 353)
                if sin(q * 0.042 - u * 0.03) + 0.56 * cos(q * 0.011 + u * 0.05) < -0.44:
                    continue
                x, y, z = slope(k.road, a, side * u)
                size = k.rng.uniform(10, 19)
                for t in (k.rng.uniform(-0.25, 0.25), k.rng.uniform(1.14, 1.97)):
                    dx = size * cos(t)
                    dy = size * sin(t)
                    h = 0.85 * size
                    picture(
                        oaks,
                        (
                            (x - dx, y - dy, z - 3.29),
                            (x + dx, y + dy, z - 3.29),
                            (x + dx, y + dy, z + h),
                            (x - dx, y - dy, z + h),
                        ),
                        UV,
                    )


def mustard(k, flowers):
    """A band of mustard between each pair of wires. Vary both height and coverage."""
    for side in (-1, 1):
        for row in range(11):
            off = side * (8.05 + 2.83 * row)
            for d in range(1366, 1585, 3):
                if (d + row * 12) % 51 == 0:
                    continue
                a, _ = site(k, d + 0.47 * row, off)
                z = -0.21 + 0.005 * abs(off)
                h = 0.82 + 0.21 * sin(0.57 * d + row)
                hedgerow(flowers, a, 1.15, h, z, d * 1.51)
                # Stagger shorter sprays along the near row so its tips have their own silhouette.
                if row == 0:
                    e, _ = site(k, d + 1.5, off + side * 0.39)
                    hedgerow(flowers, e, 0.81, h * 0.76, z, d * 1.13)
                    continue
                picture(
                    flowers,
                    (a(-1.8, 0.1, z), a(1.8, -0.2, z), a(1.8, -0.2, z + h), a(-1.8, 0.1, z + h * 1.14)),
                    UV,
                )


def flowers_at_verge(k, art, flowers):
    leaf = lin(0x728333)
    for d in (61, 82, 116, 1422, 1462, 1471, 3116, 3126, 4627, 4640, 6181, 6195, 7842, 7855):
        for side in (-1, 1):
            if side == 1 and d == 4640:
                continue
            for g in range(5):
                a, _ = site(k, d + 2.5 * g, side * k.rng.uniform(7.86, 8.36))
                hedgerow(flowers, a, 0.71, 0.32, -0.23, k.rng.random() * tau)
                for j in range(6):
                    x = k.rng.uniform(-1.86, 1.89)
                    y = -side * k.rng.uniform(-0.21, 1.03)
                    z = k.rng.uniform(0.19, 0.49)
                    dx = k.rng.uniform(-0.11, 0.08)
                    beam(art, a(x, y, -0.21), a(x + dx, y, z), 0.017, 0.018, leaf)
                    for t in (-1, 1):
                        art.face(
                            (a(x, y, -0.15), a(x + 0.043 * t, y, 0.16), a(x + 0.127 * t, y + 0.09, z - 0.071)),
                            (lin(0x43541B), leaf, lin(0xB4BD58)),
                        )
                    if j % 4 == 0:
                        for i in range(4):
                            r = 0.068 - 0.014 * i
                            art.tube(
                                a(x + dx, y, z - 0.016 + i * 0.066),
                                r * 0.68,
                                r,
                                0.069,
                                lin(0x462187),
                                lin(0xAD86F1),
                                4,
                                lin(0x9D6BCD),
                            )
                    else:
                        c = lin(0xFF4804 if j % 3 else 0xFFB100)
                        art.tube(a(x + dx, y, z), 0.023, 0.071, 0.061, c, c, 5, lin(0xFF9F17))


def outcrop(art, p, w, h, phase):
    """Angular volcanic faces. Vary the point where each slab shoulders through the scree."""
    x, y, z = p
    face = lin(0xAD7048)
    shade = lin(0x664C38)
    lip = lin(0xD39763)

    def at(j, level):
        a = tau * j / 9
        span = w * (1 + 0.31 * sin(5 * a + phase)) * (1.05, 0.92, 0.64, 0.39)[level]
        dz = (-0.47, 0.11, 0.83, 0.98)[level] + 0.07 * cos(3 * a + phase)
        return x + span * cos(a) + dz * w * 0.43, y + span * 0.78 * sin(a) - dz * 6, z + dz * h

    for j in range(9):
        c = face if sin(tau * (j + 0.5) / 9) < -0.05 or j % 2 else shade
        for n in range(3):
            art.face(
                (at(j, n), at(j + 1, n), at(j + 1, n + 1), at(j, n + 1)),
                (shade if n == 0 else c, c, c if n < 2 else lip, c),
            )
        art.face((at(j, 3), at(j + 1, 3), (x + w * 0.47, y - 5.74, z + 1.03 * h)), (lip, face, lip))


def palisades(k, art, vines, slope):
    """Basalt rises to the east, just above a fan of sloping rows."""
    for d in (6248, 8058):
        for i in range(24):
            h = 20 + 15 * sin(0.21 * i) + 8 * cos(0.94 * i)
            p = slope(k.road, k.road.index(d + i * 6), -204 + 13 * sin(i))
            outcrop(art, p, k.rng.uniform(8, 17), max(6, h), i)
        for i in range(15):
            p = slope(k.road, k.road.index(d + i * 8), -172 + 11 * cos(i))
            outcrop(art, p, k.rng.uniform(6, 13), k.rng.uniform(6, 17), i + 4)

    # Follow the hill contours with trellises, including the turn into the headland.
    for d in range(6000, 6490, 5):
        for u in range(44, 163, 8):
            if abs(u - 98) < 5 or (u + d) % 160 < 3:
                continue
            p = slope(k.road, k.road.index(d + (u - 44) * 0.28), -u)
            q = slope(k.road, k.road.index(d + (u - 36) * 0.28), -u - 8)
            picture(vines, (p, q, (q[0], q[1], q[2] + 2.41), (p[0], p[1], p[2] + 2.41)), UV)


def roadside(k, art):
    for d in range(-68, 8330, 12):
        a, h = site(k, d)
        for side in (-1, 1):
            art.box(a(0, side * 0.30, 0.044), (0.128, 0.109, 0.024), h, lin(0xF9BB19))
            if d % 60 == 16 and not opening(d, side):
                art.box(a(0, side * 6.23, -0.12), (0.08, 0.08, 0.86), h, lin(0xF3E7C0))
                art.box(a(0, side * 6.23, 0.57), (0.087, 0.094, 0.11), h, IRON)
    for d in (84, 1434, 3092, 4583, 6152, 7816):
        a, h = site(k, d, -4.62)
        right = (sin(h), -cos(h), 0)
        for i, s in enumerate(("BIKE", "LANE")):
            words(art, s, a(2.8 * i, 0, 0.061), right, (3.54 * cos(h), 3.54 * sin(h), 0), 0.83, 1.39, 0xFFFAE6)
    # The first road blade and the Stags Leap District oval on either side of the shoulder.
    a, h = site(k, 97, -7.58)
    art.box(a(0, 0, -0.25), (0.095, 0.105, 3.36), h, lin(0x959890))
    art.box(a(0, 0, 2.44), (0.071, 2.85, 0.63), h, MILK)
    art.box(a(-0.016, 0, 2.473), (0.076, 2.79, 0.573), h, lin(0x005A42))
    words(art, "Silverado Tr", a(-0.078, 0, 2.604), (sin(h), -cos(h), 0), (0, 0, 1), 0.47, 2.56, 0xFFFFED)
    a, h = site(k, 101, 9.5)
    for v in (-1.67, 1.67):
        art.box(a(0.14, v, -0.4), (0.26, 0.28, 3.57), h, WOOD)
        art.box(a(0.14, v, 3.15), (0.34, 0.34, 0.16), h, STEM)
        art.box(a(0.14, v, 3.31), (0.24, 0.24, 0.19), h, WOOD)
        for z in (1.51, 2.36):
            art.tube(a(-0.11, v, z), 0.052, 0.052, 0.11, IRON, IRON, 6)
    for u, r, c in ((0, 1, 0x612028), (-0.027, 0.955, 0xFFFADA), (-0.05, 0.933, 0x732335)):
        for i in range(32):

            def rim(j, u=u, r=r):
                t = tau * j / 32
                return a(u, r * 2.22 * cos(t), 2.04 + r * 1.25 * sin(t))

            art.face((a(u, 0, 2.04), rim(i + 1), rim(i)), (lin(c),) * 3)
    for text, w, z, s in (
        ("NAPA VALLEY", 1.58, 2.63, 0.23),
        ("STAGS LEAP", 3.45, 2.05, 0.63),
        ("DISTRICT", 2.43, 1.54, 0.5),
    ):
        words(art, text, a(-0.081, 0, z), (sin(h), -cos(h), 0), (0, 0, 1), s, w, 0xFFF6DF)
    owl_and_fan(k, art)


def owl_and_fan(k, art):
    a, h = site(k, 1472, 7.6)
    art.tube(a(0, 0, -0.3), 0.092, 0.074, 3.51, IRON, lin(0xB9BBBD), 8)
    art.box(a(0, 0, 3), (0.62, 0.96, 0.74), h, lin(0xC1915D))
    art.box(a(0, 0, 3.8), (0.76, 1.06, 0.104), h, lin(0xE4C78D))
    art.box(a(0, 0, 3.724), (0.39, 0.68, 0.09), h, STEM)
    for j in range(12):

        def mouth(i):
            return a(-0.323, 0.2 + 0.11 * cos(i * tau / 12), 3.49 + 0.11 * sin(i * tau / 12))

        art.face((a(-0.323, 0.2, 3.49), mouth(j + 1), mouth(j)), (IRON,) * 3)
    for j in range(4):
        art.box(a(-0.314, 0.2, 3.115 + j * 0.047), (0.013, 0.23, 0.021), h, IRON)
    a, h = site(k, 1501, -25)
    art.tube(a(0, 0, -0.4), 0.37, 0.16, 10.51, IRON, lin(0xCAD0C4), 9)
    art.box(a(0, 0, 9.7), (1.68, 0.7, 0.64), h, lin(0xE7E6D4))
    for s in (-1, 1):
        beam(art, a(-0.97, 0, 10), a(-0.97, s * 3.36, s * 1.11 + 10), 0.14, 0.23, lin(0xE2E3DC))
        beam(art, a(-0.97, s * 3.03, s * 1.0 + 10), a(-0.97, s * 3.46, s * 1.15 + 10), 0.17, 0.25, lin(0xD6580D))


def estates(k, art):
    """Paint the tasting-room sign only once at the entrance to the cellar."""
    boards = pictured(k, "WinerySigns")
    sign, h = site(k, 3158, -8.9)
    for v in (-1.42, 1.42):
        art.box(sign(0.1, v, -0.33), (0.17, 0.17, 2.75), h, WOOD)
    art.box(sign(0.10, 0, 2.41), (0.20, 3.22, 0.15), h, WOOD)
    picture(boards, (sign(0, 1.32, 0.82), sign(0, -1.32, 0.82), sign(0, -1.32, 2.38), sign(0, 1.32, 2.38)), UV)
