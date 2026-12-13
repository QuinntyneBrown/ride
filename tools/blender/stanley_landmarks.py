"""Brockton Point Light and the Lions Gate crossing, modelled in the seawall's local frame."""
from math import cos, pi, sin, tau

from arenberg import beam
from iten_landmarks import site
from worldkit import Painted, lin


def lighthouse(k):
    stone, glass = Painted(k), Painted(k, "glow-window")
    at, yaw = site(k, 2068, -7.4)
    white, shade, trim, red, wine, iron, pane, gold = map(
        lin, (0xFFFAE8, 0xBAC6CA, 0xE1DCCA, 0xD72B26, 0x7F1D1B, 0x233543, 0x335763, 0xFFBF62)
    )

    def block(x, y, z, width, depth, height, colour):
        stone.box(at(x, y, z), (width, depth, height), yaw, colour)

    # Carry the light down to the sea floor, even though its gallery follows the road elevation.
    tide = -1 - at(0, 0)[2]
    block(0, -.3, tide - 1, 7.8, 6.0, 1.26 - tide, iron)
    rock = list(map(lin, (0x676C6B, 0x858575, 0x778082, 0x555B5B)))
    for row in range(8):
        z = -.3 - row * .58
        for side in (-1, 1):
            for j in range(6):
                block(side * 3.91, -2.84 + j, z, .18, .97, .55, rock[(row * 3 + j) % 4])
        for j in range(8):
            block(-3.43 + j * .98, -3.36, z, .95, .18, .55, rock[(row + j) % 4])
    for i in range(24):
        a = pi * i / 23
        x, y = 4.45 * cos(a), -1.3 - 2.62 * sin(a)
        radius = .75 + .35 * sin(3.7 * i)
        stone.tube(at(x, y, tide - .58), radius, .59 * radius,
                   1.55 + .7 * cos(i * 4), iron, rock[i % 4], 7, cap=rock[(i + 1) % 4])
    block(0, -.3, .21, 8.15, 6.34, .22, trim)

    # Square flared concrete shaft, recessed plinth and contrasting marine red belt.
    def course(bottom, top, lower, upper, low, high):
        square = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        for j, (x, y) in enumerate(square):
            u, v = square[(j + 1) % 4]
            stone.face((at(x * lower, y * lower, bottom), at(u * lower, v * lower, bottom),
                        at(u * upper, v * upper, top), at(x * upper, y * upper, top)),
                       (low, low, high, high))

    block(0, 0, .43, 5.04, 5.04, .3, shade)
    block(0, 0, .73, 4.78, 4.78, 1.87, white)
    course(2.6, 3.08, 2.39, 2.05, trim, white)
    course(3.08, 3.65, 2.05, 1.84, white, white)
    course(3.65, 4.62, 1.84, 1.72, white, white)
    course(4.62, 6.53, 1.72, 1.49, red, red)
    course(6.53, 8.12, 1.49, 1.3, white, shade)
    course(8.12, 8.61, 1.3, 2.05, shade, white)
    block(0, 0, 8.61, 4.36, 4.36, .24, white)
    block(0, 0, 8.85, 4.44, 4.44, .12, wine)

    for side in (-1, 1):
        # Lintels, sills and mullions project far enough to read from the chase camera.
        for face, z in ((2.39, 1.15), (1.42, 6.9)):
            block(side * face, 0, z, .22, .85, .9, trim)
            block(side * (face + .09), 0, z + .08, .08, .68, .72, pane)
            block(side * (face + .14), 0, z, .03, .05, .86, white)
            block(side * (face + .14), 0, z + .44, .03, .75, .05, white)
            block(side * (face + .08), 0, z, .39, 1.02, .105, white)
        for j in range(-4, 5):
            block(side * 2.08, j * .52, 8.96, .055, .055, 1.04, red)
            if abs(j) < 4:
                block(j * .52, side * 2.08, 8.96, .055, .055, 1.04, red)
        for z in (9.34, 9.7, 9.99):
            block(side * 2.08, 0, z, .075, 4.23, .067, red)
            block(0, side * 2.08, z, 4.23, .075, .067, red)
        block(0, side * 2.41, .73, 1.35, .12, 1.85, wine)
        block(0, side * 2.49, 1.86, .91, .047, .52, pane)

    # A warm glazed drum, narrow glazing bars, oversailing red cap and finial.
    def ring(z, lo, hi, height, colour, paint=stone):
        paint.tube(at(0, 0, z), lo, hi, height, colour, colour, 16, cap=colour)

    ring(8.97, 1.34, 1.25, .45, red)
    ring(9.42, 1.33, 1.33, .16, iron)
    ring(9.58, 1.15, 1.15, 1.48, gold, glass)
    ring(10.23, 1.18, 1.18, .055, iron)
    ring(11.06, 1.43, 1.43, .15, wine)
    ring(11.21, 1.49, .38, .83, red)
    ring(12.04, .38, .18, .21, wine)
    ring(12.25, .066, .04, .66, iron)
    for j in range(12):
        x, y = cos(j * tau / 12), sin(j * tau / 12)
        block(1.15 * x, 1.15 * y, 9.57, .088, .088, 1.5, iron)
        beam(stone, at(1.48*x, 1.48*y, 11.21), at(.38*x, .38*y, 12.04), .04, wine)


