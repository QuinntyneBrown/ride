"""Saddle Road junction, lava, bunchgrass and māmane woodland."""

import math

from bondi import beam, words
from iten_landmarks import picture, pictured, site
from worldkit import lin


def junction(k, art):
    a, h = site(k, 101, -7.15)
    white = lin(0xFFFAFA)
    for v in (-1.73, 0, 1.73):
        art.box(a(0, v, -0.57), (0.144, 0.153, 4.12), h, lin(0x89969B))
    art.box(a(0, 0, 1.157), (0.19, 4.57, 2.34), h, white)
    art.box(a(-0.071, 0, 1.217), (0.108, 4.427, 2.213), h, lin(0x063797))
    right = (math.sin(h), -math.cos(h), 0)
    for z, caption, scale in [
        (2.83, "MAUNAKEA", 0.548),
        (2.27, "VISITOR INFORMATION", 0.347),
        (1.82, "STATION", 0.354),
    ]:
        words(art, caption, a(-0.165, 0, z), right, (0, 0, 1), scale, 4.05, 0xFFFDF0)
    beam(art, a(-0.16, 0, 1.346), a(-0.16, 0, 1.692), 0.047, 0.067, white)
    for side in (-1, 1):
        beam(art, a(-0.16, 0.133 * side, 1.548), a(-0.16, 0, 1.713), 0.051, 0.059, white)
    for d in (95, 97, 100, 104, 107):
        a, h = site(k, d, 4.76)
        art.tube(a(0, 0, -0.34), 0.142, 0.065, 1.021, lin(0xFA5A0F), lin(0xFF9A21), 7)
        art.tube(a(0, 0, 0.342), 0.101, 0.088, 0.103, white, white, 7, white)
    for d in range(21, 8390, 56):
        for side in (-1, 1):
            a, h = site(k, d, side * 4.36)
            art.box(a(0, 0, -0.31), (0.085, 0.137, 1.19), h, white)
            art.box(a(0, 0, 0.53), (0.101, 0.15, 0.29), h, lin(0x222224))
            art.box(a(-0.055, 0, 0.575), (0.034, 0.123, 0.2), h, lin(0xFFAD18))
    for d in range(9, 8980, 22):
        if 89 <= d <= 99:
            continue
        a, h = site(k, d, 0)
        art.box(a(0, 0, 0.014), (0.129, 0.127, 0.018), h, lin(0xFFBA37))


def basalt(k, art, d, off, scale):
    """Tilted black plates grade into smaller angular scree above the station."""
    rng = k.rng
    x, y, _ = k.road.pos(d, off)
    z = k.height_at(x, y) - 0.16 * scale
    dark = d < 9800
    tint = lin(
        rng.choice((0x30282B, 0x181B20, 0x3C3940, 0x51403D) if dark else (0x613230, 0x8A4834, 0x703E35, 0x3F3235))
    )
    cap = lin(rng.choice((0x4D4948, 0x5B5353, 0x6B5751) if dark else (0xA26047, 0x905347, 0xAB6952)))
    ring = []
    for i in range(5):
        angle = i * math.tau / 5 + d
        r = scale * rng.uniform(0.64, 1.09)
        ring.append((x + math.cos(angle) * r, y + math.sin(angle) * r * 0.74, z))
    # A tilted five-sided bench of broken lava, broad on the crown. Keep the
    # old random stream stable so changing the rock profile won't move trees.
    rise = scale * rng.uniform(0.356, 0.837)
    shift = (scale * 0.127 * math.cos(d), scale * 0.094 * math.sin(d))
    edge = []
    for i, (vx, vy, _) in enumerate(ring):
        shoulder = 0.57 + 0.203 * math.sin(d * 0.73 + 2.7 * i)
        edge.append(
            (
                x + shift[0] + (vx - x) * shoulder,
                y + shift[1] + (vy - y) * shoulder,
                z + rise * (0.69 + 0.247 * math.cos(d + i * 1.267)),
            )
        )
    high = (x + shift[0], y + shift[1], z + rise)
    for i in range(5):
        art.face((ring[i - 1], ring[i], edge[i], edge[i - 1]), (tint, tint, cap, tint))
        art.face((edge[i - 1], edge[i], high), (tint, cap, cap))


