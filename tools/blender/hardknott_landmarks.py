"""Roadside details on the western ascent, from Brotherilkeld to the cairn."""

import math

from hardknott_stone import beam, frame
from worldkit import Painted, lin


class Boards:
    def __init__(self, k):
        self.warnings, self.plates, self.chalk = [
            k.B[name] for name in ("paint", "whitewash", "yellow")
        ]
        for board, name in zip(
            (self.warnings, self.plates, self.chalk),
            ("PassWarning", "PassPlate", "CaravanPlate"),
        ):
            board.name = name
            board.uvs = []

    def board(self, q, width, bottom, height, rows, offset=0, warning=False):
        """Each panel uses only its own portion of the sheet. See hardknott-textures.ts."""
        w = width * 0.5
        top = bottom + height
        board = self.warnings if warning else self.plates
        board.quad(
            q(offset, w, bottom),
            q(offset, -w, bottom),
            q(offset, -w, top),
            q(offset, w, top),
        )
        if warning:
            u, v = rows
            hi, lo = 1, 0
        else:
            u, v = 0.001, 0.999
            hi, lo = 1 - (rows[0] + 1) / 1024, 1 - (rows[1] - 1) / 1024
        board.uvs.extend([(u, lo), (v, lo), (v, hi), (u, hi)])

    def last_ramp(self, f):
        # Break the writing at each road sample to follow the pitch.
        for i in range(4):
            a, b = 7854 + i, 7855 + i
            self.chalk.quad(
                f.road.pos(a, 1.35, 0.034),
                f.road.pos(a, -1.35, 0.034),
                f.road.pos(b, -1.35, 0.034),
                f.road.pos(b, 1.35, 0.034),
            )
            self.chalk.uvs.extend(
                [(0, i / 4), (1, i / 4), (1, (i + 1) / 4), (0, (i + 1) / 4)]
            )


def pass_foot(f, boards):
    art = f.art
    grey = lin(0x969D9D)
    q, h = f.local(100, 4.6, -0.105)
    for v in (-0.33, 0.33):
        art.box(q(0.065, v, -0.2), (0.079, 0.079, 3.78), h, grey)
    boards.board(q, 1.16, 1.83, 1.16, (0, 0.5), -0.032, warning=True)
    boards.board(q, 0.92, 2.95, 0.92, (0.5, 1), -0.032, warning=True)
    for rows, z in [((0, 200), 1.22), ((204, 404), 0.64)]:
        art.box(q(0.009, 0, z), (0.026, 1.52, 0.56), h, grey)
        boards.board(q, 1.52, z, 0.56, rows, -0.014)
    notice, h = f.local(99, 6.43, -0.23)
    for v in (-0.52, 0.52):
        art.box(notice(0.06, v, -1.1), (0.09, 0.09, 3.02), h, grey)
    art.box(notice(0.01, 0, 0.9), (0.05, 1.92, 0.97), h, grey)
    boards.board(notice, 1.92, 0.9, 0.97, (408, 696), -0.032)
    # White fingerpost with a black foot and finial.
    finger, h = f.local(110, 4.27)
    art.tube(finger(0, 0, -0.1), 0.074, 0.068, 2.85, lin(0x333634), lin(0xFAF5E9), 8)
    art.tube(finger(0, 0, 2.74), 0.109, 0.035, 0.19, lin(0x222B2B), lin(0x3B4143), 8)
    arm = frame(finger(-0.62, -0.08), h + math.pi / 2)
    art.box(arm(0.026, 0, 2.26), (0.052, 1.22, 0.205), h + math.pi / 2, lin(0xD2D3CC))
    boards.board(arm, 1.22, 2.26, 0.205, (700, 822), -0.009)


