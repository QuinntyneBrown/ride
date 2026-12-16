"""Shoulder construction, villages and cheering groups on the Prato ascent."""

import math

from arenberg import beam, words
from iten_landmarks import picture, site
from worldkit import lin, smooth

CHALK = lin(0xF8F5EA)
GRANITE = lin(0x918E86)
STEEL = lin(0xA5ABAD)
CHARCOAL = lin(0x252D38)
COPPER = lin(0x725346)
PINE = lin(0x314530)
RED = lin(0xDA3239)
OCHRE = lin(0xF4C362)
GLASS = lin(0x345064)
SUNLIT = lin(0xEEE3CC)


def solid(art, points, tint):
    art.face(points, (tint,) * len(points))


def raised(p, rise):
    return p[0], p[1], p[2] + rise


def masonry(mesh, low, high, start, end):
    a, b = low
    c, d = high
    picture(
        mesh,
        (a, b, d, c),
        (
            (start, 0),
            (end, 0),
            (end, (d[2] - b[2]) / 2.34),
            (start, (c[2] - a[2]) / 2.34),
        ),
    )


def parapet(k, art, wall, i, side):
    # Separate blocks carry their own flat copings. The uphill traverse
    # continues down below them as a visible foundation, including at bends.
    p = k.s[i]
    begin = p["d"]
    end = begin + k.step
    y = side * 3.58
    a, b = k.road.at(i, y, -3.45), k.road.at(i + 1, y, -3.45)
    c, d = k.road.at(i, y, -0.02), k.road.at(i + 1, y, -0.02)
    masonry(wall, (a, b), (c, d), begin / 5, end / 5)
    if begin < 135 or begin > 8055:
        return
    cap = 0.65 + 0.025 * math.sin(i * 12)
    faces = []
    for offset in (3.19, 3.58):
        low = [k.road.pos(d, offset * side, -0.06) for d in (begin + 0.09, end - 0.09)]
        top = [raised(v, cap) for v in low]
        masonry(wall, low, top, begin / 4.5, end / 4.5)
        faces.append((low, top))
    (a, b), (c, d) = faces
    for j in range(2):
        solid(art, (a[j], b[j], d[j], c[j]), GRANITE)
    solid(art, (b[0], b[1], d[1], d[0]), SUNLIT)
    if i % 4 == 0:
        at, h = site(k, begin + 1.2, 3.4 * side)
        art.box(at(0, 0, 0.57), (0.105, 0.14, 0.43), h, CHALK)
        art.box(at(0, 0, 0.9), (0.113, 0.15, 0.16), h, CHARCOAL)
        art.box(
            at(-0.062, 0, 0.93), (0.014, 0.083, 0.085), h, RED if side < 0 else CHALK
        )


def cut_height(d, turn):
    if d < 215 or d > 7980 or 4100 < d < 4770:
        return 0
    # Trim at the inside apex, where the two grades come together.
    taper = smooth(16, 33, abs(d - turn))
    strata = 1.7 + 0.88 * math.sin(d / 96) + 0.39 * math.sin(d / 33)
    if 1460 < d < 1660:
        strata = 2.65 + 0.57 * math.sin(d / 12)
    if d > 5530:
        strata *= 0.55
    return taper * strata


def cut(k, art, wall, i, side, turn):
    foot = []
    crown = []
    fill = []
    cap = []
    for j in (i, i + 1):
        d = k.s[j]["d"]
        rise = cut_height(d, turn)
        foot.append(k.road.at(j, side * 3.83, -0.13))
        x, y, z = k.road.at(j, side * (3.83 + 0.21 * rise), rise)
        crown.append((x, y, z))
        cap.append(
            (
                x + side * 0.1 * math.sin(k.s[j]["h"]),
                y - side * 0.1 * math.cos(k.s[j]["h"]),
                z - 0.12,
            )
        )
        x, y, z = k.road.at(j, side * 10)
        fill.append((x, y, k.height_at(x, y) - 0.51))
    if max(a[2] - b[2] for a, b in zip(crown, foot)) < 0.15:
        return
    d = k.s[i]["d"]
    masonry(wall, foot, crown, d / 5.4, (d + k.step) / 5.4)
    solid(art, (cap[0], cap[1], crown[1], crown[0]), GRANITE)
    tint = lin(0x748237 if d < 4800 else 0x988F7A)
    art.face((crown[0], crown[1], fill[1], fill[0]), (tint, tint, GRANITE, GRANITE))
    if i % 3 == 0:
        # Small discolored drainage slots in the toe of the stonework.
        at, h = site(k, d + 1, side * 3.838)
        art.box(at(0, 0, 0.14), (0.22, 0.12, 0.17), h, CHARCOAL)


