"""The D918 from La Mongie to the Col du Tourmalet."""
import math
from arenberg import beam
from iten_landmarks import site,pictured,picture
from worldkit import Painted,lin,smooth
from tourmalet_landmarks import approach, estive, la_mongie, summit_house, tile, visitors

PROFILE=[[0, 1463.08], [1200.0, 1520.2], [2000.0, 1587.88], [2400.0, 1627.64], [3200.0, 1647.96], [3600.0, 1672.92], [4000.0, 1706.76], [4400.0, 1731.72], [4800.0, 1765.56], [5600.0, 1779.96], [6000.0, 1822.68], [6400.0, 1856.52], [6800.0, 1899.24], [7200.0, 1933.08], [8000.0, 1947.48], [8400.0, 1978.36], [8800.0, 2012.2], [9200.0, 2051.96], [9600.0, 2100.6], [10400.0, 2115.0]]

def elevation(d):
    for (a,z),(b,y) in zip(PROFILE,PROFILE[1:]):
        if d<=b:return z+(y-z)*max(0,(d-a)/(b-a))
    return PROFILE[-1][1]

def heading(d):
    # The large reversals make the upper ramps visible across the bowl.
    return .70*math.sin(d/402)+.24*math.sin(d/151)+1.08*math.tanh((d-8300)/72)-1.08*math.tanh((d-8860)/72)


def route(course,theme,bc):
    stages=bc.stages(course['plan']);length=stages[-1]['to'];rows=[];x=y=0
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;h=heading(d)
        rows.append(dict(d=d,x=x,y=y,z=elevation(d),h=h,k=heading(d+.5)-heading(d-.5),g=100*(elevation(d+.5)-elevation(d-.5))))
        x+=bc.STEP*math.cos(heading(d+.5*bc.STEP));y+=bc.STEP*math.sin(heading(d+.5*bc.STEP))
    return rows,stages,length,sum((s['to']-s['from'])*s['level'] for s in stages)/length,1

def ground(d, v):
    """Roll the flank to the north, with flat pads for the village and finish."""
    bench = max(1 - smooth(700, 885, d), smooth(9650, 9970, d),
                .5 * smooth(3510, 4140, d) * (1 - smooth(4600, 5010, d)))
    edge = max(0, abs(v) - 6 - 30 * bench)
    angle = .29 + .09 * math.sin(d / 219)
    slope = angle if v < 0 else -.31 - .15 * math.sin(d / 470)
    if v > 0:
        slope -= .35 * smooth(5610, 6320, d) * (1 - smooth(7000, 7680, d))
    ridge = math.sin(d / 43 + v * .028) * math.cos(d / 117 - v * .062)
    return elevation(d) - .24 + edge * (slope + .14 * ridge)

def road(r,st,length,col,bc):
    m=bc.Builder('PassTarmac','terrain');m.colours=[];m.uvs=[]
    for i in range(len(r.s)-1):
        w=3.85
        picture(m,[r.at(j,v,.002) for j,v in ((i,-w),(i+1,-w),(i+1,w),(i,w))],((0,0),(0,1),(1,1),(1,0)))
    m.build(col)

