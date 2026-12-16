"""The two Thinu stacks, the Manza Beach crescent and Cape Manzamo."""

import itertools
import math

from bondi import beam
from iten_landmarks import site
from okinawa_village import RED
from worldkit import lin

WET = lin(0x3B3B33)
DARK = lin(0x695948)
REEF = lin(0x927A59)
LIGHT = lin(0xB39F7F)
CHALK = lin(0xE6D7B3)
GRASS = lin(0x719233)
FOAM = lin(0xE0FFF6)
BLUE = lin(0x0072BB)
WHITE = lin(0xFFF8E9)
SEA = lin(0x007984)


def tidal_site(k, d, off):
    a, h = site(k, d, off)
    depth = k.road.pos(d)[2]
    return lambda x, y, z: a(x, y, z - depth), h


def wooded(art, a, rx, ry, height):
    """Successive uneven saddles above the bay, narrowing to a wooded ridge."""

    def rise(theta, r, f):
        scale = r * (1 + 0.075 * math.sin(theta * 9) + 0.057 * math.cos(theta * 5))
        z = (
            height
            * f
            * (1 + r * (0.258 * math.cos(theta * 3) + 0.196 * math.sin(theta * 6) + 0.127 * math.sin(theta * 13)))
        )
        return a(rx * scale * math.cos(theta), ry * scale * math.sin(theta), z)

    levels = (
        (1.02, -0.034, REEF),
        (0.976, 0.038, CHALK),
        (0.9, 0.146, lin(0x394B3B)),
        (0.77, 0.34, lin(0x2D634D)),
        (0.6, 0.57, lin(0x527C43)),
        (0.32, 0.84, lin(0x477538)),
        (0.085, 0.995, lin(0x6C883C)),
    )
    for i in range(79):
        t = i * math.tau / 79
        e = t + math.tau / 79
        for (r, z, c), (s, w, d) in itertools.pairwise(levels):
            art.face((rise(t, r, z), rise(e, r, z), rise(e, s, w), rise(t, s, w)), (c, c, d, d))
        art.face((rise(t, 0.085, 0.995), rise(e, 0.085, 0.995), a(0, 0, height)), (lin(0x6C883C),) * 3)


def point(art, a, rx, ry, height, fill=GRASS):
    """Broad lobes of headland with eroded rock along the water's edge."""

    def rim(theta, scale, z):
        r = scale * (1 + 0.043 * math.sin(theta * 9) + 0.061 * math.cos(theta * 3))
        return a(rx * r * math.cos(theta), ry * r * math.sin(theta), z)

    for i in range(42):
        t, e = (math.tau * q / 42 for q in (i, i + 1))
        for lo, hi, z, w, c in (
            (1, 0.98, -1, min(0.4, height * 0.29), WET),
            (0.98, 0.94, min(0.4, height * 0.29), min(1.1, height * 0.47), REEF),
            (0.94, 0.86, min(1.1, height * 0.47), height * 0.76, DARK),
            (0.86, 0.72, height * 0.76, height, fill),
        ):
            art.face((rim(t, lo, z), rim(e, lo, z), rim(e, hi, w), rim(t, hi, w)), (c,) * 4)
        art.face((rim(t, 0.72, height), rim(e, 0.72, height), a(0, 0, height)), (fill,) * 3)


def whitewater(art, a, rx, ry):
    for i in range(44):
        if i % 7 == 3:
            continue

        def tip(q, r):
            t = math.tau * q / 44
            u = r + 0.037 * math.sin(t * 13) + 0.04 * math.cos(t * 7)
            return a(u * rx * math.cos(t), u * ry * math.sin(t), 0.103)

        art.face((tip(i, 1), tip(i + 1, 1), tip(i + 1, 0.94), tip(i, 0.98)), (FOAM,) * 4)


