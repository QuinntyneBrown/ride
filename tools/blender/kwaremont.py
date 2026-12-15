"""The 2.2 km Oude Kwaremont drag, Kwaremontplein and the roadside VIP village."""

import bisect
import itertools
import math
import sys

from bondi import beam, words
from iten_landmarks import picture, pictured
from worldkit import Painted, lin, smooth


def heading(d):
    return (
        0.14 * math.sin(d / 480)
        + 0.17 * math.cos(d / 199)
        + 0.63 * (smooth(13200, 13510, d) - smooth(13660, 13910, d))
        - 0.58 * (smooth(14330, 14570, d) - smooth(14760, 14960, d))
    )


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length
    x = y = 0
    z = 63
    rows = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        stage = next((s for s in stages if d < s["to"]), stages[-1])
        grade = (stage["level"] - mean) * 0.0055
        if 12800 <= d < 15000:
            grade = (
                0.033
                + 0.012 * (stage["level"] - 19)
                + 0.056 * smooth(13280, 13495, d) * (1 - smooth(13660, 13830, d))
            )
        if d < 0 or d >= length:
            grade = 0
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
        z += grade * bc.STEP
        x += bc.STEP * math.cos(heading(d + bc.STEP / 2))
        y += bc.STEP * math.sin(heading(d + bc.STEP / 2))
    return rows, stages, length, mean, 0.55


def surface(r, st, length, col, theme):
    bc = sys.modules[type(r).__module__]
    setts = bc.Builder("KwaremontSetts", "terrain")
    setts.colours = []
    setts.uvs = []
    channels = bc.Builder("KwaremontGutters", "terrain")
    channels.colours = []

    def edge(i, lane):
        crown = 0.09 * (1 - (lane / 3.05) ** 2)
        return r.at(i, lane, crown if abs(lane) < 2.71 else -0.035)

    # Keep the centre line and the crown. The two shallow wheel tracks
    # interrupt the granite's reflection before it meets the paved channels.
    for i, p in enumerate(r.s[:-1]):
        d = p["d"]
        rough = 12800 <= d < 15000
        cross = (-3.05, -2.71, -2.03, -0.54, 0.54, 2.03, 2.71, 3.05)
        for a, b in itertools.pairwise(cross):
            kerb = abs(a + b) > 5.42
            stone = rough and not kerb
            out = setts if stone else channels
            if stone:
                tone = 0x988F82 if abs(a + b) > 4 else 0x837B71 if a + b else 0x68685F
                # Eight to nine stones across a tile, eleven rows along it.
                # Reset the integral part on each section to avoid UV quantisation.
                u = 0.5 - a / 1.92
                v = 0.5 - b / 1.92
                t = d / 1.88 % 1
                end = t + (r.s[i + 1]["d"] - d) / 1.88
                out.uvs.extend(((u, t), (u, end), (v, end), (v, t)))
            out.quad(edge(i, a), edge(i + 1, a), edge(i + 1, b), edge(i, b))
            if kerb:
                # The channels catch flecks of clay and water at the verge.
                # Blend along the road to avoid square ends at the mesh seam.
                edge_tones = []
                for station, lane in (
                    (d, a),
                    (r.s[i + 1]["d"], a),
                    (r.s[i + 1]["d"], b),
                    (d, b),
                ):
                    stain = math.sin(station * 0.81 + lane * 6.1) + 0.58 * math.sin(
                        station * 2.03
                    )
                    outside = abs(lane) > 2.9
                    tone = (
                        (0x503F2C if outside else 0x615E53)
                        if stain < -0.52
                        else (0x64583F if outside else 0x837E72)
                    )
                    edge_tones.append(lin(tone))
                out.colours.extend(edge_tones)
            elif stone:
                out.colours.extend([lin(tone)] * 4)
            else:
                # Silt and run-off darken the tarmac ahead of each channel.
                for lane in (a, a, b, b):
                    out.colours.append(
                        lin(
                            0x504F47
                            if abs(lane) > 2.6
                            else 0x636361
                            if abs(lane) > 1
                            else 0x6B6C69
                        )
                    )
    setts.build(col)
    channels.build(col)


def terrain(r, col, theme, bc):
    field = bc.Builder("KwaremontFields", "terrain")
    field.colours = []
    centres = [p["x"] for p in r.s]

    def height(p, off):
        rolls = 13 * math.sin(p["d"] / 246 + off / 151) + 5 * math.cos(
            p["d"] / 109 - off / 69
        )
        down = 48 * smooth(14100, 15200, p["d"]) * smooth(38, 235, off)
        cut = smooth(12782, 12833, p["d"]) * (1 - smooth(13150, 13240, p["d"]))
        berm = 2.65 if off < 0 else 0.65
        return (
            p["z"]
            - 0.26
            + smooth(6, 135, abs(off)) * rolls
            - down
            + cut * berm * smooth(3.3, 7, abs(off)) * (1 - smooth(12, 28, abs(off)))
        )

    def height_at(x, y):
        i = min(len(centres) - 1, bisect.bisect_left(centres, x))
        for _ in range(2):
            p = r.s[i]
            delta = (x - p["x"]) * math.cos(p["h"]) + (y - p["y"]) * math.sin(p["h"])
            i = r.index(p["d"] + delta)
        p = r.s[i]
        off = -(x - p["x"]) * math.sin(p["h"]) + (y - p["y"]) * math.cos(p["h"])
        return height(p, off)

    last = None
    for i, p in enumerate(r.s):
        d = p["d"]
        if i % 4 and not (
            d < 244 or 12764 < d < 13280 or 13420 < d < 13780 or 15196 < d < 15518
        ):
            continue
        row = []
        for off in (
            -1180,
            -750,
            -460,
            -260,
            -165,
            -98,
            -63,
            -35,
            -15,
            -9,
            -7,
            -5.5,
            -4,
            -3,
            -2,
            0,
            2,
            3,
            4,
            5.5,
            7,
            9,
            15,
            35,
            63,
            98,
            165,
            260,
            460,
            750,
            1180,
        ):
            x, y, _ = r.at(i, off)
            patch = (
                math.floor((p["d"] + off * 0.18) / 150) + math.floor(abs(off) / 73)
            ) % 6
            tone = (0x829348, 0xA8A45A, 0x75924B, 0x887257, 0x91A958, 0x57734C)[patch]
            if abs(off) < 6:
                tone = 0x574438
            if 4 <= abs(off) <= 7:
                tone = (0x617634, 0x8A904A, 0x708A40, 0x8D9134)[(i + int(off)) % 4]
            if 12776 < d < 13240 and -10 < off < -4:
                tone = 0x604D3E if off > -7 else 0x53662A
            if 13290 < d < 14890 and abs(off) < 8:
                tone = 0x7D6751 if i % 4 else 0x71614C
            if (
                (90 <= d <= 121 and off >= 6 and off < 22)
                or (13572 <= d <= 13649 and abs(off) > 5 and abs(off) < 17)
                or (15302 <= d <= 15329 and -14 < off < -3)
            ):
                tone = 0x9C8971
            if (90 < d < 99 and 4 < off < 10) or (
                13564 < d < 13634 and abs(off) >= 8 and abs(off) <= 11
            ):
                tone = 0x483F34
            row.append(((x, y, height(p, off)), lin(tone)))
        if last:
            for a, b, c, e in zip(last, last[1:], row[1:], row):
                field.quad(a[0], e[0], c[0], b[0])
                field.colours.extend((a[1], e[1], c[1], b[1]))
        last = row
    return field.build(col), height_at


