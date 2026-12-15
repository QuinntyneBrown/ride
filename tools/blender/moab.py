"""The Colorado River corridor and the red sandstone formations of Arches National Park."""

import itertools
import math
from math import cos, pi, sin, tau

from bondi import beam, words
from iten_landmarks import picture, pictured, site
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from worldkit import Painted, lin, smooth


def heading(distance):
    # scene-bend.ts counts clockwise, while Blender counts anticlockwise from +X.
    return -math.radians(25) * math.sin(distance / 100) * math.cos(distance / (2.7 * 100) + 1)


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length
    x = y = 0
    z = 1240.0
    rows = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        s = next((s for s in stages if d < s["to"]), stages[-1])
        grade = (0.012 + (s["level"] - mean) * 0.0051) if 0 <= d < length else 0
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": z,
                "h": heading(d),
                "k": heading(d + 0.5) - heading(d - 0.5),
                "g": 100 * grade,
            }
        )
        turn = heading(d + bc.STEP / 2)
        x += bc.STEP * math.cos(turn)
        y += bc.STEP * math.sin(turn)
        z += bc.STEP * grade
    return rows, stages, length, mean, 0.51


# Distances are metres along the class. Offsets in Blender grow to the left.
def pavement(r, st, length, col, bc):
    road = bc.Builder("CanyonRoad", "terrain")
    road.colours = []

    def strip(i, lo, hi, z, tone):
        road.quad(r.at(i, lo, z), r.at(i + 1, lo, z), r.at(i + 1, hi, z), r.at(i, hi, z))
        road.colours.extend([lin(tone)] * 4)

    for i in range(len(r.s) - 1):
        strip(i, -4.83, 4.83, -0.044, 0x986046)
        strip(i, -4, 4, 0, 0x47434A)
        for side in (-1, 1):
            strip(i, side * 3.77, side * 3.66, 0.013, 0xF6EAD3)
            strip(i, 0.19 * side, 0.07 * side, 0.014, 0xFBC038)
        d = r.s[i]["d"]
        if d < 1060:
            strip(i, 5.38, 8.94, 0.013, 0xB08E75)
            if i % 2:
                strip(i, 7.10, 7.19, 0.032, 0xFFC653)
        for where, side in ((965, 1), (2096, -1), (4330, -1), (6510, 1), (8760, -1), (12260, 1)):
            span = abs(where - d)
            if span > 50:
                continue
            recess = 9.5 if where == 965 else 3.91
            width = 4.6 * (1 - smooth(30, 54, span))
            strip(i, side * recess, side * (recess + width), 0.007, 0x716461)
    r.pavement = road
    road.build(col)


def land(r, col, theme, bc):
    ground = bc.Builder("DesertSoil", "terrain")
    ground.colours = []
    water = bc.Builder("ColoradoRiver", "terrain")
    water.colours = []

    def relief(p, off):
        d = p["d"]
        shore = 13 + 2.4 * sin(d / 107) + 15 * smooth(684, 885, d)
        opposite = 66 + 3 * sin(d / 138) + 10 * smooth(684, 885, d)
        bank = (
            smooth(shore, shore + 5, off)
            * (1 - smooth(opposite, opposite + 8, off))
            * (1 - smooth(1750, 2000, d))
        )
        swell = 0.49 * sin(d / 37 + off / 14) + 0.48 * sin(off * 0.19) + 0.96 * cos(d / 67 - off * 0.13)
        return p["z"] - 0.12 + smooth(12, 41, abs(off)) * swell - 6 * bank

    old = None
    for i, p in enumerate(r.s):
        d = p["d"]
        if (
            d > 2000
            and i % 3
            # Retain every break in slope. A long chord over a trough can
            # otherwise put sand across the asphalt at the stage boundary.
            and p["g"] == r.s[i - 1]["g"]
            and i != len(r.s) - 1
            and not (4190 < d < 4490 or 6320 < d < 6740 or 9090 < d < 9400)
        ):
            continue
        row = []
        offsets = (
            -1010,
            -306,
            -135,
            -63,
            -43,
            -32,
            -23,
            -17,
            -10,
            -5,
            5,
            10,
            13,
            16,
            20,
            25,
            29,
            34,
            43,
            57,
            64,
            70,
            77,
            82,
            93,
            135,
            306,
            1010,
        )
        for off in offsets:
            x, y, _ = r.at(i, off)
            blend = smooth(75, 170, abs(off))
            x += (p["x"] - x) * blend
            y += (p["y"] + off - y) * blend
            tone = (
                0xDAAB73 if abs(off) < 11 else (0xB68159 if sin(d * 0.043 + off * 0.36) > -0.25 else 0x805038)
            )
            row.append(((x, y, relief(p, off)), lin(tone)))
        if old:
            for a, b, c, e in zip(old, old[1:], row[1:], row):
                ground.quad(a[0], e[0], c[0], b[0])
                ground.colours.extend((a[1], e[1], c[1], b[1]))
        old = row
        if d >= 2000:
            continue
        for lo, hi, c0, c1 in (
            (9, 24, 0x625246, 0xA6704A),
            (24, 42, 0xA6704A, 0x667C72),
            (42, 62, 0x667C72, 0x475B5B),
            (62, 86, 0x475B5B, 0x795840),
        ):
            water.quad(r.at(i, lo, -2.42), r.at(i + 1, lo, -2.42), r.at(i + 1, hi, -2.42), r.at(i, hi, -2.42))
            water.colours.extend([lin(c0)] * 2 + [lin(c1)] * 2)
    r.valley = ground
    r.water = water
    ground.build(col)
    water.build(col)

    floor = BVHTree.FromPolygons(ground.verts, ground.faces)
    down = Vector((0, 0, -1))

    def height(x, y):
        point = floor.ray_cast(Vector((x, y, 2000)), down)[0]
        if point is not None:
            return point.z
        _, i, _ = r.tree.find((x, y, 0))
        p = r.s[i]
        off = -(x - p["x"]) * sin(p["h"]) + (y - p["y"]) * cos(p["h"])
        return relief(p, off)

    return None, height


def shifted(a, x, y, z=0):
    return lambda u, v, w=0: a(x + u, y + v, z + w)


def view(k, d, offset, observer):
    """Sculpt each silhouette in a vertical plane facing the approach."""
    p = Vector(k.road.pos(d, offset))
    forward = p - Vector(k.road.pos(observer))
    forward.z = 0
    forward.normalize()
    right = Vector((forward.y, -forward.x, 0))

    def point(x, depth, z=0):
        return (p.x + right.x * x + forward.x * depth, p.y + right.y * x + forward.y * depth, p.z + z)

    return point


def value(bright, tint=(1, 0.96, 0.87)):
    return (*[min(1, q * bright) for q in tint], 1)


def shell(art, layers, pigments):
    # Shading baked into the vertex paint so even Low keeps the cool undercuts.
    for j, (lo, hi) in enumerate(itertools.pairwise(layers)):
        for n, p in enumerate(lo):
            m = (n + 1) % len(lo)
            normal = (Vector(lo[m]) - Vector(p)).cross(Vector(hi[n]) - Vector(p)).normalized()
            sun = max(0, -0.78 * normal.x + 0.29 * normal.y + 0.56 * normal.z)
            occlusion = 0.24 + 0.115 * normal.z + 0.78 * sun
            c = value(occlusion, pigments[j])
            art.face((p, lo[m], hi[m], hi[n]), (c,) * 4)


