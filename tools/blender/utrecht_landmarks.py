"""The six Utrecht views. Local coordinates are forward, left, up in metres."""
from math import cos, sin, pi, tau

from arenberg import beam
from iten_landmarks import picture, site
from worldkit import lin

BRICK, STONE, IVORY, IRON, SLATE, GOLD, WOOD, RED, BLUE, GLASS, LAMP = map(lin, (
    0x8F493B, 0xB0A292, 0xFFF6E2, 0x192631, 0x33434A, 0xFFBA20,
    0xBF7534, 0xDF182C, 0x1044BC, 0x5193B2, 0xFFE47F,
))


class Site:
    def __init__(self, k, art, distance):
        self.at, self.yaw = site(k, distance)
        self.art = art

    def box(self, x, y, z, length, width, height, tint):
        self.art.box(self.at(x, y, z), (length, width, height), self.yaw, tint)
        # Painted.box omits the bottom. The underside of the gallery and the bridge
        # deck is visible from a bicycle and should close the open spans beneath.
        if z > 0 and width > 4 and length > 2:
            corners = ((-1, -1), (-1, 1), (1, 1), (1, -1))
            self.art.face([self.at(x + u * length / 2, y + v * width / 2, z)
                           for u, v in corners], (tint,) * 4)

    def tube(self, x, y, z, foot, top, height, tint, n=8):
        self.art.tube(self.at(x, y, z), foot, top, height, tint, tint, n, cap=tint)
        if z > 14 and foot > 2:
            for i in range(n):
                rim = [self.at(x + foot * cos(j * tau / n), y + foot * sin(j * tau / n), z)
                       for j in (i + 1, i)]
                self.art.face([self.at(x, y, z), *rim], (tint,) * 3)

    def bar(self, a, b, size, tint):
        beam(self.art, self.at(*a), self.at(*b), size, tint)

    def face(self, tint, *points):
        # Both the approach and the underside of an awning or arch are visible.
        pts = [self.at(*p) for p in points]
        self.art.face(pts, (tint,) * len(points))
        self.art.face(pts[::-1], (tint,) * len(points))

    def image(self, mesh, points, index=0, count=1):
        a, b = (index + .002) / count, (index + .998) / count
        picture(mesh, [self.at(*p) for p in points], [(a, 0), (b, 0), (b, 1), (a, 1)])

    def bikes(self, mesh, x, y, z, width=2.5, across=False, index=0):
        points = [(x if across else x + s, y - s if across else y, z + h)
                  for s, h in ((-width / 2, 0), (width / 2, 0), (width / 2, 1.45), (-width / 2, 1.45))]
        self.image(mesh, points, index, 3)

    def disk(self, x, y, z, radius, tint, sides=14):
        def p(i):
            a = tau * i / sides
            return x, y + radius * cos(a), z + radius * sin(a)
        for i in range(sides):
            # Disks face the approaching rider, except for the east clock.
            points = [self.at(x, y, z), self.at(*p(i + 1)), self.at(*p(i))]
            self.art.face(points, (tint,) * 3)
            if x > 0:
                self.art.face(points[::-1], (tint,) * 3)


