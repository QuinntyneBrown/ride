"""The paired falls, Vatnajökull, Eldhraun and the lagoon in Route 1's native coordinate system."""

import itertools
import math
import random

from iceland import at, height, shore, soil
from iceland_farms import midsummer, road_life
from iceland_pasture import pasture
from worldkit import lin, smooth


class Batch:
    def __init__(self, kit, name):
        self.mesh = type(kit.B["terrain"])(name, "terrain")
        self.mesh.colours = []
        kit.B[name] = self.mesh

    def face(self, points, tone, shade=1):
        color = lin(tone)
        self.mesh.faces.append(tuple(self.mesh.v(p) for p in points))
        self.mesh.colours.extend(
            [(color[0] * shade, color[1] * shade, color[2] * shade, 1)] * len(points)
        )

    def ring(self, lower, upper, tone):
        for j, p in enumerate(lower):
            k = (j + 1) % len(lower)
            self.face(
                (p, lower[k], upper[k], upper[j]),
                tone,
                0.78 + 0.18 * math.cos(j * math.tau / len(lower) - 0.7),
            )

    def dome(self, d, off, z, length, width, depth, tone, sides=9, tilt=0):
        rings = []
        for scale, h in ((0.75, -0.12), (1, 0.20), (0.83, 0.63), (0.37, 0.94)):
            ring = []
            for j in range(sides):
                a = j * math.tau / sides
                wave = 1 + 0.09 * math.cos(3 * a + d * 0.01)
                u = length * math.cos(a) * scale * wave
                ring.append(
                    at(
                        d + u,
                        off + width * math.sin(a) * scale * wave,
                        z + h * depth + u * tilt,
                    )
                )
            if rings:
                self.ring(rings[-1], ring, tone)
            rings.append(ring)
        for j in range(sides):
            self.face(
                (rings[-1][j], rings[-1][(j + 1) % sides], at(d, off, z + depth)),
                tone,
                1.04,
            )


