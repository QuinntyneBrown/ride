"""Sydney Harbour from Circular Quay to the north shore."""
import math
from arenberg import beam
from iten_landmarks import site,pictured,picture
from worldkit import Painted,lin

PROFILE=[[0, 24], [400.0, 17.9104], [600.0, 16.9455], [1000.0, 11.8959], [1200.0, 10.9311], [2000.0, 0.8318], [3050.0, 9.4165], [3850.0, -0.6828], [4250.0, 4.6676], [4450.0, 4.7428], [4650.0, 7.418], [5450.0, 1.4787], [6650.0, 11.2898], [7650.0, 27.2657], [8450.0, 21.3264], [8900.0, 27.3455], [9300.0, 30.6159], [10100.0, 24.6766], [10300.0, 26.3118], [10550.0, 30.3058], [10750.0, 31.941], [11000.0, 35.9349], [11400.0, 30.8853], [11650.0, 36.1793], [12450.0, 24.0]]

def elevation(d):
    for (a,z),(b,y) in zip(PROFILE,PROFILE[1:]):
        if d<=b:return z+(y-z)*max(0,(d-a)/(b-a))
    return PROFILE[-1][1]


def inlet(d, start, end, corner, drift=0):
    """Two quarter turns joined by a half turn. Drift sets the far bank's offset."""
    t = d - start
    mid = (end - start - drift) / 2
    if t < corner:
        return -math.pi / 2 * t / corner
    if t < end - start - corner:
        return math.pi / 2 * min(1, max(-1, (t - mid) / corner))
    return math.pi / 2 * (end - d) / corner


def heading(d):
    if d < 4580:
        return (.19*math.sin(d/283)+.08*math.sin(d/117))*max(0,min(1,(4580-d)/170))
    # Neither approach doubles back through the bike. The straight is shared
    # with the bridge, which the rider looks back at from the north bank.
    if 4640 <= d < 6310:
        return inlet(d, 4640, 6310, 96, 203)
    if 7170 <= d < 8050:
        return inlet(d, 7170, 8050, 108)
    if d < 8050:
        return 0
    if d < 8710:
        return math.pi * (d - 8050) / 660
    return math.pi + .17 * math.sin((d - 8710) / 320) * min(1, (d - 8710) / 470)


def route(course,theme,bc):
    stages=bc.stages(course['plan']);length=stages[-1]['to'];rows=[];x=y=0
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;h=heading(d)
        rows.append(dict(d=d,x=x,y=y,z=elevation(d),h=h,k=heading(d+.5)-heading(d-.5),g=100*(elevation(d+.5)-elevation(d-.5))))
        x+=bc.STEP*math.cos(heading(d+.5*bc.STEP));y+=bc.STEP*math.sin(heading(d+.5*bc.STEP))
    return rows,stages,length,sum((s['to']-s['from'])*s['level'] for s in stages)/length,1


def width(d):
    return 5.6 + 5 * max(0, min(1, (d - 6120) / 260, (7330 - d) / 240))


def road(r, st, length, col, bc):
    deck = bc.Builder('BradfieldDeck', 'terrain')
    deck.colours, deck.uvs = [], []
    for i, p in enumerate(r.s[:-1]):
        a, b = width(p['d']), width(r.s[i + 1]['d'])
        picture(deck, [r.at(i, -a, .041), r.at(i+1, -b, .041),
                       r.at(i+1, b, .041), r.at(i, a, .041)],
                ((0,0), (1,0), (1,1), (0,1)))
    deck.build(col)


def land(r,col,theme,bc):
    m=bc.Builder('PortJackson','terrain');m.colours=[];m.uvs=[]
    xs=[p['x'] for p in r.s];ys=[p['y'] for p in r.s]
    for x in range(int(min(xs))-1000,int(max(xs))+1050,160):
        for y in range(int(min(ys))-950,int(max(ys))+950,160):
            pts=[(x+u,y+v,-4) for u,v in ((0,0),(160,0),(160,160),(0,160))]
            picture(m,pts,[(xx/14,yy/14) for xx,yy,z in pts])
    return m.build(col),lambda x,y:-4


steel, light, ink, stone, cream, brass, timber, glass, red, green, white, gold, blue = map(lin, (
    0x45516A, 0x8595AF, 0x191D31, 0xBB8A69, 0xE6C8A2, 0xCA9055, 0x644347,
    0x26334C, 0xD03737, 0x184943, 0xFFFFE3, 0xFFBE46, 0x76DFFF))


def face(art, points, colour):
    art.face(points, (colour,) * len(points))


def frame(k, d, left, angle=0):
    p, h = site(k, d, left)
    c, s = math.cos(angle), math.sin(angle)
    return lambda x, y, z=0: p(c*x-s*y, s*x+c*y, z), h+angle