def dom(k, art, masonry):
    """Use the measured tiers. Leave more width between the ribs for the chase camera."""
    s = Site(k, art, 4500)
    chalk, tuff = lin(0xF0DCC4), lin(0x9B816D)
    for sign in (-1, 1):
        s.box(0, sign * 6.95, -.15, 19.3, 5.4, 11.4, tuff)
        for z, height in ((0, 1.1), (3, .23), (6.15, .36)):
            s.box(0, sign * 6.95, z, 19.6, 5.65, height, chalk)
        for x in (-9.65, -4.82, 0, 4.82, 9.65):
            s.box(x, sign * 4.2, 0, .58, .56, 6.45, STONE)
            s.box(x, sign * 4.2, 6.02, .81, .84, .47, IVORY)
        # Two meeting curves form the pointed soffit, with projecting stone ribs.
        def arch(t):
            return sign * 4.28 * (1 - t * t), 6.35 + 5.7 * t - 1.8 * t * t
        for i in range(8):
            ya, za = arch(i / 8)
            yb, zb = arch((i + 1) / 8)
            s.face(STONE, (-9.65, ya, za), (9.65, ya, za), (9.65, yb, zb), (-9.65, yb, zb))
            for x in (-9.65, 9.65):
                s.face(tuff, (x, ya, za), (x, yb, zb), (x, yb, 11.28), (x, ya, 11.28))
            for x in (-9.65, -4.82, 0, 4.82, 9.65):
                s.bar((x, ya, za), (x, yb, zb), .48, chalk)
        for x in (-7.2, 7.2):
            s.box(x, sign * 4.09, 3.6, .38, .37, .73, LAMP)
            s.box(x, sign * 4.09, 4.33, .46, .44, .12, IRON)
    for base, top, radius, idx in ((11.25, 38.6, 9.65, 0), (38.6, 69, 8.17, 1)):
        r = radius
        s.box(0, 0, base, r * 2, r * 2, top - base, tuff)
        for side in (-1, 1):
            for cross in (True, False):
                def point(u, z):
                    return (side * (r + .03), u, z) if cross else (u, side * (r + .03), z)
                for mid in (-r * .61, 0, r * .61):
                    w = r * .28
                    s.image(masonry, [point(mid + u, z) for u, z in
                                      ((-w, base), (w, base), (w, top), (-w, top))], idx, 2)
                for v in (-.31 * r, .31 * r, .93 * r):
                    x, y, _ = point(v, base)
                    s.box(x, y, base, 1.18, 1.18, top - base, chalk)
        for z in (base, top - 2, top - .58):
            s.box(0, 0, z, r * 2 + 1.65, r * 2 + 1.65, .63, chalk)
        for x in (-r, r):
            for y in (-r, r):
                s.box(x, y, base, 1.6, 1.6, top - base, STONE)
                s.tube(x, y, top, 1.07, .06, 5, chalk)
    # The gilt minute marks sit over a dark bronze ring.
    for x in (-8.92, 8.92):
        front = x * 1.018
        s.disk(x, 0, 54.1, 2.42, GOLD, 24)
        s.disk(x * 1.009, 0, 54.1, 2.24, IRON, 24)
        for i in range(12):
            v, w = sin(i * pi / 6), cos(i * pi / 6)
            s.bar((front, v * 1.78, 54.1 + w * 1.78), (front, v * 2.2, 54.1 + w * 2.2), .17, GOLD)
        for y, z in ((1.48, 55.25), (-1.16, 54.78)):
            s.bar((front, 0, 54.1), (front, y, z), .21, GOLD)
    # The octagon is open on every side, with a bell inside.
    s.tube(0, 0, 75.2, 2.42, 1.36, 3.2, IRON)
    s.tube(0, 0, 77.65, .6, .6, 12.4, SLATE)
    s.tube(0, 0, 75, 2.6, 2.55, .42, GOLD)
    for i in range(8):
        def post(j):
            a = (j + .5) * pi / 4
            return 6.75 * cos(a), 6.75 * sin(a)
        x, y = post(i)
        u, v = post(i + 1)
        s.tube(x, y, 69, .89, .7, 26.4, chalk)
        s.tube(x, y, 95, .91, .05, 4.2, STONE)
        peak = ((u + x) / 2, (v + y) / 2, 94.4)
        for px, py in ((x, y), (u, v)):
            s.bar((px, py, 88), peak, .88, chalk)
        s.bar((x, y, 72.8), (u, v, 72.8), .42, STONE)
    s.tube(0, 0, 94.4, 7, 7, .6, chalk)
    s.tube(0, 0, 95, 6.58, .16, 11.75, SLATE)
    s.tube(0, 0, 106.72, .19, .13, 5.6, GOLD)
    s.box(0, -.84, 110.4, .22, 2.05, .75, GOLD)


