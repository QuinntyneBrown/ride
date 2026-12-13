"""West coast forest edge, baked into the short-range, double-sided leaf batches."""
from math import cos, sin, tau

from iten_landmarks import site
from worldkit import Painted, lin


def forest(k, tree):
    art = Painted(k, 'leaf')
    rng = k.rng
    shade, spruce, salal, moss, tips = map(lin, (0x162D2A, 0x225746, 0x488343, 0x849C43, 0xC7D861))
    basalt, lichen, bark, cedar = map(lin, (0x4B5051, 0x89926B, 0x3F3029, 0x885944))
    pink, rose = lin(0xD74785), lin(0xFF95AD)

    # A low bank meets the graded pavement. The open pole lawn rises slightly
    # above the rest of the shoulder, so let the grasses root higher there.
    def lawn(d):
        return 990 < d < 1190

    last = None
    for d in range(-12, 6224, 3):
        edge = k.road.pos(d, 2.49, -.017)
        ridge = k.road.pos(d, 3.6, .19 if lawn(d) else rng.uniform(.08, .23))
        back = k.road.pos(d, 6.6, .27 if lawn(d) else rng.uniform(.62, .95))
        outer = k.road.pos(d, 32, .69)
        if last:
            a, b, c, e = last
            art.face((a, edge, ridge, b), (lichen, lichen, moss, moss))
            art.face((b, ridge, back, c), (moss, moss, salal, salal))
            if lawn(d):
                art.face((c, back, outer, e), (salal, salal, spruce, spruce))
        last = edge, ridge, back, outer

    def fronds(at, size):
        # Bent ribbons arch out from a single crown with light on the upper leaf.
        for n in range(7):
            angle = n * tau/7 + rng.uniform(-.28, .28)
            r = size * rng.uniform(.56, .98)
            h = size * rng.uniform(.41, .86)
            x, y = cos(angle)*r, sin(angle)*r
            a = at(.53*x-.094*y, .53*y+.094*x, h)
            b = at(.53*x+.094*y, .53*y-.094*x, h*.87)
            top = rng.choice((moss, salal, tips))
            art.face((at(0, 0, -.18), b, a), (shade, salal, top))
            art.face((a, b, at(x, y, h*.53)), (top, salal, moss))

    def fireweed(at):
        for n in range(4):
            x = n*.23 + rng.uniform(-.08, .08)
            y = rng.uniform(-.19, .19)
            h = rng.uniform(.63, 1.16)
            base, spike = at(x, y, -.16), at(x-.08, y, h*.68)
            art.face((base, at(x-.046, y+.013, -.13), spike), (shade, spruce, moss))
            for sign in (-1, 1):
                art.face((base, spike, at(x+.24*sign, y+.17, h*.5)), (spruce, salal, tips))
            tip = at(x-.13, y+.02, h)
            for dx, dy in ((.044, 0), (0, .044)):
                art.face((spike, at(x-.09+dx, y+dy, h*.78), tip, at(x-.09-dx, y-dy, h*.83)),
                         (pink, rose, rose, pink))

    def boulder(at, r, cover):
        side, top = (spruce, salal) if cover else (basalt, lichen)
        rim = []
        for j in range(7):
            a = tau*j/7
            radius = r * rng.uniform(.8, 1)
            rim.append(at(radius*cos(a), .77*radius*sin(a), r*rng.uniform(.1, .54)))
        for j, p in enumerate(rim):
            a = tau*j/7
            base = at(r*cos(a), .77*r*sin(a), -.27)
            prev = at(r*cos(a-tau/7), .77*r*sin(a-tau/7), -.27)
            art.face((prev, base, p, rim[j-1]), (shade, shade, side, side))
            art.face((rim[j-1], p, at(.14*r, .18*r, .81*r)), (side, top, moss))

    for d in range(-8, 6220, 4):
        at, _ = site(k, d, rng.uniform(3.55, 4.2))
        fronds(at, rng.uniform(.65, .77 if lawn(d) else 1.02))
        grass, _ = site(k, d+1.3, rng.uniform(2.99, 3.42))
        for j in range(8):
            x, y = rng.uniform(-1.4, 1.4), rng.uniform(-.12, .12)
            blade = grass(x+rng.uniform(-.29, .26), y+.16, rng.uniform(.22, .48))
            art.face((grass(x, y, -.16), grass(x+.076, y, -.16), blade), (shade, salal, tips))
        if lawn(d):
            continue
        if rng.random() < .31:
            fireweed(grass)
        if rng.random() < .75:
            rock, _ = site(k, d+2.1, rng.uniform(3.8, 4.59))
            boulder(rock, rng.uniform(.55, 1.27), rng.random() < .57)

    def red_cedar(at, height):
        # The trunk has volume at eye height. Cross the canopy above it
        # using the same atlas as the more distant woodland.
        tree(at, rng.randrange(3), height*.47, height*1.13, -.45)
        width = height*.012
        last = None
        for z, scale in ((-.3, 2.1), (1.6, 1), (height*.71, .58), (height, .07)):
            ring = []
            for j in range(9):
                angle = tau*j/9
                r = width * scale * (1 if j%2 else .76)
                ring.append(at(r*cos(angle), r*sin(angle), z))
            if last:
                for j, p in enumerate(ring):
                    light = cedar if j%3 else bark
                    art.face((last[j-1], last[j], p, ring[j-1]), (bark, light, light, bark))
            last = ring

    def fallen_log(at):
        ring = []
        for j in range(8):
            a = tau*j/8
            ring.append((.27*cos(a), .23+.27*sin(a)))
        for j, (y,z) in enumerate(ring):
            v, h = ring[j-1]
            colour = moss if z>.41 else bark
            art.face((at(-1.85,v,h), at(-1.85,y,z), at(1.8,y+.32,z), at(1.8,v+.32,h)),
                     (cedar, colour, colour, bark))
        for x, offset in ((-1.85, 0), (1.8, .32)):
            art.face([at(x, y+offset, z) for y, z in ring], (lin(0xCC9465),)*8)

    for d in range(-2, 6220, 13):
        if 970 < d < 1200:
            continue
        at, _ = site(k, d+rng.uniform(-4, 4), rng.uniform(4.5, 5.35))
        red_cedar(at, rng.uniform(11, 19))
        for i in range(4):
            young, _ = site(k, d + 3.3*i + rng.uniform(-1.2, 1.2), rng.uniform(4.4, 5.5))
            height = rng.uniform(2.4, 5.9)
            tree(young, rng.randrange(3), height*.78, height, -.23)
        if rng.random() < .31:
            log, _ = site(k, d+11, 3.85)
            fallen_log(log)


