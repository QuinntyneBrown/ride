"""Stops along the rim. Lateral offsets in this module are positive to the left."""

import math

from worldkit import Painted, lin


def beam(batch, a, b, r, colour, sides=6):
    from mathutils import Vector

    a, b = Vector(a), Vector(b)
    axis = (b - a).normalized()
    v = axis.cross(Vector((0, 0, 1) if abs(axis.z) < 0.9 else (1, 0, 0))).normalized() * r
    u = v.cross(axis)
    last = None
    for k in range(sides + 1):
        angle = k * math.tau / sides
        offset = math.cos(angle) * u + math.sin(angle) * v
        pair = (tuple(a + offset), tuple(b + offset))
        if last:
            batch.face((last[0], pair[0], pair[1], last[1]), (colour,) * 4)
        last = pair


def tint(tone, gain):
    return tuple(c * gain for c in tone[:3]) + (1.0,)


LIMESTONE = [lin(t) for t in (0xB7845B, 0xCE9463, 0xB5734D, 0xAD6D49, 0xE2AE74, 0x965134)]
SOLES = lin(0x302B2D)
SLATE = lin(0x46525B)
ASPHALT = lin(0x6B625F)
PALE = lin(0xE6CEA6)
POST = lin(0x4F3424)
SUN = lin(0xF8B94F)
FIR = lin(0x234431)
SKY = lin(0x638A94)


def person(art, pt, h, shirt, hat, seated=False):
    """Arms hang at the sides or over the knees. Local forward is +X."""
    skin = lin(0xBA7352 if hat else 0x8F533E)
    cloth = lin(shirt)
    waist = 0.62 if seated else 0.82
    for side in (-1, 1):
        x = 0.418 if seated else 0.06 * side
        y = 0.114 * side
        art.box(pt(x + 0.049, y, 0), (0.233, 0.134, 0.085), h, SOLES)
        knee = pt(x * 0.91, y, 0.474)
        beam(art, pt(x, y, 0.061), knee, 0.065, SLATE)
        beam(art, knee, pt(0, y, waist), 0.093, SLATE)
        elbow = pt(0.067, 0.255 * side, waist + 0.212)
        beam(art, pt(0, 0.206 * side, waist + 0.468), elbow, 0.080, cloth)
        beam(art, elbow, pt(0.372 if seated else 0.128, 0.179 * side, waist - 0.044), 0.060, skin)
    art.tube(pt(0, 0, waist - 0.12), 0.19, 0.24, 0.61, tint(cloth, 0.54), cloth, 8, cap=cloth)
    art.tube(pt(0, 0, waist + 0.48), 0.085, 0.103, 0.093, skin, skin, 7)
    art.tube(pt(0.012, 0, waist + 0.532), 0.077, 0.138, 0.063, skin, skin, 8)
    art.tube(pt(0.012, 0, waist + 0.595), 0.138, 0.144, 0.161, skin, skin, 8, cap=skin)
    art.tube(pt(-0.047, 0, waist + 0.643), 0.138, 0.157, 0.121, SOLES, SOLES, 8, cap=SOLES)
    art.tube(pt(-0.023, 0, waist + 0.741), 0.16, 0.082, 0.097, SOLES, SOLES, 8, cap=SOLES)
    # Sunglasses, a small nose and a sunlit collar. Visitors
    # waiting by the path carry daypacks in several colours.
    art.box(pt(0.153, 0, waist + 0.632), (0.047, 0.054, 0.061), h, tint(skin, 1.19))
    art.box(pt(0.147, 0, waist + 0.688), (0.018, 0.095, 0.014), h, SOLES)
    for side in (-1, 1):
        art.box(pt(0.143, 0.065 * side, waist + 0.658), (0.032, 0.092, 0.061), h - 0.23 * side, SLATE)
        beam(art, pt(0.12, 0.098 * side, waist + 0.693), pt(-0.03, 0.142 * side, waist + 0.681), 0.009, SOLES, 4)
        beam(
            art,
            pt(0.193, 0.135 * side, waist + 0.49),
            pt(0.224, 0.025 * side, waist + 0.39),
            0.027,
            tint(cloth, 1.38),
            5,
        )
    if not seated and (hat or shirt % 3 == 1):
        pack = lin(0x28565C if hat else 0x85422E)
        art.box(pt(-0.224, 0, waist + 0.024), (0.247, 0.367, 0.467), h, pack)
        art.box(pt(-0.328, 0, waist + 0.079), (0.104, 0.292, 0.171), h, tint(pack, 1.56))
        for side in (-1, 1):
            beam(
                art,
                pt(-0.266, 0.121 * side, waist + 0.428),
                pt(0.144, 0.143 * side, waist + 0.507),
                0.031,
                pack,
                5,
            )
            beam(
                art, pt(0.144, 0.143 * side, waist + 0.507), pt(0.164, 0.147 * side, waist + 0.105), 0.029, pack, 5
            )
    if hat:
        art.tube(pt(0.044, 0, waist + 0.727), 0.196, 0.20, 0.035, PALE, PALE, 9, cap=PALE)
        art.tube(pt(0, 0, waist + 0.74), 0.153, 0.108, 0.129, lin(0x9D6443), PALE, 9, cap=PALE)


def frame(x, y, z, h):
    u, v = math.cos(h), math.sin(h)

    def pt(a, b, c):
        return x + a * u - b * v, y + a * v + b * u, z + c

    return pt