def land(r, col, theme, bc):
    """One height per XY coordinate, including at both switchbacks."""
    m = bc.Builder('TourmaletPasture', 'terrain')
    m.colours, m.uvs = [], []

    def height(x, y):
        row = r.s[r.tree.find((x, y, 0))[1]]
        dx, dy = x - row['x'], y - row['y']
        cs, sn = math.cos(row['h']), math.sin(row['h'])
        d = row['d'] + max(-2, min(2, dx * cs + dy * sn))
        v = dy * cs - dx * sn
        # On the inside of the bend the two road normals point inwards.
        # Taper the intervening bank into a rounded spur.
        cut = smooth(7780, 8180, d) * (1 - smooth(9160, 9700, d))
        return ground(d, v) - cut * max(0, abs(v) - 37) * .36

    def strip(rows):
        last = None
        for row in rows:
            if last:
                for a,b,c,d in zip(last,last[1:],row[1:],row):
                    pts = (a,d,c,b)
                    picture(m,pts,[(x/8,y/8) for x,y,z in pts])
            last = row

    # Use an XY lattice beyond the shoulders. Extending every road normal
    # hundreds of metres puts multiple terrain sheets over the upper bend.
    def mountain(x, y):
        dist = r.tree.find((x, y, 0))[2]
        return height(x, y) - 7 * (1 - smooth(10, 34, dist)) - .69 * max(0, dist-73)

    def extent(axis):
        values = [s[axis] for s in r.s]
        return range(int(min(values)) - 230, int(max(values)) + 230, 14)

    xx, yy = extent("x"), extent("y")
    z = [[mountain(x,y) for y in yy] for x in xx]
    # The nearest point can switch between ramps at the divide. Round off
    # those ridges without pulling the coarse ground up through the tarmac.
    for _ in range(3):
        rounded = [col[:] for col in z]
        for i in range(1, len(xx)-1):
            for j in range(1, len(yy)-1):
                avg = (z[i-1][j]+z[i+1][j]+z[i][j-1]+z[i][j+1])/4
                weight = smooth(20, 68, r.tree.find((xx[i],yy[j],0))[2])
                rounded[i][j] += (avg-z[i][j])*.69*weight
        z = rounded
    strip([(x,y,z[i][j]) for j,y in enumerate(yy)] for i,x in enumerate(xx))

    # Short cross sections track the grade and tuck into the lattice.
    def shoulder(i, sign):
        for v, drop in ((3.81, 0), (4.6, -.08), (7, 0), (15, 0), (29, 0), (33, -11)):
            x, y, z = r.at(i, v * sign)
            base = z if v < 5 else ground(r.s[i]['d'], v * sign)
            yield (x, y, base + drop)
    for sign in (-1, 1):
        strip(list(shoulder(i, sign)) for i in range(len(r.s)))
    return m.build(col), height


def pic_du_midi(k, art, enamel):
    """The observatory spans the skyline above a terraced outcrop."""
    cx, cy, floor = k.road.pos(6750, 141)
    ox, oy, _ = k.road.pos(6650)
    h = math.atan2(cy - oy, cx - ox) - math.pi / 2
    cs, sn = math.cos(h), math.sin(h)

    def on(u, v, z):
        return cx + u*cs - v*sn, cy + u*sn + v*cs, floor + 28 + z

    bed = pictured(k, 'PicBedrock')
    rings = []
    for j, (a, b, z) in enumerate(((151, 107, -146), (122, 73, -57), (91, 48, -26),
                                   (63, 23, -12), (46, 12, 0))):
        row = []
        for i in range(45):
            t = i * math.tau / 45
            size = 1 + .17 * math.sin(8*t + .3*j) + .074 * math.cos(15*t + .62*j)
            up = z + (4 - j) * (4.1 * math.sin(5*t + .15*j) + 3.1 * math.cos(13*t - .35*j))
            row.append(on(size*a*math.cos(t), size*b*math.sin(t), up))
        rings.append(row)
    for lo, hi in zip(rings, rings[1:]):
        for i in range(len(lo)):
            pts = (lo[i-1], lo[i], hi[i], hi[i-1])
            picture(bed, pts, [(x*.13 + z*.07, y*.11 - z*.09) for x, y, z in pts])

    # Striations on the south face follow the rock rings. Their upper edges
    # step rather than running parallel to the rim of the terrace.
    for i in range(24, 44):
        a, b = rings[2][i], rings[3][i]
        c, d = rings[2][i-1], rings[3][i-1]
        tip = tuple(.42*x+.58*y for x,y in zip(b,d))
        tip = (tip[0],tip[1],tip[2]+3.1+3*math.cos(i*2.3))
        art.face((a,b,tip), [lin(0x444851),lin(0x68655d),lin(0xa6a198)])
        art.face((a,tip,c), [lin(0x424752),lin(0x969996),lin(0x6f6b64)])
        art.face((c,tip,d), [lin(0x55565a),lin(0xada89f),lin(0x888689)])

    concrete, windows, white, zinc, shadow = map(lin, (0x999C98, 0x253D4C, 0xFFFFFF, 0xBDD0D9, 0x4B555A))
    # Recesses below the base, dark ribbon glazing, cable terminal, terrace.
    for u, v, level, w in ((-31, 0, 6, 19), (-14, -3, 13, 16), (3, 0, 10, 18),
                             (21, 1, 6, 22), (38, 3, 3, 15)):
        art.box(on(u, v, -14), (w+2, 25, 14), h, concrete)
        enamel.box(on(u, v, 0), (w, 17, level), h, zinc, .51)
        enamel.box(on(u, v, level-2.5), (w+.16, 17.4, 1.6), h, windows)
        enamel.box(on(u, v, level-.71), (w+.8, 18, .71), h, white)
        for i in range(2, w, 4):
            enamel.box(on(u-w/2+i, v-8.8, level-2.5), (.41, .5, 1.98), h, white)

    # The 14 m Bernard Lyot cylinder stands west of five smaller domes.
    def telescope(u, v, deck, tower, r):
        def here(z):
            return on(u, v, deck + z)

        enamel.tube(here(0), r, r, tower, zinc, white, 20)
        enamel.tube(here(tower-.95), r+.23, r+.23, .83, shadow, windows, 20)
        for i in range(7):
            a, b = i*math.pi/14, (i+1)*math.pi/14
            enamel.tube(here(tower + r*math.sin(a)), r*math.cos(a), r*math.cos(b),
                        r*(math.sin(b)-math.sin(a)), zinc if i==0 else white, white, 20)
            def point(t):
                return on(u, v - (r+.1)*math.cos(t), deck + tower + (r+.1)*math.sin(t))
            beam(enamel, point(a), point(b), r*.19, shadow)
    for dome in ((-31, 0, 6, 16, 7), (-3, 0, 10, 5, 3.6), (6, 3, 10, 4, 3),
                 (16, -2, 6, 4, 5), (26, 1, 6, 2, 3), (38, 0, 3, 5, 5.7)):
        telescope(*dome)

    # The needle is shortened for the compressed chase view.
    enamel.tube(on(-14, 0, 13), 1.55, .67, 49, windows, shadow, 10)
    for side in (-1,1):
        beam(enamel, on(-14+side*2.4,0,13), on(-14+side*.7,0,50),.45,windows)
    for z in range(27,46,5):
        enamel.tube(on(-14,0,z),1.52,1.52,1.8,lin(0xde431c),lin(0xdb3729),10)
    for z, r in ((18, 2.9), (21, 2.3), (40, 1.5), (44, 1.6), (53, 1.1)):
        enamel.tube(on(-14, 0, z), r, r, 1.8, windows, white, 10, cap=zinc)
    enamel.tube(on(-14, 0, 62), .34, .21, 7, shadow, lin(0xe4452c), 8)


