"""Golden-hour ridge ride on Mulholland Drive, with the Valley and the LA basin below."""

import math

from bondi import beam, words
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin, smooth

UV = ((0, 0), (1, 0), (1, 1), (0, 1))


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length

    def height(d):
        d = max(0, min(length, d))
        stage = sum((s["level"] - mean) * max(0, min(d, s["to"]) - s["from"]) for s in stages)
        return 291 + 30 * math.sin(d / 790) + 21 * math.sin(d / 487) + 17 * math.sin(d / 2440) + stage * 0.0021

    def heading(d):
        return -math.radians(35) * math.sin(d / 70) * math.cos(d / 189 + 1)

    rows = []
    x = y = 0
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        h = heading(d)
        z = height(d)
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": z,
                "h": h,
                "k": heading(d + 0.5) - heading(d - 0.5),
                "g": 100 * (height(d + bc.STEP) - z) / bc.STEP,
            }
        )
        h = heading(d + bc.STEP * 0.5)
        x += bc.STEP * math.cos(h)
        y += bc.STEP * math.sin(h)
    return rows, stages, length, mean, 0.05


def road(r, st, length, col, bc):
    b = bc.Builder("RidgePavement", "terrain")
    b.colours = []
    # Share vertices across the edges of the markings. Raising narrow bands
    # by millimetres lets compression bury fragments of yellow in the asphalt.
    strips = (
        (-5.6, -4.27, 0xCEA97A),
        (-4.27, -4.12, 0x504D49),
        (-4.12, -4.025, 0xE9E1CF),
        (-4.025, -0.183, 0x504D49),
        (-0.183, -0.055, 0xFFB72C),
        (-0.055, 0.055, 0x504D49),
        (0.055, 0.183, 0xFFB72C),
        (0.183, 4.025, 0x504D49),
        (4.025, 4.12, 0xE9E1CF),
        (4.12, 4.27, 0x504D49),
        (4.27, 5.6, 0xCEA97A),
    )

    # Broken shade follows the long axis of the late-afternoon sun.
    def colour(i, side, tone):
        d = r.s[i]["d"] + side * 1.3
        shade = 0.5 + 0.34 * math.sin(d * 0.24) + 0.23 * math.sin(d * 0.447)
        amount = 1 - 0.33 * smooth(0.41, 0.98, shade)
        return tuple(value * amount for value in tone[:3]) + (1,)

    for i, p in enumerate(r.s[:-1]):
        for a, e, c in strips:
            z = 0
            tone = lin(c)
            b.quad(r.at(i, a, z), r.at(i + 1, a, z), r.at(i + 1, e, z), r.at(i, e, z))
            b.colours.extend(
                (colour(i, a, tone), colour(i + 1, a, tone), colour(i + 1, e, tone), colour(i, e, tone))
            )
    b.build(col)
    # Adjacent compressed chunks quantise their shared row independently.
    # Dark subgrade closes the hairline between rows against the bright sky.
    base = bc.Builder("RidgePavement", "terrain")
    base.colours = []
    for i in range(len(r.s) - 1):
        base.quad(
            r.at(i, -5.44, -0.084), r.at(i + 1, -5.44, -0.084), r.at(i + 1, 5.44, -0.084), r.at(i, 5.44, -0.084)
        )
        base.colours.extend((lin(0x423932),) * 4)
    base.build(col)


# Each turnout opens on only one side. The opposite cut remains visible on the return.
def vista(d, side):
    stops = (2630, 8270, 16420) if side > 0 else (12060,)
    return max(1 - smooth(84, 240, abs(d - at)) for at in stops)


HOUSES = (410, 1480, 2810, 4150, 6090, 9205, 10710, 13040, 14400, 15870)


def shelf(d, offset):
    """Height above the centre line. Leave a compacted verge next to the asphalt."""
    a = abs(offset)
    side = 1 if offset > 0 else -1
    cut = side * (math.sin(d / 94) + 0.56 * math.sin(d / 51 + 0.6))
    homes = (1 - smooth(79, 140, abs(d - 5220))) if side < 0 else 0
    if side < 0:
        for home in HOUSES:
            if abs(d - home) < 76:
                homes = max(homes, 1 - smooth(26, 76, abs(d - home)))
                break
    opening = max(vista(d, side), homes)
    bank = smooth(-0.2, 0.65, cut) * (1 - opening)
    fall = max(0, a - 6) * (0.39 + 0.075 * math.sin(d / 71))
    rise = 6.8 * smooth(6, 13, a) + 3.2 * smooth(13, 29, a)
    ledge = bank * rise - (1 - bank) * fall
    folds = math.sin(d / 47 + a / 41) + 0.54 * math.sin(d / 37 - a / 27)
    spur = 1 + 9 * folds + 18 * math.cos(d / 134 + a / 76)
    mass = 7 + 15 * math.sin(d / 122 - a / 87) + 6 * folds
    far = mass * (1 - opening) - 62 * opening
    rim = 15 + 11 * math.cos(d / 94) + 5 * folds
    valley = ledge + (spur - ledge) * smooth(27, 90, a) * (1 - opening)
    valley += (far - valley) * smooth(76, 170, a)
    valley += (rim - valley) * smooth(255, 460, a)
    return valley + smooth(7, 24, a) * folds * 1.8 - 0.12