def cliffs_and_falls(rock, water, falls, d, off, span, tall, cave):
    # -u is the grassy approach. Water starts exactly at the rock lip,
    # clears the undercut and catches the light where it meets the pool.
    rng = random.Random(d)
    floor = height(d) - 1.55

    def station(u, v, h):
        return at(d + v, off - u, floor + h)

    def rim(u):
        relief = (
            6 + 5 * math.sin(u * 0.17) + 3 * math.cos(u * 0.3) + 8 * math.sin(u * 0.051)
        )
        return (
            (tall + relief * smooth(0.5 * span, span, u if u > 0 else -u))
            * smooth(off + 9, off + 48, u)
            * (1 - 0.72 * smooth(146, 240, u))
        )

    def lip(u):
        return 6 * math.sin(u * 0.023) + 2 * math.cos(0.12 * u) + math.sin(0.37 * u)

    layers = [
        (-13, -0.068, 0x3A4132),
        (-7, 0.074, 0x4E642B),
        (2, 0.19, 0x676D34),
        (8, 0.3, 0x58463E),
        (6, 0.47, 0x564D4D),
        (3, 0.56, 0x706655),
        (5, 0.57, 0x544E47),
        (2, 0.73, 0x57642F),
        (3, 0.76, 0x64644B),
        (0.65, 0.91, 0x444337),
        (0, 1, 0x687C34),
        (5, 1.027, 0x8B9A48),
        (21, 1.082, 0x828F44),
        (54, 0.93, 0x7D904D),
        (97, 0.18, 0x596131),
        (108, -0.23, 0x514946),
    ]
    last = None
    for i in range(math.ceil((off + 9) / 2), 120):
        u = i * 2
        row = []
        for j, (v, t, _) in enumerate(layers):
            under = 1 - smooth(0.49 * span, span + 13, abs(u))
            # Recess the cave deep into the face of Seljalandsfoss.
            depth = (10 if cave else 3) * under * math.sin(max(0, min(1, t)) * math.pi)
            noise = (
                0
                if t == 1
                else 0.76 * math.sin(0.41 * u + t) + rng.uniform(-0.49, 0.49)
            )
            row.append(station(u, lip(u) + v + depth + noise, rim(u) * t + noise))
        if last:
            for j, (_, _, tone) in enumerate(layers[:-1]):
                shade = (
                    0.93
                    + 0.155 * math.sin(i * 0.53 + j * 0.26)
                    + rng.uniform(-0.12, 0.12)
                )
                rock.face((last[j], row[j], row[j + 1], last[j + 1]), tone, shade)
        last = row
    strands = 14 if cave else 39
    for i in range(strands):
        left = span * (i / strands - 0.5)
        right = left + span / strands + 0.024
        top = rng.choice((0xFFFFEB, 0xD8F0EE, 0xD9EAEA, 0xBBE4EB))
        last = None
        for j in range(15):
            t = (j / 14) ** 1.5

            def jet(u, t=t, j=j):
                drift = 1 + (t**1.4) * (0.72 if cave else 0.19)
                v = (
                    lip(u)
                    + (0.13 if j == 0 else 0)
                    - (13 if cave else 10) * math.sqrt(t)
                )
                v += 0.29 * math.sin(t * 4 + u * 2.4) * t
                return station(u * drift, v, (tall + 0.1) * (1 - t))

            row = [jet(left), jet(right)]
            if last and not (cave and i in (2, 11) and t > 0.53):
                falls.face((last[0], last[1], row[1], row[0]), top, 0.84 + 0.2 * t)
            last = row
    # Aerated skirt, dark wet talus and a narrow bending outflow.
    for i in range(67):
        u = rng.uniform(-span * 0.75, span * 0.75)
        v = lip(u) - rng.uniform(9.5, 17.5)
        falls.dome(
            d + v,
            off - u,
            floor - 0.39,
            2.35,
            1.45,
            rng.uniform(0.91, 4.7),
            0xDBEBE5,
            6,
        )
    prev = None
    for i in range(70):
        t = i / 69
        channel = off + abs(off) * 0.61 * t + 4.2 * math.sin(t * 8)
        wide = span * 0.5 + 11 - 16 * t + 1.4 * math.cos(t * 19)
        z = floor - 0.31 * t
        row = [
            at(d - 8 - t * 115, channel + v * max(wide, 2), z)
            for v in (-1, -0.68, 0.05, 0.63, 1)
        ]
        if prev:
            for j, tone in enumerate((0x6A938F, 0x71B1AF, 0x84BABA, 0x77A4A0)):
                water.face((prev[j], prev[j + 1], row[j + 1], row[j]), tone)
        prev = row
    for _ in range(190):
        dist = rng.uniform(d - 92, d - 15)
        lateral = off + rng.uniform(-30, min(39, abs(off) - 16))
        size = rng.uniform(0.3, 2.45)
        rock.dome(
            dist,
            lateral,
            soil(dist, lateral),
            size,
            0.71 * size,
            0.6 * size,
            rng.choice((0x494441, 0x686354, 0x605755)),
            6,
        )
    if not cave:
        # Walkway on the right of the curtain follows the pitch of a grassy spur.
        last = None
        for i in range(107):
            t = i / 106
            u = 36 + 17 * t + 2 * math.sin(4 * math.pi * t)
            v = -97 * (1 - t) + lip(u) * t - 1
            h = t * rim(53) + 1.5 * math.sin(math.pi * t)
            # Strata emerge from the grassy slope beside the flight of steps.
            row = []
            drape = 0.04 * math.sin(7.3 * t) + 0.08 * math.sin(17 * t)
            for width, cover in (
                (-25, 0),
                (-18, 0.29),
                (-14, 0.58),
                (-11, 0.61),
                (-6, 0.89),
                (-2, 0.98),
                (-1.35, 1),
                (1.35, 1),
                (4, 0.97),
                (14, 0.69),
                (31, 0),
            ):
                out = 0 if abs(width) < 4 else drape * width
                shade = 0 if abs(width) < 4 else math.sin(i * 0.24 + 0.8 * width) * 0.72
                row.append(station(u + width + out, v, (h + 3) * cover - 3 + shade))
            if last:
                for j, c in enumerate(
                    (
                        0x778437,
                        0x595043,
                        0x4E473D,
                        0x69614B,
                        0x798438,
                        0x909749,
                        0xAE9570,
                        0x8A9448,
                        0x777742,
                        0x687032,
                    )
                ):
                    rock.face((last[j], last[j + 1], row[j + 1], row[j]), c)
                for w in (6, 7):
                    lower, upper = last[w], row[w]

                    def step(k, up, lower=lower, upper=upper):
                        return tuple(
                            lower[j] * (1 - k) + upper[j] * k + (up if j == 2 else 0)
                            for j in range(3)
                        )

                    rock.face(
                        (step(0, 1.08), step(1, 1.08), step(1, 1.24), step(0, 1.24)),
                        0x573F2B,
                    )
                    if i % 2 == 0:
                        rock.face(
                            (
                                step(0, 0),
                                step(0.15, 0),
                                step(0.15, 1.19),
                                step(0, 1.19),
                            ),
                            0x49372A,
                        )
            last = row