def _headland(land, at, anchor, deck, tide):
    """The wooded far shore rises from the tidal shelf to meet the approach road."""
    basalt, shale, moss, canopy = map(lin, (0x3C494A, 0x817F70, 0x476844, 0x224B40))
    trees = list(map(lin, (0x183E36, 0x285747, 0x356046, 0x24534C)))
    previous = None
    for layer, (scale, level, tint) in enumerate((
        (1.0, tide - 3, basalt), (.94, tide + 2, shale), (.85, tide + 5, basalt),
        (.76, tide + 13, moss), (.65, deck - 4, canopy), (.51, deck + 2, canopy),
        (.29, deck + 10, trees[1]),
    )):
        ring = []
        for j in range(56):
            a = tau * j / 56
            radius = scale * (1 + .077*sin(5*a) + .037*cos(13*a) + .028*sin(j*17 + layer))
            x = 165 * radius * cos(a)
            y = anchor - 79 + 132 * radius * sin(a)
            z = level + (1 if layer < 3 else 4) * sin(3*a + .4*layer) + .8*cos(j*7)
            ring.append(at(x, y, z))
            if layer < 2 or abs(x) < 14:
                continue
            # Conifers share the rock's draw distance. Leave the axis of the bridge clear.
            for n in range(3):
                phase = j*2.32 + n*7.4 + layer*18
                r = 3.5 + 1.6*cos(phase*3)
                base = at(x + 6*sin(phase), y + 6*cos(phase), z - 5)
                land.tube(base, r, .16, 16 + 6*sin(phase), canopy, trees[(j+n+layer) % 4], 5)
        if previous:
            for j in range(len(ring)):
                land.face((previous[j-1], previous[j], ring[j], ring[j-1]), (last, last, tint, tint))
        previous, last = ring, tint
    land.face(ring, [canopy] * len(ring))


