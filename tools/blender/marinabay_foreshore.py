"""The open promenade and the two shores reflected in the bay."""

import math
from random import Random

from bondi import beam
from iten_landmarks import picture, site
from worldkit import lin


def frame(k, viewer, d, left, turn=0):
    """Looking from viewer, u runs across the facade and v into the building."""
    x, y, z = k.road.pos(d, left)
    sx, sy, _ = k.road.pos(viewer)
    yaw = math.atan2(y - sy, x - sx) - math.pi / 2 + turn
    c, s = math.cos(yaw), math.sin(yaw)

    def at(u, v, w=0):
        return (x + c * u - s * v, y + s * u + c * v, z + w)

    return at, yaw


def contact(art, p, x, y, width, depth):
    """Ground the visitors and seats with a soft-edged patch at paving height."""
    middle = p(x, y, 0.027)
    dots = [
        p(
            x + width * math.cos(i * math.pi / 4),
            y + depth * math.sin(i * math.pi / 4),
            0.027,
        )
        for i in range(8)
    ]
    dim = lin(0x1D1C30)
    paving = lin(0x806E76)
    for a, b in zip(dots, dots[1:] + dots[:1]):
        art.face((middle, a, b), (dim, paving, paving))


def edge(k, art, palms, people):
    bar = lin(0xB4AE97)
    post = lin(0x606577)
    # Shallow copper rail with an amber band inside its handrail.
    for d in range(-56, 10776, 12):
        if 5324 < d < 5443 or 1852 < d < 1876:
            continue
        for z, thick, tone in (
            (0.44, 0.04, post),
            (1.08, 0.072, bar),
            (0.996, 0.044, lin(0xFCD184)),
        ):
            beam(
                art,
                k.road.pos(d, 8.07, z),
                k.road.pos(d + 12, 8.07, z),
                thick,
                thick,
                tone,
            )
        for u in (0, 4, 8):
            art.tube(k.road.pos(d + u, 8.07), 0.067, 0.043, 1.11, post, bar, 5)
        if 8 < d < 162 or 3520 < d < 3720 or 7550 < d < 7740 or 9980 < d < 10295:
            # No pole between the camera and a close landmark.
            side = -1 if d < 180 else 1
            at, h = site(k, d, side * 7.77)
            art.tube(at(0, 0), 0.19, 0.12, 0.78, lin(0x242541), post, 7)
            art.tube(
                at(0, 0, 0.78),
                0.115,
                0.105,
                0.18,
                lin(0xFFA546),
                lin(0xFFF9BC),
                7,
                lin(0xFFDB81),
            )

    for d in range(-28, 10798, 39):
        if 5300 <= d <= 5480:
            continue
        p, h = site(k, d, -9.38)
        if not (3574 < d < 3730 or 7460 < d < 7770 or 10050 < d < 10316):
            art.tube(p(0, 0), 0.12, 0.064, 5.45, post, bar, 7)
            beam(art, p(0, 0, 5.34), p(0, 1.28, 5.78), 0.13, 0.15, post)
            art.box(p(0, 1.35, 5.69), (0.37, 0.89, 0.13), h, lin(0xFFF4AD))
            art.box(p(0, 1.35, 5.82), (0.42, 1, 0.11), h, post)
            # Splayed fan palms with light from underneath.
            height = k.rng.uniform(5.9, 9.2)
            for angle in (0.38, 1.95):
                u, v = height * 0.47 * math.cos(angle), height * 0.47 * math.sin(angle)
                picture(
                    palms,
                    (
                        p(8 - u, -v, -0.12),
                        p(8 + u, v, -0.12),
                        p(8 + u, v, height),
                        p(8 - u, -v, height),
                    ),
                    ((0, 0), (1, 0), (1, 1), (0, 1)),
                )
        if d % 4 == 0:
            contact(art, p, 0, 1.5, 1.53, 0.48)
            for u in (-1, 1):
                art.box(p(u, 1.5), (0.23, 0.56, 0.45), h, post)
            art.box(p(0, 1.5, 0.4), (2.78, 0.60, 0.1), h, lin(0xAD7348))
            art.box(p(0, 1.25, 0.49), (2.78, 0.1, 0.4), h, lin(0x996448))

    # Pixel bounds of a couple, three friends and a photographer. The second
    # row starts at 238 px, not halfway down the sheet. Leave room at the kerb.
    groups = ((276, 0, 480, 231), (0, 237, 253, 500), (299, 237, 485, 500))
    for j, d in enumerate(range(16, 10725, 43)):
        if 5290 < d < 5460 or 1830 < d < 1875:
            continue
        side = 1 if j % 4 in (0, 3) else -1
        # Keep the groups together and beyond the bollards where the view turns.
        gap = 9 if (3620 < d < 3632 or 10118 < d < 10127) else 0
        p, _ = site(k, d + gap, 7.14 * side if side > 0 else -7.45)
        left, top, right, bottom = groups[j % 3]
        height = 1.76 if j % 3 != 2 else 1.58
        half = 0.5 * height * (right - left) / (bottom - top)
        a, b = half * 0.50, half * 0.866
        contact(art, p, 0, 0, 0.65, 0.82 * half)
        picture(
            people,
            (p(-a, b, 0), p(a, -b, 0), p(a, -b, height), p(-a, b, height)),
            tuple(
                (u / 512, 1 - v / 512)
                for u, v in ((left, bottom), (right, bottom), (right, top), (left, top))
            ),
        )