def ring(lamps, centre, radius, size, tint, n=16):
    prev = centre(radius, 0)
    for i in range(1, n + 1):
        a = math.tau * i / n
        pt = centre(radius*math.cos(a), radius*math.sin(a))
        beam(lamps, prev, pt, size, tint)
        prev = pt


def promenade(k, art, lamps):
    # Follow the same sample endpoints as the road. Horizontal support slabs
    # used to break through the asphalt on every steep part of the descent.
    for i, p in enumerate(k.s[:-1]):
        d, e = p['d'], k.s[i+1]['d']
        a, b = width(d), width(e)
        at = k.road.at
        crossing = 6380 <= d < 7090
        if i % 3 == 0:
            for v in ((-6.8, -3.4, 0, 3.4, 6.8) if crossing else (0,)):
                face(art, [at(j, v+s, .069) for j,s in
                           ((i,-.07),(i+1,-.07),(i+1,.07),(i,.07))], cream)
        for side in (-1, 1):
            u, v = side*a, side*b
            for out, z, other, high, tint in (
                    (0, -.08, .55, .24, steel), (.55, .24, .55, -1.35, ink),
                    (.55, .24, 0, .24, light), (-.36, .063, -.24, .063, cream)):
                quad=[at(i,u+out*side,z), at(i+1,v+out*side,z),
                      at(i+1,v+other*side,high), at(i,u+other*side,high)]
                face(art, quad if side == 1 else quad[::-1], tint)
            quayside = d < 380 or 2240 < d < 2620 or 4450 < d < 4680 or d > 11850
            tint = green if quayside else steel
            def rail(j, z):
                return at(j, (u if j == i else v)+side*.24, z)
            beam(art, rail(i,.15), rail(i,1.08), .089, tint)
            beam(art, rail(i,1.05), rail(i+1,1.05), .096, tint)
            if quayside:
                beam(art, rail(i,.26), rail(i+1,1.01), .05, tint)
                beam(art, rail(i,1.01), rail(i+1,.26), .05, tint)
                centre, _ = site(k, d+2, side*(a+.24))
                ring(art, lambda x,z: centre(x,0,z+.64), .32, .047, brass, 8)
            if i%3 == 0 and not crossing:
                beam(lamps, rail(i,.31), rail(i+1,.31), .06, brass)
            if i%10 == 0 and not (87<d<157 or 2300<d<2430) and not crossing and not (side == -1 and quayside) and not (side==1 and 9050<d<9380):
                x = at(i, u+side*.26, .22)
                art.tube(x,.117,.071,4.91,ink,steel,6)
                top = at(i,u+side*.26,5.13)
                beam(art, top, at(i,u-side*.7,5.34), .11, steel)
                lamps.tube(at(i,u-side*.7,4.79),.21,.3,.45,gold,white,7,cap=white)
            # The quay edges flare into their respective forecourts.
            if side == -1 and (152 <= d < 204 or 2296 <= d < 2532 or 12050 <= d < 12220):
                span = 14 if d<200 else 32 if d<3000 else 27
                c=at(i,u-.6,-.43)
                t=at(i+1,v-.6,-.43)
                n=at(i,-span,-.43)
                m=at(i+1,-span,-.43)
                face(art,[n,m,t,c],stone)
                face(art,[(*n[:2],-4.3),(*m[:2],-4.3),m,n],timber)
                beam(lamps,n,m,.23,gold)
                if i%4==0:
                    art.tube((*n[:2],-4.5),.55,.48,n[2]+5,timber,stone,7,cap=ink)
                    lamps.tube((n[0],n[1],n[2]+.5),.31,.24,.64,cream,white,6,cap=white)
        if not crossing and i % 16 == 0:
            x,y,z = at(i)
            art.box((x,y,-4.8),(2.7,7,z+4.6),p['h'],steel)
            art.box(at(i,0,-1.56),(4.1,2*a,.83),p['h'],steel)