def memorial(k, art, enamel, markers):
    """A fixed silver figure, spokes, cranks and open frame over the pass plaque."""
    stone, white, dark, metal, silver = map(lin, (0x948b83, 0xf1eeea, 0x394450, 0x97aab4, 0xc6d2dd))
    at, h = site(k,10234,-7.55)
    art.box(at(0,0,-.52),(3.38,6.62,2.13),h,stone)
    for i in range(8):
        art.box(at(-1.68,-2.9+i*.83,-.24),(.19,.75,1.87),h,metal)
    enamel.box(at(0,0,1.61),(3.61,6.89,.19),h,white)
    approach(markers,at,-1.81,2.76,.19,1.35,10)

    def p(x, depth, height):
        return at(-1.4*depth + .17*x, 1.27*x + .18*depth, 1.81+1.27*height)

    def round_form(cx,cy,cz,rx,ry,rz):
        def point(i, j):
            turn = i*math.tau/12
            angle = j*math.pi/6 - math.pi/2
            return p(cx + rx*math.cos(angle)*math.cos(turn),
                     cy + ry*math.cos(angle)*math.sin(turn),cz + rz*math.sin(angle))
        for j in range(6):
            for i in range(12):
                pts = [point(i,j),point(i+1,j),point(i+1,j+1),point(i,j+1)]
                enamel.face(pts,[metal,metal,silver,silver])

    for cx in (-1.35,1.35):
        def rim(i):
            t = i * math.tau/32
            return p(cx+.91*math.cos(t), 0, .94+.91*math.sin(t))
        for i in range(32):
            beam(enamel,rim(i),rim(i+1),.103,silver)
            if i%2==0:
                beam(enamel,p(cx,0,.94),rim(i),.029,dark)
        beam(enamel,p(cx,-.09,.94),p(cx,.09,.94),.14,dark)
    crank, seat, fork = p(-.07,0,.94), p(-.7,0,2.17), p(.93,0,2.18)
    for a,b in ((p(-1.35,0,.94),seat),(seat,crank),(crank,p(-1.35,0,.94)),(seat,fork),
                (fork,crank),(fork,p(1.35,0,.94)),(fork,p(.95,0,2.5))):
        beam(enamel,a,b,.121,metal)
    beam(enamel,p(.95,-.4,2.48),p(.95,.4,2.48),.097,silver)
    beam(enamel,p(-.97,0,2.23),p(-.49,0,2.23),.12,dark)
    hip,shoulder = p(-.71,0,2.47),p(.26,0,3.31)
    beam(enamel,hip,shoulder,.52,silver)
    beam(enamel,shoulder,p(.46,0,3.55),.24,metal)
    round_form(-.71,0,2.45,.27,.26,.23)
    round_form(.23,0,3.25,.33,.34,.25)
    round_form(.52,0,3.69,.28,.22,.33)
    for side in (-1,1):
        knee = p(.08 if side>0 else -.78,side*.27,1.86 if side>0 else 1.44)
        pedal = p(-.06+side*.32,side*.27,1.06+.18*side)
        beam(enamel,hip,knee,.27,silver)
        beam(enamel,knee,pedal,.18,silver)
        beam(enamel,crank,pedal,.091,metal)
        elbow = p(.49,side*.35,2.86)
        beam(enamel,shoulder,elbow,.18,silver)
        beam(enamel,elbow,p(.96,side*.35,2.49),.17,silver)