def outcrop(art, a, x, y, z, rx, ry, height, seed, top=REEF):
    """An uneven undercut cobble. Shape both the rim and the light face."""

    def rim(i, rise, size):
        angle = math.tau * i / 8
        scale = size * (1 + 0.16 * math.cos(seed + angle * 3) + 0.076 * math.sin(seed * 0.76 + angle * 2 + rise))
        return a(
            x + rx * scale * math.cos(angle),
            y + ry * scale * math.sin(angle),
            z + rise * height * (1 + 0.156 * math.sin(seed + angle * 2)),
        )

    cap = a(x - 0.172 * rx, y + 0.123 * ry, z + height)
    for i in range(8):
        c = (DARK, WET, REEF)[(seed + i // 3) % 3]
        art.face((rim(i, 0, 0.89), rim(i + 1, 0, 0.89), rim(i + 1, 0.64, 1), rim(i, 0.64, 1)), (WET, WET, c, c))
        art.face((rim(i, 0.64, 1), rim(i + 1, 0.64, 1), cap), (c, c, top))


def wash(art, a, rx, ry, width):
    """Broken ribbons across the shallow reef. Leave the middle open."""
    for j in range(3):

        def p(i, w, j=j):
            angle = math.tau * i / 91
            r = 1 + j * 0.071 + 0.066 * math.sin(angle * 9 + j * 0.72) + 0.048 * math.cos(angle * 17)
            return a(math.cos(angle) * (r * rx + w), math.sin(angle) * (r * ry + w), 0.107 + 0.009 * j)

        for i in range(91):
            f = 0.52 * math.sin(0.8 * i + j) + 0.69 * math.cos(0.48 * i + j * 1.45)
            if f < -0.41:
                continue
            w = (f + 0.57) * width
            art.face(
                (p(i, 0), p(i + 1, 0), p(i + 1, -w), p(i, -0.64 * w)), (lin(0x7ADECD), FOAM, FOAM, lin(0xA1F8E8))
            )


def stack(k, art, d, off, width, height, split):
    a, _ = tidal_site(k, d, off)
    frame = 0.82
    wash(art, a, width * 1.64, width * 1.51, 0.55)

    def rock(dx, dy, z, r, outline=1):
        u = width * r * dx
        v = width * r * dy * 0.66
        return a(
            u * math.cos(frame) + v * math.sin(frame),
            v * math.cos(frame) - u * math.sin(frame),
            height * z * outline,
        )

    def section(i, z, r, peak):
        t = math.tau * i / 48
        x = math.cos(t)
        # Main lobe and smaller horn on the split stack. The other has
        # a broad, flatter ridge and a pointed outcrop on the left.
        if split:
            profile = 0.99 - 0.37 * math.exp(-(((x - 0.03) / 0.27) ** 2)) - 0.083 * x - 0.135 * abs(x) ** 6
        else:
            profile = 0.81 + 0.21 * math.exp(-(((x + 0.73) / 0.169) ** 2)) + 0.071 * x
        crown = profile + 0.031 * math.cos(t * 11) + 0.016 * math.sin(t * 19)
        texture = (
            1
            + 0.079 * math.cos(t * 13 + z * 2.48)
            + 0.066 * math.sin(t * 5 - z * 4.35)
            + 0.071 * math.sin(t * 19 + z * 9.56)
        )
        return rock(x, math.sin(t), z, r * texture, (1 - peak) + peak * crown)

    bands = [
        (-0.16, 0.77, 0, WET),
        (0.045, 0.64, 0, WET),
        (0.13, 0.39, 0, DARK),
        (0.23, 0.346, 0, WET),
        (0.32, 0.289, 0, DARK),
        (0.413, 0.39, 0, WET),
        (0.495, 0.61, 0.09, DARK),
        (0.556, 0.841, 0.19, WET),
        (0.62, 0.95, 0.45, REEF),
        (0.73, 1.04, 0.79, LIGHT),
        (0.83, 1.01, 1, REEF),
        (0.89, 0.956, 1, CHALK),
        (1, 0.94, 1, CHALK),
    ]
    for i in range(48):
        for (z, r, m, c), (w, s, n, e) in itertools.pairwise(bands):
            q = section(i, z, r, m), section(i + 1, z, r, m), section(i + 1, w, s, n), section(i, w, s, n)
            shade = (WET, DARK) if (i + round(14 * z)) % 4 == 1 else (c, e)
            tint = shade[0] if (i + round(9 * w)) % 7 == 3 else e
            art.face(q, (shade[0], c, tint, shade[1]))
    for i in range(24):
        q = [section(j, 1, 0.94, 1) for j in (i, i + 1, 47 - i, 48 - i)]
        art.face(q, (LIGHT, CHALK, CHALK, LIGHT))
    # Dark, broken tide line below the broad crown. Wind-scoured pits
    # cluster at the sea-facing lip and the sides of the two uprights.
    for i in range(19):
        t = math.tau * i / 19
        outcrop(
            art,
            a,
            width * 0.73 * math.cos(t),
            width * 0.52 * math.sin(t),
            -0.11,
            k.rng.uniform(0.43, 1.16),
            k.rng.uniform(0.45, 1.08),
            k.rng.uniform(0.49, 0.95),
            i,
            WET,
        )
    for i in range(45):
        for z, r, m in ((0.692, 0.977, 0.667), (0.549, 0.802, 0.22), (0.296, 0.318, 0.02)):
            p = section(i, z, r, m)
            radius = k.rng.uniform(0.094, 0.41)

            def bump(u, v, h, p=p):
                return p[0] + u, p[1] + v, p[2] + h

            outcrop(
                art,
                bump,
                0,
                0,
                -radius,
                radius,
                radius,
                radius * k.rng.uniform(1.54, 2.68),
                i,
                REEF if z > 0.6 else DARK,
            )


def heart_rocks(k, art):
    # Elliptical horizontal rings flare above the water line. Each crown is
    # cut in profile, including the negative space between the taller lobes.
    for d, off, width, height, split in ((8935, 41, 5.67, 8.92, True), (8954, 29, 6.93, 8.09, False)):
        stack(k, art, d, off, width, height, split)
    for d, off, rx, ry in ((8939, 44, 12, 8), (8952, 32, 11, 7), (8979, 41, 4, 9), (9024, 37, 15, 9)):
        a, _ = tidal_site(k, d, off)
        point(art, a, rx, ry, 0.33, REEF)
        whitewater(art, a, rx * 1.15, ry * 1.16)
    # A series of tide pools links the two platforms.
    for j in range(108):
        d = k.rng.uniform(8928, 8984)
        off = 38 - 6 * math.sin((d - 8941) / 11) + k.rng.uniform(-4.6, 6.9)
        a, _ = tidal_site(k, d, off)
        outcrop(
            art,
            a,
            0,
            0,
            -0.28,
            k.rng.uniform(0.37, 1.67),
            k.rng.uniform(0.5, 1.44),
            k.rng.uniform(0.37, 0.96),
            j,
            lin(0x706538),
        )
    # The trail to the beach is much farther from the actual island road.
    # Bring only its last flight of stone steps and middle handrail into view.
    a, h = site(k, 8960)
    descent = (k.road.pos(8960)[2] - 0.52) / 40
    for i in range(40):
        art.box(a(0, 7 + i * 0.34, -i * descent - 0.62), (2.21, 0.36, 0.62), h, CHALK)
        if i % 5 == 0:
            art.tube(a(0, 7 + i * 0.34, -i * descent - 0.21), 0.04, 0.04, 1.17, WHITE, WHITE, 6)
    beam(art, a(0, 7, 0.96), a(0, 20.6, 0.96 - 40 * descent), 0.075, 0.07, WHITE)


def sunshade(art, a, h, x, y, z, tint, folded=False):
    art.tube(a(x, y, z - 0.35), 0.055, 0.042, 2.86, CHALK, WHITE, 8)

    def shade(i, r, high):
        th = i * math.pi / 6
        return a(x + math.cos(th) * r, y + math.sin(th) * r, z + high)

    radius, rise = (0.298, 1.16) if folded else (1.87, 2.17)

    def shadow(i):
        angle = i * math.pi / 6
        return a(
            x + radius * math.cos(angle) - 0.412,
            y + radius * math.sin(angle) + 0.36,
            z + 0.004 - 0.007 * radius * math.sin(angle),
        )

    for i in range(12):
        c = tint if i % 3 else lin(0x1861E8)
        art.face((shade(i, radius, rise), shade(i + 1, radius, rise), a(x, y, z + 2.95)), (c, c, lin(0x448BE7)))
        art.face(
            [shade(j, radius, u) for j, u in ((i, rise - 0.15), (i + 1, rise - 0.15), (i + 1, rise), (i, rise))],
            (c,) * 4,
        )
        if z < 1 and not folded:
            art.face(
                (shadow(i), shadow(i + 1), a(x - 0.412, y + 0.36, z + 0.014)),
                (lin(0xBBAC8D), lin(0xBCA784), lin(0x92846B)),
            )
    for side in (-1, 1):
        x1 = x + side * 0.86
        for edge in [-0.29, 0.29]:
            for leg in [-1, 1]:
                beam(
                    art,
                    a(x1 + edge, y + 0.56 + 0.571 * leg, z - 0.14),
                    a(x1 + edge, y + 0.56 - 0.21 * leg, z + 0.34),
                    0.074,
                    0.074,
                    WHITE,
                )
            art.box(a(x1 + edge, y + 0.56, z + 0.29), (0.071, 1.55, 0.108), h, WHITE)
        art.box(a(x1, y + 0.56, z + 0.31), (0.56, 1.41, 0.072), h, lin(0xB4E2DF))
        beam(art, a(x1, y - 0.09, z + 0.34), a(x1, y - 0.76, z + 0.86), 0.66, 0.094, WHITE)


def coconut(art, a, x, y, z, h, t):
    # The slender trunk leans toward the beach. Fold the leaflets along
    # the midrib to catch light on a different face in each direction.
    nut = lin(0x725229)
    shoot = lin(0x9BBB3C)
    leaf = lin(0x387823)
    underside = lin(0x1F5635)

    def p(f):
        return a(x + 0.199 * h * f * f * math.cos(t), y + 0.199 * h * f * f * math.sin(t), z + h * f)

    for i in range(5):
        beam(
            art, p(i / 5), p((i + 1) / 5), 0.31 - 0.027 * i, 0.29 - 0.023 * i, lin(0x856241 if i % 2 else 0x987B58)
        )
    for j in range(12):
        az = t + j * 2.4
        slope = math.cos(2.01 * j)

        def frond(f, w, az=az, slope=slope):
            mid = p(1)
            length = f * (h * 0.364 - 0.3 * slope)
            wide = w * math.sin(f * math.pi) * h * 0.064
            rise = (0.103 * math.sin(f * math.pi) + 0.123 * f * slope - 0.123 * f * f - 0.021 * abs(w)) * h
            return (
                mid[0] + length * math.cos(az) - wide * math.sin(az),
                mid[1] + length * math.sin(az) + wide * math.cos(az),
                mid[2] + rise,
            )

        for i in range(5):
            for u in (-1, 1):
                q = (frond(i / 5, 0), frond((i + 1) / 5, 0), frond((i + 1) / 5, u), frond(i / 5, u))[::u]
                art.face(q, (leaf, leaf, shoot, shoot) if slope > 0 else (underside, underside, leaf, leaf))
                art.face(q[::-1], (leaf, leaf, underside, underside))
    for j in range(3):
        top = p(0.965)
        art.tube(
            (top[0] + 0.17 * math.cos(2 * j), top[1] + 0.17 * math.sin(2 * j), top[2] - 0.19),
            0.143,
            0.112,
            0.34,
            nut,
            shoot,
            6,
            shoot,
        )


def resort(k, art, a, h):
    # Shallow pool and alternating white and blue cabanas on the
    # peninsula. Leave the sightline to the stepped roof open.
    for i in range(60):

        def edge(j, rx, ry, z):
            u = math.tau * j / 60
            return a(-34 + rx * math.cos(u) + 2.41 * math.cos(2 * u), ry * math.sin(u), z)

        for x, y, u, v, tint, z in ((11, 22, 8, 19, lin(0xDFB97F), 7.24), (8, 19, 7.22, 18.22, WHITE, 7.26)):
            art.face((edge(i, x, y, z), edge(i + 1, x, y, z), edge(i + 1, u, v, z), edge(i, u, v, z)), (tint,) * 4)
        art.face(
            (edge(i, 7.22, 18.22, 7.26), edge(i + 1, 7.22, 18.22, 7.26), a(-34, 0, 7.26)),
            (lin(0x4FCCCF), lin(0x4FCCCF), lin(0x159EE1)),
        )
    for i in range(7):
        sunshade(art, a, h, -42 + 1.5 * math.cos(i * 1.12), 5.72 * (i - 3), 7.29, WHITE if i % 2 else BLUE)
    for side in [-1, 1]:
        for i in range(7):
            coconut(
                art,
                a,
                -27 + i * 6 + 2 * math.cos(i),
                side * (35 + 3.6 * math.sin(i)),
                6.97,
                8.9 + 1.87 * math.cos(i + side),
                i * 2.6,
            )
        for i in range(21):
            t = math.pi * 0.5 + i * 0.074
            c = math.cos(t) * 35.45
            s = math.sin(t) * 45.5 * side
            outcrop(art, a, c, s, 6.81, 2.6, 2.3, k.rng.uniform(1.03, 3.4), i, lin(0x4A872D))
    for i in range(81):
        t = math.pi * 0.5 + i * 0.044
        c = math.cos(t) * 64
        s = math.sin(t) * 67
        outcrop(art, a, c, s, -0.43, 3.72, 3.84, k.rng.uniform(1.08, 5.46), i, LIGHT)
    wash(art, a, 69, 74, 0.89)


def cabana(art, a, h, tint):
    for dx in (-1, 1):
        for dy in (-1, 1):
            art.tube(a(dx * 2.05, dy * 1.78, 0.5), 0.035, 0.03, 2.51, WHITE, WHITE, 5)
        art.box(a(dx * 2.05, 0, 2.99), (0.15, 3.92, 0.159), h, tint)
        art.box(a(0, dx * 1.88, 2.99), (4.31, 0.15, 0.159), h, tint)
    q = [a(x * 2.16, y * 1.94, 3.14) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]
    for i in range(4):
        c = WHITE if i % 2 else tint
        art.face((q[i], q[i + 1], a(0, 0, 4.31)), (c, c, WHITE))
    art.box(a(0, -0.35, 0.41), (3.16, 0.76, 0.82), h, lin(0x8F7058))
    art.box(a(0, -0.35, 1.19), (3.29, 0.88, 0.206), h, WHITE)
    for i in range(4):
        art.box(a(i * 0.69 - 1, 0.64, 0.54), (0.416, 0.48, 0.48), h, tint)


def kayak(art, a, x, y, z, tint):
    def rib(i, r, h):
        t = math.tau * i / 14
        return a(x + 2.46 * r * math.cos(t), y + 0.416 * r * math.sin(t), z + h + 0.173 * math.cos(t) ** 4)

    for i in range(14):
        art.face(
            (rib(i, 0.73, 0.028), rib(i + 1, 0.73, 0.028), rib(i + 1, 1, 0.28), rib(i, 1, 0.28)),
            (DARK, DARK, tint, tint),
        )
        art.face((rib(i, 1, 0.28), rib(i + 1, 1, 0.28), rib(i + 1, 0.45, 0.27), rib(i, 0.45, 0.27)), (tint,) * 4)
        art.face((rib(i, 0.45, 0.27), rib(i + 1, 0.45, 0.27), a(x, y, z + 0.136)), (WET,) * 3)
    beam(art, a(x + 0.86, y + 0.33, z + 0.35), a(x - 0.86, y - 0.35, z + 0.35), 0.047, 0.085, CHALK)


def hotel(k, art):
    # The ends of the arc step back one bay with each storey.
    a, h = tidal_site(k, 11990, 102)
    point(art, a, 68, 72, 7.13, lin(0x417837))
    resort(k, art, a, h)
    for i in range(-13, 14):
        angle = i * 0.054
        x, y = -17 + 53 * (1 - math.cos(angle)), 53 * math.sin(angle)
        yaw = h - angle
        floors = min(8, 15 - abs(i))
        art.box(a(x, y, 5), (15, 3.11, floors * 3.13 + 3.42), yaw, WHITE)
        for j in range(floors):
            z = 8.23 + 3.13 * j
            cx, cy = x - 7.54 * math.cos(angle), y + 7.54 * math.sin(angle)
            art.box(a(cx, cy, z), (0.29, 2.88, 2.31), yaw, lin(0x224653))
            art.box(a(cx, cy, z + 0.37), (2.7, 3.19, 0.47), yaw, WHITE)
            art.box(a(cx, cy, z + 1.09), (2.77, 3.19, 0.083), yaw, WHITE)
            art.box(a(cx, cy, z + 1.26), (0.36, 0.09, 1.12), yaw, WHITE)
    for side in (-1, 1):
        art.box(a(-11, side * 14, 31.1), (4.66, 4.56, 4.21), h, WHITE)
        art.tube(a(-12, side * 9, 32.49), 0.069, 0.05, 9.81, WHITE, WHITE, 6)
    art.box(a(-14, 0, 32), (4, 13, 2.7), h, SEA)
    for i in range(-5, 6):
        art.box(a(-14, i * 1.34, 32.12), (4.71, 0.28, 2.84), h, WHITE)


def beach(k, art):
    hotel(k, art)
    for j in range(15):
        d = 11826 + j * 5.88
        y = 35 + 5.42 * math.sin(j * 0.207)
        a, h = tidal_site(k, d, y)
        # Sand falls about 17 cm between the first dry shelf and the surf.
        z = 0.751 - 0.17 * (y - 21) / (20 + 7 * math.cos((d - 11868) / 46))
        sunshade(art, a, h, 0, 0, z, BLUE)
        if j % 3:
            sunshade(art, a, h, 2.39, -5.3, z + 0.039, lin(0x0655B9), j in {2, 5, 8, 10, 11})

    # A fine line of wash follows the actual crescent.
    def froth(d, w):
        a, _ = tidal_site(k, d, 42 + 7 * math.cos((d - 11868) / 46))
        return a(0, w + 0.31 * math.sin(d * 1.81), 0.086)

    for d in range(11803, 11935):
        if math.sin(d * 0.81) > 0.71:
            continue
        y = 1.31 + 0.7 * math.sin(d * 0.47)
        art.face(
            (froth(d, y - 0.29), froth(d + 1, y - 0.198), froth(d + 1, y), froth(d, y)),
            (FOAM, FOAM, lin(0x89D6D2), lin(0x97DACA)),
        )
    for i in range(4):
        a, h = tidal_site(k, 11859 + 5.25 * i, 26)
        cabana(art, a, h, BLUE if i % 2 else lin(0x028EAF))
    for i, colour in enumerate((RED, lin(0xF79617), lin(0xFFC926), lin(0xFC7510))):
        a, h = tidal_site(k, 11832 + i * 3.88, 41.7 + i)
        kayak(art, a, 0, 0, 0.59, colour)
    for d, off in (
        (11805, 22),
        (11810, 22.1),
        (11827, 23),
        (11838, 23.8),
        (11843, 24),
        (11853, 23.2),
        (11891, 23),
        (11900, 26),
        (11908, 26),
    ):
        a, h = tidal_site(k, d, off)
        coconut(art, a, 0, 0, 0.48, k.rng.uniform(6.12, 9.02), d * 0.45)
    a, h = tidal_site(k, 11859, 43.4)
    for side in (-1, 1):
        for sign in (-1, 1):
            beam(art, a(side * 0.92, sign * 0.91, 0.47), a(side * 0.7, sign * 0.72, 4.6), 0.093, 0.089, WHITE)
            beam(art, a(side * 0.69, sign * 0.72, 3.4), a(side * 0.67, sign * 0.74, 5.61), 0.091, 0.09, WHITE)
    art.box(a(0, 0, 3.3), (2.32, 2.62, 0.28), h, WHITE)
    art.box(a(0, 0, 5.56), (2.89, 3.06, 0.24), h, BLUE)
    art.box(a(0, 0, 4.39), (1.86, 1.92, 0.22), h, RED)
    for j in range(14):

        def ring(i):
            return a(-1.198, 0.53 * math.cos(i * math.pi / 7), 3.483 + 0.54 * math.sin(i * math.pi / 7))

        beam(art, ring(j), ring(j + 1), 0.168, 0.171, WHITE if j % 4 == 1 else RED)
    for i in range(9):
        art.box(a(0.95, 0, 0.69 + i * 0.3), (0.08, 1.71, 0.073), h, WHITE)
    # The swimming enclosure ends before the trike channel.
    last = None
    for i in range(33):
        p = tidal_site(k, 11817 + 3 * i, 58)[0](0, 0, 0.134)
        if last is not None:
            beam(art, last, p, 0.045, 0.035, SEA)
        art.tube(p, 0.227, 0.17, 0.22, RED, WHITE, 7, WHITE)
        last = p


def manzamo(k, art):
    # Looking almost across the water. The headland reaches out toward the
    # rider's left. Close the gap under the arch with a dark intertidal shelf.
    a, _ = tidal_site(k, 16242, 43)

    def local(t, across, z):
        return a(-t * 0.51 - across * 0.86, t * 0.86 - across * 0.51, z)

    rock = [
        (-32, 0, 13.68, 11),
        (-27, 0, 14.11, 13),
        (-18, 0, 15.2, 11),
        (-12, 0, 15.7, 9.7),
        (-7, 2.9, 15.45, 8.1),
        (-7.6, 6.6, 15.11, 7.1),
        (-5.6, 9.32, 15.2, 6.9),
        (-3.42, 10.7, 15.1, 6.56),
        (-1, 10.91, 15.21, 6.31),
        (2.92, 10.47, 14.68, 5.71),
        (6.19, 8.62, 14.11, 5.3),
        (7.56, 6.29, 13.88, 4.56),
        (8.51, 3.82, 13.49, 4.22),
        (9.21, 1.29, 12.47, 3.84),
        (10.81, 1.2, 11.87, 3.3),
        (12.41, 1.17, 11.12, 2.3),
    ]
    # Subdivide the long, nearly vertical walls into flutes. Carry each
    # floor and crest through every ring so the opening stays watertight.
    ribs = []
    for start, end in itertools.pairwise(rock):
        count = max(2, round(1.23 * math.hypot(end[0] - start[0], end[1] - start[1])))
        for i in range(count):
            t, b, v, r = (x + (y - x) * i / count for x, y in zip(start, end, strict=True))
            ribs.append((t, b, v + 0.223 * math.sin(t * 3.72), r + 0.514 * math.cos(t * 2.36)))
    ribs.append(rock[-1])
    for (t, b, v, r), (u, c, w, s) in itertools.pairwise(ribs):

        def flank(x, z, crest, width, side, f):
            ledge = (
                0.386 * math.sin(x * 1.256 + f * 6.53)
                + 0.492 * math.cos(x * 1.684 - f * 12)
                + 0.423 * math.cos(2.54 * x + f * 8.86)
            )
            return local(x, (width + ledge) * side, z + (crest - z) * f)

        for side in (-1, 1):
            levels = (
                (0, WET),
                (0.084, WET),
                (0.155, DARK),
                (0.231, LIGHT),
                (0.281, REEF),
                (0.353, DARK),
                (0.426, REEF),
                (0.58, LIGHT),
                (0.632, DARK),
                (0.745, REEF),
                (0.814, LIGHT),
                (0.927, CHALK),
                (0.959, REEF),
                (1, CHALK),
            )
            for (i, lo), (j, hi) in itertools.pairwise(levels):
                pts = (
                    flank(t, b, v, r, side, i),
                    flank(u, c, w, s, side, i),
                    flank(u, c, w, s, side, j),
                    flank(t, b, v, r, side, j),
                )
                c1 = lo if math.cos(5.57 * t + i * 21) > 0.014 else hi
                c2 = hi if math.sin(t * 1.23 + j * 32) > 0.27 else lo
                art.face(pts if side < 0 else (pts[1], pts[0], pts[3], pts[2]), (c1, lo, c2, hi))
                if -24 < t < 8 and i > 0.39 and k.rng.random() < 0.24:
                    x1, y1, z1 = pts[0]

                    def lump(x, y, z, x1=x1, y1=y1, z1=z1):
                        return x + x1, y + y1, z + z1

                    # Shallow lips of shell limestone rather than boulders
                    # stuck to the face. Keep the dark fissure at the foot.
                    size = k.rng.uniform(0.113, 0.376)
                    art.tube(lump(0, 0, -size * 0.58), size * 0.72, size, size, DARK, c1, 5, LIGHT)
        for f, tint in ((0, WET), (1, GRASS if t < -1 else LIGHT)):
            art.face(
                (
                    flank(t, b, v, r, -1, f),
                    flank(u, c, w, s, -1, f),
                    flank(u, c, w, s, 1, f),
                    flank(t, b, v, r, 1, f),
                )[:: 1 if f else -1],
                (tint,) * 4,
            )
    for t, b, v, r in (ribs[0], ribs[-1]):
        art.face(
            tuple(flank(t, b, v, r, q, i) for q, i in ((-1, 0), (1, 0), (1, 1), (-1, 1)))[:: 1 if t > 0 else -1],
            (DARK,) * 4,
        )
    point(art, local, 21, 9, 1.391, DARK)
    wash(art, local, 24, 13, 1.63)
    for x in range(-18, 17, 2):
        d = k.rng.uniform(-2, 2)
        for side in (-1, 1):
            p = local(x, side * (7.9 + d), -0.6)
            art.tube(p, 2.21, 1.82, k.rng.uniform(1.08, 2.2), WET, REEF, 7, DARK)
    for i in range(132):
        x = k.rng.uniform(-19, 20)
        y = (-1 if i % 2 else 1) * k.rng.uniform(1.4, 12.3)
        outcrop(
            art,
            local,
            x,
            y,
            -0.33,
            k.rng.uniform(0.67, 1.72),
            k.rng.uniform(0.93, 2.04),
            k.rng.uniform(0.68, 2.24),
            i,
            REEF if i % 3 else WET,
        )
    # A broken grassy rim over the rough limestone. Larger inland blocks
    # connect the cliff to the visitor path instead of a bare cut edge.
    for i in range(42):
        x = k.rng.uniform(-26, -9)
        offset = k.rng.uniform(-8, 6)
        size = k.rng.uniform(0.67, 1.42)
        outcrop(art, local, x, offset, 13.36, size * 1.84, size * 1.63, k.rng.uniform(1.26, 2.32), i, GRASS)
    for i in range(16):
        x = k.rng.uniform(-32, -21.8)
        offset = k.rng.uniform(-8, 8)
        outcrop(art, local, x, offset, -1.06, 5.57, 4.42, k.rng.uniform(11.96, 15), i, GRASS)
    # The grass lookout has red pavement, stone posts and a single rope.
    last = None
    for d in range(16150, 16293, 4):
        a, _h = site(k, d, 9.2)
        p = a(0, 0.98, 0.81)
        if last is not None:
            beam(art, last, p, 0.044, 0.044, lin(0xDFCBAF))
        last = p
        art.tube(a(0, 0.98, -0.33), 0.087, 0.078, 1.29, LIGHT, CHALK, 6, CHALK)
        beam(art, k.road.pos(d, 9.2, -0.13), k.road.pos(d + 4, 9.2, -0.13), 1.94, 0.19, lin(0xB57048))
        for side in (-1, 1):
            edge = 9.2 + 0.994 * side
            beam(art, k.road.pos(d, edge, -0.088), k.road.pos(d + 4, edge, -0.088), 0.088, 0.142, lin(0xBEB699))
        for j in range(14):
            x = 3.71 * k.rng.random()
            y = 1.31 + 0.25 * k.rng.random() + 0.15 * math.cos(x * 6 + d)
            c = lin(0x427239 if j % 3 else 0x619D38)
            for blade in range(6):
                w = k.rng.uniform(0.026, 0.062)
                dx = k.rng.uniform(-0.2, 0.2)
                top = a(x + dx * 1.61, y + 0.083 * math.cos(blade), k.rng.uniform(0.01, 0.162))
                art.face((a(x + dx - w, y, -0.219), a(x + dx + w, y, -0.219), top), (c, c, lin(0x9FB03C)))