def portal(k, art, lamps, blocks, d, side):
    at,h = site(k, d, side*19)
    # Distract neither traffic deck. Four corners leave a real opening through
    # the tower on the pedestrian axis and a second window facing the harbour.
    def masonry(z, high, w, top, tint):
        def corners(a):
            return [(-a,-a),(a,-a),(a,a),(-a,a)]
        lo, hi = corners(w), corners(top)
        for j in range(4):
            n = (j+1)%4
            picture(blocks, (at(*lo[j],z),at(*lo[n],z),at(*hi[n],high),at(*hi[j],high)),
                    ((0,0),(1,0),(1,1),(0,1)))
            blocks.colours[-4:] = [tint,tint,white,white]
        face(art,[at(x,y,high) for x,y in hi],cream)
    masonry(-22,-.2,9.8,8.2,brass)
    for x in (-6.2,6.2):
        for y in (-6.2,6.2):
            art.box(at(x,y,-.2),(4,4,12.3),h,cream)
    for j in range(4):
        def panel(x, y, z):
            return at(*((x,y),(-y,x),(-x,-y),(y,-x))[j],z)
        for i in range(12):
            u, v = i*math.pi/12, (i+1)*math.pi/12
            a, b = 4.2*math.cos(u), 4.2*math.cos(v)
            p, q = 6.3+4.2*math.sin(u), 6.3+4.2*math.sin(v)
            face(lamps, (panel(a,8.2,p),panel(b,8.2,q),panel(b,8.2,12.2),panel(a,8.2,12.2)), cream)
            face(lamps, (panel(a,8.2,p),panel(a,4,p),panel(b,4,q),panel(b,8.2,q)), timber)
            beam(lamps,panel(a,8.24,p),panel(b,8.24,q),.22,gold)
        for sign in (-1,1):
            for z in (0, 1.5):
                beam(art,panel(sign*4.1,8.3,z),panel(sign*8.3,8.3,z),.32,brass)
        for x in (-1.2,0,1.2):
            beam(art,panel(x,8.05,14),panel(x,7.46,22),.48,timber)
        beam(lamps,panel(-4,6.79,29),panel(4,6.79,29),.25,gold)
    masonry(12.1,25,8.15,7.1,cream)
    masonry(25,30,7.05,6.46,brass)
    masonry(30,33,6,5.86,cream)
    art.box(at(0,0,33),(10.2,10.2,1.53),h,ink)
    lamps.box(at(0,0,33),(11.2,11.2,.23),h,gold)
    for x in (-6.9,6.9):
        for y in (-6.9,6.9):
            beam(lamps,at(x,y,0),at(x*.86,y*.86,26),.17,gold)


def signals(k, art, lamps, d):
    at,h = site(k,d)
    for side in (-1,1):
        beam(art,at(0,side*11.1),at(0,side*11.1,9.6),.31,steel)
    for z in (7.8,8.6,9.6):
        beam(art,at(0,-11.2,z),at(0,11.2,z),.21 if z<9 else .095,light)
    for i in range(-11,11):
        beam(art,at(0,i,7.8),at(0,i+1,8.6),.1,steel)
        beam(art,at(0,i,9.6),at(0,i,8.6),.07,steel)
    # Six numbered lanes from west to east, viewed northbound.
    for i, segments in enumerate(('bc','abged','abgcd','fgbc','afgcd','afgcde')):
        v = (2.5-i)*3.4
        art.box(at(0,v,6.15),(.38,2.94,1.61),h,ink)
        def stroke(y1,z1,y2,z2,tint,diam=.15):
            beam(lamps,at(-.23,v+y1,6.95+z1),at(-.23,v+y2,6.95+z2),diam,tint)
        for side in (-1,1):
            if i < 4:
                stroke(.57*side,.04,0,-.54,lin(0x10FF54),.41)
            else:
                stroke(.48*side,.48,-.48*side,-.48,lin(0xFF4740),.21)
            y = side*1.05
            corners = [(y+.17,.37),(y-.17,.37),(y-.17,0),(y-.17,-.37),(y+.17,-.37),(y+.17,0)]
            for line in segments:
                n = ord(line)-97
                a,b = (n,(n+1)%6) if n!=6 else (2,5)
                stroke(*corners[a],*corners[b],white,.085)
        if i<4:
            stroke(0,.61,0,-.53,lin(0x10FF54),.41)


