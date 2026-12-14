"""O’Connell Street on parade day, from the Luas tracks to the Liffey."""
import math
from arenberg import beam
from iten_landmarks import site,pictured,picture
from worldkit import Painted,lin

PROFILE=[[0, 8], [2125.0, 11.2527], [2375.0, 12.1754], [3500.0, 10.6575], [3750.0, 11.5801], [4687.5, 10.3152], [4937.5, 11.2378], [5875.0, 9.9729], [6125.0, 10.8956], [6875.0, 9.8836], [7125.0, 10.8063], [7875.0, 9.7943], [8125.0, 10.717], [8687.5, 9.958], [8937.5, 10.8807], [9500.0, 10.1217], [9750.0, 11.0444], [12006.25, 8.0]]

def elevation(d):
    for (a,z),(b,y) in zip(PROFILE,PROFILE[1:]):
        if d<=b:return z+(y-z)*max(0,(d-a)/(b-a))
    return PROFILE[-1][1]

def heading(d):return .082*math.sin(d/730)+.033*math.sin(d/245)

def route(course,theme,bc):
    stages=bc.stages(course['plan']);length=stages[-1]['to'];rows=[];x=y=0
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;h=heading(d)
        rows.append(dict(d=d,x=x,y=y,z=elevation(d),h=h,k=heading(d+.5)-heading(d-.5),g=100*(elevation(d+.5)-elevation(d-.5))))
        x+=bc.STEP*math.cos(heading(d+.5*bc.STEP));y+=bc.STEP*math.sin(heading(d+.5*bc.STEP))
    return rows,stages,length,sum((s['to']-s['from'])*s['level'] for s in stages)/length,1

def road(r,st,length,col,bc):
    pavement=bc.Builder('DublinWetRoad','terrain');pavement.colours=[];pavement.uvs=[]
    for i,p in enumerate(r.s[:-1]):
        picture(pavement,(r.at(i,-9,.025),r.at(i+1,-9,.025),r.at(i+1,9,.025),r.at(i,9,.025)),((0,p['d']/7),(0,r.s[i+1]['d']/7),(1,r.s[i+1]['d']/7),(1,p['d']/7)))
    pavement.build(col)

def crossing(d):
    return 11755 <= d <= 11825


def bridge_lamp(art, at, x, y):
    gold = lin(0xDEB75C)
    art.tube(at(x, y, 1.18), .266, .171, .86, IRON, DARK, 9)
    art.tube(at(x, y, 2.04), .142, .093, 2.65, DARK, IRON, 8)
    for z in (2, 2.34, 3.71, 4.13, 4.61):
        art.tube(at(x, y, z), .184, .151, .098, IRON, gold, 8)
    for n in (-1, 0, 1):
        u = x+1.08*n
        z = 4.67-.66*abs(n)
        if n:
            beam(art, at(x, y, 3.43), at(u, y, z), .138, IRON)
            beam(art, at(x, y, 4.13), at(u, y, z), .073, IRON)
        art.tube(at(u, y, z), .175, .347, .23, DARK, IRON, 8)
        art.tube(at(u, y, z+.23), .346, .447, .78, PALE, lin(0xFFF6C9), 8)
        art.tube(at(u, y, z+1.01), .53, .12, .21, DARK, IRON, 8)
        art.tube(at(u, y, z+1.22), .119, .031, .33, IRON, gold, 8)
        for j in (-1, 1):
            beam(art, at(u+.34*j, y, z+.2), at(u+.421*j, y, z+1.04), .048, IRON)


