"""A cobbled race up Montmartre. The GCN route stays independent of the scenery."""

import math

from iten_landmarks import picture, pictured
from montmartre_basilica import sacre_coeur
from montmartre_landmarks import Village
from worldkit import lin


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length
    grades = {"warm-up": 3, "work": 8, "recover": 4, "cool-down": 2, "steady": 5}
    x = y = 0
    z = 61
    rows = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        stage = next((s for s in stages if d < s["to"]), stages[-1])
        grade = grades[stage["kind"]] + 1.6 * math.sin(d / 42)

        def heading(v):
            return -math.radians(30) * math.sin(v / 60) * math.cos(v / 162 + 1)

        h = heading(d)
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": z,
                "h": h,
                "k": heading(d + 0.5) - heading(d - 0.5),
                "g": grade,
            }
        )
        h = heading(d + bc.STEP * 0.5)
        x += bc.STEP * math.cos(h)
        y += bc.STEP * math.sin(h)
        z += bc.STEP * grade / 100
    return rows, stages, length, mean, 0.08


def road(r, st, length, col, bc):
    # Keep the riding surface on the original triangles. The darker edges
    # suggest the shallow gutter and the shadows under the kerb.
    paves = bc.Builder("ParisPaves", "terrain")
    walk = bc.Builder("ButteWalk", "terrain")
    paves.colours, walk.colours = [], []
    for i in range(len(r.s) - 1):
        for side in (-1, 1):

            def strip(mesh, u, h, v, k, tint, i=i, side=side):
                corners = (
                    r.at(i, u * side, h),
                    r.at(i + 1, u * side, h),
                    r.at(i + 1, v * side, k),
                    r.at(i, v * side, k),
                )
                mesh.quad(*corners[::side])
                mesh.colours.extend([lin(tint)] * 4)

            strip(paves, 0, 0.026, 4.07, 0.026, 0xBAC1CC)
            strip(walk, 3.81, 0.037, 4.05, 0.037, 0x656670)
            strip(walk, 4.04, 0.033, 4.05, 0.161, 0x665951)
            strip(walk, 4.05, 0.161, 4.28, 0.161, 0xE9D7B6)
            strip(walk, 4.28, 0.148, 4.33, 0.148, 0x846F61)

            # Shadow falls across the paving towards the gutter. The
            # brighter patches open up in the gaps between the houses.
            def tint(j, width, side=side):
                open_sky = math.sin(0.231 * j + side * 1.623) + 0.66 * math.sin(
                    0.903 * j - side
                )
                t = min(1, max(0, 0.27 * (width - 3.9) + 0.16 * open_sky + 0.11 * side))
                light = lin(0xC6B6A0)
                shadow = lin(0x716B73)
                return tuple(a + (b - a) * t for a, b in zip(light, shadow))

            for u, v in ((4.33, 4.7), (4.7, 6.1), (6.1, 8.03), (8.03, 18)):
                strip(walk, u, 0.148, v, 0.148, 0xA79787)
                hues = (tint(i, u), tint(i + 1, u), tint(i + 1, v), tint(i, v))
                walk.colours[-4:] = hues[::side]
    paves.build(col)
    walk.build(col)


def land(r, col, theme, bc):
    b = bc.Builder("Butte", "terrain")
    b.colours = []
    for i in range(0, len(r.s) - 3, 3):

        def point(j, u):
            p = r.s[j]
            x, y, z = r.at(j, u)
            blend = min(1, max(0, (abs(u) - 12) / 45))
            return (
                x + (p["x"] - x) * blend,
                y + (p["y"] + u - y) * blend,
                z - 0.17 + max(0, abs(u) - 15) * 0.055,
            )

        for x, y in ((-360, -60), (-60, -12), (-12, 12), (12, 60), (60, 360)):
            b.quad(point(i, x), point(i + 3, x), point(i + 3, y), point(i, y))
            b.colours.extend([lin(0x697742)] * 4)
    b.build(col)

    def sample(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        return r.s[i]["z"] - 0.13

    return None, sample


def encouragement(k):
    paint = pictured(k, "ButtePaint")
    for start in (6016, 6040, 6080):
        for second in range(2):
            i = k.road.index(start + second * 8)
            # Left is positive in Blender. Keep the letters right-reading
            # from the saddle and put each half on its own road segment.
            for j in (0, 1):
                left, right = 2.42, -2.42
                a, b = k.road.at, i + j
                u, v = second * 0.5, j * 0.5
                picture(
                    paint,
                    (
                        a(b, left, 0.048),
                        a(b, right, 0.048),
                        a(b + 1, right, 0.048),
                        a(b + 1, left, 0.048),
                    ),
                    ((u, v), (u + 0.5, v), (u + 0.5, v + 0.5), (u, v + 0.5)),
                )


def scenery(k):
    village = Village(k)
    village.streets()
    village.cafes()
    village.harvest()
    village.square()
    village.stairs()
    sacre_coeur(village)
    encouragement(k)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": road,
    "terrain": {"sea": False},
    "road_half_width": 4.05,
    "land": {"mid": 0xAD9B77},
    "sky": [0xF7CEA0, 0xEBD6B7, 0x8DD6FB, 0x479BE1, 0x2762B8],
    "haze": 0xF0D6B7,
    "light": [0xFFE3AF, 2.5],
    "fill": [0xDDE6FD, 0xC89A72],
    "sun_radius": 9,
    "sun_altitude": 0.41,
    "sun_azimuth": 0.91,
    "chunks": {"Land": 1},
}
