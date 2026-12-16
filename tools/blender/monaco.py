"""Port Hercule, the climb to Casino Square and the return under the Fairmont."""

import math

from bondi import beam
from iten_landmarks import picture, pictured, site
from monaco_casino import palm, square
from monaco_circuit import gantry, grandstand, grid, pit_building, spectator, tunnel
from monaco_marina import clubhouse, level, moorings, quay, rock, waterline
from worldkit import Painted, lin, smooth


def heading(d):
    return -math.radians(30) * math.sin(d / 60) * math.cos(d / 162 + 1)


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length

    def altitude(d):
        d = max(0, min(length, d))
        hill = 36 * (smooth(1980, 3240, d) - smooth(3340, 4620, d))
        stage = sum((s["level"] - mean) * max(0, min(d, s["to"]) - s["from"]) for s in stages)
        return 5.3 + hill + 1.5 * math.sin(d / 550) + stage * 0.00037

    x = y = 0
    rows = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        h = heading(d)
        z = altitude(d)
        rows.append(
            {
                "d": d,
                "x": x,
                "y": y,
                "z": z,
                "h": h,
                "k": heading(d + 0.5) - heading(d - 0.5),
                "g": 100 * (altitude(d + bc.STEP) - z) / bc.STEP,
            }
        )
        turn = heading(d + bc.STEP / 2)
        x += bc.STEP * math.cos(turn)
        y += bc.STEP * math.sin(turn)
    return rows, stages, length, mean, 0.037


def road(r, st, length, col, bc):
    b = bc.Builder("RaceTarmac", "terrain")
    b.colours = []
    for i, p in enumerate(r.s[:-1]):
        kerb = 0xC33A3E if i % 2 else 0xEEE8DF
        asphalt = 0x383C42 if 4660 < p["d"] < 4972 else 0x505153
        for a, e, z, c in (
            (-8.5, 7.39, -0.035, 0xA2A5A3),
            (-5.35, 5.35, 0.008, asphalt),
            (-5.29, -4.92, 0.055, kerb),
            (4.92, 5.29, 0.055, kerb),
            (-4.85, -4.75, 0.019, 0xE8E7DF),
            (4.75, 4.85, 0.019, 0xE8E7DF),
        ):
            b.quad(r.at(i, a, z), r.at(i + 1, a, z), r.at(i + 1, e, z), r.at(i, e, z))
            b.colours.extend([lin(c)] * 4)
        if i % 3 == 0 and (p["d"] < 380 or 6260 < p["d"] < 6880):
            grid(b, r, p["d"])
    b.build(col)