RUST = (1, 0.82, 0.76)
SAND = (1.32, 1.31, 1.22)
DARK = (0.64, 0.59, 0.63)
GLOW = (1.17, 0.94, 0.78)


def tower(art, a, profile, phase=0, steps=18, jag=0.08):
    layers = []
    pigments = []
    for z, x, wide, deep, hue in profile:
        ring = []
        for n in range(steps):
            angle = tau * n / steps
            wobble = jag * (
                0.61 * sin(3 * angle + phase + z * 0.066)
                + 0.56 * cos(7 * angle + phase)
                + 0.42 * sin(11 * angle - z * 0.04)
            )
            ridge = 0.19 * sin(angle * 2 + phase) + 0.09 * cos(angle * 5 + phase)
            ring.append(
                a(
                    x + wide * (1 + wobble) * cos(angle),
                    deep * (1 + wobble) * sin(angle),
                    z + min(wide * 0.23, 1) * ridge,
                )
            )
        layers.append(ring)
        pigments.append(hue)
    shell(art, layers, pigments)
    cap = layers[-1]
    centre = a(x, 0, z)
    for i, p in enumerate(cap):
        art.face((p, cap[(i + 1) % steps], centre), (value(0.96, pigments[-1]),) * 3)


def mesa(art, a, w, deep, high, phase, round_top=False):
    if round_top:
        shape = (
            (-1, 1.08, DARK),
            (0.09, 1, RUST),
            (0.3, 0.88, GLOW),
            (0.53, 0.72, SAND),
            (0.78, 0.52, SAND),
            (0.97, 0.23, GLOW),
            (1, 0.075, SAND),
        )
    else:
        shape = (
            (-1, 1.12, DARK),
            (0.05, 1, DARK),
            (0.24, 0.77, GLOW),
            (0.28, 0.78, DARK),
            (0.32, 0.69, RUST),
            (0.68, 0.66, GLOW),
            (0.72, 0.64, DARK),
            (0.76, 0.62, RUST),
            (0.97, 0.57, GLOW),
            (1, 0.51, SAND),
        )
    tower(
        art,
        a,
        [(z * high, w * 0.07 * sin(z * 2 + phase), r * w, r * deep, tint) for z, r, tint in shape],
        phase,
        14,
        0.14,
    )


def arch(art, a, sections, seed, steps=24):
    """Join the outer profile and the eroded inner edge around the depth of a fin.
    No end caps across the gap. Leave the arch open from either direction.
    """
    layers = []
    pigments = []
    for index, (x, z, u, w, depth, tint) in enumerate(sections):
        row = []
        for n in range(steps):
            angle = tau * n / steps
            # Blocky profiles above, smoothly waterworn beneath.
            wave = 0.047 * sin(angle * 3 + index * 1.6 + seed) + 0.031 * cos(5 * angle + index * 0.78)
            r = math.copysign(abs(cos(angle)) ** 0.74, cos(angle)) * (1 + wave)
            y = -math.copysign(abs(sin(angle)) ** 0.83, sin(angle)) * depth * (1 + wave)
            row.append(
                a((x + u + r * (u - x)) / 2, y + 0.062 * depth * sin(index + seed), (z + w + r * (w - z)) / 2)
            )
        layers.append(row)
        pigments.append(tint)
    shell(art, layers, pigments)


def balanced(k, red, wall, slick):
    lookout = view(k, 3592, 67, 3520)
    mesa(wall, lookout, 46, 24, 18, 2.2)
    # Three Gossips: wider space below the middle head, a shoulder shared by all three.
    for i, (x, h, w) in enumerate(((-14, 43, 6), (1, 47, 6.6), (12, 42, 5.1))):
        tower(
            red,
            shifted(lookout, x, i * 1.7),
            [
                (6, 0, 10, 9, RUST),
                (16, 0, 8, 7, DARK),
                (18, 0, 8.3, 7.3, SAND),
                (22, 0, w + 1, 6, GLOW),
                (h - 8, 0.5, w, 6, RUST),
                (h - 6, -0.5, w * 0.49, 4, DARK),
                (h - 4, -0.3, w * 0.71, 5, RUST),
                (h - 1, -1, w * 0.68, 3.8, GLOW),
                (h, -1, w * 0.39, 2, SAND),
            ],
            i + 0.7,
            17,
            0.11,
        )
    a = view(k, 4372, -40, 4320)
    # Resistant topstone perched on a pale weathered pedestal.
    tower(
        red,
        a,
        [
            (-6, 0, 19, 14, RUST),
            (1.6, 0, 15, 13, GLOW),
            (4.8, -1, 11, 9, SAND),
            (6.5, -1, 8, 8, RUST),
            (7, -1.5, 8.9, 8.1, DARK),
            (7.6, -1.7, 8.6, 7.4, SAND),
            (11, -2.1, 6.5, 6.7, GLOW),
            (12, -2.4, 6.8, 6.1, SAND),
            (13, -2.5, 5.6, 5.4, DARK),
            (14, -2.3, 5.3, 5.2, SAND),
            (17, -2.3, 4.9, 5.3, GLOW),
            (18, -2.2, 3.5, 4.2, SAND),
            (19.4, -1.6, 3.1, 3.3, SAND),
            (20, -1.4, 3.45, 3.1, DARK),
            (21.4, -1.3, 3.3, 3.3, GLOW),
            (22, -0.8, 4.5, 4.3, RUST),
            (22.7, 0.7, 6.9, 5.4, DARK),
            (23.4, 1.2, 7.4, 6.4, GLOW),
            (27, 1.25, 8.5, 7.1, RUST),
            (31, 1.1, 8.25, 7.4, RUST),
            (34, 0.1, 7.4, 6.3, GLOW),
            (36.3, -0.6, 5.6, 4.8, RUST),
            (38, -0.5, 3.5, 3, GLOW),
            (39, -0.3, 1.4, 1.2, SAND),
        ],
        1.42,
        30,
        0.092,
    )
    for n in range(6):
        ang = pi + pi * n / 5
        mesa(red, shifted(a, 7.6 * cos(ang), 7.2 * sin(ang)), 3.2, 3, 4 + 1.8 * sin(n * 1.8), n)
    # Stepped neighbouring fin with spurs at the crown.
    b = shifted(a, -42, 51)
    mesa(slick, b, 27, 16, 12, 1.26, True)
    for i, (x, z, w) in enumerate(((-17, 28, 8), (-9, 35, 10), (0, 38, 9), (8, 34, 6), (12, 26, 5))):
        tower(
            wall,
            shifted(b, x, cos(i * 2.1) * 4),
            [
                (1, 0, w * 1.4, 11, GLOW),
                (10, 0, w, 9, SAND),
                (12, 0, w * 0.97, 9, DARK),
                (15, 0, w * 0.87, 8, RUST),
                (z - 6, 1, w * 0.77, 7, GLOW),
                (z - 4, 2, w * 0.72, 6, DARK),
                (z - 3, 1, w * 0.75, 6, GLOW),
                (z, 1, w * 0.48, 4, SAND),
            ],
            i,
            18,
            0.17,
        )


