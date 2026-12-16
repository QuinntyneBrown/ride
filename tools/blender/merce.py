"""Festival night on Via Laietana and in the squares of Barcelona’s Gothic Quarter."""

import itertools
import math

from bondi import beam
from iten_landmarks import picture, pictured, site
from merce_landmarks import avenue, squares
from merce_montjuic import montjuic
from worldkit import Painted, lin, smooth


def heading(distance):
    # scene-bend.ts counts clockwise, while Blender counts anticlockwise from +X.
    return (
        -math.radians(12)
        * math.sin(distance / 120)
        * math.cos(distance / (2.7 * 120) + 1)
    )


def route(course, theme, bc):
    stages = bc.stages(course["plan"])
    length = stages[-1]["to"]
    mean = sum((s["to"] - s["from"]) * s["level"] for s in stages) / length
    x = y = 0
    z = 2.4
    rows = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        s = next((s for s in stages if d < s["to"]), stages[-1])
        grade = (s["level"] - mean) * 0.00082 if 0 <= d < length else 0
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
        turn = heading(d + bc.STEP / 2)
        x += bc.STEP * math.cos(turn)
        y += bc.STEP * math.sin(turn)
        z += bc.STEP * grade
    return rows, stages, length, mean, 0.082


def width(d):
    return 8.1 - 3.65 * (smooth(8430, 8550, d) - smooth(9780, 9910, d))


def pavement(r, st, length, col, bc):
    """One continuous crowned kerb profile, including the two tapers into the Gothic Quarter."""
    mesh = bc.Builder("CatalanRoad", "terrain")
    mesh.colours = []
    for i, p in enumerate(r.s[:-1]):
        d = p["d"]
        a = width(d)
        b = width(r.s[i + 1]["d"])
        avenue = d < 2140
        square = 6680 < d < 6850 or 8460 < d < 9870
        ridge = d > 12150
        tint = 0x85736D if square else 0x584B59 if ridge else 0x474351
        walk = 0xA08D79 if square else 0x756464

        def band(l, rgt, z, colour, lo=None, hi=None, i=i):
            mesh.quad(
                r.at(i, l, z),
                r.at(i + 1, lo if lo is not None else l, z),
                r.at(i + 1, hi if hi is not None else rgt, z),
                r.at(i, rgt, z),
            )
            mesh.colours.extend([lin(colour)] * 4)

        band(-a, a, 0, tint, -b, b)
        for side in (-1, 1):
            band(side * a, side * 45, 0.12, walk, side * b)
            band(
                side * (a - 0.18), side * a, 0.12, 0xB9AC91, side * (b - 0.18), side * b
            )
            mesh.quad(
                r.at(i, side * (a - 0.18), -0.015),
                r.at(i + 1, side * (b - 0.18), -0.015),
                r.at(i + 1, side * (b - 0.18), 0.12),
                r.at(i, side * (a - 0.18), 0.12),
            )
            mesh.colours.extend([lin(0x5B4946)] * 4)
            band(
                side * (a - 0.37),
                side * (a - 0.18),
                0.009,
                0x392D36,
                side * (b - 0.37),
                side * (b - 0.18),
            )
        if avenue:
            band(5.88, 7.74, 0.011, 0xA04739)
            band(5.74, 5.88, 0.015, 0xEDD7A5)
        if not square and a > 7.8 and b > 7.8 and i % 3 == 0:
            for l in (-3.34, 1.18) if avenue else (-2.85, 2.75):
                band(l, l + 0.142, 0.014, 0xD9D1BF)
        if not square and i % 63 == 5 and d < 12130:
            for j in range(-int(a) + 1, int(a)):
                band(j - 0.30, j + 0.27, 0.024, 0xCEBFAD)
    mesh.build(col)


