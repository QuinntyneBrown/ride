"""The diagonal Bungalow crossing, its approach, two platforms and footbridge."""

import math

from isleofman_kit import axes, beam, frame, pane, spectator
from worldkit import lin


def crossing(k, art):
    p, h = frame(k, 3592)
    ballast, sleeper, rail, slot, pole, wire = map(
        lin, (0x787469, 0x594939, 0xADAFA8, 0x302E29, 0x24493E, 0x383B38)
    )
    factor = math.hypot(1, 0.47)

    # v is the lateral distance from the centre of the A18. Project gauge
    # normal to the tracks. The sleepers inherit the grade through the road.
    def track(g, v, z=0):
        u = v * 0.47 + g * factor
        return p(u, v, 0.024 * u + z)

    for start in range(-86, 113, 2):
        end = start + 2
        outer = start >= 4 or end <= -4
        if outer:
            a, b, c, d = [
                track(g, v, -0.115)
                for g, v in [(-1.46, start), (-1.46, end), (5.06, end), (5.06, start)]
            ]
            art.face((d, c, b, a), (ballast,) * 4)
            for near, far in [(a, b), (c, d)]:
                direction = -1 if near == a else 1

                def foot(at, sign):
                    x, y, z = at
                    x += sign * 1.22 * math.cos(h)
                    y += sign * 1.22 * math.sin(h)
                    return (x, y, min(z - 0.43, k.height_at(x, y) - 0.18))

                art.face(
                    (near, far, foot(far, direction), foot(near, direction)),
                    (ballast,) * 4,
                )
        for line in (0, 3.6):
            for off in (-0.5335, 0.5335):
                g = line + off
                if not outer:
                    beam(
                        art, track(g, start, -0.046), track(g, end, -0.046), 0.178, slot
                    )
                beam(art, track(g, start, 0.018), track(g, end, 0.018), 0.089, rail)
            if outer:
                if abs(start) > 6:
                    beam(
                        art,
                        track(line, start, 0.059),
                        track(line, end, 0.059),
                        0.10,
                        pole,
                    )
                for j in range(3):
                    v = start + (j + 0.5) * 2 / 3
                    beam(
                        art,
                        track(line - 0.94, v + 0.395, -0.077),
                        track(line + 0.94, v - 0.395, -0.077),
                        0.137,
                        sleeper,
                    )

    # A single pair of copper feeds is carried by each cantilever. Keep a
    # clear span across the road and beside the platform.
    for v in range(-85, 105, 19):
        root = track(5.61, v, -1.6)
        art.tube(root, 0.165, 0.096, 7.94, pole, pole, 9, pole)
        beam(art, track(5.61, v, 5.83), track(-0.51, v, 5.83), 0.098, pole)
        beam(art, track(5.61, v, 5.02), track(4.39, v, 5.83), 0.081, pole)
        beam(art, track(5.61, v, 6.29), track(0.21, v, 5.86), 0.043, wire)
        for g in (0, 3.6):
            art.tube(track(g, v, 5.44), 0.078, 0.099, 0.39, wire, wire, 8)
            if v < 86:
                beam(art, track(g, v, 5.45), track(g, v + 19, 5.45), 0.057, wire)
    # White boarded level-crossing gates stand open to the cyclists.
    white, red, black = map(lin, (0xEBE9DA, 0xC52E1C, 0x242A2D))
    for sign in (-1, 1):
        v = sign * 4.49

        def gate(g, z, v=v):
            return track(g, v, z)

        for g in [-2.2, 1.8, 5.8]:
            art.box(gate(g, -0.59), (0.18, 0.18, 1.89), h, white)
        for z in [0.37, 1.14]:
            beam(art, gate(-2.2, z), gate(5.8, z), 0.099, white)
        for j in range(6):
            beam(
                art,
                gate(-2.2 + j * 4 / 3, 0.37),
                gate(-2.2 + (j + 1) * 4 / 3, 1.14),
                0.066,
                white,
            )
            beam(
                art,
                gate(-2.2 + j * 4 / 3, 1.14),
                gate(-2.2 + (j + 1) * 4 / 3, 0.37),
                0.066,
                white,
            )
        mark = track(1.8, v - 0.105 * sign, 0.78)
        m = axes(mark, h)
        art.face(
            [m(0, 0, -0.46), m(0.46, 0, 0), m(0, 0, 0.46), m(-0.46, 0, 0)], (red,) * 4
        )
        for s in [-1, 1]:
            u = 2 + s * 7.7
            art.tube(p(u, sign * 4.7, -0.77), 0.09, 0.07, 3.57, black, black, 8)
            art.box(p(u, sign * 4.7, 2.02), (0.25, 0.63, 0.81), h, black)
            for off in [-0.15, 0.15]:
                art.box(
                    p(u - 0.149, sign * 4.7 + off, 2.5),
                    (0.079, 0.17, 0.17),
                    h,
                    lin(0x712D2B),
                )
    platform(k, art, p, h)
    buildings(art, p, h)