def kiosk(f, boards):
    """K6. Narrow panes to either side of each of eight lights. Blank rear wall."""
    q, h = f.local(108, 4.45, 0.13)
    art = f.art
    red = lin(0xCE1830)
    shade = lin(0x841622)
    art.box(q(0, 0, -0.13), (1.14, 1.11, 0.21), h, lin(0xA7A397))
    art.box(q(0, 0, 0.08), (0.94, 0.94, 0.135), h, shade)
    art.box(q(0, 0, 0.21), (0.85, 0.85, 1.82), h, shade)
    for x in (-0.427, 0.427):
        for y in (-0.427, 0.427):
            art.box(q(x, y, 0.16), (0.087, 0.087, 2.03), h, red)
    for turn in (0, math.pi / 2, math.pi, math.pi * 1.5):
        angle = h + turn
        face = frame(q(0, 0), angle)

        def strip(y, z, width, height, colour, proud=0.452, face=face, angle=angle):
            art.box(face(-proud, y, z), (0.033, width, height), angle, colour)

        strip(0, 1.99, 0.937, 0.26, red)
        boards.board(face, 0.76, 2.042, 0.154, (826, 914), -0.475)
        if turn == math.pi * 1.5:
            strip(0, 0.21, 0.77, 1.78, red)
            continue
        for i in range(8):
            z = 0.25 + i * 0.216
            for y, w in ((-0.304, 0.118), (0, 0.422), (0.304, 0.118)):
                strip(
                    y,
                    z,
                    w,
                    0.191,
                    lin(0x334348 if i < 3 else 0x56747E if i < 6 else 0x96AEAD),
                    0.434,
                )
            strip(0, z - 0.024, 0.767, 0.026, red)
        for y in (-0.373, -0.229, 0.229, 0.373):
            strip(y, 0.23, 0.031, 1.76, red)
        if turn == math.pi / 2:
            strip(-0.36, 0.85, 0.035, 0.26, lin(0xD9C484), 0.486)
    for z, w, d, c in (
        (2.23, 1.01, 0.049, shade),
        (2.278, 1, 0.057, red),
        (2.335, 0.947, 0.053, red),
        (2.388, 0.816, 0.042, red),
        (2.43, 0.602, 0.03, red),
        (2.46, 0.36, 0.017, red),
    ):
        art.box(q(0, 0, z), (w, w, d), h, c)


def crossings(f):
    art = f.art
    # Shallow arch, rounded parapets and wet stones in the beck.
    for side in (-1, 1):
        for i in range(14):
            d = 121.5 + i
            p, h = f.local(d, side * 4.05)
            lift = 0.115 * math.sin(math.pi * (i + 0.5) / 14)
            art.box(p(0, 0, -2.06), (1.03, 0.63, 2.71 + lift), h, lin(0x64645B))
            for j in range(3):
                f.stone(p(0, 0, 0.018 + 0.22 * j + lift), h, 1.1, 0.71, 0.26)
            for u in (-0.25, 0.25):
                f.stone(p(u, 0, 0.662 + lift), h, 0.56, 0.75, 0.23, 0xA2A091)
        centre, h = f.local(128, side * 4.05)
        for i in range(13):
            angle = math.pi * (0.5 + i) / 13
            f.stone(
                centre(
                    4.5 * math.cos(angle), side * 0.27, -2.1 + 2.1 * math.sin(angle)
                ),
                h,
                1.28,
                0.46,
                0.48,
            )
    # Cattle grid. Seat the bars level with the tarmac. The dark
    # recess between them and the long side rails frame the openings.
    for i in range(17):
        bar, h = f.local(192.8 + i * 0.15, 0)
        # f.local starts 26 mm below the profile, on the verge.
        # Clear the pavement at +14 mm, even after GLB quantization.
        art.box(bar(0, 0, 0.027), (0.072, 4.12, 0.026), h, lin(0xADAFAB))
    for side in (-1, 1):
        edge, h = f.local(194, side * 2.13)
        art.box(edge(0, 0, 0.015), (2.56, 0.14, 0.035), h, lin(0x705A48))
        p, h = f.local(194, 4.2 * side)
        art.box(p(0, 0, -0.24), (0.66, 0.66, 1.35), h, lin(0x646358))
        for i in range(4):
            f.stone(p(0, 0, i * 0.258), h, 0.82, 0.83, 0.309)
        f.stone(p(0, 0, 1.06), h, 0.91, 0.9, 0.19, 0x9D996F)
        art.box(p(-0.419, 0, 0.74), (0.028, 0.105, 0.21), h, lin(0xE8EAE4))
        art.box(p(-0.439, 0, 0.84), (0.017, 0.088, 0.094), h, lin(0xBB272B))
    gate, h = f.local(194, 6.23)
    for side in (-1, 1):
        art.box(gate(0, 1.52 * side, -0.55), (0.18, 0.21, 1.81), h, lin(0x554C3B))
        beam(
            art,
            gate(-0.07, 1.47 * side, 0.15),
            gate(-0.07, -1.47 * side, 1.05),
            0.064,
            0x776646,
            sides=4,
        )
    for i in range(5):
        art.box(gate(0, 0, 0.13 + i * 0.234), (0.073, 3.15, 0.09), h, lin(0x948459))