def tussock(k, art, d, off, scale):
    rng = k.rng
    x, y, _ = k.road.pos(d, off)
    z = k.height_at(x, y) - 0.084
    tip = lin(rng.choice((0xE2C875, 0xFFDC7A, 0xC4A958, 0xC1B449)))
    root = lin(0x6B5922)
    for i in range(6):
        a = i * 2.4 + d
        u, v = math.cos(a), math.sin(a)
        w = 0.123 * scale
        stem = scale * rng.uniform(0.38, 0.88)
        # Fold each blade to catch a line of light.
        left = (x - u * w, y - v * w, z)
        right = (x + u * w, y + v * w, z)
        high = (x + v * w * 4.54, y - u * w * 4.29, z + stem)
        art.face((left, right, high), (root, root, tip))
        art.face((high, right, left), (tip, root, root))


def mamane(k, art, d, off, h):
    """Forking trunks with sparse rounded fans. Blossom racemes hang under the tips."""
    rng = k.rng
    a, _ = site(k, d, off)
    x, y, _ = a(0, 0)
    ground = k.height_at(x, y) - a(0, 0)[2]

    def at(u, v, z):
        return a(u * h, v * h, ground + z * h)

    if abs(d - 4420) < 120:
        # Small pools of shade over sloping ground. Never cross the road edge.
        centre = (x, y, k.height_at(x, y) + 0.041)
        rim = []
        for n in range(12):
            t = n * math.pi / 6
            dx = x + math.cos(t) * h * 0.61
            dy = y + math.sin(t) * h * 0.393
            rim.append((dx, dy, k.height_at(dx, dy) + 0.043))
        for n in range(12):
            art.face((rim[n - 1], rim[n], centre), (lin(0x665933), lin(0x574824), lin(0x271E1C)))
    bark = lin(0x49382E)
    branch = lin(0x82735D)

    def fork(base, knee, tip, widths):
        # Shared rings close the elbows and let each crooked limb taper.
        previous = None
        for point, radius in zip((base, knee, tip), widths):
            x, y, z = point
            ring = [(x + u * radius * h, y + v * radius * h, z) for u, v in ((1, 0), (0, 1), (-1, 0), (0, -1))]
            if previous:
                for i in range(4):
                    art.face((previous[i - 1], previous[i], ring[i], ring[i - 1]), (bark, bark, branch, branch))
            previous = ring

    root = at(0.11, -0.013, 0.257)
    fork(at(0, 0, -0.135), root, at(0.13, 0, 0.38), (0.08, 0.055, 0.015))
    for j in range(6):
        phase = j * 2.4 + d
        radius = 0.175 + 0.341 * (j / 5)
        u, v = radius * math.cos(phase), radius * math.sin(phase)
        knee = at(u * 0.78, v * 0.63, 0.433 + rng.random() * 0.237)
        high = 0.851 - 0.271 * radius + rng.random() * 0.29
        hub = at(u, v, high)
        fork(root, knee, hub, (0.043, 0.025, 0.011))
        beam(art, knee, at(u - 0.131, v + 0.127, high - 0.046), h * 0.014, h * 0.017, branch)
        low = lin(rng.choice((0x36421F, 0x455425, 0x425527)))
        top = lin(rng.choice((0x84973B, 0xA7B34D, 0x86993E)))
        for cu, cv, hh in [(u, v, high), (u - 0.146, v + 0.123, high - 0.049)]:
            points = []
            for n in range(7):
                r = 0.108 + rng.random() * 0.099
                t = phase + n * math.tau / 7
                points.append(at(cu + r * math.cos(t), cv + r * math.sin(t), hh + rng.random() * 0.084))
            centre = at(cu, cv, hh + 0.124)
            foot = at(cu, cv, hh - 0.048)
            for n in range(7):
                art.face((points[n - 1], points[n], centre), (low, top, top))
                art.face((points[n], points[n - 1], foot), (top, low, low))
        for n in range(3):
            cu = u - 0.144 + rng.random() * 0.225
            cv = v + 0.125 * math.copysign(1, -off)
            pos = at(cu, cv, high)
            if abs(d - 4420) < 68:
                beam(art, pos, at(cu - 0.026, cv, high - 0.092), 0.019 * h, 0.016 * h, lin(0xFFAF02))
                for xoff in [-0.021, 0.021]:
                    beam(
                        art,
                        at(cu, cv, high - 0.039),
                        at(cu + xoff, cv, high - 0.069),
                        0.018 * h,
                        0.018 * h,
                        lin(0xFFE449),
                    )
            else:
                art.face(
                    (at(cu - 0.024, cv, high), at(cu + 0.018, cv, high), at(cu - 0.016, cv, high - 0.102)),
                    (lin(0xFF960E), lin(0xF6DC33), lin(0xFFB411)),
                )


