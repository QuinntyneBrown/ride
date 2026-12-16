"""Fixed landmarks for the Wicklow Gap. Use the same route tangents as the road."""
import math

from arenberg import beam
from iten_landmarks import site
from worldkit import lin


def hollywood(k, art):
    # Four bays, limewash, sash windows and the forge porch of Hollywood Upper.
    centre, h = site(k, 174, 12)
    angle = -.63
    h += angle
    def at(x, y, z):
        return centre(x*math.cos(angle)-y*math.sin(angle),
                      y*math.cos(angle)+x*math.sin(angle), z)

    lime, slate, pot, glass, red = map(lin, (0xF8E9CA, 0x465460, 0xAB5840, 0x203845, 0xB03827))
    art.box(at(0, 0, -1), (13, 5.5, 4.9), h, lime)
    art.roof(at(0, 0, 3.9), 13, 5.5, 2.15, h, slate)
    for x in (-5.6, 1):
        art.box(at(x, 0, 5), (.85, .87, 1.88), h, lime)
        art.box(at(x, 0, 6.84), (.98, .99, .15), h, slate)
        for dx in (-.18, .18):
            art.tube(at(x+dx, 0, 6.98), .13, .12, .38, pot, pot, 7, cap=slate)
    for x in (-5, 1.2, 4.6):
        art.box(at(x, -2.78, 1.52), (1.33, .10, 1.60), h, glass)
        art.box(at(x, -2.86, 1.42), (1.64, .29, .11), h, slate)
        art.box(at(x, -2.86, 2.31), (1.35, .08, .08), h, lime)
        art.box(at(x, -2.86, 1.55), (.07, .08, 1.56), h, lime)
    art.box(at(-2, -3.4, -.5), (2.5, 1.5, 3.54), h, lime)
    art.roof(at(-2, -3.4, 3), 1.5, 2.5, .7, h+math.pi/2, slate)
    art.box(at(-2, -4.2, .64), (1.25, .13, 2.16), h, red)
    for s in (-1, 1):
        art.box(at(-6.53, s*1.4, 1.55), (.1, 1, 1.48), h, glass)
        art.box(at(-6.6, s*1.4, 2.26), (.1, 1.02, .08), h, lime)

    # The outline of the old forge around the first window.
    def arch(a,r):
        return at(-5+r*math.cos(a), -2.92, 2.29+r*math.sin(a))

    for j in range(15):
        a, b = (j-2)*math.pi/11, (j-1)*math.pi/11
        tint = slate if j%2 else lin(0x948C81)
        art.face((arch(a,1.02),arch(a,1.27),arch(b,1.27),arch(b,1.02)), (tint,)*4)


def intake(k, art):
    # The access truss ends at a separate cylinder rising out of the water.
    at, h = site(k, 8680, 90)
    wet, stone, iron, rail = map(lin, (0x434946, 0xBCB8AA, 0x344B50, 0xCCD6CB))
    art.tube(at(109, 0, -7), 6.1, 5.7, 11.2, wet, stone, 24, cap=stone)
    for height, radius in ((-4.8, 6.2), (3.6, 6.4), (4.45, 6.4)):
        art.tube(at(109, 0, height), radius, radius, .36, iron, stone, 24, cap=stone)
    art.box(at(109, 0, 4.72), (6, 4.7, 2.54), h, stone)
    art.box(at(109, 0, 7.25), (6.5, 5.3, .33), h, iron)
    art.box(at(109, -2.38, 5.4), (4.7, .15, 1.03), h, iron)
    def lip(angle, height):
        return at(109+6*math.cos(angle), 6*math.sin(angle), height)

    for j in range(24):
        a = j*math.tau/24
        beam(art, lip(a, 4.8), lip(a, 6), .1, rail)
        beam(art, lip(a, 6), lip(a+math.tau/24, 6), .11, rail)
    art.box(at(146, 0, 2.84), (62, 3.85, .33), h, iron)
    for side in (-1, 1):
        for z in (0, 3.3, 4.34):
            art.box(at(146, side*1.82, z), (62, .28, .22), h, rail)
        for i in range(16):
            x, v = 115+i*3.875, side*1.82
            beam(art, at(x, v, .1), at(x, v, 4.34), .21, iron)
            beam(art, at(x, v, i%2*3.12), at(x+3.875, v, (1-i%2)*3.12), .23, rail)
    for x in (135, 156, 176):
        art.box(at(x, 0, -8), (2, 4, 8.18), h, stone)