def scenery(k):
    art=Painted(k);homes=pictured(k,'SkiApartments');fans=pictured(k,'PassSupporters');herd=pictured(k,'PassLivestock')
    chalk=pictured(k,'PaintedNames');markers=pictured(k,'PassBornes');peaks=pictured(k,'PyreneanPeaks')
    stone, white, gray, yellow = map(lin, (0xb4aba0, 0xf2f0e7, 0x86878a, 0xffcf08))
    k.B['PassEnamel'] = type(k.B['terrain'])('PassEnamel', 'terrain')
    enamel = Painted(k, 'PassEnamel')
    pic_du_midi(k, art, enamel)
    la_mongie(k, art, enamel, homes, markers)
    visitors(k, art, enamel, fans, markers, ground)
    estive(k, art, enamel, herd, ground)
    summit_house(k, art, enamel)

    for j,d in enumerate(range(-45,10465,9)):
        for v in (-3.67,0,3.67):
            n = 4.5 if v else 1.65
            pts = [k.road.pos(d+u,v+w,.022) for u,w in
                   ((-n,-.064),(n,-.064),(n,.064),(-n,.064))]
            art.face(pts,(white,)*4)
        festival = 2080<d<2280 or 8550<d<8820 or 10080<d<10380
        if festival or (d>1850 and j%4==0):
            for sign in (-1,1) if festival else ((-1)**(j//4),):
                idx = (j+2*sign)%8 if festival else (j//4)%8
                lane = 1.65*sign
                lean = .28*math.sin(j*2.2)
                origin = d + sign*1.38
                pts = [k.road.pos(origin+x+v*lean,lane+v,.038) for x,v in
                       ((-1.13,1.4),(-1.13,-1.4),(1.13,-1.4),(1.13,1.4))]
                tile(chalk,pts,idx,8)
        if j%11==0 and 730<d<9770 and not festival:
            v = -k.rng.uniform(7.2,14)
            x,y,_ = k.road.pos(d,v)
            r = k.rng.uniform(.32,1.25)
            art.tube((x,y,ground(d,v)-.13),r,r*.54,r*.84,gray,stone,7,cap=stone)

    for j,d in [*enumerate(range(400,10400,1000)), (12,4330)]:
        at,h = site(k,d,-4.72)
        enamel.box(at(0,0,-.34),(.5,.91,1.75),h,white)
        enamel.box(at(0,0,1.41),(.53,.93,.26),h,yellow)
        approach(markers,at,-.273,.45,.16,1.5,j)

    memorial(k, art, enamel, markers)

    # One continuous sweep. Blend the ends over the south-facing valley.
    def rim(t, z):
        return 4200 + 11600 * math.cos(t), 400 + 11600 * math.sin(t), z + 1800

    for j in range(96):
        u, v = j / 96, (j + 1) / 96
        a, b = (u - .32) * math.tau, (v - .32) * math.tau
        picture(peaks, (rim(a, -6800), rim(b, -6800), rim(b, 22000), rim(a, 22000)),
                ((u, 0), (v, 0), (v, 1.8), (u, 1.8)))
    return {'efforts':0}

THEME={'lay':route,'road_builder':road,'land_builder':land,'road_half_width':3.85,'terrain':{'sea':False},'land':{'mid':0x85885F},'sky':[0xD0D9E0,0xB6CEE2,0x96BADA,0x6497C6,0x477DB3],'haze':0xCBD5DB,'light':[0xFFF1D7,1.44],'fill':[0xC6D9ED,0x998C72],'sun_altitude':.77,'sun_azimuth':-.91}