def liffey(k, art):
    """O'Connell's limestone parapets frame an upstream view."""
    at, h = site(k, 11790)
    for side in (-1, 1):
        v = side*10.94
        art.box(at(0, side*9.9, -1.63), (72, 3.21, 1.71), h, GRANITE)
        for z, height in ((.14, .24), (1.13, .17)):
            art.box(at(0, v, z), (72, .63, height), h, PALE)
        for i in range(-36, 37):
            if abs(i) % 22 == 13 or abs(i) == 35:
                art.box(at(i, v, .13), (1.51, 1.42, 1.28), h, EDGE)
                bridge_lamp(art, at, i, v)
            elif i % 5 == 0:
                art.box(at(i, v, .17), (.62, .67, 1.05), h, PALE)
            else:
                art.tube(at(i, v, .36), .19, .289, .36, GRANITE, PALE, 8)
                art.tube(at(i, v, .72), .289, .113, .43, PALE, GRANITE, 8)
        # Quays run at right angles to the route, with shopfronts on each bank.
        x = side*34.3
        for bank in (-1, 1):
            art.box(at(x+side*8, bank*81, -5.6), (16.6, 140, 5.61), h, IRON)
            art.box(at(x, bank*81, -.38), (.64, 140, .69), h, EDGE)
            art.box(at(x, bank*81, 1.16), (.12, 140, .12), h, IRON)
            # Return the corner shops along both quays.
            picture(k.B['DublinShops'], [at(x+side*10.6, bank*(18+v), z) for v, z in
                    ((-4.78, .12), (4.78, .12), (4.78, 14.7), (-4.78, 14.7))],
                    ((.25, 0), (.5, 0), (.5, 1), (.25, 1)))
        for i in range(-10, 11):
            y = 14.56*i
            if abs(i) < 2:
                continue
            top = 12.1+(i*11)%6
            frame = side*45
            art.box(at(frame+side*5.2, y, -.23), (10.32, 14.62, top), h, GRANITE)
            tile = ((i+side)%4)*.25
            picture(k.B['DublinShops'], [at(frame, y+v, z) for v, z in
                    ((-7.31, .03), (7.31, .03), (7.31, top), (-7.31, top))],
                    ((tile, 0), (tile+.25, 0), (tile+.25, 1), (tile, 1)))
            art.box(at(frame+side*2, y, top-.26), (4.61, 14.7, .42), h, EDGE)
            for q in (-3, 4):
                art.box(at(frame+side*2, y+q, top-.21), (1.17, 1.51, 1.32), h, IRON)
            if i % 2 == 0:
                lamp(art, at, x+side*1.56, y)
        for i in range(-7, 8):
            y = i*16
            if not i:
                continue
            tile = (0, 1) if i%2 else (1, 0)
            picture(k.B['LiffeySpectators'], [at(x+side, y+b, z) for b, z in
                    ((-4.5, .1), (4.5, .1), (4.5, 2.46), (-4.5, 2.46))],
                    ((tile[0], 0), (tile[1], 0), (tile[1], 1), (tile[0], 1)))
        for n in range(-140, 141, 6):
            if abs(n)>11:
                art.box(at(x, n, .19), (.345, .37, 1.01), h, IRON)
        for i in range(3):
            start = 15.5+6.17*i
            picture(k.B['LiffeySpectators'], [at(side*(u+start), -9.92+i*.15, z) for u, z in
                    ((0, .17), (6.21, .17), (6.21, 2.36), (0, 2.36))],
                    ((0, 0), (1, 0), (1, 1), (0, 1)))
        for u in (19, 27):
            beam(art, at(side*u, -9.98, .17), at(side*u, -9.98, 4.23), .062, IRON)
            for n in range(3):
                a = side*(u+.92*n)
                b = side*(u+.92*(n+1))
                ink(k, (at(a,-9.98,4.16), at(b,-10.09,4.16),
                        at(b,-10.09,2.78), at(a,-9.98,2.78)), (EMERALD, WHITE, ORANGE)[n])

    # Distant terraces and a small church spire close the upstream view.
    for j in range(-4, 5):
        rise = 13.34+(j*7)%6
        art.box(at(j*14, -153, -1), (14.1, 10.1, rise), h, GRANITE)
        u = j%4/4
        picture(k.B['DublinShops'], [at(j*14+dx, -147.72, z) for dx, z in
                ((-7, -.7), (7, -.7), (7, rise), (-7, rise))],
                ((u,0), (u+.25,0), (u+.25,1), (u,1)))
    art.box(at(-18, -160, -.3), (7, 7, 21), h, IRON)
    art.tube(at(-18, -160, 20.7), 4.72, .148, 15.78, DARK, GRANITE, 8)

    # The north bank has a timber boardwalk cantilevered over the water.
    art.box(at(-32.87, -53, -.46), (3, 83, .48), h, lin(0x8A6946))
    for y in range(-93, -10, 3):
        beam(art, at(-34, y, -2.51), at(-31.5, y, -.39), .234, DARK)
        beam(art, at(-31.5, y, -.21), at(-31.34, y, 1.23), .12, IRON)
    for z in (.61, 1.17):
        art.box(at(-31.43, -53, z), (.11, 83, .11), h, STEEL)

    # Broken bands of sky and dark reflections from the two walls. The
    # river sits below road level to let the arches clear the launch.
    def ripple(x, y, length, width, depth, tint):
        ink(k, (at(x, y, depth), at(x+.42, y+length, depth),
                at(x+width, y+length+.24, depth), at(x+width+.23, y, depth)), tint)
    for j in range(-17, 17):
        tint = DEEP if abs(j) > 12 else WATER
        ripple(j*2.04, -154, 300, 2.56, -3.31, tint)
    for n in range(2100):
        x = 33.7*math.sin(n*6.57)
        y = -11.6-(n*3.67)%119
        tint = (SHADE, WATER, TIDE, SILVER, DEEP)[n%5]
        ripple(x, y, .16+.15*math.sin(n), 1.3+.91*math.sin(n*.754), -3.22+n%7*.005, tint)
    for x in range(-33, 34):
        if x%2 == 0:
            ripple(x, -75.3, 7.63, 2.16, -3.161, DEEP)
    # Ha'penny Bridge. Single elliptical arch and three overhead lamp gates.
    def rise(u):
        return .73 + 4.58*(1-(u/34)**2)
    for j in range(-34, 34):
        for v in (-73, -70):
            for z, w in ((-.71, .32), (.024, .14), (1.26, .103)):
                ink(k, (at(j, v, rise(j)+z), at(j+1, v, rise(j+1)+z),
                        at(j+1, v, rise(j+1)+z+w), at(j, v, rise(j)+z+w)), WHITE)
            beam(art, at(j, v, rise(j)-.55), at(j, v, rise(j)+1.32), .098, PALE)
        level = rise(j)
        art.box(at(j+.5, -71.5, level-.31), (1.02, 3.11, .28), h, GRANITE)
    for x in (-17, 0, 17):
        z = rise(x)
        for v in (-73, -70):
            beam(art, at(x, v, z+.79), at(x, v, z+3.55), .183, PALE)
            beam(art, at(x, v, z+3.55), at(x, -71.5, z+4.63), .171, PALE)
        art.tube(at(x, -71.5, z+3.59), .206, .34, .74, PALE, PALE, 8, cap=DARK)
    launch(k, art, at, h)


