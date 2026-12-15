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
    commercial(art, road, 2625, 18, 0, 10, 14)
    commercial(art, road, 2749, 19, 0, 10, 10)
    commercial(art, road, 2650, -15.4, 0, 12, 16)
    commercial(art, road, 2729, -15.4, 0, 14, 19)
    # Stop's black blade faces the approaching cyclist.
    art.tube(road.pos(2660, 8.21, 0.14), 0.13, 0.092, 5.4, lin(0x242928), lin(0x404947), 8)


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
            if min(abs(d - 94), abs(d - 2687), abs(d - 5340)) < 38:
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
    # St Paul's Chapel.
    d, side, l = 5340, -1, -22
    stone = 0x977C70
    box(d, l, -0.32, 66, 28, 0.76, 0x71835F)
    box(d, l, 0.42, 31, 12, 10, stone)
    art.roof(road.pos(d, l, 10.4), 31, 12.4, 5, 0, lin(0x5E646A))
    facade(churches, d - 15.5, d + 15.5, l - side * 6.22, 0.47, 9.91, 0.5, 1)
    box(d, l - side * 8, 0.35, 14, 5, 0.44, 0xDAD1BA)
    for along in (-5, -1.65, 1.65, 5):
        art.tube(
            road.pos(d + along, l - side * 9.55, 0.78),
            0.39,
            0.30,
            7.95,
            lin(0xC8BEAC),
            lin(0xF3EBDC),
            10,
        )
    art.roof(road.pos(d, l - side * 7.5, 8.74), 14.8, 5.7, 2.2, math.pi / 2, lin(0xEEE4CD))
    box(d + 8, l, 10.42, 4.1, 4.1, 7.7, 0xBFAD93)
    art.tube(road.pos(d + 8, l, 18.1), 2.2, 1.6, 4.5, lin(0xB7A991), lin(0xD4C8AD), 8)
    art.tube(road.pos(d + 8, l, 22.55), 1.68, 0.075, 8.8, lin(0x948C7C), lin(0xB7AE99), 8)
    for j in range(-7, 8):
        box(d + j * 3.5, l - side * 9.9, 0.39, 0.56, 0.29, 0.94 + (j % 3) * 0.16, 0x858983)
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