def crossing(k, art, lamps, blocks):
    start, span = 6480,503
    # Deck datum is fixed by the ride. Taper the 57 m deep springing
    # panels into an 18 m crown, with transverse braces above the traffic.
    def node(i, side, upper=False, outside=0):
        f = i/28
        rise = 4*f*(1-f)
        z = 16 + 62*rise if upper else -41 + 101*rise
        return k.road.pos(start+span*f, side*(15+outside),z)
    def chord(a,b,tint,w):
        beam(art,a,b,w,tint)
        beam(lamps, (a[0],a[1],a[2]+w*.54), (b[0],b[1],b[2]+w*.54), .19,white)
    for i in range(29):
        d = start + span*i/28
        at,h = site(k,d)
        for side in (-1,1):
            a,b = node(i,side),node(i,side,True)
            beam(art,a,b,1.54,steel)
            if 5<=i<=23:
                for dx in (-.42,.42):
                    beam(art,at(dx,side*15,-1),(a[0]+dx,a[1],a[2]),.37,light)
            if i < 28:
                for up in (True,False):
                    chord(node(i,side,up),node(i+1,side,up),steel,1.55 if up else 2.17)
                # Lower chord climbs through deck level outside the running lanes.
                beam(art,node(i,side,i>=14),node(i+1,side,i<14),1.25,steel)
                beam(lamps,node(i,side,i>=14,.83),node(i+1,side,i<14,.83),.42,white)
            if i not in (0,28):
                beam(art,at(0,side*15,8.75),at(0,side*4,8.75),.24,light)
                beam(art,at(0,side*15,10.2),at(0,side*7,8.75),.13,steel)
                art.tube(at(0,side*4,7.87),.47,.61,.91,brass,timber,7)
                lamps.tube(at(0,side*4,7.99),.46,.54,.53,white,white,7,cap=white)
            lamps.box(at(0,side*22.4,.57),(.41,.52,.43),h,white)
        for up in (False,True):
            if not up and not 4<=i<=24:
                continue
            beam(art,node(i,-1,up),node(i,1,up),1,steel)
            if i<(28 if up else 24):
                for s in (-1,1):
                    beam(art,node(i,s,up),node(i+1,-s,up),.59,steel)
        if i in (4,24):
            for s in (-1,1):
                beam(art,at(0,14*s,8.92),at(0,-14*s,25),1.42,steel)
            art.box(at(0,0,15.46),(2.1,5.4,3.37),h,steel)
    at,h=site(k,6731.5)
    for side in (-1,1):
        v = 15*side
        beam(art,at(0,v,78),at(0,v,91),.31,light)
        face(lamps,[at(x,v+y,z) for x,y,z in ((0,0,91),(6,1,90.5),(6,1,87),(0,0,87.5))],lin(0x4F76CC))
        for d in (6460,7003):
            portal(k,art,lamps,blocks,d,side)
    for d in (6426,6571,6712,6791,6910,7040):
        signals(k,art,lamps,d)
    for d in range(6360,7120,10):
        at,h=site(k,d)
        for side in (-1,1):
            v = 16.8*side
            art.box(at(0,v,-1.9),(10.03,12.6,1.87),h,steel)
            beam(art,at(-5,22.56*side,1.2),at(5,22.56*side,1.2),.16,light)
            beam(art,at(0,22.56*side,0),at(0,22.56*side,1.2),.12,light)
            if d<6480 or d>6983:
                beam(art,at(-5,v,-7.2),at(5,v,-7.2),.66,steel)
                for s in (-1,1):
                    beam(art,at(-5,v,-4.5+2.7*s),at(5,v,-4.5-2.7*s),.46,light)
        for v in (18.27,19.73):
            beam(art,at(-5,v,.08),at(5,v,.08),.12,light)
        if d%30 == 0:
            beam(art,at(0,22),at(0,22,6.8),.18,steel)
            beam(art,at(0,22,6.8),at(0,17.7,6.8),.15,light)
    for j in range(8):
        at,h=site(k,6762+20.3*j,19)
        art.box(at(0,0,.2),(19.9,2.9,4.11),h,light)
        art.box(at(0,0,4.31),(19,2.79,.37),h,ink)
        for s in (-1,1):
            for z in (.81,2.92):
                for i in range(4):
                    lamps.box(at((i-1.5)*2.36,s*1.46,z),(2.22,.06,.88),h,lin(0xA5D4FB))
            for x in (-6.5,6.5):
                lamps.box(at(x,s*1.45,1),(2.2,.08,2.83),h,gold)
                for dx in (-.51,.51):
                    art.box(at(x+dx,s*1.51,1.68),(.73,.06,1.55),h,glass)
        if j in (0,7):
            x=9.92 if j else -9.92
            lamps.box(at(x,0,.59),(.6,2.91,3.7),h,gold)
            art.box(at(x*1.03,0,2.1),(.19,2.66,1.64),h,glass)


def crowd(k, art, at, width, depth, n):
    for i in range(n):
        x,y = k.rng.uniform(-width,width), k.rng.uniform(-depth,depth)
        h = k.rng.uniform(1.06,1.29)
        shirt = lin((0xF08066,0x78BED3,0xD9C8A7,0x44486B,0x8B568B)[i%5])
        art.tube(at(x,y,0),.17,.16,.73,ink,steel,5)
        art.tube(at(x,y,.7),.19,.26,h-.55,shirt,shirt,5)
        art.tube(at(x,y,h+.15),.127,.15,.3,timber,cream,6,cap=timber)


