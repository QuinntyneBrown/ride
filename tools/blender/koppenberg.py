"""The farm lanes at Melden and the wet, sunken cobbled climb above the village."""

import bisect
import math
import sys

from bondi import beam, words
from iten_landmarks import picture, pictured
from koppenberg_scenery import steengat
from worldkit import Painted, lin, smooth


def bearing(d):
    return (
        0.19 * math.sin(d / 224)
        + 0.07 * math.sin(d / 77)
        - 0.72 * (smooth(620, 930, d) - smooth(1190, 1510, d))
        + 0.84 * (smooth(4740, 5090, d) - smooth(5260, 5540, d))
    )


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length
    x = y = 0
    z = 37
    rows = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        stage = next((s for s in stages if d < s["to"]), stages[-1])
        grade = (stage["level"] - mean) * 0.006
        # The main 22% kick sits within the first three-minute low-cadence effort.
        if 1650 <= d < 2580:
            grade += (0.22 - grade) * smooth(2170, 2310, d) * (1 - smooth(2430, 2540, d))
        if d < 0 or d >= length:
            grade = 0
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": z,
                "h": bearing(d),
                "k": bearing(d + 0.5) - bearing(d - 0.5),
                "g": 100 * grade,
            }
        )
        z += grade * bc.STEP
        x += math.cos(bearing(d + bc.STEP / 2)) * bc.STEP
        y += math.sin(bearing(d + bc.STEP / 2)) * bc.STEP
    return rows, stages, length, mean, 0.6


def chute(d):
    return smooth(930, 1100, d) * (1 - smooth(4970, 5170, d))


def width(d):
    return 2.64 - 1.02 * chute(d)


def pavement(f):
    """A 26% half-strip under the bike and a shallow side channel."""
    x = abs(f)
    return 0.047 * (1 - max(0.26, x)) - 0.08 * max(0.26, x) ** 4


def surface(road, st, length, col, theme):
    bc = sys.modules[type(road).__module__]
    stones = bc.Builder("KoppenbergSetts", "terrain")
    lanes = bc.Builder("ConcreteLanes", "terrain")
    stones.uvs = []
    for mesh in (stones, lanes):
        mesh.colours = []
    for i in range(len(road.s) - 1):
        d = road.s[i]["d"]
        cobbled = 972 < d < 5040
        mesh = stones if cobbled else lanes

        # Two repeats along a four-metre step. Keep the coordinates small
        # enough to retain sharp joints after mesh quantization.
        def edge(j, f, drop=0):
            return road.at(j, f * width(road.s[j]["d"]), pavement(f) + drop)

        def strip(a, b, tone, drain=False, i=i, mesh=mesh, cobbled=cobbled):
            mesh.quad(edge(i, a), edge(i + 1, a), edge(i + 1, b), edge(i, b))
            mesh.colours.extend((lin(tone),) * 4)
            if not cobbled:
                return
            for t, u in ((0, a), (1, a), (1, b), (0, b)):
                offset = u * width(road.s[i + t]["d"])
                # Vary the longitudinal spacing without breaking the
                # repeating texture as one road sample meets the next.
                y = 2 * t + 0.229 * math.sin((i + t) * 2.214) + 0.116 * math.sin(offset * 2.1)
                x = offset * 0.424 + 0.158 + 0.081 * math.cos((i + t) * 1.137)
                mesh.uvs.append((y, offset * 0.61) if drain else (x, y))

        if cobbled:
            strip(-0.26, 0.26, 0xC4D0DA)
            for s in (-1, 1):
                for a, b, color in (
                    (0.26, 0.742, 0xB2AFA8),
                    (0.742, 0.76, 0x584E37),
                    (0.76, 0.919, 0x989885),
                    (0.919, 0.938, 0x44442E),
                    (0.938, 1, 0x848046),
                ):
                    strip(a if s == 1 else -b, b if s == 1 else -a, color, a >= 0.742)
        else:
            strip(-0.26, 0.26, 0x9E9B92 if i % 3 == 0 else 0xA39F95)
            for s in (-1, 1):
                for a, b in ((0.26, 0.784), (0.784, 1)):
                    strip(a if s == 1 else -b, b if s == 1 else -a, 0x999A8F if a < 0.5 else 0x878579)
        for s in (-1, 1):
            mesh.quad(edge(i, s), edge(i + 1, s), edge(i + 1, s, -0.211), edge(i, s, -0.211))
            mesh.colours.extend((lin(0x676041),) * 4)
            if cobbled:
                mesh.uvs.extend(((0, 0), (2, 0), (2, 0.16), (0, 0.16)))
    for mesh in (stones, lanes):
        mesh.build(col)


