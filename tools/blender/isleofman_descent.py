"""From Brandywell and Kate's Cottage down to the outside of Creg-ny-Baa."""

import math

from isleofman_kit import axes, beam, frame, pane, spectator
from worldkit import lin


def chimney(art, p, h, x, y, z, pots):
    art.box(p(x, y, z), (0.95, 1.43, 2.24), h, lin(0xE1DBC2))
    art.box(p(x, y, z + 2.17), (1.09, 1.59, 0.2), h, lin(0x58534F))
    for j in range(pots):
        art.tube(
            p(x, y + 0.39 * (j - (pots - 1) / 2), z + 2.36),
            0.139,
            0.164,
            0.48,
            lin(0x7C4230),
            lin(0xB06642),
            8,
            lin(0x312F2A),
        )


def brandywell(k, art):
    p, h = frame(k, 4380)
    slate, stone, door, white = map(lin, (0x4A4854, 0x615C52, 0x9F4032, 0xEBE6CF))
    art.box(p(0, 7.3, -0.91), (5.6, 5.3, 3.51), h, stone)
    art.box(p(-2.84, 7.3, 1.16), (0.13, 3.81, 0.87), h, lin(0x27312F))
    art.box(p(0, 4.58, -0.13), (1.09, 0.134, 2.26), h, door)
    for i in [-1, 1]:
        pane(art, p, h, 1.68 * i, 4.64, 0.81, 1.05, 1.09, -1)
    corners = [p(u, v, 2.6) for u, v in [(-3, 4.4), (3, 4.4), (3, 10.2), (-3, 10.2)]]
    top = p(0, 7.3, 4.22)
    for a, b in zip(corners, corners[1:] + corners[:1]):
        art.face((a, b, top), (slate,) * 3)
        beam(art, a, top, 0.076, white)
    beam(art, top, p(0, 7.3, 5.67), 0.088, stone)
    beam(art, p(-0.72, 7.3, 5.36), p(0.72, 7.3, 5.36), 0.07, stone)
    for i in [-1, 1]:
        spectator(art, p(-3.9, 6.37 + i, -0.119), h - 0.78, 0xFF711D, 0, True)


def cottage(k, art):
    p, h = frame(k, 5550)
    chalk, slate, gate, pale = map(lin, (0xF4EEDB, 0x41494E, 0x1F5439, 0xE6E0CA))
    art.box(p(0, -8.9, -0.92), (12.3, 7.3, 6.63), h, chalk)
    art.roof(p(0, -8.9, 5.69), 12.37, 7.4, 3.1, h, slate)
    # The gable faces the climb. Cap the dark roof ends in limewash.
    for side in (-1, 1):
        end = 6.563 * side
        art.face(
            [p(end, -12.761, 5.68), p(end, -8.9, 8.72), p(end, -5.04, 5.68)][::-side],
            (chalk,) * 3,
        )
        art.box(p(side * 6.32, -8.9, 5.57), (0.48, 7.54, 0.138), h, pale)
    art.box(p(8.96, -8.85, -1.06), (6.24, 6.41, 4.4), h, chalk)
    art.roof(p(8.98, -8.85, 3.33), 6.23, 6.46, 2.09, h, slate)
    for sign in [-1, 1]:
        chimney(art, p, h, 5.45 * sign, -8.9, 7.62, 2)
        beam(art, p(-6.61, -8.9, 8.83), p(-6.61, -8.9 + sign * 4, 5.61), 0.141, pale)
        beam(
            art, p(6.11 * sign, -5.13, -0.29), p(6.11 * sign, -5.13, 5.66), 0.103, slate
        )
    end = axes(p(-6.15, -8.9), h + math.pi / 2)
    for i in (-1, 1):
        pane(art, end, h + math.pi / 2, 1.67 * i, 0, 0.82, 1.21, 1.68)
        pane(art, end, h + math.pi / 2, 1.67 * i, 0, 3.58, 1.14, 1.38)
    for u in [-4.06, 0, 4.06]:
        pane(art, p, h, u, -5.24, 3.53, 1.24, 1.41)
        if u:
            pane(art, p, h, u, -5.24, 0.75, 1.36, 1.58)
    art.box(p(0, -4.89, -0.21), (2.11, 1, 2.62), h, chalk)
    art.roof(p(0, -4.88, 2.4), 1.1, 2.23, 1.12, h + math.pi / 2, slate)
    art.box(p(0, -4.32, -0.21), (0.94, 0.14, 2.24), h, gate)
    pane(art, p, h, 8.99, -5.64, 0.44, 1.76, 1.42)
    # Distance board, flagstaff and a shallow shelter facing the road.
    art.tube(p(-9.52, -4.97, -0.19), 0.089, 0.076, 3.23, slate, slate, 8)
    art.tube(p(-7.95, -5.5, -0.15), 0.091, 0.044, 7.17, pale, pale, 8, pale)
    art.box(p(19.4, -6.27, -1.18), (5, 2.6, 2.73), h, gate)
    art.box(p(19.4, -4.936, -0.21), (4.5, 0.15, 1.45), h, lin(0x212E28))
    art.box(p(19.4, -6.03, 1.53), (5.4, 3.19, 0.24), h, slate)
    for j in range(4):
        spectator(
            art,
            p(15 + j * 0.83, -4.65, -0.59 - j * 0.047),
            h + math.pi,
            0xFE6D16,
            j,
            True,
        )
    for i in range(-28, 41):
        if i in (-1, 0) or 14 <= i < 23:
            continue
        d = 5550 + i
        angle = k.s[k.road.index(d)]["h"]
        art.box(k.road.pos(d, -4.3, -0.24), (1.02, 0.49, 1.01), angle, lin(0x837965))
        art.box(k.road.pos(d, -4.3, 0.76), (1.04, 0.53, 0.136), angle, pale)


