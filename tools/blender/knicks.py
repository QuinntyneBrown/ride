"""Broadway's fixed landmarks between Bowling Green and City Hall."""

import math
import sys

from worldkit import Painted, lin


def route(course, theme, bc):
    st = bc.stages(course["plan"])
    length = st[-1]["to"]
    mean = sum(s["level"] * (s["to"] - s["from"]) for s in st) / length
    spans = []
    z = 5
    for s in st:
        g = (s["level"] - mean) * 0.0028
        spans.append((s["from"], s["to"], z, g))
        z += g * (s["to"] - s["from"])
    rows = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        a, b, h, g = next((s for s in spans if d < s[1]), spans[-1])
        rows.append(
            {"x": d, "y": 0, "z": h + g * (max(a, min(b, d)) - a), "d": d, "h": 0, "k": 0, "g": g * 100}
        )
    return rows, st, length, mean, 0.28


def surface(r, st, length, col, theme):
    bc = sys.modules[type(r).__module__]
    street = bc.Builder("Road", "asphalt")
    street.colours = []
    for i in range(len(r.s) - 1):
        street.quad(r.at(i, -3.56, 0), r.at(i + 1, -3.56, 0), r.at(i + 1, 3.56, 0), r.at(i, 3.56, 0))
        street.colours.extend([lin(0x53555B)] * 4)
    street.build(col)


# Lower Broadway has two unlike, facing street walls. Keep the bays and all the
# reveals on a common transform, including at the bend in 26 Broadway.
def commercial(art, road, centre, lane, yaw, count, storeys, arches=False, width=4.95):
    side = 1 if lane > 0 else -1
    cs, sn = math.cos(yaw), math.sin(yaw)

    def point(x, y, h):
        return road.pos(centre + cs * x - sn * y * side, lane + sn * x + cs * y * side, h)

    def block(x, y, h, w, t, dy, colour):
        art.box(point(x, y, h), (w, t, dy), yaw, lin(colour))

    def pane(x, y, z, w, h, colour):
        a = x - w / 2
        b = x + w / 2
        if side < 0:
            a, b = b, a
        art.face([point(u, y, v) for u, v in ((a, z), (b, z), (b, z + h), (a, z + h))], (lin(colour),) * 4)

    length = width * count
    trim, stone, lead = 0xEADCC4, 0xC6B7A5, 0x34434C
    level = 12 if arches else 7.6
    roof = level + storeys * 3.6
    block(0, 5.2, -0.44, length + 0.08, 10.4, roof + 0.45, stone if arches else 0xD1BBA3)
    for h, dy, depth in (
        (0.16, 0.65, 0.43),
        (level - 0.8, 0.3, 0.48),
        (level - 0.25, 0.34, 0.71),
        (roof - 1.1, 0.39, 0.51),
        (roof - 0.3, 0.42, 0.91),
    ):
        block(0, -0.025, h, length + 0.28, depth * 2, dy, trim)
    for i in range(count):
        x = (i - (count - 1) * 0.5) * width
        pane(x, -0.08, 0.62, width * 0.76, 7.12 if arches else 5.67, lead)
        for k in (-1, 0, 1):
            block(x + k * width * 0.18, -0.13, 0.62, 0.075, 0.095, 6.4 if arches else 5.64, 0x827966)
        block(x, -0.1, 4.24, width * 0.79, 0.24, 0.16, 0xA7957D)
        if arches:
            # An arched transom with individual wedge-shaped blocks and radial bronze bars.
            radius = width * 0.377
            origin = point(x, -0.1, 7.55)
            for j in range(15):
                a = j * math.pi / 15
                b = (j + 1) * math.pi / 15

                def arc(t, r, off, x=x):
                    return point(x + r * math.cos(t), off, 7.55 + r * math.sin(t))

                art.face((origin, arc(a, radius, -0.1), arc(b, radius, -0.1)), (lin(0x41525D),) * 3)
                outer = radius + (0.56 if j == 7 else 0.35)
                hue = lin(trim if j % 3 else 0xD4C6B0)
                art.face(
                    (arc(a, radius, -0.24), arc(a, outer, -0.24), arc(b, outer, -0.24), arc(b, radius, -0.24)),
                    (hue,) * 4,
                )
                if j % 3 == 2:
                    art.face(
                        (arc(a, 0.1, -0.14), arc(a, radius, -0.14), arc(a + 0.045, radius, -0.14)),
                        (lin(0xAE9262),) * 3,
                    )
            for dx in (-width * 0.414, width * 0.414):
                pos = x + dx
                art.tube(point(pos, -0.24, 0.36), 0.25, 0.194, 7.02, lin(0x978773), lin(trim), 8)
                block(pos, -0.31, 7.31, 0.73, 0.75, 0.35, trim)
                block(pos, -0.24, 0.32, 0.68, 0.72, 0.98, stone)
        else:
            block(x, -0.24, 5.30, width * 0.94, 1.24, 0.17, 0x32473F)
            block(x, -0.83, 5.03, width * 0.94, 0.12, 0.3, 0x275348)
        # Glass sits just behind narrow limestone piers, alternating lit and dark interiors.
        for y in range(storeys):
            h = level + 0.43 + 3.6 * y
            color = [0x5F7481, 0x526772, 0x394953, 0x87949B, 0x67675F][
                (i * 7 + int(centre) + y * y * 3 + y * i) % 5
            ]
            for col in (-1, 0, 1):
                u = x + col * width * 0.28
                pane(u, -0.09, h, width * 0.212, 2.35, color)
                pane(u, -0.13, h + 0.68, width * 0.213, 0.095, 0xC8BDAE)
            block(x, -0.08, h - 0.24, width * 0.88, 0.46, 0.23, trim)
        if i:
            block(x - width * 0.5, -0.08, level, 0.21, 0.47, roof - level, 0xE1D1B8)


