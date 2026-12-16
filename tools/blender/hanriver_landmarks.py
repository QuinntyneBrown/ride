"""Landmarks on the evening ride along the Hangang. All distances here are metres."""

import itertools
import math
import random

from mathutils import Vector
from worldkit import Painted, lin


def dusk(x, y, z, _azimuth, _haze):
    """A thin apricot band over the hills, turning cobalt overhead."""
    # Small purple variations follow the azimuth without a seam behind the camera.
    stops = [
        (-0.08, 0xF09E83),
        (0.007, 0xF79981),
        (0.039, 0xD37994),
        (0.077, 0x975F99),
        (0.13, 0x525090),
        (0.23, 0x223880),
        (0.38, 0x101E54),
        (0.8, 0x101538),
        (1.1, 0x0D112B),
    ]
    h = z + 0.01 * math.sin(x * 16 + y * 7) * (1 - z * z)
    for (bottom, c), (top, d) in itertools.pairwise(stops):
        if h <= top:
            t = max(0, min(1, (h - bottom) / (top - bottom)))
            return tuple(u + (v - u) * t for u, v in zip(lin(c), lin(d)))
    return lin(0x0D112B)


def part(kit, material, name):
    mesh = Painted(kit, material)
    mesh.b.name = name
    return mesh


def bar(mesh, a, b, radius, colour, sides=5):
    """A round spar between two anchors, with a light and a dark side."""
    a, b = Vector(a), Vector(b)
    axis = (b - a).normalized()
    d = axis.orthogonal().normalized() * radius
    e = axis.cross(d)
    for i in range(sides):
        u, v = math.tau * i / sides, math.tau * (i + 1) / sides
        p = d * math.cos(u) + e * math.sin(u)
        q = d * math.cos(v) + e * math.sin(v)
        c = lin(colour)
        shade = 0.8 + math.sin(u) * 0.2
        mesh.face((a + p, a + q, b + q, b + p), ((*[x * shade for x in c[:3]], 1),) * 4)


def box(mesh, x, y, z, w, d, h, colour):
    mesh.box((x, y, z), (w, d, h), 0, lin(colour))


def ring(mesh, x, y, z, r, r2, h, colour, sides=20):
    base = lin(colour)
    mesh.tube((x, y, z), r, r2, h, base, base, sides, base)


def mountains(city):
    """Three overlapping layers behind the opposite bank."""
    for level, base, shade, peak in (
        (0, 230, 0x514A75, 0x875B85),
        (1, 139, 0x433961, 0x524479),
        (2, 73, 0x1C2143, 0x35345C),
    ):

        def ridge(i, level=level, base=base):
            x = i * 81
            h = base * (
                0.88
                + 0.34 * math.sin(0.31 * i + level * 8)
                + 0.26 * math.sin(0.155 * i - 2 * level)
                + 0.13 * math.cos(i * 1.43)
            )
            y = 2060 - level * 330
            return (x, y, 0), (x, y, h)

        for j in range(-15, 184):
            a, b = ridge(j)
            c, d = ridge(j + 1)
            city.face((a, c, d, b), (lin(shade), lin(shade), lin(peak), lin(peak)))
    # Continuous granite embankment under the windows, not distant floating boxes.
    box(city, 5700, 970, -1, 13500, 110, 8, 0x303756)


