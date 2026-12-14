"""The Cactus Forest Drive bajada, from close spring flowers to distant stands."""

import math
from math import cos, sin, tau

from arenberg import beam
from iten_landmarks import picture, pictured
from worldkit import Painted, lin


def tint(hexcode, shade):
    return tuple(channel * shade for channel in lin(hexcode)[:3]) + (1.0,)


def cast(k, shade, base, radius, length):
    """Project a narrow silhouette over the crown of the road and down onto the gravel."""
    x, y, _ = base
    previous = None
    n = max(1, math.ceil(length / 1.8))
    for j in range(n + 1):
        l = length * j / n
        width = radius * (1 - 0.30 * j / n)
        pair = []
        for sign in (-1, 1):
            a = x - 0.847 * l - 0.531 * sign * width
            b = y + 0.531 * l - 0.847 * sign * width
            _, idx, _ = k.road.tree.find((a, b, 0))
            p = k.s[idx]
            left = -(a - p["x"]) * sin(p["h"]) + (b - p["y"]) * cos(p["h"])
            z = k.height_at(a, b)
            pair.append((a, b, z + (0.15 if abs(left) < 3.26 else 0.05)))
        if previous:
            shade.face((*previous, *reversed(pair)), (lin(0x24162D),) * 4)
            shade.b.uvs.extend(
                ((0, (j - 1) / n), (1, (j - 1) / n), (1, j / n), (0, j / n))
            )
        previous = pair


def stem(art, base, yaw, path, steps, colour, fluted=False):
    """Sweep a fluted section from a horizontal elbow to a vertical, rounded crown."""
    dx, dy = cos(yaw), sin(yaw)
    x, y, z = base
    ribs = []
    for j in range(steps):
        a = tau * j / steps
        depth = 0.88 if fluted and j % 2 else 1
        light = 0.5 + 0.5 * cos(yaw + a + 0.56)
        stripe = (0.76 if j % 2 else 1.23) if fluted else 1
        ribs.append((depth * cos(a), depth * sin(a), stripe * (0.73 + 0.66 * light)))
    previous = None
    for along, up, r, angle, shade in path:
        ring = []
        for u, v, brightness in ribs:
            outward = along + r * u * sin(angle)
            at = (
                x + dx * outward - dy * r * v,
                y + dy * outward + dx * r * v,
                z + up - r * u * cos(angle),
            )
            ring.append((at, tint(colour, brightness * shade)))
        if previous:
            for j in range(steps):
                quad = (previous[j - 1], previous[j], ring[j], ring[j - 1])
                art.face(*zip(*quad))
        previous = ring


def blossom(art, x, y, z, i):
    bud = lin(0xC7B85A)
    sage = lin(0x74873B)
    art.tube((x, y, z), 0.048, 0.05, 0.126, sage, bud, 5, bud)
    if i % 3:
        return
    ivory = lin(0xFFFCE0)
    for j in range(6):
        a = tau * j / 6
        tip = (x + 0.069 * cos(a), y + 0.069 * sin(a), z + 0.181)
        art.tube(
            (tip[0], tip[1], tip[2] - 0.08), 0.024, 0.038, 0.10, bud, ivory, 4, ivory
        )