def ironwork(art, road, d, lane, length, step=0.22, base=0.15):
    for h, w, depth, c in (
        (0, 0.54, 0.44, 0x827665),
        (0.51, 0.13, 0.13, 0x293431),
        (1.65, 0.095, 0.12, 0x303D38),
        (1.84, 0.082, 0.11, 0x3B4A42),
    ):
        art.box(road.pos(d, lane, base + h), (length, depth, w), 0, lin(c))
    for i in range(round(length / step) + 1):
        x = d - length * 0.5 + i * step
        heavy = i % 14 == 0
        r = 0.106 if heavy else 0.026
        art.tube(
            road.pos(x, lane, base + 0.48),
            r,
            r,
            1.69 if heavy else 1.52,
            lin(0x151D1C),
            lin(0x424C47),
            6 if heavy else 4,
        )
        if heavy:
            art.tube(road.pos(x, lane, base + 2.14), 0.15, 0.07, 0.25, lin(0x584839), lin(0xC19D52), 6)


def linden(art, road, d, lane, h):
    # Split crowns leave daylight between trunks and bring the raised park surface into view.
    art.tube(road.pos(d, lane, 0.16), 0.27, 0.113, h * 0.71, lin(0x4A372E), lin(0x72584A), 8)
    for i, (dx, dy, a, r) in enumerate(
        ((-1.65, 0.42, 0.56, 0.29), (0.8, -0.49, 0.52, 0.31), (0.5, 0.57, 0.64, 0.30), (0, 0, 0.79, 0.22))
    ):
        c = [0x40694B, 0x588044, 0x699244, 0x7DA04C][i]
        size = r * h
        art.tube(
            road.pos(d + dx, lane + dy, h * a - 0.88), size * 0.5, size, size * 0.78, lin(0x204333), lin(c), 9
        )
        art.tube(
            road.pos(d + dx, lane + dy, h * a - 0.88 + size * 0.78),
            size,
            0.31 * size,
            size * 0.61,
            lin(c),
            lin(0x91AB5B),
            9,
        )