def roadside(k, art, walls, trees, tile, turns):
    for i, p in enumerate(k.s[:-1]):
        d = p["d"]
        turn = min(turns, key=lambda value: abs(d - value))
        up = 1 if math.cos(p["h"]) > 0 else -1
        parapet(k, art, walls, i, -up)
        cut(k, art, walls, i, up, turn)

    rng = k.rng
    # Denser and darker on the wooded ramps. Place roots on the sampled
    # hillside and keep the trunk clear of every return road above it.
    for i in range(1920):
        d = rng.uniform(-65, 4210)
        if d > 3020 and rng.random() < (d - 3020) / 1150:
            continue
        side = rng.choice((-1, 1))
        span = rng.uniform(7, 38) if i % 4 else rng.uniform(41, 105)
        if (45 < d < 196 or 2600 < d < 2770) and span < 22:
            continue
        at, _ = site(k, d, side * span)
        x, y, z = at(0, 0, 0)
        if (166 < x < 242 and 16 < y < 67) or (78 < x < 117 and 943 < y < 970):
            continue
        if k.road.tree.find((x, y, 0))[2] < 10.2:
            continue
        ground = k.height_at(x, y) - z
        if 1450 < d < 1700 and side > 0 and x < 174:
            continue
        scale = rng.uniform(0.74, 1.24) * (1 - 0.53 * smooth(3000, 4200, d))
        choice = rng.choice([0, 1, 2, 2, 2, 3])
        height = (16 if choice != 3 else 6) * scale
        width = height * (0.31 if choice in (0, 2) else 0.54)
        yaw = rng.random() * math.pi
        for angle in (yaw, yaw + math.pi / 2):
            dx, dy = math.cos(angle) * width, math.sin(angle) * width
            tile(
                trees,
                [
                    at(-dx, -dy, ground - 2),
                    at(dx, dy, ground - 2),
                    at(dx, dy, ground + height),
                    at(-dx, -dy, ground + height),
                ],
                choice,
                4,
                1,
            )

    # Low alpine rose and daisy groups grow in pockets, away from the cuts.
    for i in range(370):
        d = rng.uniform(12, 4990)
        side = -1 if math.cos(k.s[k.road.index(d)]["h"]) > 0 else 1
        if 67 < d < 162 or 2580 < d < 2720:
            continue
        at, _ = site(k, d, side * 4.02)
        art.tube(at(0, 0, -0.2), 0.65, 0.42, 0.6, PINE, lin(0x71833A), 5, lin(0x587232))
        for j in range(5):
            pt = at(
                rng.uniform(-0.44, 0.44),
                rng.uniform(-0.33, 0.33),
                rng.uniform(0.27, 0.43),
            )
            tint = lin(rng.choice((0xFF4A7C, 0xB53166, 0xDC3665))) if i % 3 else CHALK
            art.tube(pt, 0.095, 0.061, 0.146, PINE, tint, 4, tint)


def chevron(art, at, left, offset=0):
    # Seen from the approach, positive v is the rider's left.
    sign = 1 if left else -1

    def panel(v, z):
        return at(-0.118, offset + sign * v, 1.12 + z)

    solid(
        art,
        [
            at(-0.09, offset + v, z)
            for v, z in ((0.61, 0.72), (-0.61, 0.72), (-0.61, 1.52), (0.61, 1.52))
        ],
        CHARCOAL,
    )
    for delta in (-0.28, 0.28):
        for flip in (-1, 1):
            points = [
                panel(v + delta, z * flip)
                for v, z in ((-0.23, 0.37), (0.02, 0.37), (0.27, 0), (0.02, 0))
            ]
            solid(art, points if flip * sign > 0 else points[::-1], CHALK)


def numbered_bend(k, art, signs, tile, i, turn):
    side = -1 if i % 2 == 0 else 1
    d = turn - 24 if i != 47 else turn + 19
    at, h = site(k, d, side * 3.54)
    art.tube(at(0, 0, -0.42), 0.065, 0.05, 3.26, STEEL, CHALK, 8)
    art.box(at(0, 0, 1.69), (0.13, 1.42, 1.42), h, CHARCOAL)
    tile(
        signs,
        [
            at(-0.082, v, z)
            for v, z in ((0.694, 1.7), (-0.694, 1.7), (-0.694, 3.1), (0.694, 3.1))
        ],
        i,
        6,
        8,
    )
    chevron(art, at, i % 2 == 0)
    # A second marker at the apex faces approaching traffic.
    at, h = site(k, turn, side * 3.58)
    art.tube(at(0, 0, -0.16), 0.05, 0.041, 1.51, STEEL, CHALK, 6)
    # The sign here faces the outside, perpendicular to the road.
    chevron(art, lambda a, v, z: at(side * v, -side * a, z), i % 2 == 0)


def stripe(k, art, d, v, length, width, tint):
    solid(
        art,
        [
            k.road.pos(d + a, v + b, 0.046)
            for a, b in ((0, 0), (length, 0), (length, width), (0, width))
        ],
        tint,
    )


