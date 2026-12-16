"""The Great Ocean Road, from the Memorial Arch to the surviving offshore span."""

import math
from itertools import pairwise

from worldkit import Painted, lin

LENGTH = 8450
PROFILE = (
    (0, 12),
    (460, 18),
    (980, 35),
    (1670, 17),
    (2180, 11),
    (3120, 51),
    (3760, 64),
    (4390, 39),
    (4750, 43),
    (4940, 33),
    (5120, 17),
    (5720, 36),
    (6360, 34),
    (6580, 14),
    (7080, 25),
    (7710, 38),
    (8070, 31),
    (8280, 12),
    (8450, 15),
)
VIEWS = (1670, 5050, 6550, 8240)


def elevation(d):
    for (a, z), (b, h) in pairwise(PROFILE):
        if d <= b:
            return z + (h - z) * max(0, d - a) / (b - a)
    return PROFILE[-1][1]


def heading(d):
    h = 0.17 * math.sin(d / 122) + 0.22 * math.sin(d / 233) + 0.13 * math.sin(d / 79)
    for view in VIEWS:
        t = d - view
        if -190 < t < 220:
            f = min(1, (t + 190) / 110, (220 - t) / 100)
            target = 0.93 - 0.99 * max(0, min(1, (t - 18) / 87))
            h = h * (1 - f) + target * f
    return h


points = [(-140.0, 0.0)]
for d in range(-139, LENGTH + 321):
    x, y = points[-1]
    h = heading(d - 0.5)
    points.append((x + math.cos(h), y + math.sin(h)))


def pos(d, off=0):
    i = max(0, min(len(points) - 2, math.floor(d) + 140))
    t = d + 140 - i
    x, y = points[i]
    a, b = points[i + 1]
    h = heading(d)
    return x + (a - x) * t - math.sin(h) * off, y + (b - y) * t + math.cos(h) * off