def bowling_green(art, road, ell):
    commercial(art, road, 98, 23.6, 0, 5, 10, True)
    commercial(art, road, 130.5, 18.5, 0, 8, 14)
    commercial(art, road, 123.3, -14.25, 0, 10, 15)
    for x, y, a in ((95.5, -14.75, 0.17), (89.98, -16.8, 0.55), (85.49, -20.56, 0.84), (82.63, -25.36, 1.18)):
        commercial(art, road, x, y, a, 1, 15, width=5.94)
    commercial(art, road, 71.5, -18.5, 0, 4, 11)
    commercial(art, road, 67, 18.7, 0, 6, 12)
    art.box(road.pos(96, 16.3, 0.06), (40, 14.1, 0.24), 0, lin(0x718957))
    art.box(road.pos(94, 11.5, 0.165), (13, 5.62, 0.20), 0, lin(0x928879))
    # Individual New York cobbles, with thin staggered mortar joints.
    for j in range(12):
        for i in range(27):
            color = (0xBAA997, 0xBFB6AC, 0x9D9993, 0xAA9C8F)[(i * i + j * 7 + i * j) % 4]
            art.box(
                road.pos(87.48 + i * 0.481 + 0.24 * (j % 2), 8.93 + j * 0.45, 0.342),
                (0.46, 0.438, 0.073),
                0,
                lin(color),
            )
    ironwork(art, road, 98, 14.52, 41, base=0.29)
    for d, lane, h in ((80, 18, 8.6), (86, 16.5, 7.3), (99.5, 17, 7.9), (107, 16.4, 9), (114, 16.8, 8.1)):
        linden(art, road, d, lane, h)
    # Hoist and finial. The display cloth meets this pole at 5.75 metres.
    art.tube(road.pos(98.4, 12.5, 0.35), 0.084, 0.046, 6.64, lin(0x575140), lin(0xB3AA9E), 8)
    ell(98.4, 12.5, 7.04, 0.126, 0.126, 0.126, 0xD6AD53)
    ell(94, 11.5, 0.417, 2.68, 1.1, 0.019, 0x655D56)

    def bull(*args):
        ell(*args, sculpt=True)

    bronze, polish, dark = 0x886148, 0xB98C62, 0x44362C
    bull(103, -7.7, 1.77, 1.93, 0.73, 0.74, bronze)
    bull(101.9, -7.7, 2.06, 1.03, 0.9, 0.73, bronze)
    bull(101.44, -7.7, 1.83, 0.76, 0.68, 0.66, bronze)
    bull(100.97, -7.7, 1.54, 0.73, 0.55, 0.56, polish)
    bull(100.43, -7.7, 1.29, 0.46, 0.43, 0.29, bronze)
    bull(100.26, -7.7, 1.18, 0.21, 0.44, 0.135, dark)
    for side in (-1, 1):
        bull(104.31, -7.7 + side * 0.31, 1.68, 0.68, 0.49, 0.74, bronze)
        bull(101.98, -7.7 + side * 0.5, 1.62, 0.59, 0.34, 0.59, bronze)
        for d, reach in ((101.83, -0.37), (104.45, 0.28)):
            lane = -7.7 + side * 0.54
            dx = reach + side * 0.18
            bull(d, lane, 1.24, 0.256, 0.183, 0.51, bronze)
            bull(d + dx * 0.51, lane, 0.931, 0.225, 0.169, 0.24, polish)
            bull(d + dx * 0.78, lane, 0.706, 0.129, 0.13, 0.25, bronze)
            bull(d + dx - 0.075, lane, 0.548, 0.234, 0.16, 0.126, dark)
        bull(100.75, -7.7 + side * 0.48, 1.68, 0.14, 0.088, 0.108, dark)
        bull(100.71, -7.7 + side * 0.54, 1.70, 0.049, 0.034, 0.04, polish)
        bull(101.19, -7.7 + side * 0.54, 1.81, 0.188, 0.255, 0.101, bronze)
        bull(100.04, -7.7 + side * 0.24, 1.32, 0.072, 0.094, 0.059, dark)
        for j in range(13):
            t = j / 12
            bull(
                100.92 - 0.64 * t,
                -7.7 + side * (0.39 + 0.72 * t),
                1.94 - 0.35 * t + 0.79 * t * t,
                0.18 - 0.147 * t,
                0.19 - 0.148 * t,
                0.178 - 0.123 * t,
                polish,
            )
    for j in range(16):
        t = j / 15
        bull(
            104.74 + 0.61 * math.sin(t * math.pi), -7.8 - 0.32 * t, 1.99 + 1.02 * t, 0.095, 0.081, 0.127, bronze
        )
    bull(104.7, -8.12, 3, 0.218, 0.123, 0.165, bronze)