def station(k, art, racks, sign):
    """Layer the bike garage and stairs under the plaza and its 49 cushions."""
    s = Site(k, art, 8384)
    white, edge, aqua = lin(0xFFFFFF), lin(0xDFE4E2), lin(0x91CADD)
    s.box(0, -18.5, -1.77, 64, 27, .36, SLATE)
    # Open red ramp on a diagonal beside the through lane. White edges and a central divider.
    for y, width, colour, lift in ((-8.25, 5.62, RED, 0), (-5.51, .1, white, .02),
                                    (-8.25, .09, white, .02), (-10.99, .1, white, .02)):
        s.face(colour, (-32, y - width / 2, lift), (-11, y - width / 2, lift - 1.36),
               (-11, y + width / 2, lift - 1.36), (-32, y + width / 2, lift))
    s.box(10.4, -8.25, -1.4, 42.8, 5.62, .07, RED)
    for y in (-5.32, -11.17):
        s.box(-.1, y, -1.52, 64, .32, 1.64, edge)
        for x in range(-32, 32, 2):
            s.box(x, y, .1, .083, .083, .76, IRON)
        s.bar((-32, y, .88), (32, y, .88), .085, IRON)
    for y, side in ((-6.95, -1), (-9.55, 1)):
        x = -22
        for dx in (-1.6, .1):
            s.bar((x + dx, y, -.6 - dx * .065), (x + .4 * side, y, -.61 - .4 * side * .065), .14, white)
        for dy in (-.45, .45):
            s.bar((x, y + dy, -.61), (x + .6 * side, y, -.61 - .6 * side * .065), .14, white)
    # Concrete galleries, timber vertical fins, stacks and lit return walls.
    s.box(0, -20, -1.41, 63.9, 1, 6.32, IRON)
    s.box(0, -13.2, 4.96, 64, 16.5, .56, SLATE)
    s.box(0, -4.86, 5.46, 64, .15, .9, aqua)
    s.box(0, -4.86, 6.36, 64, .13, .08, white)
    for x in range(-30, 33, 6):
        s.box(x, -11.85, -1.4, .65, .65, 6.38, edge)
        s.box(x - 2.53, -7.15, 4.76, 4.66, .29, .2, LAMP)
    for x in range(-32, 32):
        for i in (0, .5):
            s.box(x + i, -17.36, -1.37, .22, .45, 6.33, WOOD if x % 4 else GOLD)
    for x in (-27, -21, -15, -9, -3, 13, 19, 25, 30):
        for z in (-1.27, .38, 2.06):
            s.box(x, -13.54, z, 5.36, 2.87, .14, edge)
            for shift in (-1.29, 1.29):
                s.bikes(racks, x + shift, -12.25, z + .13)
            for dy in (-.45, -1.3, .45, 1.3):
                s.box(x + dy, -11.96, z, .19, .4, .1, RED)
    # Staircase with white stringers, blue parking sign and green availability lights.
    for i in range(26):
        s.box(1.5 + i * .32, -9, -1.38, .34, 3.8, .265 * (i + 1), white)
    for y in (-10.88, -7.12):
        s.bar((1.5, y, -.91), (9.72, y, 5.57), .22, edge)
        s.bar((1.5, y, -.23), (9.72, y, 6.36), .1, SLATE)
    s.box(-12, -10.07, 2.65, .42, 10.26, 2.3, BLUE)
    s.image(sign, [(-12.24, y, z) for y, z in
                   ((-5.1, 3.32), (-15.05, 3.32), (-15.05, 4.54), (-5.1, 4.54))])
    for y in (-7.5, -12.75):
        s.box(-12.3, y, 2.73, .12, 4.65, .54, IRON)
        for i in range(6):
            s.box(-12.38, y + i * .24 - .48, 2.84, .05, .12, .26, lin(0x71FF92))
    # The bright curbside board faces the approaching rider.
    s.box(-10, -4.33, -.1, .18, .18, 4.9, IRON)
    s.box(-10, -4.33, 2.45, .18, 2.02, 2.37, BLUE)
    for y, z, w, h in ((.42, 2.87, .24, 1.55), (-.02, 4.2, .9, .22), (-.02, 3.54, .9, .22), (-.43, 3.58, .22, .78)):
        s.box(-10.11, y - 4.33, z, .035, w, h, white)
    # 7 trumpet columns. The cushions have a pale underside and a blue raised centre.
    for i in range(7):
        radius = 19 if i else 0
        x, y = radius * cos(i * pi / 3), -24 + radius * sin(i * pi / 3)
        z = 5.52 if y > -21.4 else -.1
        s.tube(x, y, z, .72, .94, 11.1 - z, white)
        s.tube(x, y, 11.1, .94, 3.65, 3.8, white, 14)
    for j in range(7):
        y = -24 + 6.17 * (j - 3)
        for i in range(7):
            x = 7.12 * (i - 3 + .5 * (j % 2))
            s.tube(x, y, 14.88, 4.1, 4.1, .74, white, 6)
            s.tube(x, y, 14.74, 3.33, 3.3, .18, edge, 18)
            s.tube(x, y, 14.66, 2.85, 2.85, .08, aqua, 18)
            s.tube(x, y, 15.62, 3, .76, .68, aqua, 12)
    # The train hall beyond has a wave roof. The shopping side closes the opposite horizon.
    for front, back, y in ((-160, 161, -42.5), (-160, 161, 35.2)):
        for x in range(front, back, 5):
            height = 21 + cos(x * .13) * 4 if y < 0 else 14 + 5 * cos(x * .06)
            s.box(x, y, -.22, 5.1, 1.8, height, GLASS if x % 3 else SLATE)
            s.box(x + 2.4, y, -.2, .18, 2.05, height + .2, edge)
            s.box(x, y, height - .22, 5.1, 3, .35, white)
            for z in (4, 8, 12):
                if z < height:
                    s.box(x, y, z, 5.15, 2, .18, SLATE if z != 4 else GOLD)
    # Glass end wall across the plaza with a white clock under the roof edge.
    s.box(43, -22.9, -.16, .64, 39, 13, SLATE)
    for i in range(15):
        s.box(42.6, -4.7 - 2.57 * i, .09, .23, 2.42, 12.22, GLASS)
    s.disk(42.2, -9.4, 9.35, 2.12, white, 24)
    s.bar((42.06, -9.4, 9.35), (42.06, -10.68, 10.48), .17, IRON)
    s.bar((42.06, -9.4, 9.35), (42.06, -8.43, 10.08), .17, IRON)