def coast(rock, water):
    # A shoaling black beach, then three staggered bands of breakers.
    rng = random.Random(44)
    last = None
    for d in range(3500, 5261, 4):
        near = shore(d)
        z = height(d) - 4.12
        row = [
            at(d, -x, z)
            for x in (near - 3, near + 2, near + 9, near + 17, 54, 122, 319, 718)
        ]
        if last:
            for i, c in enumerate(
                (0x849E97, 0x759F9E, 0x528E98, 0x538693, 0x497D89, 0x4C7A86, 0x7898A7)
            ):
                water.face((last[i], row[i], row[i + 1], last[i + 1]), c)
        last = row
    for band in range(3):
        last = None
        for j in range(1570):
            d = 3720 + j * 0.88
            off = shore(d) + band * 6 + 1.5 * math.sin(d / 12 + band * 4)
            swell = 0.32 + 0.48 * math.sin(d * 0.23 + band * 2)
            z = height(d) - 4.045
            row = [
                at(d, -off + x * (1 + swell), z + h)
                for x, h in (
                    (-1.56, 0.01),
                    (-0.5, 0.33 + swell * 0.35),
                    (0.24, 0.09),
                    (0.53 + rng.uniform(-0.11, 0.99), 0.02),
                )
            ]
            if last and swell > -0.12:
                for i, c in enumerate((0xAECAC5, 0xFCF6E8, 0xCEE1DC)):
                    shade = 0.9 + 0.13 * math.cos(j * 0.43 + i)
                    water.face((last[i], row[i], row[i + 1], last[i + 1]), c, shade)
                foam = at(d - 0.33, -off + 1.8 + rng.uniform(-0.25, 1.8), z + 0.025)
                water.face((last[3], row[3], foam), 0xB2CECD)
            last = row

    def stack(d, off, r, tall, axis, spur):
        last = None
        for i, (h, scale) in enumerate(
            (
                (-0.06, 1.4),
                (0.14, 0.96),
                (0.3, 0.81),
                (0.54, 0.69),
                (0.77, 0.41),
                (0.92, 0.25),
                (1, 0.06),
            )
        ):
            ring = []
            for j in range(9):
                a = j * math.tau / 9
                radius = r * scale * rng.uniform(0.76, 1.21)
                ring.append(
                    at(
                        d + radius * math.cos(a) + axis * h,
                        off + radius * math.sin(a) * 0.76 + spur * h,
                        height(d) - 4.18 + h * tall + rng.uniform(-0.32, 0.35),
                    )
                )
            if last:
                rock.ring(
                    last,
                    ring,
                    (0x333336, 0x3A393A, 0x403F42, 0x414040, 0x464748, 0x565754)[i - 1],
                )
            last = ring
        rock.face(ring, 0x696663)

    for peak in (
        (4392, -34, 3.2, 14, -2, 1),
        (4436, -24.6, 7.1, 29, 5, 4.8),
        (4431, -27, 4.2, 19, 1, 1.2),
        (4480, -64, 7.5, 23, -3, -5),
        (4486, -73, 4.7, 17, 3, 1),
        (4493, -87, 4.5, 11, 1, -2),
    ):
        stack(*peak)
    # Broken prism organ pipes, individually tilted, on the near headland.
    for d0, off0 in ((3960, -28), (4150, -33), (4368, -55), (4660, -37)):
        for j in range(28):
            d = d0 + j * 1.49
            for row in range(3):
                off = off0 - 1.5 * row + 2.36 * math.sin(j * 0.29)
                z = height(d) - 4.22
                h = max(
                    1,
                    (2.5 + 2.7 * row + 5.2 * math.sin(j / 10) + rng.uniform(-1, 2))
                    * math.sin((j + 1) * math.pi / 30),
                )
                floor = []
                top = []
                for i in range(6):
                    a = i * math.pi / 3
                    floor.append(
                        at(d + 0.96 * math.cos(a), off + 0.96 * math.sin(a), z)
                    )
                    top.append(
                        at(
                            d + 0.96 * math.cos(a) + 0.11 * h,
                            off + 0.96 * math.sin(a) - 0.05 * h,
                            z + h,
                        )
                    )
                rock.ring(floor, top, rng.choice((0x464447, 0x535052, 0x3F3A3C)))
                rock.face(top, 0x7A7571)