class Rim:
    def __init__(self, k, art, pos, elevation, direction, rim):
        self.k = k
        self.art = art
        self.pos = pos
        self.elevation = elevation
        self.heading = direction
        self.lip = rim
        self.rng = k.rng

    def frame(self, d, left, rise=0.13, turn=0, *, level=None):
        x, y = self.pos(d, left)
        z = self.elevation(d) + rise if level is None else level
        h = self.heading(d) + turn
        return frame(x, y, z, h), h

    def point(self, d, left, rise):
        return (*self.pos(d, left), self.elevation(d) + rise)

    def platform(self, a, b, inset, edge, rise, colour):
        # Fit the four edges of each slab to the grade including the crest.
        inset, edge = sorted((inset, edge), reverse=True)
        for d in range(a, b):
            for side, start, end in ((edge, d, d + 1), (inset, d + 1, d)):
                self.art.face(
                    (
                        self.point(start, side, -0.36),
                        self.point(end, side, -0.36),
                        self.point(end, side, rise),
                        self.point(start, side, rise),
                    ),
                    (tint(colour, 0.52),) * 4,
                )
            shade = tint(colour, 0.96 + 0.04 * math.cos(d * 3))
            self.art.face(
                (
                    self.point(d, inset, rise),
                    self.point(d, edge, rise),
                    self.point(d + 1, edge, rise),
                    self.point(d + 1, inset, rise),
                ),
                (shade,) * 4,
            )
        for d, start, end in ((a, edge, inset), (b, inset, edge)):
            self.art.face(
                (
                    self.point(d, start, rise),
                    self.point(d, end, rise),
                    self.point(d, end, -0.33),
                    self.point(d, start, -0.33),
                ),
                (tint(colour, 0.63),) * 4,
            )

    def stop(self):
        art = self.art
        self.platform(79, 120, -4.43, -10.8, 0.018, ASPHALT)
        self.platform(87, 110, -4.68, -5.94, 0.13, lin(0xBB9D77))
        # The waiting island is separate from the stepped entrance.
        for d in range(88, 110):
            art.face(
                (
                    self.point(d, -5.875, 0.138),
                    self.point(d, -5.93, 0.138),
                    self.point(d + 1, -5.93, 0.138),
                    self.point(d + 1, -5.875, 0.138),
                ),
                (SUN,) * 4,
            )
        for i, colour in enumerate((0xE8C972, 0x4A86B7, 0xB54F32)):
            pt, h = self.frame(96.72 + 1.51 * i, -5.27 - 0.17 * (i % 2), turn=-1.72 - 0.23 * i)
            person(art, pt, h, colour, i < 2)
        pt, h = self.frame(102, -5.45, turn=0.24)
        art.tube(pt(0, 0, -0.06), 0.071, 0.071, 3.54, POST, POST)
        orange = lin(0xF96D1F)
        art.box(pt(0, 0, 2.41), (0.092, 1.086, 1.31), h, PALE)
        art.box(pt(-0.05, 0, 2.462), (0.041, 0.982, 1.206), h, orange)
        # Shuttle pictogram with two tyres, headlamps and split windscreen.
        art.box(pt(-0.081, 0, 2.784), (0.034, 0.642, 0.584), h, PALE)
        for side in (-1, 1):
            art.box(pt(-0.086, 0.215 * side, 2.705), (0.037, 0.094, 0.111), h, POST)
            art.box(pt(-0.1, 0.141 * side, 3.043), (0.039, 0.253, 0.207), h, POST)
            art.box(pt(-0.108, 0.217 * side, 2.86), (0.032, 0.077, 0.057), h, POST)
        for d in (84, 115):
            # Bold raised chevrons on the approach and departure ends.
            g, _ = self.frame(d, -7.76, 0.029)
            for v in (-1, 1):
                art.face(
                    (g(-0.88, 0, 0), g(0.46, v * 0.82, 0.043), g(0.88, v * 0.82, 0.054), g(-0.47, 0, 0.013))[::-v],
                    (PALE,) * 4,
                )
        # Timber shelter with rafters. The large overhang keeps the bench in shade.
        g, h = self.frame(107.4, -12.55, -0.32)
        for x in (-2.86, 0, 2.86):
            for y in (-1, 1):
                art.box(g(x, y, -0.35), (0.21, 0.21, 3.49), h, POST)
                beam(art, g(x, y, 2.22), g(x + 0.74 * (1 if x <= 0 else -1), y, 3.1), 0.076, POST)
            beam(art, g(x, -1.32, 3.08), g(x, 1.32, 3.08), 0.116, POST)
        art.roof(g(0, 0, 3.11), 6.65, 2.23, 0.85, h, FIR)
        for y in (-1.13, 1.13):
            art.box(g(0, y, 3.01), (6.84, 0.16, 0.182), h, POST)
        art.box(g(0, 0, -0.23), (7.12, 3.175, 0.413), h, lin(0xC2AD85))
        for x in (-1.53, 1.53):
            art.box(g(x, -0.624, 0.16), (0.196, 0.32, 0.44), h, POST)
        art.box(g(0, -0.624, 0.58), (3.75, 0.46, 0.096), h, lin(0xA75F37))

    def loop(self):
        art = self.art
        pt, _ = self.frame(10163, -23.65, level=2250.62)

        def ellipse(a, w, z):
            return pt((21 + w) * math.cos(a), -(15 + w) * math.sin(a), z)

        # Flat elliptical turnout with a raised island, continuous outer
        # edge line and two cuts to the sloping carriageway.
        for i in range(96):
            a = i * math.tau / 96
            b = (i + 1) * math.tau / 96
            for w0, z0, w1, z1, tone in (
                (3.64, -0.53, 3.64, 0, SLATE),
                (3.64, 0, 3.27, 0, ASPHALT),
                (3.27, 0, 3.17, 0, PALE),
                (3.17, 0, -3.67, 0, ASPHALT),
                (-3.67, 0, -3.67, 0.14, PALE),
                (-3.67, 0.14, -3.94, 0.14, PALE),
                (-3.94, 0.14, -3.94, 0.112, POST),
            ):
                art.face(
                    (ellipse(b, w0, z0), ellipse(a, w0, z0), ellipse(a, w1, z1), ellipse(b, w1, z1)), (tone,) * 4
                )
            art.face((pt(0, 0, 0.112), ellipse(b, -3.94, 0.112), ellipse(a, -3.94, 0.112)), (lin(0xBA8C57),) * 3)
        for i in range(3):
            a = math.tau * (i + 0.27) / 3
            art.face(
                (
                    ellipse(a - 0.053, 0, 0.014),
                    ellipse(a + 0.042, -0.77, 0.014),
                    ellipse(a + 0.026, 0, 0.014),
                    ellipse(a + 0.042, 0.77, 0.014),
                ),
                (PALE,) * 4,
            )
        for side in (-1, 1):
            # Connect to two windows of the ellipse on its western side.
            center = -math.pi * 0.5 + side * 0.56
            for i in range(6):
                a = center + (i - 3) * 0.063
                b = center + (i - 2) * 0.063
                near = self.point(10163 + 12 * side + i - 3, -4.44, 0.008)
                far = self.point(10163 + 12 * side + i - 2, -4.44, 0.008)
                art.face((near, ellipse(a, 3.64, 0), ellipse(b, 3.64, 0), far), (ASPHALT,) * 4)
        for x, y in ((-11, -3), (2, 6), (9, -4), (12, 1)):
            for side in (-1, 1):
                art.tube(pt(x + 0.185 * side, y, 0.112), 0.71, 0.133, 0.345, POST, lin(0x829038), 8, cap=FIR)

    def parapet(self, a, b, left):
        """Stagger the joints and offset the cap stones slightly."""
        for row in range(4):
            d = a
            while d < b - 0.082:
                cap = row == 3
                length = min(b - d, self.rng.uniform(0.86, 1.66) if cap else self.rng.uniform(0.37, 0.92))
                z = row * 0.218 - (0.395 if not row else 0.007)
                pt, h = self.frame(d + 0.5 * length, left + 0.022 * math.sin(d))
                tone = lin(self.rng.choice((0xD5A577, 0xC79664, 0xE5BC8A))) if cap else self.rng.choice(LIMESTONE)
                self.art.box(
                    pt(0, 0, z),
                    (
                        length - 0.012,
                        0.593 if cap else 0.521 + 0.044 * math.sin(5 * d),
                        0.143 if cap else 0.209 if row else 0.59,
                    ),
                    h + 0.031 * math.sin(d),
                    tone,
                    0.636,
                )
                d += length

    def grandview(self):
        art = self.art
        pt, h = self.frame(2065.8, 8.43, turn=0.42)
        for side in (-1, 1):
            art.box(pt(0, side * 1.133, -0.173), (0.162, 0.162, 2.674), h, POST)
        art.box(pt(0, 0, 0.825), (0.179, 2.48, 1.433), h, POST)
        art.box(pt(-0.10, 0, 0.911), (0.025, 2.28, 1.262), h, PALE)
        art.box(pt(-0.123, 0, 1.867), (0.04, 2.198, 0.246), h, FIR)
        for i in range(8):
            art.box(pt(-0.126, -0.482, 1.04 + 0.102 * i), (0.052, 0.669 + 0.126 * math.sin(i), 0.029), h, POST)
        for i in range(12):
            art.box(pt(-0.128, 0.53, 1 + 0.07 * i), (0.051, 0.853 - 0.051 * i, 0.071), h, LIMESTONE[(i // 2) % 6])
        art.roof(pt(0, 0, 2.21), 0.573, 2.536, 0.34, h, FIR)

        # A short flight crosses the gravel shoulder before dropping below
        # the lip. A stone footing holds up the landing.
        d = 2070
        end = self.lip(d)
        pt, h = self.frame(d, 0)
        art.box(pt(0, (9.65 + end) * 0.5, -0.417), (2.47, end - 9.56, 0.409), h, lin(0xBA9160))
        for i in range(12):
            left = end + 0.23 + 0.41 * i
            level = -0.177 * (i + 1)
            art.box(pt(0, left, level - 1.175), (2.08, 0.457, 1.17), h, lin(0xBB8355))
            beam(art, pt(-1.02, left + 0.201, level), pt(1.02, left + 0.201, level), 0.085, POST)
            for side in (-1, 1):
                art.tube(pt(side * 0.848, left + 0.28, level - 0.37), 0.054, 0.054, 0.426, POST, POST, 6, cap=POST)
        for side in (-1, 1):
            for left in (9.6, (9.6 + end) * 0.5, end):
                art.tube(pt(side * 1.133, left, -0.07), 0.099, 0.089, 1.22, POST, POST, 8, cap=POST)
            beam(art, pt(side * 1.133, 9.57, 1.073), pt(side * 1.133, end + 0.022, 1.073), 0.074, POST)

    def juniper(self, d, left, scale=1.0):
        """Fluted wood rising out of a rock pocket into clumps of scale leaves."""
        x, y = self.pos(d, left)
        ground = self.k.height_at(x, y)
        pt = frame(x, y, ground, self.heading(d) + 0.26)

        def p(x, y, z):
            return pt(x * scale, y * scale, z * scale)

        art = self.art
        # Three strands wind around the bole. One carries into a dead snag.
        trunk = (
            (-1.0, 0.21, -0.28),
            (-0.3, 0.06, 0.21),
            (0, 0, 0.41),
            (0.49, -0.23, 0.86),
            (0.43, 0.13, 1.39),
            (0.82, 0.65, 2.0),
            (0.65, 0.86, 2.53),
        )
        for i, colour in enumerate((0x6E371E, 0xB26836, 0xD7AE73)):
            last = None
            for n, (x, y, z) in enumerate(trunk):
                a = n * 1.15 + i * 2.09
                radius = 0.1 + 0.075 * math.cos(n * 0.75)
                point = p(x + radius * math.cos(a), y + radius * math.sin(a), z)
                if last:
                    beam(art, last, point, scale * (0.163 - 0.0095 * abs(n - 3)), lin(colour), 6)
                last = point
        for i in range(11):
            a = 2.399 * i
            x = 1.34 * math.cos(a) + 0.37
            y = 1.12 * math.sin(a) + 0.27
            z = 2.37 + i * 0.188
            elbow = p(0.3 + 0.638 * x, 0.628 * y, z - 0.797)
            beam(art, p(*trunk[4 if i < 6 else 5]), elbow, 0.124 * scale, lin(0x7D482B))
            beam(art, elbow, p(x, y, z), 0.081 * scale, lin(0xA8653D))
            beam(art, elbow, p(x + 0.26, y - 0.446, z - 0.367), 0.051 * scale, lin(0xC19656))
            if i == 2:
                continue
            for j in range(6):
                u = x + 0.463 * math.cos(a + j * 2.14)
                v = y + 0.482 * math.sin(a + j * 2.14)
                w = z - 0.441 + 0.37 * math.sin(a + j * 1.61)
                a0 = lin(self.rng.choice((0x305140, 0x345639, 0x436638, 0x647436, 0x788340)))
                art.tube(p(u, v, w), 0.158 * scale, 0.478 * scale, 0.349 * scale, tint(a0, 0.42), a0, 6)
                art.tube(
                    p(u, v, w + 0.349), 0.478 * scale, 0.055 * scale, 0.451 * scale, a0, tint(a0, 1.51), 6, cap=a0
                )

    def talk(self):
        art = self.art
        self.platform(13245, 13264, -4.76, -17.65, 0.13, lin(0xCAB28A))
        floor, h = self.frame(13254.8, -7.19)

        def arc(r, a, z):
            return floor(r * math.cos(a), r * math.sin(a), z)

        shirts = (0x516E9D, 0xB64130, 0x829454, 0xE5A241, 0x489AA0, 0x995882)
        for j in range(4):
            radius = 3.17 + j * 1.434
            count = 5 + j * 2
            z = 0.084 + j * 0.263
            for i in range(count):
                a = -2.496 + i * 1.94 / count
                b = a + 1.94 / count
                mid = 0.5 * (a + b)
                # Step riser, tread and outside face. A shaded break between
                # seats leaves an aisle through the middle of the fan.
                for r0, z0, r1, z1, tone in (
                    (radius - 0.75, -0.135, radius - 0.75, z, LIMESTONE[(i + j) % 6]),
                    (radius - 0.75, z, radius + 0.75, z, PALE),
                    (radius + 0.75, z, radius + 0.75, -0.135, LIMESTONE[(i + j) % 6]),
                ):
                    art.face((arc(r0, b, z0), arc(r0, a, z0), arc(r1, a, z1), arc(r1, b, z1)), (tone,) * 4)
                for side in (a, b):
                    art.face(
                        (
                            arc(radius - 0.75, side, z),
                            arc(radius + 0.75, side, z),
                            arc(radius + 0.75, side, -0.19),
                            arc(radius - 0.75, side, -0.19),
                        ),
                        (LIMESTONE[3],) * 4,
                    )
                if i == count // 2:
                    continue
                centre = arc(radius + 0.06, mid, z)
                yaw = h + mid + math.pi
                pt = frame(*centre, yaw)
                art.box(pt(0, 0, -0.043), (0.312, 0.36, 0.507), yaw, POST)
                art.box(pt(0, 0, 0.427), (0.471, 0.989, 0.093), yaw, lin(0xAF6B40))
                if (i + 3 * j) % 7 in (2, 4, 6):
                    continue
                person(art, pt, yaw, shirts[(2 * j + 3 * i) % 6], (i + j) % 3 == 1, True)
        for side in (-2.496, -0.556):
            for r in (2.4, 4.97, 7.28, 8.29):
                z = 0.12 + 0.202 * (r - 2.4)
                art.tube(arc(r, side, -0.075), 0.053, 0.053, 0.948 + z, POST, POST)
            beam(art, arc(2.4, side, 0.973), arc(8.29, side, 2.175), 0.057, POST)

    def tower(self):
        """Cylindrical stone work in the Watchtower's own long-range mesh."""
        tower = Painted(self.k, "paint")
        tower.b.name = "Watchtower"
        pt, h = self.frame(13342, 14, -0.125)

        # The base of the tower and the circular viewing room meet along
        # a strip of shorter roof. Keep the dark reveals within the masonry.
        def wall(x, y, base, slope, height, rows, wedges, view):
            def at(angle, z, inset=0):
                r = base - z * slope - inset
                return pt(x + r * math.cos(angle), y + r * math.sin(angle), z)

            def face(a, b, u, v, r, s, tone):
                tower.face((at(a, u, r), at(b, u, r), at(b, v, s), at(a, v, s)), (tone,) * 4)

            for row in range(rows):
                foot = height * row / rows
                top = height * (row + 1) / rows
                for j in range(wedges):
                    # Square grouped openings just below the high parapet,
                    # isolated slots and a recessed timber portal below.
                    window = (
                        (
                            (row in (10, 11, 19, 20, 28, 29) and (j - row // 9 * 3) % 12 == 0)
                            or (rows - 7 <= row < rows - 4 and j % 6 in (1, 2))
                        )
                        if view
                        else (3 <= row <= 6 and j % 6 in (0, 1, 2))
                    )
                    if not view and row <= 5 and 27 <= j <= 29:
                        window = True
                    a = j * math.tau / wedges
                    b = a + math.tau / wedges
                    if window:
                        face(a, b, foot, top, 0.458, 0.458, lin(0x24222A))
                        for angle in (a, b):
                            tower.face(
                                (at(angle, foot), at(angle, top), at(angle, top, 0.458), at(angle, foot, 0.458)),
                                (lin(0x58372D),) * 4,
                            )
                        face(a, b, foot, foot, 0, 0.458, LIMESTONE[0])
                        face(a, b, top, top, 0.458, 0, lin(0x462E23))
                        continue
                    face(a, b, foot, top, 0.085, 0.085, lin(0x734E3A))
                    light = 0.651 + 0.416 * math.cos(a - 2.15)
                    colour = tint(self.rng.choice(LIMESTONE), light * (0.888 if top < 7 else 1.13))
                    depth = -0.123 if row in (rows - 9, rows - 4, rows - 1) else self.rng.uniform(-0.063, 0.052)
                    # One or two dressed stones per bay, a narrow mortar joint
                    # and a small projecting bevel that catches the light.
                    mid = a + (b - a) * self.rng.uniform(0.28, 0.65)
                    for start, end in ((a, mid), (mid, b)) if (row + j) % 3 else ((a, b),):
                        face(start, end - 0.003, foot, foot + 0.064, 0.083, depth, tint(colour, 0.62))
                        face(start, end - 0.003, foot + 0.064, top - 0.05, depth, depth, colour)
                        face(start, end - 0.003, top - 0.05, top, depth, 0.083, tint(colour, 1.31))
                        colour = tint(colour, 0.85 + 0.29 * math.cos(row + j))
            rim = base - slope * height
            tower.tube(pt(x, y, height - 0.12), rim, rim, 0.12, POST, POST, wedges, cap=POST)
            for j in range(wedges):
                a = j * math.tau / wedges
                b = (j + 1) * math.tau / wedges
                colour = tint(LIMESTONE[(j * 7) % 6], 0.787 + 0.42 * math.cos(a - 2.15))
                z = height + (
                    0.143 if not view else (0.752 if j % 5 in (0, 1, 2) else 0.218) + 0.083 * math.cos(j)
                )
                face(a, b, height, z, -0.042, -0.042, colour)
                face(a, b, height, z, 0.42, 0.42, tint(colour, 0.56))
                face(a, b, z, z, 0.42, -0.042, tint(colour, 1.24))
                for edge in (a, b):
                    tower.face(
                        (at(edge, height, -0.042), at(edge, z, -0.042), at(edge, z, 0.42), at(edge, height, 0.42)),
                        (tint(colour, 0.64),) * 4,
                    )

        wall(0, 0, 5.276, 0.072, 22.38, 46, 30, True)
        wall(-1.87, 8.24, 7.43, 0.103, 4.86, 10, 48, False)
        tower.box(pt(-1.87, 4.94, -0.44), (7.53, 4.66, 5.12), h, LIMESTONE[2])
        # Low retaining wall and stone-paved entrance from the path.
        self.platform(13327, 13361, 4.71, 31.1, 0.103, lin(0xB7885C))
        for side in (-1, 1):
            for i in range(7):
                tower.box(
                    pt(-10.23 + 0.899 * i, 3.67 + side * 1.263, 0.12), (0.875, 0.487, 0.589), h, LIMESTONE[i % 6]
                )
        for i in range(4):
            tower.box(pt(-8.06 + 0.724 * i, 3.67, 0.204), (0.717, 2.04, 0.147 * i + 0.131), h, PALE)

    def navajo(self):
        art = self.art
        # Signs are just inside the terrace, facing a rider coming from Lipan.
        pt, h = self.frame(10180, 6.88, turn=0.24)
        for side in (-1, 1):
            art.box(pt(0, 1.49 * side, -0.06), (0.194, 0.174, 2.52), h, POST)
            art.box(pt(0, 1.49 * side, -0.036), (0.303, 0.31, 0.501), h, LIMESTONE[1])
        art.box(pt(0, 0, 1.763), (0.240, 3.887, 1.012), h, POST)
        art.box(pt(0, 0, 2.765), (0.327, 3.99, 0.086), h, LIMESTONE[3])
        self.loop()
        # Parking pad east of the turnaround. Each car is parked nose in,
        # with its axles parallel to the rim and all four wheels on the pad.
        pt, h = self.frame(10205, -11, 0.11)
        art.box(pt(0, 0, -0.724), (13.84, 8.876, 0.724), h, ASPHALT)
        for i in range(5):
            art.box(pt(3.317 * (i - 2), -1.17, 0.009), (0.067, 5.69, 0.008), h, PALE)
        for i, colour in enumerate((0xB0452F, 0x618880, 0xDFC78A, 0x284357)):
            if i == 1:
                continue
            x = 3.317 * (i - 1.5)
            art.box(pt(x, -3.783, 0), (1.726, 0.221, 0.12), h, PALE)
            self.car(frame(*pt(x, -1.116, 0.001), h - math.pi / 2), h - math.pi / 2, lin(colour))

    def car(self, pt, h, tone):
        art = self.art
        art.box(pt(0, 0, 0.31), (4.377, 1.828, 0.632), h, tone)
        art.box(pt(-0.29, 0, 0.932), (2.31, 1.692, 0.624), h, SLATE)
        art.box(pt(-0.305, 0, 1.534), (2.46, 1.751, 0.119), h, tone)
        for end in (-1, 1):
            art.box(pt(end * 2.175, 0, 0.414), (0.114, 1.83, 0.135), h, SLATE)
            art.box(pt(end * 2.221, 0, 0.59), (0.034, 0.44, 0.167), h, PALE)
            for side in (-1, 1):
                art.box(
                    pt(end * 2.181, 0.681 * side, 0.651),
                    (0.061, 0.338, 0.22),
                    h,
                    lin(0xED3622 if end < 0 else 0xFFE39C),
                )
                art.box(pt(-0.327 + end * 0.559, 0.85 * side, 0.985), (0.943, 0.02, 0.48), h, SKY)
                # Spoke caps sit just outside the tyre.
                x = end * 1.346
                beam(art, pt(x, 0.731 * side, 0.339), pt(x, 0.976 * side, 0.339), 0.339, SOLES, 12)
                tread = [
                    pt(
                        x + 0.339 * math.cos(a * math.tau / 12),
                        0.976 * side,
                        0.339 + 0.339 * math.sin(a * math.tau / 12),
                    )
                    for a in range(12)
                ]
                art.face(tread, (SOLES,) * 12)
                beam(art, pt(x, 0.974 * side, 0.339), pt(x, 0.99 * side, 0.339), 0.205, PALE, 10)
                rim = [
                    pt(
                        x + 0.205 * math.cos(a * math.tau / 10),
                        0.99 * side,
                        0.339 + 0.205 * math.sin(a * math.tau / 10),
                    )
                    for a in range(10)
                ]
                art.face(rim, (PALE,) * 10)
                art.box(pt(-0.283 + end * 1.139, 0.819 * side, 0.923), (0.075, 0.086, 0.627), h, tone)
                beam(
                    art,
                    pt(-0.253 + end * 1.126, 0.793 * side, 1.494),
                    pt(-0.253 + end * 1.526, 0.793 * side, 0.957),
                    0.063,
                    tone,
                )
            corners = (
                pt(-0.253 + end * 1.14, 0.79, 1.51),
                pt(-0.253 + end * 1.14, -0.79, 1.51),
                pt(-0.253 + end * 1.54, -0.79, 0.933),
                pt(-0.253 + end * 1.54, 0.79, 0.933),
            )
            art.face(corners, (SKY, SKY, SLATE, SLATE))

    def limestone(self, d, left, r, h):
        # A broken block overhangs the dark lower seam. Vary the split
        # around the rim so successive blocks don't tile like bricks.
        art = self.art
        x, y = self.pos(d, left)
        z = self.k.height_at(x, y)
        a = self.rng.uniform(0, math.tau)
        q = frame(x, y, z, a)
        foot = shade = self.rng.choice(LIMESTONE)
        last = None
        for level, scale, gain in (
            (-0.44, 0.82, 0.44),
            (0.27, 0.85, 0.72),
            (0.31, 1, 0.56),
            (0.73, 0.957, 0.91),
            (1, 0.73, 1.04),
        ):
            tone = tint(shade, gain)
            rim = []
            for i, rad in enumerate((0.79, 1.0, 1.165, 0.859, 0.98, 0.88, 1.152, 0.97)):
                angle = i * math.pi / 4
                spread = r * scale * (rad + 0.066 * math.sin(3.3 * i + 4 * level + a))
                width = spread * math.cos(angle)
                depth = 0.73 * spread * math.sin(angle)
                rim.append(q(width, depth, h * level + 0.167 * h * math.cos(i * 1.2 + a)))
            if last:
                for i in range(8):
                    art.face((last[i - 1], last[i], rim[i], rim[i - 1]), (foot, foot, tone, tone))
            foot = tone
            last = rim
        art.face(last, (tint(shade, 1.4),) * 8)

    def yucca(self, d, left, r):
        """Blade-like leaves on a low rosette with seed stalks in season."""
        art = self.art
        x, y = self.pos(d, left)
        z = self.k.height_at(x, y)
        pt = frame(x, y, z, 2.4 * d)
        for i in range(19):
            t = i / 19
            a = i * 2.399
            extent = r * (1 - 0.632 * t)
            h = r * (0.39 + 0.524 * t + 0.22 * math.cos(4.216 * i))
            u, v = math.cos(a) * extent, math.sin(a) * extent
            shoulder = pt(0.42 * u, 0.42 * v, h * 0.61)
            tip = pt(u, v, h)
            base = pt(0, 0, -0.061)
            leaf = lin(self.rng.choice((0x738744, 0x758948, 0x9D964E, 0x9A9B62, 0x546849)))
            for side in (-1, 1):
                edge = pt(0.42 * u - 0.095 * side * v, 0.42 * v + 0.095 * side * u, h * 0.49)
                art.face((base, edge, tip, shoulder), (FIR, leaf, PALE, tint(leaf, 1.26)))
        if self.rng.random() < 0.39:
            art.tube(pt(0, 0, 0), 0.019, 0.01, 1.63 * r, POST, LIMESTONE[0], 5)
            for i in range(10):
                u = 0.054 * math.sin(2.399 * i)
                v = 0.054 * math.cos(2.399 * i)
                art.tube(pt(u, v, r * (1.026 + i * 0.057)), 0.049, 0.011, 0.13, SUN, PALE, 5)

    def bloom(self, d, left):
        """Yellow heads scattered over a round clump of silvery foliage."""
        art = self.art
        x, y = self.pos(d, left)
        z = self.k.height_at(x, y)
        pt = frame(x, y, z, 0.49 * d)
        leaf = lin(0x879164)
        for i in range(9):
            a = i * 2.399
            u, v = 0.098 * math.sqrt(i) * math.cos(a), 0.098 * math.sqrt(i) * math.sin(a)
            top = 0.216 + 0.081 * math.cos(i * 1.27) - 0.0085 * i
            art.tube(pt(u, v, -0.04), 0.046, 0.127, top + 0.04, FIR, leaf, 6, cap=leaf)
            art.tube(pt(u, v, top), 0.03, 0.046, 0.052, lin(0xD87E26), SUN, 6, cap=SUN)

    def verge(self):
        for d0, a, b, left, steps in (
            (80, -27, 69, True, 26),
            (80, -4, 45, False, 15),
            (2050, -21, 62, False, 24),
            (4480, -12, 70, False, 26),
            (7220, -43, 57, False, 31),
            (10160, -37, 7, False, 8),
            (13240, -20, 68, False, 21),
            (13240, 68, 90, True, 12),
        ):
            for _ in range(steps):
                d = d0 + self.rng.uniform(a, b)
                width = self.rng.uniform(5.47, 12)
                if left:
                    if width > self.lip(d) - 1.51:
                        continue
                else:
                    width *= -1
                    if 79 < d < 121 or 10124 < d < 10220 or 13244 < d < 13266:
                        continue
                deposit = self.rng.random()
                if deposit < 0.48:
                    r = self.rng.uniform(0.31, 0.98)
                    self.limestone(d, width, r, r * self.rng.uniform(0.41, 0.78))
                elif deposit < 0.81:
                    self.yucca(d, width, self.rng.uniform(0.337, 0.756))
                else:
                    self.bloom(d, width)
        for d, left in (
            (89.43, 5.94),
            (91.1, 6.36),
            (2060, -6.16),
            (4488, -6.4),
            (7228, -5.733),
            (7236, -5.866),
            (13243, -5.628),
        ):
            self.bloom(d, left)
            self.yucca(d + 0.663, left, 0.579)
        for d, left, scale in (
            (4490, 10.65, 1.15),
            (4509, -10.6, 1.46),
            (7235, -9.5, 1.23),
            (2072, -8.41, 1.3),
            (13267, -9.7, 1.143),
            (110, 9.28, 1.11),
            (10117, -12, 0.69),
        ):
            self.juniper(d, left, scale)

    def grasses(self):
        """Clusters of tawny blades and silvery shrubs inside the tree line."""
        for station in (80, 2050, 4480, 7220, 10160, 13240):
            for i in range(135):
                d = station - 18 + self.rng.uniform(0, 131)
                left = self.rng.choice((-1, 1)) * self.rng.uniform(5.59, 33)
                if left > 0 and (left > self.lip(d) - 1 or station != 80):
                    continue
                if left < 0 and (
                    76 < d < 126 and left > -16 or 10122 < d < 10223 or 13243 < d < 13268 and left > -18
                ):
                    continue
                x, y = self.pos(d, left)
                point = frame(x, y, self.k.height_at(x, y), i)
                size = self.rng.uniform(0.136, 0.526)
                if i % 4 == 2:
                    for j in range(5):
                        leaf = lin(self.rng.choice((0x6D753A, 0x646C43, 0x63724D, 0x809058)))
                        self.art.tube(
                            point(size * 0.65 * math.sin(j * 2.39), size * 0.64 * math.cos(j * 2.39), -0.042),
                            size * 0.469,
                            size * 0.254,
                            size * (1.56 - 0.21 * j),
                            FIR,
                            leaf,
                            5,
                            cap=tint(leaf, 1.42),
                        )
                    continue
                for j in range(12):
                    angle = 2.39 * j
                    u, v = math.cos(angle), math.sin(angle)
                    spread = size * (0.426 + 0.061 * j)
                    foot = point(0.23 * u * spread, 0.23 * v * spread, -0.042)
                    shoulder = point(0.459 * u * spread, 0.459 * v * spread, 0.68 * size)
                    end = point(u * spread, v * spread, size * (0.92 + 0.253 * math.cos(j)))
                    shade = lin(0xD7AE64 if j % 3 else 0x9D9B54)
                    for side in (-1, 1):
                        base = point(
                            0.51 * u * spread + side * 0.122 * v * size,
                            0.51 * v * spread - side * 0.122 * u * size,
                            0.542 * size,
                        )
                        self.art.face((foot, base, end, shoulder), (POST, shade, PALE, shade))

    def pine(self, d, left, scale):
        """A clean stem with flaky orange bark and a broken upper canopy."""
        x, y = self.pos(d, left)
        z = self.k.height_at(x, y)
        art = self.art
        pt = frame(x, y, z, 0.237 * d)

        def p(u, v, w):
            return pt(scale * u, scale * v, scale * w)

        for side in range(10):
            a = math.tau * side / 10
            b = math.tau * (side + 1) / 10
            shade = lin(self.rng.choice((0x6F371A, 0xA3542A, 0x89431F, 0x9A4F25)))
            for lower, r, top, s in (
                (-0.23, 0.46, 0.51, 0.32),
                (0.51, 0.32, 4.24, 0.219),
                (4.24, 0.219, 12, 0.14),
            ):
                art.face(
                    (
                        p(r * math.cos(a), r * math.sin(a), lower),
                        p(r * math.cos(b), r * math.sin(b), lower),
                        p(s * math.cos(b), s * math.sin(b), top),
                        p(s * math.cos(a), s * math.sin(a), top),
                    ),
                    (tint(shade, 0.61), shade, tint(shade, 1.22), shade),
                )
        for i in range(28):
            angle = 2.392 * i
            u, v = math.cos(angle), math.sin(angle)
            length = (0.647 + self.rng.random() * 0.73) * (2.73 - 0.054 * i)
            high = 4.18 + i * 0.271
            base = p(0, 0, high)
            elbow = p(u * length * 0.59, v * length * 0.59, high + 0.14)
            end = p(u * length, v * length, high + 0.856)
            beam(art, base, elbow, 0.067 * scale, POST)
            beam(art, elbow, end, 0.048 * scale, POST)
            if i in (0, 1, 3):
                continue
            for j in range(3):
                a = angle + j * 2
                w = 0.66 * length + 0.12 * math.sin(i)
                centre = p(u * w + 0.41 * math.cos(a), v * w + 0.41 * math.sin(a), high - 0.38 + 0.37 * j)
                tone = lin(self.rng.choice((0x1A442B, 0x2E4F26, 0x435F32, 0x285737)))
                radius = (0.87 - 0.011 * i + 0.072 * j) * scale
                art.tube(
                    (centre[0], centre[1], centre[2] - 0.337 * scale),
                    0.052 * scale,
                    0.73 * radius,
                    0.337 * scale,
                    tint(tone, 0.35),
                    tint(tone, 0.67),
                    6,
                )
                art.tube(centre, 0.73 * radius, radius, 0.4 * scale, tint(tone, 0.67), tone, 6)
                art.tube(
                    (centre[0], centre[1], centre[2] + 0.4 * scale),
                    radius,
                    0.1 * scale,
                    (1.262 + 0.339 * math.sin(i + j)) * scale,
                    tone,
                    tint(tone, 1.46),
                    6,
                    cap=tone,
                )
        art.tube(p(0, 0, 10), 0.957 * scale, 0.01 * scale, 4.22 * scale, FIR, lin(0x577138), 8)

    def terraces(self):
        art = self.art
        for d in (2050, 4480, 10160, 13240):
            self.platform(d - 40, d + 76, 4.703, 9.742, 0.13, lin(0xC7AC8A))
            self.platform(d - 40, d + 76, 4.63, 4.87, 0.149, lin(0xE6C795))
            gaps = {
                2050: ((2068, 2072),),
                4480: ((4488, 4493), (4518, 4528)),
                10160: ((10186, 10199),),
                13240: ((13254, 13276),),
            }
            a = d - 40
            for start, finish in gaps[d]:
                self.parapet(a, start, 9.314)
                a = finish
            self.parapet(a, d + 76, 9.314)
            # Tapered timber barrier at the east end of each overlook.
            for i in range(11):
                pt, h = self.frame(d + 77 + i * 2.6, 7.62, -0.225)
                art.tube(pt(0, 0, -0.2), 0.124, 0.105, 1.323, POST, LIMESTONE[1], 7, cap=POST)
                if i < 10:
                    for up in (0.57, 0.88):
                        beam(art, pt(0, 0, up), self.point(d + 77 + (i + 1) * 2.6, 7.62, up - 0.225), 0.071, POST)
        # The Lipan lip stays low along the line of sight to the Colorado.
        self.platform(7287, 7353, 4.756, 6.811, 0.114, lin(0xC9A877))
        self.parapet(7292, 7353, 6.415)
        for d, left, turn, shirt, cap in (
            (2038, 7.22, 1.83, 0xB45F3A, True),
            (2039.5, 8.55, 1.52, 0x469594, False),
            (2091, 7.88, 0.238, 0x68839C, False),
            (2092, 7.62, 2.64, 0xEBC651, True),
            (4494.61, 8.641, 1.86, 0xE17643, True),
            (4496.35, 8.411, 1.13, 0x366789, False),
            (4497.45, 7.698, 3.27, 0x8EA048, True),
            (4527, 7.711, -0.21, 0x526E86, False),
            (10146.21, 7.5, 2.13, 0xB0402F, True),
            (10147.32, 8.54, 0.78, 0xC49131, False),
            (10187, 7.22, 0.673, 0xDF4D26, True),
            (10188.3, 7.91, 1.94, 0x426781, True),
            (13250.67, 7.898, 1.26, 0x708B68, True),
            (13252.33, 8.272, 1.91, 0xAF4936, False),
            (13285.4, 7.37, -1.73, 0x4C8B76, False),
            (13286.66, 7.62, -2.22, 0xD7892F, True),
        ):
            pt, h = self.frame(d, left, turn=turn)
            person(art, pt, h, shirt, cap)


def overlooks(k, art, pos, elevation, direction, rim):
    drive = Rim(k, art, pos, elevation, direction, rim)
    drive.terraces()
    drive.stop()
    drive.grandview()
    drive.navajo()
    drive.talk()
    drive.tower()
    drive.verge()
    for station, left, scale in (
        (53.0, -7.71, 1.07),
        (61.0, 9.31, 1.33),
        (85.17, 10.83, 1.058),
        (92.7, 8.98, 1.17),
        (97.1, 14.46, 1.363),
        (101.0, -14.73, 1.29),
        (113.0, -18.41, 1.16),
        (119.0, 11.764, 1.26),
        (131.0, -12.33, 1.42),
        (144.7, 8.17, 0.84),
        (2063.0, -12.91, 0.87),
        (10221.0, -13.0, 1.266),
        (84.58, -22.14, 1.258),
        (91.822, 23.24, 0.75),
        (94.73, -31.8, 1.23),
        (97.92, -21.5, 1.34),
        (101.51, 17.32, 0.84),
        (108.07, 20.66, 1.297),
        (113.63, 31, 1.05),
        (116.14, 14.89, 1.15),
        (128.1, -18.65, 1.23),
        (137.89, -16.82, 1.4),
    ):
        drive.pine(station, left, scale)
    drive.grasses()
