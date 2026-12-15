"""Local road axes and the structures made from them."""

import math

from mathutils import Vector
from worldkit import lin


def axes(base, angle):
    x, y, z = base
    co, si = math.cos(angle), math.sin(angle)

    def point(u, v, w=0):
        return x + u * co - v * si, y + u * si + v * co, z + w

    return point


def frame(k, d):
    h = k.s[k.road.index(d)]["h"]
    return axes(k.road.pos(d), h), h


def beam(art, a, b, r, colour):
    a, b = Vector(a), Vector(b)
    axis = (b - a).normalized()
    side = axis.cross(Vector((0, 0, 1)))
    if side.length < 0.001:
        side = Vector((1, 0, 0))
    side.normalize()
    up = axis.cross(side)
    corners = [
        (side * i + up * j) * r * 0.5 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))
    ]
    for i, v in enumerate(corners):
        w = corners[(i + 1) % 4]
        art.face((a + w, b + w, b + v, a + v), (colour,) * 4)


def pane(art, point, h, u, v, z, w, height, side=1):
    trim, glass, sky = map(lin, (0xE7E0CA, 0x203945, 0x557080))

    def panel(x, y, t, breadth, thick, high, tint):
        art.box(point(x, v + side * y, t), (breadth, thick, high), h, tint)

    panel(u, 0.018, z, w + 0.14, 0.094, height + 0.14, trim)
    panel(u, 0.089, z + 0.07, w, 0.055, height, glass)
    panel(u, 0.122, z + 0.56 * height, w - 0.03, 0.025, 0.46 * height, sky)
    panel(u, 0.147, z + 0.068, 0.063, 0.055, height, trim)
    panel(u, 0.147, z + 0.54 * height, w, 0.055, 0.065, trim)
    panel(u, 0.069, z - 0.05, w + 0.31, 0.28, 0.094, lin(0x484C4C))


def spectator(art, base, h, tone, variant=0, marshal=False):
    """Faces local -Y. Raised left hand of the marshal holds the staff."""
    p = axes(base, h)
    dark, shoe, top, white = map(lin, (0x313743, 0x2A2D2F, tone, 0xEEE9D6))
    skin = lin((0xD6A181, 0xB97A5B, 0x87513D, 0xE8B997, 0x814B39)[variant % 5])
    cap = lin((0x304566, 0x5B4542, 0xD0C59B, 0x2D3336, 0x983731)[variant % 5])
    for side in [-1, 1]:
        x = 0.104 * side
        step = 0.085 * side if variant % 2 else 0
        art.box(p(1.2 * x, -0.052 + step, 0), (0.157, 0.273, 0.11), h, shoe)
        beam(art, p(1.2 * x, step, 0.07), p(x, 0, 0.88), 0.141, dark)
    art.tube(p(0, 0, 0.78), 0.209, 0.245, 0.6, top, top, 7, top)
    if marshal:
        for z in [0.91, 1.03]:
            art.tube(p(0, 0, z), 0.234, 0.242, 0.051, white, white, 7)
        for side in [-1, 1]:
            beam(
                art,
                p(side * 0.105, -0.218, 1.09),
                p(side * 0.13, -0.19, 1.38),
                0.05,
                white,
            )
    art.tube(p(0, 0, 1.36), 0.073, 0.11, 0.117, skin, skin, 6)
    art.tube(p(0, -0.016, 1.425), 0.1, 0.139, 0.217, skin, skin, 8, skin)
    art.tube(p(0, -0.01, 1.606), 0.152, 0.099, 0.105, cap, cap, 8, cap)
    art.box(p(0, -0.135, 1.608), (0.23, 0.17, 0.046), h, cap)
    if variant % 4 == 0:
        art.box(p(0, -0.151, 1.53), (0.235, 0.045, 0.067), h, shoe)
    for side in (-1, 1):
        reach = side * 0.285
        elbow = p(reach, -0.105, 1.115)
        hand = p(side * 0.224, -0.22, 0.88)
        if marshal and side == 1:
            elbow = p(0.30, -0.165, 1.39)
            hand = p(0.32, -0.264, 1.61)
        elif variant % 4 == 1:
            elbow = p(reach, -0.21, 1.22)
            hand = p(side * 0.12, -0.326, 1.49)
        elif variant % 4 == 2 and side == 1:
            elbow = p(reach, -0.038, 1.47)
            hand = p(0.35, -0.13, 1.76)
        beam(art, p(side * 0.178, 0, 1.30), elbow, 0.112, top)
        beam(art, elbow, hand, 0.101, top)
        art.tube(hand, 0.062, 0.048, 0.084, skin, skin, 6, skin)
    if variant % 4 == 1 and not marshal:
        art.box(p(0, -0.285, 1.465), (0.206, 0.15, 0.13), h, shoe)
        beam(art, p(0, -0.296, 1.52), p(0, -0.526, 1.52), 0.093, dark)


def fence(art, points, h, timber, wire, spacing=1.05):
    previous = None
    for x, y, z in points:
        art.box((x, y, z - 0.27), (0.095, 0.11, spacing + 0.33), h, timber)
        if previous:
            a, b, c = previous
            for offset in (0.37, spacing - 0.05):
                beam(art, (a, b, c + offset), (x, y, z + offset), 0.027, wire)
        previous = x, y, z