def braided_river(rock, water):
    z = height(8530) - 4.05
    # Dusk light catches the shallow bars at the edge of each main channel.
    for branch in (-1, 0, 1):
        last = None
        for off in range(-300, 303, 3):
            d = (
                8535
                + branch * 33
                + 0.15 * off
                + 16 * math.sin(off / 47 + 0.56 * branch)
                + 4 * math.cos(off / 18)
            )
            w = 19 + 7 * math.sin(off / 17 + branch * 1.4) + 4 * math.cos(off / 9)
            row = [
                at(d + w * t, off, z + branch * 0.011)
                for t in (-1, -0.72, -0.42, 0.37, 0.82, 1)
            ]
            if last:
                for j, c in enumerate(
                    (0x9BB3A9, 0x76A5AB, 0x69939A, 0x719DA3, 0xA7BBAC)
                ):
                    water.face((last[j], last[j + 1], row[j + 1], row[j]), c)
            last = row
    for branch in (-1, 1):
        last = None
        for off in range(-220, 223, 3):
            d = 8534 + branch * 14 - 0.29 * off + 17 * math.cos(off / 39)
            w = 6 + 4 * math.sin(off / 11)
            row = [at(d + t * w, off, z + 0.04) for t in (-1, 1)]
            if last:
                water.face((last[0], last[1], row[1], row[0]), 0x90B4B3)
            last = row

    # Long gravel lenses force the channel to part below the span.
    rng = random.Random(8530)
    for d0, side, near, length, radius in (
        (8562, 1, 8, 41, 3.9),
        (8578, 1, 14, 68, 6.9),
        (8512, 1, 25, 130, 7.4),
        (8558, -1, 11, 34, 2.5),
        (8524, -1, 22, 57, 7),
        (8566, -1, 43, 76, 5.8),
    ):
        previous = None
        for i in range(22):
            t = i / 21
            x = side * (near + t * length)
            d = d0 + side * t * length * 0.16 + radius * math.sin(t * math.pi)
            w = radius * math.sin(t * math.pi) ** 0.65
            row = [
                at(d + w * u, x, z - 0.22 + h * math.sin(t * math.pi))
                for u, h in (
                    (-1, 0),
                    (-0.65, 0.47),
                    (-0.24, 0.72),
                    (0.24, 0.63),
                    (0.73, 0.37),
                    (1, 0),
                )
            ]
            if previous:
                for j, tone in enumerate(
                    (0x555457, 0x817A70, 0x9A9080, 0x898371, 0x565758)
                ):
                    rock.face(
                        (previous[j], previous[j + 1], row[j + 1], row[j]),
                        tone,
                        rng.uniform(0.82, 1),
                    )
            if 0.19 < t < 0.85:
                stone = rng.uniform(0.13, 0.46)
                rock.dome(
                    d + rng.uniform(-0.6, 0.6) * w,
                    x,
                    z + 0.18,
                    stone,
                    stone * 1.21,
                    0.67 * stone,
                    0x54565B,
                    5,
                )
            previous = row