def windows(k, red, slick):
    a = view(k, 6580, 76, 6520)
    # North and South share a sloping ledge and a pronounced central nose.
    tower(
        red,
        a,
        [(-9, 0, 81, 28, RUST), (2, 0, 73, 23, SAND), (4.1, -1, 66, 16, RUST), (5.64, 0, 59, 12, GLOW)],
        1.1,
        36,
        0.065,
    )
    arch(
        red,
        a,
        [
            (-41, 0, -66, -3, 12, DARK),
            (-40, 7, -62, 12, 11, RUST),
            (-38.5, 12, -56, 22, 9.5, GLOW),
            (-36, 15, -51, 29, 9, GLOW),
            (-32, 18.1, -42, 31, 9.6, RUST),
            (-27, 20, -34, 31.6, 10, GLOW),
            (-22, 20.3, -25, 31.4, 8, RUST),
            (-18, 18.6, -16, 30.7, 8, DARK),
            (-15.2, 16, -7, 29.6, 10, GLOW),
            (-13.8, 12, 0, 22, 11.5, RUST),
            (-12, 7.7, 0.8, 14, 13.1, RUST),
            (-11, 0, 2, 0, 14, GLOW),
        ],
        1.6,
    )
    arch(
        red,
        a,
        [
            (10, 0, -3, -4, 16, GLOW),
            (10, 8, -2, 16, 15, RUST),
            (11.4, 13, 0.1, 24, 13, GLOW),
            (13.4, 16, 4, 29.1, 12, RUST),
            (19, 19.6, 15, 32.8, 11, RUST),
            (23, 21.6, 23, 33.1, 10, GLOW),
            (25.3, 22.6, 31, 31.8, 8.6, GLOW),
            (30, 21.4, 40, 30, 8.2, RUST),
            (36, 18, 52, 27, 7.4, RUST),
            (40, 13, 58, 20, 9, GLOW),
            (42.7, 7, 63, 12, 10.7, RUST),
            (45, 0, 68, -3, 13, DARK),
        ],
        2.7,
    )
    tower(
        red,
        shifted(a, -1, -10),
        [
            (-3, 0, 14, 14, RUST),
            (7, 0, 12, 13, GLOW),
            (12, 0, 9, 11, RUST),
            (20, 0, 8.3, 10, GLOW),
            (24, -0.2, 6.6, 8, GLOW),
            (26, 0, 6.6, 6.2, RUST),
            (29, 0.2, 4.7, 4.8, GLOW),
            (30, -1.2, 2.9, 2, SAND),
        ],
        2.3,
        22,
    )
    for j in range(8):
        mesa(red, shifted(a, 56 + 4.6 * j, 3 + j * 4), 10.6, 9, 18 + 4 * sin(j * 0.75), j)
    # Frame the turret in the North Window, from the nearer steps.
    b = shifted(a, -46, 77)
    mesa(slick, b, 35, 19, 7, 3, True)
    arch(
        red,
        b,
        [
            (-10, 0, -19, -1, 7, GLOW),
            (-8, 9, -16, 15, 6, RUST),
            (-5, 15, -9, 23, 4, GLOW),
            (-1, 18, -4, 24, 4, RUST),
            (3, 16, 6, 20, 5, GLOW),
            (5, 10, 12, 17, 5, RUST),
            (8, 0, 18, -1, 8, RUST),
        ],
        0.81,
        14,
    )
    tower(
        red,
        shifted(b, -13, 3),
        [(-2, 0, 7, 7, RUST), (18, 0, 5, 5, GLOW), (25, 0.1, 3, 4, RUST), (29, -0.2, 1.4, 2, SAND)],
        2.5,
    )
    arch(
        red,
        shifted(b, -20, 3),
        [
            (-3, 1, -9, -1, 6, RUST),
            (-3, 8, -8, 13, 5, RUST),
            (-1, 11, -3, 18, 5, GLOW),
            (1, 11, 2, 18, 5, RUST),
            (3, 8, 6, 13, 5, GLOW),
            (3, 1, 9, -1, 6, RUST),
        ],
        0.31,
        12,
    )
    for n in range(29):
        depth = -41 + 0.99 * n
        x = -24 + 2.4 * sin(n * 0.14)
        z = -0.06 + 0.195 * n
        for side in (-1, 1):
            mesa(red, shifted(a, x + side * 2.4, depth, z - 0.38), 1.1, 1.15, 0.4 + 0.24 * cos(n), n)
        c = value(0.82, SAND)
        for pts in (
            ((x - 2, depth, z), (x + 2, depth, z), (x + 2, depth + 1, z), (x - 2, depth + 1, z)),
            ((x - 2, depth, z - 0.27), (x + 2, depth, z - 0.27), (x + 2, depth, z), (x - 2, depth, z)),
        ):
            slick.face([a(*p) for p in pts], (c,) * 4)
    mesa(red, shifted(a, -25, -22), 9.7, 19, 3.5, 3, True)


def delicate(k, red, slick):
    a = view(k, 9288, -37, 9240)
    # The opening flares at the feet. Preserve the thin left leg and the flat
    # resistant cap above the sloping right shoulder.
    arch(
        red,
        a,
        [
            (-4.9, -1, -13, -2, 5.2, RUST),
            (-4.9, 2.6, -10.3, 2.4, 3.8, SAND),
            (-5.12, 3.45, -9.65, 3.72, 3.3, DARK),
            (-5.26, 4.16, -9.48, 4.46, 2.9, GLOW),
            (-5.58, 7, -8.3, 6.96, 1.9, RUST),
            (-5.31, 10, -7.66, 10, 1.58, GLOW),
            (-4.7, 12.6, -7, 13.2, 1.67, GLOW),
            (-3.25, 14.8, -6.18, 16.5, 1.94, RUST),
            (-1.75, 15.85, -5.42, 19.35, 2.51, SAND),
            (-0.46, 16.15, -2.74, 19.72, 2.63, SAND),
            (1.1, 14.89, -0.1, 19.9, 2.86, GLOW),
            (2.9, 12.83, 3.1, 19.57, 3.21, RUST),
            (4.27, 10.1, 6.4, 17.23, 3.55, RUST),
            (4.5, 8.8, 9.47, 13.84, 3.58, GLOW),
            (4.73, 6.1, 11.12, 9.7, 4.2, RUST),
            (4.68, 4.6, 12.82, 5.89, 4.58, SAND),
            (4.8, 3.75, 13.15, 4.48, 4.67, DARK),
            (4.83, 3.2, 13.48, 3.92, 5.24, GLOW),
            (4.94, 1.87, 14.8, 2.57, 5.64, RUST),
            (5, -2, 17, -3, 6, RUST),
        ],
        0.34,
        32,
    )
    tower(
        slick,
        shifted(a, -0.85, 0),
        [(19, 0, 4.46, 2.43, DARK), (19.49, 0, 4.34, 2.49, SAND), (19.92, -0.42, 3.74, 2.02, SAND)],
        1.21,
        24,
        0.04,
    )
    # Shallow dish with a raised banded lip. Flatten the near edge so a rider
    # on the road can see both feet of the arch over the bowl.
    previous = None
    for radius, z, tint in (
        (0.001, 0.06, RUST),
        (0.3, 0.17, GLOW),
        (0.52, 0.43, GLOW),
        (0.64, 0.69, SAND),
        (0.68, 0.74, GLOW),
        (0.83, 1.34, GLOW),
        (0.89, 1.69, SAND),
        (0.914, 1.79, GLOW),
        (0.98, 2.33, RUST),
        (1.07, 2.89, SAND),
        (1.19, 2.34, DARK),
        (1.22, 1.93, RUST),
        (1.48, -4, DARK),
    ):
        row = []
        for n in range(72):
            angle = tau * n / 72
            r = radius * (1 + 0.022 * cos(angle * 5) + 0.012 * sin(angle * 9))
            x = r * 25 * cos(angle)
            y = r * 13.6 * sin(angle) - 12.8
            height = z + r * (0.56 * sin(angle * 4) + 2.75 * min(0, sin(angle)))
            # Soften the rim where the near-left lip approaches the road.
            reach = max(0, -0.78 * x - 0.626 * y - 23)
            row.append(a(x + 0.72 * reach, y + 0.58 * reach, height - 0.26 * reach))
        if previous:
            for j, p in enumerate(row):
                m = (j + 1) % len(row)
                c = value(0.77 + 0.22 * sin(j * 0.087), tint)
                slick.face((p, row[m], previous[m], previous[j]), (c,) * 4)
        previous = row
    for i, (x, y, w, h) in enumerate(
        (
            (-34, 28, 13, 12),
            (-25, 32, 7, 16),
            (-19, 31, 3, 12),
            (19, 26, 6, 7),
            (25, 32, 12, 11),
            (31, 33, 8, 14),
        )
    ):
        mesa(red, shifted(a, x, y + 4), w, 8, h * 0.8, i, True)


