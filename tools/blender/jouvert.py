"""Frederick Street and Woodford Square during Port of Spain's J'Ouvert."""

import math

from worldkit import Painted, lin, smooth


def bearing(d):
    return (
        0.13 * math.sin(d / 256)
        + 0.59 * (smooth(4530, 4750, d) - smooth(4870, 5070, d))
        - 0.30 * (smooth(5660, 5810, d) - smooth(6030, 6180, d))
    )


def route(course, theme, bc):
    st = bc.stages(course["plan"])
    length = st[-1]["to"]
    mean = sum(s["level"] * (s["to"] - s["from"]) for s in st) / length
    stretches = []
    z = 7
    for s in st:
        g = (s["level"] - mean) * 0.0025
        stretches.append((s["from"], s["to"], z, g))
        z += g * (s["to"] - s["from"])
    x = y = 0
    rows = []
    for i in range(math.ceil((length + bc.LEAD_IN + bc.RUN_OUT) / bc.STEP) + 1):
        d = i * bc.STEP - bc.LEAD_IN
        a, b, h, g = next((q for q in stretches if d < q[1]), stretches[-1])
        rows.append(
            {
                "x": x,
                "y": y,
                "z": h + g * (min(b, max(a, d)) - a),
                "h": bearing(d),
                "k": bearing(d + 0.5) - bearing(d - 0.5),
                "d": d,
                "g": g * 100,
            }
        )
        x += bc.STEP * math.cos(bearing(d + bc.STEP * 0.5))
        y += bc.STEP * math.sin(bearing(d + bc.STEP * 0.5))
    return rows, st, length, mean, 0.25


def road(r, st, length, col, bc):
    t = bc.Builder("Road", "asphalt")
    t.colours = []
    kerb = bc.Builder("Concrete pavements", "terrain")
    kerb.colours = []
    for i in range(len(r.s) - 1):
        for a, b, z, c, mesh in (
            (-4.8, 4.8, 0, 0x63585F, t),
            (-13, -5, 0.14, 0x877474, kerb),
            (-5, -4.8, 0.07, 0xA28A7B, kerb),
            (4.8, 5, 0.07, 0xA28A7B, kerb),
            (5, 13, 0.14, 0x877474, kerb),
        ):
            mesh.quad(r.at(i, a, z), r.at(i + 1, a, z), r.at(i + 1, b, z), r.at(i, b, z))
            mesh.colours.extend([lin(c)] * 4)
    t.build(col)
    kerb.build(col)