class Plot:
    """A level building site. x looks uphill, y to the left, z up from the yard."""

    def __init__(self, k, art, station, side, rotation=0):
        self.art = art
        self.x, self.y, self.z = k.road.pos(station, side, -0.26)
        if abs(side) >= 10:
            self.z = k.height_at(self.x, self.y)
        self.yaw = heading(station) + rotation
        self.c = math.cos(self.yaw)
        self.s = math.sin(self.yaw)

    def p(self, x, y, z):
        return (
            self.x + self.c * x - self.s * y,
            self.y + self.s * x + self.c * y,
            self.z + z,
        )

    def box(self, x, y, z, length, width, height, tint):
        self.art.box(self.p(x, y, z), (length, width, height), self.yaw, lin(tint))

    def rod(self, a, b, width, tint):
        beam(self.art, self.p(*a), self.p(*b), width, width, lin(tint))

    def panel(self, corners, tint, reverse=False):
        if reverse:
            corners = corners[::-1]
        self.art.face([self.p(*c) for c in corners], [lin(tint)] * len(corners))

    def sign(self, text, x, y, z, height, span, tint):
        words(
            self.art,
            text,
            self.p(x, y, z),
            (self.s, -self.c, 0),
            (0, 0, 1),
            height,
            span,
            tint,
        )


def wheel(site, x, y, r, depth, tint):
    """Tyre, hub and wheel dish, with the axle across the yard."""

    def edge(step, radius, side):
        a = math.tau * step / 16
        return (x + math.sin(a) * radius, y + side, r + math.cos(a) * radius)

    for j in range(16):
        site.panel(
            [
                edge(j, r, -depth),
                edge(j, r, depth),
                edge(j + 1, r, depth),
                edge(j + 1, r, -depth),
            ],
            0x292728 if j % 2 else 0x36362E,
            True,
        )
        for sign in (1, -1):
            for scale, inner, shade in (
                (1, 0.59, 0x1C2324),
                (0.59, 0.49, 0xD9D4BC),
                (0.49, 0.21, tint),
            ):
                site.panel(
                    [
                        edge(j, scale * r, sign * depth),
                        edge(j + 1, scale * r, sign * depth),
                        edge(j + 1, inner * r, sign * depth),
                        edge(j, inner * r, sign * depth),
                    ],
                    shade,
                    sign < 0,
                )
            site.panel(
                [
                    edge(j, 0.21 * r, sign * depth),
                    edge(j + 1, 0.21 * r, sign * depth),
                    (x, y + sign * depth, r),
                ],
                0x313438,
                sign < 0,
            )


def tractor(k, art):
    site = Plot(k, art, 94, 7.43, -0.89)
    # Seat the wheels in the verge on the slight downhill run to the yard.
    site.z -= 0.041
    green = 0x688D38
    rubber = 0x262D30
    for sign in (-1, 1):
        for x, radius in ((-1.29, 0.55), (1.04, 0.86)):
            wheel(site, x, sign, radius, 0.25, 0xAFAF8D)
        site.box(0.99, sign, 1.84, 1.76, 0.68, 0.09, green)
        site.box(-0.37, sign * 0.93, 1.06, 0.63, 0.09, 0.1, rubber)
        site.rod((-0.29, sign * 0.77, 2.61), (-0.76, sign * 1.08, 2.72), 0.04, rubber)
        site.box(-0.76, sign * 1.09, 2.5, 0.09, 0.21, 0.32, rubber)
        site.box(-1.92, sign * 0.34, 1.25, 0.12, 0.21, 0.17, 0xFFF4C6)
    site.box(0.04, 0, 0.63, 3.70, 1.44, 0.64, rubber)
    site.box(-1, 0, 1.1, 1.82, 1.13, 0.59, green)
    site.box(-1.94, 0, 0.81, 0.15, 0.72, 0.84, rubber)
    for j in range(5):
        site.box(-2.023, 0, 0.92 + 0.1 * j, 0.025, 0.69, 0.024, 0xAFAE9F)
    site.box(-1.87, 0, 0.52, 0.72, 1.27, 0.32, 0x45484B)
    site.box(0.63, 0, 1.23, 1.78, 1.58, 1.6, 0x49717E)
    for x in (-0.23, 1.5):
        for y in (-0.77, 0.77):
            site.box(x, y, 1.22, 0.1, 0.11, 1.58, rubber)
    site.box(0.64, 0, 2.79, 2.16, 1.86, 0.21, 0xDCDECE)
    site.box(0.64, 0, 2.75, 2.09, 1.83, 0.1, rubber)
    site.box(-0.53, 0.58, 1.34, 0.14, 0.14, 1.54, rubber)
    site.box(0.15, -0.58, 3, 0.16, 0.16, 0.23, 0xFA9418)
    site.box(0.15, -0.58, 3.23, 0.15, 0.15, 0.03, 0xFFD352)


BRICK = 0x9B583D
TILE = 0xAC5137
SLATE = 0x444953
LIME = 0xE4DBBD
GLASS = 0x405866
GREEN = 0x2C5947
CHARCOAL = 0x293035
AMBER = 0xF4BF32