def trinity(art, road):
    # Viewed on the diagonal from Broadway into Wall Street. The local y axis
    # runs up the nave from the bronze doors. Recesses and buttresses turn together.
    d = 2687
    angle = -0.88
    cs, sn = math.cos(angle), math.sin(angle)
    stone, edge, brown, glass, metal = 0x986E58, 0xC29D7E, 0x6E503E, 0x33414A, 0x61726B

    def point(x, y, h):
        return road.pos(d + cs * x - sn * y, 22.4 + sn * x + cs * y, h)

    def block(x, y, h, w, t, r, col):
        art.box(point(x, y, h), (w, t, r), angle, lin(col))

    def panel(y, pts, col):
        art.face([point(u, y, v) for u, v in pts], (lin(col),) * len(pts))

    def lancet(x, y, h, w, r):
        for index, col in enumerate((edge, brown, glass)):
            b = y - 0.045 * index
            a = x - w / 2 + 0.123 * index
            end = 2 * x - a
            floor = h + 0.1 * index
            shoulder = h + r - w * 0.48 - 0.04 * index
            panel(b, ((a, floor), (end, floor), (end, shoulder), (a, shoulder)), col)
            panel(b, ((a, shoulder), (end, shoulder), (x, h + r - 0.116 * index)), col)
        for side in (-1, 1):
            block(x + w * 0.14 * side, y - 0.12, h + 0.22, 0.065, 0.085, r - w * 0.52 - 0.27, edge)
        block(x, y - 0.13, h + r * 0.46, w - 0.42, 0.07, 0.083, edge)
        block(x, y - 0.14, h - 0.17, w + 0.12, 0.34, 0.2, edge)

    # Broad nave, narrower, darker sanctuary roof and a squat central front tower.
    block(0, 9, 0.14, 17, 31, 0.62, 0x918676)
    block(0, 9.9, 0.73, 15.9, 22.6, 9.98, stone)
    art.roof(point(0, 9.9, 10.68), 23, 16.3, 3.91, angle + math.pi / 2, lin(0x454C50))
    for x in (-5.78, 5.78):
        lancet(x, -1.26, 2.15, 2.28, 7.24)
    for side in (-1, 1):
        for x in (4.26, 7.58):
            block(side * x, -1.53, 0.62, 0.71, 0.81, 10.17, brown)
            for h in (1.13, 4.06, 7.24, 10.33):
                block(side * x, -1.5, h, 0.89, 1.16, 0.18, edge)
            art.tube(point(side * x, -1.53, 10.79), 0.45, 0.035, 2.87, lin(brown), lin(edge), 6)
        for j in range(7):
            block(side * 8.01, 0.25 + j * 3.35, 0.7, 0.68, 0.65, 9.94, brown)
            block(side * 8.24, 0.25 + j * 3.35, 9.71, 0.47, 0.78, 0.25, edge)
    block(0, 0, 0.64, 7.22, 7.22, 19.63, stone)
    for h in (1.14, 10.78, 16.42, 19.98):
        block(0, 0, h, 7.65, 7.58, 0.32, edge)
    for side in (-1, 1):
        for face in (-1, 1):
            x, y = 3.26 * side, 3.29 * face
            block(x, y, 0.71, 1.06, 1.25, 19.91, brown)
            for h in (3, 6.88, 10.45, 16.33, 20.15):
                block(x, y, h, 1.22, 1.41, 0.24, edge)
            art.tube(point(x, y, 20.53), 0.72, 0.52, 1.14, lin(brown), lin(edge), 8)
            art.tube(point(x, y, 21.63), 0.61, 0.03, 3.08, lin(brown), lin(stone), 8)
    # Inset portal, two leaves divided into rectangular bronze reliefs.
    lancet(0, -3.72, 1, 4.74, 9.36)
    for x in (-0.79, 0.79):
        block(x, -3.89, 0.64, 1.52, 0.19, 4.76, metal)
        for k in range(4):
            block(x, -4.02, 0.93 + k * 1.06, 1.25, 0.11, 0.86, 0x38493F)
            block(x, -4.11, 1.07 + k * 1.06, 0.91, 0.1, 0.56, 0x787257)
    for x in (-1.59, 0, 1.59):
        lancet(x, -3.74, 17.08, 1.31, 2.56)
    for i in range(3):
        art.tube(
            point(0, 0, 20.28 + i * 0.68), 3.87 - i * 0.33, 3.81 - i * 0.33, 0.72, lin(brown), lin(edge), 8
        )
    for i in range(8):
        h = i * 1.35
        art.tube(point(0, 0, 22.28 + h), 3.19 - i * 0.39, 2.76 - i * 0.39, 1.39, lin(brown), lin(stone), 8)
    block(0, 0, 32.92, 0.14, 0.14, 1.77, 0xD3AB54)
    block(0, 0, 33.97, 1.07, 0.14, 0.15, 0xD3AB54)
    # Raised plots to either side of the entrance.
    for sign in (-1, 1):
        centre = d + sign * 20
        art.box(road.pos(centre, 24.9, 0.11), (41, 24, 0.39), 0, lin(0x687D4E))
        ironwork(art, road, d + sign * 22, 12.5, 33, base=0.1)
        for j in range(8):
            q = d + sign * (10 + j * 3.62)
            for depth in (14.74, 17.36):
                art.box(road.pos(q, depth, 0.48), (0.67, 0.29, 0.82 + j % 3 * 0.231), 0, lin(0xB2A899))
        for j in range(3):
            linden(art, road, d + sign * (22.1 + j * 9.1), 16.12, 7.5 + j)
    commercial(art, road, 2643, 52, 0, 18, 11)
    commercial(art, road, 2733, 57, 0, 19, 13)
    commercial(art, road, 2625, 18, 0, 10, 14)
    commercial(art, road, 2749, 19, 0, 10, 10)
    commercial(art, road, 2650, -15.4, 0, 12, 16)
    commercial(art, road, 2729, -15.4, 0, 14, 19)
    # Stop's black blade faces the approaching cyclist.
    art.tube(road.pos(2660, 8.21, 0.14), 0.13, 0.092, 5.4, lin(0x242928), lin(0x404947), 8)