def saguaro(k, art, shade, d, v, h, r, arms, detail=False, perch=False):
    rng = k.rng
    x, y, z = k.road.pos(d, v)
    if not perch:
        z = k.height_at(x, y)
    # Keep even the far belt rooted where the fine roadside mesh meets the coarser horizon.
    foot = 0.3 if abs(v) < 23 else 1.6
    base = (x, y, z)
    green = rng.choice((0x629841, 0x619D60, 0x819E43, 0x65A055, 0x90AF4E))
    a = rng.uniform(0, tau)
    upright = math.pi / 2
    path = [(0, -foot, r * 0.76, upright, 0.51)]
    if detail:
        path.append((0, h * 0.36, r, upright, 0.94))
    path.append((0, h - r * 0.92, r * 0.90, upright, 1.14))
    if detail:
        path.append((0, h - 0.08, r * 0.53, upright, 1.31))
    path.append((0, h, 0.009, upright, 1.47))
    stem(art, base, a, path, 32 if detail else 7, green, detail)
    if detail and not perch and rng.random() < 0.66:
        for i in range(7):
            t = tau * i / 7
            blossom(art, x + 0.48 * r * cos(t), y + 0.48 * r * sin(t), z + h - 0.093, i)
    if abs(v) < 12:
        cast(k, shade, base, r, 2.38 * h)
    for j in range(arms):
        phi = a + j * 2.4
        rt = r * rng.uniform(0.50, 0.76)
        start = h * rng.uniform(0.33, 0.64)
        rise = h * rng.uniform(0.17, 0.38)
        out = r * rng.uniform(2.45, 4.18)
        lean = rng.uniform(-0.12, 0.32)
        if detail:
            path = [(0.64 * r, start, 0.78 * rt, 0, 0.71)]
            bend = 0.52 * out
            for m in range(4):
                angle = upright * m / 3
                path.append(
                    (
                        out - bend + bend * sin(angle),
                        start + bend * (1 - cos(angle)),
                        rt,
                        angle,
                        0.94,
                    )
                )
            tip = start + max(bend + rt * 2, rise)
            path.extend(
                (
                    (out + lean, tip - rt, 0.88 * rt, upright, 1.18),
                    (out + lean, tip - 0.045, 0.54 * rt, upright, 1.28),
                    (out + lean, tip, 0.006, upright, 1.32),
                )
            )
            stem(art, base, phi, path, 14, green, True)
            if j == 1:
                blossom(
                    art,
                    x + cos(phi) * (out + lean),
                    y + sin(phi) * (out + lean),
                    z + tip - 0.026,
                    0,
                )
            if abs(v) < 12:
                offset = (
                    x + out * cos(phi) - 2.38 * 0.847 * start,
                    y + out * sin(phi) + 2.38 * 0.531 * start,
                    z,
                )
                cast(k, shade, offset, rt, 2.38 * rise)
        else:
            stem(
                art,
                base,
                phi,
                [
                    (0.48 * r, start, 0.85 * rt, 0, 0.76),
                    (out, start + 0.30, rt, 1.15, 1),
                    (out + lean, start + rise, 0.67 * rt, upright, 1.14),
                ],
                5,
                green,
            )


def ocotillo(k, art, base):
    x, y, z = base
    green = lin(0x6A8737)
    for j in range(16):
        a = tau * j / 16
        r = k.rng.uniform(0.22, 1.05)
        h = k.rng.uniform(1.3, 3.36)
        mid = (x + 0.42 * r * cos(a), y + 0.44 * r * sin(a), z + h * 0.38)
        end = (x + r * cos(a), y + r * sin(a), z + h)
        beam(art, base, mid, 0.034, green)
        beam(art, mid, end, 0.022, green)
        crown = (x + 1.09 * r * cos(a), y + 1.09 * r * sin(a), z + h + 0.22)
        beam(art, end, crown, 0.067, lin(0xFF4215 if j % 2 else 0xF52106))


def pear(k, art, base):
    """Flattened fleshy pads with a few open flowers along the upper rim."""
    x, y, z = base
    for j in range(11):
        t = tau * j / 11
        u, v = cos(t), sin(t)
        rise = k.rng.uniform(0.29, 0.63)
        for level in range(2):
            pts = []
            for m in range(9):
                a = tau * m / 9
                r = (0.22 + level * 0.29) + 0.132 * sin(a)
                l = 0.16 * cos(a)
                pts.append(
                    (
                        x + r * u - v * l,
                        y + r * v + u * l,
                        z + (level + 0.46) * rise + 0.36 * sin(a),
                    )
                )
            for side in (-1, 1):
                p = (
                    x + (0.22 + level * 0.29 + side * 0.056) * u,
                    y + (0.22 + level * 0.29 + side * 0.056) * v,
                    z + (level + 0.46) * rise,
                )
                for i in range(len(pts)):
                    tri = (pts[i - 1], pts[i], p)
                    colours = (
                        lin(0x7DAB58),
                        lin(0x8DB861),
                        lin(0x569958 if j % 3 else 0x619679),
                    )
                    art.face(tri if side > 0 else tri[::-1], colours)
        if j % 3 == 1:
            art.tube(
                (x + 0.64 * u, y + 0.64 * v, z + rise * 1.46 + 0.28),
                0.045,
                0.095,
                0.14,
                lin(0xBE5A16),
                lin(0xFFB908),
                6,
                lin(0xFFE025),
            )


def skeleton(k, art, d, v):
    x, y, _ = k.road.pos(d, v)
    z = k.height_at(x, y)
    for j in range(15):
        a = tau * j / 15
        u, w = cos(a), sin(a)
        tip = k.rng.uniform(3.1, 5.5)
        lower = (x + 0.21 * u, y + 0.21 * w, z - 0.15)
        upper = (x + 0.30 * u, y + 0.30 * w, z + tip)
        sunwood = lin(0xF5D396 if j % 3 else 0xCA954D)
        beam(art, lower, upper, 0.052, sunwood)
        if j % 2:
            beam(
                art, upper, (x + 0.45 * u, y + 0.45 * w, z + tip + 0.73), 0.034, sunwood
            )


