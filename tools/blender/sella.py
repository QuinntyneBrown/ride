"""The northwestern SS242 approach to Passo Sella and the Città dei Sassi."""

import math
from itertools import pairwise

from arenberg import beam, words
from gardena import strip
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin, smooth

PROFILE = (
    (0, 1625),
    (510, 1646),
    (1180, 1694),
    (1840, 1742),
    (2460, 1776),
    (3180, 1821),
    (3920, 1868),
    (4920, 1920),
    (5680, 1957),
    (6420, 2017),
    (7290, 2064),
    (8120, 2113),
    (8970, 2148),
    (9740, 2180),
    (10620, 2209),
    (11170, 2230),
    (11637.5, 2244),
)
BENDS = (
    (870, 1.09, 75),
    (1510, -1.27, 62),
    (2503, 2.72, 31),
    (3130, -2.64, 35),
    (3890, 2.69, 38),
    (4530, -2.63, 37),
    (5580, 2.65, 38),
    (6360, -2.60, 36),
    (7650, 2.67, 43),
    (8320, -2.63, 39),
    (9500, 0.78, 68),
    (10090, -1.12, 64),
    (10870, 0.83, 75),
)


def elevation(d):
    for (a, z), (b, w) in pairwise(PROFILE):
        if d <= b:
            return z + (w - z) * max(0, (d - a) / (b - a))
    return PROFILE[-1][1]


def bearing(d):
    return (
        0.22
        + 0.08 * math.sin(d / 288)
        + sum(change * (1 + math.tanh((d - station) / width)) * 0.5 for station, change, width in BENDS)
    )


def route(course, theme, bc):
    st = bc.stages(course["plan"])
    length = st[-1]["to"]
    rows = []
    x = y = 0
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        h = bearing(d)
        z = elevation(d)
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": z,
                "h": h,
                "k": bearing(d + 0.5) - bearing(d - 0.5),
                "g": 100 * (elevation(d + bc.STEP) - z) / bc.STEP,
            }
        )
        mid = bearing(d + bc.STEP / 2)
        x += bc.STEP * math.cos(mid)
        y += bc.STEP * math.sin(mid)
    return rows, st, length, sum((s["to"] - s["from"]) * s["level"] for s in st) / length, 1


def cycle_stencil(art, r, d):
    # A wheel pair, frame and direction arrow on the uphill side only.
    ink = lin(0xF6F4E6)

    def p(x, y):
        return r.pos(d + x, -2.95 + y, 0.133)

    def line(a, b, t=0.053):
        dx, dy = b[0] - a[0], b[1] - a[1]
        m = t / (2 * math.hypot(dx, dy))
        dx, dy = -dy * m, dx * m
        art.face(
            (p(a[0] + dx, a[1] + dy), p(a[0] - dx, a[1] - dy), p(b[0] - dx, b[1] - dy), p(b[0] + dx, b[1] + dy)),
            (ink,) * 4,
        )

    def rim(x, i):
        return x + 0.307 * math.cos(i * math.pi / 6), -0.212 + 0.236 * math.sin(i * math.pi / 6)

    for x in (-0.53, 0.53):
        for i in range(12):
            line(rim(x, i), rim(x, i + 1))
    for a, b in (
        ((-0.53, -0.21), (-0.24, 0.192)),
        ((-0.53, -0.21), (-0.03, -0.21)),
        ((-0.03, -0.21), (0.35, 0.22)),
        ((0.35, 0.22), (-0.24, 0.192)),
        ((-0.03, -0.21), (-0.27, 0.32)),
        ((-0.401, 0.32), (-0.162, 0.32)),
        ((0.53, -0.21), (0.316, 0.38)),
        ((0.316, 0.38), (0.477, 0.38)),
    ):
        line(a, b)
    line((1.1, 0), (2.12, 0), 0.145)
    for side in (-1, 1):
        line((1.718, 0.299 * side), (2.14, 0), 0.158)


def road(r, st, length, col, bc):
    tar = bc.Builder("SS242 Bitumen", "gardena-tarmac")
    paint = bc.Builder("Italian edge and cycle lines", "terrain")
    tar.colours = []
    paint.colours = []
    for i, p in enumerate(r.s[:-1]):
        for a, b, h, z in ((-3.85, 0, 0.06, 0.11), (0, 3.85, 0.11, 0.06)):
            strip(tar, r, i, a, b, h, h, z, z, 0x626366)
        # A narrow strip of pale shoulder fills the drop to the verges.
        strip(paint, r, i, -4.35, -3.85, -0.155, -0.155, 0.059, 0.059, 0xB7AD94)
        strip(paint, r, i, 3.85, 4.35, 0.059, 0.059, -0.155, -0.155, 0xB7AD94)
        for left in (-3.74, 3.6):
            if 11595 < p["d"] < 11655 and i % 2 == 0:
                continue
            strip(paint, r, i, left, left + 0.14, 0.091, 0.091, 0.091, 0.091, 0xFAF7EC)
        if cycle_lane(p["d"]):
            strip(paint, r, i, -2.31, -2.17, 0.112, 0.112, 0.112, 0.112, 0xEDAA2F)
            strip(paint, r, i, -2.1, -1.99, 0.115, 0.115, 0.115, 0.115, 0xF8F5E9)
        if i % 8 == 2:
            # Long, broken dark tar repairs should not read like a centre line.
            u = 0.69 * math.sin(p["d"] * 0.002)
            strip(paint, r, i, u - 0.016, u + 0.025, 0.116, 0.116, 0.116, 0.116, 0x4D4F4E)
    tar.build(col)
    paint.build(col)


def cycle_lane(d):
    return any(a <= d < b for a, b in ((-40, 736), (1000, 1376), (4656, 4880), (6816, 7536), (8504, 9304)))


def land(r, col, theme, bc):
    a = bc.Builder("Sella alpine meadow", "gardena-pasture")
    a.colours = []
    b = bc.Builder("Sella stone scree", "gardena-scree")
    b.colours = []

    def floor(x, y):
        _, idx, dist = r.tree.find((x, y, 0))
        p = r.s[idx]
        v = (y - p["y"]) * math.cos(p["h"]) - (x - p["x"]) * math.sin(p["h"])
        e = max(0, dist - 4.1)
        if 85 < p["d"] < 123 and 0 < v < 16 or 11579 < p["d"] and abs(v) < 33:
            return p["z"] - 0.448
        # Above the boulder field the surface rises towards the upper
        # station. Keep the approach to the lower station nearly level.
        if 9749 < p["d"] < 9788 and -32 < v < 0:
            return p["z"] - 0.576
        if 4898 < p["d"] < 4978 and dist < 18:
            return p["z"] - 0.15
        return (
            p["z"]
            - 0.15
            + (smooth(8, 68, e) * 24 * (1 - smooth(34, 220, abs(p["d"] - 9872))) if v > 0 else 0)
            + min(e, 230)
            * (0.14 * math.cos(p["h"] - 0.18) * (1 if v > 0 else -1) + 0.075 * math.sin(x / 187 + y / 123))
            + smooth(15, 105, e) * 4.8 * math.sin(x / 55 + y / 82)
        )

    # A single grid samples the nearest road arm. A tighter ribbon fits the cut at each bend.
    offset = (-410, -200, -105, -55, -29, -15, -7, -3.85, 3.85, 7, 15, 29, 55, 105, 200, 410)
    prev = None
    for i in range(0, len(r.s), 2):
        d = r.s[i]["d"]
        row = []
        limits = {}
        for side in (-1, 1):
            limits[side] = 410
            for rad in (8, 15, 28, 45, 65, 90, 129, 168, 215, 286, 345, 410):
                x, y, _ = r.at(i, side * rad)
                _, other, dist = r.tree.find((x, y, 0))
                if abs(r.s[other]["d"] - d) > 75 and dist < rad - 2:
                    limits[side] = rad * 0.83
                    break
        for v in offset:
            s = 1 if v > 0 else -1
            v = s * min(abs(v), limits[s])
            x, y, _ = r.at(i, v)
            row.append((x, y, floor(x, y)))
        if prev:
            for j in range(len(row) - 1):
                pts = (prev[j], row[j], row[j + 1], prev[j + 1])
                talus = (
                    9240 < d < 10500
                    and abs(offset[j]) > 27
                    and (abs(offset[j]) > 68 or math.sin(d / 49 + offset[j] * 0.12) > 0.51)
                )
                mesh = b if talus else a
                mesh.quad(*pts)
                for x, y, z in pts:
                    sun = (
                        0.5
                        + 0.19 * math.sin(x / 8.9 - y / 17)
                        + 0.25 * math.cos(0.036 * x + 0.061 * y)
                        + 0.08 * math.cos(x * 0.47 - y * 0.32)
                    )
                    c = (0x5C753A, 0x7B9345, 0x9BAE56, 0xAEBC65, 0xBFC573)[max(0, min(4, int(sun * 5)))]
                    if d < 4210 and abs(offset[j]) > 13:
                        c = 0x5A743C
                    mesh.colours.append(lin(0xC6BEAC if talus else c))
        prev = row
    # Continuous foothills fill the valleys beyond the detailed roadside ribbon.
    hills = bc.Builder("Dolomite foothills", "peaks")
    hills.colours = []
    xmin = int(min(p["x"] for p in r.s)) - 3100
    xmax = int(max(p["x"] for p in r.s)) + 3100
    ymin = int(min(p["y"] for p in r.s)) - 3100
    ymax = int(max(p["y"] for p in r.s)) + 3100
    last = None
    for x in range(xmin, xmax, 67):
        row = []
        for y in range(ymin, ymax, 67):
            _, _, d = r.tree.find((x, y, 0))
            roll = (
                119 * math.sin(x / 453 + y / 719)
                + 84 * math.sin(x / 238 - y / 359)
                + 29 * math.cos(y / 149 + x / 187)
            )
            z = floor(x, y) - 26 + smooth(180, 950, d) * roll
            mix = 0.5 + 0.5 * math.sin(x / 117 + y / 85)
            c = lin(0x788871 if mix > 0.42 else 0x5E7456)
            row.append(((x, y, z), c))
        if last:
            for j in range(len(row) - 1):
                vs = (last[j], row[j], row[j + 1], last[j + 1])
                hills.quad(*(pt for pt, c in vs))
                hills.colours.extend(c for pt, c in vs)
        last = row
    hills.build(col)
    a.build(col)
    b.build(col)
    return None, floor