def palm(art, at, x,y,z,h):
    art.tube(at(x,y,z),.27,.18,h,timber,brass,7)
    for i in range(12):
        a = i*2.4
        def tip(r,q,t):
            return at(x+r*math.cos(q), y+r*math.sin(q), z+h+t)
        peak = 1 + .64*(i%3)
        mid = tip(2,a,peak)
        for s in (-1,1):
            a0,b,c,d = tip(0,a,0),tip(2,a+.25*s,peak-.4),tip(4,a,peak-2.3),mid
            art.face((a0,b,c,d) if s==1 else (a0,d,c,b),(green,lin(0x327069),green,lin(0x71A16F)))


def quay(k,art,lamps):
    at,h = frame(k,182,-28,-.44)
    art.box(at(0,0,-30),(29,31,29.85),h,timber)
    for y in range(-15,16,3):
        art.tube(at(-14.71,y,-29),.36,.29,29.53,ink,steel,7,cap=white)
    for z in (-.98,-3.75):
        lamps.box(at(-14.55,0,z),(.72,31,.35),h,gold)
    art.box(at(0,0,-.32),(30,32,.36),h,cream)
    for side in (-1,1):
        for x in (-6,0,6):
            art.box(at(x,side*8),(.48,.48,5.9),h,steel)
        art.box(at(-5,side*6), (2,2.8,3.83),h,ink)
        lamps.box(at(-6.02,side*6,1.15),(.06,2.5,1.54),h,lin(0x87CAEB))
        lamps.box(at(-7.3,side*5,4.3),(.2,6,1.52),h,lin(0x058D66))
    art.box(at(.4,0,5.78),(16.1,19,.39),h,cream)
    lamps.box(at(-7.69,0,5.72),(.35,19,.32),h,gold)
    for y in range(-14,15,4):
        art.tube(at(-14,y),.13,.13,1,steel,brass,6)
        lamps.tube(at(-14,y,1),.31,.34,.56,gold,gold,8,cap=white)
    for y in range(-4,5):
        art.box(at(-5,y), (2.1,.34,1.02), h, light)
        lamps.box(at(-5.8,y,1.04),(.43,.25,.09),h,red if y<0 else lin(0x31FFA8))
    # The round ferry marker and wharf number sit over the turnstiles.
    for i in range(20):
        def disk(a):
            return at(-7.83,1.62*math.cos(a),5+1.62*math.sin(a))
        face(lamps,(at(-7.83,0,5),disk(math.tau*i/20),disk(math.tau*(i+1)/20)),lin(0x06755D))
    ring(lamps,lambda y,z:at(-7.88,y,z+5),1.62,.089,white,24)
    for y,z,w,b in ((.42,4,.31,2),(-.07,5.77,1.31,.27),(.05,4.92,.96,.27),
                     (4,5.46,.81,.15),(4,4.95,.81,.15),(4,4.45,.81,.15),(3.64,4.45,.15,1.13)):
        lamps.box(at(-7.9,y,z),(.12,w,b),h,white)
    crowd(k,art,lambda x,y,z: at(-11+x,y,z),2.4,13,38)

    # A square-rigged barque in the parade. The yards are outlined in lights.
    at,h = frame(k,142,-144,-.34)
    water = -4-at(0,0)[2]
    def ship(x,y,z):
        return at(x,y,z+water)
    for i in range(18):
        def section(j,side,z):
            x = j/9-1
            return ship(x*27.4,side*(4.75-4.58*x**4),z+1.14*x**6)
        for s in (-1,1):
            for a,b,c in ((-.95,.26,red),(.26,3.62,ink)):
                face(lamps,(section(i,s,a),section(i+1,s,a),section(i+1,s,b),section(i,s,b)),c)
            beam(lamps,section(i,s,3.72),section(i+1,s,3.72),.53,gold)
            if 1 <= i < 17:
                beam(lamps,section(i,s,2.03),section(i+.62,s,2.03),.68,gold)
        face(lamps,(section(i,-1,3.6),section(i+1,-1,3.6),section(i+1,1,3.6),section(i,1,3.6)),timber)
    beam(lamps,ship(23,0,4.1),ship(40,0,10),.41,gold)
    prev = (-26,5)
    for x,z in [(-17,25),(-1,35),(16,33),(40,10)]:
        if x < 30:
            beam(art,ship(x,0,3),ship(x,0,z),.46,timber)
            beam(lamps,ship(x,.34,3),ship(x,.34,z),.14,white)
            for s in (-1,1):
                beam(lamps,ship(x+s*5,4,3.7),ship(x,0,z-2),.1,gold)
            if x>-10:
                for i in range(6):
                    w = 9.6-1.15*i
                    zh = z-22+4*i
                    beam(lamps,ship(x-.25*w,-w,zh),ship(x+.25*w,w,zh),.23,white)
                    if i<5:
                        for s in (-1,1):
                            beam(lamps,ship(x+.25*w*s,w*s,zh),
                                 ship(x+.25*(w-1.15)*s,(w-1.15)*s,zh+4),.19,gold)
        x0,z0 = prev
        p = ship(x0,0,z0)
        for i in range(1,13):
            t = i/12
            q = ship(x0+(x-x0)*t,0,z0+(z-z0)*t-7*t*(1-t))
            beam(lamps,p,q,.35,gold)
            p=q
        prev = x,z