def chapel(art, road, churches):
    # A diagonal forecourt opens onto the Fulton Street portico. In contrast to Trinity
    # the belfry is on the far end of the nave, set back from the pediment.
    d, lane, angle = 5300, -23, 0.94
    cs, sn = math.cos(angle), math.sin(angle)
    ash, trim, stone, dark, copper = 0x88746C, 0xFFF0D5, 0xD4BB9D, 0x47423F, 0x7B837B

    def at(x, y, z):
        return road.pos(d + cs * x + sn * y, lane + sn * x - cs * y, z)

    def block(x, y, z, w, b, h, c):
        art.box(at(x, y, z), (w, b, h), angle, lin(c))

    def cornice(y, z, w, b, c):
        block(0, y, z, w, b, 0.17, c)
        block(0, y, z + 0.17, w + 0.27, b + 0.27, 0.19, trim)

    def column(x, y, z, r, h, c):
        art.tube(at(x, y, z), r, r * 0.82, h, lin(c), lin(trim), 14)
        for t, scale in ((0, 1.4), (0.22, 1.2), (h - 0.32, 1.05), (h - 0.16, 1.48)):
            art.tube(at(x, y, z + t), r * scale, r * scale, 0.18, lin(c), lin(trim), 14, lin(c))

    # We keep the cast-iron enclosure and marker stones on raised plots clear of the path.
    art.box(road.pos(d, -25, 0.05), (72, 30, 0.32), 0, lin(0x738355))
    for sign in (-1, 1):
        centre = d + sign * 20
        ironwork(art, road, centre, -11.67, 24, base=0.13)
        for j in range(7):
            q = d + sign * (11 + j * 3.38)
            for depth in (-13.2, -15.5):
                art.box(road.pos(q, depth, 0.36), (0.73, 0.24, 0.72 + (j % 3) * 0.18), 0, lin(0xABA799))
        for j in range(3):
            linden(art, road, d + sign * (19.1 + 7.6 * j), -20.91, 8.1 + 0.9 * j)
    block(0, 8, 0.29, 19.18, 29.1, 0.74, stone)
    block(0, 10, 0.96, 18.35, 20.01, 9.45, ash)
    # Reuse the longitudinal stained glass study on the street-facing flank.
    width = 19.45
    vertices = [at(9.21, y, z) for y, z in ((0.23, 1.11), (width, 1.11), (width, 10.02), (0.23, 10.02))]
    churches.faces.append(tuple(churches.v(v) for v in vertices))
    churches.colours.extend([(1, 1, 1, 1)] * 4)
    churches.uvs.extend(((0.5, 0), (1, 0), (1, 1), (0.5, 1)))
    for x in (-9.26, 9.26):
        for j in range(6):
            block(x, 4 * j, 0.91, 0.38, 0.61, 9.34, stone)
    for x in (-6.86, 6.86, -3.56, 3.56, 0):
        door = x == 0
        w = 3.32 if door else 1.94
        h = 1.32 if door else 3.84
        block(x, -0.18, h, w + 0.46, 0.47, 8.42 - h, stone)
        block(x, -0.44, h + 0.11, w, 0.12, 8.11 - h, 0x483731 if door else 0x414446)
        for j in (-1, 1):
            block(x + j * w * 0.24, -0.53, h + 0.18, w * 0.433, 0.11, 7.87 - h, 0x73553E if door else 0x586E79)
        for j in range(3):
            block(x, -0.604, h + 1.09 + j * (8 - h) / 3, w, 0.08, 0.104, stone)
    for i in range(5):
        block(0, -6.3 + 0.39 * i, 0.31, 14.24, 0.44, 0.23 + i * 0.18, stone)
    block(0, -2.56, 0.32, 14.42, 4.12, 1.02, stone)
    for x in (-5.94, -1.96, 1.96, 5.94):
        block(x, -4.02, 1.34, 1.51, 1.59, 0.37, stone)
        column(x, -4.02, 1.69, 0.552, 7.86, 0xEDDDC0)
        block(x, -4.02, 9.36, 1.65, 1.59, 0.22, trim)
    block(0, -2.33, 9.54, 14.77, 5.22, 1.13, stone)
    cornice(10, 10.2, 18.8, 20.64, stone)
    cornice(-2.33, 10.39, 15.23, 5.82, stone)
    art.roof(at(0, 10, 10.57), 20.99, 19.21, 3.31, angle + math.pi / 2, lin(0x474342))
    art.roof(at(0, -2.45, 10.73), 6.08, 15.65, 3.25, angle + math.pi / 2, lin(trim))
    art.face([at(x, -5.57, z) for x, z in ((-6.43, 10.95), (0, 13.68), (6.43, 10.95))], (lin(0xCBB69A),) * 3)
    # Memorial on a plinth in front of the pediment.
    block(0, -6.34, 1.2, 1.9, 1.03, 1.24, 0xD9C7AE)
    block(0, -6.34, 2.4, 1.41, 0.87, 2.11, trim)
    art.tube(at(0, -6.34, 4.47), 0.8, 0.08, 1.96, lin(stone), lin(trim), 4)
    # Pale clock drum, open colonnade, finial and the weather vane's wing.
    block(0, 15, 12.47, 5.74, 5.74, 10.89, trim)
    for z in (13.04, 18.89, 23.25):
        cornice(15, z, 6, 6, stone)
    for j in range(8):
        a = math.tau * j / 8
        column(math.cos(a) * 2.38, 15 + math.sin(a) * 2.38, 23.61, 0.217, 5.37, stone)
    art.tube(at(0, 15, 23.58), 1.93, 1.93, 5.32, lin(0x62544B), lin(0x946959), 8)
    for z, r, h, c in ((28.80, 2.97, 0.45, trim), (29.25, 2.69, 1.37, stone), (30.62, 2.34, 0.42, trim)):
        art.tube(at(0, 15, z), r, r - 0.15, h, lin(stone), lin(c), 8, lin(c))
    art.tube(at(0, 15, 31.00), 2.31, 0.061, 8.89, lin(copper), lin(0xC9BDA5), 8)
    block(0, 15, 39.80, 0.095, 0.1, 1.45, 0xBD9251)
    block(0, 15, 40.86, 1.2, 0.1, 0.37, 0xDFA54D)
    # Fulton Street and the blue honorary Champions Way blade share a mast.
    art.tube(road.pos(5289, -8.51, 0.16), 0.12, 0.084, 6.93, lin(dark), lin(0xA8A39C), 9)
    for z in (4, 4.82):
        art.box(road.pos(5289, -7.07, z), (0.21, 3.19, 0.72), 0, lin(dark))
    for j in range(8):
        q = 5274 + j * 3.39
        art.box(road.pos(q, -9.23, 0.151), (0.46, 2.33, 0.062), 0, lin(0x99714A))
        art.box(road.pos(q, -9.23, 0.216), (0.096, 1.93, 0.017), 0, lin(0xD5B06F))
    commercial(art, road, 5307, 14.91, 0, 18, 10)
    commercial(art, road, 5267, -42, 0, 10, 13)
    commercial(art, road, 5313, -60, 0, 12, 9)
    commercial(art, road, 5352, -43, 0, 9, 15)
    for centre in (5242, 5361):
        commercial(art, road, centre, -15.7, 0, 9, 14)


