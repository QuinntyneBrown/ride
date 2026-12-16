"""The Pehoé gravel, its windward lakeshore, layered Cuernos and granite towers."""

import itertools
import math

from iten_landmarks import picture, pictured, site
from paine_places import LAKE, Plot, landmarks
from worldkit import Painted, lin, smooth

PROFILE = (
    (0, 93),
    (1500, 108),
    (2800, 98),
    (4400, 136),
    (5200, 112),
    (7000, 96),
    (7510, 114),
    (8100, 103),
    (9900, 173),
    (11100, 134),
    (13025, 95),
)
UV = ((0, 0), (1, 0), (1, 1), (0, 1))


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length

    def height(d):
        for (a, lo), (b, hi) in itertools.pairwise(PROFILE):
            if d <= b:
                work = sum(
                    (s["level"] - mean) * max(0, min(d, s["to"]) - s["from"])
                    for s in stages
                )
                return (
                    lo
                    + (hi - lo) * smooth(a, b, d)
                    + 1.5 * math.sin(d / 186)
                    + 0.00055 * work
                )
        return PROFILE[-1][1]

    def head(d):
        return (
            0.19 * math.sin(d / 232)
            + 0.21 * math.sin(d / 628)
            - 0.08 * math.cos(d / 145)
        )

    rows = []
    x = y = 0
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        h = head(d)
        z = height(d)
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": z,
                "h": h,
                "k": head(d + 0.5) - head(d - 0.5),
                "g": 100 * (height(d + bc.STEP) - z) / bc.STEP,
            }
        )
        x += bc.STEP * math.cos(head(d + bc.STEP * 0.5))
        y += bc.STEP * math.sin(head(d + bc.STEP * 0.5))
    return rows, stages, length, mean, 0.11


def road(r, st, length, col, bc):
    gravel = bc.Builder("PehoeGravel", "terrain")
    gravel.colours = []
    gravel.uvs = []

    # Ripio has two pale compacted wheel tracks, not a constant asphalt stripe.
    # Use the same boundaries for both rows of each quad on a bend.
    def strips(i):
        s = r.s[i]["d"]
        wander = 0.29 * math.sin(s / 19) + 0.135 * math.cos(s / 5)
        width = 0.293 + 0.104 * math.sin(s / 7)
        rut1 = wander - 1.32
        rut2 = wander + 1.35
        return (
            -4.41,
            -3.65,
            rut1 - width,
            rut1 + width,
            rut2 - width,
            rut2 + width,
            3.65,
            4.41,
        )

    colours = (0xAC8761, 0xC6A67F, 0xD3BA95, 0xC8AA85, 0xD3BA95, 0xC6A67F, 0xAC8761)
    for i in range(len(r.s) - 1):
        a, b = strips(i), strips(i + 1)
        for j, c in enumerate(colours):
            pts = (
                r.at(i, a[j], 0.034),
                r.at(i + 1, b[j], 0.034),
                r.at(i + 1, b[j + 1], 0.034),
                r.at(i, a[j + 1], 0.034),
            )
            gravel.quad(*pts)
            gravel.colours.extend([lin(c)] * 4)
            gravel.uvs.extend((x / 2.36, y / 2.36) for x, y, z in pts)
    gravel.build(col)


def shore(d):
    normal = 49 + 15 * math.sin(d / 315) + 9 * math.cos(d / 156)
    # Small bays open below the lookout, the moraine and the trestle landing.
    for at, r in ((2240, 255), (7220, 135), (9820, 375), (12540, 212)):
        normal += (24 - normal) * (1 - smooth(50, r, abs(d - at)))
    return normal