STEEL = lin(0x85604D)
LIGHT = lin(0xCA8260)
IRON = lin(0x573B34)
WOOD = lin(0x735340)
BARK = lin(0xA77A57)
CREAM = lin(0xFFEAC4)


def canyon(k, wall, b):
    for side in (-1, 1):
        previous = None
        for d in range(-76, 1780, 6):
            a, _ = site(k, d, 0)
            edge = 76 + 11 * smooth(685, 908, d) if side > 0 else 18 + 5 * sin(d / 76)
            height = 58 + 13 * sin(d / 121 + side * 0.84) + 8 * cos(d / 47) + 4 * cos(d / 19)
            buckle = 2.45 * cos(d / 34) + 1.7 * sin(d / 11) + k.rng.uniform(-1.6, 1.6)
            row = []
            for spread, y in (
                (-4, -0.14),
                (0, 0.015),
                (13, 0.186),
                (21, 0.264),
                (22, 0.317),
                (23.4, 0.32),
                (24, 0.44),
                (27.2, 0.456),
                (27.6, 0.71),
                (26.9, 0.724),
                (27.3, 0.752),
                (28.6, 0.94),
                (30.5, 0.98),
                (38, 1),
            ):
                row.append(a(0, side * (edge + spread + buckle + 0.69 * sin(y * 22 + d / 42)), height * y))
            if previous:
                # Iron and manganese stains run vertically across horizontal strata.
                streak = 0.62 if sin(d * 0.22) + cos(d * 0.48) > 1.17 else 1
                for j, (p, q, t, u) in enumerate(zip(previous, previous[1:], row[1:], row)):
                    tone = (0.39, 0.73, 0.58, 0.36, 0.91, 0.82, 0.94, 0.73, 0.32, 0.54, 0.71, 0.91, 1)[j]
                    shade = tone * (1 if j < 6 else streak) * (0.87 + 0.13 * cos(d / 18))
                    c = value(shade, (1, 0.85, 0.8) if side < 0 else (1, 0.99, 1.09))
                    wall.face((p, q, t, u), (c,) * 4)
            previous = row
            for _ in range(3):
                w = k.rng.uniform(0.53, 3.67)
                off = k.rng.uniform(-5, 12)
                ground = max(0, off * 0.71)
                rock = shifted(a, k.rng.uniform(-3, 3), side * (edge + off), ground - 0.82 * w)
                tower(
                    wall,
                    rock,
                    [
                        (0, 0, w, w * 0.7, DARK),
                        (w, 0, 0.72 * w, 0.58 * w, RUST),
                        (1.42 * w, 0.12 * w, 0.43 * w, 0.36 * w, GLOW),
                    ],
                    d + off,
                    5,
                    0.29,
                )
    for d in range(-60, 1036, 4):
        if abs(d - 957) < 56:
            continue
        # Twin corrugations on the folded highway barrier.
        a, h = site(k, d, 0)
        b.box(a(0, 4.73, -0.15), (0.12, 0.13, 0.86), h, lin(0x78797A))
        for dy, y, z, light in (
            (0, 0.45, 0.54, False),
            (-0.08, 0.54, 0.63, True),
            (0, 0.63, 0.71, False),
            (-0.08, 0.71, 0.8, True),
        ):
            p = 4.63 + dy
            q = 4.55 - dy
            b.face(
                [k.road.pos(s, v, w) for s, v, w in ((d, p, y), (d + 4, p, y), (d + 4, q, z), (d, q, z))],
                (lin(0xBDC8D1 if light else 0x697077),) * 4,
            )
        if abs(d - 150) > 4:
            b.box(a(0, 8.97, -0.19), (0.07, 0.07, 1.31), h, IRON)
            for z in (0.23, 0.45, 0.67, 0.89, 1.12):
                w = 0.046 if z > 1 else 0.021
                beam(b, a(0, 8.97, z), k.road.pos(d + 4, 8.97, z), w, w, STEEL)
        if d % 16 == 0:
            b.box(a(0, 4.76, 0.76), (0.044, 0.12, 0.22), h, CREAM)


def bridge(k, b):
    a, h = site(k, 152, 0)

    def span(x, y, z):
        return a(x + 0.18 * (y - 9), y, z)

    # A short paved ramp from the path to the first truss.
    start, prev = 9, 0.04
    for y, top in ((13, 0.28), (16, 0.61), (36, 0.61), (56, 0.61), (76, 0.61)):
        c = lin(0xD3AE90)
        b.face(
            [
                span(x, d, z)
                for x, d, z in ((-1.92, start, prev), (1.92, start, prev), (1.92, y, top), (-1.92, y, top))
            ],
            (c,) * 4,
        )
        if y >= 16:
            b.box(span(0, y, -7), (2.95, 1.31, 6.91), h, lin(0x98725C))
            b.box(span(0, y, -0.31), (4.72, 1.6, 0.58), h, LIGHT)
        start = y
        prev = top
    for x in (-1.92, 1.92):
        for start in (16, 36, 56):

            def vertex(j, start=start, x=x):
                return span(x, start + 2 * j, 2.18 + 2.88 * sin(pi * j / 10) ** 0.78)

            for z in (0.33, 0.68, 1.85):
                beam(b, span(x, start, z), span(x, start + 20, z), 0.23, 0.23 if z < 1 else 0.14, IRON)
            for j in range(11):
                y = start + 2 * j
                p = span(x, y, 0.48)
                beam(b, p, vertex(j), 0.124, 0.14, STEEL)
                if j == 10:
                    break
                beam(b, vertex(j), vertex(j + 1), 0.23, 0.226, LIGHT)
                beam(b, vertex(j if j < 5 else j + 1), span(x, y + (2 if j < 5 else 0), 0.6), 0.12, 0.13, IRON)
                for n in range(1, 6):
                    beam(b, span(x, y + n / 3, 0.61), span(x, y + n / 3, 1.8), 0.041, 0.046, STEEL)
    for n in range(31):
        y = 16 + n * 2
        beam(b, span(-2.03, y, 0.39), span(2.03, y, 0.39), 0.22, 0.34, STEEL)
        if 18 < y < 66:
            c = lin(0x544B41)
            b.face(
                [
                    span(x, t, -2.39 - 0.0097 * (x + 0.18 * (t - 9)))
                    for x, t in ((1, y), (5.4, y - 1), (5.4, y + 1), (1, y + 2))
                ],
                (c,) * 4,
            )
    for y in (14, 76):
        for x in (-1, 1):
            for j in range(6):
                b.box(span(x * (2.5 + j * 1.15), y, -3), (1.14, 2, 3.53 - 0.09 * j), h, STEEL)