def scenery(k):
    art = Painted(k)
    road = k.road
    rng = k.rng
    shop = type(k.B["terrain"])("FrederickFronts", "terrain")
    shop.colours = []
    shop.uvs = []
    k.B["FrederickFronts"] = shop
    for side in (-1, 1):
        n = 0
        d = -68
        while d < k.length + 65:
            width = rng.uniform(8.2, 13.2)
            mid = d + width / 2
            n += 1
            if (side > 0 and 4720 < mid < 4970) or (side < 0 and 5830 < mid < 6045):
                d += width
                continue
            height = rng.uniform(5.9, 8.7)
            h = bearing(mid)
            off = side * (8.3 + rng.uniform(0, 0.48))
            tone = rng.choice((0xA58A70, 0x94A298, 0xB48E86, 0x84989B))
            art.box(road.pos(mid, off + side * 3.2, -0.32), (width - 0.14, 6.3, height + 0.35), h, lin(tone))
            art.box(road.pos(mid, off - side * 0.6, 3.15), (width, 2.05, 0.20), h, lin(0x786C6B))
            art.roof(road.pos(mid, off + side * 3.2, height), width, 6.4, 1.0, h, lin(0x65636C))
            if n % 3 != 0:
                for j in (-0.39, 0, 0.39):
                    art.box(
                        road.pos(mid + j * width, off - side * 1.45, 0.12), (0.16, 0.17, 3.1), h, lin(0xABA292)
                    )
                art.box(road.pos(mid, off - side * 1.5, 4.04), (width, 0.08, 0.11), h, lin(0x8B9695))
                for rail in range(0, int(width), 1):
                    art.box(
                        road.pos(d + rail + 0.4, off - side * 1.51, 3.3), (0.05, 0.07, 0.79), h, lin(0x847F78)
                    )
            # Facade geometry follows the same road frame as the balcony, with one of four original shop bays.
            s0, s1 = (d, d + width - 0.12) if side > 0 else (d + width - 0.12, d)
            verts = [
                road.pos(a, off - side * 0.08, z)
                for a, z in ((s0, 0.13), (s1, 0.13), (s1, height), (s0, height))
            ]
            u = ((n + int(side > 0)) % 4) / 4
            shop.faces.append(tuple(shop.v(q) for q in verts))
            shop.colours.extend([(1, 1, 1, 1)] * 4)
            shop.uvs.extend(((u, 0), (u + 0.25, 0), (u + 0.25, 1), (u, 1)))
            if n % 3 == 0:
                art.box(
                    road.pos(mid, off - side * 1.1, 3.85),
                    (0.16, 1.7, 1.0),
                    h,
                    lin(rng.choice((0xB58C4E, 0x548E87, 0xB16A6C))),
                )
            d += width
    for i, d in enumerate(range(-40, 6390, 31)):
        side = 1 if i % 2 else -1
        k.lamp(road.index(d), side * 5.65, "bulb", 6.4)
        k.light(road.pos(d, side * 3.9, 0.1), "bulb", 11.2, 0.86)
        # A thin glass lens keeps the two lit faces from welding onto one another.
        glow = k.B["bulb"]
        for index in glow.faces[-1]:
            x, y, z = glow.verts[index]
            glow.verts[index] = (x, y, z - 0.006)
        x, y, z = road.pos(d, side * 6.8)
        if (4720 < d < 5000 or d > 5710) and not (side > 0 and 4825 < d < 4868 or side < 0 and 5930 < d < 5969):
            if i % 3 == 1:
                k.palm(x, y, z + 0.13)
            else:
                art.tube((x, y, z), 0.36, 0.26, 4.5, lin(0x665647), lin(0x856A56), 7)
                # Overlapping irregular crowns show the spreading habit of street almonds.
                for j in range(8):
                    angle = j * 2.4
                    radius = rng.uniform(1.55, 2.3)
                    cx = x + math.cos(angle) * rng.uniform(0.45, 2.0)
                    cy = y + math.sin(angle) * rng.uniform(0.45, 2.0)
                    cz = z + 4.45 + rng.uniform(-0.38, 0.7)
                    rim = []
                    shoulder = []
                    for lobe in range(9):
                        t = lobe * math.tau / 9
                        reach = radius * rng.uniform(0.78, 1.15)
                        dx = reach * math.cos(t)
                        dy = reach * math.sin(t)
                        rim.append((cx + dx, cy + dy, cz + rng.uniform(-0.20, 0.16)))
                        shoulder.append((cx + 0.65 * dx, cy + 0.65 * dy, cz + 0.77 + rng.uniform(-0.1, 0.14)))
                    for lobe in range(9):
                        n = (lobe + 1) % 9
                        leaves = lin(rng.choice((0x405A49, 0x4C674D, 0x566F4F, 0x5F7554)))
                        tips = lin(0x947159 if i % 3 == 0 and lobe % 3 == 0 else 0x637D55)
                        art.face(
                            (rim[lobe], rim[n], shoulder[n], shoulder[lobe]),
                            (lin(0x384C43), leaves, tips, leaves),
                        )
                        art.face((shoulder[lobe], shoulder[n], (cx, cy, cz + 1.22)), (tips, leaves, tips))
                        art.face((rim[n], rim[lobe], (cx, cy, cz - 0.31)), (leaves, leaves, lin(0x34483D)))
    # Crushed cups and dropped rags lie chiefly where the revellers have been.
    for i in range(1300):
        d = rng.uniform(0, k.length)
        l = rng.choice((-1, 1)) * rng.uniform(2.2, 5.5)
        at = road.pos(d, l, 0.039)
        if i % 4:
            art.tube(at, 0.065, 0.10, 0.14, lin(0xA69180), lin(0xC9B8A2), 6)
        else:
            art.box(
                at,
                (0.32, 0.19, 0.021),
                rng.random() * math.pi,
                lin(rng.choice((0xAD594A, 0xD2A350, 0x508986, 0xB89593))),
            )
    from jouvert_street import aprons, galleries, street_colour

    aprons(k)
    street_colour(k, art)
    galleries(k, art)
    from jouvert_civic import civic

    civic(k, art)
    return {"efforts": 0}


THEME = {
    "lay": route,
    "road_builder": road,
    "road_half_width": 4.8,
    "night": True,
    "wet": 0.24,
    "chunks": {"Land": 1},
    "terrain": {"rise": 1},
    "land": {"low": 0x57505C, "mid": 0x655D64, "high": 0x716570, "rock": 0x645C64},
    "sky": [0x534A59, 0x39384C, 0x25283F, 0x191D32, 0x101429],
    "haze": 0x4B424F,
    "light": [0xFFDEA2, 1.54],
    "fill": [0xCBC9F3, 0x96705F],
    "sun_altitude": 0.27,
    "sun_azimuth": 2.41,
}