def land(r, col, theme, bc):
    b = bc.Builder("Festival plaza", "terrain")
    b.colours = []
    for i in range(0, len(r.s) - 5, 5):
        b.quad(
            r.at(i, -820, -0.22),
            r.at(i + 5, -820, -0.22),
            r.at(i + 5, 820, -0.22),
            r.at(i, 820, -0.22),
        )
        b.colours.extend([lin(0x4A3941)] * 4)
    b.build(col)

    def sample(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        return r.s[i]["z"] - 0.22

    return None, sample


def panel(mesh, at, u, v, z, w, h, tile, yaw=0):
    dx = math.cos(yaw) * w / 2
    dy = math.sin(yaw) * w / 2
    a = (tile % 2) * 0.5
    b = (1 - tile // 2) * 0.5
    picture(
        mesh,
        (
            at(u - dx, v - dy, z),
            at(u + dx, v + dy, z),
            at(u + dx, v + dy, z + h),
            at(u - dx, v - dy, z + h),
        ),
        (
            (a + 0.005, b + 0.005),
            (a + 0.495, b + 0.005),
            (a + 0.495, b + 0.495),
            (a + 0.005, b + 0.495),
        ),
    )


def drape(art, at, u, v, z, length, drop):
    """A senyera hangs down from its short edge, turning the four bars upright."""
    previous = None
    for j in range(10):
        wave = math.sin(j * 1.3) * 0.082
        x = u + j * length / 9
        edge = (
            at(x, v + wave, z),
            at(x + 0.06, v + wave * 0.85, z - drop - 0.11 * math.sin(j)),
        )
        if previous:
            tint = lin(0xFFC132 if j % 2 else 0xC31A28)
            art.face((*previous, *reversed(edge)), (tint,) * 4)
            art.face((*edge, *reversed(previous)), (tint,) * 4)
        previous = edge


def crowd(art, people, k, d, side, w):
    at, h = site(k, d, side * w)
    iron = lin(0x2A2330)
    # Gaps at junctions expose the raised kerb. The nearest phones turn towards the performers.
    busy = (
        abs(d - 2240) < 85
        or abs(d - 4580) < 90
        or abs(d - 6760) < 85
        or abs(d - 9320) < 85
        or d > 12170
        or d < 220
    )
    count = 5 if busy else k.rng.choice((0, 1, 2, 3, 4))
    for j in range(count):
        span = 4.25 if busy else k.rng.uniform(3.95, 4.6)
        z = 2.11 if j % 2 else 2.27
        panel(
            people,
            at,
            (j - (count - 1) * 0.5) * 4.48,
            side * k.rng.uniform(0.64, 1.12),
            0.12,
            span,
            z,
            2 + k.rng.randrange(2),
            side * k.rng.uniform(-0.19, 0.19),
        )
    if count:
        for z in (0.37, 0.96):
            beam(art, at(-11, 0, z), at(11, 0, z), 0.05, 0.05, iron)
        for j in (-10, -5, 0, 5, 10):
            art.box(at(j, 0, 0.12), (0.065, 0.06, 0.88), h, iron)
        if d % 4 == 1 or busy:
            for j in (-9 + ((d // 23) % 4), 6):
                drape(art, at, j, -side * 0.06, 0.97, 1.28, 0.68)


def ribbon(art, k, d, w, festive):
    at, _ = site(k, d)
    previous = None
    pieces = 22 if festive else 15
    for j in range(pieces + 1):
        v = (j / pieces * 2 - 1) * w
        z = 8.7 - 1.48 * math.cos(v / w * 1.55)
        p = at(0, v, z)
        if previous:
            if festive:
                beam(art, previous, p, 0.026, 0.024, lin(0x564350))
                art.tube(p, 0.069, 0.043, 0.107, lin(0xFFC034), lin(0xFFF0B0), 5)
            tint = lin((0xCD2E3B, 0xF5BB32, 0xFFD760, 0xD42135, 0xFFFBCA)[j % 5])
            art.face((previous, p, at(0.16, v - w / pieces, z - 0.74)), (tint,) * 3)
        previous = p


def canopy(art, at, u, side, w, h, c):
    """A striped canvas awning. Continue the same stripe down the scalloped edge."""
    ivory = lin(0xFFE2AA)
    for j in range(9):
        left = u + w * (j / 9 - 0.5)
        right = u + w * ((j + 1) / 9 - 0.5)
        colour = ivory if j % 2 else c
        a, b = at(left, -side * 1.43, h - 0.61), at(right, -side * 1.43, h - 0.61)
        roof = (at(left, -side * 0.094, h), at(right, -side * 0.094, h), b, a)
        lip = (
            a,
            b,
            at(right, -side * 1.43, h - 0.92),
            at((left + right) * 0.5, -side * 1.43, h - 1.047),
            at(left, -side * 1.43, h - 0.92),
        )
        # The rider can see the underside and the outward-facing cloth edge.
        art.face(roof[::side], (colour,) * 4)
        art.face(lip[::-side], (colour,) * 5)


def mirador(art, at, u, side, c, high):
    """Three faces of an enclosed projecting balcony with a coloured fanlight."""
    glass = lin(0x28334E)
    blue = lin(0x4697A8)
    amber = lin(0xF6B74F)
    start = high * 0.386
    end = high * 0.767
    rim = ((u - 2.31, 0.14), (u - 1.54, 1.06), (u + 1.54, 1.06), (u + 2.31, 0.14))
    # Orient both sides toward the street. Each strip of coloured window
    # panes shares a horizontal sill and a single continuous mullion.
    for (x, y), (v, w) in itertools.pairwise(rim):

        def pane(a, z, x=x, y=y, v=v, w=w):
            return at(x + (v - x) * a, -side * (y + (w - y) * a), z)

        def panel(a, b, low, top, t, bottom=None, pane=pane):
            corners = (pane(a, low), pane(b, low), pane(b, top), pane(a, top))
            colours = (bottom or t, bottom or t, t, t)
            art.face(corners[::side], colours[::side])

        panel(0, 1, start, start + 0.33, c)
        panel(0, 1, end - 0.36, end, c)
        count = 3 if v - x > 2 else 1
        for i in range(count):
            a = i / count
            b = (i + 1) / count - 0.045
            panel(b, b + 0.045, start + 0.33, end - 0.36, c)
            for j in range(2):
                low = start + j * (end - start) * 0.5 + 0.331
                top = low + (end - start) * 0.5 - 1.086
                tint = glass if (i + int(u) + j) % 3 else amber
                panel(a, b, low, top, tint, glass)
                panel(a, b, top, top + 0.393, c, blue)
        h = (end + start) * 0.5
        panel(0, 1, h - 0.362, h + 0.331, c)
    underside = tuple(at(x, -side * y, start) for x, y in rim)
    art.face(underside[::side], (c,) * 4)


def shade_tree(art, at, u, v, d):
    # A small plane tree with a clear walking route below the clipped canopy.
    wood = lin(0x664949)
    marble = lin(0xB1A28E)
    art.tube(at(u, v, 0.123), 0.68, 0.61, 0.32, marble, wood, 9, marble)
    art.tube(at(u, v, 0.43), 0.187, 0.121, 3.77, wood, marble, 7)
    for j in range(3):
        a = j * math.tau / 3 + d * 0.28
        x = u + 1.01 * math.cos(a)
        y = v + 1.09 * math.sin(a)
        z = 4.66 + 0.41 * math.cos(2.07 * a)
        c = lin((0x599B59, 0x63853D, 0x528074, 0x828D41)[j])
        art.tube(at(x, y, z - 1.271), 0.494, 1.71, 1.02, lin(0x345040), c, 5)
        art.tube(at(x, y, z - 0.251), 1.71, 0.48, 1.39, c, lin(0x98AE64), 5)


def buildings(art, k, stone, d, side, front, gothic):
    at, h = site(k, d, side * front)
    high = k.rng.uniform(12.9, 18.1) if gothic else k.rng.uniform(17, 26)
    span = k.rng.uniform(21.85, 23.45)
    colour = lin(k.rng.choice((0x9B806B, 0x6F6972, 0xBEA286)))
    art.box(at(0, side * 4, -0.21), (span, 8, high + 0.18), h, colour)
    panel(
        stone, at, 0, -side * 0.071, 0.12, span, high, 0 if (d // 23 + side) % 3 else 1
    )
    for s in (-1, 1):
        panel(
            stone,
            at,
            s * (span / 2 + 0.035),
            side * 4,
            0.04,
            7.97,
            high - 0.12,
            1,
            math.pi / 2,
        )
    cornice = lin(0xCDA888)
    art.box(at(0, -side * 0.22, high - 0.42), (span + 0.18, 0.76, 0.49), h, cornice)
    close = d < 195 or abs(d - 2240) < 100 or abs(d - 4580) < 100 or abs(d - 9320) < 132
    if close:
        for j in (-8, -3.2, 2.2, 7.8):
            art.box(at(j, -side * 0.22, high * 0.512), (3.66, 0.82, 0.19), h, cornice)
            for z in (0.98, 0.43):
                beam(
                    art,
                    at(j - 1.76, -side * 0.65, high * 0.512 + z),
                    at(j + 1.76, -side * 0.65, high * 0.512 + z),
                    0.057,
                    0.048,
                    lin(0x403545),
                )
            for t in (-1.77, -1.18, -0.6, 0, 0.6, 1.18, 1.77):
                art.box(
                    at(j + t, -side * 0.65, high * 0.512 + 0.18),
                    (0.047, 0.047, 0.78),
                    h,
                    lin(0x342337),
                )
        if d % 3:
            drape(art, at, -3.9, -side * 0.84, high * 0.512 + 1, 1.86, 3.22)
    elif d % 4 == 1:
        drape(art, at, 1.26, -side * 0.31, high * 0.53, 1.93, 2.81)

    # Divide the long avenues into districts. The Passeig has the broadest
    # pavements and the most frequent shade trees and projecting glass bays.
    sector = d // 23
    passeig = 2530 < d < 6400
    market = 7050 < d < 8490 or 9980 < d < 11520
    if (passeig and (sector + side) % 3 == 0) or (market and sector % 5 == 0):
        mirador(art, at, 5.31 * side, side, cornice, high)
    if (not close or gothic) and (sector + (side + 1) // 2) % (2 if market else 5) == 0:
        colour = lin(
            (0xD01F2A, 0x20726F, 0xCB8A34, 0x29527D, 0xAF353F)[(sector // 3 + side) % 5]
        )
        canopy(art, at, side * 3.8, side, 6.04, 4.93 if gothic else 5.51, colour)
        if market and sector % 4:
            canopy(art, at, -side * 4.11, side, 7.46, 5.61, colour)
    if not gothic and not close and (sector + side) % (3 if passeig else 8) == 1:
        shade_tree(art, at, -4.26, -side * 3.09, d)
    if sector % 9 == side + 1:
        art.roof(at(0, side * 3.89, high - 0.06), span, 8.17, 2.46, h, lin(0x8E493E))
    if not close and sector % 7 == 3:
        for u in (-8.2, 6.18):
            art.box(at(u, side * 0.58, high), (0.65, 0.71, 1.28), h, cornice)
            art.tube(
                at(u, side * 0.58, high + 1.28),
                0.58,
                0.31,
                0.31,
                colour,
                lin(0xC6664A),
                6,
                cornice,
            )


def scenery(k):
    art = Painted(k)
    stone = pictured(k, "LaietanaStone")
    people = pictured(k, "FestivalAudience")
    facade = pictured(k, "GothicFront")
    for d in range(-64, 13020, 23):
        jaume = abs(d - 6780) < 58
        gothic = 8450 < d < 9850
        w = width(d)
        parade = abs(d - 2246) < 50 or abs(d - 4589) < 50
        ridge = 12170 < d < 12498
        for side in (-1, 1):
            seu = side > 0 and abs(d - 9350) < 55
            gate = side < 0 and abs(d - 9326) < 34
            corner = side < 0 and abs(d - 121) < 24
            if not (jaume or seu or gate or corner or ridge):
                buildings(
                    art,
                    k,
                    stone,
                    d,
                    side,
                    w + (10.6 if parade else 7.46 if 2510 < d < 6400 else 4.81),
                    gothic,
                )
            if ridge:
                if side < 0 and d < 12460:
                    continue
                crowd(art, people, k, d, side, 18)
            elif seu or gate:
                continue
            elif jaume:
                crowd(art, people, k, d, side, 18)
            else:
                # Keep the complete straight rail outside both ends of a taper.
                edge = max(w, width(d - 13), width(d + 13))
                crowd(art, people, k, d, side, edge + (5.56 if parade else 0.49))
        if not jaume and not ridge and abs(d - 9350) > 90 and (d % 3 == 0 or d < 195):
            ribbon(art, k, d, w + 4.6, d < 195 or parade)
    avenue(k, art, stone, people)
    squares(k, art, stone, facade, people)
    montjuic(k, art, stone, people)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "land_builder": land,
    "road_builder": pavement,
    "terrain": {"sea": False},
    "road_half_width": 7.85,
    "land": {"mid": 0x54434A},
    "sky": [0x5D4266, 0x3D336D, 0x1C254E, 0x10142E, 0x0F1025],
    "haze": 0x433155,
    "light": [0xFFCA9F, 1.67],
    "fill": [0xBBA6B6, 0x967367],
    "sun_radius": 6,
    "sun_altitude": 0.21,
    "sun_azimuth": 0.55,
}