def campground(k, b):
    a, h = site(k, 982, 18)
    for u in (-19, 0, 12):
        for v in (-0.57, 0.57):
            for leg in (-0.72, 0.72):
                beam(b, a(u + leg, v, -0.5), a(u + leg, v * 0.27, 0.71), 0.09, 0.07, IRON)
            b.box(a(u, v, 0.32), (2.4, 0.32, 0.09), h, BARK)
        b.box(a(u, 0, 0.7), (2.4, 0.78, 0.08), h, WOOD)
    for u in (-11, 6):
        skin = lin(0xABC84A if u < 0 else 0xD77932)
        previous = None
        for v in range(-3, 4):
            row = [
                a(u + 1.95 * cos(pi * j / 10), 0.51 * v + 1, -0.17 + (1.86 - 0.096 * v * v) * sin(pi * j / 10))
                for j in range(11)
            ]
            if previous:
                for j in range(10):
                    c = skin if 0 < j < 9 else IRON
                    b.face((previous[j], row[j], row[j + 1], previous[j + 1]), (c,) * 4)
            if abs(v) == 3:
                for j in range(10):
                    b.face((a(u, 0.51 * v + 1, -0.17), row[j], row[j + 1]), (IRON,) * 3)
            if v in (-3, 0, 3):
                for p, q in itertools.pairwise(row):
                    beam(b, p, q, 0.058, 0.057, WOOD)
            previous = row
    a, h = site(k, 1012, 16)
    for s in (-1, 1):
        for t in (-1, 1):
            b.box(a(2.5 * s, 1.68 * t, -0.36), (0.17, 0.17, 3.12), h, STEEL)
    b.roof(a(0, 0, 2.73), 6.18, 4.12, 0.76, h, lin(0x694235))


def sign(b, a, h, label, width=2.64):
    # Letter shapes live in the course so signs are available offline.
    for y in (-0.41 * width, 0.41 * width):
        b.box(a(0, y, -0.33), (0.12, 0.12, 2.51), h, IRON)
    b.box(a(0, 0, 1.31), (0.14, width, 0.93), h, CREAM)
    b.box(a(-0.021, 0, 1.34), (0.15, width - 0.08, 0.87), h, lin(0x734332))
    words(b, label, a(-0.107, 0, 1.65), (sin(h), -cos(h), 0), (0, 0, 1), 0.34, width - 0.27, 0xFFF0D7)


def sand_flats(k, slick, b):
    # Match the ride-time trail spline (moab-trail.ts) beneath the tyres.
    def centre(d):
        return 10.8 + 1.28 * sin((d - 2180) * 0.069)

    def crown(d):
        return 1.13 + 0.82 * sin((d - 2184) * 0.055) + 0.38 * cos((d - 2184) * 0.11)

    def trail(d, s=0, up=0):
        return k.road.pos(d, -centre(d) - s, crown(d) + up)

    last = None
    for d in range(2010, 2381, 2):
        h = crown(d)
        off = centre(d)
        row = [
            k.road.pos(d, -lane, z)
            for lane, z in (
                (5.58, -0.25),
                (6.27, h * 0.34),
                (off - 2.4, h * 0.77),
                (off - 1.13, h),
                (off - 0.36, h),
                (off + 0.36, h),
                (off + 1.02, h),
                (off + 3, h * 0.82),
                (off + 5.9, h * 0.51),
                (off + 11, -1.72),
            )
        ]
        if last:
            for j, shade in enumerate((0.51, 0.77, 0.92, 0.92, 0.49, 0.85, 0.9, 0.79, 0.63)):
                c = value(shade, (1, 0.92, 0.74))
                slick.face((last[j], last[j + 1], row[j + 1], row[j]), (c,) * 4)
        last = row
    for d in range(2010, 2378, 3):
        near = 0.025 * sin(d * 0.23)
        far = 0.033 * cos(d * 0.26)
        b.face(
            (
                trail(d, -0.101 + near, 0.043),
                trail(d, 0.121 + near, 0.043),
                trail(d + 0.86, 0.14 + far, 0.054),
                trail(d + 0.86, -0.12 + far, 0.054),
            ),
            (CREAM,) * 4,
        )
    # Hairline cracks on the flanks of the dune, outside the worn line.
    for d in range(2040, 2360, 7):
        x = d + 2.63 * sin(d)
        for side in (-1, 1):
            width = 0.012 + 0.014 * cos(d * 0.21) ** 2
            for s, t, factor, drop in ((0.55, 1, 0.99, 1), (1, 2.42, 0.99, 0.77)):
                y = x + 0.45 * sin(d)
                p = [
                    trail(u, side * offset, (q - 1) * crown(u) + 0.034)
                    for u, offset, q in (
                        (x, s, factor),
                        (x + width, s, factor),
                        (y + width, t, drop),
                        (y, t, drop),
                    )
                ]
                b.face(p, (lin(0x84523F),) * 4)
                x = y
    for d in (2072, 2191, 2282):
        a, h = site(k, d, -centre(d) + 1.96)
        z = crown(d)
        b.box(a(0, 0, z - 0.65), (0.069, 0.069, 2.54), h, lin(0xD3CAC1))
        b.box(a(-0.084, 0, z + 1.17), (0.1, 0.68, 0.81), h, CREAM)
        b.box(a(-0.14, 0, z + 1.84), (0.03, 0.68, 0.109), h, lin(0x476745))
        trace = [a(-0.144, 0.19 * cos(i * 0.49), z + 1.48 + 0.23 * sin(i * 0.64)) for i in range(18)]
        for p, q in itertools.pairwise(trace):
            beam(b, p, q, 0.019, 0.023, STEEL)
        b.box(a(-0.08, 0, z + 0.74), (0.11, 0.69, 0.37), h, IRON)
        for dy in (-0.16, 0.16):
            beam(b, a(-0.15, dy, z + 0.94), a(-0.15, 0, z + 1.048), 0.024, 0.056, CREAM)
        beam(b, a(-0.15, 0, z + 0.785), a(-0.15, 0, z + 1.041), 0.027, 0.045, CREAM)
    for d in (2032, 2120, 2214, 2272, 2308, 2348):
        a, _ = site(k, d, -30 - 12 * cos(d * 0.08))
        mesa(slick, a, 15.5, 9.6, 3.31 + 1.8 * cos(d), d, True)