def saddle(k, art):
    junction(k, art)
    rng = k.rng
    for d in range(-52, 26061, 13):
        if any(abs(d - at) < 78 for at in (9000, 14760, 22054, 25320)):
            continue
        side = rng.choice((-1, 1))
        width = rng.uniform(6.1, 22)
        scale = min(width * 0.28, rng.uniform(0.471, 3.56 if d < 9270 else 1.78))
        for n in range(3 if d < 9270 else 2):
            basalt(k, art, d + 1.22 * n, side * (width + 0.66 * n), scale / (n + 1))
    # Black lava rafts near the crossing. Scatter smaller pieces and scoria
    # farther up where the uncut bank recedes from the road.
    for lo, hi, left, right, size in (
        (23, 370, 1, 1, 2.66),
        (4330, 4570, 1, 1, 1.49),
        (8945, 9050, 1, 0, 0.92),
        (14601, 14842, 1, 0, 1.08),
        (21917, 22109, 0, 1, 0.69),
        (25127, 25346, 1, 1, 1.04),
    ):
        for d in range(lo, hi, 2):
            for side in (-1, 1):
                if (not left and side > 0) or (not right and side < 0):
                    continue
                width = rng.uniform(9.78, 16.1) if d < 9400 else rng.uniform(5.92, 11.32)
                if 21948 < d < 22098 or 25250 < d < 25267:
                    width = rng.uniform(5.37, 6.33)
                if side < 0 and 25238 < d < 25251:
                    # Leave the base of the altitude sign clear.
                    width = min(6.17, width)
                for j in range(4):
                    basalt(
                        k,
                        art,
                        d + rng.uniform(-1, 1),
                        side * (width + 0.43 * j),
                        size * rng.uniform(0.56, 1.13) / (1 + j * 0.48),
                    )
    for d in range(-26, 8850, 5):
        if d < 142 or abs(d - 4420) < 67:
            count = 15
        else:
            count = 4
        for j in range(count):
            side = rng.choice((-1, 1))
            off = side * rng.uniform(4.94, 10 if j % 3 else 23)
            scale = rng.uniform(0.431, 1.36)
            tussock(k, art, d + rng.uniform(0.3, 4), off, scale)
    plants = pictured(k, "MamaneTrees")
    # Keep the two crossed photographic cards for distant, back-lit regrowth.
    for d in range(2194, 8730, 14):
        side = rng.choice((-1, 1))
        offset = side * rng.uniform(27, 53)
        x, y, _ = k.road.pos(d, offset)
        z = k.height_at(x, y) - 0.34
        high = rng.uniform(2.7, 5.29)
        u = rng.choice((0.0, 0.5))
        for yaw in (d, d + math.pi / 2):
            dx = high * 0.64 * math.cos(yaw)
            dy = high * 0.64 * math.sin(yaw)
            picture(
                plants,
                ((x - dx, y - dy, z), (x + dx, y + dy, z), (x + dx, y + dy, z + high), (x - dx, y - dy, z + high)),
                ((u + 0.006, 0.506), (u + 0.494, 0.506), (u + 0.494, 0.994), (u + 0.006, 0.994)),
            )
    for d in range(2250, 8642, 41):
        if abs(d - 4420) < 65:
            continue
        side = rng.choice((-1, 1))
        h = rng.uniform(3.48, 6.53)
        mamane(k, art, d, side * rng.uniform(8.2, 21.5), h)
    for d in range(4340, 4540, 7):
        h = rng.uniform(2.95, 7.32)
        off = rng.uniform(8.12, 13.64)
        if d == 4424:
            off, h = 7.64, 5.86
        mamane(k, art, d, off, h)
        mamane(k, art, d + 3.5, -rng.uniform(7.6, 12.77), rng.uniform(3.15, 6.71))