def lay(course, theme, bc):
    stages = bc.stages(course["plan"])
    rows = []
    for i in range(math.ceil((LENGTH + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        x, y = pos(d)
        rows.append(
            {
                "x": x,
                "y": y,
                "z": elevation(d),
                "d": d,
                "h": heading(d),
                "k": (heading(d + 1) - heading(d - 1)) / 2,
                "g": 100 * (elevation(d + 0.5) - elevation(d - 0.5)),
            }
        )
    return (
        rows,
        stages,
        LENGTH,
        sum(s["level"] * (s["to"] - s["from"]) for s in stages) / LENGTH,
        0,
    )


def lip(d):
    nearest = min(abs(d - v) for v in VIEWS)
    return (
        5.8
        + min(48, max(0, nearest - 32) * 0.13)
        + 205 * math.exp(-(((d - 3380) / 610) ** 4))
    )


def terrace(d):
    # Flat, graded parking cut into the headland rather than a floating slab.
    return max(
        max(0.0, min(1.0, (d - view - 58) / 11, (view + 114 - d) / 11))
        for view in VIEWS[1:]
    )


def surface(d, lane):
    if lane > 0:
        return elevation(d) - 0.22 + 0.024 * max(0, lane - 6)
    rise = max(0, -lane - 7)
    if lane < -7:
        rise -= min(rise, 10) * terrace(d)
    return (
        elevation(d)
        - 0.22
        + rise * (0.23 + 0.12 * math.sin(d / 131))
        + 0.08 * rise * math.sin(d / 57 + lane / 24)
    )


def road(road, st, length, col, bc):
    asphalt = bc.Builder("Road", "asphalt")
    yellow = bc.Builder("CentreLine", "yellow")
    paint = bc.Builder("RoadPaint", "paint")

    def band(i, batch, a, b, up):
        batch.quad(
            road.at(i, a, up),
            road.at(i, b, up),
            road.at(i + 1, b, up),
            road.at(i + 1, a, up),
        )

    for i in range(len(road.s) - 1):
        band(i, asphalt, 4.5, -4.5, 0.006)
        for side in (-1, 1):
            band(i, yellow, *sorted((side * 0.055, side * 0.16), reverse=True), 0.028)
            band(i, paint, *sorted((side * 4.28, side * 4.40), reverse=True), 0.027)
    for b in (asphalt, yellow, paint):
        b.build(col)


def land(r, col, theme, bc):
    def builder(name):
        b = bc.Builder(name, "terrain")
        b.colours = []
        b.uvs = []
        return b

    headland = builder("Clifftop")
    cliff = builder("PortLimestone")
    sea = builder("SouthernOcean")
    beach = builder("Beach")
    cove = builder("LochBeach")
    signature = builder("Apostle")
    arch = builder("LondonArch")
    foam = builder("RockWash")
    spray = builder("SaltSpray")

    def quad(batch, pts, col, uv=None):
        batch.quad(*pts)
        batch.colours.extend([lin(col)] * 4)
        batch.uvs.extend(uv or [(x / 52 + 0.26 * y / 52, z / 31) for x, y, z in pts])

    def edge(d):
        return (*pos(d, lip(d)), surface(d, lip(d)))

    def cap(d):
        return [
            (*pos(d, sideways), surface(d, sideways))
            for sideways in (
                -390,
                -180,
                -75,
                -33,
                -22,
                -17,
                -13,
                -7,
                -4.5,
                4.5,
                min(5.78, lip(d)),
                lip(d),
            )
        ]

    def coast(d):
        x, y, z = edge(d)
        return [
            (
                x + f * 2.6 * math.sin(d / 31),
                y + v + f * (9 * math.sin(d / 120) + 3 * math.sin(d / 37)),
                h,
            )
            for f, v, h in (
                (0, 0, z),
                (0.1, 1.4, z - 1.1),
                (0.25, 2.1, z * 0.79),
                (0.45, 2.95, z * 0.69),
                (0.65, 4.7, z * 0.48),
                (0.82, 5.5, z * 0.32),
                (1, 7.4, z * 0.11),
                (1, 9, 1.55),
                (1, 13, -1.6),
            )
        ]

    prevtop = prevwall = prevsand = prevtide = None
    for d in range(-96, LENGTH + 145, 8):
        top = cap(d)
        wall = coast(d)
        x, y, z = edge(d)
        sandwidth = (
            9 + 38 * math.exp(-(((d - 6550) / 95) ** 2)) + 13 * (1 + math.sin(d / 205))
        )
        foot = wall[-1]
        strand = [
            (foot[0], foot[1] + v, level)
            for v, level in (
                (-4, 2.5),
                (sandwidth * 0.52, 0.94),
                (sandwidth, 0.1),
                (sandwidth + 10, -1.6),
            )
        ]
        offshore = (
            0,
            5,
            12,
            20,
            29,
            40,
            52,
            67,
            84,
            103,
            130,
            165,
            220,
            300,
            430,
            660,
            1050,
            1950,
            5200,
        )
        tide = [(x, y + 14 + off, -0.03) for off in offshore]
        if prevtop is not None:
            for j in range(len(top) - 1):
                if j == 8:
                    continue
                shade = (
                    0x345447,
                    0x485D46,
                    0x6E7B4E,
                    0x677444,
                    0x70834A,
                    0x73834D,
                    0x74804F,
                    0x978969,
                    0x86866B,
                    0x9B8E71,
                    0x728245,
                )[j]
                if 2600 < d < 3980:
                    shade = (0x32493D, 0x274136, 0x4A6945, 0x406040)[j % 4]
                quad(
                    headland,
                    (prevtop[j], top[j], top[j + 1], prevtop[j + 1]),
                    shade,
                    [
                        (q[0] / 16, q[1] / 17)
                        for q in (prevtop[j], top[j], top[j + 1], prevtop[j + 1])
                    ],
                )
            for j in range(len(wall) - 1):
                quad(
                    cliff,
                    (prevwall[j + 1], wall[j + 1], wall[j], prevwall[j]),
                    (
                        0xDEC495,
                        0xD8AB76,
                        0xC99866,
                        0xD0A16A,
                        0xC58C58,
                        0xD0A672,
                        0x9D7758,
                        0x846C57,
                    )[j],
                )
            for j in range(3):
                quad(
                    beach,
                    (prevsand[j], strand[j], strand[j + 1], prevsand[j + 1]),
                    0xE9CC9B,
                )
            for j in range(len(tide) - 1):
                quad(
                    sea,
                    (prevtide[j], tide[j], tide[j + 1], prevtide[j + 1]),
                    0xFFFFFF,
                    [
                        (d - 8, offshore[j]),
                        (d, offshore[j]),
                        (d, offshore[j + 1]),
                        (d - 8, offshore[j + 1]),
                    ],
                )
        prevtop = top
        prevwall = wall
        prevtide = tide
        prevsand = strand

    def viewpoint(d, along, across):
        u, v = pos(d)
        h = heading(d + 8)
        return u + along * math.cos(h) - across * math.sin(h), v + along * math.sin(
            h
        ) + across * math.cos(h)

    # Four differently timed impact fronts share a texture. U = band + spray coordinate.
    def breakers(x, y, radius, seed):
        for j in range(3):
            for i in range(44):
                a = i * math.tau / 44
                b = (i + 1) * math.tau / 44
                if j > 0 and math.sin(a * (5 + j) + seed) < -0.69:
                    continue

                def pt(t, off, j=j):
                    wave = radius * (
                        1.12 + 0.14 * math.sin(3 * t + seed) + 0.06 * math.cos(7 * t)
                    )
                    r = wave + off + 2.55 * j + 0.85 * math.sin(t * 4 + seed)
                    return (
                        x + 1.14 * r * math.cos(t),
                        y + 0.88 * r * math.sin(t),
                        0.47 + 0.09 * j,
                    )

                outer = 1.5 + j * 0.6 + math.cos(a * 8 + seed)
                quad(foam, (pt(a, 0), pt(b, 0), pt(b, outer), pt(a, outer)), 0xF4EEE0)
        for j in range(11):
            # Tie the lead burst to the windward shoulder of the first stack.
            h = 1.9 + math.sin(j * 2.7 + seed) * 0.71
            w = 2.1 * h
            a = heading(5058) + math.pi + j * math.tau / 11
            px = x + math.cos(a) * radius * 1.23
            py = y + math.sin(a) * radius * 0.95
            band = round((1 - math.cos(j * math.tau / 11)) * 1.5)
            for yaw in (a + 1.10, a + 2.35):
                dx = w * math.cos(yaw)
                dy = w * math.sin(yaw)
                quad(
                    spray,
                    (
                        (px - dx, py - dy, 0.44),
                        (px + dx, py + dy, 0.44),
                        (px + dx * 0.90, py + dy * 0.90, h + 0.6),
                        (px - dx * 0.90, py - dy * 0.90, h + 0.6),
                    ),
                    0xEFE8DE,
                    [
                        (band + 0.018, 0),
                        (band + 0.982, 0),
                        (band + 0.982, 1),
                        (band + 0.018, 1),
                    ],
                )

    # Under-cut wet stone, thin projecting shelves, then a deeply jointed crown.
    beds = (
        (-0.06, 1.19, 0x72665C),
        (0.04, 1.11, 0x72665C),
        (0.095, 0.95, 0x735747),
        (0.133, 0.95, 0x876E57),
        (0.145, 1.12, 0xAB7C4F),
        (0.24, 1.09, 0xEDBE7D),
        (0.37, 0.97, 0xEEC483),
        (0.382, 1.01, 0xBB864A),
        (0.43, 1.00, 0xF2D195),
        (0.57, 0.88, 0xECBB7A),
        (0.65, 0.91, 0xDAAE6F),
        (0.715, 0.85, 0xFDE0A6),
        (0.728, 0.91, 0x996A3D),
        (0.805, 0.87, 0xD49855),
        (0.885, 0.79, 0xE9B16D),
        (0.922, 0.81, 0x936344),
        (0.975, 0.74, 0xD7A869),
        (1, 0.63, 0xA29868),
    )

    def stack(batch, x, y, height, radius, seed, aspect=1):
        breakers(x, y, radius, seed)
        last = None
        steps = 38
        for j, (f, scale, tint) in enumerate(beds):
            ring = []
            for i in range(steps):
                a = i * math.tau / steps
                joint = (1 + math.sin(a * 5 + seed)) ** 5 / 32
                rad = (
                    radius
                    * scale
                    * (
                        1
                        + 0.15 * math.sin(3 * a + seed)
                        + 0.08 * math.sin(7 * a - seed)
                        + 0.04 * math.cos(11 * a + 0.21 * j)
                        - 0.15 * joint
                    )
                )
                chip = 0.44 * math.cos(13 * a - seed) + 0.32 * math.sin(
                    3 * a + 0.65 * j
                )
                crown = (
                    (math.cos(2 * a + seed) - 0.34 * joint)
                    * height
                    * 0.07
                    * max(0, math.sin(seed) + 0.32)
                )
                z = (
                    -0.52
                    + height * f
                    + f * (chip + 0.95 * math.sin(3 * a + seed))
                    + f**4 * crown
                )
                ring.append(
                    (
                        x
                        + math.cos(a) * rad * 1.17
                        + f * radius * 0.2 * math.sin(seed),
                        y + math.sin(a) * rad * 0.86 * aspect,
                        z,
                    )
                )
            if last:
                for n in range(steps):
                    m = (n + 1) % steps
                    coords = [
                        (n / steps * radius / 4.2, last[n][2] / 28),
                        ((n + 1) / steps * radius / 4.2, last[m][2] / 28),
                        ((n + 1) / steps * radius / 4.2, ring[m][2] / 28),
                        (n / steps * radius / 4.2, ring[n][2] / 28),
                    ]
                    colour = 0x986E47 if n % 8 == j // 8 and f > 0.3 else tint
                    quad(batch, (last[n], last[m], ring[m], ring[n]), colour, coords)
            last = ring
        for n in range(steps):
            pts = ((x, y, height - 0.32), last[n], last[(n + 1) % steps])
            batch.tri(*pts)
            batch.colours.extend([lin(0x89895C)] * 3)
            batch.uvs.extend([(px / 43, py / 33) for px, py, pz in pts])

    def outcrops(station, rocks):
        for i, (u, v, height, radius, aspect) in enumerate(rocks):
            x, y = viewpoint(station, u, v)
            stack(
                signature if i == 0 and station == 5050 else cliff,
                x,
                y,
                height,
                radius,
                i + 0.8,
                aspect,
            )

    outcrops(
        5050,
        (
            (215, 12, 45, 12, 1),
            (311, 110, 42, 15, 1.18),
            (485, -95, 57, 25, 1.06),
            (613, 80, 40, 15, 0.84),
            (738, -27, 62, 21, 1.14),
            (882, 165, 46, 14, 0.87),
            (151, 82, 26, 8, 0.83),
            (176, 100, 7, 7, 0.91),
            (344, 181, 36, 11, 0.8),
            (318, -118, 39, 44, 1.35),
            (300, -166, 32, 38, 1.59),
        ),
    )
    outcrops(
        1670,
        (
            (263, -131, 34, 38, 1.15),
            (280, -96, 28, 30, 1.36),
            (314, -61, 21, 27, 1.25),
            (305, -33, 7, 9, 1.08),
            (347, -51, 9, 16, 0.86),
        ),
    )
    # Keep a view through the sheltered cove past the two opposing shoulders.
    outcrops(
        6550,
        (
            (211, -49, 33, 41, 1.14),
            (238, -24, 30, 28, 1.07),
            (172, -81, 22, 33, 1.2),
            (190, 112, 33, 39, 1.22),
            (219, 84, 29, 29, 1.32),
            (242, 60, 32, 26, 0.85),
            (147, 121, 28, 28, 1.5),
            (133, 105, 18, 17, 1),
            (330, 48, 25, 22, 0.88),
            (359, -91, 33, 34, 1.37),
        ),
    )

    def strand_point(d, u, v, z):
        return (*viewpoint(d, u, v), z)

    # The Wye runs through a pair of spits. Leave a water channel between them.
    for bank in [-1, 1]:
        prev = None
        for i in range(42):
            t = i / 41
            u = 15 + 190 * t
            channel = 11 + 34 * math.sin(t * 3.2) - 17 * math.sin(t * 5.9)
            spread = 54 + 27 * math.sin(t * math.pi)
            w = 10 + t * t * 12
            v = channel + bank * w
            row = []
            for ratio, z in (
                (-0.065, -0.89),
                (0.05, 1.15),
                (0.19, 2.05),
                (0.62, 3.17),
                (0.84, 2.0),
                (1, -1.0),
            ):
                row.append(
                    strand_point(
                        1670,
                        u - 34 * t * ratio * max(0, bank),
                        v + bank * ratio * spread,
                        z + 0.4 - min(5, 32 * max(0, t - 0.86)) - max(0, 5 - t * 27),
                    )
                )
            if prev:
                for j, tint in enumerate(
                    (0xAC9474, 0xDBC092, 0xF5DBAB, 0xEBC998, 0xB6956C)
                ):
                    patch = prev[j], row[j], row[j + 1], prev[j + 1]
                    quad(cove, patch if bank > 0 else patch[::-1], tint)
            prev = row
    # Loch Ard Beach, rock sheltered dry sand backed by a narrow dark swash line.
    prev = None
    for i in range(57):
        v = -76 + 3 * i
        arc = 154 + 0.006 * (v - 18) ** 2 + 3.3 * math.sin(v / 24)
        row = [
            strand_point(6550, arc + offset, v, z)
            for offset, z in (
                (-128, 1.8),
                (-71, 4.6),
                (-32, 6.4),
                (-12, 3.4),
                (-5, 1.31),
                (1, 0.58),
                (10, -1.8),
            )
        ]
        if prev:
            for j, tint in enumerate(
                (0xDFC495, 0xEBD2A6, 0xF6DCA5, 0xEFC98E, 0xD5B17C, 0x9E866D)
            ):
                quad(cove, (prev[j + 1], row[j + 1], row[j], prev[j]), tint)
        prev = row

    # White water curves along the shore. Break up each train before it reaches land.
    for d, u, v, span in (
        (1670, 228, 54, 127),
        (5050, 169, 40, 100),
        (6550, 184, 22, 75),
        (8240, 169, 72, 132),
    ):
        for burst in range(3):
            prev = None
            for i in range(54):
                t = i / 53
                k = burst * 0.7 + t * 4.3
                start = (
                    u + burst * 11 + 17 * math.sin(k * 0.62) + 6 * math.cos(k * 1.46)
                )
                crest = 0.7 + 0.18 * math.sin(i * 0.84)
                row = [
                    strand_point(d, start + delta, v + span * (t - 0.5), crest)
                    for delta in (-0.8, 1.67 + 0.78 * math.cos(t * 47))
                ]
                if prev and math.sin(i * 0.48 + burst) > 0.05 - 0.74 * math.sin(
                    t * math.pi
                ):
                    quad(foam, (prev[0], row[0], row[1], prev[1]), 0xF9FFF6)
                prev = row

    # London Bridge. Close both eroded end faces, leave the centre hollow.
    x, y = viewpoint(8240, 235, 26)
    h = heading(8240) + math.pi / 2

    def archpoint(u, v, z):
        return (
            x + u * math.cos(h) - v * math.sin(h),
            y + u * math.sin(h) + v * math.cos(h),
            z,
        )

    def section(u, side):
        crown = (
            32
            + 1.57 * math.cos(u / 11)
            + 0.8 * math.sin(u / 4)
            + 0.4 * math.cos(u * 1.44)
            - max(0, abs(u) - 44) * 0.51
        )
        aspect = (u - 2) / 26
        opening = (
            22 * max(0, 1 - aspect**2) ** 0.43 + 0.96 * math.sin(u / 4) - 1
            if abs(aspect) < 1
            else -1.9
        )
        row = []
        for i, (frac, over) in enumerate(
            (
                (0, -1.21),
                (0.057, -1.27),
                (0.11, 0.6),
                (0.22, 0.35),
                (0.27, 1.4),
                (0.48, 0.81),
                (0.68, 0.5),
                (0.7, 1.27),
                (0.81, 1.11),
                (0.98, 0.68),
                (1, -0.6),
            )
        ):
            z = opening + frac * (crown - opening)
            depth = (
                13.5
                + 1.35 * math.cos(u * 0.25)
                + 0.42 * math.sin(u * 0.83 + i * 0.3)
                + over
            )
            row.append(
                archpoint(u + math.sin(u * 0.4 + 0.3 * i) * 0.31, side * depth, z)
            )
        return row

    back = front = None
    for i in range(-28, 29):
        b = i * 1.9
        left, right = section(b, -1), section(b, 1)
        if back is not None:
            for a, b2 in ((back, left), (front, right)):
                for j, tint in enumerate(
                    (
                        0x6A5447,
                        0xAA7E53,
                        0xC89563,
                        0x8C6647,
                        0xECC085,
                        0xFED498,
                        0xB2855C,
                        0xE3A56C,
                        0xDDAD76,
                        0x867153,
                    )
                ):
                    pts = (a[j], b2[j], b2[j + 1], a[j + 1])
                    quad(
                        arch,
                        pts,
                        tint,
                        [
                            (u / 32, p[2] / 27)
                            for u, p in zip((b - 1.9, b, b, b - 1.9), pts)
                        ],
                    )
            quad(arch, (back[-1], left[-1], right[-1], front[-1]), 0x9E9F65)
            quad(arch, (front[0], right[0], left[0], back[0]), 0x74533D)
        if abs(i) == 28:
            for j in range(len(left) - 1):
                quad(arch, (left[j], right[j], right[j + 1], left[j + 1]), 0xCFA57B)
        back, front = left, right
    for u in (-40, 40):
        cx, cy, _ = archpoint(u, 0, 0)
        breakers(cx, cy, 16, u)
    outcrops(
        8240,
        (
            (228, -89, 23, 24, 1.29),
            (209, -120, 26, 28, 1.68),
            (272, 143, 6, 10, 1.14),
            (186, 116, 4, 8, 0.89),
        ),
    )

    for batch in (headland, cliff, sea, beach, signature, arch, foam, spray, cove):
        batch.build(col)
    return None, lambda x, y: r.s[r.tree.find((x, y, 0))[1]]["z"] - 0.2


def spar(art, p, q, r, tint, top=None, sides=6):
    """A tapered pole, branch or brace between two world points."""
    x, y, z = (q[i] - p[i] for i in range(3))
    length = math.sqrt(x * x + y * y + z * z)
    span = math.hypot(x, y)
    ax, ay = (y / span, -x / span) if span > 1e-5 else (1.0, 0.0)
    bx, by, bz = -ay * z / length, ax * z / length, (ay * x - ax * y) / length

    def rim(c, i, radius):
        t = i * math.tau / sides
        a, b = math.cos(t) * radius, math.sin(t) * radius
        return c[0] + ax * a + bx * b, c[1] + ay * a + by * b, c[2] + bz * b

    shade = lin(tint)
    dark = (shade[0] * 0.67, shade[1] * 0.67, shade[2] * 0.67, 1.0)
    tip = top if top is not None else r
    for i in range(sides):
        art.face(
            (rim(p, i, r), rim(p, i + 1, r), rim(q, i + 1, tip), rim(q, i, tip)),
            (dark, dark, shade, shade),
        )


def scenery(k):
    art = Painted(k)
    rng = k.rng
    plants = k.B["cypress"]
    plants.name = "OtwayPlants"
    plants.uvs = []

    def foliage(q, h, tile, w, height):
        for turn in (h + 0.34, h + 1.84):
            x, y, z = q(0, 0, 0)
            dx = math.cos(turn) * w / 2
            dy = math.sin(turn) * w / 2
            plants.quad(
                (x - dx, y - dy, z),
                (x + dx, y + dy, z),
                (x + dx, y + dy, z + height),
                (x - dx, y - dy, z + height),
            )
            sideways = tile / 3 + 0.004
            r = (tile + 1) / 3 - 0.004
            plants.uvs.extend(
                [(sideways, 0.008), (r, 0.008), (r, 0.997), (sideways, 0.997)]
            )

    boards = k.B["paint"]
    boards.name = "CoastSigns"
    boards.uvs = []
    beam = Painted(k, "wood")
    beam.b.name = "MemorialArch"

    def at(d, sideways):
        x, y = pos(d, sideways)
        z = surface(d, sideways)
        h = heading(d)

        def pt(u, v, w):
            return (
                x + u * math.cos(h) - v * math.sin(h),
                y + u * math.sin(h) + v * math.cos(h),
                z + w,
            )

        return pt, h

    def sign(q, offset, width, base, high, tile):
        a = tile / 8
        b = (tile + 1) / 8
        boards.quad(
            q(offset, width / 2, base),
            q(offset, -width / 2, base),
            q(offset, -width / 2, high),
            q(offset, width / 2, high),
        )
        boards.uvs.extend(
            [
                (a + 0.001, 0.002),
                (b - 0.001, 0.002),
                (b - 0.001, 0.998),
                (a + 0.001, 0.998),
            ]
        )

    def plate(d, side, tile, w=1.86, base=1.48, high=2.67):
        q, h = at(d, side)
        for v in (-w * 0.29, w * 0.29) if w > 1.75 else (0,):
            art.box(q(0, v, -0.21), (0.09, 0.09, high + 0.13), h, lin(0x959795))
        art.box(q(-0.045, 0, base), (0.064, w, high - base), h, lin(0x525A57))
        sign(q, -0.093, w, base, high, tile)

    # Eastern View. Battered stone supports carry the paired timbers. The
    # sign hangs below the lintel, clear of the slope on the eastern approach.
    q, h = at(125, 0)
    for side in (-1, 1):
        pier = side * 6.38
        beam.box(q(0, pier, -0.47), (3.21, 2.32, 2.31), h, lin(0x544F46))
        for j in range(6):
            size = 3.51 - 0.083 * j
            depth = 2.63 - 0.069 * j
            count = 4 - j % 2
            for a in range(count):
                for b in range(3):
                    block = lin(
                        rng.choice((0x887968, 0xA28F79, 0xA9977C, 0x746856, 0xBCAB92))
                    )
                    beam.box(
                        q(
                            size * ((a + 0.5) / count - 0.5),
                            pier + depth * ((b + 0.5) / 3 - 0.5),
                            -0.25 + j * 0.352,
                        ),
                        (size / count - 0.022, depth / 3 - 0.022, 0.333),
                        h,
                        block,
                    )
        beam.box(q(0, pier, 1.853), (3.26, 2.49, 0.18), h, lin(0x968571))
        # A bronze dedication plate set into the masonry towards the rider.
        beam.box(q(-1.724, pier, 0.54), (0.052, 1.12, 0.88), h, lin(0x534330))
        for n in range(5):
            beam.box(
                q(-1.761, pier, 0.67 + 0.117 * n),
                (0.033, 0.83 - 0.13 * (n % 3), 0.027),
                h,
                lin(0xC6AE7A),
            )
        for u in (-0.65, 0.65):
            beam.box(q(u, pier, 1.81), (0.59, 0.72, 5.83), h, lin(0x76563D))
            for high in (2.24, 5.36, 6.79, 7.32):
                beam.box(q(u, pier, high), (0.676, 0.79, 0.121), h, lin(0x454641))
                for shift in (-0.211, 0.211):
                    spar(
                        beam,
                        q(u - 0.38, pier + shift, high + 0.056),
                        q(u - 0.323, pier + shift, high + 0.056),
                        0.057,
                        0xC8C4B4,
                    )
            spar(
                beam,
                q(u, pier, 4.79),
                q(u, side * 4.07, 6.97),
                0.283,
                0x78563B,
                sides=4,
            )
            beam.box(q(u, 0, 6.89), (0.65, 15.22, 0.65), h, lin(0x775438))
        beam.box(q(0, pier, 6.52), (2.56, 0.89, 0.44), h, lin(0x69503B))
        for height in (5.36, 6.77):
            beam.box(
                q(-0.65, side * 4.03, height), (0.12, 0.13, 0.52), h, lin(0x4B4B43)
            )
    beam.box(q(-0.64, 0, 5.62), (0.232, 10.1, 1.23), h, lin(0x533D2C))
    sign(q, -0.782, 9.96, 5.66, 6.78, 0)
    for v in (-4.82, 4.82):
        beam.box(q(-0.63, v, 5.62), (0.35, 0.14, 1.89), h, lin(0x4D493F))

    # Cut a gate into each run of guardrail opposite the walking entrance.
    decks = {5050: 16, 6550: 22, 8240: 19}
    gates = [(v + d - 1.13, v + d + 1.13) for v, d in decks.items()]

    def edge(st, across, up):
        return (*pos(st, 5.25 + across), surface(st, 5.25) + up)

    for st in range(440, 8430, 6):
        if 2670 < st < 4110:
            continue
        start, end = st, st + 6
        for a, b in gates:
            if a <= start < b:
                start = b
            if a < end <= b:
                end = a
        runs = [(start, end)]
        for a, b in gates:
            if start < a < b < end:
                runs = [(start, a), (b, end)]
        for d0, d1 in runs:
            if d1 - d0 < 0.04:
                continue
            t, h = at(d0, 5.25)
            art.box(t(0, 0, -0.15), (0.16, 0.16, 1.01), h, lin(0x756657))
            if d1 != st + 6:
                t, h = at(d1, 5.25)
                art.box(t(0, 0, -0.15), (0.16, 0.16, 1.01), h, lin(0x756657))
            for a, b, za, zb in (
                (-0.14, -0.09, 0.70, 0.76),
                (-0.09, -0.15, 0.76, 0.81),
                (-0.15, -0.09, 0.81, 0.88),
                (-0.09, -0.14, 0.88, 0.93),
            ):
                pts = (
                    edge(d0, a, za),
                    edge(d1, a, za),
                    edge(d1, b, zb),
                    edge(d0, b, zb),
                )
                colour = lin(0xD6D9D1 if za < 0.8 else 0x798991)
                art.face(pts, (colour,) * 4)
                art.face(pts[::-1], (colour,) * 4)
        if st % 168 == 104 and not any(-20 < st - view < 137 for view in VIEWS):
            plate(st, -5.8, 1, 1.03)
        if st % 36 == 2 and all(not (a - 5 < st < b + 5) for a, b in gates):
            t, h = at(st, 5.25)
            art.box(t(0, -0.13, 0.84), (0.093, 0.124, 0.39), h, lin(0xDDD8C7))
            art.box(t(-0.049, -0.13, 1.074), (0.018, 0.10, 0.11), h, lin(0xA03F32))

    for d, t in ((338, 2), (4570, 2), (5105, 3), (6585, 7), (8278, 3)):
        plate(d, -6.34, t, 2.85 if t == 7 else 1.86)
    for view in VIEWS:
        for ahead in (33, 53, 71):
            plate(view + ahead, 5.73, 1, 1.12, 1.36, 2.34)
    plate(1689, -6.96, 4, 3.63, 1.49, 2.52)
    plate(2187, -7.43, 6, 3.68, 1.48, 2.56)
    plate(4340, -6.84, 3, 1.94)

    # Settlements climb the slopes in steps. Put the lower walls below the
    # hill, leave the verandah on posts and turn its windows out to sea.
    def cottage(d, sideways, width, depth, storeys, tint, roof, cafe=False):
        q, h = at(d, sideways)
        z = 0.55 if cafe else 1.4
        eaves = z + 3.13 * storeys
        art.box(q(0, 0, -3.8), (width, depth, z + 3.8), h, lin(0x786E5A))
        art.box(q(0, 0, z), (width, depth, 3.13 * storeys), h, lin(tint))
        art.roof(q(0, 0, eaves), width, depth, 1.13, h, lin(roof))
        edge = depth / 2
        for story in range(storeys):
            base = z + 3.13 * story
            art.box(
                q(0, edge + 0.66, base - 0.14),
                (width + 1, 2.39, 0.22),
                h,
                lin(0xB2A28B),
            )
            for n in range(5):
                u = (n - 2) * (width - 0.88) / 5
                art.box(
                    q(u, edge + 0.043, base + 0.5),
                    (width * 0.155, 0.096, 1.93),
                    h,
                    lin(0x405558),
                )
                art.box(
                    q(u, edge + 0.108, base + 0.49),
                    (width * 0.16, 0.159, 0.14),
                    h,
                    lin(0xD0B085),
                )
                for v in (u - 0.51, u + 0.53):
                    art.box(
                        q(-width / 2 - 0.034, (v + 0.18) * depth / width, base + 0.43),
                        (0.09, 0.54, 1.85),
                        h,
                        lin(0x49575A),
                    )
                art.box(
                    q(u, edge + 1.58, base - 1.72 if not story else base),
                    (0.123, 0.137, 4.82 if not story else 3.1),
                    h,
                    lin(0xE5DCBE),
                )
            if not cafe:
                art.box(
                    q(0, edge + 1.58, base + 1.08),
                    (width, 0.113, 0.11),
                    h,
                    lin(0xE1D6BA),
                )
        art.box(
            q(0, edge + 0.89, eaves - 0.16), (width + 1.1, 2.36, 0.22), h, lin(roof)
        )
        if cafe:
            art.box(
                q(-width / 2 - 1.34, 0, z - 0.15), (2.71, depth, 0.26), h, lin(0xAC8A62)
            )
            art.box(
                q(-width / 2 - 1.31, 0, eaves - 0.22),
                (2.75, depth + 0.93, 0.26),
                h,
                lin(roof),
            )
            for v in (-edge + 0.22, 0, edge - 0.22):
                art.box(
                    q(-width / 2 - 2.42, v, -1.4),
                    (0.14, 0.16, eaves + 1.3),
                    h,
                    lin(0xE7D6B5),
                )
            sign(q, -width / 2 - 2.83, depth + 0.65, eaves - 0.86, eaves + 0.73, 5)
            art.box(
                q(-width / 2 - 2.72, 0, eaves - 0.86),
                (0.18, depth + 0.82, 1.59),
                h,
                lin(0x28574A),
            )
            for j in range(13):
                art.box(
                    q(-width / 2 - 2.66, (j - 6) * 0.61, eaves - 1.12),
                    (0.62, 0.604, 0.31),
                    h,
                    lin(0xBA512F if j % 2 else 0xE8DAA8),
                )
            for n, c in enumerate((0xB55339, 0xF2CB70, 0x5A9381)):
                u = (n - 1) * 3.22
                art.tube(
                    q(u, edge + 1.03, z),
                    0.047,
                    0.049,
                    1.85,
                    lin(0x515558),
                    lin(0xAAA499),
                    5,
                )
                art.tube(
                    q(u, edge + 1.03, z + 0.72),
                    0.56,
                    0.56,
                    0.09,
                    lin(0x8E7967),
                    lin(0xAB8B65),
                    8,
                    lin(0xBA9E82),
                )
                art.tube(
                    q(u, edge + 1.03, z + 2.04),
                    1.23,
                    0.21,
                    0.52,
                    lin(c),
                    lin(c),
                    8,
                    lin(c),
                )
            for i in range(6):
                art.box(
                    q(-width / 2 - 2.87 - i * 0.32, 0, z - 0.28 - i * 0.20),
                    (0.43, 2.15, 0.23),
                    h,
                    lin(0xBFAE91),
                )

    cottage(1708, -14.93, 12, 8, 1, 0xE9D7AD, 0x456858, True)
    palette = (
        (0xEFF1DE, 0x45524B),
        (0xC8CEBB, 0x8E5B45),
        (0xAFBFC4, 0x403D35),
        (0xDDBA85, 0x664840),
    )
    for i, (d, side) in enumerate(
        (
            (122, -33),
            (148, -51),
            (183, -27),
            (188, -54),
            (1674, -32),
            (1698, -40),
            (1733, -40),
            (1722, -23),
            (1749, -22),
            (1773, -36),
            (1760, -63),
            (1746, -79),
            (1785, -20),
            (1819, -42),
            (1875, -34),
            (2148, -23),
            (2170, -27),
            (2190, -23),
            (2214, -21),
            (2238, -19),
            (2269, -18),
        )
    ):
        cottage(d, side, rng.uniform(9, 12), 6.43, 1 + i % 2, *palette[i % 4])

    # Otway rain forest. Broad root buttresses meet pale, peeling bark.
    # Only the high forks reach over the road. Smaller tree fern crowns
    # descend in arcs beneath the screen of mountain ash.
    def ash(d, sideways, height, rich):
        q, h = at(d, sideways)
        trunk = height * 0.72
        radius = height * rng.uniform(0.016, 0.033)
        art.tube(
            q(0, 0, -1.2),
            radius,
            radius * 0.48,
            trunk + 1.2,
            lin(0x625443),
            lin(0xCEC1A2),
            8,
        )
        for i in range(5 if rich else 3):
            a = i * 2.4 + 0.3 * d
            dx, dy = math.cos(a), math.sin(a)
            side = 1 if sideways > 0 else -1
            if rich:
                # Keep low flanges and woody roots behind the shoulder.
                reach = min(radius * 3.5, abs(sideways) - 5.1)
                points = (
                    q(
                        dx * radius * 0.67 - dy * 0.22,
                        dy * radius * 0.67 + dx * 0.22,
                        -0.85,
                    ),
                    q(dx * radius * 0.79, dy * radius * 0.79, height * 0.19),
                    q(dx * reach, dy * reach, -0.55),
                    q(
                        dx * radius * 0.67 + dy * 0.22,
                        dy * radius * 0.67 - dx * 0.22,
                        -0.85,
                    ),
                )
                for j in (0, 3):
                    art.face(
                        (points[j], points[1], points[2]),
                        (lin(0x544937), lin(0xABA18A), lin(0x67543B)),
                    )
                # Ribbons of outer bark overlap the smooth trunk.
                spar(
                    art,
                    q(dx * radius * 0.94, dy * radius * 0.94, 0.18),
                    q(dx * radius * 0.62, dy * radius * 0.62, height * 0.43),
                    radius * 0.145,
                    0x827761,
                    top=0.034,
                    sides=3,
                )
            extent = 0.16 * height
            start = q(0, 0, height * (0.43 + 0.05 * (i % 3)))
            u, v = dx * extent, dy * extent - side * height * 0.036
            elbow = q(0.52 * u, 0.52 * v, 0.67 * height)
            tip = q(u, v, height * (0.74 + 0.05 * math.sin(a)))
            spar(art, start, elbow, radius * 0.55, 0xC2B7A1, radius * 0.29, sides=5)
            spar(art, elbow, tip, radius * 0.32, 0xCBC5AE, 0.08, sides=4)
            if rich:
                spar(
                    art,
                    elbow,
                    q(u * 0.26, v * 0.36, 0.81 * height),
                    radius * 0.21,
                    0xBDBAA5,
                    0.07,
                    sides=4,
                )
            # Use the leafy upper third of the existing gum for the fork.
            turn = h + a
            ux, uy = math.cos(turn) * extent, math.sin(turn) * extent
            x, y, z = tip
            lo = z - extent * 0.47
            hi = z + extent * 0.81
            plants.quad(
                (x - ux, y - uy, lo),
                (x + ux, y + uy, lo),
                (x + ux, y + uy, hi),
                (x - ux, y - uy, hi),
            )
            plants.uvs.extend(
                [(0.004, 0.59), (0.328, 0.59), (0.328, 0.997), (0.004, 0.997)]
            )
        # Stop the canopy planes at the first fork so the riding envelope
        # contains neither trunk cards nor their invisible lower corners.
        for turn in (h + 0.29, h + 1.78):
            x, y, z = q(0, 0, 0)
            dx, dy = math.cos(turn) * 0.29 * height, math.sin(turn) * 0.29 * height
            lo = z + height * 0.4
            hi = z + height
            plants.quad(
                (x - dx, y - dy, lo),
                (x + dx, y + dy, lo),
                (x + dx, y + dy, hi),
                (x - dx, y - dy, hi),
            )
            plants.uvs.extend(
                [(0.004, 0.43), (0.328, 0.43), (0.328, 0.997), (0.004, 0.997)]
            )

    def fern(d, sideways, height, rich):
        q, h = at(d, sideways)
        art.tube(
            q(0, 0, -0.55), 0.23, 0.176, height + 0.55, lin(0x493B2C), lin(0x755F42), 6
        )
        if not rich:
            foliage(q, h, 1, height * 1.43, height * 1.69)
            return
        reach = min(abs(sideways) - 5.04, 2.24)
        for j in range(11):
            a = j * 2.4 + d * 0.2
            dx, dy = math.cos(a), math.sin(a)
            length = reach * (1 - 0.1 * (j % 3))
            rise = 0.43 + 0.17 * (j % 4)
            last = None
            for n in range(5):
                t = n / 4
                z = height + rise * math.sin(math.pi * t * 0.9) - t * t * 0.75
                w = 0.068 * math.sin(t * math.pi) + 0.01
                x, y = length * t * dx, length * t * dy
                row = (
                    q(x - dy * w, y + dx * w, z),
                    q(x, y, z + 0.042),
                    q(x + dy * w, y - dx * w, z),
                )
                if last:
                    for face in (0, 1):
                        color = lin(
                            (0x4F8751, 0x67934C, 0x95AD63, 0x3C744B)[(j + face) % 4]
                        )
                        art.face(
                            (last[face], row[face], row[face + 1], last[face + 1]),
                            (color,) * 4,
                        )
                last = row
            # Opposite combs of leaflets bend with each main frond.
            for leaflet in range(1, 8):
                t = leaflet / 8
                z = height + rise * math.sin(math.pi * t * 0.9) - t * t * 0.75
                x, y = length * t * dx, length * t * dy
                for s in (-1, 1):
                    width = 0.27 * math.sin(t * math.pi) * s
                    tip = q(
                        x + 0.14 * dx - dy * width, y + 0.14 * dy + dx * width, z - 0.11
                    )
                    a = q(x - 0.066 * dx, y - 0.066 * dy, z)
                    b = q(x + 0.086 * dx, y + 0.086 * dy, z)
                    art.face((a, b, tip), (lin(0x63834A), lin(0x729454), lin(0x9DAC60)))
                    art.face((tip, b, a), (lin(0x8DAB61), lin(0x557441), lin(0x678541)))

    # Keep foliage out of car parks and the café.
    def planted(d, sideways):
        if sideways > lip(d) - 0.65:
            return False
        if (
            sideways < 0
            and any(58 < d - view < 114 for view in VIEWS[1:])
            and sideways > -19
        ):
            return False
        if 106 < d < 141 and abs(sideways) < 9:
            return False
        return not (1680 < d < 1715 and -22 < sideways < 0)

    for d in range(-45, 8500, 8):
        for side in (-1, 1):
            if 2610 < d < 3990:
                rich = 3012 < d < 3268
                tree = side * rng.uniform(7.5, 13.9)
                ash(d, tree, rng.uniform(21, 37), rich)
                if rich or d % 40 == 3:
                    ash(d + 3, side * rng.uniform(19, 37), rng.uniform(24, 44), False)
                fern(
                    d + 2, side * rng.uniform(6.78, 9.2), rng.uniform(1.65, 3.25), rich
                )
                for j in range(2 if rich else 1):
                    q, h = at(d + 3.26 * j, side * rng.uniform(10, 22))
                    foliage(q, h, 1, 6.2, rng.uniform(3.7, 6.1))
                continue
            sideways = side * rng.uniform(6.4, 34)
            if not planted(d, sideways):
                continue
            q, h = at(d, sideways)
            ht = rng.uniform(0.42, 1.6)
            if (
                rng.random() < 0.19
                or sideways < -11
                and any(
                    abs(d - centre) < 135
                    for centre in (125, 1670, 2180, 5050, 6550, 8240)
                )
            ):
                art.tube(
                    q(0, 0, -0.41),
                    0.16,
                    0.10,
                    ht + 0.34,
                    lin(0x755F46),
                    lin(0x876C52),
                    7,
                )
                foliage(q, h, 2, ht * 2.05, ht * 3.3)
            else:
                for j in range(6):
                    u = 0.13 * math.sin(j * 1.3)
                    v = 0.16 * math.cos(j * 0.91)
                    art.face(
                        (
                            q(u - 0.15, v, -0.11),
                            q(u + 0.12, v + 0.07, -0.11),
                            q(u + 0.29, v + 0.18 * math.sin(j), ht),
                        ),
                        (lin(0x67855D), lin(0x697A4D), lin(0xA9A681)),
                    )
    # Thicken the dune fringe at Eastern View. Leave the highway name readable.
    for d in range(-30, 245, 6):
        for sideways in (rng.uniform(10, 26), rng.uniform(-24, -11)):
            if abs(d - 125) < 8:
                continue
            q, h = at(d, sideways)
            foliage(q, h, 2, rng.uniform(3, 5.8), rng.uniform(4.34, 7.96))

    # Wind-shorn banksias on exposed ridgelines. The leafy part of the
    # botanical sheet wraps over the hummocks without a row of upright trunks.
    def scrub(q, h, height, reach):
        for n in range(4):
            azimuth = h + n * 1.12
            dx = reach * math.cos(azimuth)
            dy = reach * math.sin(azimuth)
            x, y, z = q(0.18 * math.sin(n), 0.13 * math.cos(n), -0.29)
            low, high = z, z + height * (0.84 + 0.12 * (n % 2)) + 0.3
            lower = 0.503 - 0.079 * (n % 3)
            a, b = (0.697, 0.992) if n % 2 else (0.993, 0.686)
            plants.quad(
                (x - dx, y - dy, low),
                (x + dx, y + dy, low),
                (x + 0.93 * dx, y + 0.93 * dy, high),
                (x - 0.90 * dx, y - 0.90 * dy, high),
            )
            plants.uvs.extend([(a, lower), (b, lower), (b, 0.99), (a, 0.99)])
        for n in range(9):
            a = n * 2.4
            dx = 0.65 * reach * math.cos(a)
            dy = 0.65 * reach * math.sin(a)
            tint = lin((0x7B873B, 0x756A36, 0xA59652, 0x5C6C38)[n % 4])
            art.face(
                (q(-0.12, -0.1, -0.11), q(0.14, 0.04, -0.14), q(dx, dy, height * 0.72)),
                (lin(0x523F2E), lin(0x46572B), tint),
            )

    for centre in (80, 1670, 5050, 6550, 8240):
        for offset in range(-81, 119, 3):
            for side in (-1, 1):
                d = centre + offset
                border = side * rng.uniform(6.43, 11.1)
                if not planted(d, border) or side > 0 and centre != 80:
                    continue
                for n in range(3):
                    l1 = border + n * side * 0.87
                    q, h = at(d + n + 0.7 * math.sin(d), l1)
                    height = rng.uniform(0.65, 1.91)
                    scrub(q, h, height, min(abs(l1) - 5.16, height * 1.28))
        # Taller heath where the road disappears round the point.
        for offset in range(-46, 166, 7):
            d = centre + offset
            if centre == 1670 and -11 <= offset <= 65:
                continue
            for n in range(2):
                l1 = -rng.uniform(16.7, 34)
                if planted(d, l1):
                    q, h = at(d + n, l1)
                    scrub(q, h, rng.uniform(1.94, 4.2), 3.66)
    for d in range(-20, LENGTH + 55, 3):
        if 2590 < d < 4025:
            continue
        for side in (-1, 1):
            off = side * rng.uniform(4.9, 16)
            if not planted(d, off):
                continue
            q, h = at(d, off)
            a = rng.uniform(0.28, 0.70)
            for j in range(5):
                v = j * 1.63
                base = (rng.uniform(-0.16, 0.16), rng.uniform(-0.14, 0.14))
                col = lin(rng.choice((0x8F8B58, 0x9C9B70, 0x698754)))
                art.face(
                    (
                        q(base[0] - 0.05, base[1], -0.12),
                        q(base[0] + 0.06, base[1], -0.12),
                        q(base[0] + 0.27 * math.cos(v), base[1] + 0.2 * math.sin(v), a),
                    ),
                    (col,) * 3,
                )

    def solid(transform, u, v, z, length, width, height, tint):
        """Follow the grade under a kerb, wheel or board."""
        pts = [
            transform(u + a * length / 2, v + b * width / 2, z + rise)
            for rise in (0, height)
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))
        ]
        shade = lin(tint)
        dark = (shade[0] * 0.61, shade[1] * 0.61, shade[2] * 0.61, 1.0)
        for i in range(4):
            j = (i + 1) % 4
            art.face(
                (pts[i], pts[j], pts[j + 4], pts[i + 4]), (dark, dark, shade, shade)
            )
        art.face(pts[4:], (shade,) * 4)

    def parking(view):
        def lot(u, v, z):
            d = view + u
            return (*pos(d, v), elevation(d) - 0.133 + z)

        for i in range(67, 105, 2):
            solid(lot, i + 1, -10.41, -0.21, 2, 10.42, 0.21, 0x716F66)
            solid(lot, i + 1, -15.54, 0, 2, 0.26, 0.21, 0xC3BEB1)
        for j in range(5):
            solid(lot, 74 + j * 6, -12.4, 0.012, 0.11, 4, 0.02, 0xE3DCC6)
        for n, tint in enumerate((0xA84A3A, 0x738890, 0xE2E0CE)):
            mid = 77 + n * 6

            # Rigid vehicles follow the tangent through their own bay.
            center, _ = at(view + mid, -12.4)
            slope = (elevation(view + mid + 1) - elevation(view + mid)) / (
                1 + 12.4 * (heading(view + mid + 1) - heading(view + mid))
            )

            def pt(u, v, z, q=center, grade=slope):
                return q(
                    u,
                    v,
                    0.087 + z + u * grade,
                )

            solid(pt, 0, 0, 0.28, 4.27, 1.86, 0.66, tint)
            solid(pt, 0, 0, 0.18, 3.96, 1.75, 0.19, 0x303438)
            cabin = 0.55 + (n % 2) * 0.12
            # Sloping glass and roof posts.
            base = [
                pt(a, b, 0.94)
                for a, b in ((-1.53, -0.88), (1.44, -0.88), (1.44, 0.88), (-1.53, 0.88))
            ]
            top = [
                pt(a, b, 0.94 + cabin)
                for a, b in ((-1.21, -0.73), (0.88, -0.73), (0.88, 0.73), (-1.21, 0.73))
            ]
            for i in range(4):
                j = (i + 1) % 4
                art.face(
                    (base[i], base[j], top[j], top[i]),
                    (lin(0x24313A),) * 2 + (lin(0x78949C),) * 2,
                )
                spar(art, base[i], top[i], 0.077, tint, sides=4)
            solid(pt, -0.16, 0, 0.91 + cabin, 2.18, 1.58, 0.092, tint)
            for side in (-1, 1):
                spar(
                    art,
                    pt(-0.38, side * 0.882, 0.93),
                    pt(-0.38, side * 0.735, 0.94 + cabin),
                    0.062,
                    0x2D3535,
                )
                solid(pt, 1.11, side * 0.95, 0.94, 0.21, 0.25, 0.138, tint)
                solid(pt, -2.14, side * 0.63, 0.658, 0.079, 0.37, 0.18, 0xA3271C)
                solid(pt, 2.14, side * 0.63, 0.658, 0.079, 0.37, 0.18, 0xE7E1B5)
                for axle in (-1.36, 1.28):
                    for radius, v, color in (
                        (0.34, 0.973, 0x1E2223),
                        (0.186, 0.985, 0xA8AFAD),
                    ):

                        def rim(i, v, axle=axle, radius=radius, side=side):
                            a = i * math.tau / 12
                            return pt(
                                axle + radius * math.cos(a),
                                side * v,
                                0.34 + radius * math.sin(a),
                            )

                        for i in range(12):
                            art.face(
                                (rim(i, v), rim(i + 1, v), pt(axle, side * v, 0.34)),
                                (lin(color),) * 3,
                            )
                            if radius > 0.3:
                                art.face(
                                    (
                                        rim(i, v),
                                        rim(i + 1, v),
                                        rim(i + 1, 0.74),
                                        rim(i, 0.74),
                                    ),
                                    (lin(0x222526),) * 4,
                                )
            solid(pt, -2.156, 0, 0.51, 0.037, 0.58, 0.152, 0xE8E3D4)

    def lookout(view, offset):
        station = view + offset

        def board(u, v, z):
            d = station + u
            return (*pos(d, v), elevation(d) - 0.136 + z)

        for j in range(37):
            solid(
                board,
                -4.32 + j * 0.24,
                6.94,
                -0.158,
                0.236,
                2.76,
                0.158,
                0xBDA384 if j % 3 else 0xAA9175,
            )
        for i in range(9):
            solid(board, (i - 4) * 0.24, 5.23, -0.16, 0.236, 0.78, 0.16, 0xC1A47F)
        for j in range(7):
            u = (j - 3) * 1.44
            # Land the diagonal braces below the break in the cliff.
            spar(
                art,
                board(u, 5.49, -2.56),
                board(u, 8.06, -0.29),
                0.14,
                0x62493A,
                sides=4,
            )
            solid(board, u, 6.89, -0.38, 0.23, 2.72, 0.23, 0x775B3F)
            for v in (5.68, 8.19):
                if v < 6 and j == 3:
                    continue
                solid(board, u, v, -0.62, 0.145, 0.145, 1.72, 0x80634A)
        for rise in (0.45, 0.75, 1.08):
            radius = 0.062 if rise > 1 else 0.021
            for u in (-4.32, 4.32):
                spar(art, board(u, 5.69, rise), board(u, 8.21, rise), radius, 0x7C654E)
            for u in (-3.6, -2.16, -0.72, 0.72, 2.16, 3.6):
                for v in (8.19, 5.68):
                    if abs(u) < 1 and v < 6:
                        continue
                    spar(
                        art,
                        board(u - 0.72, v, rise),
                        board(u + 0.72, v, rise),
                        radius,
                        0x806B53,
                    )
        # A pair at the rail and a visitor lifting a compact camera.
        for i, (u, v) in enumerate(((-2.31, 7.71), (-1.28, 7.66), (2.33, 7.76))):
            skin = (0xBC855F, 0x8C6042, 0xCB997A)[i]
            shirt = (0xB15339, 0x4D7C79, 0xE2B354)[i]
            size = (1.0, 0.92, 1.06)[i]

            def body(a, b, z, u=u, v=v, size=size):
                return board(u + a * size, v + b * size, z * size)

            for side in (-1, 1):
                foot = side * 0.143
                solid(
                    board, u + foot * size, v + 0.043, 0, 0.124, 0.244, 0.09, 0x313439
                )
                spar(
                    art,
                    body(foot, 0, 0.066),
                    body(side * 0.11, -0.031, 0.85),
                    0.063,
                    0x3D4854,
                    0.109,
                )
                shoulder = body(side * 0.211, 0.006, 1.388)
                elbow = body(side * 0.263, 0.158, 1.24 if i == 2 else 1.12)
                wrist = (
                    body(side * 0.093, 0.336, 1.58)
                    if i == 2
                    else body(side * 0.211, (8.19 - v) / size, 1.085 / size)
                )
                spar(art, shoulder, elbow, 0.094, shirt, 0.068)
                spar(art, elbow, wrist, 0.067, skin, 0.049)
                art.tube(wrist, 0.055, 0.053, 0.084, lin(skin), lin(skin), 5, lin(skin))
            spar(
                art,
                body(0, -0.03, 0.82),
                body(0, 0.033, 1.407),
                0.18,
                shirt,
                0.234,
                sides=9,
            )
            spar(art, body(0, 0, 1.37), body(0, 0.04, 1.55), 0.098, skin)
            art.tube(
                body(0, 0.047, 1.46), 0.10, 0.148, 0.24 * size, lin(skin), lin(skin), 9
            )
            hat = (0xBD9856, 0x5B3824, 0x54463C)[i]
            if i == 0:
                art.tube(
                    body(0, 0.049, 1.664),
                    0.236,
                    0.222,
                    0.035,
                    lin(hat),
                    lin(hat),
                    10,
                    lin(hat),
                )
            art.tube(
                body(0, 0.029, 1.65),
                0.159,
                0.119,
                0.121 * size,
                lin(hat),
                lin(hat),
                9,
                lin(hat),
            )
            if i == 2:
                solid(board, u, v + 0.36, 1.62, 0.24, 0.14, 0.145, 0x212526)

    for view, offset in decks.items():
        parking(view)
        lookout(view, offset)
    return {"efforts": 0}


THEME = {
    "lay": lay,
    "land_builder": land,
    "road_builder": road,
    "land": {"mid": 0x788467},
    "terrain": {"sea": True},
    "haze": 0xBFC8CA,
    "sky": [0x6992B0, 0x9FC7D7, 0xD1D6CA, 0xB7C8DB, 0x789AB7],
    "light": [0xFFF0C9, 1.52],
    "fill": [0xCEDFE6, 0x948D75],
    "sun_altitude": 0.25,
    "sun_azimuth": 2.9,
    "palette": {"asphalt": 0x535453, "yellow": 0xE1B343, "paint": 0xEBE8D7},
}