def fort(f, k, boards):
    """The surviving courses of Mediobogdum. Open turf where the barracks stood."""
    gateway = Painted(k, "accent")
    gateway.b.name = "FortGate"
    origin, h = f.local(3298, 9)

    def ground(u, v):
        x, y, _ = origin(u, v)
        return (x, y, f.height(x, y))

    def run(u, v, du, dv, high=0.69):
        n = max(1, round(math.hypot(du, dv) / 4))
        for j in range(n):
            f.wall(
                ground(u + du * j / n, v + dv * j / n),
                ground(u + du * (j + 1) / n, v + dv * (j + 1) / n),
                high,
                1.34,
                False,
            )

    # The near wall has a central spina, paired passages and short
    # flanking walls. Put the landmark origin in the gateway itself.
    for u in (-4, 0, 4):
        x, y, z = ground(u, 0)
        # Preserve both passages. Overlap alternate joints in the facing
        # stones and turn two longer blocks across the head of each pier.
        pier = frame((x, y, z), h)
        width = 1.58 if u else 1.14
        gateway.box((x, y, z - 0.39), (width - 0.21, 2.08, 1.67), h, lin(0x626052))
        for j in range(6):
            across = (2 if j % 2 else 3) if u else (1 if j % 2 else 2)
            depth = 3 if j % 2 else 2
            w = width / across
            gap = 2.26 / depth
            for m in range(across):
                for n in range(depth):
                    dx = (m + 0.5) * w - width / 2
                    dy = (n + 0.5) * gap - 1.13
                    moss = 0x7B804A if j == 5 and (n + 2 * m + u) % 5 == 1 else None
                    f.stone(
                        pier(dx, dy, -0.18 + j * 0.29),
                        h + 0.047 * math.sin(j * 2.4 + m + n),
                        w * 1.17,
                        gap * 1.16,
                        0.42,
                        moss,
                        batch=gateway,
                    )
        if u:
            run(u, 0, 0, 4.5, 1.32)
            run(u, 4.5, math.copysign(3.3, u), 0, 1.07)
            run(1.8 * u, 1, 0, 3.5, 0.92)
    for s in [-1, 1]:
        run(4.65 * s, 0, 15.35 * s, 0, 1.51)
        run(2 * s, 48, 18 * s, 0, 1.15)
        run(25 * s, 5, 0, 16, 1.27)
        run(25 * s, 27, 0, 16, 1.16)
        for end in [-1, 1]:
            for i in range(5):
                a = i * math.pi / 10
                b = (i + 1) * math.pi / 10
                run(
                    s * (20 + 5 * math.cos(a)),
                    24 + end * (19 + 5 * math.sin(a)),
                    5 * s * (math.cos(b) - math.cos(a)),
                    5 * end * (math.sin(b) - math.sin(a)),
                    1.19,
                )
            run(17 * s, 24 + end * 16, 5 * s, 0)
            run(17 * s, 24 + end * 16, 0, 5 * end)

    def foundations(u, v, width, depth):
        run(u, v, 0, depth)
        run(u, v + depth, width, 0)
        run(u + width, v + depth, 0, -depth)
        run(u, v, width * 0.39, 0)
        run(u + width, v, -width * 0.39, 0)

    foundations(-6, 18, 12, 15)
    run(-6, 28, 12, 0, 0.87)
    for x in (-3, 0, 3):
        run(x, 28, 0, 5, 0.71)
    for v in (9, 20):
        foundations(9, v, 10, 7)
        for side in (v, v + 7):
            for x in (10, 12.6, 15.2, 17.8):
                run(x, side, 0, -1.15 if side == v else 1.15, 0.8)
    foundations(-20, 12, 11, 18)
    run(-20, 17, 11, 0)
    run(-20, 25, 11, 0)
    # The round hot room is part of the separate bath house.
    for i in range(14):
        a = math.tau * i / 14
        f.wall(
            ground(-36 + 3 * math.cos(a), 6 + 3 * math.sin(a)),
            ground(
                -36 + 3 * math.cos(a + math.tau / 14),
                6 + 3 * math.sin(a + math.tau / 14),
            ),
            0.92,
            1.15,
            False,
        )
    foundations(-39, 9, 6, 12)
    run(-39, 13, 6, 0)
    run(-39, 17, 6, 0)
    q, angle = f.local(3287, 4.95, 0.66)
    for v in (-0.55, 0.55):
        f.art.box(q(0, v, -0.31), (0.082, 0.082, 1.76), angle, lin(0x50534D))
    f.art.box(q(0, 0, 0.84), (0.09, 1.72, 0.92), angle, lin(0x394447))
    boards.board(q, 1.66, 1.45, 0.24, (918, 1024), -0.062)
    # An etched plan in pale grey below the header. Leave a break at the entrance.
    f.art.box(q(-0.058, 0, 0.91), (0.021, 1.58, 0.49), angle, lin(0xCBD0C8))
    # Two long granaries and the square headquarters on the diagram.
    for v, z, w, b in [
        (-0.201, 0.936, 0.066, 0.252),
        (-0.104, 0.936, 0.065, 0.252),
        (0.045, 0.913, 0.134, 0.121),
        (0.19, 1.016, 0.083, 0.12),
        (0.181, 0.875, 0.096, 0.086),
    ]:
        f.art.box(q(-0.074, v, z), (0.015, w, b), angle, lin(0x566064))
    for side in (-1, 1):
        f.art.box(
            q(-0.077, 0.332 * side, 0.943), (0.016, 0.028, 0.41), angle, lin(0x646B65)
        )
        f.art.box(
            q(-0.077, 0, 1.145 + 0.194 * side),
            (0.016, 0.64, 0.023),
            angle,
            lin(0x646B65),
        )
        for j in range(5):
            f.art.box(
                q(-0.077, 0.563 * side, 0.975 + 0.078 * j),
                (0.016, 0.27, 0.018),
                angle,
                lin(0x7A7969),
            )