def encouragement(k, art, paint, tile, d, kind):
    # A little skew makes separate brush strokes read across the lane.
    tile(
        paint,
        [
            k.road.pos(d + a, v, 0.055)
            for a, v in ((0, 2.38), (0.32, -2.38), (3.97, -2.38), (3.67, 2.38))
        ],
        kind,
        4,
        1,
    )
    for j, tint in enumerate((lin(0x119865), CHALK, RED)):
        stripe(k, art, d + 4.52 + j * 0.07, 0.77 - j * 1.54, 0.43, 1.47, tint)


def fan(k, art, d, side, jersey, pose, offset=3.82):
    at, h = site(k, d, side * offset)
    skin = lin(k.rng.choice((0xE3AD85, 0xB16F4F, 0x955739, 0xE6B08F)))
    for s in (-1, 1):
        x = s * 0.124
        art.box(at(x, -side * 0.055, -0.079), (0.15, 0.29, 0.061), h, CHALK)
        art.box(at(x, -side * 0.055, -0.018), (0.15, 0.29, 0.11), h, CHARCOAL)
        beam(art, at(x, 0, 0.09), at(0.87 * x, 0, 0.86), 0.139, CHARCOAL)
        elbow = at(s * 0.35, -side * 0.077, 1.4 if pose else 1.17)
        hand = at(s * 0.42, -side * 0.22, 1.85 if pose else 1.28)
        beam(art, at(s * 0.19, 0, 1.35), elbow, 0.115, jersey)
        beam(art, elbow, hand, 0.095, skin)
    art.tube(at(0, 0, 0.77), 0.194, 0.245, 0.67, jersey, jersey, 7, jersey)
    art.tube(at(0, -side * 0.029, 1.44), 0.118, 0.15, 0.277, skin, skin, 7, skin)
    art.tube(
        at(0, -side * 0.029, 1.66), 0.162, 0.105, 0.113, CHARCOAL, jersey, 7, jersey
    )
    art.box(at(0, -side * 0.166, 1.677), (0.264, 0.158, 0.034), h, jersey)
    beam(art, at(0, -side * 0.194, 0.79), at(0, -side * 0.241, 1.4), 0.024, CHALK)
    if pose and d % 3 < 1:
        art.box(at(0, -side * 0.24, 1.84), (1.1, 0.055, 0.45), h, SUNLIT)
        vec = (side * math.cos(h), side * math.sin(h), 0)
        words(
            art, "VAI!", at(0, -side * 0.282, 1.94), vec, (0, 0, 1), 0.36, 1, 0xB72338
        )


def supporters(k, art, distances, side):
    for j, d in enumerate(distances):
        fan(
            k,
            art,
            d,
            side,
            lin((0xA62660, 0x238294, 0xE04A32, 0xE5E2D9, 0xEBA030, 0x263352)[j % 6]),
            j % 3,
        )