def glendalough(k, art, base):
    """A stepped round tower, the belfry on the gable and the enclosure."""
    at, h = site(k, 14951, -55)
    dark, slate, schist, trim, moss = map(lin, (0x262528, 0x505253, 0x82786A, 0xCEC2AA, 0x8D8C63))

    def box(x, y, z, dx, dy, dz, tint):
        art.box(at(x, y, z+base), (dx, dy, dz), h, tint)

    def cap_and_openings(x, y, z, radius):
        for i in range(4):
            a = i*math.pi/2
            window = at(x+radius*math.cos(a), y+radius*math.sin(a), base+z-radius)
            art.box(window, (.09, .34*radius, .68*radius), h+a, dark)
        art.tube(at(x, y, base+z), radius+.12, radius+.12, .22, dark, trim, 16)
        art.tube(at(x, y, base+z+.22), radius+.13, .04, 2.16*radius, slate, schist, 16)

    art.tube(at(0, 0, base-.5), 2.82, 2.58, .9, slate, trim, 16)
    for j in range(26):
        radius = 2.42-.012*j
        tint = trim if j in (7, 13, 19, 25) else schist
        art.tube(at(0, 0, base+j), radius, radius-.012, 1, schist, tint, 16)
    cap_and_openings(0, 0, 26, 2.12)
    box(-2.38, 0, 3.5, .14, .87, 1.65, dark)
    def voussoir(a, r):
        return at(-2.47, r*math.cos(a), base+5.1+r*math.sin(a))

    for j in range(10):
        a, b = math.pi*j/10, math.pi*(j+1)/10
        art.face((voussoir(a,.46), voussoir(a,.69), voussoir(b,.69), voussoir(b,.46)), (trim,)*4)
    for j, z in enumerate((8, 12, 16, 20)):
        a = (1, 2, -1, 0)[j]*math.pi/2
        r = 2.42-.012*z
        art.box(at(r*math.cos(a), r*math.sin(a), base+z), (.12, .44, .86), h+a, dark)

    at, h = site(k, 14951, -40)
    # The small round belfry rises from the roof of St Kevin's Church.
    box(-10, 10, -2, 10, 6, 6.5, schist)
    box(-10, 10, 4.42, 10.4, 6.3, .23, trim)
    art.roof(at(-10, 10, base+4.6), 10, 6, 4.8, h, slate)
    art.tube(at(-14, 10, base+5), 1.42, 1.11, 7.6, schist, trim, 14)
    cap_and_openings(-14, 10, 12.6, 1.12)
    box(-15.08, 10, .22, .15, 1.34, 2.65, dark)
    for i in range(9):
        x, y = -11+i*3.2, 3.5+1.3*math.sin(i*2.3)
        box(x, y, -1.1, .39, .84, 2.48, (trim, moss, schist)[i%3])
    box(6, 8, -.85, .52, .55, 4.23, trim)
    box(6, 8, 2.41, .53, 1.92, .4, trim)


def lookout(k, art, ground, elevation):
    oak, silver, dark, blue, cream = map(lin, (0x927455, 0xB6A28A, 0x574842, 0x26616E, 0xE6DBC4))
    # A low boardwalk bends twice on the way to the viewing deck.
    nodes = [(10149, 4), (10159, 7), (10161, 12), (10172, 14)]
    for (a, b), (d, v) in zip(nodes, nodes[1:]):
        n = math.ceil(math.hypot(d-a, v-b)/.32)
        turn = math.atan2(v-b, d-a)
        for i in range(n):
            t = (i+.5)/n
            x, y = a + (d-a)*t, b + (v-b)*t
            plank, h = site(k, x, y)
            z = ground(x, y)-elevation(x)+.45
            art.box(plank(0, 0, z), (.31, 1.94, .17), h+turn, (silver, oak, silver)[i%3])
            if i%5 == 0:
                for s in (-1, 1):
                    art.box(plank(-s*.78*math.sin(turn), s*.78*math.cos(turn), z-1.2), (.17,.17,1.3), h+turn, dark)
    at, h = site(k, 10172, 14)
    level = ground(10172, 14)-elevation(10172)+.6
    art.tube(at(0, 0, level-1.1), 3.05, 3.05, 1.17, dark, oak, 8, cap=silver)
    art.tube(at(0, 0, level), .78, .43, 1.03, dark, oak, 8, cap=dark)
    for s in (-1, 1):
        art.box(at(0, -1.64+s*.8, level), (.11, .12, 1.85), h, blue)
    art.box(at(0, -1.64, level+1.17), (.12, 2.1, 1.28), h, blue)
    art.box(at(-.079, -1.64, level+1.27), (.06, 1.94, .92), h, cream)
    for j in range(3):
        art.box(at(-.12, -1.35, level+1.44+j*.19), (.04, .88, .072), h, blue)