def farmhouse(site, w, depth, h, wall, roof, front=-1, cafe=False):
    """Two roof slopes over brick gables. Windows sit just inside the sill edges."""
    site.box(0, 0, -1.8, w, depth, h + 1.8, wall)
    site.box(0, 0, -1.82, w + 0.07, depth + 0.07, 2.19, 0x625147)
    ridge = depth * 0.43
    site.art.roof(site.p(0, 0, h), w, depth, ridge, site.yaw, lin(roof))
    # Tile courses and a chimney give the eaves a cast edge.
    site.box(0, 0, h + ridge - 0.03, w + 0.75, 0.24, 0.14, roof)
    site.box(w * 0.29, 0.64, h + 0.35, 1.04, 0.74, ridge + 0.51, BRICK)
    site.box(w * 0.29, 0.64, h + ridge + 0.85, 1.15, 0.84, 0.15, SLATE)
    for sign in (-1, 1):
        for j in range(1, 8):
            r = j / 8
            site.box(
                0,
                sign * (depth * 0.5 + 0.35) * r,
                h + ridge * (1 - r),
                w + 0.7,
                0.063,
                0.035,
                0x833B28 if roof == TILE else 0x444651,
            )
        site.box(0, sign * (depth * 0.5 + 0.3), h - 0.13, w + 0.7, 0.16, 0.16, CHARCOAL)
        for across in (-1.57, 1.57):
            site.box(sign * (w * 0.5 + 0.05), across, 0.75, 0.14, 1.27, 1.65, LIME)
            site.box(sign * (w * 0.5 + 0.13), across, 0.88, 0.06, 1.09, 1.37, GLASS)
            site.box(sign * (w * 0.5 + 0.18), across, 0.88, 0.05, 0.059, 1.39, LIME)
            site.box(sign * (w * 0.5 + 0.18), across, 1.69, 0.05, 1.13, 0.065, LIME)
            site.box(sign * (w * 0.5 + 0.12), across, 0.69, 0.33, 1.49, 0.11, SLATE)
        site.box(sign * (w * 0.5 + 0.42), 0, h + 0.45, 0.17, 0.66, 1.05, CHARCOAL)
    y = front * depth * 0.5
    site.box(0, y, 0, 1.74, 0.24, 2.76, LIME)
    site.box(0, y + 0.15 * front, 0, 1.44, 0.12, 2.56, GREEN)
    for side in (-1, 1):
        for i in range(1, math.floor(w / 5) + 1):
            x = side * i * (w / (math.floor(w / 5) * 2 + 1))
            site.box(x, y, 0.67, 1.33, 0.24, 1.81, LIME)
            site.box(x, y + front * 0.15, 0.81, 1.07, 0.12, 1.52, GLASS)
            site.box(x, y + front * 0.24, 0.82, 0.055, 0.05, 1.52, LIME)
            site.box(x, y + front * 0.24, 1.73, 1.1, 0.05, 0.054, LIME)
            site.box(x, y, 0.59, 1.55, 0.47, 0.12, SLATE)
            for shift in (-0.85, 0.85):
                site.box(x + shift, y + front * 0.08, 0.69, 0.39, 0.08, 1.79, GREEN)
    if cafe:
        site.box(-w * 0.5 - 0.26, 0, 2.67, 0.54, depth - 0.32, 0.85, GREEN)
        site.sign("KWAREMONT", -w * 0.5 - 0.54, 0, 2.86, 0.67, depth - 0.69, LIME)
        site.box(0, y + front * 0.9, 2.65, w - 0.3, 1.82, 0.18, GREEN)
        for x in (-w * 0.41, 0, w * 0.41):
            site.box(x, y + front * 1.68, -0.47, 0.12, 0.12, 3.16, GREEN)


def farm(k, art):
    # A square yard seen through the entrance arch. Keep a clear line to
    # the tractor from the road and face the long wing towards the lane.
    farmhouse(Plot(k, art, 111, 24), 26, 7.2, 3.68, LIME, TILE)
    farmhouse(Plot(k, art, 128, 15, math.pi / 2), 18, 7, 3.6, BRICK, TILE)
    gate = Plot(k, art, 114, 7.76)
    for sign in (-1, 1):
        gate.box(sign * 6.08, 0, -1, 7.3, 0.7, 2.75, BRICK)
        gate.box(sign * 6.08, 0, 1.75, 7.5, 0.94, 0.12, SLATE)
        gate.box(sign * 2.85, 0, -0.7, 0.94, 1.27, 4.34, BRICK)
        gate.box(sign * 2.85, 0, 3.64, 1.05, 1.37, 0.24, LIME)
    for i in range(14):
        a, b = math.pi * i / 14, math.pi * (i + 1) / 14
        gate.panel(
            [
                (math.cos(t) * size, -0.47, 2.2 + math.sin(t) * size * 0.61)
                for t, size in ((a, 2.41), (b, 2.41), (b, 2.89), (a, 2.89))
            ],
            LIME if i in (0, 6, 7, 13) else BRICK,
            reverse=True,
        )
    gate.box(0, 0, 3.80, 6.85, 1.9, 0.16, BRICK)
    gate.art.roof(gate.p(0, 0, 3.96), 6.31, 1.48, 0.81, gate.yaw, lin(TILE))
    # A lower course of darker brick runs underneath the gate caps.
    for sign in (-1, 1):
        gate.box(sign * 6.08, 0, 0.2, 7.38, 0.83, 0.21, 0x5D3F32)
        for z in (0.15, 2.46, 3.41):
            gate.box(sign * 2.85, 0, z, 1.02, 1.35, 0.14, LIME)
    tractor(k, art)
    for d, side in (
        (57, -42),
        (184, -47),
        (12866, 54),
        (12942, -71),
        (14689, 68),
        (15230, -88),
        (15357, 71),
        (15420, -102),
        (15502, 110),
    ):
        site = Plot(k, art, d, side, 0.38 * math.sin(d))
        site.box(0, 0, -3, 23, 8, 7, 0xDDCDB0)
        art.roof(site.p(0, 0, 4), 23, 8, 3.8, site.yaw, lin(TILE))
        site.box(0, 9, -3, 32, 9, 7, BRICK)
        art.roof(site.p(0, 9, 4), 32, 9, 3.25, site.yaw, lin(SLATE))


def pollard(k, art, d, lane, height):
    """A cut willow or linden has a short broad head and fans of young shoots."""
    site = Plot(k, art, d, lane)
    bark = 0x584237
    art.tube(site.p(0, 0, -0.55), 0.35, 0.19, height + 0.5, lin(0x372F28), lin(bark), 8)
    art.tube(
        site.p(0, 0, height - 0.44),
        0.25,
        0.47,
        0.6,
        lin(bark),
        lin(0x705944),
        7,
        lin(0x645341),
    )
    for i in range(9):
        angle = math.tau * i / 9 + d
        dx = math.cos(angle)
        dy = math.sin(angle)
        crown = (dx * 0.83, dy * 0.83, height + 0.83 + 0.28 * dx)
        site.rod((0, 0, height - 0.22), crown, 0.16, bark)
        for j in (-1, 1):
            x = dx * 1.59 - 0.31 * dy * j
            y = dy * 1.59 + 0.31 * dx * j
            z = height + 1.76 + 0.47 * math.sin(i * 13 + d)
            site.rod(crown, (x, y, z), 0.068, 0x644D38)
            site.rod(
                (x, y, z),
                (x + 0.41 * dx, y + 0.41 * dy, z + 0.99 + j * 0.3),
                0.04,
                0x755B3A,
            )
            site.rod(
                (x, y, z),
                (x - 0.34 * dy * j, y + 0.36 * dx * j, z + 0.65),
                0.028,
                0x87733F,
            )


def arch(site, x, y, z, width, straight, tint, turn=False):
    """A round-headed opening on the west wall or on a wall parallel to the road."""

    def point(a, h):
        return (x - math.copysign(1, y) * a, y, z + h) if turn else (x, y - a, z + h)

    r = width / 2
    centre = point(0, straight)
    site.panel(
        [point(-r, 0), point(r, 0), point(r, straight), point(-r, straight)], tint
    )
    for j in range(10):
        site.panel(
            [centre]
            + [
                point(
                    r * math.cos(t * math.pi / 10),
                    straight + r * math.sin(t * math.pi / 10),
                )
                for t in (j, j + 1)
            ],
            tint,
        )


