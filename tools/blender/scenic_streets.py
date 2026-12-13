"""Street furniture for the course scenery kit, in metres. +X faces the road, +Y runs along it."""

from math import cos, pi, sin, tau

# The renderer recognises these three colours on the illuminated parts of the fixture.
LIGHT, CYAN, PINK = 0xFFE6AB, 0x6CFFFF, 0xFF40BC
IRON, PATINA, BRASS = 0x192832, 0x3B5257, 0xB88643
OAK, TEAK, CEDAR = 0x865338, 0xB77545, 0xC78D55
STONE, LIME, SLATE = 0xB6AA91, 0xD9CDB1, 0x777773
WHITE, RED, BLUE = 0xEFE7D1, 0xDA392C, 0x19435D


def _face(p, colour, *points):
    p.face(list(points), [colour] * len(points))


def _turn(p, x, y, profile, sides=8):
    """Turn a stack of mouldings. Each (height, radius, finish) paints the band above it."""
    angles = [(i + .5) * tau / sides for i in range(sides)]
    last = None
    for z, radius, finish in profile:
        ring = [(x + radius * cos(a), y + radius * sin(a), z) for a in angles]
        if last is None:
            _face(p, finish, *reversed(ring))
        else:
            for i in range(sides):
                _face(p, paint, last[i-1], last[i], ring[i], ring[i-1])
        paint, last = finish, ring
    _face(p, finish, *ring)


def _line(p, points, radius, colour, sides=5):
    for a, b in zip(points, points[1:]):
        p.beam(a, b, radius, colour, sides=sides)


def _lamp_post(p, height):
    _turn(p, 0, 0, [
        (-.25, .205, IRON), (.08, .205, PATINA), (.13, .168, IRON),
        (.21, .165, PATINA), (.25, .133, IRON), (.69, .106, PATINA),
        (.73, .123, BRASS), (.76, .12, IRON), (.88, .073, PATINA),
        (height-.36, .051, BRASS), (height-.32, .068, IRON),
        (height-.22, .069, PATINA), (height-.08, .103, IRON),
        (height, .11, BRASS),
    ], 10)


def _lantern(p, x, y, z, sides):
    _turn(p, x, y, [
        (z, .09, PATINA), (z+.095, .205, IRON), (z+.15, .205, LIGHT),
        (z+.65, .276, IRON), (z+.69, .305, BRASS), (z+.71, .33, IRON),
        (z+.75, .35, PATINA), (z+.95, .082, IRON), (z+1, .075, BRASS),
        (z+1.115, .018, BRASS),
    ], sides)
    for j in range(sides):
        a = (j+.5)*tau/sides
        p.beam((x+.204*cos(a), y+.204*sin(a), z+.14),
               (x+.277*cos(a), y+.277*sin(a), z+.68), .019, IRON, sides=4)


def lantern(p):
    _lamp_post(p, 3.15)
    _lantern(p, 0, 0, 3.15, 6)
    for sign in (-1, 1):
        p.beam((0, 0, 2.87), (0, .34*sign, 2.87), .024, IRON)
        p.ellipsoid((0, .34*sign, 2.87), (.043, .043, .043), BRASS, sides=6, rings=3)


def paris(p):
    _lamp_post(p, 4.26)
    p.ellipsoid((0, 0, 4.32), (.093, .093, .14), BRASS, sides=6, rings=3)
    for sign in (-1, 1):
        def arm(y, z):
            return .3*y*sign, y*sign, z

        _line(p, [arm(0, 3.28), arm(.26, 3.35), arm(.58, 3.64),
                  arm(.78, 3.68), arm(.78, 3.9)], .048, IRON)
        _line(p, [arm(0, 3.82), arm(.23, 3.68), arm(.43, 3.68),
                  arm(.48, 3.83), arm(.38, 3.88)], .026, BRASS)
        _lantern(p, *arm(.78, 3.9), 6)


