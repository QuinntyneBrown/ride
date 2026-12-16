"""Shared geometry for the Eskdale farm, the fort and the valley walls."""

import math

from worldkit import Painted, lin

SLATE = (0x696D6C, 0x686967, 0x868884, 0x817E78, 0x969186, 0x747977, 0x888B89)
MOSS = (0x9E9E63, 0x898743, 0xA9AF6C, 0x889158)


def shade(c, scale):
    return c[0] * scale, c[1] * scale, c[2] * scale, 1.0


def frame(at, h):
    x, y, z = at
    cs, sn = math.cos(h), math.sin(h)

    def q(u, v, w=0):
        return (x + u * cs - v * sn, y + u * sn + v * cs, z + w)

    return q


def beam(art, a, b, r, colour, top=None, sides=5):
    """Timbers, the stays of a tripod or the fork of a tree."""
    from mathutils import Vector

    forward = (Vector(b) - Vector(a)).normalized()
    up = Vector((0, 0, 1)) if abs(forward.z) < 0.9 else Vector((1, 0, 0))
    side = forward.cross(up).normalized()
    normal = forward.cross(side)
    bottom = []
    tip = []
    for i in range(sides):
        angle = i * math.tau / sides
        off = side * math.cos(angle) + normal * math.sin(angle)
        bottom.append(tuple(Vector(a) + r * off))
        tip.append(tuple(Vector(b) + (r if top is None else top) * off))
    c = lin(colour)
    for i in range(sides):
        light = shade(c, 0.71 + 0.27 * math.sin(i * math.tau / sides))
        art.face((bottom[i - 1], bottom[i], tip[i], tip[i - 1]), (light, light, c, c))
    art.face(tip, (c,) * sides)