def church(k, art):
    """White nave, low churchyard wall and the older stone belfry facing the climb."""
    site = Plot(k, art, 13617, -17.4, -0.87)
    wall = 0xBCB5A0
    quoins = 0xACA894
    limewash = 0xF0EAD6
    # Slate roof and white apse. The blue stone courses retain the slope.
    site.box(12, 0, -3, 18, 10.8, 11.7, limewash)
    site.box(12, 0, -3.1, 18.2, 10.95, 4.65, 0x666A70)
    art.roof(site.p(12, 0, 8.7), 18, 10.8, 4.6, site.yaw, lin(SLATE))
    art.tube(site.p(21, 0, -1), 4.31, 4.31, 9.51, lin(wall), lin(limewash), 12)
    art.tube(site.p(21, 0, 8.5), 4.55, 0, 3.7, lin(SLATE), lin(0x677286), 12)
    for x in (5, 8.5, 12, 15.5, 19):
        for side in (-1, 1):
            arch(site, x, side * 5.445, 3, 1.95, 3.86, wall, True)
            arch(site, x, side * 5.47, 3.21, 1.62, 3.65, GLASS, True)
            site.box(x, side * 5.5, 3.23, 0.12, 0.1, 4.37, LIME)
            for z in (4.3, 5.7, 6.88):
                site.box(x, side * 5.5, z, 1.66, 0.09, 0.09, LIME)
            site.box(x + 1.55, side * 5.4, -0.24, 0.34, 0.6, 8.83, wall)
    # The corners and paired louvres are readable even with the crowd in front.
    site.box(0, 0, -4, 7.2, 7.2, 20.13, wall)
    for x in (-3.47, 3.47):
        for y in (-3.47, 3.47):
            site.box(x, y, -4, 0.73, 0.73, 20.18, quoins)
            for i in range(13):
                site.box(x, y, 0.2 + i * 1.21, 0.75, 0.75, 0.41, 0xC6C1B2)
    for h, w in (
        (0.65, 7.95),
        (6.48, 7.75),
        (10.58, 7.84),
        (15.67, 7.91),
        (16.05, 8.11),
    ):
        site.box(0, 0, h, w, w, 0.21, 0x8E8C85)
    for y in (-1.26, 1.26):
        arch(site, -3.65, y, 11.54, 1.78, 2.47, quoins)
        arch(site, -3.68, y, 11.71, 1.35, 2.3, CHARCOAL)
        arch(site, y, 3.65, 11.54, 1.78, 2.47, quoins, True)
        arch(site, y, 3.68, 11.71, 1.35, 2.3, CHARCOAL, True)
        for i in range(9):
            site.box(-3.72, y, 11.8 + i * 0.26, 0.11, 1.35, 0.105, 0x656F6E)
            site.box(y, 3.72, 11.8 + i * 0.26, 1.35, 0.11, 0.105, 0x656F6E)
    arch(site, -3.65, 0, -0.36, 3.34, 4.23, quoins)
    arch(site, -3.68, 0, -0.36, 2.68, 4.18, 0x53372B)
    site.box(-3.71, 0, -0.36, 0.1, 0.12, 5.31, 0x39251D)
    # Dial, corner eaves, faceted octagonal spire and a metal weather vane.
    for j in range(24):

        def arc(angle, r, x):
            return (x, -math.cos(angle) * r, 8.56 + math.sin(angle) * r)

        a, b = j * math.pi / 12, (j + 1) * math.pi / 12
        site.panel(
            [arc(a, 1.36, -3.67), arc(b, 1.36, -3.67), (-3.67, 0, 8.56)], CHARCOAL
        )
        if j % 2 == 0:
            site.rod(arc(a, 1.1, -3.72), arc(a, 1.27, -3.72), 0.09, AMBER)
    for angle, length in ((0.57, 1.08), (2.26, 0.8)):
        site.rod(
            (-3.76, 0, 8.56),
            (-3.76, math.cos(angle) * length, 8.56 + length * math.sin(angle)),
            0.12,
            LIME,
        )
    for i in range(4):

        def corner(j, i=i):
            a = (i + j) * math.pi / 2
            return (
                5.94 * math.cos(a + math.pi / 4),
                5.94 * math.sin(a + math.pi / 4),
                16.24,
            )

        site.panel([corner(0), corner(1), (0, 0, 21.3)], SLATE if i % 2 else 0x596577)
    art.tube(site.p(0, 0, 17.0), 3.69, 2.8, 1.88, lin(SLATE), lin(0x606C79), 8)
    art.tube(site.p(0, 0, 18.88), 2.81, 0.11, 7.47, lin(SLATE), lin(CHARCOAL), 8)
    site.box(0, 0, 26.22, 0.12, 0.12, 1.85, 0x694733)
    site.box(0, 0, 27.28, 0.11, 1.28, 0.09, 0x694733)
    site.panel([(0, 0, 27.4), (0, -0.69, 27.4), (0, -0.32, 27.9)], AMBER)
    for d in range(13552, 13637, 4):
        p, q = k.road.pos(d, -7.6), k.road.pos(d + 4, -7.6)
        for z, h, col in ((-0.24, 1.87, BRICK), (0.76, 0.18, SLATE)):
            beam(art, (*p[:2], p[2] + z), (*q[:2], q[2] + z), 0.46, h, lin(col))
    for d in (13566, 13580, 13593, 13631, 13639):
        pollard(k, art, d, -8.8, 3.1)


def cafe(k, art):
    # A three-bay brick façade and glazed fanlight face the square.
    site = Plot(k, art, 13589, 11.45)
    site.box(0, 0, -2, 12.6, 8.95, 6.56, BRICK)
    site.box(0, 0, -2.01, 12.74, 9.02, 2.48, SLATE)
    art.roof(site.p(0, 0, 4.56), 12.58, 8.96, 3.18, site.yaw, lin(TILE))
    for x in (-3.9, 0, 3.9):
        arch(site, x, -4.54, 0.41, 2.74, 1.73, 0xD0A450, True)
        arch(site, x, -4.57, 0.58, 2.34, 1.56, GLASS, True)
        site.box(x, -4.64, 0.61, 0.1, 0.13, 2.57, LIME)
        site.box(x, -4.64, 2.18, 2.4, 0.13, 0.12, LIME)
        site.box(x, -4.64, 0.48, 2.65, 0.32, 0.11, SLATE)
    site.box(0, -4.61, -0.08, 1.47, 0.19, 2.27, 0x827D77)
    site.box(0, -4.74, 0.36, 1.19, 0.18, 1.62, GLASS)
    for y in (-2.53, 0, 2.53):
        arch(site, -6.35, y, 0.48, 2.1, 1.68, 0xD0A450)
        arch(site, -6.39, y, 0.62, 1.8, 1.54, GLASS)
        site.box(-6.47, y, 0.63, 0.13, 0.1, 2.37, LIME)
        site.box(-6.47, y, 2.19, 0.15, 1.86, 0.11, LIME)
        site.box(-6.54, y, 0.47, 0.49, 2.16, 0.3, 0x603F29)
        for i in range(9):
            site.box(
                -6.65,
                y - 0.84 + i * 0.21,
                0.76,
                0.15,
                0.19,
                0.24 + 0.15 * math.cos(i),
                0x527738,
            )
            site.box(
                -6.68,
                y - 0.84 + i * 0.21,
                0.92 + 0.15 * math.cos(i),
                0.19,
                0.16,
                0.17,
                0xC42936,
            )
    site.box(-6.4, 0, 3.37, 0.46, 8.9, 1.02, 0x223F36)
    site.sign("IN DE ZON", -6.66, 0, 3.6, 0.84, 7.27, LIME)
    site.box(-6.4, 0, 3.36, 0.51, 8.94, 0.058, AMBER)
    for i in range(13):
        x = -6 + i
        site.panel(
            [
                (x, -4.54, 3.25),
                (x + 0.99, -4.54, 3.25),
                (x + 0.99, -6, 2.91),
                (x, -6, 2.91),
            ],
            GREEN if i % 2 else LIME,
        )
        site.box(x + 0.5, -6, 2.61, 1, 0.1, 0.32, GREEN if i % 2 else LIME)