def tile(mesh, pts, i=0, cols=1, rows=1):
    u = i % cols / cols
    v = 1 - (i // cols + 1) / rows
    picture(
        mesh,
        pts,
        (
            (u + 0.002, v + 0.002),
            (u + 1 / cols - 0.002, v + 0.002),
            (u + 1 / cols - 0.002, v + 1 / rows - 0.002),
            (u + 0.002, v + 1 / rows - 0.002),
        ),
    )


# Local roadside coordinates are metres forward, left and up. The track
# axis stays fixed even where a trail branches off or a bus is waiting.
def plate(art, at, h, caption, bottom, width, height, bg, fg=0xFFF9EE):
    art.box(at(0, 0, bottom), (0.092, width, height), h, lin(bg), 1)
    words(
        art,
        caption,
        at(-0.137, 0, bottom + height * 0.174),
        (math.sin(h), -math.cos(h), 0),
        (0, 0, 1),
        height * 0.91,
        width * 0.9,
        fg,
    )


def badge(art, at, h, x, y, z, r, c, sides=12, phase=0):
    pts = [
        at(x, y + r * math.cos(phase + i * math.tau / sides), z + r * math.sin(phase + i * math.tau / sides))
        for i in range(sides)
    ]
    for i, p in enumerate(pts):
        art.face((p, pts[i - 1], at(x, y, z)), (lin(c),) * 3)


def road_markers(k, art, signs):
    steel = lin(0x919997)
    for d in (
        89,
        173,
        294,
        435,
        608,
        1029,
        1197,
        4669,
        4795,
        6866,
        6990,
        7140,
        7298,
        7442,
        8540,
        8700,
        8880,
        9040,
        9236,
    ):
        cycle_stencil(art, k.road, d)
    for d in (94, 1117, 4800, 7270, 8875):
        at, h = site(k, d, -4.8)
        art.box(at(0.148, 0, -0.44), (0.102, 0.108, 3.132), h, steel)
        plate(art, at, h, "SS 242", 1.491, 1.052, 0.416, 0x1255A1)
        for x, r, c in [(-0.034, 0.721, 0x3D4145), (-0.124, 0.685, 0xF8F5DF), (-0.204, 0.49, 0xF8CF40)]:
            badge(art, at, h, x, 0, 2.695, r, c, 4)
    for d in (254, 3964, 6116, 8030):
        at, h = site(k, d, -6.2)
        for y in (-1.45, 1.45):
            art.box(at(0.155, y, -1), (0.11, 0.14, 4.64), h, steel)
        plate(art, at, h, "SELLA", 2.687, 3.52, 1.017, 0x124C97)
        plate(art, at, h, "aperto   offen", 2.028, 3.52, 0.625, 0x1F7354)
    for d in range(27, 11639, 39):
        for side in (-1, 1):
            if 92 < d < 145 or 4920 < d < 4965 or 9745 < d < 9846 or d > 11553:
                continue
            at, h = site(k, d, side * 4.57)
            art.box(at(0, 0, -0.346), (0.14, 0.184, 1.183), h, lin(0xEEEADF))
            art.box(at(0, 0, 0.83), (0.152, 0.192, 0.286), h, lin(0x232620))
            art.box(at(-0.118, 0, 0.89), (0.017, 0.109, 0.164), h, lin(0xDF4B28 if side < 0 else 0xF4EFE4))
            if d > 7600 and side < 0 and d % 2 == 1:
                for n in range(6):
                    art.box(
                        at(0.48, -0.254, n * 0.52 - 0.18),
                        (0.061, 0.061, 0.527),
                        h,
                        lin(0xEDB431 if n % 2 else 0x252629),
                    )
    # Number the eight tight bends consecutively. The wider approach
    # curves still get rails, without recycling the printed numbers.
    number = 0
    for d, change, _ in BENDS:
        side = -1 if change > 0 else 1
        if abs(change) > 2.5:
            number += 1
            at, h = site(k, d - 33, -4.92)
            art.box(at(0.146, 0, -0.47), (0.119, 0.14, 2.825), h, steel)
            if number <= 7:
                art.box(at(0, 0, 1.425), (0.114, 1.52, 1.076), h, lin(0x3F4443))
                tile(
                    signs,
                    [at(-0.144, v, z) for v, z in ((0.72, 1.464), (-0.72, 1.464), (-0.72, 2.461), (0.72, 2.461))],
                    number,
                    2,
                    4,
                )
            else:
                plate(art, at, h, "TORNANTE", 2.034, 1.45, 0.431, 0xF6F1E2, 0x282A27)
                plate(art, at, h, str(number), 1.446, 1.45, 0.59, 0xF6F1E2, 0x282A27)
            for shift in (-12, 0, 12):
                post, yaw = site(k, d + shift, side * 5.31)
                art.box(post(0, 0, -0.78), (0.096, 0.096, 2.611), yaw, steel)
                # Chevrons face the apex rather than the tangent at the post.
                ang = yaw + side * 0.89
                co, si = math.cos(ang), math.sin(ang)
                x, y, z = post(0, 0)
                art.box((x, y, z + 1.117), (0.069, 1.24, 1.24), ang, lin(0x191E20))

                def corner(t, u, x=x, y=y, z=z, co=co, si=si):
                    return (x - 0.173 * co - t * si, y - 0.173 * si + t * co, z + 1.733 + u)

                for s in (-1, 1):
                    pts = [
                        corner(side * t, s * u)
                        for t, u in ((-0.57, 0), (0.04, 0.615), (0.553, 0.615), (-0.064, 0))
                    ]
                    art.face(pts if side == s else pts[::-1], (lin(0xFFFCF5),) * 4)
        for t in range(-54, 51, 3):
            a, b = d + t, d + t + 3
            q, hh = site(k, a, side * 4.71)
            art.box(q(0, 0, -0.32), (0.119, 0.141, 1.068), hh, steel)
            if t % 9 == 0:
                art.box(q(0, 0, 0.766), (0.108, 0.104, 0.161), hh, lin(0xE96636))
            # Upper and lower beads catch the light on pressed steel.
            for z, v, tint in ((0.515, 4.657, 0x616E78), (0.669, 4.701, 0xB3BFC1)):
                points = [k.road.pos(d0, side * v, z + u) for d0, u in ((a, 0), (b, 0), (b, 0.154), (a, 0.154))]
                art.face(points if side > 0 else points[::-1], (lin(tint),) * 4)
                beam(art, points[2], points[3], 0.043, lin(0xCCD3D0))


def coach(k, art):
    # The 471 to the pass is off the road, behind its blue and white stop.
    at, h = site(k, 105, 8.66)

    def box(x, y, z, a, b, c, col):
        art.box(at(x, y, z), (a, b, c), h, lin(col))

    box(0, 0, -0.71, 22, 8.629, 0.678, 0xAAA591)
    box(0, 0, 0.232, 11.42, 2.45, 1.293, 0xA5AEB2)
    box(0, 0, 1.51, 11.42, 2.47, 1.42, 0x203445)
    box(0, 0, 2.91, 11.53, 2.56, 0.155, 0xB0D834)
    box(1.5, 0, 3.06, 4.22, 1.83, 0.258, 0xD7DCE0)
    box(-5.803, 0, 0.31, 0.14, 2.486, 1.215, 0xAECF2B)
    box(-5.83, 0, 2.438, 0.135, 2.462, 0.48, 0x19202A)
    words(
        art, "471  SELLA", at(-5.981, 0, 2.539), (math.sin(h), -math.cos(h), 0), (0, 0, 1), 0.395, 2.17, 0xFFD985
    )
    box(-5.954, 0, 0.599, 0.092, 1.41, 0.157, 0x292D30)
    for s in (-1, 1):
        for x in (-3.39, 3.47):
            y = s * 1.289

            def wheel(j, r, depth, x=x, y=y, s=s):
                a = j * math.pi / 6
                return at(x + r * math.cos(a), y + s * depth, 0.494 + r * math.sin(a))

            for i in range(12):
                for depth, r, c in [(0.057, 0.539, 0x1B2125), (0.14, 0.342, 0xB4C1C8), (0.218, 0.21, 0x52575B)]:
                    art.face(
                        (wheel(i, r, depth), wheel(i - 1, r, depth), at(x, y + s * depth, 0.494))[::s],
                        (lin(c),) * 3,
                    )
                art.face(
                    (
                        wheel(i, 0.539, -0.19),
                        wheel(i - 1, 0.539, -0.19),
                        wheel(i - 1, 0.539, 0.057),
                        wheel(i, 0.539, 0.057),
                    )[::s],
                    (lin(0x252626),) * 4,
                )
        for i in range(7):
            box(-4.92 + 1.596 * i, s * 1.294, 1.477, 1.5, 0.032, 1.29, 0x3B5265 if i % 2 else 0x304A63)
        for x in (-5.012, 1.173):
            box(x, s * 1.343, 0.34, 1.065, 0.033, 2.463, 0x19252E)
        box(-5.922, s * 0.911, 0.79, 0.084, 0.379, 0.234, 0xFFF4CA)
        box(-5.388, s * 1.334, 0.398, 0.893, 0.085, 0.953, 0xA1B739)
        box(-5.76, s * 1.471, 2.464, 0.118, 0.506, 0.069, 0x303642)
        box(-5.76, s * 1.712, 2.063, 0.165, 0.157, 0.475, 0x191A1D)
    at, h = site(k, 96, 5.093)
    box(0.133, 0, -0.35, 0.086, 0.087, 3.331, 0x8C9597)
    plate(art, at, h, "471", 1.967, 0.831, 0.458, 0x155398)
    box(0, 0, 2.411, 0.093, 0.831, 0.681, 0x155398)
    box(-0.104, 0, 2.484, 0.018, 0.676, 0.529, 0xF3F3EF)
    box(-0.159, 0, 2.662, 0.021, 0.524, 0.232, 0x151C22)
    for i in range(5):
        box(-0.217, (i - 2) * 0.1, 2.758, 0.019, 0.081, 0.108, 0xFBF6EE)
    for s in (-1, 1):
        badge(art, at, h, -0.177, s * 0.157, 2.642, 0.065, 0x101216)


def gable(art, origin, half_length, half_width, rise, colour):
    for side in (-1, 1):
        y = half_width * side
        roof = (
            origin(-half_length, y),
            origin(half_length, y),
            origin(half_length, 0, rise),
            origin(-half_length, 0, rise),
        )
        art.face(roof[::-side], (lin(colour),) * 4)
        x = half_length * side
        end = (origin(x, -half_width), origin(x, half_width), origin(x, 0, rise))
        art.face(end[::side], (lin(colour),) * 3)


def farm(k, art, huts, d, left, w, depth, height, lean=False):
    at, h = site(k, d, left)
    x, y, z = at(0, 0)
    base = k.height_at(x, y) - z

    def point(u, v, a):
        return at(u, v, base + a)

    def box(u, v, a, sx, sy, sz, col=0x6D472F):
        art.box(point(u, v, a), (sx, sy, sz), h, lin(col))

    # Projecting, ballasted roof with a separate lean-to, weathered log
    # ends and a recessed door on the gable facing the cyclist.
    box(0, 0, -1.48, w, depth, 2.18, 0x99917D)
    box(0, 0, 0.7, w, depth, height - 0.7)
    gable(art, lambda a, b, c=0: point(a, b, height + c), w / 2 + 0.86, depth / 2 + 0.815, 1.72, 0x4D4239)
    for u in (-w / 2 - 0.021, w / 2 + 0.021):
        tile(
            huts,
            [
                point(u, v, a)
                for v, a in ((depth / 2, 0.21), (-depth / 2, 0.21), (-depth / 2, height), (depth / 2, height))
            ],
            0,
            3,
            1,
        )
    for side in (-1, 1):
        v = side * depth * 0.5
        tile(
            huts,
            [
                point(u, v + side * 0.035, a)
                for u, a in ((-w / 2, 0.21), (w / 2, 0.21), (w / 2, height), (-w / 2, height))
            ],
            2,
            3,
            1,
        )
        for i in range(2):
            a = height + 0.07 + 0.64 * i
            y = side * (depth * 0.5 + 0.83) * (1 - 0.36 * i)
            box(0, y, a, w + 1.47, 0.12, 0.135, 0x514136)
            for j in range(4):
                box((j - 1.5) * w * 0.23, y, a + 0.12, 0.413, 0.34, 0.15, 0x998978 if j % 2 else 0xAC9E8B)
        for a in range(int((height - 0.65) / 0.27)):
            box(-w / 2 - 0.038, v, 0.672 + a * 0.27, 0.318, 0.26, 0.195, 0x987553 if a % 2 else 0x775239)
        beam(
            art,
            point(-w * 0.5 - 0.85, side * (depth * 0.5 + 0.91), height),
            point(-w * 0.5 - 0.85, 0, height + 1.771),
            0.187,
            lin(0xB49C79),
        )
        box(-w * 0.5 - 0.81, side * depth * 0.36, -0.54, 0.18, 0.182, height + 0.93)
        beam(
            art,
            point(-w * 0.5 - 0.81, side * depth * 0.36, height - 1.16),
            point(-w * 0.5 - 0.81, side * depth * 0.212, height + 0.38),
            0.114,
            lin(0xA67856),
        )
    box(-w * 0.5 - 0.04, 0, height + 0.397, 0.091, 1.316, 0.743, 0x211F1B)
    box(-w * 0.5 - 0.092, 0, height + 0.386, 0.12, 0.092, 0.8, 0xB69064)
    if not lean:
        return
    # Side shed with a low roof, stacked firewood and crossed shutters.
    v = depth * 0.5 + 1.31
    box(0.21, v, -0.77, w - 0.58, 2.61, height - 0.14, 0x714C34)
    box(0.21, v, height - 1.153, w + 0.311, 3.42, 0.25, 0x494337)
    for row in range(6):
        for i in range(7 - row // 2):
            box(
                -w * 0.5 + 0.3,
                v + 0.93 - i * 0.27 - row * 0.069,
                0.308 + row * 0.234,
                0.778,
                0.242,
                0.208,
                0xC5975C if i % 3 else 0xBC8243,
            )
    box(-w * 0.5 - 0.41, -0.19, -0.53, 1.08, 2.01, 0.761, 0x8A8273)
    for i in range(5):
        box(-w * 0.5 - 0.49, -0.75 + i * 0.351, 0.24, 0.21, 0.263, 0.073, 0xAF9B7C)


def pastures(k, art):
    for side, a, b, width in (
        (-1, 4090, 4240, 7.72),
        (1, 4861, 4932, 5.57),
        (-1, 4903, 4929, 4.952),
        (-1, 4936, 4967, 4.952),
        (1, 4978, 5156, 8.2),
        (1, 6031, 6267, 8.572),
        (-1, 6913, 7248, 8.503),
    ):
        prev = None
        for d in range(a, b, 4):
            at, h = site(k, d, side * (width + 0.17 * math.cos(d / 9)))
            x, y, _ = at(0, 0)
            base = k.height_at(x, y)
            art.box((x, y, base - 0.362), (0.143, 0.15, 1.566), h, lin(0x816042))
            pts = [(x, y, base + t) for t in (0.466, 1.05)]
            if prev:
                for p, q in zip(prev, pts):
                    beam(art, p, q, 0.112, lin(0xA38260))
                if d % 16 < 4:
                    beam(art, prev[0], pts[1], 0.077, lin(0x705338))
            prev = pts
    for i in range(429):
        d = k.rng.choice((k.rng.uniform(4878, 4996), k.rng.uniform(7271, 7340), k.rng.uniform(11544, 11594)))
        side = k.rng.choice((-1, 1))
        offset = side * k.rng.uniform(4.61, 8.1)
        x, y, _ = k.road.pos(d, offset)
        ground = k.height_at(x, y)
        tint = lin(k.rng.choice((0xF3CF33, 0xFFE24B, 0xE7C43F, 0xFDEFB3, 0xC53771, 0xC03F62, 0x8D60B1)))
        for _ in range(k.rng.randint(5, 11)):
            u = x + k.rng.uniform(-0.49, 0.49)
            v = y + k.rng.uniform(-0.46, 0.46)
            size = k.rng.uniform(0.051, 0.102)
            tip = ground + k.rng.uniform(0.145, 0.467)
            art.face(
                ((u, v + 0.065, ground - 0.21), (u, v - 0.052, ground - 0.2), (u + 0.031, v, tip)),
                (lin(0x505F29), lin(0x647936), lin(0xADAD52)),
            )
            art.face(
                (
                    (u, v + size, tip - size),
                    (u, v - size, tip - size),
                    (u + 0.03, v - 0.78 * size, tip + size),
                    (u + 0.09, v + size, tip + size),
                ),
                (tint,) * 4,
            )


def wall(k, art, d0, d1, side, depth):
    # Two staggered courses of blocks with a broken crest of meadow
    # immediately behind them. Fit each course to the local grade.
    rng = k.rng
    for row in range(2):
        d = d0 - 0.51 * row
        while d < d1:
            end = d + rng.uniform(0.87, 1.338)
            base = -0.35 if row == 0 else 0.224
            top = 0.197 if row == 0 else rng.uniform(0.665, 0.796)
            v = depth + row * 0.086 + rng.uniform(-0.024, 0.024)

            def point(a, b, z):
                return k.road.pos(a, side * b, z)

            front = [
                point(a, b, z)
                for a, b, z in (
                    (d, v, base),
                    (end - 0.02, v, base),
                    (end - 0.052, v + 0.08, top),
                    (d + 0.058, v + 0.08, top),
                )
            ]
            c = lin(rng.choice((0xD9CBAF, 0xB4AB96, 0xADA99E, 0xA39781, 0xD5C9B9, 0xD7CDBD)))
            art.face(front if side > 0 else front[::-1], (c,) * 4)
            if row:
                a, b = point(d, v + 0.75, top), point(end, v + 0.75, top)
                art.face((front[3], front[2], b, a)[::side], (lin(0xDCD0B9),) * 4)
                art.face(
                    (a, b, point(end, v + 2.4, -0.46), point(d, v + 2.4, -0.46))[::side], (lin(0x839648),) * 4
                )
            d = end
    for d in range(d0, d1, 4):
        a = side * (depth + 0.256)
        p, q = k.road.pos(d, a, -0.35), k.road.pos(min(d + 4, d1), a, -0.35)
        art.face((p, q, (q[0], q[1], q[2] + 1.019), (p[0], p[1], p[2] + 1.019)), (lin(0x605B51),) * 4)
    for d in (d0, d1):
        at, h = site(k, d, side * (depth + 0.48))
        art.box(at(0, 0, -0.324), (0.153, 0.837, 1.041), h, lin(0xA99C84))


def grove(k, forest):
    rng = k.rng
    for d in range(-60, 10810, 5):
        upper = d >= 7900
        for side in (-1, 1):
            if upper and rng.random() > (0.66 if 9330 < d < 10350 else 0.13):
                continue
            if 5570 < d < 7900 and rng.random() < 0.36:
                continue
            for n in range(3 if d < 4320 else 2):
                if n == 2:
                    lateral = rng.uniform(62, 167)
                elif n == 1:
                    lateral = rng.uniform(22, 71)
                else:
                    lateral = rng.uniform(7.9, 27)
                if side == 1 and 84 < d < 161 and lateral < 17:
                    continue
                if 231 < d < 276 and lateral < 38 or 4850 < d < 5017 and lateral < 36:
                    continue
                if 2411 < d < 2627 and lateral < 21:
                    continue
                if 7103 < d < 7520 and lateral < 25 and (side > 0 or d < 7326):
                    continue
                if 9731 < d < 9898 and lateral < 92:
                    continue
                at, h = site(k, d + 2 * n, side * lateral)
                x, y, _ = at(0, 0)
                if k.road.tree.find((x, y, 0))[2] < 7.55:
                    continue
                z = k.height_at(x, y)
                tall = rng.uniform(7.5, 19.4) if not upper else rng.uniform(2.2, 7.7)
                if n == 2:
                    tall *= 1.35
                if 7103 < d < 7520:
                    tall *= 0.62
                branch = rng.randrange(4)
                if upper:
                    branch = rng.choice((2, 3))
                w = tall * 0.715
                for angle in (h + 0.696, h + 2.2668):
                    sx, sy = math.cos(angle) * w / 2, math.sin(angle) * w / 2
                    tile(
                        forest,
                        [
                            (x - sx, y - sy, z - 0.77),
                            (x + sx, y + sy, z - 0.77),
                            (x + sx, y + sy, z + tall),
                            (x - sx, y - sy, z + tall),
                        ],
                        branch,
                        4,
                        1,
                    )
                    shade = rng.choice((0x97A7A5, 0x9DAE94, 0x91A390, 0x728B86))
                    forest.colours[-4:] = [lin(0x546757), lin(0x687968), lin(shade), lin(shade)]


def foothills(k):
    # An occluding silhouette ties both massifs into the high valley.
    # Real relief, built outside the road bounds, keeps its parallax.
    peaks = Painted(k, "peaks")
    cx, cy = 2740, 2016
    for layer in range(3):
        radius = 5022 + layer * 783
        last = None
        for i in range(341):
            t = i * math.tau / 340
            x, y = math.cos(t), math.sin(t)
            base = 2050 + layer * 161
            z = (
                base
                + 149 * math.sin(t * 14 + layer)
                + 84 * math.cos(t * 23)
                + 46 * math.sin(t * 67)
                + 28 * math.sin(t * 129)
            )
            r = radius + 178 * math.sin(t * 21 + layer) + 81 * math.cos(t * 119)
            col = (0x5E7561, 0x7B9390, 0x96ABA8)[layer]
            pts = [
                (cx + x * (r + delta), cy + y * (r + delta), a)
                for delta, a in ((-632, 725), (-304, z - 174), (0, z))
            ]
            if last:
                for j in range(2):
                    peaks.face((last[j], last[j + 1], pts[j + 1], pts[j]), (lin(col),) * 4)
            last = pts


def sassolungo(mesh, corners):
    # Trace each buttress, from the broken Five Fingers tooth through
    # the high middle peak to the isolated shoulder. Keep the lower
    # forest and scree on a continuous band across the foothills.
    a, b, c, _ = corners
    last = None
    for u, width, rise in (
        (0.002, 0, 0.95),
        (0.185, 0.197, 0.82),
        (0.257, 0.267, 0.89),
        (0.298, 0.305, 1.014),
        (0.364, 0.348, 1.047),
        (0.404, 0.371, 0.831),
        (0.43, 0.403, 1.053),
        (0.449, 0.415, 0.668),
        (0.481, 0.461, 0.848),
        (0.568, 0.531, 0.971),
        (0.617, 0.596, 0.963),
        (0.659, 0.641, 0.662),
        (0.689, 0.685, 1.002),
        (0.735, 0.741, 1.071),
        (0.821, 0.805, 0.876),
        (0.998, 1, 0.96),
    ):
        x, y = [a[i] + (b[i] - a[i]) * width for i in range(2)]
        # Height is measured from the pass rather than the image bottom.
        top = 2100 + (c[2] - 2100) * rise
        row = [(x, y, z) for z in (a[2], a[2] + (c[2] - a[2]) * 0.46, top)]
        if last:
            prev, s = last
            for j, (v, w) in enumerate(((0.002, 0.46), (0.46, 0.998))):
                picture(mesh, (prev[j], row[j], row[j + 1], prev[j + 1]), ((s, v), (u, v), (u, w), (s, w)))
        last = row, u


def trail(k, art):
    for d, side in ((9752, 1), (10064, -1)):
        at, h = site(k, d, side * 6.781)
        art.box(at(0.14, 0, -0.39), (0.17, 0.19, 3.75), h, lin(0x935E36))
        for direction, z, title in ((1, 2.372, "TONI DEMETZ"), (-1, 1.725, "PASSO SELLA")):
            # Timber arrows. The white field lies across the red stripe
            # and carries the trail number on the way to the hut.
            v = direction * 0.421
            art.box(at(0, v, z), (0.116, 2.639, 0.579), h, lin(0xDAC99B))
            for i, c in enumerate((0xC52621, 0xFFFAEC, 0xC52621)):
                w = 0.063 if i != 1 else 0.066
                art.box(
                    at(-w, direction * 1.416, z + (0, 0.147, 0.434)[i]),
                    (0.061, 0.63, (0.147, 0.287, 0.144)[i]),
                    h,
                    lin(c),
                )
            pts = [at(-0.082, direction * y, z + up) for y, up in ((1.73, 0), (2.035, 0.287), (1.73, 0.579))]
            art.face(pts[::-direction], (lin(0xBC804A),) * 3)
            for up in (0.082, 0.464):
                badge(art, at, h, -0.146, direction * 0.905, z + up, 0.035, 0x7A7061, 6)
            right = (math.sin(h), -math.cos(h), 0)
            words(art, title, at(-0.152, -direction * 0.018, z + 0.182), right, (0, 0, 1), 0.32, 1.717, 0x331D19)
            if direction > 0:
                words(art, "525", at(-0.192, 1.416, z + 0.21), right, (0, 0, 1), 0.247, 0.512, 0x281511)


def trestle(k, art, line, yaw, t):
    # Four tapering steel uprights meet a pair of bogies. The cables
    # run outside the uprights and below the crosshead.
    steel, iron = lin(0x6D7C7A), lin(0x414849)
    x, y, z = line(t)
    base = k.height_at(x, y)
    height = z - base
    art.box((x, y, base - 1.38), (2.29, 2.43, 2.09), yaw, lin(0xB3A99B))

    def joint(i, level):
        a, b = ((-1, -1), (1, -1), (1, 1), (-1, 1))[i % 4]
        r = 0.826 - 0.519 * level
        return line(t, b * r, a * r, level * height - height + 0.565)

    steps = math.ceil(height / 2.148)
    for i in range(4):
        beam(art, joint(i, 0), joint(i, 1), 0.145, steel)
        for j in range(steps):
            a, b = j / steps, (j + 1) / steps
            beam(art, joint(i, a), joint(i + 1, a), 0.096, iron)
            beam(art, joint(i, a), joint(i + 1, b), 0.073, steel)
            beam(art, joint(i, b), joint(i + 1, a), 0.073, steel)
    art.box(line(t, 0, 0, 0.541), (0.391, 5.357, 0.357), yaw, steel)
    for side in (-1, 1):
        beam(art, line(t, 0, 0, -0.945), line(t, side * 1.254, 0, 0.615), 0.101, iron)
        art.box(line(t, 2.153 * side, 0, 0.291), (0.21, 0.275, 0.356), yaw, steel)
        beam(art, line(t, 2 * side, -1.26, 0.32), line(t, 2 * side, 1.26, 0.32), 0.166, iron)
        for a in (-0.925, -0.319, 0.319, 0.925):
            art.box(line(t, 2 * side, a, 0.041), (0.312, 0.206, 0.311), yaw, steel)


def lift(k, art):
    # The 130m inclined run is compressed to fit the road. The same
    # 9768m origin and offsets drive the travelling cars in SellaClimb.
    at, h = site(k, 9768, -16)
    yaw = h + math.atan2(3, 4)

    def line(t, v=0, u=0, z=0):
        return at(104 * t - 0.6 * v + 0.8 * u, 78 * t + 0.8 * v + 0.6 * u, 5.15 + 32 * t + u * 32 / 130 + z)

    for side in (-2, 2):
        beam(art, line(0, side), line(1, side), 0.076, lin(0x232B34))
    for t in (0.067, 0.424, 0.769):
        trestle(k, art, line, yaw, t)
    # A second building and the far hillside hide the return path.
    art.box(line(1, 0, 0, -15.6), (10, 10.8, 12.024), yaw, lin(0x948374))
    art.box(line(1, 0, 0, -3.58), (10, 10.8, 5.641), yaw, lin(0x573C30))
    art.box(line(1, 0, -5.075, -2.669), (0.233, 6.571, 4.937), yaw, lin(0x191B19))
    art.box(line(1, 0, 0, 2.027), (10.874, 11.575, 0.571), yaw, lin(0x383637))

    def box(u, v, z, a, b, c, col):
        art.box(at(u, v, z), (a, b, c), h, lin(col))

    plaster = 0xF5ECDB
    dark = 0x3A281C
    box(0, 0, -2.987, 19.922, 18.65, 2.943, 0xAEA691)
    # Cover the approach to the platform with the same gravel.
    for u in (-8, -4, 0, 4):
        pts = (at(u, 9.301, -0.043), at(u + 4, 9.301, -0.043), at(u + 4, 12.016, -0.265), at(u, 12.016, -0.265))
        art.face(pts, (lin(0xAEA691),) * 4)
    box(-1.12, -1.72, -0.45, 10.84, 10.871, 4.941, plaster)
    box(-1.12, -1.72, 4.48, 10.917, 10.921, 1.81, 0x7C4A2B)
    gable(art, lambda u, v, z=0: at(u - 1.12, v - 1.72, z + 6.286), 6.106, 6.379, 1.617, 0x49474A)
    for v in (-7.74, 4.3):
        box(-1.12, v, 6.097, 12.32, 0.23, 0.28, dark)
    # Timber siding under the eaves and louvred shutters.
    for i in range(6):
        box(-6.563, -1.72, 4.52 + i * 0.29, 0.113, 10.849, 0.06, 0x58361D)
    for v in (-5.935, -4.071, -2.205, -0.343, 1.512):
        box(-6.681, v, 4.732, 0.127, 0.895, 1.123, 0xD0B886)
        box(-6.788, v, 4.875, 0.102, 0.704, 0.851, 0x283B43)
        box(-6.902, v, 4.869, 0.073, 0.066, 0.872, 0x91684E)
        if v < 0:
            box(-6.658, v, 1.76, 0.115, 1.116, 1.264, 0x393632)
            box(-6.766, v, 1.891, 0.128, 0.959, 1.042, 0x556874)
            box(-6.821, v, 1.718, 0.324, 1.265, 0.145, 0xC3B293)

    box(-6.689, 1.379, 0.009, 0.172, 3.392, 3.102, 0x211C18)
    box(-7.635, 1.375, 3.072, 2.491, 4.382, 0.173, 0x4B3530)
    for v in (-0.464, 3.231):
        box(-8.608, v, -0.185, 0.271, 0.271, 3.349, 0x815236)
        base = [
            at(-8.608 + x, v + y, 3.229)
            for x, y in ((-0.586, -0.586), (0.586, -0.586), (0.586, 0.586), (-0.586, 0.586))
        ]
        for i in range(4):
            art.face((base[i - 1], base[i], at(-8.608, v, 3.894)), (lin(0x514846 if i % 2 else 0x735440),) * 3)
    right = (math.sin(h), -math.cos(h), 0)
    words(art, "SASSOLUNGO", at(-6.865, -1.72, 3.864), right, (0, 0, 1), 0.805, 7.879, 0xC32B20)
    for v in (-5.16, -2.59, 0, 1.812):
        box(-5.61, v, 6.423, 0.124, 0.161, 2.765, 0x7B807D)
    box(-5.61, -1.72, 9.074, 0.141, 9.11, 0.141, 0x90928D)
    words(art, "SASSOLUNGO", at(-5.823, -1.72, 9.179), right, (0, 0, 1), 1.269, 9.435, 0xFAF7DF)
    # Two line openings look across the road to the hillside.
    art.box(line(0, 0, 2.413, -6.03), (5.32, 7.85, 6.522), yaw, lin(0x564333))
    art.box(line(0, 0, 2.413, 0.472), (6.24, 8.486, 0.357), yaw, lin(0x3C3431))
    for v in (-2, 2):
        art.box(line(0, v, 5.133, -6.173), (0.181, 2.894, 6.11), yaw, lin(0x211F20))


def shrub(k, art, x, y, size):
    base = k.height_at(x, y)
    top = lin(k.rng.choice((0x879F42, 0x526B37, 0x707D2D, 0x516B48)))
    bottom = lin(0x314522)
    for i in range(6):
        a = i * math.tau / 6
        r = size * k.rng.uniform(0.88, 1.05)
        u, v = math.cos(a) * r, math.sin(a) * r
        peak = (x + u * 0.466, y + v * 0.466, base + size * k.rng.uniform(0.39, 0.65))
        left = (x + u + v * 0.55, y + v - u * 0.55, base - 0.282)
        right = (x + u - v * 0.55, y + v + u * 0.55, base - 0.282)
        art.face((left, right, peak), (bottom, bottom, top))
        centre = (x, y, base + size * 0.79)
        art.face((right, centre, peak), (bottom, top, top))
        art.face((left, peak, centre), (bottom, top, top))


def boulder(k, stone, art, d, v, radius):
    # Split a tapered prism into two slabs on a tilted fault plane. A
    # grey seam separates the pale upper faces from the gravel below.
    at, _ = site(k, d, v)
    x, y, alt = at(0, 0)
    z = k.height_at(x, y) - alt
    rng = k.rng
    center = rng.uniform(-0.327, 0.261)
    height = radius * rng.uniform(1.03, 1.87)
    yaw = rng.uniform(-0.596, 0.609)
    co, si = math.cos(yaw), math.sin(yaw)
    lean = rng.uniform(-0.29, 0.292)

    def vertex(u, v, w):
        a = (1 - 0.273 * w) * u + lean * w
        b = (1 - 0.145 * w) * v - 0.047 * w
        return at(radius * (a * co - b * si), radius * (a * si + b * co), z + height * w)

    for side in (-1, 1):
        block = (
            (
                (-1, -0.33),
                (-0.67, -0.792),
                (center - 0.034, -0.72),
                (center - 0.041, 0.661),
                (-0.786, 0.731),
                (-1, 0.355),
            )
            if side < 0
            else (
                (center + 0.029, -0.731),
                (0.717, -0.648),
                (1, -0.151),
                (0.891, 0.419),
                (0.612, 0.741),
                (center + 0.054, 0.635),
            )
        )
        lower = [vertex(u, v, -0.429) for u, v in block]
        slope = rng.uniform(-0.157, 0.186)
        lift = rng.uniform(0.811, 1.092)
        upper = [vertex(u, v, lift + slope * v + 0.169 * u + rng.uniform(-0.114, 0.112)) for u, v in block]
        for i, a in enumerate(lower):
            # A second seam partway round the shaded face, with broken
            # edges and a cap of sunlit dolomite.
            j = i - 1
            tile(stone, (lower[j], a, upper[i], upper[j]))
            c = lin((0x514840, 0xEFEDE8, 0xD6D0C7, 0x9B9387, 0xD7DAE2, 0xAAADB0)[i])
            dark = tuple(item * 0.484 for item in c[:3]) + (1,)
            stone.colours[-4:] = [dark, dark, c, c]
            if i in (1, 4):

                def point(t, v, corners=(lower[j], upper[j], a, upper[i])):
                    return tuple(
                        (1 - t) * ((1 - v) * p + v * q) + t * ((1 - v) * r + v * s) for p, q, r, s in zip(*corners)
                    )

                a1, b1 = point(-0.03, 0.548), point(1.03, 0.436)
                beam(art, a1, b1, 0.037 * radius, lin(0x777469))
            art.face(
                (upper[j], upper[i], vertex(0.38 * side + center * 0.5, 0, lift + 0.153)),
                (lin(0xE5DFCD), lin(0xCDCABF), lin(0xEEEAE2)),
            )
    if rng.random() < 0.665:
        shrub(k, art, x - radius * 0.81, y + 0.145 * radius, rng.uniform(0.48, 1.239))


def stone_city(k, stone, art):
    rng = k.rng
    for d in range(9330, 10515, 4):
        for side in (-1, 1):
            if side < 0 and rng.random() < 0.50:
                continue
            if side < 0 and 9732 < d < 9797 or 9841 < d < 9899 and side > 0:
                continue
            r = rng.uniform(0.758, 4.39)
            v = side * rng.uniform(5.54 + 1.43 * r, 56)
            if side > 0 and 9731 < d < 9832:
                v = max(22, v)
            x, y, _ = k.road.pos(d, v)
            if k.road.tree.find((x, y, 0))[2] > 4.55 + r * 1.58:
                boulder(k, stone, art, d, v, r)
    for d, v, r in (
        (9745, 8.971, 1.458),
        (9758, 13.7, 4.25),
        (9763, 8.719, 1.547),
        (9773, 13.745, 3.289),
        (9788, 10.186, 3.646),
        (9802, 19.517, 5.801),
        (9833, 22.728, 5.62),
        (9749, -6.885, 1.243),
        (9786, -9.781, 3.271),
        (9776, 5.893, 0.696),
    ):
        boulder(k, stone, art, d, v, r)
    for _ in range(319):
        d = rng.uniform(9332, 10479)
        side = rng.choice((-1, 1))
        if side < 0 and 9754 < d < 9782:
            continue
        x, y, _ = k.road.pos(d, side * rng.uniform(5.75, 23.6))
        shrub(k, art, x, y, rng.uniform(0.378, 1.42))


def hotel(k, art):
    # Maria Flora stands on the outside of the bend. A higher, short
    # projecting wing meets the long lower wing under a sloping roof.
    at, h = site(k, 11626, -19.33)
    right = (math.sin(h), -math.cos(h), 0)
    up = (0, 0, 1)
    along = (-math.cos(h), -math.sin(h), 0)
    white = 0xF2EFE4
    cream = 0xEEE9CA
    dark = 0x3A2A24
    shutter = 0x6C5647

    def box(x, y, z, w, d, a, tint):
        art.box(at(x, y, z), (w, d, a), h, lin(tint), 0.864)

    def window(x, y, z, w, height, front, posts=1):
        # Windows on the gable face and on the flank along the road.
        def panel(u, v, a, s, t, r, c):
            if front:
                box(x - v, y + u, z + a, t, s, r, c)
            else:
                box(x + u, y + v, z + a, s, t, r, c)

        panel(0, 0.075, 0, w, 0.161, height, white)
        panel(0, 0.235, 0.115, w - 0.19, 0.178, height - 0.235, 0x435261 if z < 6 else 0x758293)
        panel(0, 0.352, height * 0.484, w, 0.084, 0.079, 0xDAD7CC)
        for j in range(posts):
            panel(-w / 2 + w * (j + 1) / (posts + 1), 0.358, 0, 0.095, 0.099, height, white)

    box(0, 0, -5.99, 29.03, 17.19, 6.651, 0x988E7D)
    box(0, 0, 0.481, 29, 16.79, 5.9, cream)
    box(-9.765, 0, 6.313, 11.792, 18.714, 8.252, dark)
    box(5.56, -0.543, 6.296, 19.021, 17.625, 6.017, 0x49372D)
    for y in (-9.201, 9.213):
        for n in range(21):
            box(-9.728, y + math.copysign(0.155, y), 6.465 + n * 0.376, 11.82, 0.096, 0.079, 0x211F1D)
    for i in range(22):
        box(-15.681, 0, 6.41 + 0.372 * i, 0.124, 18.68, 0.063, 0x2B211F if i % 3 else 0x635146)
    for i in range(15):
        box(5.637, 8.308, 6.37 + 0.39 * i, 18.923, 0.135, 0.077, 0x2D221C)

    def roof(x, y, z, w, depth, rise):
        for a in (-w, w):
            pts = (at(x + a, y - depth, z), at(x + a, y + depth, z), at(x + a, y + depth, z + rise))
            art.face(pts if a > 0 else pts[::-1], (lin(dark),) * 3)
        box(x, y + depth, z - 0.067, 2 * w, 0.16, rise + 0.065, dark)
        p, q = at(x - w - 0.651, y - depth - 0.513, z), at(x + w + 0.651, y - depth - 0.513, z)
        r, s = at(x + w + 0.651, y + depth + 0.48, z + rise), at(x - w - 0.651, y + depth + 0.48, z + rise)
        art.face((p, q, r, s), (lin(0x434346),) * 4)
        for a, b in ((p, q), (q, r), (r, s), (s, p)):
            beam(art, a, b, 0.26, lin(0x221F1E))

    roof(-9.765, 0, 14.539, 5.9, 9.358, 1.758)
    roof(5.531, -0.551, 12.288, 9.536, 8.82, 1.03)
    box(-7.782, 4.11, 15.441, 0.772, 0.707, 1.622, 0x716D6A)
    box(-7.782, 4.11, 17.034, 0.965, 0.913, 0.15, 0x494445)
    # Three white ribbons along the projecting end. Paired windows on
    # the lower wing with a balcony outside the second storey.
    for z in (7.472, 10.567, 13.638):
        window(-9.94, 9.359, z, 8.84, 1.432, False, 8)
    for z in (7.489, 10.421):
        for x in (-2.194, 1.671, 5.485, 9.446, 13.049):
            window(x, 8.283, z, 1.322, 1.435, False)
    for z in (1.04, 4.351):
        for x in (-12.43, -7.62, -2.194, 1.671, 5.485, 9.446, 13.049):
            window(x, 8.402, z, 1.794, 1.37, False)
            for side in (-1, 1):
                box(x + side * 1.088, 8.494, z, 0.326, 0.173, 1.381, shutter)
    box(5.59, 9.553, 3.834, 15.3, 2.55, 0.253, 0x423332)
    box(5.59, 10.768, 4.06, 15.32, 0.135, 1.2, dark)
    for x in range(35):
        box(-1.799 + x * 0.433, 10.876, 4.07, 0.19, 0.074, 1.201, shutter)
    for x in (-1.988, 13.169):
        box(x, 9.579, 4.029, 0.142, 2.61, 1.146, dark)
    for z in (7.755, 11.252):
        for y in (4.421, -0.342, -2.594, -4.807):
            window(-15.679, y, z, 1.124, 1.472, True)
    box(-16.524, -3.123, 7.132, 1.854, 8.022, 0.247, shutter)
    box(-17.352, -3.123, 7.32, 0.23, 8.035, 1.166, dark)
    for y in (-7.056, 0.831):
        box(-16.55, y, 7.32, 1.781, 0.175, 1.177, dark)
    for y in (-0.471, -2.56, -4.716):
        window(-14.51, y, 4.259, 1.394, 1.3, True)
    window(-14.502, 4.361, 0.984, 3.26, 1.731, True, 3)
    box(-14.594, -6.143, 0.483, 0.207, 2.175, 2.876, dark)
    box(-14.777, -6.168, 0.718, 0.193, 1.803, 2.574, 0x34414A)
    box(-15.649, -6.124, 3.337, 2.608, 4.238, 0.241, dark)
    for i in range(3):
        box(-14.79 - 0.389 * i, -6.144, 0.204 - i * 0.18, 0.405, 3.631, 0.322, 0x9C9181)
    for caption, z, size in (
        ("HOTEL", 4.906, 0.914),
        ("MARIA FLORA", 4.041, 0.853),
        ("PASSO SELLA", 3.423, 0.401),
        ("m. 2244", 3.047, 0.345),
    ):
        words(art, caption, at(-14.828, 4.331, z), right, up, size, 7.17, 0x271C19)
    for caption, z in (("HOTEL", 3.42), ("MARIA FLORA", 2.785)):
        words(art, caption, at(-10.415, 8.699, z), along, up, 0.611, 7.64, 0x594633)
    # The small mountain above the hotel name uses the same tall middle
    # peak and broken tooth seen on the climb.
    pts = [
        at(-14.864, 4.331 + x, 5.755 + z)
        for x, z in (
            (-1.106, 0),
            (-0.583, 0.382),
            (-0.35, 0.211),
            (-0.01, 0.436),
            (0.354, 0.216),
            (0.591, 0.46),
            (1.013, 0.048),
        )
    ]
    for a, b in pairwise(pts):
        beam(art, a, b, 0.071, lin(0x4C4037))


def souvenir_shop(k, art):
    at, h = site(k, 11622, 15.23)

    def box(x, y, z, a, b, c, tint):
        art.box(at(x, y, z), (a, b, c), h, lin(tint))

    # Low souvenir chalet with two narrow windows in the gable and
    # the blue photovoltaic array on its road-facing pitch.
    box(0, 0, -2.215, 14.237, 12.31, 3.035, 0x8C826D)
    box(0, 0, 0.796, 14.231, 12.291, 3.982, 0x745139)
    gable(art, lambda a, b, c=0: at(a, b, 4.693 + c), 7.924, 6.91, 3.628, 0x403532)
    for side in (-1, 1):
        beam(art, at(-7.973, side * 6.941, 4.615), at(-7.973, 0, 8.29), 0.182, lin(0xDFD1B2))
        box(-8.033, side * 0.471, 5.442, 0.135, 0.805, 1.554, 0xF2EADC)
        box(-8.154, side * 0.471, 5.584, 0.119, 0.59, 1.338, 0x3B4955)
    box(-8.072, 0, 4.286, 0.187, 6.131, 1.077, 0xEBE1C7)
    words(
        art, "PASSO SELLA", at(-8.355, 0, 4.546), (math.sin(h), -math.cos(h), 0), (0, 0, 1), 0.801, 5.717, 0x423128
    )
    for j in range(3):
        for i in range(7):
            x, y = -7.22 + 2.079 * i, -6.679 + j * 1.998

            def panel(u, v, z, x=x, y=y):
                return at(x + u, y + v, 8.321 + (y + v) * 3.628 / 6.91 + z)

            pts = (panel(0, 0, 0.112), panel(2.018, 0, 0.112), panel(2.018, 1.928, 0.112), panel(0, 1.928, 0.112))
            art.face(pts, (lin(0x203656 if (j + i) % 2 else 0x344C6B),) * 4)
            for p, q in pairwise((*pts, pts[0])):
                beam(art, p, q, 0.06, lin(0x878F9D))
    # Awning, racks of scarves and a shelf of tiny souvenirs.
    box(-7.345, 0, 0.674, 0.58, 11.71, 3.076, 0x2B2626)
    box(-8.121, 0, 3.443, 2.515, 13.046, 0.289, 0x735345)
    for y in (-5.903, -1.718, 1.716, 5.896):
        box(-9.199, y, -0.188, 0.201, 0.241, 3.849, 0x795433)
    for side in (-1, 1):
        v = 3.668 * side
        for i in range(11):
            tint = k.rng.choice((0xAE392D, 0x345AA2, 0xF0D348, 0xD0D8E1, 0x788846))
            box(-7.933, v + (i - 5) * 0.295, 1.582, 0.216, 0.266, k.rng.uniform(0.697, 1.337), tint)
        box(-8.365, v, 0.369, 1.226, 3.347, 0.825, 0x896043)
        for j in range(3):
            for i in range(9):
                tint = k.rng.choice((0xC9352D, 0xDF823A, 0xE6D8BE, 0x90C7E1))
                box(-8.795 + j * 0.386, v + (i - 4) * 0.341, 1.195, 0.245, 0.247, 0.236 + 0.08 * j, tint)
    for u in (-5.254, -1.747, 1.747, 5.254):
        box(u, -6.283, 1.166, 2.711, 0.19, 2.647, 0xE5D7BF)
        box(u, -6.387, 1.274, 2.49, 0.171, 2.405, 0x3A464B)
        box(u, -6.534, 1.274, 0.155, 0.156, 2.415, 0xCDB89A)


def parked(k, art, d, v, tint, camper=False):
    at, h = site(k, d, v)

    def box(u, w, z, sx, sy, sz, c):
        art.box(at(u, w, z), (sx, sy, sz), h, lin(c))

    length = 6.24 if camper else 4.451
    nose = -length / 2
    width = 2.218 if camper else 1.849
    sill = 1.082 if camper else 0.837
    tyre = 0.372 if camper else 0.316
    glass = 0x2B3742
    box(0, 0, 0.276, length, width, sill - 0.273, tint)
    box(0, 0, 0.199, length - 0.253, width - 0.149, 0.191, 0x303332)
    box(0.14, 0, sill, length * 0.612, width - 0.153, 0.592, glass)
    box(0.14, 0, sill + 0.583, length * 0.59, width - 0.109, 0.147, tint)
    if camper:
        box(0.858, 0, sill, 4.562, width, 1.649, tint)
        box(-0.266, 0, 2.027, 5.068, width, 0.751, tint)
        box(-2.831, 0, 1.912, 0.186, width - 0.224, 0.697, tint)
        box(-1.619, 0, 1.139, 0.604, width - 0.186, 0.812, glass)
        box(-1.911, 0, 1.044, 0.087, width - 0.188, 0.919, glass)
        box(-2.211, 0, 2.807, 0.948, 1.239, 0.149, 0xA2A9B1)
        box(-2.997, 0, 0.451, 0.092, 1.083, 0.432, 0x171F25)
    else:
        # Sloping windscreen and roof pillars.
        for side in (-1, 1):
            front = ((nose + 0.398) * side, 0.989 * side)
            pts = [
                at(x, y, z)
                for x, y, z in (
                    (front[0], -0.868, 0.82),
                    (front[0], 0.868, 0.82),
                    (front[1], 0.868, 1.462),
                    (front[1], -0.868, 1.462),
                )
            ]
            art.face(pts[::-side], (lin(glass),) * 4)
            for a, b in ((pts[0], pts[3]), (pts[1], pts[2])):
                beam(art, a, b, 0.091, lin(tint))

    for sign in (-1, 1):
        w = sign * 0.5 * width
        box(nose - 0.082, w * 0.756, 0.517, 0.165, 0.385, 0.235, 0xE6EEF4)
        box(-nose + 0.038, w * 0.841, 0.612, 0.106, 0.283, 0.229, 0xA82522)
        box(-1.346, 1.081 * w, sill + 0.17, 0.169, 0.23, 0.094, 0x243033)
        box(0.193, w, sill, 0.112, 0.077, 0.606, tint)
        if camper:
            for x in (0.174, 1.975):
                box(x, w * 1.012, 1.609, 1.315, 0.117, 0.772, glass)
                box(x, w * 1.085, 1.947, 1.324, 0.056, 0.065, 0x697589)
            box(0.449, w * 1.019, 1.135, 5.246, 0.062, 0.151, 0x356E97)
            box(-2.848, 0.939 * w, 1.008, 1.843, 0.152, 0.110, 0x9FAAB0)
        for pos in (-1, 1):
            x = pos * length * 0.352
            hub = at(x, w + sign * 0.061, tyre)
            for j in range(12):
                a, b = j * math.pi / 6, (j + 1) * math.pi / 6

                def rim(t, r, l, x=x, w=w, sign=sign):
                    return at(x + r * math.cos(t), w + sign * l, tyre + r * math.sin(t))

                face = (rim(a, tyre, 0.037), rim(b, tyre, 0.037), rim(b, tyre, -0.255), rim(a, tyre, -0.255))
                art.face(face[::sign], (lin(0x15181B),) * 4)
                for radius, depth, c in ((tyre, 0.046, 0x16191A), (tyre * 0.602, 0.11, 0xA6ACAE)):
                    tri = (rim(a, radius, depth), rim(b, radius, depth), hub)
                    art.face(tri[::-sign], (lin(c),) * 3)


def summit(k, art, signs):
    # Gravel forecourt, with interrupted edge markings in front of the
    # parking spaces. Keep the traffic lane above the driveway.
    for d in range(11594, 11655, 4):
        for side in (-1, 1):
            pts = [
                k.road.pos(x, v * side, z)
                for x, v, z in ((d, 3.875, 0.04), (d + 4, 3.875, 0.04), (d + 4, 23.07, -0.151), (d, 23.07, -0.151))
            ]
            art.face(pts[::side], (lin(0xA6A19A),) * 4)
    hotel(k, art)
    souvenir_shop(k, art)
    parked(k, art, 11603, 15.044, 0xE5E1DC, True)
    parked(k, art, 11608, 8.422, 0xACA69B)
    parked(k, art, 11616, -7.668, 0x42546C)
    parked(k, art, 11622, -7.633, 0xF1EBDC)
    parked(k, art, 11630, -7.642, 0x7A3233)
    for d in (11605, 11618, 11626, 11634):
        at, h = site(k, d, -5.706)
        art.box(at(0, 0, -0.527), (0.11, 0.113, 3.206), h, lin(0x3D3E3F))
        art.box(at(0, 0, 2.671), (0.405, 0.421, 0.58), h, lin(0xFEE1A6))
        rim = [at(u, v, 3.245) for u, v in ((-0.356, -0.356), (0.356, -0.356), (0.356, 0.356), (-0.356, 0.356))]
        for j in range(4):
            art.face((rim[j - 1], rim[j], at(0, 0, 3.603)), (lin(0x3D3832),) * 3)
    at, h = site(k, 11605, 5.911)
    for v in (-1.65, 1.65):
        art.box(at(0.17, v, -0.86), (0.12, 0.162, 4.109), h, lin(0x858484))
    art.box(at(0.021, 0, 1.373), (0.136, 4.079, 2.288), h, lin(0x553B31))
    tile(signs, [at(-0.142, v, z) for v, z in ((2.02, 1.38), (-2.02, 1.38), (-2.02, 3.65), (2.02, 3.65))], 0, 2, 4)
    for i in range(19):
        v = k.rng.uniform(1.127, 1.933) if i < 13 else k.rng.uniform(-1.941, -1.116)
        z = k.rng.uniform(1.476, 1.906)
        c = k.rng.choice((0xFFEEB6, 0xD03C24, 0xF7E4D6, 0x365284, 0xEFAD48))
        badge(art, at, h, -0.221, v, z, k.rng.uniform(0.038, 0.101), c, 8)


def scenery(k):
    art = Painted(k)
    stone = pictured(k, "SellaBlocks")
    forest = pictured(k, "SellaForest")
    huts = pictured(k, "SellaRifugi")
    signs = pictured(k, "PassSigns")
    lang = pictured(k, "Langkofel")
    massif = pictured(k, "SellaPlateau")

    def mount(d, v, far):
        at, _ = site(k, d)
        x, y, _ = at(far, v)
        rx, ry, _ = at(0, 0)
        dx, dy = x - rx, y - ry
        hyp = math.hypot(dx, dy)
        sx, sy = -dy / hyp, dx / hyp
        # Keep the whole mountain beyond the furthest road arm on this bearing.
        fx, fy = dx / hyp, dy / hyp
        limit = max((p["x"] - rx) * fx + (p["y"] - ry) * fy for p in k.s)
        dist = max(3100, limit + 3010)
        x = rx + fx * dist
        y = ry + fy * dist
        width = dist * 1.745
        height = dist * 0.551 + 926
        bottom = 1210
        pts = [
            (x + sx * t, y + sy * t, bottom + up)
            for t, up in ((width / 2, 0), (-width / 2, 0), (-width / 2, height), (width / 2, height))
        ]
        return pts

    sassolungo(lang, mount(7290, 391, 1480))
    tile(massif, mount(9740, -357, 1830))

    foothills(k)
    road_markers(k, art, signs)
    grove(k, forest)
    for begin, end, left, depth in [
        (42, 88, 1, 4.838),
        (362, 625, -1, 4.748),
        (918, 1088, 1, 4.632),
        (2364, 2422, 1, 4.743),
        (2457, 2538, 1, 4.599),
        (3924, 4041, 1, 4.631),
        (6722, 6814, -1, 4.695),
        (7271, 7356, 1, 4.654),
    ]:
        wall(k, art, begin, end, left, depth)
    coach(k, art)
    for d, left, w, depth, h in (
        (247, -23, 13, 8, 5.2),
        (3140, 21, 9, 6, 4.1),
        (4944, 11.5, 10, 6.8, 4.6),
        (4988, -21, 7, 5, 3.8),
        (6190, 27, 12, 6, 4.1),
        (7840, -31, 9, 6, 4.6),
    ):
        farm(k, art, huts, d, left, w, depth, h, d == 4944)
    pastures(k, art)
    stone_city(k, stone, art)
    trail(k, art)
    lift(k, art)
    summit(k, art, signs)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": road,
    "terrain": {"sea": False},
    "land": {"mid": 0x85995F},
    "haze": 0xA9BECC,
    "sky": [0xDAE6E7, 0xA8CBEB, 0x74AADA, 0x427FC3, 0x325CAF],
    "light": [0xFFF0D6, 1.93],
    "fill": [0xD0E1F4, 0xB9A586],
    "sun_altitude": 0.78,
    "sun_azimuth": 1.02,
    "road_half_width": 3.85,
}