def seouldal(kit, city):
    """Yeouido's tethered gas balloon: fabric gores, hanging deck and mooring line."""
    balloon = part(kit, "sail", "Seouldal")
    cable = part(kit, "dark", "SeoulCable")
    x, y, z = 358, 324, 68
    # Compressed opposite shore. Keep the anchor inside the park.
    ring(city, x, y, -1, 77, 69, 4.5, 0x252944, 28)
    ring(city, x, y, 3, 69, 66, 0.9, 0x58838C, 28)
    ring(city, x, y, 3.9, 9, 8, 0.55, 0xFFC35E)
    ring(city, x, y, 4.4, 6, 5, 1.2, 0x43546C)
    basket = z - 25
    bar(cable, (x, y, 5.5), (x, y, basket), 0.24, 0xB6ADD1)
    ring(balloon, x, y, basket, 4.25, 4.35, 0.59, 0x263557)
    ring(balloon, x, y, basket + 0.6, 4.35, 4.35, 0.47, 0xFFE383)
    ring(balloon, x, y, basket + 1.4, 4.35, 4.4, 0.26, 0xDCBF92)
    for j in range(14):
        a = j * math.tau / 14
        u, v = math.cos(a), math.sin(a)
        bar(
            balloon,
            (x + 4.3 * u, y + 4.3 * v, basket + 0.7),
            (x + 12 * u, y + 12 * v, z - 7.8),
            0.064,
            0x91858C,
            4,
        )

    shades = (0xFA892C, 0xFFB133, 0xFFE692, 0xFFF7D2, 0xFFF4CB, 0xFFE7A6, 0xFFC252)

    def point(i, j):
        a = j * math.tau / 24
        t = math.pi * (i - 3) / 7
        r = 14 * math.cos(t)
        return (x + r * math.cos(a), y + r * math.sin(a), z + 14.5 * math.sin(t))

    for j in range(24):
        gain = 0.88 if j % 2 else 1
        for i in range(6):
            lo, hi = lin(shades[i]), lin(shades[i + 1])
            lo = tuple(c * gain for c in lo[:3]) + (1,)
            hi = tuple(c * gain for c in hi[:3]) + (1,)
            balloon.face((point(i, j), point(i, j + 1), point(i + 1, j + 1), point(i + 1, j)), (lo, lo, hi, hi))
        balloon.face((point(6, j), point(6, j + 1), (x, y, z + 14.5)), (lin(0xFFD388),) * 3)
        balloon.face((point(0, j), point(0, j + 1), (x, y, z - 14.5)), (lin(0xF29837),) * 3)