def village(k, art, fronts):
    for i, d in enumerate(
        [
            289,
            530,
            1910,
            3380,
            5670,
            7950,
            9300,
            12100,
            *range(13315, 13712, 17),
            15062,
            15590,
        ]
    ):
        for side in (1, -1) if 13315 <= d <= 13712 else ((-1,) if i % 2 else (1,)):
            if (side == -1 and 13562 <= d <= 13650) or (
                side == 1 and 13553 <= d <= 13598
            ):
                continue
            yaw = heading(d)
            along = (math.cos(yaw), math.sin(yaw))
            face = (side * math.sin(yaw), -side * math.cos(yaw))
            w = k.rng.uniform(9.8, 14.6)
            deep = k.rng.uniform(6.4, 8.2)
            h = k.rng.uniform(5.1, 7.1)
            x, y, _ = k.road.pos(d, side * (10.17 if 13300 < d < 13715 else 10.4))
            z = k.height_at(x, y)
            art.box(
                (x, y, z - 1.83),
                (w, deep, h + 1.83),
                yaw,
                lin((BRICK, 0x8E624C, 0xA16E58, 0xA67357)[i % 4]),
            )
            art.roof(
                (x, y, z + h),
                w + 0.3,
                deep + 0.3,
                2.9,
                yaw,
                lin(TILE if i % 3 else SLATE),
            )
            fx = x + face[0] * (deep * 0.5 + 0.02)
            fy = y + face[1] * (deep * 0.5 + 0.02)

            def at(span, up, proud=0, fx=fx, fy=fy, along=along, face=face, z=z):
                return (
                    fx + along[0] * span + face[0] * proud,
                    fy + along[1] * span + face[1] * proud,
                    z + up,
                )

            variant = (i + side) % 4
            u = variant % 2 * 0.5
            v = variant // 2 * 0.5
            # Orient the window and shop lettering as seen from the street.
            half = w * side * 0.5
            picture(
                fronts,
                (at(-half, -0.25), at(half, -0.25), at(half, h), at(-half, h)),
                ((u, v), (u + 0.5, v), (u + 0.5, v + 0.5), (u, v + 0.5)),
            )
            # The rider sees the gable before the street front. Give its windows real reveals.
            for end in (-1, 1):
                sx = x + along[0] * (w * 0.5 + 0.018) * end
                sy = y + along[1] * (w * 0.5 + 0.018) * end
                for across in (-1.65, 1.65):
                    bx = sx + face[0] * across
                    by = sy + face[1] * across
                    for sill in (0.84, 3.42):
                        art.box(
                            (bx, by, z + sill), (0.11, 1.32, 1.48), yaw, lin(0xD1C2A7)
                        )
                        art.box(
                            (
                                bx + along[0] * 0.07 * end,
                                by + along[1] * 0.07 * end,
                                z + sill + 0.11,
                            ),
                            (0.045, 1.06, 1.22),
                            yaw,
                            lin(0x526169),
                        )
                        art.box(
                            (
                                bx + along[0] * 0.10 * end,
                                by + along[1] * 0.10 * end,
                                z + sill + 0.11,
                            ),
                            (0.03, 0.045, 1.22),
                            yaw,
                            lin(0xE0D4BD),
                        )
            art.box(
                (x + along[0] * w * 0.28, y + along[1] * w * 0.28, z + h + 1.53),
                (1, 0.76, 1.7),
                yaw,
                lin(0x886550),
            )
            if 13454 < d < 13566:
                art.box(at(0, 0.34), (w + 0.16, 0.26, 0.24), yaw, lin(SLATE))
                for a in (-w * 0.39, w * 0.39):
                    art.box(at(a, 0.73, 0.24), (1.81, 0.41, 0.28), yaw, lin(0x674435))
                    for j in range(6):
                        tint = 0xCA3937 if j % 3 else LIME
                        art.box(
                            at(a - 0.78 + j * 0.29, 1.01, 0.25),
                            (0.22, 0.22, 0.24),
                            yaw,
                            lin(tint),
                        )
            if 13470 < d < 13650 and i % 3 == 0:
                art.box(at(0, 2.86, 0.53), (w * 0.72, 1.08, 0.22), yaw, lin(0x356455))
                art.box(
                    at(-w * 0.36, 0.05, 1.02), (0.08, 0.08, 2.85), yaw, lin(0x3F5547)
                )
                art.box(
                    at(w * 0.36, 0.05, 1.02), (0.08, 0.08, 2.85), yaw, lin(0x3F5547)
                )