def balcony(art, p, h, u, length, v, floor):
    trim, shade = map(lin, (0xF5EDDA, 0x998A78))
    art.box(p(u, v - 1, floor - 0.28), (length, 2.2, 0.29), h, trim)
    art.box(p(u, v - 0.97, floor - 0.36), (length + 0.13, 2.32, 0.116), h, shade)
    count = math.ceil(length / 0.28)
    for j in range(count + 1):
        x = u - length / 2 + j * length / count
        art.box(p(x, v, floor), (0.088, 0.105, 0.95), h, trim)
    for z in [floor + 0.14, floor + 0.94]:
        art.box(p(u, v, z), (length + 0.23, 0.159, 0.112), h, trim)
    for j in range(math.ceil(length / 3) + 1):
        x = u - length * 0.47 + j * (length * 0.94 / math.ceil(length / 3))
        art.box(p(x, v - 0.12, -1.12), (0.251, 0.243, floor + 0.91), h, trim)
        art.box(p(x, v - 0.12, floor - 0.51), (0.441, 0.413, 0.27), h, trim)


def hotel(k, art):
    centre, heading = frame(k, 6140)
    h = heading + 0.72
    p = axes(centre(0, -19.2), h)
    cream, slate, trim, wood = map(lin, (0xF5EFD8, 0x44494F, 0xF9EFDB, 0x3B4136))
    art.box(p(0, -0.67, -2.5), (24, 8.6, 9.01), h, cream)
    art.roof(p(0, -0.67, 6.5), 15.68, 8.7, 2.35, h, slate)
    for sign in [-1, 1]:
        u = 8.35 * sign
        # Twin projecting gables with pale bargeboards and stepped chimneys.
        art.box(p(u, 0, -2.5), (7.31, 10.14, 9.18), h, cream)
        ridge = 10.23 + 0.28 * sign
        for v in [-5.072, 5.072]:
            art.face(
                [p(u - 3.64, v, 6.65), p(u, v, ridge), p(u + 3.64, v, 6.65)],
                (cream,) * 3,
            )
        for side in [-1, 1]:
            roof = [p(u, v, ridge + 0.19) for v in [-5.53, 5.53]]
            roof.extend(p(u + side * 4.07, v, 6.42) for v in [5.53, -5.53])
            if side == 1:
                roof.reverse()
            art.face(roof, (slate,) * 4)
            beam(
                art,
                p(u, 5.58, ridge + 0.19),
                p(u + side * 4.07, 5.58, 6.42),
                0.177,
                trim,
            )
            art.box(p(u + side * 3.51, 5.12, -1.3), (0.124, 0.131, 7.91), h, wood)
        chimney(art, p, h, u, 3.51, 8.74 + 0.29 * sign, 3 if sign < 0 else 1)
        chimney(art, p, h, u, -3.73, 8.59 + 0.29 * sign, 2)
        for j in [-1, 1]:
            pane(art, p, h, u + 1.22 * j, 5.07, 4.04, 1.43, 1.83)
            pane(art, p, h, u + 1.22 * j, 5.07, 0.86, 1.66, 1.81)
        # Two projecting side bays, visible on arrival and on exit.
        sidewall = axes(p(sign * 12, 0), h - sign * math.pi / 2)
        for x in [-2.45, 2.32]:
            art.box(
                sidewall(x, 0.56, -1.43),
                (3.65, 1.18, 4.55),
                h - sign * math.pi / 2,
                cream,
            )
            art.roof(
                sidewall(x, 0.56, 3.1), 3.71, 1.22, 0.63, h - sign * math.pi / 2, slate
            )
            pane(art, sidewall, h - sign * math.pi / 2, x, 1.15, 0.87, 2.48, 1.67)
            pane(art, sidewall, h - sign * math.pi / 2, x, 0, 4.41, 1.34, 1.41)

    for i in range(-2, 3):
        pane(art, p, h, 1.79 * i, 3.65, 3.97, 1.17, 1.91)
        if i:
            pane(art, p, h, 1.81 * i, 3.65, 0.81, 1.25, 1.81)
    art.box(p(0, 3.72, 0.04), (1.42, 0.26, 2.66), h, wood)
    balcony(art, p, h, -3.48, 16, 7.05, 3.53)
    balcony(art, p, h, 8.35, 6.31, 7.36, 3.79)
    for j in range(20):
        u = -10.95 + j * 1.14
        if 3.67 < u < 5.55 or j in (3, 12, 17):
            continue
        spectator(
            art,
            p(u, 6.46, 3.8 if u > 5 else 3.55),
            h + math.pi,
            k.rng.choice((0x434B5F, 0x8F453D, 0xA99264, 0x355B55, 0x2E3039)),
            j,
        )
    # Level the terrace above the falling shoulder and close the low end.
    art.box(p(0, 1, -2.35), (26, 13.69, 2.39), h, lin(0x8C8A7E))
    stand(k, art, centre, heading)
    barriers(k, art)