def boulevard(p):
    silver, shell = 0x9BABB5, 0xEAEDE8
    _turn(p, 0, 0, [(-.25, .164, IRON), (.09, .164, silver), (.21, .105, shell),
                     (1, .095, silver), (1.08, .096, shell), (4.85, .055, shell)], 12)
    # Continuous swept mast, with a thin aluminium hood above the recessed light strip.
    last = None
    for i in range(13):
        a = i*pi/24
        r = .055 - .012*i/12
        ring = [(1.45*(1-cos(a)) + r*cos(b)*cos(a), r*sin(b),
                 4.85 + 1.45*sin(a) - r*cos(b)*sin(a)) for b in (j*tau/8 for j in range(8))]
        if last:
            for j in range(8):
                _face(p, shell, last[j-1], last[j], ring[j])
                _face(p, shell, last[j-1], ring[j], ring[j-1])
        last = ring
    p.ellipsoid((1.74, 0, 6.285), (.56, .19, .105), shell, sides=12, rings=5)
    p.box((1.79, 0, 6.171), (.71, .24, .041), IRON)
    for i in range(6):
        x = 1.47 + .11*i
        _face(p, LIGHT, (x, -.092, 6.169), (x, .092, 6.169),
              (x+.09, .092, 6.169), (x+.09, -.092, 6.169))


def neon(p):
    violet, ink = 0x612997, 0x241739
    _turn(p, 0, 0, [(-.25, .36, ink), (.17, .36, violet), (.21, .32, CYAN),
                     (.24, .32, ink), (.4, .2, violet), (3.51, .2, ink),
                     (3.58, .29, PINK), (3.66, .29, ink), (3.72, .23, violet),
                     (3.87, .12, CYAN), (3.94, .105, CYAN)], 8)
    for j in range(8):
        a = j*pi/4
        x, y = .192*cos(a), .192*sin(a)
        p.box((x, y, .44), (.068, .136, 3.03), ink, yaw=a)
        for z, height, colour in ((.53, .13, CYAN), (.78, 2.32, PINK), (3.22, .16, CYAN)):
            p.box((1.19*x, 1.19*y, z), (.022, .061, height), colour, yaw=a)


def harbour(p):
    # A bronze cap and three turns of hemp around a weathered timber pile.
    _turn(p, 0, 0, [(-.25, .203, OAK), (.13, .203, IRON), (.18, .21, TEAK),
                     (.76, .197, IRON), (.81, .214, OAK), (.94, .207, BRASS),
                     (.975, .227, BRASS), (1.03, .203, PATINA), (1.07, .072, BRASS)], 12)
    last = None
    for j in range(61):
        a = j*tau/20
        ring = []
        for i in range(5):
            b = i*tau/5
            radius = .229 + .029*cos(b)
            ring.append((radius*cos(a), radius*sin(a), .43 + j*.003 + .029*sin(b)))
        if last:
            for i in range(5):
                colour = 0xC8A571 if i != 4 else 0x976945
                _face(p, colour, last[i-1], ring[i-1], ring[i])
                _face(p, colour, last[i-1], ring[i], last[i])
        last = ring
    for j in range(8):
        a = j*pi/4
        p.beam((.204*cos(a), .204*sin(a), .19), (.2*cos(a), .2*sin(a), .75),
               .009, OAK, sides=4)