class Fells:
    def __init__(self, k, bearing):
        self.art = Painted(k)
        self.road = k.road
        self.height = k.height_at
        self.rng = k.rng
        self.bearing = bearing

    def at(self, d, left):
        x, y, z = self.road.pos(d, left)
        t = min(1, max(0, (abs(left) - 5.5) / 6.5))
        return x, y, (z - 0.026) * (1 - t) + self.height(x, y) * t

    def local(self, d, left, turn=0):
        h = self.bearing(d) + turn
        return frame(self.at(d, left), h), h

    def stone(self, at, yaw, length, width, high, colour=None, *, batch=None, lean=0):
        """Broken arrises, a dark face in shade and a sloping top."""
        rng = self.rng
        art = batch or self.art
        c = lin(colour or rng.choice(SLATE))
        q = frame(at, yaw)
        tilt = rng.uniform(-0.27, 0.27)
        points = (
            (-0.53, -0.22),
            (-0.31, -0.49),
            (0.40, -0.50),
            (0.52, 0.14),
            (0.29, 0.48),
            (-0.47, 0.47),
        )
        lo = []
        top = []
        for x, y in points:
            a, b = (
                length * (x + rng.uniform(-0.06, 0.06)),
                width * (y + rng.uniform(-0.046, 0.046)),
            )
            lo.append(q(a, b, -0.06 * high))
            top.append(
                q(
                    a * rng.uniform(0.55, 0.99) + lean * high,
                    b * rng.uniform(0.59, 0.97),
                    high * (0.94 + tilt * x + rng.uniform(-0.09, 0.09)),
                )
            )
        for i in range(6):
            face = shade(c, rng.uniform(0.56, 0.95))
            foot = shade(face, 0.48)
            art.face((lo[i - 1], lo[i], top[i], top[i - 1]), (foot, foot, face, face))
        art.face(top, tuple(shade(c, rng.uniform(0.93, 1.19)) for _ in top))

    def outcrop(self, at, yaw, length, width, high, colour):
        """Fractured bedrock. One steep face, a gentler dip on the reverse.
        The turf grows on the ledges and follows their broken outline.
        """
        rng = self.rng
        q = frame(at, yaw)
        c = lin(colour)
        moss = lin(rng.choice(MOSS)) if rng.random() < 0.45 else c
        tilt = rng.uniform(-0.58, 0.52)
        lean = rng.uniform(-0.34, 0.31)
        # The same fault appears in all three rings.
        points = []
        for i in range(7):
            a = math.tau * (i + rng.uniform(-0.27, 0.27)) / 7
            r = rng.uniform(0.42, 0.62)
            points.append(
                (
                    length * r * math.cos(a),
                    width * r * math.sin(a),
                    rng.uniform(-0.16, 0.14),
                )
            )
        base = []
        lip = []
        ridge = []
        for x, y, fracture in points:
            t = x / length
            edge = high * (0.78 + tilt * t + 0.23 * y / width + fracture)
            # The lower edge of a long slab on a steep bank must extend
            # down to the downhill side of the cut as well.
            px, py, pz = q(x, y, -high * 0.46)
            base.append((px, py, min(pz, self.height(px, py) - 0.88)))
            lip.append(q(0.87 * x + lean * high, y * 0.88, edge * 0.71))
            ridge.append(q(0.60 * x + lean * high, 0.51 * y, edge))
        for i in range(7):
            rng_factor = rng.uniform(0.47, 1.22)
            side = shade(c, rng_factor)
            shade_side = shade(c, rng_factor * 0.49)
            bright = shade(side, 1.19)
            self.art.face(
                (base[i - 1], base[i], lip[i], lip[i - 1]),
                (shade_side, shade_side, side, side),
            )
            self.art.face((lip[i - 1], lip[i], ridge[i]), (side, side, bright))
            self.art.face(
                (lip[i - 1], ridge[i], ridge[i - 1]),
                (bright, bright, shade(moss, rng_factor)),
            )
            self.art.face(
                (ridge[i - 1], ridge[i], q(lean * high, 0, 0.92 * high)),
                (moss, shade(moss, 0.84), shade(moss, 1.32)),
            )

    def wall(self, a, b, height=1, step=0.79, copes=True):
        """Two broad courses over a continuous core, with rough coping on edge."""
        ax, ay, az = a
        bx, by, bz = b
        length = math.hypot(bx - ax, by - ay)
        count = max(1, round(length / step))
        h = math.atan2(by - ay, bx - ax)

        def here(t, dz):
            return (
                ax + t * (bx - ax),
                ay + t * (by - ay),
                az + t * (bz - az) + height * dz,
            )

        self.art.box(
            here(0.5, -0.4 - abs(az - bz) * 0.5 / height),
            (length, 0.37 * height, 0.99 * height + abs(az - bz) * 0.5),
            h,
            lin(0x424235),
        )
        for course in range(3):
            n = count + (course == 1) + (count if course == 2 and copes else 0)
            for j in range(n):
                top = course == 2
                t = (j + 0.5 + self.rng.uniform(-0.1, 0.1)) / n
                colour = (
                    self.rng.choice(MOSS) if top and self.rng.random() < 0.15 else None
                )
                size = (
                    self.rng.uniform(0.29, 0.49) if top else (0.4 if course else 0.54)
                )
                self.stone(
                    here(t, (-0.17, 0.29, 0.62)[course]),
                    h + self.rng.uniform(-0.085, 0.085),
                    length / n * self.rng.uniform(1.03, 1.23),
                    height * (0.84 - 0.12 * course),
                    height * size,
                    colour,
                    lean=0.22 if top and copes else 0,
                )

    def boundary(self, start, end, left, height=1):
        for d in range(start, end, 3):
            self.wall(self.at(d, left), self.at(min(end, d + 3), left), height)

    def field(self, d, side, span=43, depth=51):
        """Enclosures climbing away from the road and turning across the contours."""
        q, _ = self.local(d, side * 4.7)
        for u, v, du, dv in [
            (0, 0, 0, depth),
            (0, depth, span, 0),
            (span, depth, 0, -depth),
        ]:
            n = max(1, round(math.hypot(du, dv) / 5))
            prev = None
            for i in range(n + 1):
                x, y, _ = q(u + du * i / n, side * (v + dv * i / n))
                _, _, gap = self.road.tree.find((x, y, 0))
                if gap < 6:
                    prev = None
                    continue
                pt = (x, y, self.height(x, y))
                if prev:
                    a, b, z = prev
                    h = math.atan2(y - b, x - a)
                    # Sloping boundary, including where a wall climbs the
                    # outside of a steep turn. Make the top follow the ground.
                    section = frame((a, b, z), h)
                    length = math.hypot(x - a, y - b)
                    rise = pt[2] - z
                    mid = lin(0x767973)
                    dark = lin(0x484B40)
                    for side_ in (-0.38, 0.38):
                        self.art.face(
                            (
                                section(0, side_, -1.6),
                                section(length, side_, rise - 1.6),
                                section(length, side_, rise + 0.82),
                                section(0, side_, 0.82),
                            ),
                            (dark, dark, mid, mid),
                        )
                    self.art.face(
                        (
                            section(0, -0.38, 0.82),
                            section(length, -0.38, rise + 0.82),
                            section(length, 0.38, rise + 0.82),
                            section(0, 0.38, 0.82),
                        ),
                        (lin(0x939183),) * 4,
                    )
                prev = pt