def launch(k, art, at, h):
    """Low, glass-topped sightseeing launch, turning across the channel."""
    angle = -.41
    def pt(u, v, z):
        return at(-6.7+u*math.cos(angle)-v*math.sin(angle),
                  -36.5+u*math.sin(angle)+v*math.cos(angle), -3.18+z)
    for sign in (-1, 1):
        a, b = sign*1.86, sign*1.49
        ink(k, (pt(-7.41, a, .02), pt(7.41, a, .02), pt(7.41, a, 1.11), pt(-7.41, a, 1.11)), BARGE)
        for end in (-1, 1):
            ink(k, (pt(end*7.4, a, .02), pt(end*8.74, 0, .02),
                    pt(end*9.26, 0, 1.13), pt(end*7.4, a, 1.13)), BARGE)
        ink(k, (pt(-6.14, a, 1.08), pt(6.14, a, 1.08),
                pt(5.87, b, 2.21), pt(-5.87, b, 2.21)), INK)
        for j in range(-6, 7):
            beam(art, pt(j, a, 1.08), pt(j*.96, b, 2.22), .082, PALE)
            beam(art, pt(j*.96, b, 2.22), pt(j*.96, 0, 2.37), .095, PALE)
        ink(k, (pt(-5.87, b, 2.22), pt(5.87, b, 2.22),
                pt(5.87, 0, 2.36), pt(-5.87, 0, 2.36)), SHADE)
        ink(k, (pt(-5.91, b, 2.17), pt(5.91, b, 2.17),
                pt(5.91, b, 2.42), pt(-5.91, b, 2.42)), BARGE)
        for n in (-4, -1, 2, 5):
            art.tube(pt(n, sign*1.88, .18), .138, .14, .64, DARK, IRON, 6)
    art.box(pt(0, 0, .88), (14.88, 3.75, .22), h+angle, PALE)
    for j in range(12):
        x, y = -6+j, 2.5+.76*math.sin(j)
        ink(k, (pt(x, y, .012), pt(x+1.4, y, .012), pt(x+1.9, y+.21, .012),
                pt(x+.2, y+.23, .012)), COPPER if j%2 else RUBY)


def land(r,col,theme,bc):
    m=bc.Builder('DublinGround','terrain');m.colours=[];prev=None
    for i in range(0,len(r.s),2):
        d=r.s[i]['d'];z=elevation(d);river=crossing(d)
        row=[r.at(i,v,(-5.8 if river else -.08)) for v in (-860,-32,-10,10,32,860)]
        if prev:
            for a,b,c,e in zip(prev,prev[1:],row[1:],row):
                m.quad(a,e,c,b);m.colours.extend((lin(0x536A73 if river else 0x959590),)*4)
        prev=row
    return m.build(col),lambda x,y:elevation(r.s[r.tree.find((x,y,0))[1]]['d'])-.08

# The order matches the ink swatches in LiffeyParade. Keep every cloth
# double-sided and batch its faces with the portico atlas.
EMERALD, WHITE, ORANGE, INK, GOLD, MINT, SILVER, CHROME, SHADE, COPPER, RUBY, AZURE, PORTLAND, SUN = range(2, 16)
DEEP, WATER, TIDE, BARGE = range(16, 20)
GRANITE, EDGE, IRON, DARK, STEEL, PALE = map(lin, (
    0xA9A9A8, 0xDBD4C9, 0x3A4448, 0x202E37, 0xADBCC0, 0xF6EBD8))
STATIONS = (120, 2180, 4290, 6580, 8710, 11790)


def ink(k, points, swatch):
    picture(k.B['PostOffice'], points, ((swatch, .5),) * 4)


def bunting(k, art, at):
    """Low point of each pennant follows the same sag as the cord."""
    def point(v, drop=0):
        return at(0, v, 8.08 + .006 * v * v - drop)
    for n in range(-10, 11):
        a, b = point(n-.5), point(n+.5)
        beam(art, a, b, .031, DARK)
        ink(k, (a, b, point(n+.13, .96), point(n-.07, .96)),
            (EMERALD, WHITE, ORANGE)[(n+10) % 3])