def marquee(k, art, bars, d, index):
    """Storeys are level even on the climb. The legs under the downhill end are longer."""
    site = Plot(k, art, d, 11.85)
    aluminium = 0xBECCD1
    canvas = 0xF2F1E7
    rail = 0x586665
    tint = (0x164D56, 0xDBB12B, 0x823D34, 0x385246)[index % 4]
    gallery = index % 3 != 1
    # Anchor the entire deck and its spectators to one road datum.
    site.z = k.road.pos(d)[2]
    base = 0.64
    top = 4.35
    edge = 7.39 if gallery else 4.15
    site.box(0, 0, base - 0.52, 20.5, 11.25, 0.52, 0x80644B)
    site.box(0, -5.56, -0.99, 20.36, 0.2, 1.6, 0x644D40)
    for x in (-9.99, -5, 0, 5, 9.99):
        for y in (-5.45, 5.45):
            site.box(x, y, -1.96, 0.17, 0.17, edge + 1.96, aluminium)
        if x < 9:
            site.rod((x, -5.48, -1.71), (x + 5, -5.48, base), 0.13, rail)
            site.rod((x, -5.48, base), (x + 5, -5.48, -1.71), 0.13, rail)
    picture(
        bars,
        (
            site.p(-10, -1.95, base),
            site.p(10, -1.95, base),
            site.p(10, -1.95, 3.87),
            site.p(-10, -1.95, 3.87),
        ),
        ((0, 0), (1, 0), (1, 1), (0, 1)),
    )
    site.box(0, -3.54, base, 14, 0.82, 1.13, 0x9B754C)
    site.box(0, -3.54, 1.75, 14.2, 0.95, 0.095, 0xE6C296)
    site.box(0, -4.05, 3.61, 20.4, 3.28, 0.48, tint)
    if gallery:
        site.box(0, 0, 3.93, 20.5, 11.6, 0.42, canvas)
        site.box(0, 1.18, top, 20.12, 8.2, 2.91, 0x55717B)
        for j in (-10, -8, -6, -4, -2, 0, 2, 4, 6, 8, 10):
            site.box(j, -2.98, top, 0.11, 0.18, 2.99, aluminium)
            site.box(j, -5.5, top, 0.09, 0.09, 1.19, rail)
        site.box(0, -5.53, top, 20.3, 0.1, 0.63, tint)
        for z in (5.05, 5.53):
            site.box(0, -5.5, z, 20.43, 0.105, 0.086, rail)
        for x in (-10.18, 10.18):
            for j in (-2, 0, 2, 4):
                site.box(x, j, top, 0.15, 0.11, 2.99, canvas)
        site.box(-10.18, 0.68, top + 0.23, 0.14, 7.36, 0.11, aluminium)
    for x in (-8.92, 8.92):
        for j in range(2 if gallery else 3):
            site.box(x, -4.93, base + 0.85 * j, 0.82, 0.84, 0.8, CHARCOAL)
            for y in (-5.12, -4.74):
                site.box(
                    x - 0.43, y, base + 0.85 * j + 0.12, 0.06, 0.23, 0.57, 0x101419
                )
    # Alternate gabled canvas and the longer, bowed exhibition roofs.
    site.box(0, 0, edge - 0.22, 20.66, 11.7, 0.3, canvas)
    if index % 2:
        art.roof(site.p(0, 0, edge), 20.38, 11.25, 2.69, site.yaw, lin(canvas))
    else:

        def roof(x, j):
            return (
                x,
                6 * math.cos(j * math.pi / 12),
                edge + 2.75 * math.sin(j * math.pi / 12),
            )

        for j in range(12):
            site.panel(
                [
                    roof(-10.48, j),
                    roof(10.48, j),
                    roof(10.48, j + 1),
                    roof(-10.48, j + 1),
                ],
                0xD6DCD9 if j % 2 else canvas,
                True,
            )
            for x in (-10.48, 10.48):
                site.panel(
                    [roof(x, j), roof(x, j + 1), (x, 0, edge)],
                    0x8AA1A8 if gallery else canvas,
                )
                site.rod(roof(x, j), roof(x, j + 1), 0.11, aluminium)
                site.rod(roof(x, j), (x, 0, edge), 0.06, canvas)
    site.box(-10.51, 0, edge - 0.41, 0.25, 11.69, 0.74, tint)
    if index in (1, 4, 8, 10, 12, 15):
        site.sign(
            "KWAREMONT",
            -10.67,
            0,
            edge - 0.31,
            0.8,
            8.8,
            LIME if tint != 0xDBB12B else CHARCOAL,
        )


def race_screen(k, art):
    """The course profile on the mobile LED screen is drawn from the baked road."""
    site = Plot(k, art, 14141, -10.25, -0.46)
    site.box(0, 0, 0.53, 2.1, 6.9, 0.42, 0x89959A)
    for x in (-0.77, 0.77):
        for y in (-3, 3):
            site.box(x, y, -0.4, 0.18, 0.18, 1.46, CHARCOAL)
    for x in (-0.47, 0.47):
        wheel(site, x, -0.89, 0.38, 0.15, 0x959493)
    site.box(0, 0, 0.83, 0.78, 1, 4.62, SLATE)
    site.box(0, 0, 3.12, 0.66, 7.5, 4.49, CHARCOAL)
    site.box(-0.37, 0, 3.41, 0.11, 7.02, 3.98, 0x153643)
    site.sign("OUDE KWAREMONT", -0.48, 0, 6.51, 0.74, 6.4, 0xF6F0C9)
    start = k.road.pos(12800)[2]
    rise = k.road.pos(15000)[2] - start

    def profile(d):
        return (
            -0.49,
            3.08 - 6.16 * (d - 12800) / 2200,
            4.08 + 2.09 * (k.road.pos(d)[2] - start) / rise,
        )

    for a in range(12800, 15000, 50):
        p, q = profile(a), profile(a + 50)
        site.panel([q, p, (p[0], p[1], 3.8), (q[0], q[1], 3.8)], 0x3AAA96)
        site.rod(p, q, 0.069, 0xFFF4CE)
    x, y, z = profile(14140)
    site.box(x - 0.1, y, 3.8, 0.08, 0.061, 2.42, AMBER)
    site.box(x - 0.13, y - 0.01, z - 0.17, 0.11, 0.32, 0.32, AMBER)
    site.box(-0.49, 0, 3.44, 0.11, 7.03, 0.16, AMBER)


def marquees(k, art, bars):
    for i, d in enumerate(range(13942, 14276, 22)):
        marquee(k, art, bars, d, i)
    race_screen(k, art)


def ridge(k, art):
    """An open view to the fields opposite the café and a row of cycling memorials."""
    farmhouse(Plot(k, art, 15314, -12.5), 16, 9, 3.97, LIME, TILE, front=1, cafe=True)
    for i, d in enumerate((15294, 15308, 15322, 15336)):
        site = Plot(k, art, d, 6.42, 0.22)
        site.box(0, 0, -0.47, 0.42, 2.94, 3.83, CHARCOAL)
        site.box(-0.234, 0, 2.71, 0.1, 2.95, 0.69, AMBER)
        site.sign("RONDE", -0.314, 0, 2.85, 0.57, 2.54, CHARCOAL)
        for y in (-0.73, 0.73):
            for j in range(14):

                def rim(n, y=y):
                    angle = n * math.tau / 14
                    return (
                        -0.29,
                        y + 0.5 * math.cos(angle),
                        0.87 + 0.5 * math.sin(angle),
                    )

                site.rod(rim(j), rim(j + 1), 0.047, LIME)

        # A small etched silhouette on each slab, in different racing poses.
        def line(a, b, size=0.056, c=LIME, site=site):
            site.rod((-0.31, *a), (-0.31, *b), size, c)

        for a, b in [
            ((-0.73, 0.87), (0.0, 0.8)),
            ((0.0, 0.8), (-0.11, 1.39)),
            ((-0.11, 1.39), (-0.73, 0.87)),
            ((-0.11, 1.39), (0.52, 1.39)),
            ((0.52, 1.39), (0, 0.8)),
            ((0.52, 1.39), (0.73, 0.87)),
        ]:
            line(a, b)
        nod = math.sin(i * 1.82) * 0.14
        line((-0.15, 1.44), (0.38, 1.93 + nod), 0.31, AMBER)
        line((-0.15, 1.44), (0.17, 1.25 - nod), 0.15)
        line((0.17, 1.25 - nod), (-0.02, 0.61), 0.115)
        line((0.36, 1.91 + nod), (0.55, 1.52), 0.098)
        line((0.43, 1.97 + nod), (0.62, 2.07 + nod), 0.226)