def wolfe_ranch(k, b):
    a, h = site(k, 8808, -18)
    # Splayed, interlocked log ends and shallow gable above the single room.
    for i in range(9):
        z = 0.234 * i - 0.054
        colour = lin((0xA6937A, 0x776551, 0x897467, 0x9A8167)[i % 4])
        for side in (-1, 1):
            edge = side * (2.66 + 0.087 * cos(i))
            b.box(a(0, side * 2.32, z), (5.69 + 0.16 * sin(i), 0.22, 0.225), h, colour)
            b.box(a(edge, 0, z - 0.023), (0.23, 5 + 0.14 * cos(i), 0.228), h, colour)
    b.roof(a(0, 0, 2.0), 5.45, 4.95, 0.55, h, lin(0x624F42))
    for u in (-2.9, -1.54, 0.9, 2.9):
        beam(b, a(u, 2.82, 1.94), a(u, 0, 2.58), 0.119, 0.13, WOOD)
        beam(b, a(u, -2.82, 1.94), a(u, 0, 2.58), 0.119, 0.13, WOOD)
    black = lin(0x302521)
    b.box(a(-0.96, 2.47, -0.18), (1.04, 0.17, 1.89), h, black)
    for x in (-1.53, -0.4):
        b.box(a(x, 2.68, -0.2), (0.146, 0.11, 2.12), h, BARK)
    for i in range(4):
        b.box(a(-0.96, 2.59, 0.185 * i), (1.06, 0.12, 0.17), h, WOOD)
    b.box(a(1.18, 2.48, 0.79), (0.94, 0.14, 0.89), h, black)
    for j in range(3):
        b.box(a(1.18, 2.6, 0.75 + j * 0.439), (1.018, 0.074, 0.069), h, CREAM)
        b.box(a(0.71 + j * 0.47, 2.6, 0.75), (0.058, 0.074, 0.94), h, CREAM)
    for i in range(8):
        b.box(a(5, -3, 0.19 * i - 1), (3.56, 0.24, 0.18), h, WOOD)
    b.box(a(5, -4.8, 0.48), (4, 4, 0.19), h, BARK)
    # The corral and low footbridge across the wash stay off the racing line.
    for u, v, du, dv, n in (
        (10, 7, 2.875, 0, 8),
        (10, -8, 2.875, 0, 8),
        (10, 7, 0, -2.5, 6),
        (33, 7, 0, -2.5, 6),
    ):
        for i in range(n + 1):
            p, q = u + du * i, v + dv * i
            beam(b, a(p, q, -1.45), a(p + 0.15 * sin(i), q, 1.46 + 0.18 * cos(i)), 0.127, 0.13, WOOD)
            if i == n:
                continue
            for z in (0.41, 1.12):
                beam(b, a(p, q, z), a(p + du, q + dv, z + 0.085 * cos(i)), 0.116, 0.124, BARK)
    for i in range(53):
        b.box(a(-19, -0.25 * i, 0.07), (2.62, 0.239, 0.15), h, lin(0x9D9182))
    for side in (-1, 1):
        p = -19 + 1.25 * side
        for i in range(9):
            v = -i * 1.61
            beam(b, a(p, v, -0.71), a(p, v, 1.38), 0.103, 0.101, IRON)
            if i < 8:
                beam(b, a(p, v, 0.25), a(p, v - 1.61, 1.35), 0.09, 0.103, IRON)
                for z in (0.22, 0.7, 1.38):
                    beam(b, a(p, v, z), a(p, v - 1.61, z), 0.116, 0.09, STEEL)


def lookouts(k, b):
    for d, side, label in (
        (932, 1, "Goose Island"),
        (2052, -1, "Slickrock Trail"),
        (4300, -1, "Balanced Rock"),
        (6472, 1, "The Windows"),
        (8736, -1, "Wolfe Ranch"),
        (9204, -1, "Delicate Arch"),
        (12212, 1, "La Sal Mountains"),
    ):
        a, h = site(k, d, side * (14.8 if d == 932 else 9.38))
        sign(b, a, h, label)
        if d == 9204:
            continue
        a, h = site(k, d + 38, side * (15.27 if d == 932 else 9.4))
        for start in (-24, 9):
            for n in range(7):
                x = start + n * 2.64
                b.box(a(x, 0, -0.34), (0.15, 0.146, 1.47), h, WOOD)
                if n:
                    for z in (0.43, 0.93):
                        b.box(a(x - 1.32, 0, z), (2.78, 0.14, 0.13), h, BARK)
    a, h = site(k, 12296, 12)
    b.box(a(0, 0, -0.42), (17, 6, 0.44), h, lin(0xBD9E82))
    for x in range(-8, 9):
        for j in range(3):
            b.box(
                a(x, 2.74, j * 0.25), (0.978, 0.62, 0.236), h, lin((0x8F5242, 0xB77750, 0xA96441)[(x + j) % 3])
            )
    for x in (-5, 4.6):
        for leg in (-0.86, 0.86):
            b.box(a(x + leg, 0.92, 0.018), (0.31, 0.41, 0.46), h, WOOD)
        b.box(a(x, 0.92, 0.46), (2.45, 0.67, 0.15), h, lin(0xBF8160))


def root_shadow(k, a, w):
    # The two crossed cards share a soft patch of shade on the real ground,
    # including the banks where the analytic height and the triangles differ.
    x, y, z = a(0, 0)
    floor = k.height_at(x, y)
    if z - floor > 0.32:
        return
    centre = (x, y, floor + 0.068)
    dark = lin(0x190F12)
    rim = lin(0xA56E49)
    ring = []
    for i in range(7):
        angle = i * tau / 7
        u = x + w * (0.46 * cos(angle) + 0.103)
        v = y + w * (0.34 * sin(angle) - 0.045)
        ring.append((u, v, k.height_at(u, v) - 0.009))
    for i, p in enumerate(ring):
        k.shade.face((centre, p, ring[(i + 1) % 7]), (dark, rim, rim))


