"""Stocky ponies and short-tailed sheep. Local coordinates point forward, left, up."""

import math
import random

from iceland import at, bearing, soil


def grazer(batch, d, off, facing, phase, coat, mane, sheep=False):
    # The pitch hinge lies at the front of the shoulders. Keep each set of
    # moving points rigid and all four hooves planted in the same mesh.
    scale = 0.55 if sheep else 1
    yaw = facing * math.pi / 4
    cs, sn = math.cos(yaw), math.sin(yaw)
    x, y, z = at(d, off, soil(d, off))

    def face(points, tone, light=1, moving=False):
        xyz = []
        for f, w, h in points:
            f *= scale
            w *= scale
            h *= scale
            xyz.append((x + f * cs - w * sn, y + f * sn + w * cs, z + h))
            # U: bearing and reach. V: timing and height above the pivot.
            # glTF inverts V on export. Resting vertices encode zero offset.
            if moving:
                u = facing + 0.5 + (f - 0.49 * scale) / 4
                v = phase + 0.5 + (h - 1.32 * scale) / 4
            else:
                u = v = 0.5
            batch.mesh.uvs.append((u / 8, 1 - v / 4))
        batch.face(xyz, tone, light)

    def loft(stations, tone, moving=False, upright=False, n=7):
        previous = None
        for f, w, h, a, b in stations:
            ring = []
            for i in range(n):
                t = math.tau * i / n
                u = a * math.cos(t)
                v = b * math.sin(t)
                ring.append((f + u, w + v, h) if upright else (f, w + u, h + v))
            if previous:
                for j in range(n):
                    k = (j + 1) % n
                    shade = 0.84 + 0.16 * math.sin(math.tau * (j + 0.5) / n)
                    face(
                        (previous[j], previous[k], ring[k], ring[j]),
                        tone,
                        shade,
                        moving,
                    )
            else:
                face(ring[::-1], tone, 0.82, moving)
            previous = ring
        face(ring, tone, 1, moving)

    # A small muted patch grounds the body in the pasture at low sun.
    footprint = []
    for j in range(9):
        t = j * math.tau / 9
        f = 0.95 * math.cos(t) - 0.12
        w = 0.35 * math.sin(t)
        turn = yaw - bearing(d)
        base = soil(
            d + scale * (f * math.cos(turn) - w * math.sin(turn)),
            off + scale * (f * math.sin(turn) + w * math.cos(turn)),
        )
        footprint.append((f, w, (base - z + 0.016) / scale))
    face(footprint, 0x515936, 0.94)

    wool = 0.09 if sheep else 0
    loft(
        [
            (-0.97, 0, 1.1, 0.09, 0.15),
            (-0.77, 0, 1.1, 0.32 + wool, 0.36 + wool),
            (-0.32, 0, 1.05, 0.365 + wool, 0.42 + wool),
            (0.18, 0, 1.05, 0.385 + wool, 0.415 + wool),
            (0.55, 0, 1.1, 0.315 + wool, 0.36 + wool),
            (0.74, 0, 1.14, 0.17, 0.205),
        ],
        coat,
        n=10,
    )
    dark = 0x31292A
    for side in (-1, 1):
        for fore in (-1, 1):
            shoulder = 0.46 if fore > 0 else -0.67
            u = shoulder + (0.06 * side if fore > 0 else -0.09 * side)
            w = side * 0.208
            # Match the height at the contact point, including the road's grade.
            turn = yaw - bearing(d)
            sole = (
                soil(
                    d + scale * (u * math.cos(turn) - w * math.sin(turn)),
                    off + scale * (u * math.sin(turn) + w * math.cos(turn)),
                )
                - z
            ) / scale - 0.025
            joint = u - 0.07 if fore < 0 else u + 0.03
            loft(
                [
                    (u + 0.035, w, sole, 0.106, 0.078),
                    (u, w, 0.12, 0.08, 0.068),
                    (joint, w, 0.48, 0.073, 0.068),
                    (shoulder, w, 0.84, 0.15, 0.105),
                    (shoulder, w, 1.09, 0.2, 0.112),
                ],
                mane if sheep else coat,
                upright=True,
                n=5,
            )
            loft(
                [
                    (u + 0.042, w, sole, 0.116, 0.082),
                    (u + 0.01, w, sole + 0.11, 0.096, 0.073),
                ],
                dark,
                upright=True,
                n=5,
            )
    if sheep:
        loft([(-0.84, 0, 1.18, 0.09, 0.13), (-1.06, 0, 1.04, 0.08, 0.11)], coat)
    else:
        loft(
            [
                (-1.16, 0.065, 0.23, 0.063, 0.088),
                (-1.14, 0.027, 0.48, 0.108, 0.104),
                (-1.03, 0, 1.04, 0.119, 0.09),
                (-0.83, 0, 1.34, 0.10, 0.08),
            ],
            mane,
            upright=True,
        )
    face_tone = mane if sheep else coat
    loft(
        [
            (0.29, 0, 1.24, 0.245, 0.215),
            (0.61, 0, 1.36, 0.275, 0.306),
            (1.05, 0, 1.62, 0.192, 0.238),
            (1.22, 0, 1.64, 0.13, 0.159),
        ],
        coat,
        True,
    )
    loft(
        [
            (1, 0, 1.5, 0.123, 0.16),
            (1.23, 0, 1.46, 0.201, 0.226),
            (1.42, 0, 1.29, 0.159, 0.177),
            (1.59, 0, 0.965, 0.124, 0.104),
        ],
        face_tone,
        True,
    )
    loft(
        [
            (1.52, 0, 1.09, 0.16, 0.13),
            (1.686, 0, 0.89, 0.135, 0.119),
            (1.755, 0, 0.88, 0.075, 0.074),
        ],
        dark,
        True,
    )
    for side in (-1, 1):
        ear = side * (0.29 if sheep else 0.125)
        loft(
            [
                (1.155, 0.107 * side, 1.68, 0.085, 0.058),
                (1.13, ear, 1.74 if sheep else 1.91, 0.019, 0.012),
            ],
            face_tone,
            True,
            True,
            5,
        )
        loft(
            [
                (1.275, side * 0.19, 1.499, 0.033, 0.034),
                (1.35, side * 0.183, 1.477, 0.028, 0.032),
            ],
            dark,
            True,
            n=5,
        )
    if not sheep:
        loft(
            [
                (0.32, 0, 1.4, 0.16, 0.08),
                (0.76, 0, 1.57, 0.201, 0.173),
                (1.05, 0, 1.79, 0.13, 0.118),
                (1.34, 0, 1.667, 0.155, 0.097),
            ],
            mane,
            True,
        )
        for i in range(7):
            u = 0.46 + i * 0.092
            h = 1.52 + 0.42 * (u - 0.46)
            face(
                (
                    (u, -0.13, h),
                    (u + 0.19, -0.13, h + 0.08),
                    (u + 0.04, -0.27, h - 0.25),
                ),
                mane,
                0.9,
                True,
            )
            face(
                ((u, 0.13, h), (u + 0.19, 0.13, h + 0.08), (u + 0.04, 0.27, h - 0.25)),
                mane,
                0.97,
                True,
            )


def pasture(batch):
    batch.mesh.uvs = []
    rng = random.Random(414)
    coats = [
        (0xAC5733, 0x73351E),
        (0xF1E5CA, 0xB09369),
        (0x57403C, 0x272027),
        (0xBD8452, 0xF4DDA9),
    ]
    # The near animal of each family follows the first uniform.
    for d, side, yaw in (
        (108, 1, 2),
        (610, -1, 5),
        (1883, 1, 6),
        (8351, 1, 2),
        (10037, -1, 3),
        (10295, -1, 6),
        (10981, -1, 2),
    ):
        for i, (dist, x) in enumerate(
            ((0, 9), (7, 15), (12, 8), (25, 11), (31, 19), (48, 9))
        ):
            sheep = i in (2, 3, 5)
            coat, mane = (
                rng.choice(((0xEBE1CC, 0x43393A), (0xF2EAD9, 0xC7AD8B)))
                if sheep
                else coats[(i + d) % 4]
            )
            facing = yaw if not i else rng.randrange(8)
            grazer(batch, d + dist, side * x, facing, i % 4, coat, mane, sheep)