def verge(k, art, station, off):
    """Low spring colour beside the wet verge, away from the riding line."""
    site = Plot(k, art, station, off)
    site.z = k.height_at(site.x, site.y)
    for i in range(13):
        a = station * 1.79 + i * 2.57
        x = 0.086 * i * math.cos(a)
        y = 0.28 * math.sin(a)
        stem = 0.19 + 0.11 * math.sin(a * 3.1)
        # Fold the long leaves around the base of a cluster.
        for j in (-1, 1):
            site.panel(
                [
                    (x, y, -0.12),
                    (x + 0.08 * j, y + j * 0.21, 0.11),
                    (x, y - 0.03 * j, 0.035),
                ],
                0x65812D if i % 2 else 0x405724,
                j > 0,
            )
        if stem < 0.176:
            continue
        site.rod((x, y, -0.08), (x + 0.056, y, stem), 0.015, 0x53652A)
        art.tube(
            site.p(x + 0.056, y, stem),
            0.027,
            0.049,
            0.046,
            lin(0xB88E1A),
            lin(0xFFD74E),
            6,
            lin(0xF7D647),
        )


def roadside(k, art):
    """Join the channel lips to the pasture and draw water where the ditches flatten."""
    # Terrain is sampled much less often than the road. Skirts cover the drop
    # under the paving, including the sharp transitions into a hill.
    for i, p in enumerate(k.road.s[:-1]):
        d = p["d"]
        for side in (-1, 1):
            inside = side * 3.05
            a, b = k.road.at(i, inside, -0.035), k.road.at(i + 1, inside, -0.035)
            x = k.road.at(i, 3.68 * side, -0.36)
            y = k.road.at(i + 1, 3.68 * side, -0.36)
            mud = lin(0x705239 if 12790 <= d < 15000 else 0x656138)
            grass = lin(0x667535)
            art.face(
                (a, b, y, x) if side > 0 else (b, a, x, y), (mud, mud, grass, grass)
            )
    for start, count in (
        (30, 48),
        (12798, 158),
        (13488, 54),
        (14054, 77),
        (14594, 68),
        (15216, 66),
    ):
        for i in range(count):
            d = start + i * 2.91
            for sign in (-1, 1):

                def point(a, u, h, d=d, sign=sign):
                    return k.road.pos(d + a, sign * u, h)

                if math.cos(d * 0.14 + sign) > 0.12:
                    # Thin patches in the shallow concrete channel. Clip the
                    # highlights short of the edge on the outside of a bend.
                    m = 2.91 + 0.033 * math.sin(d * 0.71)
                    strip = []
                    for j in range(8):
                        a = math.tau * j / 8
                        strip.append(
                            point(
                                math.cos(a) * 1.34,
                                m + sign * 0.135 * math.sin(a),
                                -0.016,
                            )
                        )
                    wet = (0x83939B, 0xB1BCBF, 0x939D9D, 0x707875, 0x575C56)
                    for j in range(8):
                        art.face(
                            [strip[j], strip[(j + 1) % 8], point(0.042, m, -0.016)],
                            [lin(wet[j % 5]), lin(wet[(j + 1) % 5]), lin(0x8E938A)],
                        )
                if 13300 < d < 14870:
                    continue
                for j in range(6):
                    shift = j * 0.41 + 0.18 * math.sin(7 * d + j * 3.1)
                    u = 3.32 + 0.12 * math.sin(j + sign * d)
                    height = -0.05 + 0.09 * math.sin(j * 0.7 + d)
                    art.face(
                        [
                            point(shift - 0.035, u, -0.27),
                            point(shift + 0.034, u, -0.27),
                            point(shift + 0.078, u + 0.049, height),
                        ],
                        [lin(0x46381D), lin(0x716138), lin(0x849147)],
                    )
    # Short drooping shoots mark the edge of the low bank. The T-junction
    # before the square opens up to a double avenue of pollards.
    for d in (
        60,
        86,
        143,
        12836,
        12849,
        12866,
        12881,
        12909,
        12942,
        13176,
        15267,
        15398,
    ):
        pollard(k, art, d, -5.75 if d < 12600 else 5.62, 2.1 + 0.35 * math.sin(d))
    for start, end, lane in (
        (26, 215, -4.46),
        (144, 216, 5.28),
        (12784, 13090, 5.19),
        (12816, 13070, -6.27),
        (14614, 14786, 8.74),
        (15210, 15452, 4.58),
        (15340, 15430, -5.52),
    ):
        last = None
        for d in range(start, end, 4):
            x, y, _ = k.road.pos(d, lane)
            # The cut bank rises above the road on the right.
            z = k.height_at(x, y)
            site = (x, y, z)
            art.box((x, y, z - 0.48), (0.16, 0.14, 1.57), heading(d), lin(0x675340))
            if last:
                for height in (0.35, 0.81, 1.01):
                    beam(
                        art,
                        (*last[:2], last[2] + height),
                        (x, y, z + height),
                        0.021,
                        0.021,
                        lin(0x575553),
                    )
            last = site
    for d, lane in (
        (81, 4.18),
        (86, -4.19),
        (91, 4.64),
        (115, -4.16),
        (132, 4.36),
        (12843, 4.31),
        (12853, 4.67),
        (12886, 4.21),
        (15286, -4.72),
        (15289, 4.02),
        (15305, -3.84),
        (15336, 4.21),
    ):
        verge(k, art, d, lane)
    hedge(k, art, 29, 206, -9, 1.52)
    hedge(k, art, 12813, 13028, -9, 1.61)
    hedge(k, art, 13132, 13223, 9, 1.14)
    hedge(k, art, 14610, 14776, -24, 1.29)
    hedge(k, art, 15247, 15378, 14, 1.08)