def crossing(k, art, racks):
    """A signal stop, a crossing over the canal and a yellow bus in the side street."""
    s = Site(k, art, 12340)
    road, green = lin(0x675F60), lin(0x00FC8D)
    # Two ends of the bus street and a short flat bridge under the deck.
    for side in (-1, 1):
        s.box(0, side * 34, -.4, 15, 62.34, .42, road)
        s.box(0, side * 34, .02, 7.7, 62.34, .023, lin(0xAB5347))
        for edge in (-1, 1):
            s.box(edge * 6.9, side * 34, .02, 1.2, 62.35, .13, STONE)
        for i in range(9):
            y = side * (3.8 + i * .87)
            s.box(-4.72, y, .034, .73, .47, .045, IVORY)
            s.box(4.72, y, .034, .73, .47, .045, IVORY)
            x = -3.73 + i * .92
            s.face(IVORY, (x, side * 3.28, .082), (x + .7, side * 3.28, .082),
                   (x + .35, side * 4.05, .082))
        for i in range(8):
            s.box(-4.3 + i * 1.2, side * 2.61, .048, .65, .32, .022, IVORY)
        # Mast with painted black and white bands, hooded lenses and a button.
        x, y = -7.5, side * 3.45
        s.tube(x, y, -.09, .108, .102, 4.38, IRON)
        for z in (.32, 1.08, 1.84, 2.6, 3.36):
            s.tube(x, y, z, .12, .12, .36, IVORY)
        s.box(x, y, 2.66, .57, .68, 1.67, IRON)
        s.box(x - .14, y, 1.13, .24, .28, .38, GOLD)
        for i in range(3):
            z = 3 + .48 * i
            s.disk(x - .3, y, z, .19, green if i == 0 else lin(0x4D3531))
            s.box(x - .45, y, z + .21, .42, .54, .08, IRON)
        s.bar((x, y, 4.21), (x, side * 2.24, 4.21), .105, IRON)
        s.disk(x, side * 2.24, 3.65, .59, IVORY)
        s.disk(x - .05, side * 2.24, 3.65, .55, BLUE)
        for shift in (-.21, .21):
            s.disk(x - .09, side * 2.24 + shift, 3.57, .135, IVORY)
            s.disk(x - .11, side * 2.24 + shift, 3.57, .094, BLUE)
        for a, b in (((-.21, -.08), (-.13, .14)), ((-.13, .14), (.04, -.08)),
                     ((.04, -.08), (.21, -.08)), ((.21, -.08), (.14, .16)),
                     ((.14, .11), (-.16, .08))):
            s.bar((x - .13, side * 2.24 + a[0], 3.65 + a[1]),
                  (x - .13, side * 2.24 + b[0], 3.65 + b[1]), .04, IVORY)
        for i in range(3):
            s.bikes(racks, -4 + 3.16 * i, side * (6 + i % 2), .065, 2.9, False, 2)
    # Pedestrian rainbow beside the continuing route.
    for i, tint in enumerate((0xED1627, 0xFF7D13, 0xFFCE24, 0x0FBB63, 0x1667FF, 0x7228DB)):
        s.box(-13.65 + i * .83, 0, .055, .63, 5.51, .023, lin(tint))
    # Direction boards, each with a green availability window.
    s.box(-11.6, -4.79, -.18, .14, .14, 4.86, IRON)
    for i in range(3):
        z = 3.05 + i * .6
        s.box(-11.6, -4.79, z, .17, 2.56, .53, RED)
        s.box(-11.72, -5.58, z + .06, .11, .77, .4, IRON)
        for j in range(3):
            s.box(-11.8, -5.76 + .18 * j, z + .12, .025, .075, .23, green)
        s.box(-11.72, -4.36, z + .22, .05, 1.18, .08, IVORY)
        for dz in (-.18, .18):
            y = -3.75 if i else -4.99
            s.bar((-11.76, y, z + .26), (-11.76, y + (.18 if not i else -.18), z + .26 + dz), .066, IVORY)
    # Leave a visible gap between the waiting bus and the dotted concert hall.
    s.box(1.69, -15.8, .43, 2.52, 12.2, 2.87, GOLD)
    s.box(1.69, -15.8, 1.45, 2.58, 12.24, 1.5, IRON)
    for j in range(7):
        s.box(.35, -10.65 - j * 1.71, 1.58, .14, 1.53, 1.18, lin(0x446273))
    for y in (-12.05, -19.78):
        s.disk(.34, y, .6, .55, IRON)
        s.disk(.28, y, .6, .28, STONE)
    s.box(1.69, -9.58, 1.29, 2.26, .22, 1.59, SLATE)
    for x in (.84, 2.54):
        s.box(x, -9.63, .75, .48, .18, .28, LAMP)
    s.box(1.69, -9.58, 3.01, 2.02, .21, .27, IRON)
    s.box(23, -21, 0, 28, 32, 21, SLATE)
    for y in range(6, 37, 2):
        s.box(8.91, -y, .14, .21, 1.88, 6.37, GLASS)
    s.box(8.65, -21, 6.36, .68, 32.5, 15.4, IVORY)
    for row in range(9):
        for column in range(20):
            radius = .64 if (column // 4 + row // 3) % 3 == 0 else .36
            s.disk(8.21, -5.52 - column * 1.57, 7.58 + row * 1.55, radius, SLATE, 9)
    for x in range(10, 37, 3):
        s.box(x, -4.95, .08, 2.91, .11, 20.9, GLASS)
    for z in (4, 9, 14, 19):
        s.box(23, -4.78, z, 28.2, .14, .18, IVORY)