def bench(p):
    # Seat slats roll up at the back. The cast iron end pieces support the arms.
    for j in range(6):
        p.box((.31-j*.102, 0, .411 + .005*(j-2)**2), (.09, 1.94, .047), TEAK if j%3 else OAK)
    for j in range(4):
        p.box((-.248-.026*j, 0, .55+.097*j), (.048, 1.94, .082), TEAK if j%2 else CEDAR)
    for y in (-.77, .77):
        for x in (-.25, .25):
            p.box((x, y, -.25), (.123, .108, .284), IRON)
        _line(p, [(-.25, y, 0), (-.12, y, .29), (-.22, y, .406), (.31, y, .39),
                  (.16, y, .28), (.25, y, 0)], .041, IRON)
        _line(p, [(-.385, y, .943), (-.27, y, .47), (-.22, y, .41)], .032, IRON)
        _line(p, [(-.28, y, .653), (.18, y, .653), (.26, y, .605),
                  (.22, y, .53), (.17, y, .432)], .024, IRON)
        for j in range(4):
            p.beam((-.229-.026*j, y, .59+.097*j), (-.21-.026*j, y, .59+.097*j),
                   .012, BRASS, sides=5)
    p.beam((0, -.77, .31), (0, .77, .31), .041, PATINA)


def raceflags(p):
    _turn(p, 0, 0, [(-.25, .34, IRON), (.08, .34, PATINA), (.15, .16, IRON),
                     (.25, .078, BRASS), (.28, .059, IRON), (2.94, .028, IRON)])
    for sign in (-1, 1):
        p.beam((0, .25*sign, .09), (0, 0, .33), .027, IRON, sides=4)
    # The flexible spine curves across the top of the sail. A chequered band
    # and contrasting hem are faces in the mesh so they follow the billow.
    def cloth(row, col):
        across = col/6
        t = min(1., max(0., (row-13)/5))
        w = (.12 + .88*(1-(1-row/18)**3)) * across
        u = .78 * (w + (1-w)*(.96*t*t))
        return (.65*u + .047*sin(row*.53 + across*2)*w, .76*u,
                .68 + row*.166 - .05*across*t + .07*across*(1-t))

    for row in range(18):
        for col in range(6):
            tint = RED if col == 5 or row > 15 else BLUE
            if 5 <= row <= 8:
                tint = WHITE if (row+col)%2 else IRON
            if row == 9 or row == 4:
                tint = 0xF2AF24
            corners = [cloth(row, col), cloth(row, col+1), cloth(row+1, col+1), cloth(row+1, col)]
            for a, b, c in ((0, 1, 2), (2, 3, 0)):
                _face(p, tint, corners[a], corners[b], corners[c])
    _line(p, [cloth(row, 0) for row in range(13, 19)], .019, IRON)


def festival(p):
    _turn(p, 0, 0, [(-.25, .165, IRON), (.13, .165, BRASS), (.24, .086, RED),
                     (3.45, .059, BRASS), (3.53, .087, RED), (3.87, .05, BRASS)])
    p.ellipsoid((0, 0, 3.91), (.11, .11, .18), BRASS)
    colours = (0xD63362, 0x21B491, 0xFFC451, 0x4075BF, 0xEC5325)

    def at(t, z):
        return .29*t, .96*t, z

    p.beam(at(-1.78, 3.47), at(1.78, 3.47), .044, OAK)
    for sign in (-1, 1):
        p.beam(at(0, 3.85), at(1.71*sign, 3.47), .016, BRASS)
        for i in range(5):
            a = (.1 + .32*i)*sign
            x, y, z = at(a + .14*sign, 2.89 + .068*cos(i*1.4))
            tip = x + .08*sin(i+sign), y, z
            left, right = at(a, 3.45), at(a+.28*sign, 3.45)
            mid = ((left[0]+right[0])*.5+.038, (left[1]+right[1])*.5, 3.46)
            for u, v in ((left, mid), (mid, right)):
                colour = colours[(i+sign) % len(colours)]
                _face(p, colour, u, tip, v)
            x, y, z = at(a, 3.57)
            _turn(p, x, y, [(z-.07, .04, LIGHT), (z, .066, LIGHT), (z+.061, .023, LIGHT)], 5)