def civic_park(art, road, ell):
    # The off-axis park between City Hall and the skyline. Black candelabra carry
    # four globes each above the contrasting bands of the granite fountain.
    dark, gold, milk = 0x24302F, 0xC59C5A, 0xF1E5C5
    d, lane = 6710, 15.45

    def slab(q, l, z, w, r, h, c):
        art.box(road.pos(q, l, z), (w, r, h), 0, lin(c))

    def drum(z, base, top, h, c, cap):
        art.tube(road.pos(d, lane, z), base, top, h, lin(c), lin(cap), 40, lin(cap))

    for sign in (-1, 1):
        slab(d, sign * 28, 0.096, 94, 34, 0.107, 0x78924E)
        for i in range(3):
            slab(d, sign * (11.5 + i * 1.16), 0.16, 37, 1.12, 0.042, 0xB7977C)
        for i in (-1, 1):
            for j in range(5):
                linden(art, road, d + i * (15 + j * 7.6), sign * (14 + j % 2 * 4), 7.4 + j * 0.54)
            ironwork(art, road, d + i * 27.38, sign * 11.78, 28.55)
        for j in range(7):
            k = j - 3
            if sign < 0 and abs(k) < 2:
                continue
            linden(art, road, d + k * 7.45, sign * (26.3 + 3 * (j % 3)), 11 + (j % 3))
    drum(0.09, 7.34, 7.31, 0.16, 0xAE9F8F, 0xCCBEAD)
    drum(0.242, 6.92, 6.83, 0.133, 0x927160, 0xBEB4A6)
    drum(0.38, 5.78, 5.56, 0.18, 0xBEA489, 0xCA9E83)
    drum(0.56, 5.42, 5.46, 0.38, 0x705452, 0xC2916A)
    drum(0.93, 5.58, 5.61, 0.17, 0xB68C74, 0xE4C4A2)
    drum(1.09, 5.27, 5.26, 0.1, 0x94CEDE, 0x669DAB)
    drum(1.18, 1.91, 1.77, 0.37, 0x60474A, 0xBE8760)
    drum(1.55, 1.17, 0.73, 1.04, 0x3B554A, 0x627565)
    drum(2.54, 0.91, 2.37, 0.57, 0x37413D, 0x5E7B6D)
    drum(3.1, 2.44, 2.44, 0.14, 0xA58758, 0x86B7B9)
    drum(3.21, 0.52, 0.23, 1.53, 0x30463F, 0x658575)
    drum(4.71, 0.36, 1.11, 0.32, 0x32483B, 0x729282)
    drum(5.02, 1.17, 1.17, 0.09, gold, 0xA2D6D9)
    drum(5.11, 0.23, 0.15, 0.43, 0x354139, gold)
    for j in range(4):
        a = j * math.pi / 2 + 0.14
        q = d + 6.22 * math.cos(a)
        l = lane + 6.22 * math.sin(a)
        for z, r0, r1, h, c in (
            (0.18, 0.66, 0.5, 0.52, dark),
            (0.7, 0.43, 0.37, 0.79, dark),
            (1.49, 0.39, 0.37, 0.13, gold),
            (1.61, 0.21, 0.13, 2.77, dark),
            (4.35, 0.26, 0.23, 0.18, gold),
            (4.5, 0.14, 0.1, 1.37, dark),
        ):
            art.tube(road.pos(q, l, z), r0, r1, h, lin(dark), lin(c), 12, lin(c))
        for k in range(4):
            t = k * math.tau / 3
            z = 4.61 if k < 3 else 5.87
            radius = 0.64 if k < 3 else 0
            x = q + radius * math.cos(t)
            y = l + radius * math.sin(t)
            if k < 3:
                art.box(road.pos((x + q) / 2, (y + l) / 2, z - 0.19), (0.74, 0.11, 0.13), t, lin(dark))
            art.tube(road.pos(x, y, z - 0.17), 0.105, 0.26, 0.29, lin(dark), lin(gold), 8)
            ell(x, y, z + 0.32, 0.211, 0.211, 0.269, milk)
    for s in (-1, 1):
        for i in (-1, 1):
            q = d + (17.91 if i > 0 else -24.62)
            lane = s * 9.12
            art.tube(road.pos(q, lane, 0.15), 0.1, 0.07, 6.74, lin(dark), lin(gold), 10)
            slab(q + 0.04, lane, 4.11, 0.1, 1.82, 2.52, 0xE17123)
            slab(q - 0.035, lane + 0.32, 4.11, 0.08, 1.14, 2.52, 0x104895)
            for k in (-1, 1):
                slab(q - 0.098, lane, 5.22 + k * 0.92, 0.035, 1.82, 0.11, milk)
    commercial(art, road, d + 8, 51, 0, 17, 9)
    city_hall(art, road, d + 35, -35)
    commercial(art, road, d + 74, 19.63, 0, 11, 10)
    commercial(art, road, d + 86, -18.36, 0, 8, 9)
    # A low run of shopfronts allows the Woolworth Building to clear
    # the roofline. Narrower blocks recede toward the finish.
    for j in range(5):
        q = d + 129.25 + 52.1 * j
        for side in (-1, 1):
            commercial(art, road, q, (14.76 + j % 3 * 1.71) * side, 0, 10, 5 + (j * 3 + side) % 6, False, 5.19)
        for k in (-1, 1):
            linden(art, road, q + 21.68, k * 12.45, 7.1 + j % 3)
    commercial(art, road, d - 61, 22, 0, 9, 14)
    commercial(art, road, d - 61, -17, 0, 10, 17, True)