def land(r, col, theme, bc):
    b = bc.Builder("Folded ridges", "terrain")
    b.colours = []
    offsets = (5.36, 6, 8, 12, 19, 28, 44, 66, 98, 141, 202, 272, 354, 458, 650)
    dry, green, mauve = lin(0xD2A365), lin(0x61683C), lin(0x90808C)

    def point(i, side, a):
        p = r.s[i]
        x, y, z = r.at(i, a * side)
        # Across the distant hills run in world space so the road's curves
        # cannot fold the blanket of terrain over itself.
        blend = smooth(22, 96, a)
        x += (p["x"] - x) * blend
        y += (p["y"] + side * a - y) * blend
        dz = shelf(p["d"], side * a)
        t = 0.43 + 0.26 * math.sin(y / 21 + x / 15) + 0.22 * math.sin(y / 6 - x / 11)
        brush = bc.mix(dry, green, t)
        shadow = 1 + 0.17 * math.sin(y / 17 + x / 31)
        c = tuple(v * shadow for v in brush[:3]) + (1,)
        return (x, y, z + dz), bc.mix(c, mauve, 0.78 * smooth(55, 320, a))

    for side in (-1, 1):
        previous = None
        # The narrow verge follows every road sample. Further out use the
        # same vertices for shared ridgelines to avoid cracks at section joins.
        for i in range(len(r.s)):
            row = [point(i, side, a) for a in offsets]
            if previous:
                for j in range(len(row) - 1):
                    face = (previous[j], row[j], row[j + 1], previous[j + 1])
                    if side < 0:
                        face = face[::-1]
                    b.quad(*(v[0] for v in face))
                    b.colours.extend(v[1] for v in face)
            previous = row
    b.build(col)

    def sample(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        p = r.s[i]
        left = (y - p["y"]) * math.cos(p["h"]) - (x - p["x"]) * math.sin(p["h"])
        return p["z"] + shelf(p["d"], left)

    return None, sample


def sandstone(art, at, u, v, z, w, height, phase):
    # Tilted bedding and different depths on the weathered faces.
    tones = (0x87533C, 0xA86B43, 0xD08E56, 0xAD714D, 0xE1AD6F)
    ring = [
        (-0.62, -0.54),
        (-0.19, -0.88),
        (0.38, -0.71),
        (0.57, -0.34),
        (0.44, 0.52),
        (0.24, 0.84),
        (-0.41, 0.77),
        (-0.57, 0.23),
    ]
    south = 1 if v > 0 else -1
    base = None
    for layer, top in enumerate((-0.58, 0.24, 0.34, 0.65, 0.83, 1)):
        scale = 1 - layer * 0.055 + 0.04 * math.cos(phase + layer * 2)
        edge = [
            at(
                u + w * x * scale + top * 0.47,
                v + south * y * scale * height * 0.55,
                z + height * (top + 0.16 * x + 0.11 * y + 0.03 * math.sin(phase + j)),
            )
            for j, (x, y) in enumerate(ring)
        ]
        if base:
            for j in range(8):
                c = lin(tones[layer - 1])
                tone = 0.84 + 0.23 * math.sin(phase * 0.31 + j)
                shade = tuple(tone * x for x in c[:3]) + (1,)
                dark = tuple(0.73 * x for x in shade[:3]) + (1,)
                art.face((base[j - 1], base[j], edge[j], edge[j - 1]), (dark, dark, shade, shade))
        base = edge
    art.face(edge, (lin(0xEDBB7B),) * len(edge))


def yucca(art, p, size, flower):
    x, y, z = p
    for i in range(23):
        theta = i * 2.4
        c, s = math.cos(theta) * size, math.sin(theta) * size
        h = size * (0.4 + i * 0.031)
        r = 0.98 - i * 0.031
        colour = lin((0x738459, 0x98A071, 0x829783)[i % 3])
        left = (x + c * 0.34 * r - s * 0.053, y + s * 0.34 * r + c * 0.053, z + 0.45 * h)
        right = (x + c * 0.34 * r + s * 0.053, y + s * 0.34 * r - c * 0.053, z + 0.45 * h)
        tip = (x + c * r, y + s * r, z + h)
        art.face((p, left, tip, right), (lin(0x3C4732), colour, lin(0xEAD78E), colour))
    if flower:
        art.tube(p, 0.034, 0.018, 2.7 * size, lin(0x8C6732), lin(0xCDAB53), 6)
        for i in range(15):
            radius = (0.185 - 0.007 * i) * size
            q = (
                x + radius * 0.67 * math.cos(i * 2.4),
                y + radius * 0.67 * math.sin(i * 2.4),
                z + (1.55 + i * 0.085) * size,
            )
            art.tube(q, radius * 0.65, 0.03, 0.33 * size, lin(0xDCAD6A), lin(0xFFF6D2), 5, lin(0xFFF6D2))


def overlook(k, art, plate):
    # Frame the skyline in the tangent of the approach, independent of the
    # tighter bend downstream. Hide the lower margin behind a real spur.
    at, _ = site(k, 2630)

    def city(x, y, z):
        return at(0.955 * x + 0.297 * y, -0.297 * x + 0.955 * y, z)

    picture(plate, (city(-166, 173, -64), city(166, 173, -64), city(166, 173, 20), city(-166, 173, 20)), UV)
    # Lower canyon with two curving carriageways and cast concrete piers.
    for lane in (-1, 1):
        prev = edge = line = None
        for i in range(-7, 37):
            x = -64 + i * 4
            y = 65 + 16 * math.sin(i * 0.212) + lane * 3.45
            z = -11 + 1.38 * math.sin(i * 0.14)
            if prev and edge and line:
                beam(art, prev, city(x, y, z), 5.2, 0.98, lin(0x988475))
                beam(art, edge, city(x, y + lane * 2.35, z + 0.71), 0.18, 0.51, lin(0xF2DEBA))
                beam(art, line, city(x, y, z + 0.52), 0.16, 0.04, lin(0xF6EDD1))
            if i % 3 == 0:
                art.tube(city(x, y, z - 31), 0.67, 0.84, 30.9, lin(0x694F46), lin(0xAD8F74), 7)
            prev = city(x, y, z)
            edge = city(x, y + lane * 2.35, z + 0.71)
            line = city(x, y, z + 0.52)
    # The two ends meet the flanks of the canyon beyond the visible traffic.
    for side in (-1, 1):
        a = lambda u, v, z: city(u, v + 69, z - 39)
        for i in range(6):
            sandstone(art, a, -6 + side * (79 + 5 * i), 1.9, 0, 31, 32 + 3 * math.cos(i), i)
    for i in range(28):
        x = -135 + 10 * i
        height = 21 + 4 * math.cos(i * 0.6) + 4 * math.sin(i * 0.29)
        a = lambda u, v, z: city(u, v + 107, z - 51)
        sandstone(art, a, x, 2, 0, 24, height, i * 0.37)
    # Animal on a ledge close enough to read the muzzle against the basin.
    perch, _ = site(k, 2634, 8.95)
    sandstone(art, perch, -0.17, 0.1, -2.68, 4, 2.4, 2)
    art.tube(perch(0, 0, -2), 1.85, 1.39, 2.36, lin(0x744935), lin(0xBD875C), 9, lin(0xE2AC72))


def street_blade(k, art):
    # Slim reflective white strokes on a cobalt street blade.
    at, h = site(k, 89, -5.81)

    def local(y, z, x=0):
        return at(-0.38 * y + 0.925 * x, 0.925 * y + 0.38 * x, z)

    silver, ink = lin(0xD1D1CB), lin(0x225CAB)
    art.tube(at(0, 0, -1.2), 0.072, 0.057, 4.47, lin(0x656671), silver, 9, silver)
    art.box(local(0, 2.442), (0.128, 3.76, 0.761), h + 0.39, silver)
    art.box(local(0, 2.473, -0.062), (0.038, 3.7, 0.699), h + 0.39, ink)
    for label, offset, tag, w in (("MULHOLLAND", 0.233, 0.468, 3.025), ("DR", -1.505, 0.269, 0.429)):
        anchor = local(offset, 2.604 if offset > 0 else 2.764, -0.097)
        words(art, label, anchor, (math.sin(h + 0.39), -math.cos(h + 0.39), 0), (0, 0, 1.32), tag, w, 0xFFFBE7)


def sage(art, p, r):
    """Tight grey-green leaves with a dry halo of twig tips."""
    for j in range(5):
        x = p[0] + 0.47 * r * math.cos(j * 2.4)
        y = p[1] + 0.47 * r * math.sin(j * 2.4)
        z = p[2] - 0.09 * r
        size = r * (0.39 + 0.08 * math.cos(j * 1.95))
        top = r * (0.52 + 0.237 * math.sin(j * 2.37))
        shade = lin(0x343B22)
        c = lin((0x828348, 0x8B955E, 0x808458, 0x9A9857, 0x92984C)[j])
        art.tube((x, y, z), size * 0.72, size, top * 0.65, shade, c, 6)
        art.tube((x, y, z + top * 0.65), size, size * 0.31, top * 0.35, c, lin(0xB9AB6C), 6, c)
        for n in range(4):
            angle = n * 2.4 + j * 2
            a = (x, y, z + top * 0.49)
            b = (x + size * math.cos(angle), y + size * math.sin(angle), z + top * (1 + 0.3 * math.sin(angle)))
            beam(art, a, b, 0.018, 0.026, lin(0xDABB6B))


def live_oak(k, art, d, offset, size):
    """Low twisting limbs form a broad canopy above the dry hillside."""
    at, _ = site(k, d, offset)
    foot = shelf(d, offset) - 0.7

    def point(x, y, z):
        return at(x * size, y * size, foot + z * size)

    bark = lin(0x584835)
    beam(art, point(0, 0, 0), point(0.14, 0.06, 2.65), size * 0.49, size * 0.43, bark)
    for i in range(5):
        a = i * 2.4 + d
        x, y = math.cos(a), math.sin(a)
        joint = point(x * 1.13, y * 1.13, 2.42 + 0.29 * i)
        beam(art, point(0.11, 0.045, 1.92 + 0.12 * i), joint, 0.26 * size, 0.227 * size, bark)
        for j in range(3):
            b = a + (j - 1) * 0.6
            r = 2.4 - 0.32 * (j % 2) - 0.21 * i
            u, v = math.cos(b) * r, math.sin(b) * r
            h = 3.42 + 0.325 * i + 0.24 * math.sin(i * 4 + j)
            beam(art, joint, point(u, v, h), 0.127 * size, 0.104 * size, bark)
            for n in range(4):
                q = i * 5 + j * 13 + n * 2.4
                tx = u + 0.74 * math.cos(q)
                ty = v + 0.74 * math.sin(q)
                tz = h - 0.27 + 0.263 * math.sin(q * 0.37)
                r0 = size * (0.665 + 0.23 * math.cos(q * 3))
                leaf = lin((0x556231, 0x606C37, 0x697433, 0x71793C)[(i + n + j) % 4])
                crown = lin((0x949242, 0xA1A253, 0x969754)[(i + j) % 3])
                art.tube(point(tx, ty, tz), r0 * 0.54, r0, 0.64 * size, lin(0x333D24), leaf, 6)
                art.tube(point(tx, ty, tz + 0.64), r0, r0 * 0.46, 0.53 * size, leaf, crown, 6, crown)


def cuts(k, art):
    street_blade(k, art)
    for d, off, size in (
        (99, -10.25, 1.54),
        (107, -16.77, 1.64),
        (118, -13.42, 1.39),
        (104, 15, 1.32),
        (2667, 13, 1.35),
        (2662, -10, 1.18),
    ):
        live_oak(k, art, d, off, size)
    for d in range(76, 137, 3):
        off = -5.29
        road = k.road.pos
        beam(art, road(d, off, -0.08), road(d, off, 0.71), 0.115, 0.17, lin(0x746357))
        for z in (0.54, 0.69):
            beam(art, road(d, off + 0.052, z), road(d + 3, off + 0.052, z), 0.094, 0.15, lin(0xB7BBC1))
        beam(art, road(d, off + 0.098, 0.756), road(d + 3, off + 0.098, 0.756), 0.035, 0.035, lin(0xFFF1CE))
    for i in range(38):
        d = 78 + i * 1.57
        off = 6.13 + 0.47 * (1 + math.sin(i * 1.2))
        sage(art, k.road.pos(d, off, shelf(d, off) - 0.12), 0.78 + 0.54 * math.cos(i * 2.45))
        sage(art, k.road.pos(d, -off, shelf(d, -off) - 0.025), 1.59 + 0.66 * math.sin(i))
    for i in range(26):
        d = 2621 + i * 1.46
        x = 5.99 + 0.445 * math.sin(i * 1.2)
        sage(art, k.road.pos(d, x, shelf(d, x) - 0.09), 0.74 + 0.49 * math.cos(i * 2.45))
        if i % 2:
            sage(art, k.road.pos(d + 6, -x, shelf(d + 6, -x) - 0.09), 1.19)

    # Scatter gold seed heads through the sage, clustered around the verge.
    for d0, side in ((78, -1), (83, 1), (2618, 1), (2633, -1)):
        for i in range(60):
            d = d0 + 0.51 * i
            off = side * (5.782 + 0.379 * math.cos(i * 2.43))
            at, _ = site(k, d, off)
            z = shelf(d, off) - 0.055
            for j in range(3):
                l = 0.18 + 0.115 * math.sin(j * 1.13 + i * 0.87)
                base = at(0, 0, z)
                end = at(0.08 * j - 0.09, 0.081 * j, l + z)
                beam(art, base, end, 0.018, 0.023, lin(0x9F8B4C))
                beam(art, end, at(0.13 * j - 0.115, 0.131 * j, l + z + 0.096), 0.029, 0.035, lin(0xF6D88D))

    for d in range(-24, 17140, 35):
        if max(vista(d, 1), vista(d, -1)) > 0.2:
            continue
        side = 1 if math.sin(d / 94) + 0.56 * math.sin(d / 51 + 0.6) > 0 else -1
        if side < 0 and (d < 100 or 5080 < d < 5320):
            continue
        a, _ = site(k, d)
        if shelf(d, side * 10) > 1.4:
            sandstone(art, a, 0, side * 9.5, 0, 11, 5, d)
        left = side * 7.2
        yucca(art, k.road.pos(d, left, shelf(d, left) - 0.07), 0.8 + 0.22 * math.cos(d), d % 70 > 30)
    for i, d in enumerate((84, 90, 97, 105, 113, 128, 144)):
        a, _ = site(k, d)
        sandstone(art, a, 0, 10.15, -0.65, 9.94, 4 + 2 * math.sin(d), d)
        for j in range(3):
            q = d + j * 0.94
            off = 7.48 + 0.28 * math.cos(q)
            sandstone(
                art,
                a,
                j * 1.75 - 2,
                off,
                shelf(d, off) - 0.59,
                1.89 + 0.59 * math.sin(q),
                1.35 + 0.64 * math.cos(q),
                q,
            )
        left = 6.63
        yucca(art, k.road.pos(d + 1.7, left, 0.27), 1.14 + 0.27 * math.sin(i), i != 1)
    for d in (2623, 2638, 2641):
        yucca(art, k.road.pos(d, 6.58, shelf(d, 6.58) - 0.075), 0.91, d != 2638)


def hillside_home(k, art, d, offset, yaw, deck, colour, tall):
    """A glazed pavilion cantilevered over the hillside on steel trestles."""
    base, h = site(k, d, offset)
    c, s = math.cos(yaw), math.sin(yaw)

    def at(u, v, z):
        return base(u * c - v * s, v * c + u * s, z + deck)

    def box(u, v, z, l, w, height, tint):
        art.box(at(u, v, z), (l, w, height), h + yaw, lin(tint))

    steel, shade, wood, white = 0x343940, 0x252B30, 0xAA5937, 0xFCE9BB
    for x in (-6.66, 0, 6.66):
        for y in (-3.95, 3.95):
            box(x, y, -16, 0.62, 0.62, 9.6, 0xA89B85)
            box(x, y, -6.46, 0.41, 0.36, 6.49, steel)
            box(x, y, -0.61, 0.54, 0.47, 0.35, shade)
            beam(art, at(x, y, -5.54), at(x, y * 0.24, -0.36), 0.26, 0.29, lin(steel))
            if x:
                beam(art, at(x, y, -5.18), at(x * 0.38, y, -0.26), 0.22, 0.29, lin(steel))
        box(x, 0, -0.45, 0.38, 11.96, 0.32, shade)
    box(0, 0, -0.22, 18.16, 12.76, 0.51, colour)
    box(0, 0, 0.284, 18, 12.67, 0.09, 0xD0B290)

    # Recess the windows behind a continuous roof. Vary the reflected
    # mountain and sky tones on either side of the glazed corner.
    def pavilion(x, z, length):
        box(x, -0.91, z, length, 7.7, 3.39, shade)
        box(x + 0.09, -0.96, z + 3.19, length + 2.4, 9.8, 0.17, wood)
        box(x + 0.09, -0.96, z + 3.33, length + 2.65, 10.05, 0.21, steel)
        box(x + 0.09, -0.96, z + 3.52, length + 2.78, 10.18, 0.195, colour)
        box(x + 0.14, -0.96, z + 3.7, length + 2.56, 10.02, 0.094, 0xDAB994)
        for j in range(round(length / 2)):
            u = x - length / 2 + 1 + 2 * j
            tone = (0x477076, 0xA55F3A, 0x426571, 0x617973, 0x37606C, 0x395965, 0x426268)[j % 7]
            box(u, 2.968, z + 0.19, 1.91, 0.04, 2.85, tone)
            box(u, 3.005, z + 2.53, 1.92, 0.04, 0.51, 0xA1AF9C if j % 7 != 1 else 0xD78B47)
            box(u - 0.962, 3.03, z, 0.12, 0.12, 3.2, steel)
            box(u, 3.019, z + 2.51, 1.98, 0.085, 0.054, steel)
        for a in (-1, 1):
            u = x + a * length * 0.5
            for j in range(5):
                v = -4 + 1.54 * j
                box(u + 0.02 * a, v, z + 0.16, 0.055, 1.48, 2.95, (0x446273, 0x62868C, 0x9B633F)[(j + 1) % 3])
                box(u + 0.09 * a, v - 0.689, z, 0.12, 0.131, 3.24, steel)
                box(u + 0.087 * a, v, z + 2.52, 0.05, 1.51, 0.074, steel)
            box(u + 0.17 * a, -0.8, z, 0.39, 0.6, 3.21, white)
            box(u + 0.04 * a, 2.94, z, 0.14, 0.2, 3.23, steel)
        # Cedar louvres shade part of the front room.
        for j in range(12):
            box(x + 0.24 * length + j * 0.218, 3.12, z, 0.104, 0.385, 3.21, wood)

    pavilion(0, 0.37, 14)
    if tall:
        pavilion(2, 4.16, 8)
    else:
        box(4.78, -2.74, 4.16, 2.39, 1.24, 1.46, 0xAF714A)
    # Terrace, handrail and planters.
    for y in (-5.73, 6.03):
        for z in (0.73, 1.09, 1.365):
            if y < 0:
                box(0, y, z, 17.68, 0.051, 0.048, steel)
            else:
                for side in (-1, 1):
                    box(side * 5.19, y, z, 7.29, 0.051, 0.048, steel)
        for i in range(-4, 5):
            if i or y < 0:
                box(i * 2.21, y, 0.352, 0.09, 0.09, 1.07, steel)
    for side in (-1, 1):
        box(side * 8.86, 0.15, 1.36, 0.095, 11.78, 0.088, steel)
        for j in range(5):
            box(side * 8.86, -4.76 + j * 2.4, 0.352, 0.076, 0.076, 1.045, steel)
        box(side * 6, 5, 0.39, 3.33, 1.14, 0.46, wood)
        for j in range(3):
            yucca(art, at(side * 6 + j - 1, 5, 0.79), 0.54 + 0.08 * j, False)
    # Footbridge across the slope to the gravel shoulder.
    end = (-offset - 5.06) / c
    step = (end - 6.1) / 13
    rise = (0.37 + deck + 0.059) / 13
    for i in range(14):
        box(0, 6.1 + step * i, 0.192 - i * rise, 3.01, step + 0.018, 0.202, 0xDFB878)
    for j in (-1, 1):
        beam(art, at(1.49 * j, 6.1, 1.36), at(1.49 * j, end, 1.36 - 13 * rise), 0.086, 0.086, lin(steel))
        for i in range(0, 14, 3):
            box(1.49 * j, 6.1 + step * i, 0.246 - i * rise, 0.104, 0.104, 1.139, steel)


def houses(k, art):
    for d, off, yaw, level, colour, tall in (
        (5205, -16.26, 0.19, 0.64, 0xFFF0D2, False),
        (5234, -17, -0.12, 0.44, 0xF1D8AD, True),
        (5267, -17, 0.106, 0.467, 0xCB8767, False),
    ):
        hillside_home(k, art, d, off, yaw, level, colour, tall)
    for i, d in enumerate(HOUSES):
        hillside_home(
            k,
            art,
            d,
            -16.2,
            -0.15 + 0.27 * math.sin(i),
            0.31,
            (0xFEEACD, 0xC38D59, 0xBFAC9E)[i % 3],
            i % 4 == 1,
        )
    for d in (5194, 5219, 5248):
        live_oak(k, art, d, -22.5, 1.17)
    for d in (5204, 5237, 5265):
        # A post box at one side of the stairs, recessed from traffic.
        a, h = site(k, d + 2, -5.86)
        art.box(a(0, 0, -0.48), (0.16, 0.16, 1.59), h, lin(0x684632))
        art.box(a(0, 0, 1.079), (0.45, 0.628, 0.37), h, lin(0x605E59))
        art.box(a(-0.224, 0.051, 1.38), (0.052, 0.095, 0.23), h, lin(0xBA4125))
        art.box(a(-0.217, 0.119, 1.603), (0.045, 0.207, 0.109), h, lin(0xD03E29))
        for i in (-2, -1, 0, 1, 2):
            left = 6.84 + math.cos(i * 0.74)
            pos = d + i * 2.4
            sage(art, k.road.pos(pos, left, shelf(pos, left) - 0.015), 0.95 + 0.26 * math.sin(d + i))
    for i in range(33):
        d = 5188 + 2.39 * i
        left = -6.57 - 0.43 * math.sin(i * 0.73)
        if min(abs(d - station) for station in (5203, 5235, 5266)) > 2:
            sage(art, k.road.pos(d, left, shelf(d, left) - 0.013), 1.14 + 0.31 * math.cos(i * 2.4))
        if i % 5 == 0:
            yucca(art, k.road.pos(d, 6.9, shelf(d, 6.9) - 0.09), 1.26, i % 10 == 0)
    for i in range(13):
        d = 5187 + 1.18 * i
        for side in (-1, 1):
            left = side * (5.965 + 0.312 * math.cos(i * 0.33))
            sage(art, k.road.pos(d, left, shelf(d, left) - 0.024), 0.93 + 0.57 * math.cos(i * 1.86))
        if i == 4 or i == 8:
            yucca(art, k.road.pos(d, -6.87, shelf(d, -6.87) - 0.073), 1.28, False)


def lee(k, art, slope, letters):
    """Perspective on Mount Lee from the Griffith side of the ridge."""
    at, h = site(k, 8272)
    theta = 0.69
    c, s = math.cos(theta), math.sin(theta)

    def city(x, y, z):
        return at((143 + y) * c + x * s, (143 + y) * s - x * c, z)

    def ground(x, y):
        crown = 28 - 0.0024 * x * x + 1.31 * math.sin(x * 0.143)
        shoulder = 2.94 * math.cos(0.22 * x + 0.068 * y) + 1.87 * math.sin(0.31 * x - 0.16 * y)
        bank = smooth(-18, -58, y)
        return crown + (shoulder - 2.9) * bank - (abs(y - 26) * 0.444 + max(0, -y - 12) * 0.436)

    def pt(x, y, dz=0):
        return city(x, y, ground(x, y) + dz)

    # A darker folded spur behind the centre. The old hill art wraps around
    # the foot of the peak and yields to three-dimensional crags at the top.
    for i in range(29):
        x = -108 + i * 7.45
        a = lambda u, v, z: city(u, v + 32, z - 62)
        sandstone(art, a, x, 1.4, 0, 23, 56 + 6 * math.cos(i * 0.57), i)
    soil = lin(0xB28756)
    brush = lin(0x47472B)
    prev = None
    for i in range(47):
        x = -115 + 5 * i
        row = []
        for j in range(21):
            y = -89 + 7.3 * j + max(0, x - 30) * 0.95 * (1 - smooth(0, 19, j))
            f = 0.56 + 0.22 * math.cos(x * 0.36 + y * 0.062) + 0.20 * math.sin(y * 0.27 + x * 0.095)
            rgb = tuple(a * f + b * (1 - f) for a, b in zip(soil, brush))
            row.append((pt(x, y), rgb))
        if i:
            for j in range(1, len(row)):
                face = (prev[j - 1], row[j - 1], row[j], prev[j])
                art.face([q[0] for q in face], [q[1] for q in face])
        prev = row
    # Break up the ridge with the local scrub texture on the near face.
    # Map only the lower reaches. The summit masts are separate geometry.
    for i in range(18):
        x = -81 + i * 9
        t = i / 18
        prev = None
        for j in range(11):
            y = -77 + 7 * j
            edge = [
                (
                    pt(x + dx, y + max(0, x + dx - 30) * 0.89, 1.72),
                    (0.15 + t * 0.7 + dx / 9 * 0.7 / 18, 0.064 + j * 0.062),
                )
                for dx in (0, 9)
            ]
            if prev:
                quad = (prev[0], prev[1], edge[1], edge[0])
                picture(slope, tuple(q[0] for q in quad), tuple(q[1] for q in quad))
            prev = edge
    # The wide service track follows the contour below the supports.
    for i in range(57):
        x = -58 + 2 * i
        point = pt(x, -14 + 3 * math.cos(x * 0.107) - x * 0.036, 2.47)
        if i:
            beam(art, prev, point, 1.71, 0.32, lin(0xFAC889))
        prev = point
    for i in range(45):
        x = -66 + 25 * math.cos(i * 2.4) + i * 0.46
        y = -29 - 29 * (0.5 + 0.5 * math.cos(i * 0.178))
        sage(art, pt(x, y, 1.39), 2.45 + 0.95 * math.sin(i * 1.44))
    for n in range(52):
        x = -72 + 2.38 * n
        y = -21 + 4.1 * math.cos(n * 2.44)
        sage(art, pt(x, y, 1.52), 2.16 + 1.13 * math.cos(n * 0.75))
    # Nine individually spaced and inclined white panels on steel frames.
    for i, (x, width) in enumerate(
        zip(
            (-38, -28.5, -20, -11.8, -3.55, 6.52, 17.5, 27.13, 37.1),
            (8.73, 9.22, 7.75, 7.76, 9.07, 11.57, 9.1, 9.28, 9.6),
        )
    ):
        y = -1.82 + 1.58 * math.sin(i * 1.11)
        z = ground(x, y) + 0.243

        def letter(dx, dz, depth=0.39, x=x, y=y, z=z, i=i):
            return city(x + dx, y + depth + dx * 0.043 * math.sin(i) + dz * 0.033, z + dz + 0.027 * dx)

        for dx in (-0.19 * width, 0.19 * width):
            beam(art, letter(dx, -2), letter(dx, 10), 0.245, 0.23, lin(0x4A4840))
            beam(art, letter(dx, 8.4), pt(x + dx, y + 4.55, -0.6), 0.216, 0.214, lin(0x98806B))
        u = width / 2
        picture(
            letters,
            (letter(-u, -0.73, 0), letter(u, -0.73, 0), letter(u, 12.36, 0), letter(-u, 12.36, 0)),
            ((i / 9, 0.124), ((i + 1) / 9, 0.124), ((i + 1) / 9, 0.874), (i / 9, 0.874)),
        )
    # A small transmitter building, open steel lattice and two guy wires.
    z = ground(24, 26)
    art.box(city(24, 26, z - 2.1), (8, 5.2, 5.1), h + theta, lin(0xB7ADA4))
    for n, (x, size) in enumerate(((23, 1), (34, 0.57), (15, 0.47))):

        def mast(dx, hh, x=x, size=size):
            return city(x + size * dx, 26, z + hh * size)

        for j in range(8):
            r = 1.86 - j * 0.165
            for side in (-1, 1):
                a = mast(side * r, j * 2.59)
                b = mast(side * (r - 0.165), (j + 1) * 2.59)
                item = lin(0xC0B89F if j % 2 else 0xA46338)
                beam(art, a, b, 0.29, 0.309, item)
                beam(art, a, mast(-side * (r - 0.165), (j + 1) * 2.59), 0.123, 0.14, lin(0x595552))
            beam(art, mast(r, j * 2.59), mast(-r, j * 2.59), 0.24, 0.25, lin(0x736F6A))
        beam(art, mast(0, 17), mast(0, 26), 0.34, 0.35, lin(0x7D797C))
        if not n:
            for width in (-14, 17):
                beam(art, mast(0, 16), pt(x + width, 24, -0.3), 0.117, 0.12, lin(0xA6A59F))
    # A quail pauses on a sun-warmed boulder above the fence.
    ledge, _ = site(k, 8275, 6.947)
    sandstone(art, ledge, 0, 0.28, -1.9, 2.94, 2.31, 1.3)
    art.tube(ledge(0, 0, -1), 1.58, 0.97, 1.96, lin(0x7B513A), lin(0xB3784E), 8, lin(0xDEAD7B))
    for i in range(20):
        d = 8260 + 2.13 * i
        off = 5.78 + 0.29 * math.cos(i)
        sage(art, k.road.pos(d, off, shelf(d, off) - 0.018), 1.13 + 0.46 * math.sin(i * 0.94))
        sage(art, k.road.pos(d + 7, -off, shelf(d + 7, -off) - 0.025), 1.06 + 0.43 * math.cos(i))
        if i % 4 == 0:
            yucca(art, k.road.pos(d, -6.26, shelf(d, -6.26) - 0.11), 0.9, True)


def valley_grid(k, art, plate):
    at, h = site(k, 12060)
    turn = -1.045
    s, c = math.sin(turn), math.cos(turn)

    def town(x, y, z):
        return at(c * y + s * x, s * y - c * x, z)

    # A broad arc of streets backed by the San Gabriel Mountains.
    def sky(t, z):
        return town(239 * math.sin(t), 217 * math.cos(t), z)

    for i in range(13):
        a, b = (-0.432 + j * 0.111 for j in (i, i + 1))
        picture(
            plate,
            (sky(a, -66), sky(b, -66), sky(b, 19), sky(a, 19)),
            ((i / 13, 0), ((i + 1) / 13, 0), ((i + 1) / 13, 1), (i / 13, 1)),
        )

    # Studio district. Low rectangular sound stages anchor the valley floor.
    def box(x, y, z, w, l, up, tone):
        art.box(town(x, y, z), (l, w, up), h + turn, lin(tone))

    for i in range(3):
        height = -20.7 - i * 2.6
        depth = 78 + 23 * i
        box(11, depth, -50, 71, 24, height + 50, 0x8D8778)
        box(11, depth, height, 71, 3.88, 0.055, 0x797873)
        for j in range(6):
            x = j * 11.37 - 17.6
            y = depth + 3.74
            z = height + 4.23
            tone = (0xDBD7BC, 0xCDB996, 0xF3E8D2)[(i + j) % 3]
            box(x, y, height, 9.68, 14, 4.27, tone)
            box(x, y - 7.07, height, 3.77, 0.124, 2.92, 0x81796C)
            box(x + 3.51, y - 7.07, height, 0.79, 0.14, 1.81, 0x4B5A65)
            for m in range(4):
                box(x - 3.94 + m * 2.6, y - 7.08, z - 0.49, 1.61, 0.141, 0.39, 0x53585E)
            # A corrugated barrel roof with a pale ridge vent.
            prev = None
            for m in range(9):
                u = (m - 4) * 1.21
                roof = z + 1.05 * (1 - (u / 4.84) ** 2)
                left, right = town(x + u, y - 7.21, roof), town(x + u, y + 7.21, roof)
                if m:
                    art.face((prev[0], left, right, prev[1]), (lin(0xF5F0DE),) * 4)
                    art.face((town(x, y - 7.21, z - 0.06), left, prev[0]), (lin(tone),) * 3)
                prev = left, right
            box(x, y, z + 1.01, 1.55, 8, 0.396, 0xB2ABA3)
            if j % 2 == 0:
                box(x + 2.38, y - 2.15, z + 0.63, 1.6, 2.17, 0.67, 0xF9F1E5)
        for m in range(14):
            x = m * 4.85 - 20
            box(x, depth - 7.01, height + 0.02, 2.91, 1.32, 0.74, (0x675952, 0xC39278, 0xD9D1C5)[m % 3])
            if m % 3 == 0:
                art.tube(
                    town(x + 1.39, depth - 8.73, height), 0.137, 0.169, 4.17, lin(0x4C4634), lin(0x977243), 6
                )
                art.tube(
                    town(x + 1.39, depth - 8.73, height + 3.76),
                    1.4,
                    0.372,
                    1.89,
                    lin(0x575E39),
                    lin(0x7B823D),
                    7,
                )
    # A single bronze-grey slab with paired horizontal window bands,
    # lighter end walls and a smaller rooftop core.
    x, y = 38, 98.2
    box(x, y, -29, 9.8, 6.54, 31.78, 0x46505A)
    for n in range(17):
        box(x, y, -21.31 + 1.388 * n, 9.93, 6.62, 0.544, 0x9D968B)
    for side in (-1, 1):
        box(x + side * 4.77, y, -28, 0.57, 6.83, 31.27, 0xD2C4B9)
    box(x, y, 2.61, 10, 6.98, 0.74, 0xB4AA9A)
    box(x, y, 3.14, 5.73, 4.18, 1.09, 0x61686B)
    for i in range(21):
        x = -32 + i * 4.64
        a = lambda u, v, z: town(u, v + 41, z - 33)
        sandstone(art, a, x, 1, 0, 7.3, 15.4 + 1.63 * math.cos(i * 0.73), i)
    for i in range(33):
        x = -19 + 2.4 * i
        y = 58 + 5.4 * math.cos(i * 1.38)
        z = -21 + 1.72 * math.sin(i * 0.948)
        art.tube(town(x, y, -39), 4.73, 2.45, z + 39, lin(0x534537), lin(0x667343), 8)
        sage(art, town(x, y, z - 0.19), 2.17 + 1.26 * math.cos(i * 0.946))
    for i in range(43):
        d = 12045 + 1.37 * i
        side = -1 if i % 3 else 1
        off = side * (6.14 + 0.58 * math.cos(i))
        sage(art, k.road.pos(d, off, shelf(d, off) - 0.042), 0.97 + 0.43 * math.sin(i * 0.68))
        if i % 9 == 2:
            yucca(art, k.road.pos(d, -6.94, shelf(d, -6.94) - 0.04), 1.09, i % 2 == 0)
    prev = lower = None
    for i in range(10):
        d = 12054 + 3 * i
        a, _ = site(k, d, -5.164)
        art.tube(a(0, 0, -0.5), 0.078, 0.062, 1.23, lin(0x77574F), lin(0xB29676), 8, lin(0xDFBA87))
        if i:
            beam(art, prev, a(0, 0, 0.683), 0.137, 0.124, lin(0xA37054))
            beam(art, lower, a(0, 0, 0.48), 0.075, 0.085, lin(0x6F5243))
        prev, lower = a(0, 0, 0.683), a(0, 0, 0.48)
    for i in range(3):
        d = 12050 + 2.13 * i
        off = -6.89
        yucca(art, k.road.pos(d, off, shelf(d, off) - 0.082), 1.42, False)
    live_oak(k, art, 12097, -14, 1.14)
    live_oak(k, art, 12110, -10, 1.38)


def bowl(k, art, plate):
    at, h = site(k, 16420)
    turn = 1.037
    s, c = math.sin(turn), math.cos(turn)

    def town(x, y, z):
        return at(c * y + s * x, s * y - c * x, z)

    picture(plate, (town(-254, 207, -62), town(55, 207, -62), town(55, 207, 18), town(-254, 207, 18)), UV)

    def box(x, y, z, w, d, height, tone):
        art.box(town(x, y, z), (d, w, height), h + turn, lin(tone))

    # Tiered benches fan out from the stage below the ridge. Aisles
    # interrupt the rows on three radii.
    x0 = 5
    stage = -9.61
    depth = 73
    box(x0, depth, stage - 29, 43.3, 17, 29, 0x786964)
    box(x0, depth, stage, 42.3, 15.7, 0.37, 0xC48A61)
    box(x0, depth + 3.73, stage + 1, 18, 4, 7.42, 0x453532)
    for j in range(17):
        t = (j - 8) * 1.14
        box(x0 + t, depth + 1, stage + 0.9, 0.447, 0.631, 6.3 - 0.171 * abs(t), 0xC58B54)
    prev = None
    for i in range(8):
        r = 7.47 + 0.903 * i
        y = depth + 1.79 - i * 0.864

        def arch(t, r=r, y=y):
            return town(x0 + r * math.cos(t), y, stage + 0.61 + r * 0.85 * math.sin(t))

        for j in range(23):
            p = arch(math.pi * j / 22)
            q = arch(math.pi * (j + 1) / 22)
            beam(art, p, q, 0.987, 0.996, lin(0xFFE1A6 if i % 2 else 0xDFC18B))
            beam(
                art,
                town(
                    x0 + r * math.cos(math.pi * j / 22),
                    y - 0.49,
                    stage + 0.61 + r * 0.85 * math.sin(math.pi * j / 22),
                ),
                town(
                    x0 + r * math.cos(math.pi * (j + 1) / 22),
                    y - 0.49,
                    stage + 0.61 + r * 0.85 * math.sin(math.pi * (j + 1) / 22),
                ),
                0.166,
                0.234,
                lin(0x765239),
            )
            if i:
                art.face((prev[j], prev[j + 1], q, p), (lin(0x875A31),) * 4)
            if not j:
                row = [p]
            row.append(q)
        prev = row
    for side in (-1, 1):
        x = x0 + side * 17.04
        box(x, depth - 3, stage, 6.5, 1.03, 10.4, 0x494446)
        box(x, depth - 3.71, stage + 3.8, 8.55, 0.71, 6.48, 0x221D29)
        box(x, depth - 4.13, stage + 4.14, 7.95, 0.148, 5.86, 0x51424C)
        box(x, depth - 4.3, stage + 4.39, 7.19, 0.182, 0.66, 0xD9934E)
        for j in range(8):
            box(x + side * 2.69, depth - 2.7, stage + 10.12 + j * 0.35, 0.52, 0.52, 0.64, 0x837974)
    # The near rows must read across the line of sight to the stage.
    # Hold their slope below that sightline and face the backs in pale wood.
    for j in range(12):
        radius = 10 + 1.573 * j
        up = stage + 0.61 + 0.149 * j
        for start, end in ((-1.03, -0.58), (-0.52, -0.036), (0.036, 0.52), (0.58, 1.03)):
            prev = back = foot = None
            for i in range(7):
                a = start + (end - start) * i / 6
                x = x0 + radius * math.sin(a)
                y = depth - radius * math.cos(a)
                if i:
                    if j == 11:
                        beam(art, foot, town(x, y, up - 7.87), 1.89, 16.23, lin(0x6D6447))
                    beam(art, prev, town(x, y, up), 1.69, 0.98, lin(0x795337))
                    beam(art, back, town(x, y, up + 0.73), 0.21, 0.33, lin(0xF9E2AF))
                prev, back, foot = town(x, y, up), town(x, y, up + 0.73), town(x, y, up - 7.87)
    # Mixed clusters of oaks outside the shell and down both sides
    # of the seating. The far treetops mask the foot of the skyline.
    for i in range(31):
        x = -37 + i * 2.38
        y = 34 + 3.26 * math.cos(i * 1.51)
        z = -8.81 + 0.83 * math.sin(i * 1.17)
        art.tube(town(x, y, -39), 5.14, 2.74, z + 39, lin(0x513621), lin(0x7B7C4B), 7, lin(0x817C37))
        sage(art, town(x, y, z - 0.39), 2.84 + 1.16 * math.cos(i * 0.739))
    # Continue the canopy around the western end of the terrace.
    for i in range(17):
        x = -93 + 4 * i
        y = 64 + 3.4 * math.cos(i)
        z = -14 + 2.76 * math.sin(i * 0.81)
        art.tube(town(x, y, -38), 9, 6, z + 38, lin(0x473928), lin(0x857948), 8)
        sage(art, town(x, y, z - 0.924), 4.82 + 1.43 * math.cos(i * 0.94))
    for i in range(107):
        x = -65 + i * 1.04
        y = depth + 27 + 7 * math.sin(i * 1.24)
        if i % 3:
            x = x0 + (-1 if i % 2 else 1) * (24 + 14 * abs(math.cos(i)))
            y = depth - 25 + 24 * math.cos(i * 0.71)
        z = -13.73 + 2.98 * math.cos(0.32 * i)
        r = 3.72 + 1.1 * math.sin(1.69 * i)
        art.tube(town(x, y, -42), r * 2, r, 42 + z, lin(0x665436), lin(0x5A5930), 7)
        for j in range(4):
            dx = r * 0.68 * math.cos(j * 2.4)
            dy = r * 0.68 * math.sin(j * 2.4)
            lift = 0.68 * math.sin(j * 1.8 + i)
            a = town(x + dx, y + dy, z - 2.7 + lift)
            top = town(x + dx, y + dy, z + 0.4 + lift)
            art.tube(a, r * 0.516, r * 0.84, 3.10, lin(0x223322), lin(0x535A2B), 7)
            art.tube(top, r * 0.84, r * 0.35, 1.99, lin(0x535A2B), lin(0x757739), 7, lin(0x87833F))


def terrace(k, art):
    base, h = site(k, 16422, 8.46)

    def edge(u):
        return 2.27 - 0.064 * u * u

    rust = lin(0x923D27)
    a, b = -7, 7
    for i in range(a, b):
        for level in (-0.32, 0.022):
            y = -3.07 if level > 0 else -2.87
            p = (
                base(i, y, level),
                base(i + 1, y, level),
                base(i + 1, edge(i + 1), level),
                base(i, edge(i), level),
            )
            art.face(p, (lin(0xD1AA7C if level > 0 else 0x805D46),) * 4)
        art.face(
            (
                base(i, edge(i), 0.023),
                base(i + 1, edge(i + 1), 0.023),
                base(i + 1, edge(i + 1), -5),
                base(i, edge(i), -5),
            ),
            (lin(0xA67F59),) * 4,
        )
        for level, width in ((1.06, 0.096), (0.64, 0.052), (0.19, 0.074)):
            beam(art, base(i, edge(i), level), base(i + 1, edge(i + 1), level), width, width, rust)
        for j in range(3):
            q = i + j / 3
            width = 0.083 if not j else 0.04
            beam(art, base(q, edge(q), -0.14), base(q, edge(q), 1.04), width, width, rust)
    for side in (-1, 1):
        for i in range(3):
            u = side * 7
            v = -2.87 + i * 0.68
            beam(art, base(u, v, 1.06), base(u, v + 0.68, 1.06), 0.076, 0.091, rust)
            beam(art, base(u, v, 0), base(u, v, 1.08), 0.071, 0.082, rust)
        for j in range(5):
            for i in range(2):
                art.box(
                    base(u, v - i * 0.95 - 0.49, -2.82 + j * 0.568),
                    (0.124, 0.97, 0.567),
                    h,
                    lin((0x92664E, 0xC39270, 0xA87557)[(i + j) % 3]),
                )
    # Flagstone seams, curb and warm fieldstone sides.
    for i in range(-6, 7):
        beam(art, base(i, -2.77, 0.032), base(i, edge(i), 0.032), 0.022, 0.018, lin(0x916043))
    for v in (-2, -1, 0, 1):
        length = math.sqrt((2.27 - v) / 0.064) - 0.08
        beam(art, base(-length, v, 0.033), base(length, v, 0.033), 0.018, 0.017, lin(0x915F49))
    for i in range(-7, 7):
        beam(art, base(i, edge(i), 0.116), base(i + 1, edge(i + 1), 0.116), 0.292, 0.214, lin(0xAA7657))
    # Caption beside a bronze relief of the surrounding hills.
    art.box(base(-3.12, 0.07, 0.018), (1.58, 0.91, 0.839), h, lin(0x9E7155))
    art.box(base(-3.12, 0.07, 0.857), (1.77, 0.983, 0.141), h, lin(0xCFB486))
    art.box(base(-3.12, 0.05, 0.998), (1.53, 0.76, 0.04), h, lin(0x554842))
    for j in range(4):
        for i in range(5):
            tone = (0xCF9870, 0x996549, 0xB48362)[(i + j) % 3]
            art.box(base(-3.75 + i * 0.315, -0.387, 0.032 + j * 0.209), (0.305, 0.099, 0.191), h, lin(tone))
    for i in range(7):
        art.box(base(-3.32, 0.26 - 0.058 * i, 1.041), (0.74, 0.018, 0.025), h, lin(0xE2B47F))
    for i in range(11):
        for side in (-1, 1):
            d = 16422 + side * (9.48 + 0.815 * i)
            left = 6.26 + 0.57 * math.cos(i)
            sage(art, k.road.pos(d, left, shelf(d, left) - 0.048), 1.28 + 0.56 * math.cos(i * 0.87))
            if i % 4 == 3:
                yucca(art, k.road.pos(d, 6.95, shelf(d, 6.95) - 0.086), 1.07, True)
    for i in range(35):
        d = 16404 + i * 1.31
        side = -1 if 16410 < d < 16435 else 1
        off = side * (6.1 + 0.54 * math.cos(i))
        sage(art, k.road.pos(d, off, shelf(d, off) - 0.056), 1.09 + 0.54 * math.cos(i * 2.4))


def scenery(k):
    art = Painted(k)
    flora = pictured(k, "CanyonPlants")
    basin = pictured(k, "LosAngelesBasin")
    valley = pictured(k, "ValleyGrid")
    letters = pictured(k, "MountLeeLetters")
    mount = pictured(k, "MountLeeSlope")
    signs = pictured(k, "MulhollandSigns")
    steel = lin(0xADB3AF)
    timber = lin(0x896C51)
    dark = lin(0x42484A)
    cuts(k, art)
    overlook(k, art, basin)
    houses(k, art)
    lee(k, art, mount, letters)

    def plant(d, off, n, r, high):
        a, _ = site(k, d, off)
        foot = shelf(d, off) - 0.22
        for angle in (0.25, 1.78):
            dx = r * math.cos(angle)
            dy = r * math.sin(angle)
            u = n / 3
            picture(
                flora,
                (a(-dx, -dy, foot), a(dx, dy, foot), a(dx, dy, foot + high), a(-dx, -dy, foot + high)),
                ((u + 0.002, 0), (u + 1 / 3 - 0.002, 0), (u + 1 / 3 - 0.002, 1), (u + 0.002, 1)),
            )

    def pole(x):
        return not (5130 < x < 5320 or 12006 < x < 12150 or any(abs(x - n) < 14 for n in HOUSES))

    for d in range(-46, 17212, 11):
        for side in (-1, 1):
            residence = side == -1 and any(abs(d - n) < 18 for n in HOUSES)
            if not (
                residence
                or (side == -1 and (77 < d < 97 or 5150 < d < 5300))
                or (side == 1 and (2570 < d < 2780 or 8120 < d < 8450 or 16300 < d < 16630))
                or (side == -1 and 11950 < d < 12270)
            ):
                for j in range(2):
                    plant(
                        d + k.rng.uniform(-4, 4),
                        side * k.rng.uniform(7 + 8 * j, 13 + 17 * j),
                        2,
                        k.rng.uniform(1.1, 2.8),
                        k.rng.uniform(0.75, 2.65),
                    )
                if d % 55 == -46 % 55:
                    plant(
                        d,
                        side * k.rng.uniform(9, 17),
                        k.rng.choice((0, 1)),
                        k.rng.uniform(2.7, 4.5),
                        k.rng.uniform(8, 14),
                    )
        if d % 44 == -46 % 44 and pole(d):
            a, h = site(k, d, -6.8)
            e, _ = site(k, d + 44, -6.8)
            art.tube(a(0, 0, -1.6), 0.21, 0.13, 8.85, timber, timber, 9, timber)
            art.box(a(0, 0, 6.95), (0.16, 2.36, 0.18), h, timber)
            for off in (-0.91, 0, 0.91) if pole(d + 44) else ():
                end = e(0, off, 7.18)
                start = a(0, off, 7.18)
                mid = tuple((v + w) * 0.5 for v, w in zip(start, end))
                sag = (mid[0], mid[1], mid[2] - 0.65)
                beam(art, start, sag, 0.031, 0.031, dark)
                beam(art, sag, end, 0.031, 0.031, dark)
        if abs(d - 8310) < 130 or 2645 < d < 2702:
            a, h = site(k, d, 5.9)
            e, _ = site(k, d + 11, 5.9)
            art.box(a(0, 0, -0.19), (0.17, 0.23, 1.12), h, steel)
            beam(art, a(0, 0, 0.73), e(0, 0, 0.73), 0.17, 0.23, steel)
    for d, n in ((112, 0), (2662, 1), (5225, 0), (8304, 1), (12088, 2), (16452, 3)):
        a, h = site(k, d, -5.45)
        art.box(a(0, 0, -0.05), (0.13, 0.13, 1.83), h, steel)
        u = n % 2 * 0.5
        v = (1 - n // 2) * 0.5
        picture(
            signs,
            (a(-0.12, 0.62, 1.36), a(-0.12, -0.62, 1.36), a(-0.12, -0.62, 2.57), a(-0.12, 0.62, 2.57)),
            ((u, v), (u + 0.5, v), (u + 0.5, v + 0.5), (u, v + 0.5)),
        )
    valley_grid(k, art, valley)
    bowl(k, art, basin)
    terrace(k, art)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": road,
    "terrain": {"sea": False},
    "road_half_width": 4.27,
    "land": {"mid": 0xAB956B},
    "sky": [0xF2B27E, 0xF2CA97, 0xB2CED2, 0x88B8DC, 0x519EC9],
    "haze": 0xF0B17E,
    "light": [0xFFDB9B, 2.04],
    "fill": [0xD7DFE5, 0xAF9272],
    "sun_radius": 12,
    "sun_altitude": 0.26,
    "sun_azimuth": 0.62,
}