def pagoda(p):
    _turn(p, 0, 0, [(-.25, .45, SLATE), (.11, .45, STONE), (.2, .37, SLATE),
                     (.27, .37, STONE), (.39, .194, SLATE), (1.05, .156, STONE),
                     (1.16, .26, SLATE), (1.21, .33, STONE), (1.32, .45, STONE)], 8)
    p.box((0, 0, 1.32), (.88, .88, .094), OAK)
    for side in (-1, 1):
        for other in (-1, 1):
            p.box((.334*side, .334*other, 1.414), (.074, .074, .675), OAK)
        for j in range(2):
            def panel(u, z):
                return (side*.329, u, z) if j else (u, side*.329, z)

            corners = [panel(-.31, 1.414), panel(.31, 1.414), panel(.31, 2.08), panel(-.31, 2.08)]
            _face(p, LIGHT, *corners[::side if j else -side])
            for u in (-.105, .105):
                p.beam(panel(u, 1.414), panel(u, 2.08), .017, TEAK, sides=4)
            for z in (1.56, 1.89):
                p.beam(panel(-.34, z), panel(.34, z), .018, TEAK, sides=4)
    p.box((0, 0, 2.075), (.86, .86, .083), OAK)
    # Raised corners on a tiled roof with a deep shadowed eave.
    for i in range(4):
        a = i*pi/2
        def roof(u, radius, z):
            return (cos(a)*radius - sin(a)*u*radius, sin(a)*radius + cos(a)*u*radius, z)

        for j in range(6):
            u, v = j/3-1, (j+1)/3-1
            lo, hi = roof(u, .64, 2.14+.13*u*u), roof(v, .64, 2.14+.13*v*v)
            _face(p, IRON, hi, lo, roof(u, .64, 2.08+.13*u*u), roof(v, .64, 2.08+.13*v*v))
            _face(p, PATINA, lo, hi, roof(v, .28, 2.34))
            _face(p, PATINA, lo, roof(v, .28, 2.34), roof(u, .28, 2.34))
        _face(p, PATINA, roof(-1, .28, 2.34), roof(1, .28, 2.34), (0, 0, 2.62))
    _turn(p, 0, 0, [(2.49, .14, IRON), (2.61, .102, BRASS), (2.7, .082, BRASS),
                     (2.85, .012, BRASS)])


def boardwalk(p):
    for y in (-1.24, 1.24):
        p.box((0, y, -.25), (.174, .174, 1.38), OAK)
        p.box((0, y, 1.13), (.19, .19, .066), IRON)
        p.box((0, y, .043), (.19, .19, .202), PATINA)
        for z in (.125, .34, .91):
            p.beam((-.122, y, z), (.122, y, z), .028, BRASS)
            p.beam((.092, y, z), (.108, y, z), .042, IRON)
        p.beam((0, y, .18), (0, .82*y, .86), .051, OAK, sides=4)
    for z in (.286, .86):
        p.box((.066, 0, z), (.069, 2.8, .122), TEAK)
    p.box((0, 0, 1.022), (.17, 2.8, .063), CEDAR)
    _line(p, [(.025, .31*i, .49+.013*i*i) for i in range(-4, 5)], .026, 0xC3A270)


def chevron(p):
    _turn(p, 0, 0, [(-.25, .097, IRON), (.13, .097, SLATE), (.16, .072, WHITE),
                     (.91, .063, IRON), (1.12, .063, WHITE), (1.25, .062, RED),
                     (1.63, .061, WHITE), (1.82, .06, RED), (1.93, .059, RED),
                     (1.98, .024, RED)], 12)
    for sign in (-1, 1):
        p.box((0, sign*.061, .965), (.072, .014, .109), 0xFFB453)
    # Enamel direction blade on the road-facing edge.
    p.box((0, 0, 1.23), (.55, .14, .46), WHITE)
    for x in (-.271, .271):
        p.box((x, 0, 1.23), (.012, .146, .46), IRON)
        for z in (1.27, 1.65):
            p.beam((x*.9, -.077, z), (x*.9, .077, z), .014, SLATE)
    for z in (1.23, 1.68):
        p.box((0, 0, z), (.55, .146, .01), IRON)
    for sign in (-1, 1):
        def pt(x, z):
            return x, .073*sign, 1.23+z

        for x in (-.12, .085):
            for end in (-1, 1):
                corners = [pt(x-.112, .23+.21*end), pt(x-.003, .23+.21*end),
                           pt(x+.113, .23), pt(x+.004, .23)]
                _face(p, RED, *corners[::sign*end])