def city_hall(art, road, d, lane):
    # Low paired wings and a compact lantern, separate from the tall green
    # Woolworth roof at the far end of the view.
    angle = 0.72
    cs, sn = math.cos(angle), math.sin(angle)
    ash, cream, window, trim = 0xDAD0BB, 0xF8EBCE, 0x495C61, 0xB49D82

    def point(x, y, z):
        return road.pos(d + cs * x + sn * y, lane + sn * x - cs * y, z)

    def wall(x, y, z, w, b, h, c):
        art.box(point(x, y, z), (w, b, h), angle, lin(c))

    for centre, width, front, bays in ((-23, 14, 0, 4), (23, 14, 0, 4), (0, 32, 4, 9)):
        wall(centre, front + 6.1, -0.13, width, 12.24, 13.68, ash)
        for z in (1.6, 6.35, 12.62, 13.54):
            wall(centre, front - 0.28, z, width + 0.38, 0.64, 0.28, cream)
        for j in range(bays):
            x = centre + width * ((j + 0.5) / bays - 0.5)
            for z in (2.51, 7.43):
                wall(x, front - 0.09, z, 1.55, 0.31, 3.31, window)
                wall(x, front - 0.29, z - 0.16, 1.91, 0.44, 0.15, trim)
                wall(x, front - 0.32, z + 2.47, 1.49, 0.09, 0.12, cream)
                wall(x, front - 0.32, z, 0.095, 0.1, 3.4, cream)
                wall(x, front - 0.31, z + 3.32, 2.01, 0.48, 0.22, cream)
            wall(x, front, 13.54, 0.58, 0.61, 1.41, trim)
        wall(centre, front, 14.77, width + 0.24, 0.65, 0.21, cream)
    for i in range(7):
        wall(0, -3.61 + i * 0.63, 0.16, 14.21, 0.71, 0.21 + i * 0.221, ash)
    for x in (-6.33, -3.91, -1.28, 1.28, 3.91, 6.33):
        wall(x, 0.84, 1.52, 1.35, 1.35, 0.65, cream)
        art.tube(point(x, 0.84, 2.15), 0.52, 0.4, 10.65, lin(ash), lin(cream), 12)
        wall(x, 0.84, 12.74, 1.27, 1.31, 0.37, cream)
    wall(0, 2.28, 13, 15.38, 5.33, 1.44, cream)
    art.roof(point(0, 2.27, 14.43), 5.75, 15.58, 2.27, angle + math.pi / 2, lin(ash))
    for z, r, b, h, c in (
        (13.16, 3.56, 3.52, 4.69, trim),
        (17.84, 3.79, 3.84, 0.33, ash),
        (18.18, 2.36, 2.29, 3.64, window),
        (21.82, 3.33, 3.31, 0.34, cream),
        (22.14, 3.42, 2.68, 1.74, 0x577164),
        (23.86, 2.71, 0.43, 1.45, 0x648878),
        (25.25, 0.41, 0.13, 1.92, trim),
    ):
        art.tube(point(0, 7, z), r, b, h, lin(c), lin(c), 12, lin(c))
    for j in range(12):
        a = j * math.tau / 12
        art.tube(
            point(2.78 * math.cos(a), 7 + 2.78 * math.sin(a), 18.16), 0.21, 0.19, 3.72, lin(ash), lin(cream), 8
        )