def colours(k, art, at, x, side, height, width, shamrock):
    """Three equal tricolour panels or gold-edged festival silk."""
    edge = side*8.05
    beam(art, at(x, edge, .16), at(x, edge, height+.16), .07, DARK)
    art.tube(at(x, edge, height+.14), .095, .065, .19, PALE, PALE, 6, cap=EDGE)

    def flag(s, t, front=0):
        u = x + .32*s + .126*math.sin(2*math.pi*s) + front
        return at(u, edge - side*s*width,
                  height + .18*math.sin(5*s) - t*width*.5)
    for i in range(6):
        start, end = i/6, (i+1)/6
        col = (EMERALD, WHITE, ORANGE)[i//2]
        ink(k, (flag(start, 0), flag(end, 0), flag(end, 1), flag(start, 1)),
            EMERALD if shamrock else col)
        if shamrock:
            ink(k, (flag(start, .91, -.022), flag(end, .91, -.022),
                    flag(end, 1, -.022), flag(start, 1, -.022)), GOLD)
    if not shamrock:
        return

    # Each of the three heart-shaped leaves has a small notch.
    for a in (-1.29, 0, 1.29):
        def leaf(t):
            r = .126*(1 + .23*math.sin(t)**2)
            s = r*math.sin(t)
            lift = .186 + r*math.cos(t) - .041*math.cos(t)**13
            return flag(.5 + (s*math.cos(a)+lift*math.sin(a))*.5,
                        .47 + s*math.sin(a)-lift*math.cos(a), -.112)
        hub = flag(.5, .47, -.112)
        for i in range(0, 16, 2):
            ink(k, (hub, leaf(i*math.pi/8), leaf((i+1)*math.pi/8),
                    leaf((i+2)*math.pi/8)), WHITE)
    ink(k, (flag(.48, .45, -.1), flag(.51, .45, -.1),
            flag(.57, .81, -.1), flag(.54, .82, -.1)), WHITE)


def tubs(art, at, h):
    """March planting. Tilted spears of foliage and the first daffodils."""
    for n in range(3):
        u = -5.8+n*2.35
        art.box(at(u, 6.09, .17), (2.3, 1.27, .54), h, IRON)
        art.box(at(u, 6.09, .69), (2.34, 1.31, .054), h, STEEL)
        art.box(at(u, 6.09, .75), (2.23, 1.16, .04), h, DARK)
        for i in range(34):
            angle = i*2.39+n*3
            x = u + .88*math.cos(angle)
            y = 6.09 + .41*math.sin(angle*2.2)
            z = .89 + .23*(.5+.49*math.sin(angle))
            tint = lin((0x76A442, 0x417D39, 0xA7AC44)[i%3])
            for sign in (-1, 1):
                art.face((at(x-.15*sign, y-.06, .77), at(x+.15*sign, y+.06, .77),
                          at(x+.17*sign, y+.22*sign, z)), (DARK, tint, tint))
            if i % 3 == 0:
                art.tube(at(x, y, z-.06), .058, .105, .128, lin(0xFFA22C), lin(0xFFFF58), 5,
                         cap=lin(0xFFD936))


def lamp(art, at, x, v):
    """A slim three-rod reflector over the paved island."""
    art.tube(at(x, v, .14), .119, .076, 5.07, IRON, STEEL, 6)
    art.tube(at(x, v, 5.2), .09, .275, .58, DARK, IRON, 7)
    for a in (0, 2.094, 4.189):
        dx, dy = math.cos(a), math.sin(a)
        beam(art, at(x+.24*dx, v+.24*dy, 5.68),
             at(x+.65*dx, v+.65*dy, 6.61), .049, IRON)
    art.tube(at(x, v, 6.56), .67, .82, .11, EDGE, IRON, 10, cap=IRON)
    art.tube(at(x, v, 5.76), .19, .115, .096, PALE, PALE, 7, cap=PALE)


def march_plane(art, at, side, phase):
    """Bare forked limbs and small olive buds open up the shop windows."""
    bark, tip, bud = map(lin, (0x695B50, 0x837566, 0x94935A))
    v = side * 12.5
    art.tube(at(5, v, .14), .25, .12, 3.13, bark, tip, 6)
    for n in range(4):
        a = n*1.59 + phase
        x, y = math.cos(a), math.sin(a)
        elbow = at(5+x*1.16, v+y*1.17, 4.68+.33*x)
        beam(art, at(5, v, 2.72), elbow, .153, bark)
        for j in (-1, 1):
            b = at(5+x*2.12-j*.95*y, v+y*2.07+j*.87*x, 6.57+.63*y+j*.53)
            beam(art, elbow, b, .078, tip)
            c = (b[0]-.61*j*x, b[1]-.73*j*y, b[2]+1.05)
            beam(art, b, c, .041, bark)
            for q in (-1, 1):
                beam(art, c, (c[0]+q*.31, c[1]+.35*y, c[2]+.36), .027, tip)
            beam(art, b, (b[0]+.54*y, b[1]-.45*x, b[2]+.49), .055, bud)


def rails(k, art, at, side, j):
    """Portable crowd fencing. Leave an opening at each cross street."""
    v = 8.36 * side
    for x in (-9.5, -4.75, 0, 4.75):
        if x == 0 and j % 6 == 0:
            continue
        beam(art, at(x, v, 1.24), at(x+4.73, v, 1.24), .061, STEEL)
        beam(art, at(x, v, .35), at(x+4.73, v, .35), .047, IRON)
        for u in (x, x+2.36):
            beam(art, at(u, v, .19), at(u, v, 1.23), .055, STEEL)
            beam(art, at(u, v-.25, .1), at(u, v+.25, .1), .074, IRON)
        if j % 3 or x == -9.5:
            def panel(a, b, c, e, swatch, offset=.052):
                y = v - side*offset
                ink(k, (at(x+a, y, c), at(x+b, y, c), at(x+b, y, e),
                        at(x+a, y, e)), swatch)
            panel(.06, 4.68, .39, 1.17, EMERALD if j % 2 else INK)
            panel(.06, 4.68, .44, .51, MINT if j % 2 else GOLD, .08)
            for n in range(3):
                panel(.16+n*.24, .37+n*.24, .59, 1.08, (EMERALD, WHITE, ORANGE)[n], .09)
        else:
            for n in range(1, 10):
                a = x + .475*n
                beam(art, at(a, v, .34), at(a, v, 1.22), .036, STEEL)


def spire(k, art):
    at, h = site(k, 2198, 5.99)
    art.tube(at(0, 0, .034), 3.39, 3.32, .183, IRON, EDGE, 36, cap=EDGE)
    art.tube(at(0, 0, .217), 2.88, 2.88, .04, DARK, DARK, 36, cap=lin(0xB48A55))

    def spiral(i, offset):
        angle = i*math.pi/18
        radius = 1.52*math.exp(.0052*i) + offset
        return at(radius*math.cos(angle), radius*math.sin(angle), .274)
    for i in range(117):
        art.face([spiral(i, 0), spiral(i, .055), spiral(i+1, .055), spiral(i+1, 0)],
                 (lin(0x704533),)*4)

    # A continuous cone. Angular bands catch cool sky, warm shopfronts
    # and white glare. Split just the etched ten metres into small facets.
    def point(i, z):
        radius = 1.5 - 1.425*(z/120)
        a = i*math.pi/24 + h
        return at(radius*math.cos(a), radius*math.sin(a), z+.255)
    finish = (SHADE, SILVER, WHITE, CHROME, CHROME, WHITE,
              SILVER, SILVER, COPPER, SHADE, SILVER, SILVER)
    for i in range(48):
        swatch = finish[i % len(finish)]
        def panel(z, top, chip):
            ink(k, (point(i, z), point(i+1, z), point(i+1, top), point(i, top)), chip)
        for n in range(61):
            chip = swatch
            if math.sin(i*3.8+n*1.45) + math.cos(n*.87-i*1.22) > 1.15:
                chip = SHADE if n % 4 else COPPER
            panel(n*10/61, (n+1)*10/61, chip)
        panel(10, 120, swatch)


def paving(k, art):
    """Leave a clear eight-metre corridor between the mall and the tramway."""
    for i, p in enumerate(k.s[:-1]):
        d = p['d']
        bridge = crossing(d)

        def strip(a, b, z, colour):
            art.face((k.road.at(i, a, z), k.road.at(i+1, a, z),
                      k.road.at(i+1, b, z), k.road.at(i, b, z)), (colour,)*4)

        strip(-7.12, -4.08, .055, lin(0x918E87))
        for rail in (-6.285, -4.85):
            strip(rail-.127, rail+.127, .079, DARK)
            strip(rail-.03, rail+.1, .111, lin(0xECF4FF))
        for side in (-1, 1):
            strip(side*8.47, side*(11 if bridge else 17.5), .191, GRANITE)
            strip(side*8.45, side*8.69, .211, EDGE)
            strip(side*3.84, side*3.99, .059, EDGE)

        if not bridge and i % 22 < 19:
            strip(4.19, 7.92, .148, EDGE)
            strip(4.43, 7.64, .17, lin(0xBAB5AC if i % 2 else 0xB0ADA8))
            strip(4.6, 4.86, .183, lin(0xA68179))
            if abs(d-120) < 102 or abs(d-2198) < 126:
                at, _ = site(k, d)
                for x in (0, 1, 2, 3):
                    art.face((at(x, 4.18, .195), at(x+.027, 4.18, .195),
                              at(x+.027, 7.91, .195), at(x, 7.91, .195)), (GRANITE,)*4)
        if not bridge and (i % 22 == 20 or i % 22 == 21):
            # Paired rows of white crossing studs at breaks in the mall.
            at, _ = site(k, d)
            for x in (-3.5, -2.5, -1.5, -.5, .5, 1.5, 2.5, 3.5):
                art.face((at(0, x-.14, .083), at(.19, x-.14, .083),
                          at(.19, x+.14, .083), at(0, x+.14, .083)), (EDGE,)*4)
        if i % 3 == 0:
            strip(-1.89, -1.73, .065, lin(0xE0DBCA))


def vertical_circle(k, at, x, y, z, r, colour, sideways=False, count=18):
    def edge(i):
        theta = math.tau*i/count
        a, b = r*math.cos(theta), r*math.sin(theta)
        return at(x if sideways else x+a, y+a if sideways else y, z+b)
    for i in range(0, count, 2):
        ink(k, (at(x, y, z), edge(i), edge(i+1), edge(i+2)), colour)


def general_post_office(k, art):
    """Five shaded bays under the portico and five ashlar bays per wing."""
    at, h = site(k, 4306, -23.8)
    stone = lin(0xE8D5B8)
    shade = lin(0x91816E)
    relief = lin(0xB9A28C)

    def slab(x, y, z, w, deep, height, tint):
        art.box(at(x, y, z), (w, deep, height), h, tint, .87)

    slab(0, -7.5, -.22, 65, 15, 14.14, stone)
    slab(0, 3.13, -.18, 66, 8.3, .34, GRANITE)
    slab(0, 6.43, .126, 65, .185, .074, PALE)
    for x in (-40, 40):
        slab(x, -11, -.18, 22.1, 8, 14, shade)
        picture(k.B['DublinShops'], [at(u, -6.97, z) for u, z in
                ((x-11, .1), (x+11, .1), (x+11, 13.87), (x-11, 13.87))],
                ((.25, 0), (.5, 0), (.5, 1), (.25, 1)))

    # Reuse the portico stone photograph in single-bay cuts. A narrow
    # shadow line and projecting sill separate the two upper floors.
    for n in range(-7, 8):
        x = n*4.29
        centre = abs(n) <= 2
        u = (3+n) if centre else (0 if n % 2 else 1)
        for z, top, lo, high in ((.18, 9.78, .012, .92), (9.8, 13.48, .54, .94)):
            # The two outer portico bays need arched openings as well.
            tile = 3 if centre and abs(n) == 2 and z < 1 else u
            picture(k.B['PostOffice'], [at(dx, .03, y) for dx, y in
                    ((x-2.145, z), (x+2.145, z), (x+2.145, top), (x-2.145, top))],
                    ((tile/7, lo), ((tile+1)/7, lo), ((tile+1)/7, high), (tile/7, high)))
        if centre:
            vertical_circle(k, at, x, .13, 10.06, .76, INK)
            slab(x-2.13, .12, .46, .64, .45, 10.63, stone)
        else:
            slab(x, .18, 9.67, 4.31, .38, .19, relief)
            slab(x, .18, 5.4, 4.31, .5, .24, PALE)
        for a in range(5):
            art.tube(at(x-1.73+a*.86, .18, 13.92), .135, .112, .96, shade, PALE, 6)
        if n % 2:
            slab(x-1.94, .12, 13.77, .55, .76, 1.23, PALE)
    for z, w, depth, thick, tint in (
        (13.21, 65.6, .96, .27, shade), (13.5, 65.8, 1.38, .44, stone),
        (14.87, 65.4, .84, .22, PALE)):
        slab(0, .05, z, w, depth, thick, tint)
    for n in range(3):
        slab(0, 3.79-.19*n, .15+n*.21, 25.3-.72*n, 7.74-.38*n, .222, stone)

    for n in range(6):
        x = (n-2.5)*4.29
        slab(x, 5.62, .76, 1.96, 1.96, .31, shade)
        for z, radius, top, height, tint in (
            (1.07, .98, .92, .21, PALE), (1.28, .85, .78, .23, relief),
            (1.51, .742, .623, 8.82, stone), (10.33, .68, .86, .29, PALE)):
            art.tube(at(x, 5.62, z), radius, top, height, relief, tint, 28, cap=tint)
        for j in range(14):
            def flute(edge, top):
                a = math.pi*edge/14
                r = .763-.115*top
                return at(x+r*math.cos(a), 5.62+r*math.sin(a), 1.51+8.82*top)
            ink(k, (flute(j, 0), flute(j+1, 0), flute(j+1, 1), flute(j, 1)),
                (PORTLAND, SUN, PORTLAND)[j//5])
        # Recessed fluting along the road-facing half of the taper.
        for groove in range(13):
            a = math.pi*groove/12
            def ridge(r, z):
                return at(x+r*math.cos(a), 5.62+r*math.sin(a), z)
            beam(art, ridge(.776, 1.6), ridge(.661, 10.32), .043, shade)
        slab(x, 5.62, 10.57, 1.9, 1.81, .51, PALE)
        for side in (-1, 1):
            for r, depth, colour in ((.329, 6.594, WHITE), (.185, 6.621, COPPER),
                                     (.078, 6.648, WHITE)):
                vertical_circle(k, at, x+side*.709, depth, 10.81, r, colour, count=12)

    for z, width, depth, height, tint in (
        (11, 24.1, 6.9, .48, stone), (11.48, 24.35, 7.04, .16, PALE),
        (11.64, 24.1, 6.9, .86, shade), (12.5, 24.47, 7.11, .18, PALE),
        (12.68, 24.37, 7, .38, relief), (13.05, 25.01, 7.39, .31, PALE)):
        slab(0, depth/2, z, width, depth, height, tint)
    for i in range(-30, 31):
        slab(i*.394, 7.02, 12.67, .217, .43, .36, PALE)
        if i % 2 == 0:
            vertical_circle(k, at, i*.394, 6.95, 12.07, .26, COPPER, count=8)
            vertical_circle(k, at, i*.394, 6.99, 12.07, .139, WHITE, count=8)
    art.face((at(12.38, 7.27, 13.32), at(-12.38, 7.27, 13.32), at(0, 7.27, 16.71)),
             (stone, stone, shade))
    for side in (-1, 1):
        for y, z, w, tint in ((7.32, 16.77, .43, PALE), (7.34, 16.31, .17, relief)):
            beam(art, at(0, y, z), at(side*12.38, y, z-3.38), w, tint)
        x = side*12.38
        art.face((at(x, 7.32, 13.35), at(0, 7.32, 16.81),
                  at(0, -.68, 16.81), at(x, -.68, 13.35)), (shade,)*4)

    for j in range(2):
        half = (11.69, 6.02, .24)
        z = (13.51, 15.04, 16.57)
        ink(k, (at(-half[j], 7.295, z[j]), at(half[j], 7.295, z[j]),
                at(half[j+1], 7.295, z[j+1]), at(-half[j+1], 7.295, z[j+1])), PORTLAND)
    # Three small draped silhouettes above the triangular pediment.
    for x in (-11.54, 0, 11.54):
        z = 16.71 if x == 0 else 13.53
        slab(x, 6.56, z, 1.15, 1.11, .72, PALE)
        art.tube(at(x, 6.56, z+.72), .391, .22, 1.17, shade, relief, 8)
        art.tube(at(x, 6.56, z+1.89), .21, .334, .67, relief, shade, 8, cap=relief)
        art.tube(at(x, 6.56, z+2.56), .197, .213, .42, shade, stone, 8, cap=stone)
        beam(art, at(x+.21, 6.56, z+2.44), at(x+.62, 6.64, z+1.74), .21, relief)
        beam(art, at(x-.23, 6.56, z+2.39), at(x-.52, 6.56, z+2.87), .19, relief)
    beam(art, at(0, 6.07, 14), at(0, 6.07, 23.14), .093, IRON)
    for i in range(9):
        def edge(n, drop):
            return at(-n*.72, 6.07-.28*math.sin(n), 22.99-.071*n+.16*math.sin(n)-drop)
        ink(k, (edge(i, 0), edge(i+1, 0), edge(i+1, 3.24), edge(i, 3.24)),
            (EMERALD, WHITE, ORANGE)[i//3])


def clerys(k, art):
    """A gilt two-sided clock projects beyond eleven double-height bays."""
    at, h = site(k, 4293, 17.48)
    art.box(at(0, 4.38, 0), (57.33, 8.76, 17.68), h, EDGE)
    for n in range(-5, 6):
        u = n*5.17
        for z, height in ((.21, 4.66), (5.27, 8.96), (15.09, 1.96)):
            art.box(at(u, -.19, z), (4.16, .41, height), h, DARK)
            for dx in (-1.22, 0, 1.22):
                art.box(at(u+dx, -.39, z+.14), (1.13, .08, height-.31), h, lin(0x567082))
        art.box(at(u, -.56, 9.32), (4.22, .46, .95), h, IRON)
        art.tube(at(u-2.58, -.36, 5.19), .46, .42, 8.91, GRANITE, PALE, 14)
        art.box(at(u-2.58, -.36, 14.09), (1.36, 1.3, .42), h, EDGE)
    for z in (4.87, 14.51, 17.19):
        art.box(at(0, -.41, z), (57.4, 1.51, .43), h, PALE)
    art.box(at(0, -2, 8.8), (1.05, 2.99, .26), h, DARK)
    art.box(at(0, -2.23, 7.81), (.68, 2.27, 2.32), h, DARK)
    art.tube(at(0, -2.23, 10.12), 1.08, .09, .72, IRON, DARK, 8)
    for side in (-1, 1):
        for x, r, colour in ((.35, 1.059, GOLD), (.38, .99, INK)):
            vertical_circle(k, at, x*side, -2.23, 8.93, r, colour, True, 24)
        def pointer(a, r):
            return at(side*.41, -2.23+math.sin(a)*r, 8.93+math.cos(a)*r)
        for i in range(12):
            a = i*math.pi/6
            beam(art, pointer(a, .79), pointer(a, .953), .087, lin(0xFACA50))
        for a, r in ((-.99*side, .53), (.98*side, .73)):
            beam(art, pointer(0, 0), pointer(a, r), .084, lin(0xFFCF5B))


def grandstand(k, art, d):
    at, h = site(k, d, 10.36)
    for j in range(4):
        top = .74+j*.67
        art.box(at(0, j*1.09, .12), (19.1, 1.1, top-.12), h, IRON)
        for side in (-1, 1):
            a = side*4.7
            v = j*1.09
            picture(k.B['LiffeySpectators'], [at(x, v, z) for x, z in (
                    (a-4.72, top), (a+4.72, top), (a+4.72, top+1.89), (a-4.72, top+1.89))],
                    ((0, 0), (1, 0), (1, 1), (0, 1)))
        ink(k, [at(x, j*1.09-.58, z) for x, z in
                ((-9.5, top-.29), (9.5, top-.29), (9.5, top), (-9.5, top))], EMERALD)
    for x in (-9.46, -4.73, 0, 4.73, 9.46):
        for y in (-.77, 4.05):
            beam(art, at(x, y, .17), at(x, y, 5.93), .094, STEEL)
        beam(art, at(x, -.77, 5.93), at(x, 4.05, 5.93), .108, STEEL)
        beam(art, at(x, -.77, 4.73), at(x, 1.14, 5.93), .093, STEEL)
    art.box(at(0, 1.63, 5.85), (19.78, 5.6, .28), h, IRON)
    for i in range(8):
        u = (i-4)*2.45
        ink(k, (at(u, -1.22, 5.41), at(u+2.45, -1.22, 5.41),
                at(u+2.45, -1.22, 6.18), at(u, -1.22, 6.18)),
            (EMERALD, EMERALD, WHITE, ORANGE)[i%4])
    # TV platform with tripod, lens shade and a small red tally lamp.
    art.box(at(11.64, .24, .15), (3.51, 3.16, 2.59), h, DARK)
    for x, y in ((-.6, -.33), (.6, -.33), (0, .5)):
        beam(art, at(11.64+x, y, 2.72), at(11.64, 0, 4.14), .084, STEEL)
    art.box(at(11.64, -.41, 4.06), (.83, 1.38, .67), h, IRON)
    art.box(at(11.64, -1.22, 4.17), (.61, .52, .47), h, DARK)
    art.box(at(11.64, -.1, 4.74), (.16, .19, .138), h, lin(0xF12616))


def scenery(k):
    art = Painted(k)
    facades = pictured(k, 'DublinShops')
    crowd = pictured(k, 'LiffeySpectators')
    pictured(k, 'PostOffice')
    statue = pictured(k, 'ConnellBronze')
    granite, bronze = GRANITE, lin(0x415349)
    paving(k, art)
    spire(k, art)
    liffey(k, art)
    general_post_office(k, art)
    clerys(k, art)
    grandstand(k, art, 6584)
    grandstand(k, art, 8716)

    for j, d in enumerate(range(-45, 12070, 19)):
        at, h = site(k, d)
        bridge = crossing(d)
        parade = any(abs(d-x) < 145 for x in STATIONS)
        if parade and not bridge:
            # Scattered pieces of paper cluster near the flag bearers.
            for n in range(68):
                x = 9.41*math.sin(j+n*5.44)
                y = 3.72*math.cos(j*1.16+n*3.189)
                a = .061*math.sin(n)
                b = .026*math.cos(n)
                ink(k, (at(x-a, y-b, .117), at(x+a, y+b, .117),
                        at(x+a-b, y+b+a, .117), at(x-a-b, y-b+a, .117)),
                    (MINT, WHITE, GOLD, EMERALD, ORANGE)[n % 5])
        for side in (-1, 1):
            if bridge or 11750 <= d <= 11831:
                continue
            plaza = (4257 < d < 4355 and side == -1) or (4257 < d < 4334 and side == 1)
            tv = side == 1 and (6564 < d < 6607 or 8690 < d < 8744)
            if not plaza:
                dep = 7+j%4
                height = 13+(j*7)%6
                art.box(at(0, side*(17.3+dep/2), -.13), (19.1, dep, height), h, granite)
                col = (j*7+side+j//3) % 4
                u = col/4
                picture(facades, [at(a, side*17.23, z) for a, z in (
                    (-9.5, .21), (9.5, .21), (9.5, height), (-9.5, height))],
                    ((u+.0008, 0), (u+.2492, 0), (u+.2492, 1), (u+.0008, 1)))
                art.box(at(0, side*17.2, height-.16), (19.1, .58, .36), h, EDGE)
                if j % 3:
                    art.box(at(-2, side*16.23, 3.47), (12.9, 2.08, .22), h, DARK)
                    ink(k, [at(x, side*15.17, z) for x, z in
                            ((-8.45, 3.31), (4.45, 3.31), (4.45, 3.71), (-8.45, 3.71))],
                        (INK, RUBY, EMERALD, AZURE)[col])
                if j % 4 < 2:
                    for dx in (-6, 6):
                        art.box(at(dx, side*19.5, height-.24), (1.47, 1.3, 1.76), h, IRON)
                        art.box(at(dx, side*19.5, height+1.5), (1.76, 1.5, .2), h, EDGE)

            if j % 2 == 0 and not (plaza or tv):
                lamp(art, at, 0, side*10.78)
            if j % 3 == 0 and abs(d-2198) > 16 and not (plaza or tv):
                march_plane(art, at, side, j)
            if parade or j % 3 == 0:
                for n in range(2 + int(parade)):
                    w = 8.7+.4*((j+n)%3)
                    u = -8+n*9.1 if n < 2 else -4.6
                    v = side*(8.99+.25*(j%2)+.89*(n//2))
                    tile = (1, 0) if (n+j)%2 else (0, 1)
                    top = 2.12 + (.48 if n == 2 else .12*(j%3))
                    picture(crowd, [at(a, v, z) for a, z in
                            ((u, .20), (u+w, .20), (u+w, top), (u, top))],
                            ((tile[0], 0), (tile[1], 0), (tile[1], 1), (tile[0], 1)))
            if parade:
                rails(k, art, at, side, j+side)
            if j % 4 == 0 and not (tv or plaza):
                art.tube(at(0, side*10.45, .21), .104, .076, 8.48, DARK, DARK, 7)
            if (j % 4 == 1 and not parade) or d == 126:
                colours(k, art, at, 1, side, 5.84, 3.48, side == 1)
        if bridge:
            continue
        if j % 4 == 0 and abs(d-2198) > 26 and not (4257 < d < 4355):
            bunting(k, art, at)
        if j % 4 == 0 and d < 11670 and not (4240 < d < 4354):
            beam(art, at(0, -5.47, 6.6), at(76, -5.47, 6.6), .025, IRON)
            beam(art, at(0, -5.47, 6.6), at(0, -10.45, 6.6), .051, IRON)
        if abs(d-120) < 95 or abs(d-2198) < 110:
            if abs(d-2198) > 8 and d != 126:
                lamp(art, at, 0, 5.22)
                art.tube(at(-1.55, 5.53, .18), .34, .34, .94, IRON, STEEL, 10, cap=DARK)
                art.tube(at(-1.55, 5.53, 1.13), .37, .37, .086, IRON, DARK, 10)
            if abs(d-120) < 95:
                tubs(art, at, h)
    for x in (135, 150, 178, 205, 2155, 2218, 2240):
        at, _ = site(k, x)
        for side in (-1, 1):
            colours(k, art, at, 0, side, 5.84, 3.28, side == 1 and x%3 != 0)
    # Freestanding bronze figure on a stepped drum above the bridge approach.
    at,h=site(k,11727,7.1)
    for z,rad,ht,tint in ((.14,2.65,.38,granite),(.52,2.24,.86,PALE),(1.38,1.59,3.12,granite),(4.5,1.83,.43,PALE)):
        art.tube(at(0,0,z),rad,rad*.91,ht,tint,tint,12,cap=tint)
    for dx,dy in ((.52,.87),(.97,-.24)):
        picture(statue,[at(dx*w,dy*w,z) for w,z in ((-1.07,4.94),(1.07,4.94),(1.07,8.88),(-1.07,8.88))],((0,0),(1,0),(1,1),(0,1)))
    # Winged figures around the lower drum break up the monument’s broad base.
    for j in range(4):
        a=math.tau*j/4+.5;x=1.61*math.cos(a);y=1.61*math.sin(a)
        art.tube(at(x,y,1.15),.38,.24,1.24,bronze,bronze,8)
        art.tube(at(x,y,2.36),.16,.15,.29,bronze,bronze,9,cap=bronze)
        for side in (-1,1):
            beam(art, at(x,y,1.91), at(x+.35*side-y*.35,y-.36*side+x*.15,3.23), .34, bronze)
    for j in range(24):
        a = math.tau*j/24
        x, y = 1.49*math.cos(a), 1.49*math.sin(a)
        art.tube(at(x,y,2.06),.21,.131,1.04,bronze,IRON,6)
        art.tube(at(x,y,3.1),.108,.116,.249,IRON,bronze,6,cap=bronze)
    return {'efforts':0}

THEME={'lay':route,'road_builder':road,'land_builder':land,'road_half_width':9,'terrain':{'sea':False},'land':{'mid':0x969899},'sky':[0xCAD1D1,0xB9C7CC,0xB4C5D2,0xABC1D1,0x91ACBF],'haze':0xBAC4C7,'light':[0xF2DFC4,1.34],'fill':[0xBFCFD7,0xA39E92],'sun_altitude':.57,'sun_azimuth':-.92}