def planter(p):
    p.box((0, 0, -.25), (.75, 1.53, .37), SLATE)
    p.box((0, 0, .12), (.84, 1.64, .105), STONE)
    p.box((0, 0, .225), (.78, 1.58, .42), STONE)
    p.box((0, 0, .645), (.88, 1.68, .108), LIME)
    p.box((0, 0, .753), (.73, 1.51, .028), 0x392B25)
    for side in (-1, 1):
        for y in (-.71, 0, .71):
            p.box((side*.397, y, .225), (.046, .095, .42), LIME)
    # Glossy leaves fold along the midrib and trail over the stone lip.
    for i in range(105):
        a = i*2.4
        x, y = .219*cos(a), p.rng.uniform(-.61, .61)
        radius = p.rng.uniform(.16, .39)
        base = (x, y, .778)
        tip = (x+radius*cos(a), y+radius*sin(a), p.rng.uniform(.52, 1.15))
        crown = p.rng.uniform(.86, 1.095)
        left, right = [(x+.14*cos(a)-s*sin(a), y+.14*sin(a)+s*cos(a), crown) for s in (-.12, .12)]
        _face(p, 0x32522D, base, left, tip)
        _face(p, 0x61822D, base, tip, right)
    for j in range(38):
        x, y = p.rng.uniform(-.346, .346), p.rng.uniform(-.69, .69)
        high = 1.195 - .44*abs(x) + p.rng.uniform(-.035, .1)
        radius = p.rng.uniform(.058, .116)
        tint = (0xEA3251, 0xFC7287, 0xEDAA25, 0xFA4F32, 0xF4DDCE)[j % 5]
        p.beam((x, y, .78), (x, y, high-.056), .01, 0x36522A, sides=3)
        points = []
        for i in range(10):
            a = i*pi/5 + j
            r = radius if i%2 else .58*radius
            points.append((x+r*cos(a), y+r*sin(a), high+.032*(i%2)+.054*cos(a)))
        for i in range(10):
            p.face([(x, y, high-.056), points[i-1], points[i]], [0xFFBE43, tint, tint])


def _canopy(p, x, z, thatch):
    _turn(p, x, 0, [(-.25, .17, IRON), (.075, .17, OAK), (.13, .053, TEAK),
                     (z, .041, BRASS), (z+.095, .062, BRASS)], 8)
    count = 29 if thatch else 16
    for i in range(count):
        def point(j, radius, dz):
            a = j*tau/count
            return x + radius*cos(a), radius*sin(a), z + dz

        if thatch:
            # Stagger the ends of the straw bundles across three overlapping courses.
            for t in range(3):
                a, b = i+t*.33, i+1+t*.33
                r = .55 + .42*t
                drop = -.34 - t*.205
                inner = r-.54
                colour = p.rng.choice((0xC99547, 0xB38241, 0xDDAC58, 0xA56F38))
                root = point(a, inner, drop+.31)
                end = point(b, inner, drop+.31)
                left, right = point(a, r, drop), point(b, r, drop)
                tip = point(a+.5, r+.075, drop-p.rng.uniform(.04, .16))
                _face(p, colour, root, left, right, end)
                _face(p, colour, left, tip, right)
        else:
            tint = RED if i%2 else WHITE
            left, right = point(i, 1.36, -.48), point(i+1, 1.36, -.48)
            top = (x, 0, z)
            _face(p, tint, top, left, right)
            for u in (i, i+.5):
                a = -.6 if u == i else -.669
                b = -.6 if u != i else -.669
                _face(p, tint, point(u, 1.36, -.48), point(u, 1.36, a),
                      point(u+.5, 1.36, b), point(u+.5, 1.36, -.48))
            if i%2 == 0:
                p.beam((x, 0, z-.43), point(i, .96, -.35), .017, OAK, sides=4)


