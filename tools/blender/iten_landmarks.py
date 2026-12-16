"""Fixed Kamariny oval, highland farm rows and Iten market structures."""

import math

from arenberg import beam
from worldkit import Painted, lin


def site(k, distance, offset=0):
    p = k.road.pos(distance, offset)
    h = k.s[k.road.index(distance)]["h"]
    cs, sn = math.cos(h), math.sin(h)

    def at(u, v, w=0):
        return (p[0] + u * cs - v * sn, p[1] + u * sn + v * cs, p[2] + w)

    return at, h


def farms(k, art):
    for d in range(4010, 7020, 73):
        for side in (-1, 1):
            offset = side * k.rng.uniform(27, 66)
            at, h = site(k, d, offset)
            length = k.rng.uniform(36, 65)
            width = k.rng.uniform(18, 38)
            corners = [at(u, v) for u, v in ((0, 0), (length, 0), (length, width * side), (0, width * side))]
            field = lin(k.rng.choice((0x63784A, 0x7D894A, 0x706D47, 0x8D8550)))

            def ground(pt, up):
                x, y, _ = pt
                return (x, y, k.height_at(x, y) + up)

            art.face([ground(c, 0.36) for c in (corners if side > 0 else corners[::-1])], (field,) * 4)
            for n in range(2, int(width) - 1, 2):
                pts = [
                    ground(at(u, (n + v) * side), 0.61) for u, v in ((0, 0), (length, 0), (length, 1.1), (0, 1.1))
                ]
                leaves = lin(k.rng.choice((0x637F39, 0x748943, 0x506D36)))
                art.face(pts if side > 0 else pts[::-1], (leaves,) * 4)
    base, h = site(k, 5638, -5.08)

    def herder(u, v, w):
        return base(u, v, w - 0.344)

    wood = lin(0x766347)
    skin = lin(0x76543E)
    beam(art, herder(0, 0, 0.05), herder(0.03, 0, 0.90), 0.15, lin(0x485355))
    beam(art, herder(0.22, 0.06, 0.04), herder(0.14, 0, 0.91), 0.145, lin(0x485355))
    art.box(herder(0.09, 0, 0.8), (0.43, 0.28, 0.64), h, lin(0x96704C))
    art.tube(herder(0.10, 0, 1.45), 0.126, 0.124, 0.225, skin, skin, 7)
    art.tube(herder(0.10, 0, 1.65), 0.19, 0.14, 0.08, wood, wood, 8)
    beam(art, herder(0.28, 0, 1.35), herder(0.46, -0.10, 1.08), 0.104, lin(0x896640))
    beam(art, herder(0.46, -0.10, 1.08), herder(0.55, -0.17, 1.21), 0.085, skin)
    beam(art, herder(0.58, -0.19, -0.08), herder(0.53, -0.15, 1.82), 0.047, wood)
    # Taller maize beside the farm gate, with paired blades and tassels.
    at, _ = site(k, 5650, 8)
    for j in range(7):
        for i in range(29):
            x, y, _ = at(i * 0.69, j * 1.3)
            z = k.height_at(x, y)
            top = k.rng.uniform(1.0, 1.6)
            art.tube((x, y, z), 0.026, 0.017, top, lin(0x718048), lin(0x98A65B), 4)
            for sign in (-1, 1):
                leaves = (
                    (x, y, z + top * 0.40),
                    (x + 0.27, y + sign * 0.44, z + top * 0.80),
                    (x + 0.12, y + sign * 0.76, z + top * 0.58),
                )
                art.face(leaves, (lin(0x687B43), lin(0x8F9950), lin(0x7A8C46)))