def outlet(rock, ice, start, end, w1, w2):
    # Span the glacier in a world-space frame. It should widen towards the
    # snowfield, not twist back on itself with the bends of the road.
    rng = random.Random(start[0])
    foot = at(*start)
    head = at(*end)
    dx = head[0] - foot[0]
    dy = head[1] - foot[1]
    run = math.hypot(dx, dy)
    cs = dx / run
    sn = dy / run

    def surface(u, t):
        across = u * (w1 * (1 - t) + w2 * t) + w1 * 0.13 * math.sin(2 * math.pi * t)
        reach = t * run + 9 * math.sin(8.5 * u) + 6 * math.cos(u * 19)
        # The ice fans out between the ridges and falls away at its flanks.
        shoulder = 1 - 0.82 * abs(u) ** 3
        ridge = 1 + 0.13 * math.cos(7 * u + t * 4) + 0.09 * math.sin(u * 11)
        h = (
            foot[2]
            + (head[2] - foot[2]) * (t**1.41) * shoulder * ridge
            + (1 - u * u) * (5 + 7 * t)
        )
        h += (
            2 * math.sin(t * 43 + u * 3)
            + 1.46 * math.cos(u * 48 + t * 31)
            + rng.uniform(-1.65, 1.65)
        )
        return (
            foot[0] + reach * cs - across * sn,
            foot[1] + reach * sn + across * cs,
            h,
        )

    def base(p):
        return (p[0], p[1], foot[2] - 28)

    previous = None
    for j in range(47):
        t = j / 46
        row = [surface((i - 23) / 23, t) for i in range(47)]
        if previous:
            for k in (0, -1):
                a, b = previous[k], row[k]
                rock.face((a, b, base(b), base(a)), 0x637078)
            for i in range(46):
                a, b, c, d = previous[i], previous[i + 1], row[i + 1], row[i]
                # Ice flow leaves darker sinuous bands of moraine and short cracks.
                seam = (
                    abs(i - 15 - 0.98 * math.sin(9 * t)) < 0.68
                    or abs(i - 37 - 2.2 * math.cos(t * 12)) < 1.03
                )
                colour = (
                    rng.choice((0x596675, 0x73838D, 0x819199))
                    if seam
                    else rng.choice((0xB1D0D2, 0xC0DCE4, 0xB3CACA, 0x91BCCC, 0xBFD4D9))
                )
                ice.face((a, b, c, d), colour, 1 - 0.14 * math.sin(t * 101 + i * 0.25))
                if rng.random() < 0.34:
                    tip = tuple(0.68 * b[k] + 0.32 * c[k] for k in range(3))
                    ice.face(
                        (
                            (a[0], a[1], a[2] + 0.35),
                            (b[0], b[1], b[2] + 0.35),
                            (tip[0], tip[1], tip[2] + 0.42),
                        ),
                        0x476D81,
                    )
        else:
            for i in range(46):
                a, b = row[i], row[i + 1]
                ice.face(
                    (base(a), base(b), b, a),
                    rng.choice((0x679CAF, 0x75B6CA, 0x8CC5CB, 0xBEDCD5)),
                )
        previous = row
    for a, b in itertools.pairwise(row):
        rock.face((a, b, base(b), base(a)), 0x6A7779)