def cafe(p):
    _canopy(p, 0, 2.79, False)
    _turn(p, 0, 0, [(.64, .14, IRON), (.717, .21, OAK),
                     (.74, .56, TEAK), (.798, .56, CEDAR)], 16)
    for side in (-1, 1):
        y = .91*side
        for x in (-.184, .184):
            for offset in (-.16, .16):
                p.beam((x, y+offset, -.25), (.89*x, y-offset, .449), .024, IRON, sides=4)
            p.beam((x, y+.15*side, .41), (x, y+.26*side, .94), .025, IRON, sides=4)
        for j in range(5):
            p.box((0, y+(j-2)*.086, .434), (.46, .076, .042), TEAK)
        for j in range(3):
            p.box((0, y+side*(.22+.017*j), .71+.081*j), (.43, .048, .068), TEAK)
        _turn(p, .17, side*.342, [(.798, .039, WHITE), (.899, .057, WHITE), (.902, .049, OAK)])


def resort(p):
    _canopy(p, -.112, 2.94, True)
    # One slatted recliner with an inclined striped canvas cushion.
    for x in (.42, 1.17):
        for y in (-.678, .678):
            p.beam((x, y, -.25), (x, y, .295), .042, OAK, sides=4)
        _line(p, [(x, -1.01, .27), (x, .265, .27), (x, .946, .877)], .046, TEAK)
        p.beam((x, .678, .263), (x, .63, .612), .031, OAK, sides=4)
    for j in range(10):
        p.box((.795, -.935+j*.116, .244), (.82, .104, .064), CEDAR)
    for j in range(8):
        x, colour = .443 + j*.088, 0x3399A6 if j%2 else WHITE
        p.box((x+.044, -.352, .308), (.087, 1.234, .073), colour)
        _face(p, colour, (x, .265, .381), (x+.088, .265, .381),
              (x+.088, .919, .967), (x, .919, .967))
    p.ellipsoid((.795, .76, .907), (.314, .096, .105), WHITE, sides=8, rings=4)


def neoclassic(p):
    for z, size, height, colour in ((-.25, .82, .37, SLATE), (.12, .75, .1, LIME),
                                     (.22, .64, .66, STONE), (.88, .73, .069, SLATE),
                                     (.949, .815, .102, LIME)):
        p.box((0, 0, z), (size, size, height), colour)
    _turn(p, 0, 0, [(1.051, .31, STONE), (1.12, .31, LIME), (1.165, .238, STONE),
                     (1.234, .145, SLATE), (1.282, .153, LIME), (1.333, .278, STONE),
                     (1.492, .452, STONE), (1.686, .462, SLATE), (1.758, .41, LIME),
                     (1.867, .34, STONE), (1.98, .424, LIME), (2.048, .46, LIME),
                     (2.084, .435, LIME), (2.084, .365, STONE), (1.907, .29, SLATE)], 14)
    for side in (-1, 1):
        _line(p, [(0, side*y, z) for y, z in ((.43, 1.567), (.572, 1.72), (.61, 1.892),
                                               (.544, 1.976), (.397, 1.93))], .049, LIME)
        for x in (-.26, .26):
            p.box((x, .32*side, .27), (.041, .042, .562), LIME)
            p.box((.32*side, x, .27), (.042, .041, .562), LIME)
    for i in range(14):
        a = i*tau/14
        p.beam((.268*cos(a), .268*sin(a), 1.34), (.45*cos(a), .45*sin(a), 1.512),
               .024, LIME, sides=4)


def build(kit):
    for model in (lantern, boulevard, neon, harbour, bench, raceflags, festival, paris,
                  pagoda, boardwalk, chevron, planter, cafe, resort, neoclassic):
        kit.model(model.__name__, model)