def stand(k, art, p, h):
    steel, blue = map(lin, (0x7C8382, 0x285578))
    jackets = [0x295070, 0xB6A476, 0x343D45, 0x9D3E35, 0x384438, 0x3B6593, 0xD2D1C3]
    # Outside the bend, pointed at the riders approaching from Kate's.
    q = axes(p(12, -10.3), h + 0.14)
    for row in range(5):
        z = 0.14 + row * 0.547
        y = -1.05 * row
        art.box(q(7.47, y, z - 0.29), (18.24, 1.09, 0.26), h + 0.14, steel)
        for j in range(19):
            if j in [5, 13] or k.rng.random() < 0.175:
                continue
            spectator(
                art,
                q(j * 0.925 - 1.03, y, z - 0.033),
                h + math.pi - 0.26,
                k.rng.choice(jackets),
                j + row,
            )
    for x in range(-1, 18, 3):
        beam(art, q(x, -4.4, -1.8), q(x, -4.4, 3.57), 0.107, steel)
        beam(art, q(x, 0, -1.68), q(x, 0, 1.1), 0.091, steel)
        beam(art, q(x, -4.4, 2.12), q(x, 0, -0.83), 0.101, steel)
    for y, z in [(0, 1.09), (-4.4, 3.55)]:
        beam(art, q(-1, y, z), q(17, y, z), 0.087, steel)
    art.box(q(7.49, 0.62, -1.41), (18.1, 0.31, 2.34), h + 0.14, blue)


def barriers(k, art):
    dark, light, hay, twine = map(lin, (0x252C2F, 0xECE6D7, 0xD5AC65, 0x835730))
    for d in range(6016, 6240):
        h = k.s[k.road.index(d)]["h"]
        art.box(
            k.road.pos(d, 3.77, -0.109),
            (1.03, 0.418, 0.257),
            h,
            light if d % 2 else dark,
        )
    for d in range(6070, 6234, 2):
        h = k.s[k.road.index(d)]["h"]
        q = axes(k.road.pos(d, -4.79), h)
        if 6130 < d < 6140:
            continue
        tint = hay if d % 6 else lin(0xC59A59)
        for z in [-0.28, 0.365]:
            art.box(q(0, 0, z), (1.975, 1.02, 0.652), h, tint)
        for sign in [-1, 1]:
            beam(
                art,
                q(sign * 0.62, 0.519, -0.123),
                q(sign * 0.62, 0.519, 1.04),
                0.039,
                twine,
            )
            beam(
                art,
                q(sign * 0.62, 0.52, 1.04),
                q(sign * 0.62, -0.52, 1.04),
                0.039,
                twine,
            )
    for j in range(6):
        d = 6132 + j * 1.24
        spectator(
            art,
            k.road.pos(d, -6.22, -0.13),
            k.s[k.road.index(d)]["h"] + 2.61,
            0xFE671F,
            j,
            True,
        )
    p, h = frame(k, 6120)
    spectator(art, p(0, 5.424, -0.013), h, 0xFC711E, 0, True)
    beam(art, p(0.32, 5.16, 1.205), p(0.32, 5.16, 2.179), 0.046, dark)


def add(k, art):
    brandywell(k, art)
    cottage(k, art)
    hotel(k, art)
