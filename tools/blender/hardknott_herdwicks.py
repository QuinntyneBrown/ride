"""Herdwicks on the open fell. The local crossing pose looks along +X."""

import math

from hardknott_stone import frame, shade
from worldkit import Painted, lin


def herdwick(body, head, q, coat, phase, grazing=False, walking=False):
    def patch(batch, points, colours, weights, pair):
        batch.face(points, colours)
        if batch.b.uvs is not None:
            batch.b.uvs.extend((w, pair) for w in weights)

    def form(
        batch,
        x,
        y,
        z,
        rx,
        ry,
        rz,
        tone,
        weight=0,
        pair=phase,
        *,
        sides=6,
        deep=False,
        tilt=0,
        leg=False,
    ):
        """From foot to crown. A darker belly and throat, a pale back."""
        old = None
        base = lin(tone)
        lo, prior = base, 0
        profile = (
            [(-1, 0.25), (-0.55, 0.84), (0.16, 1), (0.78, 0.71), (1, 0.23)]
            if deep
            else [(-1, 0.32), (0, 1), (1, 0.44)]
        )
        for up, r in profile:
            ring = []
            for j in range(sides):
                a = math.tau * j / sides
                edge = r * (1 + 0.031 * math.sin(j * 8 + up * 17)) if deep else r
                ring.append(
                    q(
                        x + rx * edge * math.cos(a) + tilt * up,
                        y + ry * edge * math.sin(a),
                        z + rz * up,
                    )
                )
            c = shade(base, 0.81 + 0.31 * up)
            w = weight * (0.5 - 0.5 * up) if leg else weight
            if old:
                for j in range(sides):
                    patch(
                        batch,
                        (old[j - 1], old[j], ring[j], ring[j - 1]),
                        (lo, lo, c, c),
                        (prior, prior, w, w),
                        pair,
                    )
            else:
                patch(batch, ring[::-1], (c,) * sides, (w,) * sides, pair)
            old, lo, prior = ring, c, w
        patch(batch, ring, (c,) * sides, (w,) * sides, pair)

    form(body, 0, 0, 0.614, 0.624, 0.322, 0.357, coat, sides=11, deep=True)
    form(body, -0.399, 0, 0.611, 0.274, 0.31, 0.331, coat, sides=8, deep=True)
    form(body, -0.648, 0, 0.513, 0.07, 0.095, 0.218, 0xC3C3B8, tilt=0.033)
    # A short red smit across the rump, over the ridges in the fleece.
    form(body, -0.297, 0, 0.897, 0.076, 0.227, 0.047, 0xAC3E39, sides=7)
    for sign in (-1, 1):
        form(
            body,
            0.369,
            0.144 * sign,
            0.644,
            0.211,
            0.178,
            0.298,
            coat,
            sides=7,
            deep=True,
        )
        form(
            body,
            -0.322,
            0.296 * sign,
            0.68,
            0.044,
            0.028,
            0.12,
            0xA34A45,
            tilt=0.025,
            sides=5,
        )
        for u in (-0.42, 0.386):
            v = 0.191 * sign
            pair = 0.5 if u * v > 0 else 0
            dx = 0.043 * sign if grazing else 0
            form(
                body,
                u + dx,
                v,
                0.242,
                0.071,
                0.059,
                0.196,
                0xC3C2B6,
                1 if walking else 0,
                pair,
                leg=True,
                tilt=-dx,
                sides=5,
            )
            form(
                body,
                u + dx + 0.019,
                v,
                0.041,
                0.081,
                0.056,
                0.063,
                0x373935,
                1 if walking else 0,
                pair,
                sides=5,
            )

    # The moving head shares an overlapping ruff with the shoulders.
    lift = 0.0 if grazing else 0.345
    reach = 0.029 if grazing else 0
    w = 0 if walking else 1
    form(
        head,
        0.477,
        0,
        0.52 + lift * 0.69,
        0.21,
        0.226,
        0.292,
        coat,
        w * 0.33,
        tilt=-0.08 if grazing else 0.092,
        deep=True,
    )
    form(
        head,
        0.688 + reach,
        0,
        0.388 + lift,
        0.214,
        0.17,
        0.211,
        0xF1EEE4,
        w * 0.8,
        sides=8,
        deep=True,
    )
    form(
        head,
        0.787 + reach,
        0,
        0.244 + lift,
        0.131,
        0.123,
        0.16,
        0xF8F5E6,
        w,
        tilt=-0.043,
        deep=True,
    )
    form(head, 0.865 + reach, 0, 0.166 + lift, 0.07, 0.093, 0.052, 0x353538, w)
    for side in (-1, 1):
        form(
            head,
            0.612 + reach,
            side * 0.195,
            0.48 + lift,
            0.077,
            0.128,
            0.048,
            0xC9C6B9,
            w * 0.74,
            tilt=0.008,
        )
        form(
            head,
            0.661 + reach,
            side * 0.223,
            0.477 + lift,
            0.036,
            0.082,
            0.032,
            0x806F6A,
            w * 0.74,
        )
        form(
            head,
            0.784 + reach,
            side * 0.147,
            0.413 + lift,
            0.029,
            0.022,
            0.029,
            0x221F1B,
            w * 0.8,
            sides=5,
        )


def flock(f, k):
    heads = Painted(k, "wood")
    heads.b.name = "HerdwickHead"
    heads.b.uvs = []
    crossing = Painted(k, "neon-cyan")
    crossing.b.name = "HerdwickCross"
    crossing.b.uvs = []
    herdwick(crossing, crossing, frame((0, 0, 0), 0), 0x85857F, 0, walking=True)
    for station, offset, turn, grazing in PASTURE:
        q, _ = f.local(station, offset, turn)
        coat = f.rng.choice((0x848582, 0x949791, 0xA3A5A1, 0xBCB8AC, 0x61615A))
        herdwick(f.art, heads, q, coat, f.rng.random(), grazing=grazing)


def groups():
    """The same positions drive the fleeces and the shade underfoot."""
    for d, side in (
        (515, 1),
        (1710, -1),
        (1772, -1),
        (3010, -1),
        (5231, 1),
        (5286, 1),
        (5309, -1),
        (6018, 1),
        (7503, -1),
        (9660, 1),
    ):
        for j in range(3):
            station = d + (0, 3.5, 9.2)[j]
            offset = side * (4.64 + 0.155 * j)
            if d == 5286:
                offset = -offset if j == 0 else offset
            turn = side * (0.31 if j == 1 else -0.93)
            if d == 5286 and j == 1:
                turn = -0.28
            yield station, offset, turn, j != 1


PASTURE = tuple(groups())