def opera(k, art, lamps):
    at,h = frame(k,2460,-95,.16)
    art.box(at(0,0,-18),(161,102,16.7),h,stone)
    art.box(at(0,0,-1.4),(162,103,.23),h,cream)
    art.box(at(7,0,-1.17),(114,84,8.17),h,stone)
    for z in (1.42,4.6):
        art.box(at(5,0,z),(117,84.5,1.34),h,ink)
        for i in range(-18,19):
            lamps.box(at(i*3,42.28,z+.23),(2.76,.12,.8),h,cream if i%3 else brass)
    for i in range(34):
        art.box(at(-70+i*.6,0,-1.26),(.63,90,.34+i*.24),h,cream)
        if i%3==0: lamps.box(at(-70.36+i*.6,0,-1.01+i*.24),(.18,90,.09),h,cream)
    for x in range(-77,78,7):
        art.box(at(x,51.12,-13),(1.2,1.5,11.82),h,timber)
        lamps.box(at(x,51.82,-1.94),(6.7,.2,.17),h,cream)
    for i in range(-15,16):
        x = i*5
        art.tube(at(x,50,-1.16),.105,.105,1.85,steel,steel,5)
        lamps.tube(at(x,50,.68),.29,.2,.44,white,gold,7,cap=white)
        if i%3==0:
            art.tube(at(x,45,-1.14),.11,.11,3.4,steel,steel,5)
            lamps.tube(at(x,45,2.25),2.77,.22,1.29,cream,white,10)
    crowd(k,art,lambda x,y,z: at(x,46+y,z-1.16),72,3.2,114)
    crowd(k,art,lambda x,y,z: at(-75+x,y,z-1.16),4,39,73)

    # Each half shell fans from a point on the podium to a shared
    # rising ridge. Taper ribs into that foot and fold glass under the lip.
    def shell(base, y, size, half, direction, front):
        def skin(side,t,q):
            x = base + direction*size*((-.56+.95*q)*t+.16*math.sin(math.pi*t))
            v = y + side*half*(math.cos(t*math.pi/2)+.078*math.sin(q*math.pi)*math.sin(math.pi*t))
            z = 7+size*(t*(1-.49*q)+.14*math.sin(t*math.pi)+.125*t*math.sin(math.pi*q))
            return at(x,v,z)
        for side in (-1,1):
            for j in range(15):
                q, r=j/15,(j+1)/15
                p=skin(side,0,q)
                for i in range(1,13):
                    a,b=(i-1)/12,i/12
                    end=skin(side,b,q)
                    def tile(t,f):
                        shade=.5+.47*t-.35*f+.092*(j%2)
                        if side<0:shade*=.78
                        return (.95*shade, .93*shade, min(1,.15+.86*shade),1)
                    if i==1:
                        lamps.face((p,end,skin(side,b,r)),(tile(a,q),tile(b,q),tile(b,r)))
                    else:
                        lamps.face((p,end,skin(side,b,r),skin(side,a,r)),
                                   (tile(a,q),tile(b,q),tile(b,r),tile(a,r)))
                    if j==0:
                        beam(lamps,p,end,.69,white)
                    elif j%3==0:
                        beam(lamps,p,end,.103,lin(0xCECEDB))
                    p=end
            def pane(i, level):
                x,v,z=skin(side,i/12,0)
                depth = (0,.69,1)[level]
                offset = direction*(.56*size*i/12+1.2)*depth
                return (x+offset*math.cos(h),v+offset*math.sin(h),
                        z-(z-at(0,0,7)[2])*depth)
            for i in range(12):
                for level in range(2):
                    a,b,c,d = pane(i,level),pane(i+1,level),pane(i+1,level+1),pane(i,level+1)
                    tint = (brass if i%5 else gold) if front else glass
                    lamps.face((a,b,c,d),(ink,ink,tint,tint))
                    beam(lamps,a,d,.22,cream if front else steel)
                    beam(lamps,c,d,.18,timber)
    for y,scale in ((-20,.83),(17,1)):
        for x,size in ((-6,49),(14,36),(31,24)):
            shell(x,y,size*scale,19*scale,-1,x>20)
        shell(-16,y,24*scale,17*scale,1,True)
    shell(-39,21,15,10,1,True)
    shell(-36,21,13,10,-1,True)