def shimmer(k, art, at, level, colours, columns, reach, span, count):
    # The lengths scatter along the direction to the viewer, but each
    # reflected storey breaks horizontally. Shorten ripples in the foreground.
    for j in range(count):
        t = k.rng.random()
        depth = reach * (0.09 + 0.91 * t)
        centre = columns[j % len(columns)]
        u = (centre + k.rng.uniform(-span, span)) * (1 - 0.54 * t)
        width = k.rng.uniform(0.4, span * 0.36) * (1 - 0.62 * t)
        height = k.rng.uniform(0.25, 1.8)
        shade = lin(k.rng.choice(colours))
        corners = tuple(
            (*at(u + x, -depth + y)[:2], level + 0.08)
            for x, y in (
                (-width, -height),
                (width, -height),
                (width, height),
                (-width, height),
            )
        )
        art.face(corners, (shade,) * 4)


def city(k, terrain, glass, lights, streaks, level):
    warm = lin(0xFFB86C)
    # Side arcades close enough for a rider to see the lit shopfronts.
    for d in range(30, 10724, 72):
        if 3400 < d < 3920 or 5220 < d < 5580 or 7340 < d < 7920 or 9780 < d < 10530:
            continue
        at, h = site(k, d, -42)
        tone = lin((0x7D497A, 0x416791, 0x557B87)[d // 72 % 3])
        upper = d // 72 % 2
        terrain.box(at(0, 0, -2), (72, 20, 5.85), h, lin(0x0B1828))
        glass.box(at(0, 0.15, 3.75), (71, 20, 3.94 + upper * 1.4), h, tone)
        terrain.box(at(0, 0, 7.69 + upper * 1.4), (72, 24, 0.57), h, tone)
        terrain.box(at(0, 0, 3.75), (72, 26, 0.45), h, lin(0x82473B))
        terrain.box(at(0, 13.09, 3.79), (71.86, 0.14, 0.23), h, warm)
        for j in range(-31, 34, 9):
            terrain.box(at(j, 12, -1), (0.43, 0.48, 5.22), h, lin(0x69596E))
            tone = lin((0x8392BE, 0xFFA358, 0xDD8298, 0xF2C690)[j // 9 % 4])
            lights.face(
                (
                    at(j - 0.45, 12.4, 2.73),
                    at(j - 0.45, 12.4, 2.92),
                    at(j + 4.34, 12.4, 2.92),
                    at(j + 4.34, 12.4, 2.73),
                ),
                (warm,) * 4,
            )
            # One lit and one shaded pane behind each pier.
            for u, v in ((0.38, tone), (4.28, lin(0x38345A))):
                x = j + u
                terrain.face(
                    (
                        at(x, 10.13, 0.47),
                        at(x, 10.13, 3.32),
                        at(x + 3.68, 10.13, 3.32),
                        at(x + 3.68, 10.13, 0.47),
                    ),
                    (lin(0x443E60), v, v, lin(0x3E3654)),
                )
    for d in range(-40, 10950, 116):
        if 3420 < d < 3820 or 7410 < d < 7890 or 9950 < d < 10440:
            continue
        at, h = site(k, d, -k.rng.uniform(105, 212))
        width = k.rng.uniform(24, 47)
        height = k.rng.uniform(42, 132)
        glass.box(at(0, 0, -3), (width, 28, height + 3), h, lin(0x89A0CE))
        lights.box(
            at(0, 0, height),
            (width + 1, 29, 1.8),
            h,
            lin(k.rng.choice((0xFFBA76, 0x86DFFD, 0x75E5D3))),
        )
        glass.box(at(5, 0, height + 1.8), (width * 0.54, 26, 6), h, lin(0x9CA9D1))
        glass.box(at(0, 34, -3), (104, 27, 11), h, lin(0x8893BA))
        lights.box(at(0, 34, 8), (105, 27, 1), h, warm)
    for viewer, station, offset, depth in (
        (80, 719, 737, 789),
        (1840, 2444, 428, 632),
        (5360, 6236, 595, 869),
        (10120, 10670, 463, 615),
    ):
        at, h = frame(k, viewer, station, offset)
        up = level - at(0, 0)[2]
        centres = []
        for j in range(19):
            u = (j - 9) * 41
            if viewer == 80:
                u -= 284
            elif viewer == 1840:
                u -= 86
            centres.append(u)
            v = k.rng.uniform(0, 90)
            width = k.rng.uniform(23, 44)
            height = (56 + 53 * math.sin(math.pi * j / 18) + k.rng.uniform(-36, 48)) * (
                1.45 if j % 5 == 1 else 0.86
            )
            if viewer == 1840 and j >= 15:
                height *= 0.54
            shade = lin(k.rng.choice((0xFFBB65, 0x83F7F4, 0x87BFFF, 0xD7BCF2)))
            if j % 4 == 1:
                # A second, setback wing and a lantern instead of a flat roof.
                glass.box(
                    at(u + 15, v + 13, up),
                    (width * 0.73, 19, height * 0.7),
                    h,
                    lin(0x526281),
                )
                lights.box(
                    at(u + 15, v + 13, up + height * 0.7),
                    (width * 0.75, 20, 2.1),
                    h,
                    shade,
                )
                lights.tube(
                    at(u, v, up + height + 11),
                    width * 0.24,
                    0.92,
                    11,
                    shade,
                    lin(0xB3E6FC),
                    8,
                )
            if j % 4 == 2:
                for tier in range(1, 4):
                    lights.box(
                        at(u, v, up + height * tier * 0.233),
                        (width + 1, 28.5, 2.24),
                        h,
                        lin(0x0B1D3B),
                    )
            for base, w, rise in (
                (0, 1, height),
                (height, 0.81, 7),
                (height + 7, 0.55, 5),
            ):
                glass.box(
                    at(u, v, up + base), (width * w, 28 * w, rise), h, lin(0x9FACD0)
                )
                lights.box(
                    at(u, v, up + base + rise - 0.95),
                    (width * w + 0.4, 28 * w + 0.4, 1.2),
                    h,
                    shade,
                )
            if j % 3 == 1:
                lights.tube(
                    at(u, v, up + 12 + height), 0.9, 0.16, 12, shade, lin(0xFFCCCB), 5
                )
            if j % 2:
                for side in (-1, 1):
                    lights.box(
                        at(u + side * (width * 0.5 - 0.5), v - 14.2, up + 4),
                        (1.68, 0.7, height - 5),
                        h,
                        shade,
                    )
            if j % 3 == 0:
                glass.tube(
                    at(u - 9, v - 41, up),
                    18,
                    17,
                    height * 0.44,
                    lin(0xC2E4FF),
                    shade,
                    12,
                )
                for i in range(3):
                    lights.tube(
                        at(u - 9, v - 41, up + height * 0.44 - i * 4),
                        17.8,
                        17.8,
                        1.5,
                        shade,
                        shade,
                        12,
                    )
            glass.box(at(u, -7, up), (42, 31, k.rng.uniform(8, 18)), h, lin(0xCDD4F3))
            lights.box(at(u, -24, up), (42, 4, 1.94), h, warm)
        shimmer(
            k,
            streaks,
            at,
            level,
            (0x627CAF, 0x879CB5, 0x6AA8BD, 0xCC996C),
            centres,
            depth,
            17,
            718,
        )

    # Short, broken images of the opposite bank in the shallow angle of the
    # Merlion view. The streaks taper into the centre rather than filling in.
    at, h = site(k, 1840)
    for j in range(580):
        bearing = 0.52 + (j % 7) * 0.145 + k.rng.uniform(-0.055, 0.055)
        reach = k.rng.uniform(34, 202)

        def ripple(x, y, reach=reach, bearing=bearing):
            u = (reach + y) * math.cos(bearing) - x * math.sin(bearing)
            v = (reach + y) * math.sin(bearing) + x * math.cos(bearing)
            return (*at(u, v)[:2], level + 0.075)

        w = k.rng.uniform(0.29, 1.47) * reach / 122
        tint = lin((0x49688C, 0xC9AA52, 0x5487AA, 0x98654E)[j % 4])
        streaks.face(
            (ripple(-w, -0.58), ripple(w, -0.58), ripple(w, 0.58), ripple(-w, 0.58)),
            (tint,) * 4,
        )


def sands(k, walls, glass, lights, streaks, level):
    at, h = frame(k, 80, 609, 348, -0.315)
    sand = lin(0xFFF1C4)
    lemon = lin(0xFFD267)
    cobalt = lin(0x6585C2)
    # The open spans and the dark undersides make three separate towers
    # legible from across the bay. Keep the deck fixed to the tops.
    for u in (-83, -11, 61):
        for sign in (-1, 1):
            lower = None
            for height in (2, 37, 72, 111, 150, 183):
                sway = sign * (5 + 19 * (1 - height / 183) ** 2)
                ring = [
                    at(u + x, sway + y, height)
                    for x, y in ((-20, -6), (20, -6), (20, 6), (-20, 6))
                ]
                if lower:
                    for n in range(4):
                        m = (n + 1) % 4
                        walls.face(
                            (lower[n], lower[m], ring[m], ring[n]), (cobalt,) * 4
                        )
                    if sign < 0:
                        for edge in (0, 1):
                            beam(lights, lower[edge], ring[edge], 2, 2, sand)
                lower = ring
        for floor in (37, 72, 111, 150):
            lights.box(
                at(u, 0, floor), (41, 22 + 38 * (1 - floor / 183) ** 2, 1.26), h, cobalt
            )
        lights.box(at(u, 0, 0), (43, 62, 3.5), h, lin(0xAE723F))
        for pillar in range(-18, 21, 6):
            lights.box(at(u + pillar, -31, 0), (1.18, 0.94, 5), h, lemon)
    # Double lip on the curved cantilever, including its long illuminated bow.
    profile = (
        (-132, 0, 1),
        (-128, -9, 0),
        (-114, -18, -1),
        (67, -18, -1),
        (107, -14, 0.5),
        (131, -9, 2),
        (143, -2, 4),
        (141, 4, 4),
        (125, 11, 2),
        (87, 16, 0),
        (-114, 16, -1),
        (-128, 10, 0),
    )
    underside = []
    for j, (x, y, dz) in enumerate(profile):
        xx, yy, dh = profile[(j + 1) % len(profile)]
        underside.append(at(x, y, 182 + dz))
        for a, b, shade in ((182, 184, lemon), (184, 188, cobalt), (188, 189, sand)):
            lights.face(
                (
                    at(x, y, a + dz),
                    at(xx, yy, a + dh),
                    at(xx, yy, b + dh),
                    at(x, y, b + dz),
                ),
                (shade,) * 4,
            )
    lights.face(underside, (lin(0xBA8855),) * len(underside))
    lights.box(at(-4, 0, 187), (195, 17, 4), h, lin(0x416357))
    for j in range(-105, 110, 10):
        lights.tube(at(j, -5, 189), 0.46, 0.31, 4, sand, cobalt, 5)
        lights.tube(at(j, -5, 193), 4, 1.4, 3, lin(0x284B54), lin(0x76AE75), 6)

    # Low retail deck with a row of peaked skylights, set back from the water.
    ground = level - at(0, 0)[2]
    lights.box(at(0, 0, ground - 1), (394, 169, -ground + 1.1), h, lin(0x171E3F))
    glass.box(at(-12, -54), (300, 40, 13), h, cobalt)
    for z in (1, 7, 13):
        lights.box(at(-12, -74, z), (303, 2, 0.91), h, lemon)
    for j in range(-152, 145, 16):
        glass.roof(at(j, -54, 13), 15, 40, k.rng.uniform(3.8, 8.5), h, cobalt)
        lights.box(at(j, -74, 0), (1.66, 2.2, 14), h, sand)
    # Horizontal sunshades around the glass pavilion beyond the promenade.
    for j in range(9):
        z = 3.1 * j
        r = math.sqrt(max(0, 29**2 - z * z))
        inner = math.sqrt(max(0, 29**2 - (z + 3.1) ** 2))
        glass.tube(at(184, -75, z), r, inner, 3.1, cobalt, sand, 20)
        lights.tube(at(184, -75, z), r + 0.18, r + 0.18, 0.56, sand, sand, 20)
    lights.tube(
        at(184, -75, ground - 0.6),
        31,
        31,
        0.7 - ground,
        lin(0x32273F),
        lemon,
        20,
        lemon,
    )
    shimmer(
        k,
        streaks,
        at,
        level,
        (0xFAC475, 0xC9995D, 0xF8CC89, 0x80AECC),
        [-83, -11, 61, 184],
        586,
        23,
        1030,
    )


def merlion(k, lion, lights, level):
    at, _ = frame(k, 1840, 1867, 13.8)
    low = level - at(0, 0)[2]
    for i in range(5):
        r = 9.6 - i * 0.68
        up = -0.68 + i * 0.17
        lights.tube(
            at(0, 0, low - 0.25),
            r,
            r,
            up - low + 0.25,
            lin(0x21304D),
            lin(0x95888B),
            32,
            lin(0xABA4A2),
        )
        lights.tube(
            at(0, 0, up - 0.12),
            r + 0.02,
            r + 0.02,
            0.08,
            lin(0xAA6B44),
            lin(0xFFD994),
            32,
        )
    lights.tube(
        at(0, 0), 3.54, 3.14, 0.42, lin(0x4C5167), lin(0xC2D8E2), 28, lin(0x88A1A4)
    )
    # The right-facing photograph faces the water after reversing U.
    picture(
        lion,
        (at(-2.65, 0, 0.42), at(2.65, 0, 0.42), at(2.65, 0, 8.9), at(-2.65, 0, 8.9)),
        ((1, 0), (0, 0), (0, 1), (1, 1)),
    )
    for i in range(20):
        a = i * math.tau / 20
        lights.tube(
            at(3.32 * math.cos(a), 3.32 * math.sin(a), 0.28),
            0.23,
            0.17,
            0.18,
            lin(0x17CBD4),
            lin(0xAEFCFD),
            5,
            lin(0xA1ECFF),
        )


def waterfront(k, lights, palms):
    """Low planting, lamps and contact shadows help set the scale of the public spaces."""
    rng = Random(2160)
    for lo, hi in (
        (-20, 560),
        (1680, 2020),
        (3430, 3930),
        (5230, 5580),
        (7400, 7990),
        (9930, 10520),
    ):
        for d in range(lo, hi, 8):
            at, h = site(k, d, -15)
            if 3622 < d < 3715:
                continue
            tone = lin(0xFFBE5C if d < 7420 or d > 7990 else 0xA97BEF)
            lights.box(at(0, 0, -0.74), (8.18, 3.7, 1.26), h, lin(0x35304C))
            lights.box(at(0, 1.875, 0.275), (7.75, 0.094, 0.105), h, tone)
            for off in (-2.6, 0.02, 2.6):
                top = rng.uniform(0.41, 0.84)
                lights.tube(
                    at(off, 0.26, 0.38),
                    1.68,
                    1.31,
                    top,
                    lin(0x0D363E),
                    lin(0x368156),
                    7,
                    lin(0x2A8558),
                )
            if d % 24 == lo % 24:
                height = rng.uniform(4.55, 6.57)
                if not (7530 < d < 7760 or 10054 < d < 10316):
                    for angle in (0.61, 2.07):
                        x, y = (
                            height * 0.47 * math.cos(angle),
                            height * 0.47 * math.sin(angle),
                        )
                        picture(
                            palms,
                            (
                                at(-x, -y, 0.07),
                                at(x, y, 0.07),
                                at(x, y, height),
                                at(-x, y, height),
                            ),
                            ((0, 0), (1, 0), (1, 1), (0, 1)),
                        )
            if d % 16 == lo % 16:
                lights.tube(
                    at(0, 1.45, 0.32),
                    0.13,
                    0.105,
                    1.49,
                    lin(0x242E48),
                    lin(0x77778A),
                    5,
                )
                lights.tube(
                    at(0, 1.45, 1.69), 0.147, 0.168, 0.34, tone, lin(0xFFFFC9), 8, tone
                )

        # Trees stand behind the plaza with dark contact shadows below their crowns.
        for d in range(lo, hi, 11):
            at, h = site(k, d, -rng.uniform(67, 84))
            size = rng.uniform(3.24, 6.35)
            z = 1.62 + 0.8 * (1 + math.cos(2.2 * d))
            if 7420 < d < 7990 or 9930 < d < 10506:
                for i in range(3):
                    pos = at(
                        0.62 * size * math.sin(i * 2.1),
                        0.52 * size * math.cos(i * 2.1),
                        z + 1.16 + math.sin(i + 3 * d),
                    )
                    lights.tube(
                        pos,
                        size * 0.64,
                        size * 0.34,
                        size * 0.32,
                        lin(0x0D3544),
                        lin(0x427054),
                        7,
                        lin(0x2A6151),
                    )
                lights.tube(
                    at(0, 0, z + 2.2),
                    0.72 * size,
                    0.21 * size,
                    0.54 * size,
                    lin(0x203C42),
                    lin(0x355B4B),
                    6,
                    lin(0x2B6456),
                )
            lights.tube(
                at(0, 0, -1.6), 0.39, 0.24, 4.9, lin(0x372436), lin(0x74615C), 5
            )
            lights.tube(
                at(0, 0, z),
                size,
                size * 0.57,
                size * 0.39,
                lin(0x12353B),
                lin(0x3E6A55),
                9,
                lin(0x377453),
            )
            lights.tube(
                at(0, 0, z - 0.58), 0.95, size, 0.62, lin(0x1E4D46), lin(0x12353B), 9
            )
    # The garden and observation wheel stand in planted grounds.
    for lo, hi in ((7460, 7842), (9960, 10420)):
        for d in range(lo, hi, 6):
            at, h = site(k, d, 0)
            for edge in (17, 32):
                offset = -edge + 2.7 * math.sin(d * 0.044)
                lights.tube(
                    at(0, offset, -1.6),
                    5.1,
                    2.4,
                    2.42,
                    lin(0x0D2642),
                    lin(0x274853),
                    8,
                    lin(0x245148),
                )
                lights.tube(
                    at(1.2, offset, -0.9),
                    3.14,
                    0.53,
                    rng.uniform(1.58, 2.42),
                    lin(0x183640),
                    lin(0x3C8466),
                    6,
                )
                lights.tube(
                    at(-1.6, offset, 0.79),
                    0.27,
                    0.225,
                    0.25,
                    lin(0x92F3FB),
                    lin(0xF6E4FD),
                    5,
                    lin(0xEBC5FA),
                )
            a, b = k.road.pos(d, -28), k.road.pos(d + 6, -28)
            beam(lights, a, b, 6, 0.34, lin(0x6B4D5A))
            for offset in (-25, -31):
                beam(
                    lights,
                    k.road.pos(d, offset, 0.31),
                    k.road.pos(d + 6, offset, 0.31),
                    0.18,
                    0.17,
                    lin(0xFFA95E),
                )