def atlas(k, a, tile, w, h, angle):
    root_shadow(k, a, w)
    a = shifted(a, 0, 0, -0.044 * h)
    u = tile % 2 * 0.5
    v = (1 - tile // 2) * 0.5
    for yaw in (angle, angle + 1.45):
        x = w * 0.5 * cos(yaw)
        y = w * 0.5 * sin(yaw)
        picture(
            k.shrubs,
            (a(-x, -y, 0), a(x, y, 0), a(x, y, h), a(-x, -y, h)),
            ((u + 0.006, v + 0.006), (u + 0.494, v + 0.006), (u + 0.494, v + 0.494), (u + 0.006, v + 0.494)),
        )


def yucca(a, b, angle):
    for n in range(17):
        theta = angle + n * 2.395
        tip = 0.51 - 0.014 * n
        low = lin(0x394F36)
        leaf = lin(0x8E9D68 if n % 3 else 0xBCBC88)
        b.face(
            (
                a(0.047 * sin(theta), -0.047 * cos(theta), 0),
                a(0.31 * cos(theta), 0.31 * sin(theta), 0.12),
                a(tip * cos(theta), tip * sin(theta), 0.19 + n * 0.027),
                a(0.19 * cos(theta) - 0.088 * sin(theta), 0.19 * sin(theta) + 0.088 * cos(theta), 0.18),
            ),
            (low, low, leaf, leaf),
        )
    beam(b, a(0, 0, 0), a(0.16, 0, 1.64), 0.03, 0.037, BARK)
    for i in range(15):
        p = i * 2.39
        r = 0.17 - i * 0.006
        b.tube(
            a(0.14 + r * cos(p), r * sin(p), 0.92 + i * 0.046),
            0.051,
            0.032,
            0.116,
            lin(0xEADB99),
            CREAM,
            5,
            CREAM,
        )


def juniper(k, a, b, w):
    root = lin(0x746152)
    root_shadow(k, a, w * 1.55)
    for n in range(3):
        t = n * 2.06 + w * 0.7
        x = w * cos(t)
        y = w * sin(t)
        base = a(x * 0.11, y * 0.12, w * 0.27)
        joint = a(x * 0.29, y * 0.27, w * 0.34)
        end = a(x * 0.37, y * 0.36, w * (0.52 if n else 0.33))
        beam(b, a(0, 0, -0.21), base, 0.15 * w, 0.132 * w, root)
        beam(b, base, joint, 0.09 * w, 0.07 * w, root)
        beam(b, joint, end, 0.06 * w, 0.045 * w, lin(0x9F9083))
        beam(b, joint, a(x * 0.58, y * 0.39, w * 0.26), 0.026 * w, 0.021 * w, root)
        atlas(k, shifted(a, x * 0.36, y * 0.36, w * (0.16 if n else 0.01)), 0, w * 1.02, w * 0.718, t)


def vegetation(k, b, soil):
    k.shade = soil
    k.shrubs = pictured(k, "Juniper")
    for d in range(-48, 13062, 4):
        off = k.rng.choice((-1, 1)) * k.rng.uniform(6.2, 28.2)
        if d < 2000 and off > 0 and (off > 11 or off < 9.9 or 124 < d < 204 or 797 < d < 1085):
            continue
        if off < 0 and (1980 < d < 2390 or 8670 < d < 8896 or 9194 < d < 9340):
            continue
        if off > 0 and (6420 < d < 6640 or 12201 < d < 12346):
            continue
        if abs(off) < 13 and abs(d - 4330) < 55:
            continue
        a, _ = site(k, d, off)
        x, y, z = a(0, 0)
        where = shifted(a, 0, 0, k.height_at(x, y) - z - 0.05)
        which = k.rng.random()
        if which < 0.043 and abs(off) > 10:
            juniper(k, where, b, k.rng.uniform(1.98, 3.67))
        elif which < 0.27 and abs(off) > 9:
            h = k.rng.uniform(1.53, 4.53)
            atlas(k, where, 0, 1.44 * h, h, k.rng.uniform(0, tau))
        else:
            h = k.rng.uniform(0.54, 1.13)
            atlas(k, where, k.rng.randrange(1, 4), 1.4 * h, h, k.rng.uniform(0, tau))
        if d % 3 == 0 and abs(off) < 23:
            # Patches of biological soil crust interspersed with bare sand.
            for i in range(3):
                x = k.rng.uniform(-1.24, 1.24)
                y = k.rng.uniform(-0.56, 0.56)
                size = k.rng.uniform(0.26, 0.96)
                shade = lin(k.rng.choice((0x6D4228, 0x593923, 0x754732)))
                for n in range(5):
                    t = n * tau / 5
                    s = (n + 1) * tau / 5
                    soil.face(
                        (
                            where(x, y, 0.164),
                            where(x + size * cos(t), y + 0.51 * size * sin(t), 0.016),
                            where(x + size * cos(s), y + 0.51 * size * sin(s), 0.016),
                        ),
                        (shade,) * 3,
                    )
    for d, side in (
        (2026, 1),
        (2156, -1),
        (2224, 1),
        (4284, -1),
        (4336, 1),
        (6468, -1),
        (6548, 1),
        (8764, 1),
        (9252, -1),
        (9328, 1),
        (12289, 1),
        (12314, -1),
        (12632, 1),
    ):
        for i in range(3):
            a, _ = site(k, d + i * 1.16, side * (6.18 + 0.67 * sin(i)))
            if side == 1 and d in (6548, 12289):
                a, _ = site(k, d + i * 1.63, side * 10.06)
            yucca(shifted(a, 0, 0, -0.163), b, d + i)
    for d in range(868, 1128, 12):
        a, _ = site(k, d, 23.7 + 1.8 * sin(d * 0.118))
        x, y, z = a(0, 0)
        trunk = k.height_at(x, y) - z
        root_shadow(k, shifted(a, 0, 0, trunk), 8.4)
        for n in range(3):
            t = n * 2.042 + d * 0.016
            u, v = 2.84 * cos(t), 2.84 * sin(t)
            beam(b, a(0, 0, trunk - 0.38), a(u * 0.26, v * 0.26, trunk + 2), 0.62, 0.47, WOOD)
            beam(b, a(u * 0.26, v * 0.26, trunk + 2), a(u, v, trunk + 5), 0.34, 0.25, BARK)
            atlas(k, shifted(a, u, v, trunk + 2), 0, 9.87, 6.32 + 0.96 * sin(d + n), t)


def high_desert(k, wall, slick):
    for d in range(-64, 13250, 123):
        for side in (-1, 1):
            if d < 1840:
                off = k.rng.uniform(149, 193)
                high = k.rng.uniform(78, 123)
            else:
                off = k.rng.uniform(261, 486)
                high = k.rng.uniform(24, 61)
            # Open up the sightline through Delicate Arch and across the final bench.
            if side < 0 and (4380 < d < 4910 or 9250 < d < 9870):
                high *= 0.24
            if d > 12100:
                high *= 0.38
            a, _ = site(k, d, side * off)
            mesa(wall, a, k.rng.uniform(62, 135), k.rng.uniform(41, 82), high, d * 0.026)
    for d in range(1900, 12800, 85):
        if any(
            a < d < z
            for a, z in (
                (2120, 2340),
                (3440, 3690),
                (4280, 4640),
                (6370, 6790),
                (8710, 8830),
                (9180, 9570),
                (12240, 12600),
            )
        ):
            continue
        off = k.rng.choice((-1, 1)) * k.rng.uniform(46, 137)
        a, _ = site(k, d, off)
        w = k.rng.uniform(19, 44)
        mesa(slick, a, w, min(abs(off) * 0.46, 32), k.rng.uniform(4, 16), d * 0.052, True)
        if d % 2 == 0:
            mesa(slick, shifted(a, -w * 0.76, 3), w * 0.71, 16, 6 + 4 * sin(d), d, True)
    # Garden of Eden spires and a low grouping of fins against the snow.
    for d, sign in ((5584, -1), (7656, 1), (10744, -1), (12068, 1), (12436, -1), (12648, 1)):
        a, _ = site(k, d, sign * 78)
        for j in range(8):
            h = (24 + 10 * sin(d + j * 0.8) + 6 * cos(d * 0.065 + j)) * (0.5 if d > 12000 else 1)
            mesa(wall, shifted(a, 9 * j, sin(j) * 12), k.rng.uniform(5, 11), 10, h, d + j * 0.85)


def desert_gardens(k, b, slick):
    # Sage and juniper gather in the low pockets. Leave a bare corridor
    # through the shrubs at each trailhead, with a broken line of sandstone.
    for start, end, side, near, far in (
        (2072, 2344, -1, 21, 44),
        (3390, 3614, 1, 7, 41),
        (4250, 4454, -1, 12, 35),
        (4265, 4412, 1, 7, 24),
        (6424, 6644, 1, 12, 48),
        (8754, 8884, -1, 26, 42),
        (9150, 9368, -1, 7, 26),
        (9174, 9312, 1, 7, 36),
        (12164, 12400, 1, 17, 49),
        (12250, 12482, -1, 7, 49),
    ):
        for d in range(start, end, 6):
            for index in range(2):
                distance = d + k.rng.uniform(-2, 2)
                lane = k.rng.uniform(near, far)
                if 6486 < distance < 6521 and abs(distance - 6502 - 0.37 * (lane - 18)) < 4:
                    continue
                if side < 0 and 9250 < distance < 9302 and lane > 10:
                    continue
                a, _ = site(k, distance, side * lane)
                x, y, z = a(0, 0)
                base = shifted(a, 0, 0, k.height_at(x, y) - z - 0.11)
                t = k.rng.uniform(0, tau)
                if k.rng.random() < 0.165 and lane > 12:
                    size = k.rng.uniform(1.76, 3.7)
                    atlas(k, base, 0, 1.42 * size, size, t)
                else:
                    for _ in range(k.rng.choice((1, 2, 4))):
                        size = k.rng.uniform(0.63, 1.48)
                        atlas(
                            k,
                            shifted(base, k.rng.uniform(-1.5, 1.5), k.rng.uniform(-0.76, 0.76)),
                            k.rng.randrange(1, 4),
                            1.41 * size,
                            size,
                            t,
                        )
                if index and lane > 9:
                    w = k.rng.uniform(0.41, 1.72)
                    stone = shifted(base, 1.6, 0.22, -0.51 * w)
                    tower(
                        slick,
                        stone,
                        [
                            (0, 0, w, w * 0.81, DARK),
                            (0.7 * w, 0.1 * w, 0.78 * w, 0.64 * w, RUST),
                            (0.9 * w, 0.29 * w, 0.43 * w, 0.32 * w, SAND),
                        ],
                        t,
                        7,
                        0.26,
                    )
    for d, lane in (
        (2116, 8.5),
        (2192, 9),
        (4310, 12),
        (4346, -14.3),
        (4400, -8.4),
        (6479, 17),
        (6556, 21),
        (6576, 13),
        (8781, 12),
        (9207, -16),
        (9281, -8),
        (9304, -16),
        (12243, -9.6),
        (12318, 17.3),
    ):
        a, _ = site(k, d, lane)
        x, y, z = a(0, 0)
        juniper(k, shifted(a, 0, 0, k.height_at(x, y) - z - 0.12), b, 3.1 + 0.86 * cos(d))


def basin(k, far):
    """Fold two low rims along each side of the valley, below the La Sal skyline."""
    for side in (-1, 1):
        for layer in range(2):
            prev = None
            for d in range(-360, 15360, 24):
                x, _, z = k.road.pos(d)
                x += max(0, d - k.s[-1]["d"])
                phi = side * d * 0.006 + layer * 4.6
                y = side * (930 + 324 * layer + 80 * sin(phi * 0.37))
                height = 36 + 23 * layer + 19 * sin(phi * 0.46) + 8 * cos(phi * 2.4) + 3 * cos(phi * 10.4)
                if side < 0:
                    # Keep the low saddle behind the opening of Delicate Arch.
                    height *= 0.54 + 0.46 * smooth(300, 910, abs(d - 10500))
                edge = (x, y, z + height)
                floor = (x, y, z - 520)
                if prev:
                    c = lin((0x995F55, 0x816673)[layer])
                    top = lin((0xAC7060, 0x946C77)[layer])
                    far.face((prev[0], floor, edge, prev[1]), (c, c, top, top))
                prev = (floor, edge)


def foothills(k, far):
    # The violet southern foothills seen through Delicate Arch.
    a = view(k, 9288, -37, 9240)
    for i in range(3):
        prev = None
        for s in range(-4800, 4800, 31):
            contour = 1 - smooth(2050, 3530, abs(s))
            high = contour * (
                44
                + 42 * i
                + 23 * sin(s / 331 + i)
                + 17 * cos(s / 106 - i)
                + 6 * sin(s / 34)
                + 2 * sin(s * 0.15)
            )
            q = (a(s, 3030 + i * 165, -650), a(s, 3030 + i * 165, high - 12))
            if prev:
                c = lin((0x93574C, 0x825469, 0x624F7E)[i])
                far.face((prev[0], q[0], q[1], prev[1]), (c,) * 4)
            prev = q


def la_sals(k):
    far = Painted(k, "peaks")
    x, y, z = k.road.pos(12900)
    # A folded horizon below the snow, cooler with distance.
    for i in range(3):
        prev = None
        for cross in range(-8400, 6900, 53):
            ridge = (
                z
                + 48
                + i * 58
                + 31 * sin(cross / 267 + i)
                + 20 * cos(cross / 169 - i)
                + 9 * sin(cross / 84)
                + 6 * cos(cross / 16)
            )
            x0 = x + 2060 + i * 430 + 54 * sin(cross / 108)
            q = ((x0, y + cross, z - 750), (x0, y + cross, ridge))
            if prev:
                c = lin((0xA65744, 0x976077, 0x665684)[i])
                far.face((prev[0], prev[1], q[1], q[0]), (c,) * 4)
            prev = q
    foothills(k, far)
    basin(k, far)


def afternoon(k):
    """Bake the shadows of the arches, fins, bridges and canyon into the vertex paint."""
    # The geometry buffers are shared with the course export. Do this before
    # chunking so the same contact point always gets the same illumination.
    casters = [k.B[n] for n in ("Wingate", "Entrada", "Slickrock", "CanyonRoad")]
    vertices = []
    faces = []
    for part in casters:
        base = len(vertices)
        vertices.extend(part.verts)
        faces.extend(tuple(base + n for n in face) for face in part.faces)
    tree = BVHTree.FromPolygons(vertices, faces)
    az = THEME["sun_azimuth"]
    altitude = THEME["sun_altitude"]
    direction = Vector((cos(az), sin(az), altitude)).normalized()
    bias = direction * 0.107
    bias.z += 0.052
    lit = {}
    for part in (*casters, k.road.valley, k.road.water, k.road.pavement):
        for i, v in enumerate(part.verts):
            p = tuple(v)
            if p not in lit:
                ray = tree.ray_cast(Vector(p) + bias, direction, 185)
                lit[p] = ray[0] is None
            if not lit[p]:
                r, g, b, alpha = part.colours[i]
                part.colours[i] = (r * 0.44, g * 0.51, b * 0.68, alpha)


def scenery(k):
    for name in ("Slickrock", "Entrada", "Wingate", "CanyonRoad", "DesertSoil"):
        k.B[name] = type(k.B["terrain"])(name, "terrain")
    slick = Painted(k, "Slickrock")
    red = Painted(k, "Entrada")
    wall = Painted(k, "Wingate")
    b = Painted(k, "CanyonRoad")
    canyon(k, wall, b)
    bridge(k, b)
    campground(k, b)
    sand_flats(k, slick, b)
    balanced(k, red, wall, slick)
    windows(k, red, slick)
    wolfe_ranch(k, b)
    delicate(k, red, slick)
    lookouts(k, b)
    high_desert(k, wall, slick)
    vegetation(k, b, Painted(k, "DesertSoil"))
    desert_gardens(k, b, slick)
    la_sals(k)
    afternoon(k)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": pavement,
    "terrain": {"sea": False},
    "road_half_width": 4,
    "land": {"mid": 0xAC7653},
    "sky": [0xFFE1BD, 0xABD7EC, 0x5393D5, 0x245B9A, 0x143569],
    "haze": 0xBCA79B,
    "light": [0xFFE4BC, 1.8],
    "fill": [0xBED8ED, 0xB17F66],
    "sun_radius": 9,
    "sun_altitude": 0.54,
    "sun_azimuth": 2.79,
}