def land(road, col, theme, bc):
    mesh = bc.Builder("MeldenFields", "terrain")
    mesh.colours = []
    centres = [p["x"] for p in road.s]

    def height(p, off):
        d = p["d"]
        distance = abs(off)
        ch = chute(d)
        bank = smooth(1.57, 5, distance) * (2 + 0.74 * math.sin(d / 35)) * ch
        valleys = (
            9 * math.cos(d / 146 + off / 189)
            + 7 * math.sin(d / 228 - off / 89)
            - 9
            - 64 * smooth(4600, 5200, d) * smooth(32, 270, off)
        )
        return p["z"] - 0.17 + bank + smooth(11, 132, distance) * valleys

    def height_at(x, y):
        i = min(len(centres) - 1, bisect.bisect_left(centres, x))
        for _ in range(2):
            p = road.s[i]
            delta = (x - p["x"]) * math.cos(p["h"]) + (y - p["y"]) * math.sin(p["h"])
            i = road.index(p["d"] + delta)
        p = road.s[i]
        off = -(x - p["x"]) * math.sin(p["h"]) + (y - p["y"]) * math.cos(p["h"])
        # Rails run at a steady height on the 22% ramp, even between samples.
        forward = (x - p["x"]) * math.cos(p["h"]) + (y - p["y"]) * math.sin(p["h"])
        return height(p, off) + forward * p["g"] * 0.01

    last = None
    for i in range(0, len(road.s), 2):
        p = road.s[i]
        row = []
        for off in (
            -870,
            -560,
            -320,
            -190,
            -115,
            -71,
            -39,
            -17,
            -7,
            -5,
            -4.2,
            -3.36,
            -2.6,
            -2.12,
            -1.5,
            0,
            1.5,
            2.12,
            2.6,
            3.36,
            4.2,
            5,
            7,
            17,
            39,
            71,
            115,
            190,
            320,
            560,
            870,
        ):
            x, y, _ = road.at(i, off)
            tilled = abs(off) > 35 and int((p["d"] + off * 0.09) // 126 + abs(off) // 88) % 4 == 0
            tone = 0x8F724D if tilled else 0x72983D if math.cos(p["d"] / 85 + off / 64) > 0.05 else 0x899A4D
            if abs(off) < 5:
                tone = 0x567C33 if abs(off) > 2.6 else 0x776439 if abs(off) > 1.55 else 0x584530
            row.append(((x, y, height(p, off)), lin(tone)))
        if last:
            for a, b, c, e in zip(last, last[1:], row[1:], row):
                mesh.quad(a[0], e[0], c[0], b[0])
                mesh.colours.extend((a[1], e[1], c[1], b[1]))
        last = row
    return mesh.build(col), height_at


def buildings(k, art):
    for station in (221, 337, 645, 792, 1340, 2790, 4070, 5100, 5490):
        side = k.rng.choice((-1, 1))
        x, y, _ = k.road.pos(station, side * k.rng.uniform(12, 25))
        z = k.height_at(x, y)
        yaw = bearing(station) + 0.12
        art.box((x, y, z - 0.35), (14, 6.4, 4.7), yaw, lin(0x95654F))
        art.roof((x, y, z + 4.35), 14.5, 6.8, 3.25, yaw, lin(0x665A53))
        along = (math.cos(yaw), math.sin(yaw))
        out = (side * math.sin(yaw), -side * math.cos(yaw))
        corner = (x + out[0] * 3.22, y + out[1] * 3.22, z)
        for u in (-5.1, -2.6, 1.5, 4.4):
            art.panel(corner, along, out, u - 0.54, u + 0.54, 0.8, 2.45, 0.04, lin(0xD6C5A3))
            art.panel(corner, along, out, u - 0.40, u + 0.40, 0.92, 2.32, 0.06, lin(0x545F63))


def scenery(k):
    art = Painted(k)
    buildings(k, art)
    trees = pictured(k, "KoppenbergTrees")
    for d in range(15, 5720, 13):
        wood = 4450 < d < 5075
        if not wood and d % 4 == 0:
            continue
        for side in (-1, 1):
            off = side * (
                k.rng.uniform(7.8, 16.9)
                if wood
                else k.rng.uniform(10.4, 14)
                if d < 910 or d > 5090
                else k.rng.uniform(18, 35)
            )
            if d < 170 or 965 < d < 1156 or 5140 < d < 5510:
                continue
            x, y, _ = k.road.pos(d, off)
            z = k.height_at(x, y) - 0.30
            variant = k.rng.randrange(2) + (2 if wood else 0)
            u = variant % 2 * 0.5
            v = (variant // 2) * 0.5
            angle = bearing(d) + k.rng.uniform(-0.35, 0.35)
            h = k.rng.uniform(9, 15) if wood else k.rng.uniform(12, 17)
            w = min(2 * (abs(off) - 2.2), h * (0.92 if wood else 0.844))
            dx, dy = -w * math.sin(angle) * 0.5, w * math.cos(angle) * 0.5
            picture(
                trees,
                ((x - dx, y - dy, z), (x + dx, y + dy, z), (x + dx, y + dy, z + h), (x - dx, y - dy, z + h)),
                ((u, 0.5 - v), (u + 0.5, 0.5 - v), (u + 0.5, 0.999 - v), (u, 0.999 - v)),
            )
    # A continuous upper rail and individual metal uprights follow the steep grade.
    steel = lin(0x9FA5A0)
    for start, end in ((985, 1145), (2230, 2455), (3490, 3940), (4810, 5010)):
        for side in (-1, 1):
            for d in range(start, end, 3):
                if (side < 0 and 1057 < d < 1098) or 4873 <= d < 4941:
                    continue
                off = side * 2.26
                x, y, _ = k.road.pos(d, off)
                z = k.height_at(x, y)
                x1, y1, _ = k.road.pos(d + 2.85, off)
                z1 = k.height_at(x1, y1)
                for h in (0.21, 1.03):
                    beam(art, (x, y, z + h), (x1, y1, z1 + h), 0.037, 0.038, steel)
                for u in (0, 0.2, 0.4, 0.6, 0.8, 1):
                    bx = x + (x1 - x) * u
                    by = y + (y1 - y) * u
                    bz = z + (z1 - z) * u
                    art.tube(
                        (bx, by, bz + (-0.09 if u in (0, 1) else 0.17)),
                        0.029,
                        0.029,
                        (1.14 if u in (0, 1) else 0.869),
                        steel,
                        steel,
                        5,
                    )
                if d % 2 == 0:
                    beam(
                        art,
                        k.road.pos(d, off - side * 0.353, z - k.road.pos(d)[2] + 0.046),
                        k.road.pos(d + 0.211, off + side * 0.421, z - k.road.pos(d)[2] + 0.065),
                        0.062,
                        0.073,
                        steel,
                    )
    for i, d in enumerate(
        (
            1015,
            1075,
            1100,
            2245,
            2295,
            2340,
            2399,
            2410,
            2433,
            3515,
            3573,
            3628,
            3695,
            3749,
            3754,
            3762,
            3774,
            3781,
            3800,
            3835,
            3880,
            4825,
            4870,
            4958,
        )
    ):
        side = 1 if i % 2 else -1
        x, y, _ = k.road.pos(d, -side * 3)
        z = k.height_at(x, y)
        art.tube((x, y, z), 0.041, 0.037, 3.18, steel, lin(0xB5AEA1), 8)
    # Plough lines have perspective and parallax where they run past the farm lanes.
    earth = lin(0x705E4A)
    for d in range(30, 730, 6):
        for off in range(18, 77, 4):
            x, y, _ = k.road.pos(d, off)
            x1, y1, _ = k.road.pos(d + 6, off)
            z = k.height_at(x, y)
            z1 = k.height_at(x1, y1)
            art.face(
                (
                    (x, y - 0.23, z + 0.03),
                    (x1, y1 - 0.23, z1 + 0.03),
                    (x1, y1 + 0.23, z1 + 0.03),
                    (x, y + 0.23, z + 0.03),
                ),
                (earth,) * 4,
            )
    for d, label in ((975, "KOPPENBERG"), (2404, "22%"), (4860, "TOP")):
        x, y, z = k.road.pos(d, -3.5)
        z = k.height_at(x, y)
        yaw = bearing(d)
        art.box((x, y, z), (0.09, 0.09, 2.19), yaw, lin(0x686D68))
        art.box((x, y, z + 2.03), (0.12, 2.1, 0.85), yaw, lin(0xFFE520))
        words(
            art,
            label,
            (x - 0.075 * math.cos(yaw), y - 0.075 * math.sin(yaw), z + 2.16),
            (math.sin(yaw), -math.cos(yaw), 0),
            (0, 0, 1),
            0.57 if d == 2404 else 0.32,
            1.9,
            0x202729,
        )
    steengat(k, art, trees, width, pavement)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "surface_builder": surface,
    "land_builder": land,
    "terrain": {"sea": False},
    "land": {"mid": 0x798860},
    "road_half_width": 2.2,
    "sky": [0xF6EBD7, 0xE5E2D4, 0xB8CFD3, 0x89AABC, 0x637B9D],
    "haze": 0xC7CBC1,
    "light": [0xFFE8CB, 1.89],
    "fill": [0xD3E7F2, 0x88967B],
    "sun_altitude": 0.41,
    "sun_azimuth": 1.83,
    "sun_radius": 39,
}