def track(k, art):
    gate, h = site(k, 8738, 6.5)
    for v in (-1.85, 1.85):
        art.box(gate(0.154, v, -0.48), (0.246, 0.235, 2.631), h, lin(0xDBCEAF))
        art.box(gate(0.16, v, -0.28), (0.262, 0.247, 0.419), h, lin(0x7F392D))
        art.box(gate(0.16, v, 1.18), (0.262, 0.247, 0.187), h, lin(0x217154))
    art.box(gate(0.143, 0, 1.558), (0.195, 4.25, 0.838), h, lin(0xEFEAD2))
    art.roof(gate(0.143, 0, 2.382), 0.39, 4.13, 0.187, h, lin(0x26785A))
    ground, h = site(k, 8760, 57)

    def at(u, v, w):
        return ground(u, v, w - 2.2)

    def outline(radius):
        ring = []
        for centre, phi in ((43, -math.pi / 2), (-43, math.pi / 2)):
            for i in range(41):
                a = phi + math.pi * i / 40
                ring.append((centre + radius * math.cos(a), radius * math.sin(a)))
        return ring + [ring[0]]

    base = [at(x, y, 0.18) for x, y in outline(32)]
    art.face(base[:-1], (lin(0x98A259),) * (len(base) - 1))
    for j in range(351):
        x = k.rng.uniform(-71, 71)
        y = k.rng.uniform(-31, 31)
        if math.hypot(max(abs(x) - 42, 0), y) > 29:
            continue
        r = k.rng.uniform(0.263, 2.46)
        art.face(
            (
                at(x - r, y, 0.192),
                at(x + 0.25 * r, y - 0.413 * r, 0.192),
                at(x + r, y, 0.192),
                at(x - 0.22 * r, y + 0.53 * r, 0.192),
            ),
            (lin(k.rng.choice((0xAF9A5B, 0x829540, 0x95A23A))),) * 4,
        )
    # Worn earth along the inside, slightly darker red on the outer bank.
    for lo, hi, tint, z in (
        (31.9, 40.3, 0xA4482A, 0.30),
        (32.1, 35.44, 0xD6763E, 0.325),
        (35.44, 38.6, 0xBA582C, 0.325),
        (31.9, 32.11, 0xEAC591, 0.354),
    ):
        a, b = outline(lo), outline(hi)
        for j in range(len(a) - 1):
            pts = (at(*a[j], z), at(*a[j + 1], z), at(*b[j + 1], z), at(*b[j], z))
            art.face(pts[::-1], (lin(tint),) * 4)

    # Historic 2016–17 stand. The two gaps in the weatherboards are rear doors.
    def stand(u, v, w):
        return at(u + 24, v, w)

    steel = lin(0x56615B)
    cream = lin(0xEFE1CA)
    paint = lin(0x1F8267)
    wood = lin(0x584331)
    for n in range(8):
        v = 43 + n * 0.922
        z = 0.43 + n * 0.474
        for side in (-1, 1):
            art.box(stand(side * 9.41, v, z), (15.92, 0.913, 0.151), h, lin(0x95603F if n in (2, 6) else 0x548F80))
            art.box(stand(side * 9.41, v - 0.435, z - 0.352), (15.98, 0.11, 0.423), h, paint)
        art.box(stand(0, v, z - 0.421), (2.8, 0.935, 0.392), h, cream)
        art.box(stand(0, v + 0.233, z - 0.097), (2.8, 0.472, 0.309), h, cream)
    for u in (-17, -11, -5, 5, 11, 17):
        for v, high in ((42.23, 7.68), (50.36, 6.48)):
            art.box(stand(u, v, -0.45), (0.281, 0.284, high + 0.45), h, cream)
            for j, shade in enumerate((paint, wood, lin(0xB04933))):
                art.box(stand(u, v, 0.43 + j * 0.785), (0.291, 0.297, 0.621), h, shade)
        beam(art, stand(u, 41.34, 7.66), stand(u, 51.21, 6.36), 0.242, wood)
        for sign in (-1, 1):
            beam(art, stand(u, 42.27, 5.67), stand(u + sign * 1.69, 42.27, 7.12), 0.17, wood)
    roof = (stand(-19, 41.03, 7.82), stand(19, 41.03, 7.82), stand(19, 51.41, 6.47), stand(-19, 51.41, 6.47))
    art.face(roof, (lin(0xB6C3B9),) * 4)
    art.face(roof[::-1], (steel,) * 4)
    art.box(stand(0, 41.29, 7.05), (38.13, 0.24, 0.81), h, paint)
    art.box(stand(0, 41.18, 7.69), (38.19, 0.25, 0.17), h, cream)
    for u in range(-17, 18, 2):
        if abs(u) == 11:
            continue
        for j in range(6):
            art.box(
                stand(u, 50.31, 3.61 + 0.441 * j),
                (1.968, 0.131, 0.378),
                h,
                lin(0x517E73 if u % 4 == 1 else 0x649C8F),
            )
    for u in range(-37, 38):
        beam(art, stand(u * 0.5, 41.03, 7.842), stand(u * 0.5, 51.41, 6.492), 0.046, cream)
    for u in (-41, 41):
        for v in (-3.7, 3.7):
            art.box(at(u, v, 0.12), (0.157, 0.155, 2.5), h, cream)
        art.box(at(u, 0, 2.56), (0.179, 7.5, 0.161), h, cream)
    # The stand is open at the front. Small groups sit with feet below the next plank.
    for n in range(46):
        side = -1 if n < 23 else 1
        row = 1 + 2 * ((n % 23) // 9)
        u = side * (2.943 + (n % 23) % 9 * 1.419 + (0.38 if row == 3 else 0))
        v = 42.89 + row * 0.922
        z = 0.557 + row * 0.474
        jersey = lin(k.rng.choice((0x336689, 0xCE5532, 0xEFE7C0, 0xCBC63D, 0x343D66)))
        skin = lin(0x6D4631)
        art.tube(stand(u, v, z), 0.181, 0.233, 0.626, jersey, jersey, 6)
        art.tube(stand(u, v, z + 0.597), 0.119, 0.148, 0.252, skin, skin, 7, wood)
        for side in (-1, 1):
            beam(
                art,
                stand(u + 0.102 * side, v, z + 0.02),
                stand(u + 0.102 * side, v - 0.441, z + 0.034),
                0.143,
                steel,
            )
            beam(
                art,
                stand(u + 0.102 * side, v - 0.441, z + 0.034),
                stand(u + 0.128 * side, v - 0.489, z - 0.416),
                0.121,
                steel,
            )
    # Parallel warm-up rails and tall poles behind the bend, outside the running line.
    last = None
    for j in range(39):
        a = math.pi * (j / 38 - 0.5)
        u = 43 + 45.25 * math.cos(a)
        v = 45.25 * math.sin(a)
        art.box(at(u, v, -0.17), (0.136, 0.136, 1.36), h, cream)
        if last is not None:
            beam(art, last, at(u, v, 1.02), 0.111, paint)
        last = at(u, v, 1.02)


def market(k, art):
    colors = (0x78877C, 0xBE965D, 0xA76854, 0x70A4A4, 0xD2BA8E, 0x7A9C76)
    for j, d in enumerate(range(12640, 13120, 14)):
        for side in (-1, 1):
            if 12795 < d < 12862 or (12858 < d < 12905 and side < 0) or k.rng.random() < 0.23:
                continue
            at, h = site(k, d, side * k.rng.uniform(9, 14))
            width = k.rng.uniform(6.3, 11.0)
            depth = k.rng.uniform(4.2, 6.3)
            high = k.rng.uniform(2.5, 3.4)
            tone = lin(colors[(j + (side + 1)) % len(colors)])
            art.box(at(0, 0, -1.5), (width, depth, high + 1.5), h, tone)
            art.roof(
                at(0, 0, high),
                width + 0.7,
                depth + 0.95,
                0.64,
                h,
                lin(k.rng.choice((0x919391, 0x877A6D, 0x9C8270))),
            )
            front = -side * (depth / 2 + 0.04)
            for u in (-width * 0.28, width * 0.28):
                art.box(at(u, front, 0.52), (width * 0.27, 0.11, 1.39), h, lin(0x425455))
                art.box(at(u, front - side * 0.08, 1.95), (width * 0.31, 0.18, 0.11), h, lin(0xC1BBB0))
            art.box(at(0, front, 0.02), (1.18, 0.13, 2.06), h, lin(0x45433A))
            art.box(
                at(0, front, high - 0.61),
                (width * 0.88, 0.16, 0.51),
                h,
                lin(k.rng.choice((0x724A3F, 0x3B676A, 0x42684D))),
            )
            if j % 3 == 0:
                art.box(at(0, front - side * 0.91, 2.38), (width * 0.91, 2.0, 0.14), h, lin(0xAF926F))
                for u in (-width * 0.42, width * 0.42):
                    art.box(at(u, front - side * 1.74, -0.28), (0.10, 0.10, 2.68), h, lin(0x6E6654))
    carrier = lin(0x4F4C40)
    for d in range(12360, 13216, 44):
        at, h = site(k, d, 5.1)
        art.tube(at(0, 0, -0.45), 0.14, 0.09, 7.2, lin(0x65584A), lin(0x8D7756), 7)
        art.box(at(0, 0, 6.3), (0.15, 2.3, 0.12), h, carrier)
        if d < 13170:
            nxt, _ = site(k, d + 44, 5.1)
            for v in (-0.94, 0.94):
                a = at(0, v, 6.43)
                b = nxt(0, v, 6.43)
                mid = tuple((x + y) * 0.5 for x, y in zip(a, b))
                mid = (mid[0], mid[1], mid[2] - 0.48)
                beam(art, a, mid, 0.028, carrier)
                beam(art, mid, b, 0.028, carrier)


def add(k):
    art = Painted(k)
    for d in range(-40, 17860, 6):
        for side in (-1, 1):
            if 12600 < d < 13150 or 58 < d < 108 or 16940 < d < 16965:
                continue
            x, y, _ = k.road.pos(d + k.rng.uniform(-2, 2), side * k.rng.uniform(4.14, 7.7))
            z = k.height_at(x, y)
            shade = lin(k.rng.choice((0xA29856, 0x848B4E, 0x939053, 0x9D8C53)))
            for j in range(3):
                dx = k.rng.uniform(-0.23, 0.23)
                dy = k.rng.uniform(-0.20, 0.20)
                h = k.rng.uniform(0.17, 0.57)
                art.face(
                    (
                        (x + dx - 0.054, y + dy, z),
                        (x + dx + 0.054, y + dy, z),
                        (x + dx * 1.62, y + dy * 1.64, z + h),
                    ),
                    (shade,) * 3,
                )
    farms(k, art)
    track(k, art)
    market(k, art)


def pictured(k, name):
    mesh = type(k.B["terrain"])(name, "terrain")
    mesh.colours = []
    mesh.uvs = []
    k.B[name] = mesh
    return mesh


def picture(mesh, vertices, uv):
    mesh.faces.append(tuple(mesh.v(p) for p in vertices))
    mesh.colours.extend([(1, 1, 1, 1)] * 4)
    mesh.uvs.extend(uv)


def vegetation(k):
    trees = pictured(k, "ItenFlora")
    # Keep the near sightlines clear, with smaller acacia clusters between farm plots.
    for d0, side in (
        (70, -26),
        (166, 18),
        (2780, 34),
        (2848, -38),
        (5565, 44),
        (5635, -37),
        (8660, 133),
        (8818, 128),
        (12773, 26),
        (12838, -33),
        (16941, 19),
    ):
        for j in range(18):
            d = d0 + j * 4.9 + k.rng.uniform(-3, 3)
            x, y, _ = k.road.pos(d, side + k.rng.uniform(-4.05, 11.8))
            z = k.height_at(x, y) - 0.418
            tall = k.rng.uniform(5.7, 10.84)
            half = 0.723 * tall
            for theta in (0, math.pi / 2):
                dx = half * math.cos(theta)
                dy = half * math.sin(theta)
                picture(
                    trees,
                    (
                        (x - dx, y - dy, z),
                        (x + dx, y + dy, z),
                        (x + dx, y + dy, z + tall),
                        (x - dx, y - dy, z + tall),
                    ),
                    ((0, 0), (0.5, 0), (0.5, 1), (0, 1)),
                )
    for d in range(-64, 17940, 17):
        if (
            53 < d < 134
            or 2770 < d < 2990
            or 5580 < d < 5700
            or 8530 < d < 8960
            or 12600 < d < 13170
            or 16855 < d < 17066
        ):
            continue
        for row in range(1 + int(k.rng.random() < 0.27)):
            side = k.rng.choice((-1, 1))
            lateral = side * (k.rng.uniform(11.76, 37) if row == 0 else k.rng.uniform(50, 130))
            if side < 0 and d > 15800 and k.rng.random() < 0.86:
                continue
            x, y, _ = k.road.pos(d + k.rng.uniform(-6, 6), lateral)
            z = k.height_at(x, y) - 0.10
            succulent = k.rng.random() < 0.23
            tall = k.rng.uniform(3.9, 7.4) if succulent else k.rng.uniform(4.2, 9.1)
            half = tall * (0.35 if succulent else 0.77)
            yaw = k.rng.random() * math.pi
            u = 0.5 if succulent else 0
            uv = ((u, 0), (u + 0.5, 0), (u + 0.5, 1), (u, 1))
            for ang in (yaw, yaw + math.pi / 2):
                dx = math.cos(ang) * half
                dy = math.sin(ang) * half
                picture(
                    trees,
                    (
                        (x - dx, y - dy, z),
                        (x + dx, y + dy, z),
                        (x + dx, y + dy, z + tall),
                        (x - dx, y - dy, z + tall),
                    ),
                    uv,
                )
    horizon = pictured(k, "KerioRim")
    # Keep both texture edges out of the rider's field of view on the turn.
    centre, _ = site(k, 16955, 0)

    def rim(u, z):
        angle = math.radians(-37 + 175 * u)
        return centre(2200 * math.cos(angle), -2200 * math.sin(angle), z)

    for i in range(60):
        a = i / 60
        b = (i + 1) / 60
        picture(
            horizon, (rim(a, -1430), rim(b, -1430), rim(b, 1440), rim(a, 1440)), ((a, 0), (b, 0), (b, 1), (a, 1))
        )