def scenery(k):
    art = Painted(k)
    road = k.road

    def atlas(name):
        b = type(k.B["terrain"])(name, "terrain")
        b.colours = []
        b.uvs = []
        k.B[name] = b
        return b

    fans = atlas("BroadwayFans")
    churches = atlas("BroadwayChurches")
    sculpture = type(k.B["terrain"])("ChargingBull", "terrain")
    sculpture.colours = []
    k.B["ChargingBull"] = sculpture
    bronzeArt = Painted(k, "ChargingBull")

    def facade(batch, a, b, lane, z, h, u, v):
        left, right = (a, b) if lane < 0 else (b, a)
        coords = [road.pos(d, lane, y) for d, y in ((left, z), (right, z), (right, z + h), (left, z + h))]
        batch.faces.append(tuple(batch.v(q) for q in coords))
        batch.colours.extend([(1, 1, 1, 1)] * 4)
        batch.uvs.extend(((u, 0), (v, 0), (v, 1), (u, 1)))

    for d in range(-30, 7070, 13):
        for side in (-1, 1):
            if min(abs(d - 94), abs(d - 2687), abs(d - 5300), abs(d - 6710)) < 38:
                continue
            # Correct the mirrored signs and preserve the atlas's 3:1 aspect ratio.
            offset = (d % 5) * 1.17
            facade(fans, d + offset, d + offset + 6.63, side * 8.92, 0.146, 2.21, 1, 0)

    def box(d, lane, z, w, depth, high, c):
        art.box(road.pos(d, lane, z), (w, depth, high), 0, lin(c))

    def ell(d, lane, z, rx, ry, rz, colour, sculpt=False):
        angle = -0.115 if sculpt else 0
        if sculpt:
            dx = (d - 103) * 1.16
            dy = (lane + 7.7) * 1.26
            rx *= 1.16
            ry *= 1.26
            rz *= 1.14
            z = 0.415 + (z - 0.415) * 1.14
            d, lane = (
                94 + dx * math.cos(angle) - dy * math.sin(angle),
                11.5 + dx * math.sin(angle) + dy * math.cos(angle),
            )
        draw = bronzeArt if sculpt else art
        origin = road.pos(d, lane, z)
        last = None
        for tier in range(9):
            t = -math.pi / 2 + tier * math.pi / 8
            rim = []
            for a in range(16):
                u = rx * math.cos(a * math.tau / 16) * math.cos(t)
                v = ry * math.sin(a * math.tau / 16) * math.cos(t)
                rim.append(
                    (
                        origin[0] + u * math.cos(angle) - v * math.sin(angle),
                        origin[1] + u * math.sin(angle) + v * math.cos(angle),
                        origin[2] + rz * math.sin(t),
                    )
                )
            if last:
                for j in range(16):
                    n = (j + 1) % 16
                    c = lin(colour)
                    shade = 0.71 + 0.25 * tier / 8
                    draw.face(
                        (last[j], last[n], rim[n], rim[j]),
                        ((c[0] * shade, c[1] * shade, c[2] * shade, 1),) * 2 + (c, c),
                    )
            last = rim

    bowling_green(art, road, ell)
    trinity(art, road)
    chapel(art, road, churches)
    civic_park(art, road, ell)
    # Curbside bronze plaques sunk into the granite and pedestrian signals.
    for i, d in enumerate(range(40, 7010, 27)):
        side = 1 if i % 2 else -1
        box(d, side * 8.17, 0.158, 1.65, 0.57, 0.039, 0x84765B)
        for j in range(3):
            box(d, side * (8.02 + j * 0.11), 0.199, 1.28 - j * 0.17, 0.024, 0.01, 0xC2AD7F)
    for d in range(225, 7000, 236):
        side = -1 if d % 2 else 1
        art.tube(road.pos(d, side * 8.4, 0.15), 0.12, 0.08, 6.7, lin(0x626D71), lin(0x929B9A), 9)
        box(d, side * 5.7, 6.6, 0.095, 5.5, 0.097, 0x808A8F)
        for off in (2.95, 5.7):
            box(d, side * off, 5.56, 0.43, 0.35, 1.07, 0xC09746)
            for j, c in enumerate((0x749B78, 0x817648, 0x8A4D46)):
                ell(d - 0.23, side * off, 5.76 + j * 0.31, 0.07, 0.126, 0.126, c)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "surface_builder": surface,
    "road_half_width": 3.55,
    "terrain": {"rise": 0},
    "land": {"low": 0x858785, "mid": 0x989A97, "high": 0x8C918D, "rock": 0x808181},
    "sky": [0xCED8E0, 0xC0D5E6, 0xAACCE4, 0x8DB7DB, 0x72A2D0],
    "haze": 0xBFCBD6,
    "light": [0xFFF1DC, 2],
    "fill": [0xB3C8DB, 0x87847D],
    "sun_altitude": 0.66,
    "sun_azimuth": -2.8,
}