def stores(k,art,lamps):
    at,h=frame(k,4611,26)
    art.box(at(0,0,-18),(126,39,17.93),h,stone)
    for i in range(11):
        x=(i-5)*8.1
        art.box(at(x,8,-.07),(8.1,15.8,11.1),h,stone if i!=10 else timber)
        art.roof(at(x,8,11),15.8,7.56,3.5,h+math.pi/2,timber)
        for side in (-1,1):
            beam(lamps,at(x,-.3,14.52),at(x+side*4.1,-.3,11),.18,white)
            for level in (0,1,2):
                art.box(at(x+side*2.53,.01,1.1+level*3.6),(.83,.23,1.96),h,ink)
                lamps.box(at(x+side*2.53,-.12,1.29+level*3.6),(.52,.052,1.38),h,gold)
            beam(lamps,at(x+side*3.9,0,0),at(x+side*3.9,0,10.8),.127,cream)
        for level in range(3):
            art.box(at(x,0,.16+level*3.6),(2.16,.35,3.16),h,timber)
            lamps.box(at(x,-.19,.3+level*3.6),(1.86,.13,2.96),h,brass if level else gold)
        beam(art,at(x,-.14,10.6),at(x,-2.21,11.76),.21,timber)
        beam(lamps,at(x,.13,11.76),at(x,-2.61,11.76),.27,cream)
        art.box(at(x,-5,3.21),(8.1,8,.27),h,glass)
        beam(lamps,at(x-4,-9,3.3),at(x+4,-9,3.3),.189,gold)
        for s in (-3,0,3):
            beam(art,at(x+s,-8),at(x+s,-8,3.34),.11,steel)
            art.tube(at(x+s,-6),.13,.17,.92,timber,brass,6)
            art.tube(at(x+s,-6,.92),.98,.98,.12,cream,white,8,cap=white)
    crowd(k,art,lambda x,y,z:at(x,y-13,z),53,2.6,99)
    for x in (-52,-28,-6,12):
        palm(art,at,x,-16,-.1,8+x%3)
        art.tube(at(x+4,-17),.12,.086,4,steel,steel,6)
        lamps.tube(at(x+4,-17,4),.41,.22,.54,gold,white,7,cap=white)


def park(k,art,lamps,gate):
    at,h=frame(k,12184,-54,-.84)
    # Keep the promenade clear as the rider follows the front of the park.
    art.box(at(14,0,-41),(62,104,40.87),h,stone)
    art.box(at(14,0,-.26),(62,104,.26),h,cream)
    for y in range(-48,49,4):
        art.box(at(-17,y,-38),(1.2,1.8,38.21),h,timber)
        lamps.box(at(-17.4,y,-1.52),(.22,3.9,.29),h,gold)
        if y%12==0 and abs(y)>13:
            palm(art,at,-14,y,0,7.5)
    for x in (-12,-9,-6):
        art.box(at(x,0,.03),(.52,102,.03),h,brass)
    picture(gate,[at(-.3,y,z) for y,z in ((-16,0),(16,0),(16,29.65),(-16,29.65))],
            ((1,0),(0,0),(0,1),(1,1)))
    for side in (-1,1):
        v=side*10.34
        for j in range(4):
            z = (0,22,24,26)[j]
            art.box(at(2.6,v,z),(5.25,5.86-1.25*j,22 if j==0 else 2.13),h,brass)
            for s in (-1,1):
                beam(lamps,at(0,v+s*(2.93-.625*j),z),at(0,v+s*(2.93-.625*j),22+2*j),.165,white)
        for j in range(10):
            y=side*(16.6+3.6*j)
            art.box(at(5,y), (8,3.59,8.6),h,red if j%2 else brass)
            art.box(at(1,y,1),(.2,3.04,4.66),h,glass)
            for i in range(7):
                a,b=math.pi*i/7,math.pi*(i+1)/7
                beam(lamps,at(.73,y+1.6*math.cos(a),5+2.65*math.sin(a)),
                     at(.73,y+1.6*math.cos(b),5+2.65*math.sin(b)),.19,white)
            if j%4==0:
                art.tube(at(2,y,8.6),2,.12,5.6,red,gold,8)
                lamps.tube(at(2,y,14.24),.26,.26,.4,white,white,7,cap=white)
        palm(art,at,-5,side*17,0,9)
        crowd(k,art,lambda x,y,z:at(x-5,side*(21+y),z),3.8,19,44)
    def wheel(y,z,x=0):
        return at(23+x,32+y,21+z)
    for x in (-1.3,1.3):
        for s in (-1,1):
            beam(art,wheel(s*10,-21,2*x),wheel(0,0,x),1.42,cream)
        for rad,col in ((6,gold),(12,white),(17,blue),(20,gold)):
            ring(lamps,lambda y,z:wheel(y,z,x),rad,.31,col,48)
    for j in range(24):
        a,b = j*math.tau/24,(j+1)*math.tau/24
        y,z=20*math.cos(a),20*math.sin(a)
        beam(lamps,wheel(0,0,-1.3),wheel(y,z,-1.3),.23,(blue,white,red)[j%3])
        beam(lamps,wheel(y,z,1.3),wheel(y,z,-1.3),.24,cream)
        beam(art,wheel(y,z,-1.3),wheel(17*math.cos(b),17*math.sin(b),-1.3),.21,light)
        lamps.tube(wheel(y,z-2.48),1.04,1.38,1.44,brass,(gold,blue)[j%2],9,cap=white)
        for q in (-1,1):
            beam(lamps,wheel(y+q,z-1.18,-.5),wheel(y,z,-1),.16,white)
    lamps.tube(wheel(0,-1.5),1.77,1.73,3.3,gold,white,12,cap=white)


