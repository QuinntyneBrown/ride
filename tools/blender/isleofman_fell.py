"""Vegetation bands, fields, and the lee of Snaefell. Heights in metres."""

import math

from worldkit import lin, smooth


def mix(a, b, weight):
    return tuple(x + (y - x) * weight for x, y in zip(a, b))


def window(d, start, end, skirt=25):
    return smooth(start - skirt, start, d) * (1 - smooth(end, end + skirt, d))


def bank(d, side, width):
    """Level the race sites. Elsewhere cut into one slope and expose the other."""
    relief = 0.63 + 0.49 * math.sin(0.018 * d) + 0.1 * math.sin(0.081 * d)
    angle = side * math.sin(d / 310 - 3)
    uphill = smooth(-0.35, 0.4, angle)
    if d > 6590:
        uphill = mix_side(side, d, uphill)
    camber = (0.18 + 1.32 * uphill) * relief * smooth(3.84, 6.55, width)
    grade = (0.28 * uphill - 0.105) * max(0, width - 4.4)
    cuts = (1 - smooth(30, 68, width)) * (camber + grade)
    flat = (
        window(d, 3540, 3640)
        + window(d, 3900, 3950)
        + window(d, 4360, 4400)
        + window(d, 5500, 5585)
        + window(d, 6040, 6210, 45)
    )
    return cuts * (1 - flat) * smooth(1260, 1410, d) + 0.37 * window(
        d, -80, 1265, 90
    ) * smooth(3.86, 5.55, width) * (1 - smooth(8, 16, width))


def mix_side(side, d, uphill):
    return uphill + ((1 if side > 0 else 0) - uphill) * smooth(6590, 7020, d)


def land(road, col, theme, bc):
    mesh = bc.Builder("Manx uplands", "terrain")
    mesh.colours = []
    px, py, _ = road.pos(3180, 820)

    def shape(x, y):
        _, i, _ = road.tree.find((x, y, 0))
        p = road.s[i]
        dx, dy = x - p["x"], y - p["y"]
        co, si = math.cos(p["h"]), math.sin(p["h"])
        forward = dx * co + dy * si
        left = dy * co - dx * si
        width = abs(left)
        near = p["z"] + max(-2, min(2, forward)) * 0.01 * p["g"]
        d = p["d"] + forward
        # Anchor the large scale folds in map space. Nearest road samples
        # jump across the bend at Creg. Blend them out before the valley.
        slope = (
            math.sin(x * 0.009 + y * 0.013) * 11 + math.cos(y * 0.023 - x * 0.004) * 6
        )
        slope += 26 * math.cos(x / 390 + y / 162) + 4 * math.sin(y / 18 + x / 41)
        floor = 180 + 181 * smooth(-400, 3530, x) - 146 * smooth(4680, 8030, x)
        crown = math.exp(-(abs((x - px) / 875) ** 2.22) - abs((y - py) / 492) ** 2.36)
        high = floor + slope + (621.65 - floor - slope) * crown
        high -= 62 * math.exp(-(((x - 2710) / 635) ** 2) - ((y - 570) / 245) ** 2)
        high += 86 * math.exp(-(((x - 4860) / 1190) ** 2) - ((y + 225) / 330) ** 2)
        ground = near - 0.013 + bank(d, 1 if left >= 0 else -1, width)
        relief = smooth(12, 164, width)
        z = ground + relief * (high - ground)
        # The road doubles back at the hotel. Farther from it, a continuous
        # coast in map coordinates avoids an abrupt step across the bay
        # where the nearest sample changes from the descent to the climb.
        seaward = 0.548 * (6895 - x) + 0.84 * (669 - y)
        coast = smooth(6010, 6740, x - (y - 650) * 0.51)
        across = max(0, -left - 8.3)
        if coast > 0 and seaward > -245:
            bluffs = 16 * math.sin(x / 137) + 23 * math.sin((x - y) / 229)
            far = 244 - 0.374 * max(0, seaward) + bluffs + 0.59 * slope
            far += 84 * math.exp(-(((x - 6435) / 227) ** 2) - (((y + 44) / 276) ** 2))
            field = min(near - 0.33 * across, z)
            coast *= smooth(-245, -70, seaward)
            z += coast * (field + smooth(55, 218, width) * (far - field) - z)
        z -= 317 * smooth(7960, 8820, x + 95 * math.cos(y / 185))
        # On either side of the crossing the old track bed cuts into the bank.
        if 3440 < d < 3740:
            bias = abs(d - 3592 - 0.47 * left - 1.9)
            bed = (
                window(left, -86, 114, 13)
                * (1 - smooth(4.2, 14, bias))
                * smooth(3.8, 7, width)
            )
            z += bed * (near - 0.19 - z)
        return z, d, left

    def level(x, y):
        return shape(x, y)[0]

    peat_bank, shingle = lin(0x4C432D), lin(0xD7D4A8)
    wet, dry, rush, edge, rock = map(
        lin, (0x386335, 0x9B713F, 0x8FA637, 0x6F6753, 0x564732)
    )

    def colour(x, y, z, d, left):
        width = abs(left)
        a = (
            0.5
            + 0.22 * math.sin(x * 0.039 + y * 0.062)
            + 0.16 * math.sin(y * 0.052 - x * 0.13)
            + 0.115 * math.cos(x * 0.014 - y * 0.009)
        )
        base = mix(wet, dry, a)
        if d < 1420 or d > 6280:
            # Folds divide pasture into strips of different greens.
            parcel = math.floor((x + 0.31 * y) / 123) + 3 * math.floor(
                (y - 0.26 * x) / 114
            )
            hue = 0.22 + 0.33 * math.sin(parcel * 0.95) + 0.22 * a
            base = mix(wet, rush, hue)
        elif z > 370:
            base = mix(base, rock, 0.66 * smooth(0.35, 0.96, a))
        base = mix(
            base, rush, (1 - smooth(4, 9, width)) * (0.26 + 0.16 * math.sin(d * 0.932))
        )
        if z < 16:
            return mix(shingle, base, smooth(0, 16, z))
        # Dark drainage channel, clay and fine gravel on the lip of the road.
        peat = mix(peat_bank, edge, 0.43 + 0.39 * math.cos(d * 0.67))
        return mix(peat, base, smooth(3.64, 4.21, width))

    def connect(a, b):
        for p, q, r, s in zip(a, a[1:], b[1:], b):
            mesh.quad(p[0], q[0], r[0], s[0])
            mesh.colours.extend((p[1], q[1], r[1], s[1]))

    last = []
    for y in range(-1790, 2030, 32):
        row = []
        for x in range(-710, 9450, 32):
            z, d, left = shape(x, y)
            # Sink the coarse mesh under both shoulders and the narrow road.
            dist = road.tree.find((x, y, 0))[2]
            row.append(
                ((x, y, z - 34 * (1 - smooth(31, 65, dist))), colour(x, y, z, d, left))
            )
        if last:
            connect(last, row)
        last = row

    for side in (-1, 1):
        last = []
        for i, p in enumerate(road.s):
            row = []
            for w in (3.53, 3.79, 4.28, 5.55, 7.6, 11, 18, 30, 45, 59, 72):
                x, y, _ = road.at(i, side * w)
                z = level(x, y)
                if w > 55:
                    # Feather into the more coarsely sampled hillside.
                    z -= smooth(58, 72, w) * 10
                row.append(((x, y, z), colour(x, y, z, p["d"], side * w)))
            if last:
                connect(last, row)
            last = row
    return mesh.build(col), level