def bridge(k):
    steel, lights = Painted(k), Painted(k, "glow-window")
    at, yaw = site(k, 6013)
    green, edge, dark, cable, concrete, waterline, amber, red = map(
        lin, (0x318271, 0x66AD95, 0x174E50, 0x6A8D8A, 0xABA89B, 0x515F62, 0xFFD690, 0xFF4334)
    )
    deck = 23
    tide = -1 - at(0, 0)[2]
    far, near = -225, -18
    start, end = far - 81, near + 81

    def block(x, y, z, width, depth, height, colour, paint=steel):
        paint.box(at(x, y, z), (width, depth, height), yaw, colour)

    # Keep the gate open across the bike path. The tower foundations reach below sea level.
    for y in (near, far):
        block(0, y, tide - 2, 23, 8, 3.5, waterline)
        block(0, y, tide + 1.5, 22, 7.25, 1.25, concrete)
        for side in (-1, 1):
            x = side * 7.5
            block(x, y, tide + 2.75, 5.5, 6.8, 2.7, concrete)
            block(x, y, tide + 5.45, 4.4, 5.4, .7, dark)
            block(x, y, tide + 6.15, 2.05, 2.64, deck + 50.85 - tide, green)
            for lip in (-1, 1):
                block(x + lip, y, tide + 6.15, .18, 3, deck + 50.85 - tide, edge)
            block(x, y, deck + 52.8, 2.62, 3.39, 1.4, dark)
            block(x, y, deck + 54.2, 2.24, 3.01, .37, edge)
            block(x, y, deck + 54.57, .52, .52, .58, red, lights)
        for bottom, top, bays in ((tide + 6.15, deck - 3, 2), (deck + 6, deck + 52, 3)):
            step = (top - bottom) / bays
            for j in range(bays + 1):
                z = bottom + step*j
                block(0, y, z, 14.6, 1.75, .93, green)
                block(0, y, z + .93, 14.6, 1.96, .18, edge)
                if j < bays:
                    for sign in (-1, 1):
                        beam(steel, at(-6.6 * sign, y, z + 1), at(6.6 * sign, y, z + step), .67, green)
        block(0, y, deck - 3.5, 17, 4.5, 1.2, dark)

    # The main cable sags between towers and runs down to the anchorages beyond them.
    def cable_height(y):
        if y < far or y > near:
            return deck + 53 - min(abs(far - y), abs(near - y)) * 52 / 81
        t = (y - far) / (near - far)
        return deck + 53 - 184 * t * (1 - t)

    _headland(steel, at, start, deck, tide)
    block(0, end, tide - 2, 20, 12, deck + 3 - tide, concrete)
    block(0, end, deck + 1, 20.42, 12.42, .41, waterline)
    # Continue the road past the two cable seats and up onto the far bank.
    block(0, start, deck - 4, 18.7, 8, 4, concrete)
    for side in (-1, 1):
        block(side * 7.5, start, tide, 3.4, 7, deck + 1.1 - tide, concrete)
        beam(steel, at(side * 7.4, start, deck), at(side * 7.4, start - 56, deck + 3), .94, green)
    steel.face((at(-7.3, start, deck + .52), at(-7.3, start - 56, deck + 3.52),
                at(7.3, start - 56, deck + 3.52), at(7.3, start, deck + .52)), (dark,) * 4)
    block(0, (start + end) / 2, deck, 14.6, end - start, .52, dark)
    # Painted boxes omit the underside. This one crosses directly above the chase camera.
    steel.face([at(x, y, deck) for x, y in ((-7.3, start), (-7.3, end), (7.3, end), (7.3, start))],
               (lin(0x142E37),) * 4)
    for side in (-1, 1):
        x = side * 7.5
        last = at(x, start, cable_height(start))
        for y in range(start + 3, end + 1, 3):
            height = cable_height(y)
            point = at(x, y, height)
            beam(steel, last, point, .42, cable)
            last = point
            if y % 9 == 0 and y not in (end, near, far):
                beam(steel, at(x, y, deck + .4), point, .14, edge)
                block(x, y, height - .28, .65, .49, .63, dark)
                block(x, y, height + .35, .36, .36, .26, amber, lights)

        # Stiffening trusses, handrails, deck lights and the cross-bracing visible from below.
        for z, width, depth, colour in ((-2.25, .57, .38, dark), (-.25, .71, .68, green),
                                         (.43, .8, .22, edge), (1.49, .14, .16, green)):
            block(x, (start + end) / 2, deck + z, width, end - start, depth, colour)
        for y in range(start, end, 9):
            for j in range(4):
                a = y + j*2.25
                z0, z1 = (-1.88, -.18) if j % 2 else (-.18, -1.88)
                beam(steel, at(x, a, deck + z0), at(x, a + 2.25, deck + z1), .2, green)
                block(x, a, deck + .65, .12, .12, .84, green)
            if side == 1:
                block(0, y, deck - 2.22, 15, .49, 2, dark)
            beam(steel, at(x, y, deck - 2.12), at(-x, y + 9, deck - 2.12), .23, dark)
            if y % 18 and y not in (far, near, start):
                block(x, y, deck + 1.58, .14, .14, 2.52, dark)
                beam(steel, at(x, y, deck + 4.1), at(.83*x, y, deck + 4.63), .16, green)
                block(.83*x, y, deck + 4.31, .92, .39, .31, amber, lights)
