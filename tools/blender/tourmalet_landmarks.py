"""Street fronts, summer lift and race-day scenery on the D918."""
import math

from arenberg import beam
from iten_landmarks import picture, site
from worldkit import lin


PAPER, WHITE, STONE, SLATE, IRON, GLASS, TIMBER, RED, YELLOW, BLUE = map(lin, (
    0xe7e3d6, 0xfafdfd, 0x9e998e, 0x34424e, 0x687279,
    0x273f50, 0x8e5739, 0xf1140a, 0xffce06, 0x0663ff))


def tile(mesh, pts, i, count=4):
    a, b = i / count, (i + 1) / count
    picture(mesh, pts, ((a+.003, 0), (b-.003, 0), (b-.003, 1), (a+.003, 1)))


def board(mesh, pts, i):
    """Bottom left, bottom right, then up, as seen approaching the sign."""
    u = (i % 4) * .25
    v = .75 - (i // 4) * .25
    picture(mesh, pts, ((u+.003, v+.003), (u+.247, v+.003),
                        (u+.247, v+.247), (u+.003, v+.247)))


def approach(mesh, at, x, half, z, height, i):
    board(mesh, [at(x,v,w) for v,w in (
        (half,z), (-half,z), (-half,z+height), (half,z+height))], i)


def shade(art, at, u, v, z, radius):
    """A soft-edged contact patch for a flock or a row of spectators."""
    dark = lin(0x304326)
    for i in range(8):
        def rim(j):
            angle = j * math.tau / 8
            return at(u + .35*math.cos(angle), v + radius*math.sin(angle), z)
        art.face([at(u,v,z), rim(i), rim(i+1)], [dark]*3)


def la_mongie(k, art, enamel, homes, boards):
    # Continuous inclined pavement separates cafés from the traffic lane.
    for side in (-1, 1):
        for d in range(-60, 694, 8):
            for a,b,z,c in ((3.82, 4.23, .11, PAPER), (4.23, 14.8, .09, STONE)):
                pts = [k.road.pos(d+u, side*v, z) for u,v in ((0,a),(8,a),(8,b),(0,b))]
                art.face(pts if side > 0 else pts[::-1], [c]*4)
            beam(art, k.road.pos(d, side*3.97, -.02), k.road.pos(d+8, side*3.97, -.02), .24, STONE)
        # Two depth planes and a recessed return at the end of each pair of bays.
        for j, d in enumerate(range(-26, 680, 25)):
            if (d < 90 or d > 285) and (j+side)%6 == 0:
                continue
            variant = (j + (1 if side < 0 else 0)) % 4
            offset = 13.9 + 1.5*(j%3) + (1 if side < 0 else 0)
            at, h = site(k, d, offset * side)
            high = (17, 9, 12, 15)[variant]
            art.box(at(0,side*4,-1.15), (22,8,high+1.15), h, STONE)
            art.roof(at(0,side*4,high), 22.7,8.4,1.35, h, SLATE)
            # Never leave the end of the block blank. Timber spandrels and
            # glazed bays turn the corner onto the side elevation.
            for row in range(2, high, 3):
                art.box(at(-11.06,side*4,row-.32), (.14,8,.44), h, TIMBER)
                for v in (1.7, 4, 6.3):
                    enamel.box(at(-11.09,side*v,row+.28), (.12,1.62,1.22), h, GLASS)
                    enamel.box(at(-11.2,side*v,row+.14), (.24,1.95,.14), h, PAPER)
            for n in (-1,1):
                u = 5.5*n
                tile(homes, [at(u+x, -side*.1, z) for x,z in (
                    (-5.5*side,-.34), (5.5*side,-.34), (5.5*side,high), (-5.5*side,high))], variant)
                if variant != 1:
                    for level in range(3, high, 3):
                        enamel.box(at(u,-side*.47,level), (10.8,.93,.21), h, PAPER)
                        art.box(at(u,-side*.92,level+.2), (10.75,.12,.65), h, TIMBER)
                        art.box(at(u,-side*.92,level+.97), (10.75,.12,.08), h, IRON)
            for u in (-10.85, 0, 10.85):
                enamel.box(at(u,-side*.51,-.44), (.32,1.04,high+.62), h, PAPER)
            art.box(at(0,-.95*side,high), (22.8,1.4,.29), h, SLATE)
            if j%3 == 0:
                board(boards, [at(u*side,-1.18*side,z) for u,z in
                               ((-8,2.55),(0,2.55),(0,3.7),(-8,3.7))], 13)
        for d in range(8, 616, 68):
            for n in range(3):
                at, h = site(k, d+n*4, side*(8.37 if side>0 else 9.39))
                enamel.tube(at(0,0,.05), .049,.043,2.69, SLATE, PAPER, 6)
                enamel.tube(at(0,0,2.19), 1.73,1.73,.21, RED,RED,10)
                enamel.tube(at(0,0,2.4), 1.73,.085,.64, RED,lin(0xff9854),10)
                enamel.tube(at(0,0,.86), .65,.65,.12, IRON,PAPER,10,cap=PAPER)
                for i in (-1,1):
                    art.box(at(i*.89,0,.47), (.46,.55,.106), h, TIMBER)
                    art.box(at(i*1.07,0,.55), (.098,.55,.49), h, TIMBER)
                    for v in (-.19,.19):
                        art.box(at(i*.87,v,.02), (.13,.087,.48), h, IRON)
                # Inlaid pavement shadow follows the road grade below the table.
                for i in range(10):
                    def edge(angle):
                        t = angle * math.tau / 10
                        x = 1.64 * math.cos(t)
                        return at(x,1.45*math.sin(t),.111 + .0476*x)
                    art.face([at(0,0,.111),edge(i),edge(i+1)],[lin(0x787774)]*3)
    for d in range(115, 570, 96):
        at, _ = site(k,d,-9.6)
        art.tube(at(0,0,-.4), .46,.28,9, IRON,STONE,10)
        beam(art, at(0,-2.7,8.4), at(0,2.7,8.4), .22,STONE)
        for v in (-1.85,1.85):
            beam(art, at(0,v,8.55), k.road.pos(d+96,-9.6+v,8.55), .049,IRON)
            beam(art, at(0,0,6.4), at(0,v,8.37), .15,IRON)
            beam(art, at(-1.1,v,8.42), at(1.1,v,8.42), .25,SLATE)

    # The Pic du Midi cabin crosses above the street on its own pair of ropes.
    at,h = site(k,163,3.8)
    for u in (-.95, .95):
        beam(art,at(u,-89,5.1),at(u,89,27.1),.068,SLATE)
        beam(enamel, at(u,-1.2,12.1), at(u,0,16.1),.25, SLATE)
        beam(enamel, at(u,1.2,12.1), at(u,0,16.1),.21, IRON)
        beam(enamel, at(u,-1.6,15.89), at(u,1.6,16.29),.34,SLATE)
    for z,w,a,height,c in ((8.1,3.1,6.15,1.6,BLUE), (9.65,3.22,6.32,.2,WHITE),
                           (9.85,3.18,6.26,1.9,GLASS), (11.73,3.31,6.49,.46,BLUE),
                           (12.16,3.39,6.63,.17,WHITE)):
        enamel.box(at(0,0,z),(w,a,height),h,c)
    art.face([at(x,y,8.1) for x,y in ((-1.55,-3.07),(-1.55,3.07),(1.55,3.07),(1.55,-3.07))],[SLATE]*4)
    for i in range(-2,3):
        enamel.box(at(-1.62,1.5*i,9.85),(.13,.12,1.93),h,PAPER)
    # A simple snowline motif across the lower panel.
    peaks = ((-1.58,8.4),(-.6,9.23),(0,8.86),(.57,9.4),(1.53,8.4))
    for a,b in zip(peaks,peaks[1:]):
        beam(enamel,at(-1.58,*a),at(-1.58,*b),.105,WHITE)
    at,h = site(k,154,-5.52)
    for v in (-.93,.93):
        art.box(at(0,v,0),(.1,.1,2.9),h,IRON)
    approach(boards,at,-.09,1.35,1.48,1.37,11)


def visitors(k, art, enamel, fans, boards, ground):
    def supporters(d, side, v, variant):
        at,_ = site(k, d, side*v)
        width = 1.12 if variant == 0 else .98
        half = .8 * width
        bottom = ground(d,side*v) - k.road.pos(d)[2]
        # Angle each group toward the near lane and follow the grade at its feet.
        def p(t, z):
            return at(-t*side*width*.62, t*half, bottom+z-.05*t*side*width)
        tile(fans, [p(1,0),p(-1,0),p(-1,2.13),p(1,2.13)], variant)
        shade(art, at, 0, 0, bottom+.012, .71)

    def fence(d,side,i):
        lane = side*4.06
        def p(u,z):
            return k.road.pos(d+u,lane,z)
        beam(art,p(0,-.15),p(0,.94),.064,IRON)
        beam(enamel,p(0,.94),p(3,.94),.07,PAPER)
        tile_id = 14 if i%5 in (1,2) else 15
        a,b = (0,2.97) if side>0 else (2.97,0)
        board(boards,[p(a,.05),p(b,.05),p(b,.88),p(a,.88)],tile_id)

    for side in (-1, 1):
        for j, d in enumerate(range(1854,10430,19)):
            if 2640 < d < 7990 or (side<0 and 10217<d<10249):
                continue
            if 2158<d<2216 or 8623<d<8689 or 10205<d<10287:
                continue
            supporters(d + side*2, side, 5.65, (j+side)%4)
        for a,b in ((2156,2216),(8621,8696),(10205,10292)):
            for i,d in enumerate(range(a,b,3)):
                if side < 0 and 10220 <= d <= 10241:
                    continue
                fence(d,side,i)
                supporters(d+1.3,side,5.52, (i + (2 if side<0 else 0))%4)
                if i%3 != 0:
                    supporters(d-.24,side,7.26, (i+side)%4)

    # White motorhomes, a projecting sleeping alcove and tinted side windows.
    for j, d in enumerate((2120,2178,2190,2207,2350,8490,8585,8647,8659,8672,8710,9402,10184,10267)):
        side = 1 if j%3 else -1
        at,h = site(k,d,side*10.7)
        z = ground(d,side*10.7)-k.road.pos(d)[2]
        def box(u,v,w,x,y,r,c):
            enamel.box(at(u,v,w+z),(x,y,r),h,c)
        # Level the turnout beneath the wheels on the downhill side.
        art.box(at(0,0,z-2.2), (7.24,3.19,2.19), h, STONE)
        box(0,0,.32,6.44,2.68,1.53,PAPER)
        box(.57,0,1.39,5.37,2.74,1.67,WHITE)
        box(-2,0,1.32,2.34,2.59,1.11,GLASS)
        box(-3.24,0,1.45,.12,2.4,.83,GLASS)
        box(-3.19,0,.45,.18,2.72,.19,SLATE)
        for v in (-1.17, 1.17):
            box(-3.26,v,.88,.16,.29,.23,YELLOW)
            box(-2.94,v,1.35,.15,.14,1.32,IRON)
        box(-2.04,0,2.3,2.44,2.88,.81,WHITE)
        box(.1,0,.88,6.23,2.82,.17,BLUE if j%2 else RED)
        box(-3.24,0,.79,.12,1.31,.44,SLATE)
        box(-3.23,0,1.02,.09,2.36,.29,STONE)
        box(1.3,0,3,.95,1.26,.27,PAPER)
        for x in (-1.9,2):
            box(x,0,.025,.83,2.81,.8,SLATE)
        for x in (-.58,2):
            box(x,0,1.59,1.59,2.82,.9,GLASS)
        if j%2==0:
            box(1.2,-side*1.84,2.55,3.91,1.65,.11,RED)


def estive(k, art, enamel, herd, ground):
    for i,d in enumerate(range(3644,4750,26)):
        if 4310 <= d < 4371:
            continue
        animal(k,art,herd,ground,d,6.35+(i*3%8),i%4)
    for d,v,variant in ((4324,5.41,0),(4327,8.39,3),(4330,5.72,1),(4333,9.52,0),
                        (4336,7.74,2),(4342,5.65,3),(4348,6.39,0),(4351,10.98,0)):
        animal(k,art,herd,ground,d,v,variant)
    # Low courses of fieldstone under a deep slate roof.
    for d,v in ((3781,-14),(4143,17),(4346,-14),(4482,19),(4582,-15)):
        at,h = site(k,d,v)
        z = ground(d,v) - k.road.pos(d)[2]
        art.box(at(0,0,z-.9), (7,4.9,3.68), h,STONE)
        enamel.roof(at(0,0,z+2.78),7.4,5.4,1.88,h,lin(0x505c68))
        art.box(at(-3.55,.3,z),(.19,1.27,2.13),h,GLASS)
        art.box(at(2,.4,z+3.5),(.68,.68,1.81),h,STONE)
        for i in range(7):
            for n in (-1,1):
                art.box(at(-3.51,n*1.62,z+.35*i), (.08,1.5,.28), h,
                        lin(0x9e988d) if (i+n)%3==0 else lin(0x8a867e))
        for i in range(24):
            art.box(at(-11+i*.93,3.61,z-.5),(.94,.67,1.24+.14*math.sin(i)),h,STONE)


def animal(k,art,herd,ground,d,v,variant):
    at,_ = site(k,d,v)
    z = ground(d,v) - k.road.pos(d)[2]
    w = (1.25,1.53,1.55,1.2)[variant]
    high = (1.64,2.08,2.33,1.55)[variant]
    tile(herd,[at(0,x,z+y) for x,y in ((w,0),(-w,0),(-w,high),(w,high))],variant)
    shade(art,at,0,0,z+.029,.81*w)


def summit_house(k, art, enamel):
    # The Maison du Tourmalet hugs the opposite side of the saddle.
    at,h = site(k,10247,19)
    for j in range(16):
        a = -2.97 + .19*j
        for v,z,height,c in ((13,-1.47,5.25,STONE),(13.2,3.78,.39,PAPER),(13.1,4.15,.52,IRON)):
            art.box(at(v*math.cos(a), v*math.sin(a),z), (1.26,2.68,height), h+a, c)
        if j%4!=1:
            enamel.box(at(13.72*math.cos(a),13.72*math.sin(a),.38),(.12,2,2.97),h+a, GLASS)
    enamel.tube(at(0,0,3.91),13.42,13.42,.39,SLATE,IRON,28,cap=lin(0x65933a))
    for j in range(8):
        a,b = j*math.pi/16,(j+1)*math.pi/16
        enamel.tube(at(0,-1,4.26+5.5*math.sin(a)), 7.2*math.cos(a), 7.2*math.cos(b),
                    5.5*(math.sin(b)-math.sin(a)),IRON,lin(0xa4bdcf),24)
        for i in range(12):
            def rib(t):
                return at(7.24*math.cos(t)*math.cos(i*math.pi/6),-1+7.24*math.cos(t)*math.sin(i*math.pi/6),4.26+5.55*math.sin(t))
            beam(enamel,rib(a),rib(b),.115,PAPER)
