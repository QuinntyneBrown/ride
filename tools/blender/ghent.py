"""The Kuipke, Ghent's 166 m indoor six-day track; all lengths are metres."""

import math

from mathutils import Vector
from worldkit import Painted, lin

LAP = 166.0
RADIUS = 15.0
STRAIGHT = (LAP - math.tau * RADIUS) / 2
HALF_TURN = math.pi * RADIUS


def pose(distance):
    """Position and tangent on the measurement line, starting halfway down the home straight."""
    d = (distance + STRAIGHT / 2) % LAP
    if d < STRAIGHT:
        return d - STRAIGHT / 2, -RADIUS, 0.0
    d -= STRAIGHT
    if d < HALF_TURN:
        angle = d / RADIUS
        return STRAIGHT / 2 + RADIUS * math.sin(angle), -RADIUS * math.cos(angle), angle
    d -= HALF_TURN
    if d < STRAIGHT:
        return STRAIGHT / 2 - d, RADIUS, math.pi
    angle = math.pi + (d - STRAIGHT) / RADIUS
    return -STRAIGHT / 2 + RADIUS * math.sin(angle), -RADIUS * math.cos(angle), angle


def banking(distance):
    # Centre the periodic phase on each bend. The 18 m transition spans the tangent
    # point equally on either side, so both straights and the finish seam stay smooth.
    bend_centre = STRAIGHT / 2 + HALF_TURN / 2
    phase = (distance - bend_centre + LAP / 4) % (LAP / 2) - LAP / 4
    into = max(0.0, min(1.0, (HALF_TURN / 2 + 9 - abs(phase)) / 18.0))
    return math.radians(13 + 39 * into * into * (3 - 2 * into))


def point(d, across, up=0):
    x, y, heading = pose(d)
    z = up + 1.2 + across * math.tan(banking(d))
    return x + across * math.sin(heading), y - across * math.cos(heading), z