def lagoon(water, bergs):
    # The water plane disappears under the sloping gravel bank.
    last = None
    for d in range(9630, 12021, 9):
        row = [at(d, x, 45.8) for x in (6, 9, 15, 23, 40, 85, 180, 345, 695, 950)]
        if last:
            for i, c in enumerate(
                (
                    0xB2BFAA,
                    0x8CADAB,
                    0x7AB3B6,
                    0x69A7AD,
                    0x629CA4,
                    0x5A939F,
                    0x5C8C95,
                    0x799DAA,
                    0x8CA3AC,
                )
            ):
                water.face((last[i], row[i], row[i + 1], last[i + 1]), c)
        last = row
    rng = random.Random(45)
    bergs.mesh.uvs = []

    def berg(d, off, size, h, lean, band):
        first = len(bergs.mesh.verts)
        tones = [
            0x458999,
            0x6EBAC3,
            0x92D3D7,
            rng.choice((0xA8DEE5, 0xCEE9E6, 0xBFE7E5)),
        ]
        n = 9
        profile = []
        for i in range(n):
            a = i * math.tau / n
            r = size * rng.uniform(0.71, 1.13)
            profile.append(
                (math.cos(a) * r, 0.73 * math.sin(a) * r, rng.uniform(0.78, 1.17))
            )
        last = None
        for j, (s, t) in enumerate(
            (
                (0.9, -0.53),
                (1, 0.12),
                (0.93, 0.36),
                (0.81, 0.416),
                (0.7, 0.81),
                (0.54, 1),
            )
        ):
            ring = []
            for u, v, tilt in profile:
                z = 45.8 + h * (tilt * t + lean * t * u / size)
                ring.append(at(d + u * s + t * size * 0.15, off + v * s, z))
            if last:
                colour = 0x435059 if j == 3 and band else tones[min(3, j - 1)]
                bergs.ring(last, ring, colour)
            last = ring
        for i in range(n):
            bergs.face(
                (ring[i], ring[(i + 1) % n], at(d, off, 45.8 + h * 0.95)),
                0xD8EDE5,
                rng.uniform(0.91, 1.1),
            )

        # Four wave responses by size. Use the block centre at water level
        # as origin, keeping the whole block in the same normalized UV band.
        if size < 4:
            wave = 3
        elif size < 6.5:
            wave = 0
        elif size < 8.5:
            wave = 1
        else:
            wave = 2
        origin = at(d, off, 45.8)
        for x, _, z in bergs.mesh.verts[first:]:
            bergs.mesh.uvs.append(
                ((wave + 0.5 + (x - origin[0]) / 32) / 4, 0.5 - (z - origin[2]) / 32)
            )

    for block in (
        (10994, 17.7, 6.2, 5.3, 0.46, True),
        (11006, 30.5, 7.8, 4.2, -0.34, False),
        (11018, 17.5, 3.4, 3.4, 0.38, True),
        (11047, 34, 8.9, 6.2, -0.39, True),
        (11011, 48, 3.1, 5.9, 0.15, False),
        (11073, 16, 3.8, 1.3, 0.12, False),
    ):
        berg(*block)
    for i in range(81):
        d = 9980 + 20 * i + rng.uniform(-3, 3)
        off = rng.uniform(27, 178)
        if 10968 < d < 11085:
            off += 48
        size = rng.uniform(1.1, 10.5)
        berg(
            d,
            off,
            size,
            rng.uniform(0.32, 0.85) * size,
            rng.uniform(-0.42, 0.51),
            rng.random() < 0.4,
        )