def platform(k, art, p, h):
    ash, cream, green = map(lin, (0x867F73, 0xF1E4CB, 0x23463D))
    a = h + math.atan2(1, 0.47)
    for start, stop, edge in [(6, 32, -2.17), (-33, -6, 5.68)]:
        for v in range(start, stop):
            u = 0.47 * v + edge * math.hypot(1, 0.47)
            art.box(p(u, v, -0.68 + 0.024 * u), (1.23, 1.63, 0.93), a, ash)
            art.box(p(u, v, 0.225 + 0.024 * u), (1.23, 1.67, 0.071), a, cream)
            if v % 3 == 0:
                art.box(p(u, v, 0.27 + 0.024 * u), (1.23, 0.067, 0.046), a, ash)
        for v in range(start + 3, stop - 2, 4):
            u = 0.47 * v + edge * math.hypot(1, 0.47) + (-0.44 if v > 0 else 0.44)
            spectator(
                art,
                p(u, v, 0.296 + 0.024 * u),
                a if v < 0 else a + math.pi,
                k.rng.choice([0x415A6C, 0xA3483A, 0xA57F45, 0x43817A]),
                v % 5,
            )
    for v in [14.97, 18.67]:
        art.tube(p(22.71, v, -0.49), 0.067, 0.067, 3.01, green, green, 7)


def buildings(art, p, h):
    stone, roof, wood, trim = map(lin, (0x928876, 0x3E484D, 0x544736, 0xDFDEBC))
    # Stone shelter on the far side of the tracks.
    art.box(p(28, 17, -1.58), (8.2, 9.7, 4.83), h, stone)
    art.roof(p(28, 17, 3.24), 9.83, 8.45, 2.53, h + math.pi / 2, roof)
    for u in [25.5, 30.5]:
        pane(art, p, h, u, 12.14, 1.12, 1.31, 1.35, -1)
    art.box(p(28, 12.07, 0.32), (1.21, 0.23, 2.4), h, wood)
    art.box(p(28, 11.65, 2.72), (3.5, 1.07, 0.18), h, roof)
    for u in [26.4, 29.6]:
        art.box(p(u, 11.23, 0.17), (0.107, 0.107, 2.61), h, trim)
    art.box(p(30, 18, 4.36), (0.74, 0.8, 2.1), h, stone)
    # Victory Café, a converted bunker. Leave the sightline to the track open.
    # Both running lines and the outer platform pass in front of the bunker.
    p = axes(p(13.33, 0), h)
    smoke, dark, glass = map(lin, (0x606763, 0x34403B, 0x658593))
    art.box(p(0.32, -17.6, -1.6), (20, 8.1, 5.54), h, smoke)
    art.box(p(0.32, -17.6, 3.86), (21, 8.66, 0.36), h, dark)
    art.box(p(1.1, -18.5, 4.21), (7.7, 4.85, 1.4), h, smoke)
    art.box(p(1.1, -18.5, 5.57), (7.95, 5.0, 0.15), h, roof)
    for i in range(-4, 5):
        art.box(p(i * 2.11, -13.47, 0.77), (1.89, 0.18, 2.25), h, dark)
        art.box(p(i * 2.11, -13.34, 0.89), (1.72, 0.087, 1.99), h, glass)
        art.box(p(i * 2.11, -13.28, 2.32), (1.72, 0.087, 0.18), h, trim)
    art.box(p(-9.89, -17.6, 1.73), (0.32, 7.03, 1.31), h, dark)
    art.box(p(-10.05, -17.6, 3.03), (0.57, 7.36, 0.11), h, trim)
    for u in [-9.84, -3.19, 3.19, 9.92]:
        art.box(p(u, -13.22, -0.18), (0.17, 0.31, 4.08), h, roof)
    for i in [-1, 1]:
        art.box(p(-9.86, -17.6 + 1.88 * i, 0.34), (0.44, 3.03, 1.24), h, glass)