def centre_line(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    count = math.ceil((bc.LEAD_IN + length + bc.RUN_OUT) / bc.STEP) + 1
    samples = []
    for i in range(count):
        d = i * bc.STEP - bc.LEAD_IN
        x, y, heading = pose(d)
        samples.append(
            {
                "x": x,
                "y": y,
                "z": point(d, 0)[2],
                "h": heading,
                "k": 0,
                "g": 0,
                "d": d,
                "bank": math.degrees(banking(d)),
            }
        )
    mean = sum(s["level"] * (s["to"] - s["from"]) for s in stages) / length
    return samples, stages, length, mean, 0


def surface(road, stages, length, col, theme):
    """The single lap is built in scenery; the race centre line traverses it for the whole plan."""


def land(road, col, theme, bc):
    return None, lambda x, y: 0


THEME = {
    "lay": centre_line,
    "surface_builder": surface,
    "land_builder": land,
    "sample_step": 2,
    "sky": [0x342A23] * 5,
    "haze": 0x343449,
    "light": [0xFFECC7, 1.34],
    "fill": [0xE5E9FF, 0x80798D],
    "sun_altitude": 0.84,
    "land": {"mid": 0x342A23},
    "terrain": {"sea": False},
    "chunks": {"Land": 999},
}


FLOOR = -0.57
IRON = lin(0x526279)
SHADOW = lin(0x172234)
CREAM = lin(0xFFEBC2)
GOLD = lin(0xFFBA40)
CRIMSON = lin(0xBD353C)


def beam(b, a, c, r, colour, sides=5):
    """Round bar between two joints, open at the ends."""
    a, c = Vector(a), Vector(c)
    axis = (c - a).normalized()
    u = axis.orthogonal().normalized() * r
    v = axis.cross(u)
    p = u
    for i in range(1, sides + 1):
        t = math.tau * i / sides
        q = u * math.cos(t) + v * math.sin(t)
        b.face((a + p, a + q, c + q, c + p), (colour,) * 4)
        p = q


def level(d, across, z):
    x, y, _ = point(d, across)
    return x, y, z


def apron(d):
    # Round the blue band out into a flat deck instead of continuing the 52° slope below ground.
    return point(d, -0.69)[2]


def planks(k, b):
    timber = Painted(k, "asphalt")
    timber.b.name = "VelodromeTimber"
    timber.b.uvs = []
    oak = lin(0xE9B66C)
    edge = lin(0x232D3B)
    red = lin(0xB4363E)
    ocean = lin(0x4085AA)
    for i in range(332):
        d, e = i / 2, (i + 1) / 2

        def band(left, right, colour, lift=0.0, sample=point, d=d, e=e):
            quad = [
                sample(d, left, lift),
                sample(d, right, lift),
                sample(e, right, lift),
                sample(e, left, lift),
            ]
            b.face(quad, (colour,) * 4)

        # One UV wrap at the finish. The shader supplies staggered joints across the grain.
        for j in range(13):
            w = -0.36 + j * 0.48
            coords = [(d, w), (d, min(w + 0.48, 5.81)), (e, min(w + 0.48, 5.81)), (e, w)]
            timber.face([point(t, lane) for t, lane in coords], (lin(0xE5B779),) * 4)
            timber.b.uvs.extend((t * 14 / LAP, lane / 1.92) for t, lane in coords)
        band(-0.035, 0.035, lin(0x231D23), 0.016)
        band(0.82, 0.91, lin(0xDE1F36), 0.018)
        band(3.1, 3.18, lin(0x224379), 0.021)
        band(5.7, 5.86, CRIMSON, 0.023)

        def transition(t, lane, h):
            w = min(0.66, -lane - 0.36)
            return level(t, lane, point(t, -0.36 - w * (1 - w / 1.32), h)[2])

        for j in range(4):
            band(-0.36 - (j + 1) * 0.165, -0.36 - j * 0.165, ocean, sample=transition)
        band(-1.21, -1.02, ocean, sample=transition)
        band(-1.245, -1.21, CREAM, sample=transition)
        band(-2.64, -1.245, red, sample=transition)
        band(-2.56, -2.38, lin(0x812839), 0.006, transition)

        def wall(x, low, high, colour, d=d, e=e):
            lo, hi = low(d), high(d)
            b.face((level(d, x, lo), level(e, x, low(e)), level(e, x, high(e)), level(d, x, hi)), (colour,) * 4)

        wall(-2.62, lambda _: FLOOR, apron, lin(0x413A4B))
        wall(-2.6, apron, lambda t: apron(t) + 0.17, edge)
        # A continuous rounded rail. Clear panels are fitted between these posts in the renderer.
        for lane, y, r, colour in (
            (-2.60, 1.04, 0.072, oak),
            (-2.60, 0.95, 0.024, IRON),
            (5.81, 1.20, 0.049, CREAM),
            (5.81, 0.15, 0.045, red),
        ):

            def rail(t, lane=lane, y=y):
                return level(t, lane, (apron(t) if lane < 0 else point(t, 5.8)[2]) + y)

            beam(b, rail(d), rail(e), r, colour, 8)
        if i % 4 == 0:
            b.tube(level(d, -2.60, apron(d)), 0.042, 0.032, 1.04, edge, IRON, 6)
            b.tube(point(d, 5.81), 0.052, 0.046, 1.21, edge, IRON, 6)
        wall(5.83, lambda t: point(t, 5.8, -0.08)[2], lambda t: point(t, 5.8, 1.12)[2], edge)
        if i % 10 == 0:
            b.face(
                [
                    point(t, lane, 0.023)
                    for t, lane in [(d, 0.032), (d, 0.28), (d + 0.05, 0.28), (d + 0.05, 0.032)]
                ],
                (edge,) * 4,
            )

    # A white finish strip interrupted by a thin black hairline.
    for d, e, colour, up in ((-0.22, 0.22, CREAM, 0.047), (-0.036, 0.036, edge, 0.056)):
        b.face(
            [point(t, lane, up) for t, lane in [(d, -0.36), (d, 5.76), (e, 5.76), (e, -0.36)]], (colour,) * 4
        )


SKINS = [lin(c) for c in (0xBE7953, 0xE6AC86, 0xF1C197, 0x975B44, 0xC48872, 0x89543F, 0xF6BB91)]
COATS = [
    lin(c)
    for c in (
        0x132340,
        0x38526C,
        0x255171,
        0x203546,
        0x2C2744,
        0x213552,
        0x182948,
        0x182E3F,
        0x692C3C,
        0x944557,
        0x503F47,
        0x3C5E62,
        0x478185,
        0xC99040,
        0x9DA8AE,
    )
]
HAIR = [lin(c) for c in (0x32212B, 0x271F26, 0x523731, 0xAE8056, 0xD2AA75, 0x644130, 0x9F9DA0, 0x161926)]


def features(b, rng, at, yaw, skin, hair, h):
    """Layer a chin, hairline and features on a 24 cm head facing local +Y."""
    shade = tuple(c * 0.67 for c in skin[:3]) + (1.0,)
    dark = lin(0x312224)
    beard = rng.random() < 0.29
    b.tube(at(0, 0.016, h - 0.109), 0.058, 0.092, 0.078, hair if beard else shade, skin, 6)
    b.box(at(0, 0.111, h - 0.049), (0.057, 0.012, 0.014), yaw, dark)
    b.box(at(0, 0.121, h - 0.017), (0.026, 0.025, 0.044), yaw, shade)
    b.box(at(0, -0.085, h - 0.049), (0.159, 0.083, 0.158), yaw, hair)
    glasses = rng.random() < 0.18
    for side in (-1, 1):
        b.box(at(side * 0.104, -0.009, h - 0.028), (0.041, 0.038, 0.072), yaw, skin)
        b.box(
            at(side * 0.041, 0.112, h + 0.015),
            (0.067 if glasses else 0.024, 0.021, 0.041 if glasses else 0.018),
            yaw - side * 0.27,
            dark,
        )
        b.box(at(side * 0.047, 0.116, h + 0.054), (0.054, 0.023, 0.013), yaw - side * 0.27, hair)
    if glasses:
        b.box(at(0, 0.143, h + 0.018), (0.031, 0.016, 0.009), yaw, dark)


def pennant(b, at, side, h):
    """A small Belgian flag on a short stick beside the aisle."""
    beam(b, at(0, 0.26, h), at(side * 0.22, 0.16, h + 0.96), 0.012, CREAM, 4)
    for i, ink in enumerate((SHADOW, GOLD, CRIMSON)):

        def hem(j, y, i=i):
            t = (i + j) / 3
            return at(
                side * (0.22 + 0.55 * t - 0.084 * y),
                0.16 + 0.116 * math.sin(5 * t) + y * 0.046,
                h + 0.96 - 0.36 * y - 0.23 * t,
            )

        b.face([hem(0, 0), hem(1, 0), hem(1, 1), hem(0, 1)], (ink,) * 4)


def supporters(b, rng, d, lane, z, row, section):
    # Fill the rows with leaning pairs and clusters, leaving yellow seat backs showing between them.
    x, y, _ = level(d, lane, z)
    yaw = pose(d)[2] + rng.uniform(-0.38, 0.38)
    skin = rng.choice(SKINS)
    shirt = rng.choice(COATS)
    if row == 1 and section % 4 == 0 and rng.random() > 0.37:
        shirt = lin(0x206B8B)
    height = rng.uniform(1.10, 1.27)
    if (row < 2 and rng.random() > 0.57) or (row == 6 and rng.random() > 0.37):
        height += 0.32
    cs, sn = math.cos(yaw), math.sin(yaw)

    def at(u, v, w):
        return x + u * cs - v * sn, y + u * sn + v * cs, z + w

    head = height - 0.13
    lean = rng.uniform(-0.06, 0.08)
    b.tube(at(0, 0, 0.4), 0.15, 0.215, head - 0.39, SHADOW, shirt, 6, shirt)
    b.tube(at(lean, 0.063, head - 0.04), 0.09, 0.12, 0.17, skin, skin, 6)
    hat = rng.choice(HAIR) if section % 5 or row != 2 else lin(0x168AB1)
    b.tube(at(lean, 0.056, head + 0.115), 0.122, 0.088, 0.096, hat, hat, 6, hat)
    if row < 2:
        b.box(at(0, 0.11, 0.25), (0.34, 0.23, 0.34), yaw, SHADOW)
        # Contrasting scarves, caps and upturned phones break up the dark coats.
        if rng.random() < 0.28:
            scarf = rng.choice([CREAM, CRIMSON, GOLD, lin(0x5599DE)])
            b.box(at(0, 0.178, head - 0.093), (0.33, 0.09, 0.1), yaw, scarf)
            b.box(at(-0.08, 0.192, head - 0.32), (0.09, 0.065, 0.23), yaw, scarf)
    raised = rng.random() < (0.25 if row < 3 else 0.09)
    if row < 2:

        def face(u, v, w):
            return at(u + lean, v + 0.063, w)

        features(b, rng, face, yaw, skin, hat, head + 0.038)
        if rng.random() < 0.31:
            cap = rng.choice([SHADOW, CREAM, lin(0x1477B6), shirt])
            b.tube(face(0, 0, head + 0.115), 0.14, 0.099, 0.118, cap, cap, 7, cap)
            b.box(face(0, 0.137, head + 0.118), (0.19, 0.135, 0.019), yaw, cap)
        # Pairs in front lean forward with hands clasped or hold up a phone.
        for side in (-1, 1):
            if side > 0 and raised:
                continue
            shoulder = at(side * 0.171, 0, head - 0.14)
            elbow = at(side * 0.232, 0.185, head - 0.42)
            hand = at(side * 0.089, 0.329, head - 0.38)
            beam(b, shoulder, elbow, 0.085, shirt, 5)
            beam(b, elbow, hand, 0.071, shirt, 5)
            b.tube(hand, 0.055, 0.044, 0.065, skin, skin, 5, skin)
    if row == 2 and section % 5 == 0 and 1.54 < d % (LAP / 16) < 1.91:
        pennant(b, at, -1, head - 0.08)
    if raised:
        sign = 1 if row < 2 else rng.choice((-1, 1))
        elbow = at(sign * 0.27, 0.12, head + 0.11)
        hand = at(sign * 0.21, 0.23, head + rng.uniform(0.23, 0.41))
        beam(b, at(sign * 0.15, 0, head - 0.13), elbow, 0.069, shirt)
        beam(b, elbow, hand, 0.048, skin)
        if rng.random() < 0.24:
            b.box(hand, (0.10, 0.041, 0.155), yaw, lin(0xCCEFFF))
        else:
            b.tube(hand, 0.058, 0.052, 0.09, skin, skin, 5, skin)


def grandstand(b, rng):
    # The higher rows have a longer circumference. Distribute the seats in metres along each row.
    saffron = lin(0xC69339)
    riser = lin(0x1F293E)
    tread = lin(0x485266)
    sectors = 16
    width = LAP / sectors
    for row in range(7):
        near = 5.89 + 0.84 * row
        lane = near + 0.42

        def seat(d, off, up=0, row=row):
            return level(d, off, point(d, 5.8)[2] + 0.9 + row * 0.49 + up)

        for i in range(332):
            d, e = i / 2, (i + 1) / 2
            b.face((seat(d, near), seat(d, near + 0.84), seat(e, near + 0.84), seat(e, near)), (tread,) * 4)
            b.face((seat(d, near), seat(e, near), seat(e, near, -0.5), seat(d, near, -0.5)), (riser,) * 4)
            if row == 6:
                outer = near + 0.84
                b.face((seat(d, outer), seat(d, outer, 1.8), seat(e, outer, 1.8), seat(e, outer)), (riser,) * 4)
            if row == 0:
                b.face(
                    (seat(d, near, -0.5), seat(e, near, -0.5), seat(e, 5.78, -1.5), seat(d, 5.78, -1.5)),
                    (riser,) * 4,
                )
        for sector in range(sectors):
            mid = sector * width
            # Subdivide an aisle at every sector boundary.
            t = pose(mid)[2]
            b.box(seat(mid, near + 0.19), (0.94, 0.37, 0.19), t, tread)
            b.box(seat(mid, near + 0.019, 0.19), (0.94, 0.065, 0.021), t, CREAM)
            if row % 2 == 0:
                b.tube(seat(mid, lane), 0.032, 0.032, 0.9, IRON, IRON, 5)
                if row:
                    beam(b, seat(mid, lane, 0.9), seat(mid, lane - 1.68, -0.08), 0.043, CREAM)
            s = mid + 0.84
            while s < mid + width - 0.69:
                curvature = (pose(s + 0.25)[2] - pose(s - 0.25)[2]) % math.tau
                spacing = 0.54 / (1 + 2 * curvature * lane)
                if row > 3 and sector % 3 == 2 and s < mid + 2.65:
                    s += spacing
                    continue
                occupied = rng.random() < 0.92
                origin = seat(s, lane + 0.23, 0.31)
                b.box(origin, (0.44, 0.11, 0.43), pose(s)[2], saffron)
                if occupied:
                    supporters(b, rng, s, lane, origin[2] - 0.31, row, sector)
                else:
                    b.box(seat(s, lane, 0.32), (0.44, 0.52, 0.12), pose(s)[2], GOLD)
                s += spacing
    for sector in range(2, sectors, 3):
        t = sector * width + 1.55
        angle = pose(t)[2]
        wall = point(t, 5.8)[2] + 2.72
        b.box(level(t, 10.07, wall), (2.15, 0.52, 2.8), angle, SHADOW)
        b.box(level(t, 10.04, wall + 2.75), (2.32, 0.56, 0.13), angle, IRON)
        b.box(level(t, 9.77, wall + 2.25), (0.65, 0.04, 0.24), angle, lin(0x87FFD1))


def hall(b):
    # Ceiling grids sit above the outside of the stands even where the banking is steepest.
    roof = lin(0xD6CAB7)
    black = lin(0x151B29)
    cold = lin(0x8A95AD)
    light = lin(0xFFF9E0)
    b.box((0, 0, FLOOR - 0.5), (99, 67, 0.5), 0, lin(0x554150))
    for side in (-1, 1):
        b.box((0, side * 31, -1), (99, 0.35, 19), 0, black)
        b.box((side * 48, 0, -1), (0.4, 63, 19), 0, black)
        for u in range(-46, 47, 2):
            b.box((u, side * 30.65, 9.9), (0.43, 0.42, 7.97), 0, lin(0x25304B))
    b.face(((-49, -32, 18), (-49, 32, 18), (49, 32, 18), (49, -32, 18)), (roof,) * 4)
    for y in range(-30, 31, 2):
        b.box((0, y, 17.78), (97, 0.08, 0.22), 0, IRON)
    for x in range(-46, 47, 2):
        b.box((x, 0, 17.81), (0.07, 63, 0.19), 0, IRON)
    for x in range(-44, 45, 8):
        for z in (15.55, 17.42):
            beam(b, (x, -31, z), (x, 31, z), 0.13, cold)
        for i, y in enumerate(range(-30, 30, 3)):
            z0, z1 = (15.55, 17.42) if i % 2 == 0 else (17.42, 15.55)
            beam(b, (x, y, z0), (x, y + 3, z1), 0.085, IRON)
            beam(b, (x, y, 15.55), (x, y, 17.42), 0.052, cold)
    for side in (-1, 1):
        for end in (-1, 1):
            for z in (13.42, 14.09):
                beam(b, (-28, 14 * side + 0.28 * end, z), (28, 14 * side + 0.28 * end, z), 0.07, cold)
                beam(b, (28 * side + 0.28 * end, -14, z), (28 * side + 0.28 * end, 14, z), 0.07, cold)
        for x in range(-28, 28):
            a, c = (13.42, 14.09) if x % 2 == 0 else (14.09, 13.42)
            beam(b, (x, side * 14.28, a), (x + 1, side * 14.28, c), 0.049, cold)
            if abs(x) < 14:
                beam(b, (side * 28.28, x, a), (side * 28.28, x + 1, c), 0.05, cold)
        for x in range(-28, 29, 4):
            beam(b, (x, side * 14, 11.31), (x, side * 14, 15.55), 0.035, cold)
            y = side * 14
            b.box((x, y, 11.1), (2.95, 0.88, 0.38), 0, black)
            for i in range(4):
                u = x - 1.08 + i * 0.72
                b.face(
                    (
                        (u - 0.31, y - 0.38, 11.09),
                        (u - 0.31, y + 0.38, 11.09),
                        (u + 0.31, y + 0.38, 11.09),
                        (u + 0.31, y - 0.38, 11.09),
                    ),
                    (light,) * 4,
                )
                b.box((u, y, 11.08), (0.62, 0.78, 0.16), 0, light)
        for y in (-17, -10, 10, 17):
            for d in (-1, 1):
                beam(b, (31.25 * side, y + d, 13.72), (31.25 * side, y + d, 15.55), 0.052, IRON)
            b.box((31.31 * side, y, 13.58), (0.58, 3.07, 0.6), 0, black)
        for x in (-23, 0, 23):
            beam(b, (x, side * 12.81, 10.8), (x, side * 12.81, 15.55), 0.065, IRON)
            for j in range(6):
                b.box((x, side * (12.81 - 0.025 * j * j), 10.46 - 0.43 * j), (1.03, 0.65, 0.39), 0, black)
                b.box(
                    (x, side * (12.48 - 0.025 * j * j), 10.48 - 0.43 * j), (0.94, 0.04, 0.32), 0, lin(0x364057)
                )


def patron(b, rng, x, y, yaw, shirt=None, cap=None, cheer=False, drink=False, floor=FLOOR):
    """A figure on the floor. Their local +Y points towards the riders or the next person."""
    shirt = shirt or rng.choice(COATS)
    denim, shoe = rng.choice([IRON, SHADOW, lin(0x38333C)]), lin(0x171728)
    skin = rng.choice(SKINS)
    hair = rng.choice(HAIR)
    cs, sn = math.cos(yaw), math.sin(yaw)
    tall = rng.uniform(0.93, 1.08)

    def at(h, v, z):
        return x + h * cs - v * sn, y + h * sn + v * cs, floor + z * tall

    if floor == FLOOR:
        # Ground contact and the soft hem of the shadow under the ceiling lamps.
        for i in range(9):
            a, c = math.tau * i / 9, math.tau * (i + 1) / 9
            b.face(
                (
                    at(0, 0, 0.009),
                    at(0.41 * math.cos(a), 0.31 * math.sin(a), 0.009),
                    at(0.41 * math.cos(c), 0.31 * math.sin(c), 0.009),
                ),
                (lin(0x0D1621), lin(0x554150), lin(0x554150)),
            )

    stance = rng.uniform(-0.17, 0.14)
    for sign in (-1, 1):
        h = sign * 0.115
        v = sign * rng.uniform(-0.1, 0.1)
        b.box(at(h, 0.04 + v, 0.0), (0.14, 0.26, 0.085), yaw, shoe)
        beam(b, at(h, v, 0.07), at(h * 0.78, 0, 0.89), 0.094, denim, 6)
        shoulder = at(sign * 0.18, 0, 1.35)
        if cheer and sign > 0:
            elbow = at(sign * 0.33, 0.08, 1.58)
            hand = at(sign * 0.26, 0.16, 1.89)
        else:
            elbow = at(sign * 0.243, 0.09 + stance * sign, 1.075)
            hand = at(sign * 0.165, 0.316, 1.15 + sign * 0.08 + stance)
            if drink and sign > 0:
                hand = at(0.165, 0.313, 1.21)
            elif not drink and stance < -0.05:
                hand = at(sign * 0.217, 0.12, 0.82)
        beam(b, shoulder, elbow, 0.085, shirt)
        beam(b, elbow, hand, 0.057, skin if not cap else shirt)
        b.tube(hand, 0.066, 0.052, 0.1, skin, skin, 6, skin)
        if drink and sign > 0:
            cup(b, at(0.19, 0.39, 1.22))
    b.tube(
        at(0, 0, 0.74), 0.19, 0.235, 0.61 * tall, tuple(c * 0.52 for c in shirt[:3]) + (1.0,), shirt, 8, shirt
    )
    b.tube(at(0, 0, 1.34), 0.223, 0.088, 0.103 * tall, shirt, shirt, 8, skin)
    b.tube(at(0, 0.03, 1.415), 0.08, 0.124, 0.207 * tall, skin, skin, 7, skin)
    b.tube(at(0, 0.006, 1.59), 0.131, 0.092, 0.096 * tall, hair, hair, 7, hair)
    features(b, rng, lambda u, v, w: at(u, v + 0.03, w), yaw, skin, hair, 1.519)
    if rng.random() < 0.32:
        scarf = rng.choice([CRIMSON, GOLD, IRON, CREAM])
        b.tube(at(0, 0, 1.34), 0.176, 0.136, 0.098, scarf, scarf, 8, scarf)
        b.box(at(-0.079, 0.204, 0.974), (0.087, 0.063, 0.428), yaw, scarf)
        for j in range(3):
            b.box(at(-0.079, 0.238, 0.996 + j * 0.056), (0.088, 0.014, 0.03), yaw, SHADOW if j % 2 else CREAM)
    if cap:
        b.tube(at(0, 0.025, 1.62), 0.143, 0.094, 0.1 * tall, cap, cap, 8, cap)
        b.box(at(0, 0.14, 1.622), (0.189, 0.156, 0.022), yaw, cap)
    elif rng.random() < 0.24:
        b.box(at(0, -0.093, 1.301), (0.23, 0.094, 0.343), yaw, hair)


def cup(b, xyz):
    x, y, z = xyz
    amber = lin(0xDF8A25)
    b.tube(xyz, 0.039, 0.055, 0.158, amber, GOLD, 7)
    b.tube((x, y, z + 0.158), 0.055, 0.055, 0.027, CREAM, CREAM, 7, CREAM)


def bar(b, rng):
    steel = lin(0xA6B4C2)
    oak = lin(0x803D30)
    # An island with a brushed metal edge, a pair of staff lanes and three banks of taps.
    b.box((0, 0, FLOOR), (11.36, 1.07, 1.13), 0, oak)
    b.box((0, 0, FLOOR + 1.12), (11.53, 1.28, 0.097), 0, steel)
    counter = FLOOR + 1.217
    # A low brass gantry over the counter with a row of shaded pendant lights.
    for dx in (-5.45, 5.45):
        b.tube((dx, 0, counter), 0.073, 0.057, 2.22, IRON, GOLD, 8)
    beam(b, (-5.52, 0, counter + 2.22), (5.52, 0, counter + 2.22), 0.064, GOLD)
    for i in range(-3, 4):
        x = 1.52 * i
        b.tube((x, 0, counter + 1.74), 0.016, 0.016, 0.49, SHADOW, IRON, 5)
        b.tube((x, 0, counter + 1.58), 0.197, 0.183, 0.132, CREAM, GOLD, 10, CREAM)
        b.tube((x, 0, counter + 1.629), 0.282, 0.107, 0.21, CRIMSON, GOLD, 10, GOLD)
    for x in (-3.55, 0, 3.55):
        b.box((x, 0, counter), (0.83, 0.26, 0.33), 0, SHADOW)
        b.box((x, 0, counter + 0.33), (0.92, 0.29, 0.064), 0, steel)
        for dx in (-0.24, 0, 0.24):
            b.tube((x + dx, 0, counter + 0.39), 0.055, 0.032, 0.19, SHADOW, SHADOW, 6)
            b.tube((x + dx, 0, counter + 0.58), 0.057, 0.055, 0.08, GOLD, CREAM, 7, CREAM)
            beam(b, (x + dx, 0, counter + 0.32), (x + dx, 0.28, counter + 0.23), 0.031, steel)
        for i in range(4):
            cup(b, (x - 1.01 + 0.18 * i, 0.391, counter))
            b.tube(
                (x + 0.78, 0.38 * i - 0.56, counter), 0.067, 0.077, 0.235 + 0.095 * i, SHADOW, IRON, 8, CREAM
            )
        patron(b, rng, x - 0.34, -1.12, 0, SHADOW, CREAM)
        patron(b, rng, x + 1.4, 1.19, math.pi, CREAM)
    for y in (-4.4, 4.28):
        for i, x in enumerate((-22, -17.4, -12.6, -8.2, -4, 0.8, 5.4, 10.1, 15.2, 20.4)):
            cy = y + rng.uniform(-0.81, 0.8)
            b.tube((x, cy, FLOOR), 0.31, 0.23, 0.068, IRON, SHADOW, 9)
            b.tube((x, cy, FLOOR), 0.078, 0.058, 1.07, IRON, steel, 8)
            b.tube((x, cy, FLOOR + 1.065), 0.54, 0.54, 0.076, oak, oak, 12, lin(0xC5895D))
            for j in range(2 + i % 3):
                t = j * 1.74 + 0.52 * i
                cs, sn = math.cos(t), math.sin(t)
                cup(b, (x + 0.32 * cs, cy + 0.32 * sn, FLOOR + 1.141))
                patron(
                    b,
                    rng,
                    x + 0.793 * cs,
                    cy + 0.793 * sn,
                    t + math.pi / 2,
                    lin(0x974639) if i == 2 else None,
                    CREAM if i == 2 else None,
                )
    # Loose clusters around the tables. Leave a route on either side of the bar.
    for side in (-1, 1):
        for i in range(13):
            for j in range(4):
                patron(
                    b,
                    rng,
                    side * (8.7 + i * 1.31) + rng.uniform(-0.15, 0.15),
                    -1.53 + j * 0.99 + rng.uniform(-0.14, 0.14),
                    rng.uniform(0, math.tau),
                    drink=rng.random() < 0.29,
                )
        for i in range(-8, 9):
            if i in (-3, 4):
                continue
            for j in range(rng.randint(2, 4)):
                x = i * 2.93 + j * 0.74
                if abs(x) > 24:
                    continue
                patron(
                    b,
                    rng,
                    x,
                    side * (7.58 + rng.uniform(-0.2, 0.2)),
                    math.pi if side < 0 else 0,
                    cap=CREAM if i == 6 else None,
                    cheer=rng.random() < 0.4,
                )
        for i in range(-11, 12):
            t = i * 0.066
            patron(
                b,
                rng,
                side * (17.94 + 10.9 * math.cos(t)),
                10.9 * math.sin(t),
                -side * math.pi / 2 + t * side,
                cheer=rng.random() > 0.47,
                drink=i % 5 == 0,
            )
    for i in range(-21, 22):
        if 2 <= i <= 11 or -13 <= i <= -4:
            continue
        patron(
            b,
            rng,
            i * 0.819,
            -11.46,
            math.pi + rng.uniform(-0.3, 0.3),
            cap=GOLD if i % 7 == 0 else None,
            cheer=rng.random() < 0.25,
        )


def wheel(b, x, y, z):
    for i in range(16):
        a = math.tau * i / 16
        c = math.tau * (i + 1) / 16
        rim = (x + 0.33 * math.cos(a), y, z + 0.33 * math.sin(a))
        beam(b, rim, (x + 0.33 * math.cos(c), y, z + 0.33 * math.sin(c)), 0.028, SHADOW, 4)
        if i % 2 == 0:
            beam(b, rim, (x, y, z), 0.009, IRON, 3)


def workshops(b, rng):
    # Nine open cabins along the back straight. Spare wheels hang on alternating walls.
    timber = lin(0xA16A43)
    red = lin(0xD93635)
    blue = lin(0x2479C6)
    for i in range(10):
        x = (i - 4.5) * 3.03
        b.box((x, 10.35, FLOOR), (0.12, 2.38, 1.71), 0, timber)
        b.box((x, 10.35, FLOOR + 1.71), (0.16, 2.47, 0.071), 0, CREAM)
        b.box((x, 11.53, FLOOR), (0.17, 0.17, 2.05), 0, IRON)
        if i == 9:
            continue
        cx = x + 1.515
        top = FLOOR + 0.97
        colour = (blue, red, GOLD, CREAM)[i % 4]
        b.box((cx, 9.26, FLOOR), (3.02, 0.08, 1.62), 0, lin(0x604145))
        b.box((cx, 9.62, FLOOR), (2.7, 0.62, 0.97), 0, timber)
        b.box((cx, 9.64, top), (2.73, 0.68, 0.07), 0, CREAM)
        b.box((cx - 0.92, 9.65, top + 0.07), (0.53, 0.44, 0.31), 0, colour)
        b.box((cx - 0.92, 9.65, top + 0.29), (0.58, 0.48, 0.043), 0, SHADOW)
        b.box((cx, 11.54, FLOOR + 1.86), (3.02, 0.15, 0.19), 0, colour)
        b.box((cx, 9.34, FLOOR + 1.71), (2.4, 0.12, 0.09), 0, CREAM)
        if i % 2:
            wheel(b, cx - 0.58, 9.75, top + 0.79)
            beam(b, (cx - 0.58, 9.28, top + 1.09), (cx - 0.58, 9.8, top + 1.09), 0.022, IRON)
        patron(b, rng, cx + 0.81, 10.61, math.pi, SHADOW, colour)
        # Track bike on a service stand.
        y = 11.21
        centre = cx - 0.23
        for u in (-0.56, 0.56):
            wheel(b, centre + u, y, FLOOR + 0.4)
        for u, h, v, w in (
            (-0.56, 0.4, 0, 0.34),
            (-0.56, 0.4, -0.13, 0.87),
            (-0.13, 0.87, 0, 0.34),
            (-0.13, 0.87, 0.441, 0.87),
            (0.441, 0.87, 0, 0.34),
            (0.441, 0.87, 0.56, 0.4),
        ):
            beam(b, (centre + u, y, FLOOR + h), (centre + v, y, FLOOR + w), 0.027, colour, 5)
        b.box((centre - 0.14, y, FLOOR + 0.87), (0.21, 0.12, 0.07), 0, SHADOW)
        b.box((centre + 0.49, y, FLOOR + 0.86), (0.16, 0.38, 0.038), 0, SHADOW)
        beam(b, (centre, y, FLOOR), (centre, y, FLOOR + 0.35), 0.044, IRON)
    # Bell marshal and commissaires at the finish line.
    b.box((2.51, -11.07, FLOOR), (1.22, 1.49, 0.72), 0, SHADOW)
    patron(b, rng, 2.36, -11.22, math.pi, IRON, CREAM, cheer=True, floor=FLOOR + 0.72)
    b.box((6, -10.86, FLOOR), (5.4, 2.13, 0.66), 0, SHADOW)
    b.box((6, -11.73, FLOOR), (5.4, 0.43, 1.7), 0, lin(0x574239))
    b.box((6, -11.73, FLOOR + 1.69), (5.57, 0.61, 0.09), 0, CREAM)
    for x in (4.2, 5.8, 7.3):
        b.box((x, -11.73, FLOOR + 1.78), (0.55, 0.17, 0.38), 0, SHADOW)
        b.box((x, -11.64, FLOOR + 1.81), (0.42, 0.014, 0.3), 0, lin(0x9EC8DA))
        patron(b, rng, x, -11.03, math.pi, SHADOW, CREAM, floor=FLOOR + 0.66)


def scenery(k):
    b = Painted(k)
    planks(k, b)
    hall(b)
    grandstand(b, k.rng)
    bar(b, k.rng)
    workshops(b, k.rng)
    return {"laps": int(k.length // LAP), "efforts": 0}