def lava(rock):
    # Traces of rough charred lava remain in the fissures under the thick,
    # drooping moss caps. Grouped lobes run across the road at irregular angles.
    rng = random.Random(6120)

    def lobe(d, off, size):
        tone = rng.choice((0x858D67, 0x8C936C, 0xADB088, 0x9EA67A, 0x757C59))
        z = soil(d, off)
        a = rng.uniform(0.82, 1.48) * size
        h = rng.uniform(0.43, 0.95) * size
        ring = None
        sides = 7 if abs(off) < 22 else 5
        for f, t, colour in (
            (0.93, -0.39, 0),
            (1, 0.26, 0x373539),
            (0.93, 0.46, 0x63684C),
            (0.68, 0.79, tone),
            (0.25, 0.94, tone),
        ):
            if sides == 5 and t == 0.46:
                continue
            row = []
            for j in range(sides):
                angle = j * math.tau / sides
                b = 1 + 0.24 * math.sin(j * 3.2 + 0.19 * d)
                fract = t + 0.23 * math.cos(j * 3 + d * 0.43) * (0.4 if t > 0.75 else 1)
                row.append(
                    at(
                        d + f * a * b * math.cos(angle),
                        off + f * size * b * math.sin(angle),
                        z + h * fract,
                    )
                )
            if ring:
                rock.ring(ring, row, colour)
            ring = row
        rock.face(ring, tone, 1.18)

    for _ in range(331):
        start = rng.uniform(5430, 7240)
        side = rng.choice((-1, 1))
        direction = rng.choice((-1, 1))
        x = rng.uniform(7, 95)
        for i in range(rng.randrange(3, 7)):
            size = rng.uniform(0.84, 3.42)
            off = max(x + i * 1.15, 4.43 + 1.3 * size)
            lobe(start + i * direction * 2.3, side * off, size)
    for side in (-1, 1):
        for d in range(5411, 7262, 5):
            size = rng.uniform(0.53, 2.40)
            x = 5.08 + size * 1.3 + rng.uniform(0.14, 1.55)
            lobe(d, side * x, size)
            if rng.random() < 0.65:
                lobe(d + 1.3, side * (x - 1.14), size * 0.69)


def fell(rock, d, off, a, b, h, flat=False):
    # Layered volcanic headlands soften into green skirts below the basalt.
    rng = random.Random(d)
    n = 32
    phase = rng.random() * math.tau
    lean = rng.uniform(-0.46, 0.46)
    base = height(d) - 10
    stations = (
        (-0.25, 1.14),
        (0.23, 0.78),
        (0.28, 0.7),
        (0.51, 0.62),
        (0.54, 0.58),
        (0.68, 0.47),
        (0.71, 0.44),
        (0.84, 0.37),
        (0.94, 0.34),
        (1, 0.29),
    )
    relief = [
        0.056 * math.sin(3 * i * math.tau / n + phase)
        + 0.034 * math.cos(i * 7 * math.tau / n - phase)
        + rng.uniform(-0.045, 0.045)
        for i in range(n)
    ]
    last = None
    for row, (t, s) in enumerate(stations):
        ring = []
        for i in range(n):
            theta = i * math.tau / n
            radius = s + (relief[i] + rng.uniform(-0.019, 0.019)) * (1 if flat else 0.5)
            radius *= 1 if flat else 1 - 0.44 * max(0, t) ** 2
            z = base + h * (
                t
                + (relief[i] + 0.16 * math.sin(theta + phase))
                * max(0, t)
                * (0.28 if flat else 0.74)
            )
            ring.append(
                at(
                    d + a * (math.cos(theta) * radius + lean * max(t, 0)),
                    off + b * math.sin(theta) * radius,
                    z,
                )
            )
        if last:
            for i in range(n):
                j = (i + 1) % n
                tone = (
                    0x676F4F,
                    0x73765E,
                    0x63674C,
                    0x57564B,
                    0x6E6754,
                    0x49463F,
                    0x726F5F,
                    0x625E51,
                    0x7C7C69,
                )[row - 1]
                rock.face(
                    (last[i], last[j], ring[j], ring[i]),
                    tone,
                    0.81 + 0.26 * math.sin(i * math.tau / n + 0.77) + 1.8 * relief[i],
                )
        last = ring
    for i in range(n):
        rock.face(
            (ring[i], ring[(i + 1) % n], at(d + a * lean, off, base + 1.02 * h)),
            0x81846D,
        )