def land(r, col, theme, bc):
    b = bc.Builder("Harbour terraces", "terrain")
    b.colours = []
    water = bc.Builder("HerculeWater", "terrain")
    water.colours = []
    previous = None
    last_sea = None
    for i in range(0, len(r.s), 2):
        p = r.s[i]
        row = []
        # Flatten the casino terrace for the reflecting pool, and take the quay
        # in towards the kerb at the openings in the tunnel.
        terrace = 1.0 - smooth(68, 129, abs(p["d"] - 3256))
        edge = 7.54 if 4640 < p["d"] < 5000 else 9.55
        for off, rise in (
            (-410, 93),
            (-165, 62),
            (-75, 24),
            (-43, 10 * (1 - terrace)),
            (-27, 5 * (1 - terrace)),
            (-12, 0),
            (0, 0),
            (edge, 0),
            (edge + 0.13, -6),
        ):
            x, y, z = r.at(i, off)
            w = smooth(24, 80, abs(off))
            x += (p["x"] - x) * w
            y += (p["y"] + off - y) * w
            row.append(((x, y, z + rise - 0.14), lin(0x969994 if off > -27 else 0x8D997D)))
        if previous:
            for a, c, e, f in zip(previous, previous[1:], row[1:], row):
                b.quad(a[0], f[0], e[0], c[0])
                b.colours.extend([a[1], f[1], e[1], c[1]])
        previous = row
        x, y, _ = r.at(i, edge - 0.61)
        surface = level(p["d"])
        pair = ((x, y, surface), (x, y + 1400, surface))
        if last_sea:
            water.quad(last_sea[0], pair[0], pair[1], last_sea[1])
            water.colours.extend([lin(0x097890), lin(0x137E8F), lin(0x205781), lin(0x205781)])
        last_sea = pair
    b.build(col)
    water.build(col)

    def sample(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        return r.s[i]["z"] - 0.1

    return None, sample


def panel(mesh, coords, tile):
    u = tile % 2 * 0.5
    v = (1 - tile // 2) * 0.5
    picture(
        mesh,
        coords,
        ((u + 0.006, v + 0.006), (u + 0.494, v + 0.006), (u + 0.494, v + 0.494), (u + 0.006, v + 0.494)),
    )


def yacht(art, a, scale):
    white = lin(0xF2F1E9)
    glass = lin(0x374A56)
    teak = lin(0xC49877)
    steel = lin(0xA5B3B7)

    def at(u, v, w):
        return a(u * scale, v * scale, w * scale)

    prev = None
    for v, r, up in (
        (0, 3.6, 0.05),
        (1.4, 4.15, 0),
        (5, 4.45, 0),
        (18, 4.2, 0.15),
        (24, 3.4, 0.38),
        (29, 1.7, 0.73),
        (31, 0.12, 1.05),
    ):
        ring = [
            at(-r * 0.70, v, -0.7 + up),
            at(-r, v, 1.48 + up),
            at(-r * 0.98, v, 2.11 + up),
            at(r * 0.98, v, 2.11 + up),
            at(r, v, 1.48 + up),
            at(r * 0.70, v, -0.7 + up),
        ]
        if prev:
            for j in range(6):
                n = (j + 1) % 6
                t = teak if j == 2 else white
                art.face((prev[j], prev[n], ring[n], ring[j]), (t,) * 4)
        else:
            art.face(tuple(reversed(ring)), (white,) * 6)
        prev = ring
    art.face(tuple(prev), (white,) * 6)
    for floor, (start, end, r) in enumerate(((2.5, 22, 3.48), (5.2, 20, 2.78), (9, 17.8, 2.04))):
        z = 2.09 + floor * 1.62
        for side in (-1, 1):
            a1 = at(side * r, start, z)
            a2 = at(side * r, end, z)
            a3 = at(side * r * 0.91, end - 0.6, z + 1.38)
            a4 = at(side * r * 0.91, start + 0.5, z + 1.38)
            art.face((a1, a2, a3, a4) if side > 0 else (a4, a3, a2, a1), (glass,) * 4)
            for j in range(4):
                beam(
                    art,
                    at(side * r, start + 1 + j * (end - start - 2) / 3, z),
                    at(side * r * 0.94, start + 1 + j * (end - start - 2) / 3, z + 1.38),
                    0.070 * scale,
                    0.072 * scale,
                    white,
                )
        for v in (start, end):
            lip = v + (0.5 if v == start else -0.6)
            panel = (at(-r, v, z), at(r, v, z), at(r * 0.91, lip, z + 1.38), at(-r * 0.91, lip, z + 1.38))
            art.face(panel if v == start else panel[::-1], (glass,) * 4)
            for x in (-1, -0.34, 0.34, 1):
                beam(art, at(r * x, v, z), at(0.91 * r * x, lip, z + 1.42), 0.137 * scale, 0.158 * scale, white)
        for v, r0 in ((start - 0.69, -0.16), (end + 0.66, 0.23)):
            beam(art, at(-r - 0.3, v, z + 1.49), at(r + 0.3, v, z + 1.49), 0.62 * scale, 0.37 * scale, white)
            beam(art, at(-r, v + r0, z + 1.87), at(r, v + r0, z + 1.87), 0.078 * scale, 0.094 * scale, steel)
            for u in (-r, 0, r):
                beam(art, at(u, v + r0, z + 1.54), at(u, v + r0, z + 1.91), 0.08 * scale, 0.08 * scale, steel)
        # Long transverse plates keep the sides and soffits opaque at eye height.
        beam(
            art,
            at(0, start - 0.7, z + 1.49),
            at(0, end + 0.58, z + 1.49),
            (2 * r + 0.66) * scale,
            0.32 * scale,
            white,
        )
    for u in (-2.7, 2.7):
        beam(art, at(u, 0.5, 2.6), at(u, 4.7, 2.6), 0.055, 0.07, white)
    beam(art, at(0, 14, 6.7), at(0.1, 14.8, 10.2), 0.09, 0.12, steel)


def scenery(k):
    art = Painted(k)
    facades = pictured(k, "CircuitFronts")
    casino = pictured(k, "CasinoFront")
    fences = pictured(k, "DebrisFence")
    palms = pictured(k, "RivieraPalms")
    words = pictured(k, "TrackWords")
    boards = pictured(k, "CircuitBoards")
    palace = pictured(k, "PalaceRock")
    k.B["TunnelLamps"] = type(k.B["terrain"])("TunnelLamps", "terrain")
    light = Painted(k, "TunnelLamps")
    silver = lin(0xB1BAC0)
    cream = lin(0xD5C4AB)
    blue = lin(0x5378A3)
    roof = lin(0x63716E)
    for d in range(-60, 10050, 9):
        for side in (-1, 1):
            a, h = site(k, d, side * 5.57)
            e, _ = site(k, d + 9, side * 5.57)
            for z in (0.33, 0.62, 0.9):
                beam(art, a(0, 0, z), e(0, 0, z), 0.135, 0.15, silver)
            art.box(a(0, 0, 0.02), (0.12, 0.18, 1.02), h, silver)
            # The race is a time trial. Keep the upper net behind the stands
            # and leave clear windows to the harbour, square and pit road.
            if (
                4650 < d < 4980
                or 1500 < d < 1760
                or 6380 < d < 6750
                or (side > 0 and (-20 < d < 290 or 9170 < d < 9580))
                or (side < 0 and 3090 < d < 3410)
            ):
                continue
            panel(
                fences,
                (a(0, side * 0.10, 1), e(0, side * 0.10, 1), e(0, side * 0.32, 3.1), a(0, side * 0.32, 3.1)),
                0,
            )
            beam(art, a(0, side * 0.1, 0.91), a(0, side * 0.32, 3.15), 0.05, 0.05, roof)
    for d in range(-64, 9950, 26):
        a, h = site(k, d, -15)
        high = k.rng.uniform(10, 22)
        span = 25.6
        if not (1490 < d < 1840 or 3100 < d < 3420 or 4650 < d < 4990 or 6300 < d < 6780):
            art.box(a(0, -3.6, 0), (span, 7.2, high), h, cream)
            panel(
                facades,
                (
                    a(-span / 2, 0.055, 0),
                    a(span / 2, 0.055, 0),
                    a(span / 2, 0.055, high),
                    a(-span / 2, 0.055, high),
                ),
                0,
            )
        for setback, lift in ((-42, 10), (-72, 22), (-112, 33)):
            a, h = site(k, d + k.rng.uniform(-4, 4), setback)
            w = k.rng.uniform(8, 12)
            art.box(a(0, 0, lift), (w * 2, 12, high), h, lin(0xCBAF98))
            panel(
                facades,
                (a(-w, 6.05, lift), a(w, 6.05, lift), a(w, 6.05, lift + high), a(-w, 6.05, lift + high)),
                0,
            )
            art.roof(a(0, 0, lift + high), 2 * w + 0.4, 12.3, 1.1, h, lin(0xA87966))
        if 290 < d < 1470 or 6900 < d < 9170 or 9580 < d < 9760:
            sea, _ = waterline(k, d, 19.8)
            yacht(art, sea, k.rng.uniform(0.70, 1.20))
        if 1250 < d < 1500 or 1770 < d < 1940 or 6230 < d < 6860:
            a, h = site(k, d, -9.0)
            for j in range(6):
                art.box(a(0, -j * 0.95, j * 0.60), (25.4, 1.25, 0.62), h, blue)
            for j in range(5):
                x = j * 5.08 - 12.7
                panel(
                    facades,
                    (
                        a(x, 0.66, 0.58),
                        a(x + 5.08, 0.66, 0.58),
                        a(x + 5.08, -4.91, 4.15),
                        a(x, -4.91, 4.15),
                    ),
                    2,
                )
            for j in range(7):
                x = 4.1 * j - 12.36
                beam(art, a(x, 1.18, 0.18), a(x, 1.18, 1.33), 0.077, 0.075, silver)
            for z in (0.86, 1.33):
                beam(art, a(-12.62, 1.18, z), a(12.62, 1.18, z), 0.062, 0.067, silver)
            if 6500 < d < 6630:
                for i in range(25):
                    if (i + d) % 7 not in (0, 1):
                        spectator(art, a, 0.928 * i - 11.28, 0.82, 0.69, i * 9 + d)
        if 6300 < d < 6410 or 6740 < d < 6780:
            a, h = site(k, d, 11.8)
            art.box(a(0, 4, 0), (25.5, 8, 5.6), h, cream)
            panel(facades, (a(-12.7, -0.06, 0), a(12.7, -0.06, 0), a(12.7, -0.06, 5.5), a(-12.7, -0.06, 5.5)), 1)
    for d in (3350, 9090, 9194, 9280):
        a, h = site(k, d, -10.2)
        palm(palms, a, 0, 0, 0.1, 8.51)
    for d, tile, side in (
        (344, 0, 1),
        (1521, 1, -1),
        (1784, 0, -1),
        (3390, 3, -1),
        (4632, 3, 1),
        (4990, 1, -1),
        (6376, 2, 1),
        (6612, 1, -1),
        (6758, 2, 1),
        (9214, 0, 1),
    ):
        a, h = site(k, d, side * 5.5)
        panel(
            boards,
            (a(-side * 4.3, 0, 0.88), a(side * 4.3, 0, 0.88), a(side * 4.3, 0, 2.0), a(-side * 4.3, 0, 2.0)),
            tile,
        )
    for d in (145, 1776, 4634, 6548, 6770):
        a, h = site(k, d, -7.3)
        art.box(a(0, 0, 0), (3.1, 1.6, 0.75), h, roof)
        for dx in (-0.68, 0.73):
            orange = lin(0xEA7038)
            helmet = lin(0xEAE8DB)
            art.tube(a(dx, 0, 0.74), 0.21, 0.24, 0.70, orange, orange, 7, orange)
            art.tube(a(dx, 0, 1.44), 0.16, 0.13, 0.30, helmet, helmet, 8, helmet)
            beam(art, a(dx - 0.18, 0, 1.32), a(dx - 0.42, 0.04, 1.04), 0.11, 0.12, orange)
    for d in (92, 1635, 6510, 6570):
        index = k.road.index(d)
        u = 0.5 if d in (1635, 6570) else 0
        picture(
            words,
            (
                k.road.at(index, -1.7, 0.029),
                k.road.at(index, 1.7, 0.029),
                k.road.at(index + 2, 1.7, 0.029),
                k.road.at(index + 2, -1.7, 0.029),
            ),
            ((u + 0.5, 1), (u, 1), (u, 0), (u + 0.5, 0)),
        )
    for start, end in ((-16, 296), (1536, 1760), (9200, 9544)):
        quay(k, art, start, end)
    moorings(k, art, yacht)
    clubhouse(k, art)
    grandstand(k, art, facades, panel)
    square(k, art, casino, palms)
    tunnel(k, art, light)
    pit_building(k, art, facades, panel)
    gantry(k, art)
    rock(k, art, palace)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": road,
    "terrain": {"sea": False},
    "road_half_width": 4.95,
    "land": {"mid": 0x94978B},
    "sky": [0xCADFE8, 0xA4D1EB, 0x76B5E1, 0x548FC8, 0x326CA5],
    "haze": 0xBACEDD,
    "light": [0xFFEBCA, 1.95],
    "fill": [0xC1DFF2, 0x9F9B8B],
    "sun_radius": 10,
    "sun_altitude": 0.57,
    "sun_azimuth": 0.58,
}