def floating_stage(kit, city, reflection, x, y):
    """Silver ribs divide the luminous triangles of Yeouido's riverside amphitheatre."""
    shell = part(kit, "sail-pink", "WaterStage")
    ring(city, x, y, -0.34, 21, 21, 1.15, 0x213354, 32)
    ring(shell, x, y, 0.84, 21, 21.2, 0.32, 0x4BE1FF, 32)
    ring(city, x, y, 1.16, 21.3, 20.9, 0.47, 0xAAAADE, 32)
    shades = [0x8B6BFC, 0x9B97FF, 0xAC6AE0, 0xB3D3FF, 0x00C2ED, 0xD567B4, 0xFFC27E]

    def point(i, j):
        a = (j + 0.5 * (i % 2)) * math.tau / 16
        t = i * math.pi / 12
        r = 16.3 * math.cos(t)
        return (x + r * math.cos(a), y + r * math.sin(a), 1.64 + 15.6 * math.sin(t))

    for i in range(6):
        for j in range(16):
            a, b, c, d = point(i, j), point(i, j + 1), point(i + 1, j + 1), point(i + 1, j)
            for v, face in enumerate(((a, b, d), (b, c, d))):
                if v and i == 5:
                    continue
                colour = shades[(i + j // 3 + v) % len(shades)]
                shell.face(face, (lin(colour),) * 3)
            if i > 0:
                bar(city, a, b, 0.071, 0xBBC3F7, 4)
            bar(city, a, d, 0.1, 0xD2D8F5, 4)
    for side in (-1, 1):
        for j in range(11):
            px, py = x + 0.63 * side * (j * 2 + 21), y - 0.78 * side * (j * 2 + 21)
            h = 2.8 + 5.8 * math.sin(j * 0.28) ** 2
            for u in range(7):

                def curve(q, g, px=px, py=py, h=h):
                    return (px - 6 * q + g, py - 5 * q - g, 0.04 + 4 * h * q * (1 - q))

                a, b = u / 7, (u + 1) / 7
                shell.face(
                    (curve(a, -0.14), curve(a, 0.14), curve(b, 0.14), curve(b, -0.14)),
                    (lin(0x73F5FF if u < 4 else 0x578CFF),) * 4,
                )
        for j in range(11):
            start = (x + side * j * 3, y - 0.9 * side * j * 3)
            reflection(start, (x - 43 + side * j * 2, start[1] - 12), shades[(j + 1) % 7], 20)


def water_bus(kit, x, y):
    """Hangang Bus. Two shallow bows, low saloon and a continuous strip of glazing."""
    hull = part(kit, "whitewash", "HangangBus")
    yaw = 0.39
    c, s = math.cos(yaw), math.sin(yaw)

    def at(u, v, z):
        return (x + c * u - s * v, y + s * u + c * v, z)

    def slab(u, v, z, l, w, h, colour):
        hull.box(at(u, v, z), (l, w, h), yaw, lin(colour))

    for side in (-1, 1):
        # Hard chine hull: stem and stern narrow towards the water.
        cross = [(-16, 0.13), (-11, 1.26), (10, 1.42), (14, 1.02), (16, 0.4)]
        for (a, lo), (b, hi) in itertools.pairwise(cross):
            for k in (-1, 1):

                def corner(u, r, z, side=side, k=k):
                    return at(u, side * 3.24 + k * r * (0.82 + z * 0.19), z)

                for z, up, col in ((-0.3, 0.45, 0x175682), (0.45, 0.68, 0x2EC7C8), (0.68, 1.12, 0xDBECFA)):
                    hull.face(
                        (corner(a, lo, z), corner(a, lo, up), corner(b, hi, up), corner(b, hi, z)),
                        (lin(col),) * 4,
                    )
        for i in range(11):
            p = 2.2 * i
            a = at(15 - p, side * (4.4 + p * 0.22), 0.12)
            b = at(13.6 - p, side * (5.0 + p * 0.22), 0.14)
            bar(hull, a, b, 0.15, 0x8BCEF1, 4)
    slab(0, 0, 1.08, 30, 9.45, 0.48, 0xE3F9FC)
    slab(0.65, 0, 1.55, 25, 8.3, 2.4, 0x11263E)
    slab(0.65, 0, 3.93, 26, 8.95, 0.3, 0xEBFCF4)
    slab(2, 0, 4.2, 19, 7.85, 0.23, 0x268ABB)
    slab(-8, 0, 4.46, 2.1, 1.72, 0.24, 0xD1F7E8)
    for side in (-1, 1):
        slab(0.65, side * 4.18, 1.57, 25.15, 0.12, 0.58, 0x00A0C4)
        slab(0.65, side * 4.18, 2.15, 25.15, 0.14, 0.23, 0xF0FFFF)
        for i in range(13):
            slab(-10.86 + i * 1.9, side * 4.17, 2.49, 1.69, 0.08, 1.19, 0x92EAFE if i % 5 else 0xFFDB98)
            slab(-10.86 + i * 1.9, side * 4.23, 2.47, 1.73, 0.07, 0.34, 0x266591)
        for i in range(3):
            slab(side * 12.52 + 0.65, i * 2.63 - 2.63, 2.49, 0.12, 2.3, 1.23, 0xFFD080)
        slab(side * 12.52 + 0.65, 0, 2.06, 0.13, 8.44, 0.24, 0x00BBC6)
        slab(side * 14.45, 0, 1.56, 0.14, 8.64, 0.56, 0xD5F9FD)
        slab(-6, side * 3.77, 4.39, 0.22, 0.21, 0.99, 0xAECDED)
        slab(-6, side * 3.77, 5.36, 0.4, 0.4, 0.27, 0xFF6D38 if side > 0 else 0x00FFBA)
    bar(hull, at(7, 0, 4.3), at(7, 0, 5.9), 0.108, 0xDFE7FF)
    slab(7, 0, 5.72, 0.27, 1.46, 0.14, 0xFFFFFF)


def wish_boats(kit, x, y):
    """Warm floating paper boats near the promenade. Alternate folded sides catch the light."""
    boats = part(kit, "bulb", "WishBoats")
    rng = random.Random(94)
    for i in range(28):
        u = x + i * 0.83 + rng.uniform(-1.2, 1.2)
        v = y + 5 * math.cos(0.64 * i) + rng.uniform(0, 7)
        col = rng.choice([0xFF7D27, 0xF7615B, 0xFF612A, 0xFFC35D])
        anchor = (u, v, 0.18)
        for side in (-1, 1):
            bow = (u - 0.68, v + 1.52, 0.9)
            stern = (u + 0.68, v - 1.52, 0.9)
            seam = (u + 0.56 * side, v + 0.37 * side, 0.46)
            sail = (u, v, 1.74)
            for a, b in ((bow, seam), (seam, stern)):
                boats.face((a, anchor, b), (lin(col), lin(0x9F3430), lin(col)))
                boats.face((a, b, sail), (lin(col), lin(col), lin(0xFFFCD6)))
            bar(boats, bow, seam, 0.03, 0xFFFEB7, 4)
            bar(boats, seam, stern, 0.03, 0xFFFEB7, 4)
        if i % 3 == 0:
            bar(boats, (u, v, 0.42), (u, v, 2.63), 0.043, 0x703C47)
            ring(boats, u, v, 2.15, 0.44, 0.44, 0.72, col, 9)
            ring(boats, u, v, 2.35, 0.452, 0.452, 0.26, 0xFFECA2, 9)
            ring(boats, u, v, 2.86, 0.45, 0.21, 0.11, 0xA5552A, 9)
        for j in range(5):
            box(boats, u - j * 0.51, v - j * 0.12, 0.058, 0.27, 0.37, 0.006, 0xA35435 if j % 2 else 0xCB793D)


def tower_light(kit, tower, x, y, top):
    beacon = part(kit, "lamp-red", "TowerSignal")
    for i in range(3):
        ring(beacon, x, y, top - 11 * i, 4.25 if not i else 2.4, 2.83, 5.72, 0xFF2462)
    for j in range(10):
        a = math.tau * j / 10
        for z, h in ((top - 61, 13), (top - 42, 7)):
            bar(
                tower,
                (x + 8 * math.cos(a), y + 8 * math.sin(a), z),
                (x + 8 * math.cos(a), y + 8 * math.sin(a), z + h),
                0.49,
                0xEC98FF,
            )


def night_market(city, reflection):
    """Dense apartment bands at the foot of the far hills, with pockets of reflected colour."""
    rng = random.Random(195)
    for i in range(215):
        x = 130 + i * 46
        y = 900 + 143 * rng.random()
        h = rng.choice([23, 31, 40, 53, 78, 116])
        w = rng.uniform(21, 40)
        base = rng.choice([0x38446A, 0x142B56, 0x112247, 0x2B2B56])
        box(city, x, y, 1, w, 28, h, base)
        if i % 3:
            box(city, x, y, h + 1, 0.56 * w, 17, 4, base)
        warm = rng.random() > 0.38
        for j in range(7, h - 1, 6):
            for offset in (-1, 0, 1):
                if rng.random() < 0.35:
                    continue
                tint = rng.choice([0xFDE69F, 0xFF943D, 0xF7B889] if warm else [0x43C0F5, 0xCAF6FF, 0x8C90FF])
                u = x + offset * w * 0.28
                city.panel((u, y), (1, 0), (0, -1), -w * 0.078, w * 0.078, j, j + 1.97, 14.48, lin(tint))
        if i % 4 == 0:
            reflection((x, y - 17), (x - 148, y - 165), 0xD47751 if warm else 0x4099DA, 21)


def river_landmarks(kit, city, tower, reflection, path):
    mountains(city)
    night_market(city, reflection)
    seouldal(kit, city)
    floating_stage(kit, city, reflection, *path(1590, 68))
    water_bus(kit, 2997, -7)
    wish_boats(kit, 8252, -70)
    tower_light(kit, tower, 8210, 1320, 323)


def picnic_nights(k, art, lights, frame):
    """Low summer shades, striped mats, paper lanterns and meals on the inland lawns."""
    rng = random.Random(298)
    fabrics = [(0xFFB05C, 0xA03627), (0x79DCDD, 0x21648F), (0xFF607F, 0x9A2672), (0xA283F1, 0x71308D)]
    for anchor in (80, 1480, 3020, 4620, 6390, 8450):
        # Keep the lower edge of the first shade above the bench backs in the foreground.
        for n in range(8):
            at, a = frame(anchor + 10 + n * 7.2, -13.8 if n % 2 == 0 else -18, 1.13 + rng.uniform(-0.21, 0.25))
            bright, shade = fabrics[(n + anchor // 10) % 4]
            deck, roof = 1.4, 2.14
            art.box(at(0.92, 0, 0.012), (3.25, 2.83, 0.058), a, lin(shade))
            for v in (-1.28, -1.15, 1.15, 1.28):
                art.box(at(0.89, v, 0.073), (3.2, 0.061, 0.008), a, lin(bright))
            for sign in (-1, 1):
                bar(art, at(0, 0, roof), at(0, sign * 1.57, 0.03), 0.041, 0xEBE6D7)
                bar(art, at(0, 0, roof), at(1.24, sign * 1.36, deck), 0.035, 0xDECFB8)
                bar(art, at(1.24, sign * 1.36, deck), at(1.61, sign * 1.62, 0.02), 0.036, 0xEBDABE)
                art.face(
                    (at(-1.21, sign * 1.34, 0), at(-1.2, 0, 1.35), at(0, 0, roof), at(0, sign * 1.57, 0.05)),
                    (lin(shade), lin(bright), lin(bright), lin(shade)),
                )
                art.face(
                    (at(0, sign * 1.57, 0.05), at(0, 0, roof), at(1.24, sign * 1.36, deck)),
                    (lin(shade), lin(bright), lin(bright)),
                )
            art.face((at(0, 0, roof), at(1.24, -1.36, deck), at(1.24, 1.36, deck)), (lin(bright),) * 3)
            bar(art, at(0, 0, roof), at(0.02, 0, 1.57), 0.014, 0x34515F)
            ring(lights, *at(0.02, 0, 1.29), 0.146, 0.103, 0.32, 0xFFD984, 10)
            if n % 3 == 0:
                k.halo(at(0.02, 0, 1.49), "bulb")
            k.light(at(0.02, 0, 1.49), "bulb", 4.2, 0.91)
            art.box(at(1.9, 0.7, 0.095), (0.54, 0.32, 0.23), a, lin(0xCC7845))
            art.box(at(1.9, 0.7, 0.335), (0.55, 0.34, 0.06), a, lin(0xFFF9D0))
            for m in range(3):
                ring(art, *at(1.9, -0.25 - m * 0.21, 0.07), 0.07, 0.09, 0.16, 0xFFA363, 8)
            # Suspended earthen-coloured festoon between timber posts.
        for j in range(6):
            d = anchor + 9 + j * 10

            def bulb(t, d=d):
                locate, _ = frame(d + 10 * t, -10.6)
                return locate(0, 0, 4.4 - 2.9 * t * (1 - t))

            if j == 0:
                locate, _ = frame(d, -10.6)
                bar(art, locate(0, 0, -0.07), bulb(0), 0.065, 0x805852)
            locate, _ = frame(d + 10, -10.6)
            bar(art, locate(0, 0, -0.07), bulb(1), 0.065, 0x805852)
            for i in range(9):
                bar(art, bulb(i / 9), bulb((i + 1) / 9), 0.014, 0x43384A)
                x, y, z = bulb(i / 9)
                ring(lights, x, y, z - 0.28, 0.112, 0.115, 0.26, (0xFFD97F, 0xF26BA4, 0x5EC7E8)[i % 3], 8)
                if i == 2:
                    k.halo((x, y, z - 0.15), "lamp-red" if j % 3 == 0 else "bulb")