def tuft(k, art, base, colour):
    x, y, z = base
    for j in range(8):
        a = tau * j / 8
        h = k.rng.uniform(0.11, 0.42)
        centre = (x + 0.26 * cos(a), y + 0.26 * sin(a), z + h)
        bloom = lin(colour)
        for axis in (-1, 1):
            dx, dy = 0.062 * axis, 0.049
            art.face(
                (
                    (x, y, z),
                    (centre[0] + dx, centre[1] + dy, centre[2]),
                    (centre[0] - dx, centre[1] - dy, centre[2]),
                ),
                (lin(0x608740), bloom, bloom),
            )


def understory(mesh, index, base, h, w, yaw, colour, crossed=True):
    # Reuse the course's existing plant sheet in the middle distance.
    u = index % 3 / 3
    v = 1 - (index // 3 + 1) / 2
    uv = (
        (u + 0.004, v + 0.004),
        (u + 1 / 3 - 0.004, v + 0.004),
        (u + 1 / 3 - 0.004, v + 0.496),
        (u + 0.004, v + 0.496),
    )
    x, y, z = base
    for angle in (yaw, yaw + math.pi / 2) if crossed else (yaw,):
        dx, dy = w * cos(angle) / 2, w * sin(angle) / 2
        picture(
            mesh,
            (
                (x - dx, y - dy, z),
                (x + dx, y + dy, z),
                (x + dx, y + dy, z + h),
                (x - dx, y - dy, z + h),
            ),
            uv,
        )
        mesh.colours[-4:] = [tint(colour, 0.67)] * 2 + [tint(colour, 1.16)] * 2


def clear(d, v):
    # Leave parking bays, sign faces and the wash open to the approaching rider.
    if abs(d - 2692) < 18 and abs(v) < 20:
        return False
    if 68 < d < 144 and abs(v) < 18:
        return False
    if 1198 < d < 1230 and -11 < v < 8:
        return False
    if 4801 < d < 4833 and abs(v) < 8:
        return False
    if 7311 < d < 7362 and -23 < v < 0:
        return False
    return not (9720 < d < 9792 and abs(v) < 24)


def forest(k, art):
    shade = Painted(k, "elm-shade")
    shade.b.uvs = []
    plants = pictured(k, "BajadaFlora")
    rng = k.rng
    for d in range(7, int(k.length), 15):
        for side in (-1, 1):
            v = side * rng.uniform(6, 64)
            if clear(d, v):
                h = rng.uniform(3.6, 11.4)
                saguaro(
                    k,
                    art,
                    shade,
                    d,
                    v,
                    h,
                    rng.uniform(0.25, 0.43),
                    rng.randrange(4),
                    abs(v) < 10,
                )
        v = rng.choice((-1, 1)) * rng.uniform(66, 153)
        saguaro(
            k,
            art,
            shade,
            d,
            v,
            rng.uniform(6, 13),
            rng.uniform(0.30, 0.46),
            rng.randrange(3),
        )
    for mark in (80, 1210, 2680, 4810, 7320, 9740):
        for i in range(21):
            d = mark + 6 + i * 4.61
            v = (-1 if i % 3 else 1) * rng.uniform(7.8, 30)
            if clear(d, v):
                saguaro(
                    k,
                    art,
                    shade,
                    d,
                    v,
                    rng.uniform(6.2, 10.4),
                    rng.uniform(0.31, 0.43),
                    rng.randrange(1, 5),
                    abs(v) < 13,
                )
    # Perch tops and the nest column have fixed mounting points shared with the birds.
    saguaro(k, art, shade, 1224, -6.1, 6.5, 0.38, 3, True, True)
    saguaro(k, art, shade, 4816, -4.7, 8.2, 0.39, 3, True, True)
    for d, v, h, n in (
        (84, 6.9, 7.7, 4),
        (104, -10.4, 9.6, 3),
        (1217, 6.8, 7.65, 3),
        (1239, -8.6, 9.4, 5),
        (2687, 8.6, 5.1, 1),
        (2707, -9.2, 7.4, 2),
        (4830, 5.7, 7.3, 4),
        (4829, -7, 9.7, 5),
        (4835, 7, 8.4, 2),
        (7326, 6.3, 7.4, 3),
        (7340, -21, 9.7, 3),
        (9759, -11.2, 6.8, 2),
        (9770, 15, 7.3, 3),
    ):
        saguaro(k, art, shade, d, v, h, 0.38, n, True)
    for d, v in (
        (1100, -5.9),
        (1262, 6.7),
        (2789, -6.2),
        (4827, 7.6),
        (7314, 6.3),
        (9761, -8.4),
    ):
        skeleton(k, art, d, v)

    def base(d, v, up=0):
        x, y, _ = k.road.pos(d, v)
        return x, y, k.height_at(x, y) + up

    for d in range(0, int(k.length), 3):
        for side in (-1, 1):
            for low, high in ((3.9, 12), (12, 32), (32, 72)):
                s = d + rng.uniform(-1.3, 1.3)
                v = side * rng.uniform(low, high)
                if not clear(s, v):
                    continue
                i = rng.choices(
                    (0, 1, 2, 3), (32, 28, 16, 24) if low < 32 else (11, 16, 16, 57)
                )[0]
                h = rng.uniform(*((0.68, 1.36), (1.1, 2.4), (1.6, 3.24), (2.7, 5.3))[i])
                width = h * (1.43 if i in (0, 3) else 0.79)
                if abs(v) < 6 and i == 3:
                    v = side * 7.4
                at = base(s, v, -0.09 if abs(v) < 24 else -0.24)
                understory(
                    plants,
                    i,
                    at,
                    h,
                    width,
                    rng.uniform(0, tau),
                    rng.choice((0xC5E295, 0xA7D894, 0xFFE389)),
                    abs(v) < 23,
                )
                if abs(v) < 12:
                    cast(k, shade, at, width * 0.38, h * 1.64)
        v = rng.choice((-1, 1)) * rng.uniform(3.5, 8)
        if clear(d, v):
            w = rng.uniform(0.075, 0.38)
            art.tube(
                base(d, v, -0.08),
                w,
                w * 0.49,
                w * 0.69,
                lin(0xAC6251),
                lin(0xC38056),
                5,
                lin(0xDDA06E),
            )

    # Close groups add real depth as the rider passes the foreground.
    for mark in (80, 1210, 2680, 4810, 7320, 9740):
        for i in range(33):
            d = mark + rng.uniform(-9, 53)
            v = rng.choice((-1, 1)) * rng.uniform(3.62, 8)
            if (
                abs(d - 2692) < 9
                or (7315 < d < 7360 and v < 0)
                or (90 < d < 145 and v < 0)
            ):
                continue
            for j in range(3):
                tuft(
                    k,
                    art,
                    base(d + j * 0.33, v + 0.19 * sin(j), -0.03),
                    rng.choice((0xFFE245, 0xFFC600, 0xFA7226, 0xFFF6DD)),
                )
    for d, v in (
        (81, 5.1),
        (111, -4.4),
        (1210, 6.1),
        (1228, -4.8),
        (2685, 6.1),
        (2713, -6.7),
        (4815, -7.9),
        (4825, -4.9),
        (7324, 4.8),
        (9746, -6.5),
        (9752, 5.5),
    ):
        pear(k, art, base(d, v))
        ocotillo(k, art, base(d + 2, v * 1.21, -0.064))
        understory(plants, 1, base(d + 1, v * 1.09, -0.04), 1.72, 1.44, d, 0xE7DC95)
    for d, v in (
        (90, 12),
        (110, -17),
        (1215, -13),
        (1252, 7),
        (2678, -12),
        (2707, 9),
        (4825, 13),
        (4827, -12),
        (4835, 5),
        (7330, -18),
        (7347, -8),
        (9755, -14),
        (9769, 21),
    ):
        at = base(d, v, -0.11)
        understory(plants, 3, at, 4.68, 6.5, d * 0.317, 0xF6EA64)
        cast(k, shade, at, 1.42, 4.76)

    # Dense low plants around individual pullouts keep their signs and road openings clear.
    for d, v in (
        (86, -9.48),
        (95, -12),
        (101, -4.4),
        (111, -7.5),
        (1209, 5.9),
        (1218, -8.9),
        (1241, 7.1),
        (1236, -5.2),
        (2681, 8.42),
        (2702, -13.44),
        (4817, -6.07),
        (4823, 9.05),
        (4811, 6.85),
        (4835, -6.72),
        (7324, -7.15),
        (7321, 6.2),
        (7345, -11.35),
        (9739, 6.42),
        (9749, 7.28),
        (9745, -8.9),
        (9767, 10),
        (9771, 19),
    ):
        for j in range(11):
            a = tau * j / 11
            spread = rng.uniform(0.7, 2.21)
            at = base(d + spread * cos(a), v + spread * sin(a), -0.058)
            height = rng.uniform(0.38, 1.29)
            if j % 3 == 0:
                tuft(k, art, at, 0xFFD311)
            else:
                understory(
                    plants,
                    0 if j % 3 == 1 else 1,
                    at,
                    height,
                    1.29 * height,
                    a,
                    0xEFEF87,
                )
            cast(k, shade, at, height * 0.49, height * 1.25)
    for d, v in ((116, -6.1), (1233, -5.9), (2710, 6.9), (4832, -6.5), (9743, 7.4)):
        saguaro(k, art, shade, d, v, 8.02, 0.32, 2, True)