def footbridge(k, art):
    p, h = frame(k, 3920)
    steel, dark, pad, slate = map(lin, (0xB3BFBB, 0x283137, 0x286BA4, 0x464E4D))
    for v in [-6.48, 6.48]:
        for u in [-1.04, 1.04]:
            beam(art, p(u, v, -1.28), p(u, v, 5.69), 0.245, steel)
            art.box(p(u, v, -0.54), (0.68, 0.68, 1.94), h, pad)
            beam(art, p(u, v, 4.16), p(u, v * 0.74, 5.47), 0.153, slate)
            beam(art, p(u, v, 1.1), p(-u, v, 5.28), 0.115, slate)
    art.box(p(0, 0, 5.36), (2.55, 15, 0.31), h, steel)
    for u in [-1.22, 1.22]:
        art.box(p(u, 0, 5.6), (0.14, 14.72, 1.45), h, dark)
        beam(art, p(u, -7.51, 7.14), p(u, 7.51, 7.14), 0.075, steel)
    for j in range(-7, 8):
        beam(art, p(-1.27, j, 5.32), p(1.27, j, 5.32), 0.102, slate)
    for side in [-1, 1]:
        for run in range(2):
            start = 7.46 + run * 6.61
            base = 5.65 - run * 2.8
            for j in range(16):
                v = (start + j * 0.315) * side
                top = base - j * 0.175
                art.box(p(0, v, top - 0.12), (2.12, 0.344, 0.125), h, steel)
                for u in [-1.04, 1.04]:
                    beam(art, p(u, v, top - 0.19), p(u, v, top + 1.06), 0.049, steel)
            for u in [-1.04, 1.04]:
                for up in [-0.22, 0.57, 1.045]:
                    beam(
                        art,
                        p(u, start * side, base + up),
                        p(u, (start + 5.04) * side, base + up - 2.8),
                        0.154 if up < 0 else 0.074,
                        steel,
                    )
                if run == 0:
                    beam(
                        art,
                        p(u, (start + 5.04) * side, -1),
                        p(u, (start + 5.04) * side, base - 2.81),
                        0.18,
                        slate,
                    )
                    beam(
                        art,
                        p(u, (start + 5.04) * side, base - 1.76),
                        p(u, (start + 6.61) * side, base - 1.76),
                        0.082,
                        steel,
                    )
            art.box(
                p(0, (start + 5.72) * side, base - 3.03), (2.23, 1.85, 0.24), h, steel
            )
        spectator(art, p(0.15, side * 13.33, 2.86), h - math.pi / 2, 0x484E56, 1)
        for j in range(4):
            spectator(
                art, p(0.1, side * (3.3 + j * 0.78), 5.68), h - math.pi / 2, 0x303E50, j
            )