def windswept_cedar(k, at):
    """The lone cedar on Siwash Rock. Broad drooping crowns spread across the approach."""
    from mathutils import Vector

    art = Painted(k)
    rng = k.rng
    bark, wood = lin(0x352922), lin(0x8D6247)
    deep, needle, sun = map(lin, (0x0F2C28, 0x2E6549, 0x81A448))

    def point(x, y, z):
        # Local x spans the crown, with the trunk on the rock's upper shelf.
        return at(-1.65-.62*x+.78*y, 1-.78*x-.62*y, 9.05+z)

    def limb(*joints):
        centres = [Vector(joint[:3]) for joint in joints]
        last = None
        for i, (centre, joint) in enumerate(zip(centres, joints)):
            axis = (centres[min(i+1, len(centres)-1)] - centres[max(i-1, 0)]).normalized()
            side = axis.cross(Vector((0, 1, 0))).normalized()
            up = axis.cross(side)
            ring = [point(*(centre + joint[3]*(side*cos(j*tau/8)+up*sin(j*tau/8)))) for j in range(8)]
            if last:
                for j, p in enumerate(ring):
                    art.face((last[j-1], last[j], p, ring[j-1]), (bark, wood, wood, bark))
            last = ring

    # A spray has a dark underside with staggered, pendant tips and a sunlit ridge.
    def spray(x, y, z, size):
        high = point(x-.14*size, y, z+size*.55)
        low = point(x, y, z-size*.43)
        ring = []
        for i in range(14):
            a = tau*i/14
            r = size*rng.uniform(.79, 1.13)
            drop = rng.uniform(.21, .66) if i%2 else rng.uniform(-.09, .14)
            ring.append(point(x+r*cos(a), y+r*.91*sin(a), z-size*drop))
        for j, p in enumerate(ring):
            art.face((low, p, ring[j-1]), (deep, needle, deep))
            art.face((high, ring[j-1], p), (sun, needle, deep))

    limb((0,0,-.7,.42), (.38,.08,1,.35), (.18,0,2,.29), (.57,.15,3.24,.22),
         (.26,.2,4.3,.14), (.62,.24,5.67,.06))
    limb((.3,0,1.6,.24), (-.83,-.16,2.46,.18), (-2.14,-.2,2.69,.14), (-3.31,.17,2.35,.05))
    limb((-.86,-.14,2.4,.14), (-1.6,.24,3.63,.08), (-2.32,.3,3.9,.04))
    limb((.38,0,2.56,.21), (1.18,.13,2.97,.17), (1.73,0,3.81,.14), (2.91,-.26,3.45,.05))
    limb((.48,.11,3.24,.13), (.14,-.82,3.64,.1), (-.58,-1.38,3.5,.05))

    for x, y, z, size in ((-3.26,.14,2.49,.82), (-2.43,-.25,3.02,.99), (-1.85,.24,3.94,.9),
                          (-.99,.09,3.3,.78), (-.44,-1.16,3.58,.93), (.94,-.16,3.54,1),
                          (1.67,.09,4.09,1.08), (2.69,-.21,3.56,.89), (.04,.07,4.64,1.04),
                          (.96,.24,4.86,.88), (.59,.22,5.66,.68)):
        spray(x, y, z, size)
        for j in range(8):
            a = tau*j/8
            r = size*rng.uniform(.61, .94)
            spray(x+r*cos(a), y+r*sin(a), z+size*rng.uniform(-.35,.37), size*rng.uniform(.33,.59))

    for j in range(12):
        a = tau*j/12
        spray(1.36*cos(a), 1.04*sin(a), .18, rng.uniform(.42, .83))