def climbing_bends(k, art, paint, signs, tile, turns):
    for i, d in enumerate(turns):
        numbered_bend(k, art, signs, tile, i, d)
        if i > 1 and i % 3 == 0:
            encouragement(k, art, paint, tile, d - 44, (i // 3) % 3)
    for d, kind in (
        (112, 0),
        (1585, 2),
        (5199, 1),
        (5211, 0),
        (5228, 1),
        (5246, 2),
        (6735, 2),
        (8070, 0),
    ):
        encouragement(k, art, paint, tile, d, kind)
    # Hand-painted bar and arrow field on the climb past the camper.
    for side in (-1, 1):
        for colour in (0, 1, 2):
            tint = [lin(0x108250), CHALK, RED][colour]
            stripe(k, art, 5215.9, side * (1.98 + colour * 0.209), 9.6, 0.15, tint)
    supporters(k, art, [5216, 5218, 5220, 5222, 5224, 5225, 5227, 5230, 5232, 5233], 1)
    supporters(k, art, [5274, 5276, 5279, 5280], 1)
    supporters(k, art, [6739, 6741, 6743, 6745, 6747, 6749], -1)
    supporters(k, art, [8077, 8079, 8081, 8084, 8086], -1)


def snowfields(k, art, turns):
    # Tapered, uneven windrow sections rather than isolated floating panels.
    dirty, ice, fresh = lin(0x99A8B7), lin(0xD7E7F5), lin(0xFAFDFE)
    rng = k.rng
    for side in (-1, 1):
        last = None
        for j in range(1100):
            d = 5480 + j * 2.5
            if d > 8005:
                break
            turn = min(turns, key=lambda t: abs(d - t))
            ridge = (
                0.96
                + 0.86 * math.sin(d / 38 + side)
                + 0.56 * math.sin(d / 17 + side * 0.25)
            )
            cover = smooth(5510, 6470, d) * smooth(22, 38, abs(d - turn))
            h = cover * max(0, ridge)
            if side == 1:
                h += 1.37 * smooth(6701, 6724, d) * smooth(6792, 6816, d)
            if side == -1:
                h *= smooth(11, 22, abs(d - 6744))
            if h < 0.15 or d > 8000:
                if last:
                    art.face(last, (dirty, ice, fresh, ice, dirty))
                last = None
                continue
            margin = 4.2 + 0.17 * math.sin(d * 0.66)
            a = margin + min(0.96, h * 0.54)
            z = h + rng.uniform(-0.09, 0.23)
            line = [
                k.road.pos(d, s * side, height)
                for s, height in (
                    (margin, -0.44),
                    (a - 0.42, z * 0.76),
                    (a, z),
                    (a + 2.6, z + 0.25),
                    (a + 5, -4.6),
                )
            ]
            if last:
                for index, (lo, hi) in enumerate(
                    ((dirty, ice), (ice, fresh), (fresh, ice), (ice, dirty))
                ):
                    art.face(
                        (last[index], line[index], line[index + 1], last[index + 1]),
                        (lo, lo, hi, hi),
                    )
            if last is None:
                art.face(line, (dirty, ice, fresh, ice, dirty))
            last = line
    # Low projecting spurs. Buried skirts keep every side anchored when
    # the valley floor falls away sharply under the downhill face.
    for i in range(1300):
        d = rng.uniform(3140, 7830)
        x, y, _ = k.road.pos(d, rng.choice((-1, 1)) * rng.uniform(8, 91))
        _, n, dist = k.road.tree.find((x, y, 0))
        station = k.s[n]["d"]
        if dist < 11 or dist > 48 or station > 7870 or abs(station - 3970) < 22:
            continue
        r = min(dist - 6, rng.uniform(0.58, 3.27))
        z = k.height_at(x, y)
        top = (x - r * 0.24, y + r * 0.07, z + 0.38 * r)
        edge = []
        for j in range(5):
            a = j * math.tau / 5
            reach = r * rng.uniform(0.59, 1)
            edge.append(
                (
                    x + math.cos(a) * reach,
                    y + 0.66 * math.sin(a) * reach,
                    z + r * rng.uniform(-0.11, 0.18),
                )
            )
        for j, p in enumerate(edge):
            q = edge[(j + 1) % len(edge)]
            tint = lin((0xA7A5A3, 0x9B978D, 0x777B7E, 0x898580)[(i + j) % 4])
            art.face((top, p, q), (lin(0xAAA59A), tint, tint))

            def foot(a, x=x, y=y, r=r):
                return x + (a[0] - x) * 1.52, y + (a[1] - y) * 1.52, a[2] - 1.7 * r

            art.face((q, p, foot(p), foot(q)), (tint, tint, CHARCOAL, CHARCOAL))

    # Landlocked patches on the high side of the scree, clear of every road.
    for i in range(375):
        d = rng.uniform(5690, 8180)
        x, y, _ = k.road.pos(d, rng.choice((-1, 1)) * rng.uniform(19, 66))
        _, n, dist = k.road.tree.find((x, y, 0))
        if dist < 21 or k.s[n]["d"] > 7870:
            continue
        z = k.height_at(x, y) + 0.67
        edge = []
        for j in range(9):
            angle = j * math.tau / 9
            a = x + math.cos(angle) * rng.uniform(6, 12)
            b = y + math.sin(angle) * rng.uniform(4, 7)
            edge.append((a, b, k.height_at(a, b) - 1.25))
        for j, p in enumerate(edge):
            art.face(((x, y, z), p, edge[(j + 1) % 9]), (fresh, ice, dirty))


def panel(art, at, side, u, v, z, width, height, tint):
    solid(
        art,
        [
            at(u + x * side, v, z + y)
            for x, y in (
                (-width * 0.5, 0),
                (width * 0.5, 0),
                (width * 0.5, height),
                (-width * 0.5, height),
            )
        ],
        tint,
    )


def lettering(art, label, at, h, side, u, v, z, size, width, tint):
    words(
        art,
        label,
        at(u, v, z),
        (side * math.cos(h), side * math.sin(h), 0),
        (0, 0, 1),
        size,
        width,
        tint,
    )


def shutters(art, at, h, side, x, v, z, tint, striped=False):
    panel(art, at, side, x, v, z, 1.17, 1.57, SUNLIT)
    panel(art, at, side, x, v - side * 0.02, z + 0.077, 1.02, 1.38, GLASS)
    panel(art, at, side, x, v - side * 0.035, z + 0.12, 0.062, 1.31, SUNLIT)
    panel(art, at, side, x, v - side * 0.04, z + 0.87, 1.04, 0.06, SUNLIT)
    art.box(at(x, v - side * 0.075, z - 0.11), (1.26, 0.22, 0.126), h, SUNLIT)
    for end in (-1, 1):
        edge = x + end * 0.876
        art.box(at(edge, v, z), (0.47, 0.114, 1.5), h, tint)
        if striped:
            for y in (0, 0.5, 1):
                solid(
                    art,
                    [
                        at(edge + a * end, v - side * 0.071, z + y + b)
                        for a, b in (
                            (-0.231, 0),
                            (0.231, 0.31),
                            (0.231, 0.51),
                            (-0.231, 0.2),
                        )
                    ],
                    lin(0x538ACA),
                )


def flower_box(art, at, h, side, x, v, z):
    art.box(at(x, v, z), (1.41, 0.37, 0.26), h, COPPER)
    for j in range(7):
        a = x - 0.61 + j * 0.2
        c = RED if j % 2 else lin(0xFB7580)
        art.tube(
            at(a, v - side * 0.13, z + 0.16),
            0.15,
            0.104,
            0.17 + j % 3 * 0.055,
            PINE,
            c,
            5,
            c,
        )


def inn(k, art, walls, d, v, width, depth, height, title, wall, shade, timber=False):
    at, h = site(k, d, v)
    side = 1 if v > 0 else -1
    front = -(depth * 0.5 + 0.023) * side
    art.box(at(0, 0, -6), (width, depth, height + 6), h, wall, 0.59)
    art.box(at(0, 0, -3), (width + 0.19, depth + 0.18, 3.34), h, GRANITE)
    art.box(at(0, 0, height - 0.37), (width + 0.8, depth + 1.13, 0.45), h, COPPER)
    art.roof(
        at(0, 0, height), width + 0.55, depth + 0.63, depth * 0.29, h, lin(0x3B4046)
    )
    if timber:
        art.box(
            at(0, 0, height - 3.33),
            (width + 0.075, depth + 0.061, 2.96),
            h,
            lin(0x8E5B3B),
        )
        front -= side * 0.065
    # Deep eaves, narrower on the end walls. The balconies on the main
    # terrace are real projecting ledges rather than painted silhouettes.
    count = round(width / 2.63)
    for i in range(count):
        x = width * ((i + 0.5) / count - 0.5)
        shutters(art, at, h, side, x, front, height - 2.58, shade)
        if height > 8.3:
            shutters(art, at, h, side, x, front, height - 5.24, shade)
            flower_box(art, at, h, side, x, front - 0.16 * side, height - 5.52)
        if abs(x) > 1.5:
            panel(art, at, side, x, front, 0.38, 1.52, 1.88, GLASS)
            panel(art, at, side, x, front - side * 0.055, 1.91, 1.52, 0.068, STEEL)
        if not timber and i % 2 == 0:
            art.box(at(x, front * 0.63, height + 0.25), (1.57, 1.73, 1.12), h, wall)
            art.roof(
                at(x, front * 0.63, height + 1.36),
                1.16,
                0.98,
                0.55,
                h + math.pi * 0.5,
                CHARCOAL,
            )
            panel(
                art,
                at,
                side,
                x,
                front * 0.63 - 0.87 * side,
                height + 0.46,
                0.91,
                0.78,
                GLASS,
            )
    for end in (-1, 1):
        # The cut into the mountainside exposes the front corner.
        u = end * (width * 0.5 + 0.12)
        base = [at(u, v, -3.2) for v in (-depth * 0.51, depth * 0.51)]
        masonry(walls, base, [raised(a, 3.53) for a in base], 0, depth / 4)

        # Rotate local u and v by a quarter-turn on the gable end.
        def face(u, v, w):
            return at(-v, u, w)

        for z in (1.02, height - 2.77):
            for x in (-2.37, 0, 2.37):
                shutters(
                    art,
                    face,
                    h + math.pi * 0.5,
                    end,
                    x,
                    -end * (width * 0.5 + 0.063),
                    z,
                    shade,
                )
        panel(
            art,
            face,
            end,
            0,
            -end * (width * 0.5 + 0.09),
            height - 4.47,
            6.05,
            1.25,
            wall,
        )
        lettering(
            art,
            title,
            face,
            h + math.pi * 0.5,
            end,
            0,
            -end * (width * 0.5 + 0.11),
            height - 4.16,
            0.8,
            5.84,
            0x702728,
        )
        art.box(
            at(end * (width * 0.5 - 0.7), 0, height + 1), (0.65, 0.69, 2.29), h, GRANITE
        )
        art.box(
            at(end * (width * 0.5 - 0.7), 0, height + 3.29),
            (0.76, 0.8, 0.14),
            h,
            CHARCOAL,
        )
    panel(art, at, side, 0, front - side * 0.09, 2.77, width - 0.42, 1.01, SUNLIT)
    lettering(
        art,
        title,
        at,
        h,
        side,
        0,
        front - 0.125 * side,
        2.91,
        0.98,
        width - 1,
        0x693631,
    )
    art.box(at(0, front, 0.05), (2.13, 0.4, 2.54), h, COPPER)
    for x in (-0.45, 0.45):
        panel(art, at, side, x, front - 0.23 * side, 0.54, 0.68, 1.57, GLASS)
    for j in range(count + 1):
        art.box(
            at((j / count - 0.5) * (width - 0.5), front - side * 1.17, -0.4),
            (0.23, 0.22, 3),
            h,
            COPPER,
        )
    art.box(at(0, front - side * 0.64, 2.51), (width + 0.24, 1.48, 0.24), h, shade)
    art.box(at(0, front - side * 0.85, -4), (width + 1.05, 2.12, 4.06), h, GRANITE)
    base = [
        at(x, front - side * 1.93, -4)
        for x in (-width * 0.5 - 0.525, width * 0.5 + 0.525)
    ]
    masonry(walls, base, [raised(a, 4) for a in base], 0, width / 5)


def church(k, art, walls):
    at, h = site(k, 129, -12.35)
    plaster = lin(0xFFF5D8)
    roof = lin(0x465461)
    art.box(at(1, 0, -5), (11.3, 6.2, 10), h, plaster)
    art.roof(at(1, 0, 5), 11.3, 6.2, 2.9, h, roof)
    for x in (-2.94, -0.53, 1.88, 4.29):
        panel(art, at, -1, x, 3.15, 1.39, 0.77, 2.51, GLASS)
        panel(art, at, -1, x, 3.18, 2.78, 0.77, 0.083, plaster)
    art.box(at(-5.1, 0.73, -4), (3.68, 3.68, 16.13), h, plaster)
    for a, b in [((-6.98, -1.14), (-6.98, 2.61)), ((-6.98, 2.61), (-3.22, 2.61))]:
        base = [at(x, y, -4.12) for x, y in [a, b]]
        masonry(walls, base, [raised(p, 4.13) for p in base], 0, 0.81)
    # The square belfry carries the paired dark arches and a clock face
    # on each side. A narrow metal spire rises above the four gables.
    for j in range(4):
        a = h + j * math.pi / 2
        x, y, z = at(-5.1, 0.73, 0)

        def face(u, v, w, x=x, y=y, z=z, a=a):
            return (
                x + math.cos(a) * u - math.sin(a) * v,
                y + math.sin(a) * u + math.cos(a) * v,
                z + w,
            )

        panel(art, face, 1, 0, -1.86, 0.03, 1.61, 3.15, COPPER)
        panel(art, face, 1, 0, -1.88, 0.09, 1.36, 2.99, CHARCOAL)
        panel(art, face, 1, 0, -1.86, 4.57, 0.38, 1.51, GLASS)
        for u in (-0.61, 0.61):
            panel(art, face, 1, u, -1.86, 7.88, 0.74, 1.69, CHARCOAL)
            for t in range(7):
                b, c = t * math.pi / 7, (t + 1) * math.pi / 7
                solid(
                    art,
                    [
                        face(u, -1.86, 9.57),
                        face(u + 0.37 * math.cos(b), -1.86, 9.57 + 0.37 * math.sin(b)),
                        face(u + 0.37 * math.cos(c), -1.86, 9.57 + 0.37 * math.sin(c)),
                    ],
                    CHARCOAL,
                )
        for radius, v, tint in ((0.8, -1.88, COPPER), (0.685, -1.91, CHALK)):
            for i in range(16):
                b, c = i * math.tau / 16, (i + 1) * math.tau / 16
                solid(
                    art,
                    [
                        face(0, v, 11.08),
                        face(radius * math.cos(b), v, 11.08 + radius * math.sin(b)),
                        face(radius * math.cos(c), v, 11.08 + radius * math.sin(c)),
                    ],
                    tint,
                )
        beam(art, face(0, -1.98, 11.08), face(-0.28, -1.98, 11.45), 0.086, CHARCOAL)
        beam(art, face(0, -1.98, 11.08), face(0.44, -1.98, 11.25), 0.081, CHARCOAL)
    for z in (0.03, 3.99, 7.39, 10.09, 12.01):
        art.box(at(-5.1, 0.73, z), (3.92, 3.92, 0.15), h, lin(0xC79A62))
    art.tube(at(-5.1, 0.73, 12.14), 2.77, 0.065, 5.78, roof, CHARCOAL, 8)
    beam(art, at(-5.1, 0.73, 17.7), at(-5.1, 0.73, 19.19), 0.107, CHARCOAL)
    beam(art, at(-5.52, 0.73, 18.75), at(-4.68, 0.73, 18.75), 0.091, CHARCOAL)


def awning(art, at, x, y, width, shade):
    # Side triangles, sloped canvas and a short hanging valance.
    solid(
        art,
        [
            at(u + x, y + v, z)
            for u, v, z in (
                (-width / 2, 0, 3.11),
                (width / 2, 0, 3.11),
                (width / 2, 1.5, 2.68),
                (-width / 2, 1.5, 2.68),
            )
        ],
        shade,
    )
    panel(art, at, -1, x, y + 1.51, 2.39, width, 0.3, shade)
    for side in (-1, 1):
        u = x + width / 2 * side
        beam(art, at(u, y, 1.84), at(u, y + 1.51, 2.68), 0.059, STEEL)


def shop(k, art, huts, tile):
    at, h = site(k, 8078, -9.4)
    art.box(at(0, 0, -4), (13, 6, 10.37), h, lin(0x754F39))
    art.box(at(0, 0, 6.37), (13.7, 6.66, 0.35), h, CHARCOAL)
    for x in (-5.2, -2.6, 0, 2.6, 5.2):
        shutters(art, at, h, -1, x, 3.048, 4.17, RED, True)
    for x in (-6.44, -2.17, 2.17, 6.44):
        art.box(at(x, 3, -0.31), (0.26, 0.42, 6.72), h, GRANITE)
        art.box(at(x, 3, 6.5), (0.093, 0.093, 1.07), h, STEEL)
    for z in (6.94, 7.52):
        art.box(at(0, 3, z), (12.93, 0.075, 0.096), h, STEEL)
    for j, x in enumerate((-4.27, 0, 4.27)):
        tile(
            huts,
            [
                at(x + u, 3.11, z)
                for u, z in ((1.94, -0.1), (-1.94, -0.1), (-1.94, 3.14), (1.94, 3.14))
            ],
            2 if j != 1 else 1,
            3,
            1,
        )
        awning(art, at, x, 3.15, 4.13, lin(0x428ABF) if j == 1 else RED)
        art.box(at(x, 3.46, -0.13), (3.84, 0.68, 0.71), h, COPPER)
        art.box(at(x, 3.46, 0.58), (3.98, 0.77, 0.085), h, SUNLIT)
    tile(
        huts,
        [
            at(-6.56, v, z)
            for v, z in ((2.87, 0), (-2.87, 0), (-2.87, 4.11), (2.87, 4.11))
        ],
        2,
        3,
        1,
    )
    lettering(
        art,
        "STELVIO",
        lambda x, y, z: at(-y, x, z),
        h + math.pi / 2,
        -1,
        0,
        6.58,
        4.75,
        1.12,
        5.74,
        0xFFF2CA,
    )
    lettering(
        art, "SPORT    STELVIO    FOTO", at, h, -1, 0, 3.25, 3.32, 0.84, 11.63, 0xF2EDD6
    )


def grill(k, art, huts, tile):
    # The cart faces riders on the final approach rather than the summit road.
    at, h = site(k, 8064, -7.1)
    orange = lin(0xFF7423)
    art.box(at(0, 0, -0.39), (1.53, 3.2, 1.33), h, STEEL)
    tile(
        huts,
        [
            at(-0.79, v, z)
            for v, z in ((1.58, 0.02), (-1.58, 0.02), (-1.58, 2.11), (1.58, 2.11))
        ],
        1,
        3,
        1,
    )
    art.roof(at(0, 0, 2.6), 3.69, 3.47, 0.52, h + math.pi / 2, orange)
    for v in (-1.81, 1.81):
        art.box(at(-1.87, v * 0.7, -0.24), (0.077, 0.077, 2.98), h, STEEL)
    art.box(at(-2.09, 0, 2.23), (0.081, 4.33, 0.45), h, orange)
    lettering(
        art,
        "GRILL",
        lambda x, y, z: at(-y, x, z),
        h + math.pi / 2,
        -1,
        0,
        2.148,
        2.28,
        0.47,
        2.87,
        0x212636,
    )
    art.box(at(-0.26, 0, 0.89), (1.87, 3.65, 0.092), h, SUNLIT)
    for j, tint in enumerate((RED, OCHRE, CHALK, RED)):
        art.tube(
            at(-1, 1.13 - j * 0.21, 0.98), 0.077, 0.053, 0.26, tint, tint, 7, CHALK
        )


def tower(k, art):
    at, h = site(k, 8105, -21)
    dark = lin(0x554F48)
    pale = lin(0xA79B8A)
    art.tube(at(0, 0, -9), 9, 8, 15, dark, pale, 16, STEEL)
    for i in range(14):
        angle = i * math.tau / 14
        for z in (1.33, 4.12):
            for q, tint in ((0, GLASS), (-0.64, RED), (0.64, RED)):
                u = angle + q / 8
                art.box(
                    at(8.36 * math.cos(u), 8.36 * math.sin(u), z),
                    (0.38, 0.92 if q == 0 else 0.39, 1.22),
                    h + u,
                    tint,
                )
    for i in range(16):
        angle = i * math.tau / 16
        a = at(8.05 * math.cos(angle), 8.05 * math.sin(angle), 6)
        b = at(
            8.05 * math.cos(angle + math.tau / 16),
            8.05 * math.sin(angle + math.tau / 16),
            6,
        )
        beam(art, a, raised(a, 1.1), 0.083, STEEL)
        beam(art, raised(a, 1.1), raised(b, 1.1), 0.093, STEEL)
    art.tube(at(0, 0, 6), 7.1, 7.1, 2.76, dark, pale, 16)
    art.tube(at(0, 0, 8.76), 7.9, 4.18, 1.58, COPPER, GRANITE, 16)
    art.tube(at(0, 0, 10.33), 4.18, 4.18, 4.98, dark, pale, 16)
    art.tube(at(0, 0, 15.31), 4.88, 0.02, 2.36, CHARCOAL, GRANITE, 16)
    for i in range(10):
        angle = i * math.tau / 10

        def window(u, v, z, angle=angle):
            return at(
                u * math.cos(angle) - v * math.sin(angle),
                u * math.sin(angle) + v * math.cos(angle),
                z,
            )

        for z in (10.8, 13.31):
            panel(art, window, 1, 0, -4.19, z, 0.82, 1.24, CHARCOAL)
            for s in (-1, 1):
                panel(art, window, 1, 0.607 * s, -4.21, z, 0.39, 1.23, RED)
        panel(art, window, 1, 0, -7.15, 6.68, 2.57, 1.47, GLASS)
        beam(art, window(0, -4.84, 15.36), window(0, 0, 17.73), 0.075, STEEL)
    beam(art, at(0, 0, 17.52), at(0, 0, 19.73), 0.095, STEEL)


def summit_sign(k, art):
    at, h = site(k, 8056, 4.48)
    brown = lin(0x854333)

    def front(u, v, z):
        return at(-v, u, z)

    for v in (-1.07, 1.07):
        art.tube(at(0, v, -0.61), 0.074, 0.065, 4.47, STEEL, CHALK, 8)
        for i in range(5):
            art.tube(
                at(0, v, 0.8 + i * 0.174),
                0.078,
                0.078,
                0.107,
                CHALK,
                [RED, CHALK, GLASS, OCHRE, PINE][i],
                6,
            )
    art.box(at(0, 0, 1.78), (0.146, 3.63, 1.86), h, brown)
    art.box(at(-0.08, 0, 1.84), (0.018, 3.51, 1.74), h, CHALK)
    art.box(at(-0.1, 0, 1.89), (0.019, 3.41, 1.64), h, brown)
    for z, title in ((2.98, "Stilfserjoch"), (2.47, "passo Stelvio"), (1.99, "2757 m")):
        lettering(
            art, title, front, h + math.pi / 2, -1, 0, 0.13, z, 0.6, 3.13, 0xFFFDF1
        )


def refreshments(k, art, d, side):
    at, h = site(k, d, 4.9 * side)
    art.box(at(0, 0, -1.93), (6.74, 1.29, 2.84), h, CHALK)
    art.box(at(0, 0, 0.91), (6.92, 1.47, 0.12), h, STEEL)
    lettering(
        art,
        "MELE    RISTORO    MELE",
        at,
        h,
        side,
        0,
        -0.66 * side,
        0.23,
        0.58,
        6.3,
        0x902D37,
    )
    for j in range(24):
        x = -3.17 + j * 0.274
        if j % 4 == 0:
            art.tube(at(x, 0, 1.03), 0.11, 0.075, 0.48, lin(0xD78320), OCHRE, 7, CHALK)
        else:
            art.tube(
                at(x, -0.37 * side, 1.03), 0.068, 0.086, 0.152, STEEL, CHALK, 5, CHALK
            )
    for j in range(3):
        fan(k, art, d - 2.12 + j * 2, side, lin(0x396DAD), False, 5.74)


def build_villages(k, art, huts, tile, walls):
    inn(
        k, art, walls, 116, 11, 19, 8, 9.65, "BELLA VISTA", lin(0xF1D499), lin(0xB23232)
    )
    church(k, art, walls)
    inn(k, art, walls, 2696, 11, 13, 8, 7.51, "ROCCA BIANCA", CHALK, COPPER, True)
    inn(
        k, art, walls, 3970, 14, 23, 9, 10.18, "FRANZENSHÖHE", lin(0xEFC265), PINE, True
    )
    for d in (3029, 5733):
        refreshments(k, art, d, 1)
    inn(k, art, walls, 8085, 11.18, 18, 9, 9.84, "HOTEL STELVIO", lin(0xF6D78E), COPPER)
    inn(k, art, walls, 8111, 13, 21, 9, 8.73, "SCI ESTIVO", SUNLIT, CHARCOAL, True)
    shop(k, art, huts, tile)
    grill(k, art, huts, tile)
    tower(k, art)
    summit_sign(k, art)