def horizon(rock, cap):
    cap.mesh.uvs = []

    def plate(points, uv):
        cap.face(points, 0xFFFFFF)
        cap.mesh.uvs.extend(uv)

    # The original ice cap panorama sits behind the near, sculpted ice.
    x, y, z = at(12850, 80, -185)
    plate(
        (
            (x, y + 2475, z),
            (x, y - 2475, z),
            (x, y - 2475, z + 1040),
            (x, y + 2475, z + 1040),
        ),
        ((0, 0), (1, 0), (1, 1), (0, 1)),
    )
    x, y, z = at(2780, 960, -75)
    plate(
        (
            (x - 1900, y, z),
            (x + 1900, y, z),
            (x + 1900, y, z + 510),
            (x - 1900, y, z + 510),
        ),
        ((0.01, 0), (0.26, 0), (0.26, 1), (0.01, 1)),
    )
    for side in (-1, 1):
        last = None
        for d in range(-130, 11700, 49):
            distance = 690 + 111 * math.sin(d / 480) + 85 * math.cos(d / 170)
            top = (
                height(d)
                + 95
                + 38 * math.sin(d / 380 + side)
                + 24 * math.cos(d / 113)
                + 11 * math.sin(d / 48)
            )
            base = height(d) - 32
            # Carry the distant ridgeline below sea level on the open coast
            # instead of leaving either end of the strip suspended in the sky.
            if side < 0:
                top += (
                    (base - top) * smooth(3010, 3550, d) * (1 - smooth(5610, 6140, d))
                )
            row = [
                at(d, side * (distance + x), base + (top - base) * f)
                for x, f in (
                    (-213, 0),
                    (-115, 0.26),
                    (-43, 0.61),
                    (0, 0.90),
                    (61, 1),
                    (130, 0.77),
                    (206, 0),
                )
            ]
            if last:
                for i, tone in enumerate(
                    (0x646153, 0x626556, 0x67645C, 0x73706A, 0x837E76, 0x6F6C65)
                ):
                    rock.face(
                        (last[i], row[i], row[i + 1], last[i + 1]),
                        tone,
                        0.93 + 0.11 * math.sin(d / 134),
                    )
            last = row
    for shape in (
        (485, 205, 237, 136, 87, True),
        (690, 397, 239, 193, 126),
        (1300, 234, 264, 130, 144),
        (1656, -245, 145, 118, 113, True),
        (2780, -276, 259, 134, 133, True),
        (3618, 310, 290, 189, 175),
        (4280, 238, 206, 148, 131),
        (4588, 258, 147, 109, 66),
        (6490, -264, 375, 178, 63, True),
        (6650, 317, 390, 214, 74),
        (7570, -323, 240, 171, 165, True),
        (8160, 196, 292, 127, 158, True),
        (9315, 549, 235, 184, 169),
        (9450, 79, 312, 49, 81, True),
        (9300, -489, 302, 197, 163, True),
        (9910, 212, 149, 84, 119),
        (10651, -241, 224, 135, 135, True),
        (11460, -239, 393, 168, 76, True),
        (11650, 102, 277, 72, 54),
    ):
        fell(rock, *shape)


def landmarks(k, painted):
    rock = Batch(k, "Basalt")
    glacier = Batch(k, "Glacier")
    falls = Batch(k, "Falls")
    water = Batch(k, "GlacialWater")
    bergs = Batch(k, "Icebergs")
    road_life(painted)
    pasture(Batch(k, "Grazers"))
    midsummer(rock)
    cliffs_and_falls(rock, water, falls, 1665, -64, 7, 56, True)
    cliffs_and_falls(rock, water, falls, 2661, -83, 27, 59, False)
    coast(rock, water)
    lava(rock)
    braided_river(rock, water)
    outlet(rock, glacier, (9220, 247, 44), (9760, 446, 139), 111, 245)
    outlet(rock, glacier, (9310, -215, 44), (9950, -457, 155), 106, 278)
    lagoon(water, bergs)
    outlet(rock, glacier, (11255, 191, 49), (12027, 638, 117), 157, 347)
    horizon(rock, Batch(k, "IceCap"))