def land(r, col, theme, bc):
    ground = bc.Builder("Patagonian steppe", "terrain")
    ground.colours = []
    lake = bc.Builder("PehoeWater", "terrain")
    lake.colours = []

    def point(i, v):
        s = r.s[i]
        d = s["d"]
        x, y, z = r.at(i, v)
        f = smooth(14, 83, abs(v))
        # Open the far end of each cross section onto a common lake plane.
        x += (s["x"] - x) * f
        y += (s["y"] + v - y) * f
        if v > 0:
            z += (LAKE - 1.21 - z) * smooth(5.38, shore(d), v)
        else:
            z += (3.24 + 2 * math.sin(d / 79) + 1.97 * math.cos(d / 28)) * smooth(
                10, 52, -v
            )
            z += (14 + 9 * math.cos(d / 76)) * smooth(36, 128, -v)
            z += (77 + 13 * math.cos(d / 74) + 19 * math.sin(d / 42)) * smooth(
                119, 469, -v
            )
        return x, y, z - 0.102

    bands = (
        (-960, 0x454747),
        (-410, 0x5D514B),
        (-218, 0x736647),
        (-101, 0x898048),
        (-49, 0x9A8F4D),
        (-24, 0xB59850),
        (-10, 0xC5AA62),
        (-6.5, 0xB1884A),
        (6.5, 0xBB944C),
        (11, 0xAB9249),
        (18, 0x887950),
        (29, 0x756949),
        (51, 0x665A48),
        (82, 0x4B544E),
    )

    def tint(x, y, c):
        n = math.sin(x * 0.109 + y * 0.076) * 0.6 + math.cos(x * 0.049 - y * 0.38) * 0.4
        return lin(c + int(15 * n) * 0x010101)

    for i in range(0, len(r.s) - 3, 3):
        j = i + 3
        for (a, c), (b, e) in itertools.pairwise(bands):
            pts = (point(i, a), point(j, a), point(j, b), point(i, b))
            ground.quad(*pts)
            ground.colours.extend(
                tint(x, y, colour) for (x, y, z), colour in zip(pts, (c, c, e, e))
            )
        for a, b, c, e in (
            (14, 42, 0x99D0AB, 0x4CC0B1),
            (42, 113, 0x4CC0B1, 0x139CA7),
            (113, 335, 0x139CA7, 0x167D90),
            (335, 1500, 0x167D90, 0x397E91),
        ):
            corners = ((i, a), (j, a), (j, b), (i, b))
            lake.quad(*[(*point(k, v)[:2], LAKE) for k, v in corners])
            lake.colours.extend(map(lin, (c, c, e, e)))
    ground.build(col)
    lake.build(col)

    def sample(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        s = r.s[i]
        v = (y - s["y"]) * math.cos(s["h"]) - (x - s["x"]) * math.sin(s["h"])
        return point(i, v)[2]

    return None, sample


def skyline(k):
    """A curved relief backs the broken rock faces of the opposite shore.

    Keep the source ratios close to the artwork. The glassy tarn feeds a deep
    glacial trench below the three plainer towers, well apart from the Cuernos.
    """
    for name, station, offset, width, high in (
        ("CuernosRelief", 2380, 1080, 1580, 624),
        ("TorresRelief", 9940, 956, 1288, 534),
    ):
        relief = pictured(k, name)
        at, _ = site(k, station, offset)
        base = LAKE - 14 - k.road.pos(station)[2]

        def cliff(u, v, at=at, width=width, base=base, high=high):
            depth = (
                51 * math.cos(u * math.tau)
                + 37 * v
                + 23 * math.sin(u * math.tau * 3) * v
            )
            taper = 0.08 + 0.92 * smooth(0, 0.115, u) * (1 - smooth(0.878, 1, u))
            return at((u - 0.5) * width, depth, base + high * v * taper)

        for col in range(38):
            for row in range(10):
                u = col / 38
                v = row / 10
                uv = ((u, v), (u + 1 / 38, v), (u + 1 / 38, v + 0.1), (u, v + 0.1))
                picture(relief, tuple(cliff(x, y) for x, y in uv), uv)

    # The bank and near lake overlap. Beyond the near mesh the water continues
    # to the beaches without a visibility cut at the end of the streamed section.
    k.B["PaineFarShore"] = type(k.B["terrain"])("PaineFarShore", "terrain")
    bank = Painted(k, "PaineFarShore")

    def bank_point(d, band):
        row = k.s[k.road.index(d)]
        bend = 69 * math.sin(d / 243) + 49 * math.cos(d / 472)
        valley = 0.54 - 0.46 * (1 - smooth(390, 950, abs(d - 9880)))
        profile = (
            (224, -0.42),
            (546 + bend, -0.15),
            (589 + bend, 1.8),
            (655 + bend, 19 + 9 * math.sin(d / 33)),
            (760 + bend, 43 + 21 * math.cos(d / 94)),
            (880 + bend, 77 + 23 * math.sin(d / 28)),
            (1040 + bend, 113 + 29 * math.sin(d / 109)),
            (1440 + bend, 133 + 28 * math.cos(d / 229)),
            (2060, 101 + 28 * math.cos(d / 217)),
        )
        v, z = profile[band]
        relief = 0.19 * math.sin(d / 7.58 + band) + 0.13 * math.cos(d / 18.4)
        return row["x"], row["y"] + v + 52 * relief, LAKE + z * valley * (1 + relief)

    for d in range(-77, 13214, 23):
        for j, c in enumerate(
            (
                0x227E91,
                0x547D72,
                0x685C48,
                0x534E39,
                0x48423F,
                0x424646,
                0x4C5960,
                0x637788,
            )
        ):
            pts = (
                bank_point(d, j),
                bank_point(d + 23, j),
                bank_point(d + 23, j + 1),
                bank_point(d, j + 1),
            )
            dye = lin(
                c + int(9 * math.sin(d / 35 + j) + 5 * math.cos(d / 6.2)) * 0x010101
            )
            bank.face(pts, (dye,) * 4)

    # Low projecting headlands stay below the snow line. Explicitly open the
    # cirque around the Torres rather than running hills past all three faces.
    for station, offset, height in (
        (795, 780, 52),
        (3530, 867, 57),
        (4890, 862, 81),
        (6620, 961, 92),
        (8040, 906, 68),
        (11200, 824, 77),
    ):
        p = Plot(k, bank, station, offset, LAKE)
        for j in range(28):
            t = j / 27
            x = (j - 13) * 29
            h = (
                height
                * (0.22 + 0.85 * math.sin(math.pi * t))
                * (1 + 0.133 * math.sin(j * 1.81))
            )
            p.knoll(
                x,
                37 * math.sin(j * 0.48),
                -11,
                137,
                h * 2.86,
                h,
                0x323F42,
                0x627273,
                j,
                8,
            )

    ranges = (
        # Paine Grande. The ice cap and the high saddle on its left are continuous.
        (
            2380,
            1080,
            (
                (-1694, 100),
                (-1472, 294),
                (-1391, 291),
                (-1304, 353),
                (-1248, 381),
                (-1176, 418),
                (-1070, 413),
                (-1004, 575),
                (-951, 591),
                (-877, 563),
                (-862, 602),
                (-816, 571),
                (-731, 466),
                (-685, 423),
                (-576, 351),
                (-438, 137),
            ),
            0.113,
            0.928,
            0.657,
        ),
        # A lower, broken spur above the hotel, without another set of horns.
        (
            12540,
            1287,
            (
                (-1747, 36),
                (-1430, 144),
                (-1375, 185),
                (-1125, 161),
                (-842, 241),
                (-732, 224),
                (-645, 321),
                (-530, 389),
                (-442, 334),
                (-320, 418),
                (-283, 420),
                (-221, 392),
                (-112, 326),
                (-57, 310),
                (82, 273),
                (190, 191),
                (470, 222),
                (615, 207),
                (770, 145),
                (960, 120),
                (1210, 57),
            ),
            0.939,
            0.07,
            0.587,
        ),
    )
    for d, left, crest, start, end, h in ranges:
        glacier(k, d, left, crest, start, end, h)
    moraine(k, bank)


def glacier(k, d, left, crest, u0, u1, limit):
    # Drape the ice-and-scree section of the relief map on independent rock
    # ribs. UVs follow height, preserving the dark foothills below the ice.
    plot = Plot(k, None, d, left, LAKE)
    face = k.B["CuernosRelief"]
    rng = k.rng
    maximum = max(z for x, z in crest)
    rows = []
    for (x0, z0), (x1, z1) in itertools.pairwise(crest):
        for i in range(6):
            x = x0 + (x1 - x0) * i / 6
            h = z0 + (z1 - z0) * i / 6 + rng.uniform(-11, 11)
            v = rng.uniform(0, 46)
            row = []
            u = u0 + (u1 - u0) * (x - crest[0][0]) / (crest[-1][0] - crest[0][0])
            for j in range(10):
                t = j / 9
                bevel = rng.uniform(-9, 9) * math.sin(t * math.pi)
                pos = plot.p(
                    x - 28 * (1 - t) + bevel * 0.69,
                    226 + v * 0.48 + 135 * (t - 1) + bevel * 0.6,
                    h * t - 7 + bevel,
                )
                row.append((pos, (u, 0.018 + limit * t * h / maximum)))
            rows.append(row)
    for a, b in itertools.pairwise(rows):
        for j in range(9):
            points = (a[j], b[j], b[j + 1], a[j + 1])
            picture(face, tuple(p[0] for p in points), tuple(p[1] for p in points))


def moraine(k, bank):
    # Moraine arcs break up the straight shore between the ice and the tarn.
    p = Plot(k, bank, 9940, 956, LAKE)
    rng = k.rng
    for side in (-1, 1):
        for i in range(52):
            x = side * (254 + i * 9.62)
            y = -42 - i * 6.03 + 24 * math.cos(i * 0.33)
            high = 16 + 0.75 * i + 8 * math.sin(i * 0.27)
            p.knoll(x, y, -7, 74, 113, high, 0x343F46, 0x725E4F, i, 7)
            for j in range(3):
                r = rng.uniform(7, 19)
                p.knoll(
                    x + rng.uniform(-52, 48),
                    y - 62,
                    -1,
                    r,
                    r * 1.3,
                    1.11 * r,
                    0x343741,
                    0x686663,
                    i + j,
                    5,
                )


def steppe_sprites(k):
    """Rooted crossed blades at an angle to the prevailing wind. Crop inside
    each silhouette on the existing atlas, including the transparent gutters."""
    grass = pictured(k, "Coiron")
    animals = pictured(k, "Guanacos")
    rng = k.rng

    def clump(group, d, v, w, h, u0, u1, angles):
        # Near the long side views the camera passes over this verge. Use the
        # solid seed heads here so that no atlas edge cuts across the rider.
        if v < 0 and any(abs(d - at) < 19 for at in (2240, 7220, 9820, 12540)):
            return
        at, _ = site(k, d, v)
        x, y, z = at(0, 0)
        base = k.height_at(x, y) - z - 0.104
        uv = ((u0, 0.033), (u1, 0.033), (u1, 0.96), (u0, 0.96))
        for a in angles:
            dx = w * 0.5 * math.cos(a)
            dy = w * 0.5 * math.sin(a)
            picture(
                group,
                (
                    at(-dx, -dy, base),
                    at(dx, dy, base),
                    at(dx, dy, base + h),
                    at(-dx, -dy, base + h),
                ),
                uv,
            )

    for d in range(-63, 13170, 2):
        for side in (-1, 1):
            # Long sweeps of low steppe, with straw bright above the scrub.
            v = side * (4.96 + rng.random() ** 2 * 20.3)
            j = rng.randrange(3)
            u0, u1 = ((0.023, 0.277), (0.39, 0.588), (0.68, 0.977))[j]
            s = rng.uniform(0.73, 1.17)
            clump(
                grass,
                d + rng.uniform(-1.48, 1.48),
                v,
                s * (1.34 + 0.126 * j),
                s * (0.94 - 0.057 * j),
                u0,
                u1,
                (rng.uniform(0.53, 1.06),),
            )

    for centre in (90, 2240, 4578, 7220, 9820, 12546):
        for j in range(128):
            d = centre + rng.uniform(-22, 52)
            v = rng.choice((-1, 1)) * (4.7 + rng.random() ** 1.5 * 12)
            if abs(d - 4570) < 12 and -10.1 < v < -4.5:
                continue
            s = rng.uniform(0.38, 0.96)
            clump(grass, d, v, s * 0.96, s, 0.023, 0.277, (rng.uniform(0.21, 1.21),))

    # Keep distant herd members beyond the solid, animated adults and calf.
    # One broadside apiece avoids the duplicate silhouettes of crossed cards.
    for d, v, j in (
        (4592, -14, 0),
        (4597, -17, 2),
        (4603, -12, 1),
        (4611, -24, 0),
        (4632, -16, 2),
    ):
        u0, u1 = ((0.029, 0.279), (0.397, 0.593), (0.708, 0.979))[j]
        clump(animals, d, v, 1.85, 2.06, u0, u1, (0.69,))


def lenticulars(k):
    clouds = pictured(k, "PaineCloud")
    for d, left, angle, w, bottom, h in (
        (552, 104, -1.27, 317, 119, 82),
        (2454, 485, -0.29, 357, 263, 73),
        (4434, -491, 0, 405, 108, 109),
        (6055, 283, -1.21, 299, 96, 72),
        (7350, 544, -0.29, 337, 115, 87),
        (9536, 478, 0.58, 274, 169, 71),
        (12333, 524, -0.35, 417, 156, 78),
    ):
        at, _ = site(k, d, left)
        a = w * 0.5 * math.cos(angle)
        b = w * 0.5 * math.sin(angle)
        picture(
            clouds,
            (
                at(-a, -b, bottom),
                at(a, b, bottom),
                at(a, b, bottom + h),
                at(-a, -b, bottom + h),
            ),
            UV,
        )


def scenery(k):
    skyline(k)
    steppe_sprites(k)
    lenticulars(k)
    landmarks(k)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": road,
    "terrain": {"sea": False},
    "road_half_width": 3.65,
    "land": {"mid": 0xA48742},
    "sky": [0xFFB581, 0x76B4EB, 0x3E81CF, 0x0C5297, 0x082766],
    "haze": 0x99BDD4,
    "light": [0xFFDFAC, 2.91],
    "fill": [0xD2E8FF, 0xBFA372],
    "sun_radius": 8,
    "sun_altitude": 0.235,
    "sun_azimuth": -1.38,
}