def boundaries(k, art):
    granite = [lin(c) for c in (0x737166, 0x88857B, 0x9D9688, 0x908F75)]
    red = lin(0xAD402B)
    for start, stop, gap in ((90, 440, 157), (6110, 6450, 6259), (14450,14600,14500)):
        for d in range(start, stop, 2):
            if abs(d-gap) < 2: continue
            at, h = site(k, d, -5)
            for row in range(3):
                art.box(at(0,0,row*.28-.49), (2.06,.9-.15*row,.34), h, granite[(d//2+row)%4])
            for u in (-.73,-.24,.24,.73):
                wobble = math.sin(d*17+u*6)
                art.box(at(u,0,.35+u*.05), (.47,.58,.19+.09*wobble), h+.14*wobble, granite[(d+int(6*u))%4])
        at, h = site(k, gap, -5)
        for side in (-1,1):
            art.box(at(1.82*side,0,-.65), (.38,.48,2.03), h, granite[3])
        for z in (-.2,.13,.46,.79,1.12):
            art.box(at(0,0,z), (3.5,.085,.073), h, red)
        beam(art,at(-1.62,0,-.2),at(1.62,0,1.12),.096,red)


def mining_valley(k, art, ground, elevation):
    # Glendasan. The Old Hero yard is downhill of the R756, the three
    # lobes of pale spoil at Foxrock on the opposite side.
    at, h = site(k, 12085, -13)
    stone = [lin(c) for c in (0x968D7E, 0x7A746D, 0xB3AC9E, 0x767364)]
    art.box(at(0,-2,-8), (24,13,7.5), h, stone[0], foot=.25)

    def rubble(x,y,turn,heights):
        for i, count in enumerate(heights):
            for j in range(count):
                offset = i + .2*(j%2)
                xx, yy = x+offset*math.cos(turn), y+offset*math.sin(turn)
                art.box(at(xx,yy,-.55+.48*j), (1.06,.85,.53),
                        h+turn+k.rng.uniform(-.075,.075), k.rng.choice(stone))

    # Roofless office with lintel, return wall, open yard and low enclosure.
    rubble(-3,0,0,[7,8,7,7,8,7,4,2])
    rubble(-3,-4,0,[4,5,5,5,4,3,2])
    rubble(-3,-3.5,math.pi/2,[7,6,0,0,6])
    art.box(at(-3,-1.15,2.2),(.93,3,.59),h,stone[2])
    rubble(3,-3,math.pi/2,[2,2,2,4,3,3,2,1])
    rubble(-9,-5,0,[3,2,1,2,1,1])
    rubble(-9,-4,math.pi/2,[2,2,1,1,2,2,2,1])
    for _ in range(38):
        x, y = k.rng.uniform(-11,11), k.rng.uniform(-8,4)
        art.box(at(x,y,-.65),(.57,.66,k.rng.uniform(.19,.73)), h+x, k.rng.choice(stone))

    for j in range(3):
        v = 25+j*20
        d = 12092+j*4
        heap, _ = site(k,d,v)
        z = ground(d,v)-elevation(d)
        for i in range(14):
            def point(t,r,dz):
                a = t*math.tau/14
                return heap(12*r*math.cos(a), 9*r*math.sin(a), z+dz)
            art.face((point(i,1.2,-3), point(i+1,1.2,-3), point(i+1,.24,4), point(i,.24,4)),
                     (stone[1],stone[1],stone[2],stone[2]))
            art.face((point(i,.24,4),point(i+1,.24,4),heap(0,0,z+4.35)), (stone[2],)*3)
        for _ in range(24):
            x, y = k.rng.uniform(-7,7), k.rng.uniform(-10,-6)
            art.box(heap(x,y,z-4), (1.55,1.6,k.rng.uniform(2.5,4.7)), h+x, k.rng.choice(stone))


def pilgrim_posts(k, art, ground, elevation):
    # St Kevin's Way crosses the mountain road in several places.
    wood, gold = lin(0x292621), lin(0xFFB918)
    for d, v in ((151,-4.1),(603,4),(3035,-4.6),(6273,4.3),(10158,4.25),(12067,-4.4),(14889,4.4)):
        at, h = site(k,d,v)
        base = ground(d,v)-elevation(d)
        art.box(at(0,0,base-.45), (.22,.27,1.96), h, wood)
        def mark(x,y):
            return at(-.114,x,base+1.15+y)

        art.face((mark(-.10,.10),mark(0,.28),mark(.1,.10)),(gold,)*3)
        art.box(at(-.119,0,base+1.11),(.02,.05,.17),h,gold)
        art.box(at(-.12,-.08,base+.67),(.02,.021,.29),h,gold)
        art.face((mark(-.062,-.47),mark(.024,-.24),mark(.086,-.47)),(gold,)*3)
        art.box(at(-.126,.024,base+.925),(.02,.056,.059),h,gold)


def hummock(art, x, y, z, radius, rng):
    # A raised lip of moss. Small seed heads stand above the sedge.
    peat, moss, grass, seed = map(lin,(0x382920,0x888134,0xB7A155,0xFFFBE2))
    art.tube((x,y,z-.68), 1.8*radius, .55*radius, .89, peat, moss, 7, cap=moss)
    for i in range(3):
        a = i*math.tau/3
        u, v = x+math.cos(a)*.18, y+math.sin(a)*.18
        tip = z+rng.uniform(.52,.72)
        art.face(((x,y-.03,z+.19),(u,v,tip),(x,y+.03,z+.19)),(moss,grass,moss))
        art.tube((u,v,tip-.02), .042, .061, .103, seed, seed, 5, cap=seed)