def hedge(k, art, start, end, lane, height):
    """Shape the trimmed top and darker skirt to the field boundary."""
    previous = None
    for i, d in enumerate(range(start, end + 1)):
        x, y, _ = k.road.pos(d, lane)
        z = k.height_at(x, y)
        h = height + 0.19 * math.cos(d / 3.2) + 0.12 * math.sin(d * 32)
        spread = 0.78 + 0.11 * math.cos(d * 5.2)
        tips = (0x657E32, 0x758D37, 0x768640, 0x88954A)[(i * 17 + i // 5) % 4]
        row = []
        for offset, rise, tone in (
            (-0.74, -1, 0x312F1F),
            (-1.0, h - 0.44, 0x3D532A),
            (-0.69, h - 0.19, 0x586834),
            (0, h, tips),
            (0.68, h - 0.14, tips),
            (1.0, h - 0.43, 0x485C2A),
            (0.76, -1, 0x31331E),
        ):
            px, py, _ = k.road.pos(d, lane + spread * offset)
            row.append(((px, py, z + rise), lin(tone)))
        if previous:
            for a, b, c, e in zip(previous, row, row[1:], previous[1:]):
                art.face((a[0], b[0], c[0], e[0]), (a[1], b[1], c[1], e[1]))
        if i == 0 or d == end:
            cap = row if i == 0 else row[::-1]
            for a, b in itertools.pairwise(cap[1:]):
                art.face((cap[0][0], a[0], b[0]), (cap[0][1], a[1], b[1]))
        previous = row


def field_lines(k, art):
    # Pigment follows actual field height. Alternate deep fresh plough lines and
    # green spring crops. Only the nearest strips need the individual furrows.
    for start, end, lane in (
        (16, 232, -13),
        (12632, 12992, 13),
        (14584, 14824, 13),
        (15212, 15480, 9),
    ):
        for j in range(32):
            field = lane + math.copysign(j * 1.74, lane)
            brown = j < 16 and start != 14584
            colour = lin(
                (0x6D4D32 if brown else 0x638235)
                if j % 2
                else (0x916646 if brown else 0x7E9A48)
            )
            last = None
            for d in range(start, end + 1, 8):
                strip = []
                for edge in (-0.55, 0.55):
                    x, y, _ = k.road.pos(d, field + edge)
                    strip.append((x, y, k.height_at(x, y) + 0.12))
                if last:
                    art.face((*strip, *reversed(last)), (colour,) * 4)
                last = strip
    for d in range(25, 16350, 38):
        if 32 < d < 210 or 12726 < d < 14960 or 15205 < d < 15436:
            continue
        side = 1 if int(d / 280) % 2 else -1
        if d % 5 == 0:
            continue
        x, y, _ = k.road.pos(d, side * (16 + 5 * math.sin(d / 93)))
        z = k.height_at(x, y)
        art.box((x, y, z - 0.86), (37.8, 1.54, 2.11), heading(d), lin(0x485D31))
        art.roof((x, y, z + 1.22), 37.93, 1.45, 0.36, heading(d), lin(0x6D7C40))


def course_boards(k, art):
    for d, side, text in (
        (12852, 1, "2.2 KM"),
        (14672, -1, "300 M"),
        (14990, 1, "KWAREMONT"),
    ):
        site = Plot(k, art, d, side * 4.34, 0.37 * side)
        site.box(0, 0, -0.4, 0.17, 0.17, 3.54, SLATE)
        site.box(0, 0, 2.33, 0.15, 2.03, 0.99, CHARCOAL)
        site.box(-0.069, 0, 3.25, 0.09, 2.04, 0.14, AMBER)
        site.sign(text, -0.13, 0, 2.67, 0.52, 1.8, LIME)
    for d in (12800, 15000):
        grade = k.road.s[k.road.index(d)]["g"] / 100
        for sign in (-1, 1):
            stripe = []
            for a, u in ((-0.16, 0), (-0.16, 2.75), (0.16, 2.75), (0.16, 0)):
                stripe.append(k.road.pos(d + a, u * sign, 0.116 - 0.024 * u))
            art.face(stripe if sign < 0 else stripe[::-1], (lin(0xE8CB42),) * 4)
        yaw = heading(d)
        words(
            art,
            "OUDE KWAREMONT",
            k.road.pos(d - 2, 0, 0.119),
            (math.sin(yaw), -math.cos(yaw), 0),
            (math.cos(yaw), math.sin(yaw), grade),
            0.74,
            4.78,
            0xF9EFCE,
        )


def scenery(k):
    art = Painted(k)
    trees = pictured(k, "KwaremontTrees")
    farm(k, art)
    cafe(k, art)
    church(k, art)
    ridge(k, art)
    field_lines(k, art)
    roadside(k, art)
    course_boards(k, art)
    village(k, art, pictured(k, "KwaremontFronts"))
    marquees(k, art, pictured(k, "KwaremontBars"))
    for d in range(0, 16400, 26):
        for side in (-1, 1):
            if 37 < d < 172 or 13310 < d < 13725 or 15210 < d < 15420:
                continue
            if 13900 < d < 14310 and (side == 1 or 14106 < d < 14180):
                continue
            off = side * k.rng.uniform(13.5 if 12764 < d < 14972 else 7.7, 28)
            x, y, _ = k.road.pos(d, off)
            z = k.height_at(x, y) - 0.25
            variant = k.rng.randrange(4)
            u = variant % 2 * 0.5
            v = variant // 2 * 0.5
            h = k.rng.uniform(9.3, 15.2)
            w = h * (0.30 if variant < 2 else 0.58)
            angle = heading(d) + k.rng.uniform(-0.44, 0.44)
            dx, dy = -w * 0.5 * math.sin(angle), w * 0.5 * math.cos(angle)
            picture(
                trees,
                (
                    (x - dx, y - dy, z),
                    (x + dx, y + dy, z),
                    (x + dx, y + dy, z + h),
                    (x - dx, y - dy, z + h),
                ),
                ((u, v), (u + 0.5, v), (u + 0.5, v + 0.5), (u, v + 0.5)),
            )
    for d, label in (
        (12862, "ALLEZ!"),
        (13583, "ELISE"),
        (14058, "WOUT"),
        (14669, "LOTTE"),
        (14772, "KWAREMONT"),
    ):
        yaw = heading(d)
        x, y, z = k.road.pos(d, 0, 0.125)
        # The letter surface follows the grade so the uphill edge stays above the cobbles.
        slope = k.road.s[k.road.index(d)]["g"] / 100
        words(
            art,
            label,
            (x, y, z),
            (math.sin(yaw), -math.cos(yaw), 0),
            (math.cos(yaw), math.sin(yaw), slope),
            1.52,
            4.7,
            0xEAE4C7,
        )
    steel = lin(0x9DA4A0)
    for d in range(13270, 14860, 4):
        for side in (-1, 1):
            pts = [k.road.pos(d + step, side * 3.48) for step in (0, 3.9)]
            for lift in (0.19, 0.98):
                beam(
                    art,
                    (*pts[0][:2], pts[0][2] + lift),
                    (*pts[1][:2], pts[1][2] + lift),
                    0.04,
                    0.045,
                    steel,
                )
            for step in (0, 0.95, 1.95, 2.95, 3.9):
                x, y, z = k.road.pos(d + step, side * 3.48)
                art.tube((x, y, z - 0.1), 0.022, 0.022, 1.1, steel, steel, 5)
    for i, d in enumerate(range(13266, 14871, 17)):
        # Native course coordinates point left, while the rider's lane points right.
        side = -1 if i % 2 else 1
        x, y, z = k.road.pos(d, side * 3.84)
        art.tube((x, y, z - 0.24), 0.045, 0.038, 3.62, steel, steel, 7)
    for d, label in ((12802, "OUDE KWAREMONT"), (13998, "1 KM"), (14990, "KWAREMONT")):
        yaw = heading(d)
        x, y, z = k.road.pos(d)
        for side in (-1, 1):
            art.tube(k.road.pos(d, side * 3.63), 0.085, 0.085, 4.85, steel, steel, 8)
        art.box((x, y, z + 4.08), (0.22, 7.5, 0.76), yaw, lin(0xF6CB24))
        words(
            art,
            label,
            (x - 0.14 * math.cos(yaw), y - 0.14 * math.sin(yaw), z + 4.23),
            (math.sin(yaw), -math.cos(yaw), 0),
            (0, 0, 1),
            0.49,
            6.9,
            0x222822,
        )
    return {"efforts": 0}


THEME = {
    "lay": route,
    "surface_builder": surface,
    "land_builder": terrain,
    "terrain": {"sea": False},
    "land": {"mid": 0x77815B},
    "road_half_width": 3.05,
    "sky": [0xEBEFE7, 0xD2DDE3, 0xBDD1DB, 0x9DB7C9, 0x86A6BE],
    "haze": 0xC5D1D2,
    "light": [0xFAF0DD, 1.58],
    "fill": [0xCCD4D2, 0xA7987F],
    "sun_altitude": 0.45,
    "sun_azimuth": -0.86,
    "sun_radius": 46,
}