def banks(k,art,lamps):
    # Break up the near horizon with quays, apartment terraces and anchored boats.
    for d,side in ((611,1),(1324,-1),(1890,1),(2944,-1),(3416,1),(3980,-1),
                   (4950,-1),(5480,-1),(5980,-1),(7370,-1),(7830,-1),(8398,-1),
                   (8970,-1),(9660,-1),(10270,-1),(11036,-1),(11650,1)):
        at,h=site(k,d,side*93)
        water=-4-at(0,0)[2]
        art.box(at(0,0,water-3),(223,112,3.85),h,stone)
        for j in range(7):
            x=(j-3)*30
            y=side*k.rng.uniform(-25,24)
            floors=k.rng.choice((3,4,5,7,11,14))
            height=3*floors
            art.box(at(x,y,0),(26,22,height),h,(steel,timber,light)[j%3])
            for floor in range(floors):
                z=floor*3
                art.box(at(x,y-side*11,z),(25.8,1.26,.32),h,cream)
                for col in range(5):
                    if k.rng.random()<.63:
                        lamps.box(at(x+4.6*(col-2),y-side*11.08,z+.64),(3.65,.1,1.7),
                                  h,(cream,brass,lin(0x87ADC5))[col%3])
            palm(art,at,x,side*-48,.82,9+j%4)
        for i in range(5):
            x=i*42-84
            y=side*-68
            if not k.road.clear_of_road(*at(x,y)[:2],13,k.road.index(d)):
                continue
            art.box(at(x,y,water),(14,4.11,1.62),h,cream)
            art.box(at(x,y,water+1.62),(5,3.42,1.08),h,glass)
            beam(art,at(x,y,water+2),at(x,y,water+16),.175,light)
            for s in (-1,1):
                beam(art,at(x+s*6,y,water+1.62),at(x,y,water+15),.067,cream)
            lamps.box(at(x,y,water+16),(.36,.36,.38),h,gold)


def scenery(k):
    art=Painted(k)
    shells=pictured(k,'BennelongSails')
    lamps=Painted(k,'BennelongSails')
    promenade(k,art,lamps)
    crossing(k,art,lamps,pictured(k,'HarbourGranite'))
    quay(k,art,lamps)
    opera(k,art,lamps)
    stores(k,art,lamps)
    park(k,art,lamps,pictured(k,'LunaGate'))
    banks(k,art,lamps)
    # This textured group carries vertex-lit surfaces with a shared constant UV.
    shells.uvs=[(0,0)] * len(shells.verts)
    city=pictured(k,'CircularQuay')
    for j in range(64):
        a=math.tau*j/64
        b=math.tau*(j+1)/64
        u=j%16/16
        v=u+1/16
        if j//16%2:
            u,v=1-u,1-v
        def edge(t,z):
            return 3500+9000*math.cos(t),8300*math.sin(t),z
        picture(city,(edge(a,-448),edge(b,-448),edge(b,2052),edge(a,2052)),((u,0),(v,0),(v,1),(u,1)))
    return {'efforts':0}


THEME={'lay':route,'road_builder':road,'land_builder':land,'road_half_width':5.6,'terrain':{'sea':False},'land':{'mid':0x33383E},'sky':[0x353947,0x242838,0x1B2032,0x10192A,0x090E1B],'haze':0x323542,'light':[0xFFE2BA,1.21],'fill':[0x9AA9C3,0x776A70],'sun_altitude':.28,'sun_azimuth':-.82}