def cairn(f):
    """A loose pile of irregular flat stones with a small balanced cap."""
    q, h = f.local(7890, 4.5)
    for i in range(5):
        count = 13 - 2 * i
        radius = 0.94 - 0.162 * i
        for j in range(count):
            a = math.tau * j / count + i
            u, v = radius * math.cos(a), radius * 0.69 * math.sin(a)
            f.stone(
                q(1.23 * u, v, -0.12 + 0.225 * i - 0.11 * u),
                h + a + 1.52,
                0.67 - 0.038 * i,
                0.55 - 0.036 * i,
                0.36,
            )
        f.stone(q(0, 0, -0.09 + 0.21 * i), h, 0.94, 0.68, 0.36)
    for i in range(3):
        f.stone(
            q(0.04 * i, 0, 1.038 + 0.128 * i),
            h,
            0.6 - 0.16 * i,
            0.35 - 0.096 * i,
            0.182,
            0xC1BEB2,
        )


def photographer(f):
    """One remote camera on the rock at the elbow. The photographer stands higher up."""
    art = f.art
    q, h = f.local(7426, 5.09, 0.16)
    f.stone(q(0, 0, -0.35), h, 2.17, 1.48, 1.12, 0x717164, lean=0.18)
    for i in range(3):
        a = math.tau * i / 3
        beam(
            art,
            q(0.46 * math.cos(a), 0.46 * math.sin(a), 0.49),
            q(0, 0, 1.49),
            0.026,
            0x252829,
        )

    def camera(at):
        art.box(at(0, 0, 0), (0.14, 0.265, 0.176), h, lin(0x1E2427))
        beam(art, at(-0.05, 0, 0.1), at(-0.28, 0, 0.1), 0.054, 0x36383A, 0.082, 9)
        beam(art, at(-0.279, 0, 0.1), at(-0.29, 0, 0.1), 0.061, 0x466679, sides=9)

    camera(frame(q(0, 0, 1.48), h - 0.85))
    q, h = f.local(7464, 4.92, 0.41)
    for side in [-1, 1]:
        boot = q(0.17 * side, 0.26 * side, -0.013)
        knee = q(-0.08 + 0.14 * side, 0.19 * side, 0.45)
        art.box(boot, (0.31, 0.14, 0.13), h, lin(0x312E2B))
        beam(art, boot, knee, 0.072, 0x303F4C, 0.106, 7)
        beam(art, knee, q(0.04, 0.104 * side, 0.88), 0.107, 0x293745, 0.12, 7)
    beam(art, q(0.04, 0, 0.77), q(-0.057, 0, 1.39), 0.237, 0xD3652E, 0.245, 9)
    for side in [-1, 1]:
        elbow = q(-0.236, 0.278 * side, 1.078)
        beam(art, q(-0.05, 0.18 * side, 1.31), elbow, 0.101, 0xD16630, 0.079, 8)
        beam(art, elbow, q(-0.39, 0.116 * side, 1.503), 0.079, 0xDC7132, 0.06, 8)
    art.tube(q(-0.13, 0, 1.36), 0.09, 0.124, 0.268, lin(0xB57C50), lin(0xCB9E7F), 9)
    art.tube(
        q(-0.106, 0, 1.57),
        0.145,
        0.116,
        0.14,
        lin(0x27363D),
        lin(0x414950),
        9,
        lin(0x596570),
    )
    camera(frame(q(-0.381, 0, 1.424), h))


def landmarks(k, f):
    boards = Boards(k)
    pass_foot(f, boards)
    kiosk(f, boards)
    crossings(f)
    fort(f, k, boards)
    photographer(f)
    boards.last_ramp(f)
    cairn(f)
