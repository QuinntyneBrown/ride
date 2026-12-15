"""The Palouse wheat-hill road between a harvest farm, Colfax siding and Steptoe Butte."""
import math
from worldkit import Painted,lin,smooth
from iten_landmarks import picture,pictured,site
from bondi import beam

UV=((0,0),(1,0),(1,1),(0,1))
PROFILE=((0,742),(1100,767),(2600,728),(3800,758),(5500,740),(6900,776),(8200,722),(9800,758),(12400,786),(13500,750),(14900,782),(16000,756),(17620,798),(18153,776))


def route(course,theme,bc):
    stages=bc.stages(course['plan']);length=stages[-1]['to']
    mean=sum((s['to']-s['from'])*s['level'] for s in stages)/length
    def height(d):
        d=max(0,min(d,length))
        for (a,lo),(b,hi) in zip(PROFILE,PROFILE[1:]):
            if d<=b:
                work=sum((s['level']-mean)*max(0,min(d,s['to'])-s['from']) for s in stages)
                return lo+(hi-lo)*smooth(a,b,d)+5.1*math.sin(d/149)+.00045*work
        return PROFILE[-1][1]
    def head(d):return .24*math.sin(d/233)+.20*math.sin(d/549)-.09*math.cos(d/132)
    rows=[];x=y=0
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;h=head(d);z=height(d)
        rows.append(dict(d=d,x=x,y=y,z=z,h=h,k=head(d+.5)-head(d-.5),g=100*(height(d+bc.STEP)-z)/bc.STEP))
        x+=bc.STEP*math.cos(head(d+bc.STEP*.5));y+=bc.STEP*math.sin(head(d+bc.STEP*.5))
    return rows,stages,length,mean,.14


def road(r,st,length,col,bc):
    b=bc.Builder('PalouseLanes','terrain');b.colours=[]
    for i,p in enumerate(r.s[:-1]):
        d=p['d'];gravel=4910<d<6030
        stripes=((-4.47,4.47,.01,0x896349),(-3.67,3.67,.038,0xAB8156),(-2.15,-1.65,.057,0x906F56),(1.65,2.15,.057,0x906F56)) if gravel else ((-4.44,4.44,.012,0x9A8E72),(-3.65,3.65,.041,0x3F414A),(-.16,-.055,.061,0xF2BE32),(.055,.16,.061,0xF2BE32),(-3.26,-3.15,.061,0xDFDCD0),(3.15,3.26,.061,0xDFDCD0))
        if gravel:
            stripes += ((-.39,.39,.06,0xBC945A),(-3.43,-3.22,.059,0x926641),(3.22,3.43,.059,0x926641))
        else:
            stripes += ((-3.72,-3.63,.046,0x4B423A),(3.63,3.72,.046,0x4B423A))
        for a,e,z,c in stripes:
            b.quad(r.at(i,a,z),r.at(i+1,a,z),r.at(i+1,e,z),r.at(i,e,z));b.colours.extend([lin(c)]*4)
    b.build(col)


def swells(d,v):
    # Long oblique loess crests drift in and out of phase across the section.
    return (29*math.sin(d/205+v/128)+22*math.sin(d/356-v/108)+15*math.cos(d/99+v/158)+7*math.sin(d/64-v/88))


def height(r, i, v):
    d = r.s[i]['d']
    # Leave a level cross section close to the road and through the farmyards.
    apron = max(1 - smooth(56, 104, abs(d - yard)) for yard in (2796, 5510, 8290))
    edge = 18 + 44 * apron
    spread = smooth(edge, edge + 85, abs(v))
    overlook = smooth(16100, 17360, d) * (1 - smooth(17790, 18400, d)) * smooth(4, 99, v)
    relief = swells(d, v) - swells(d, 0) * .42 - 5 + 9 * smooth(110, 510, abs(v))
    return r.s[i]['z'] - .14 - 109 * overlook + spread * relief * (1-.69*overlook)


def land(r, col, theme, bc):
    b = bc.Builder('LoessFields', 'terrain')
    b.colours = []
    section = (4, 7, 11, 18, 29, 42, 59, 81, 109, 143, 181, 226, 277, 341, 417,
               512, 625, 773, 940, 1170, 1430, 1830, 2320)
    offsets = [-v for v in reversed(section)] + [0, *section]
    palette = (0xCD8028, 0xF9CA61, 0x81A43D, 0xD88C33, 0x557C38, 0xEFB043,
               0xBE772F, 0xF8D17E, 0x8F9D37)
    violet = lin(0x514568)
    gold = lin(0xEDAB3A)

    def point(i, v):
        s = r.s[i]
        x, y, _ = r.at(i, v)
        f = smooth(30, 145, abs(v))
        return x + (s['x'] - x)*f, y + (s['y'] + v - y)*f, height(r, i, v)

    def colour(i, v):
        d = r.s[i]['d']
        if abs(v) <= 7:
            return lin(0x916232 if abs(v) < 7 else 0xA87929)
        slope = (swells(d+4, v) - swells(d-4, v))/8
        side = (swells(d, v+4) - swells(d, v-4))/8
        shade = smooth(-.38, .43, .7*slope - side + .15*math.sin(d/110 - v/52))
        # Use the same samples on adjacent quads so boundaries follow long, curved swaths.
        band = (d + 125*math.sin(v/89))/203 + 1.52*math.sin(v/129 + d/413) + .36
        seed = math.floor(band)
        blend = smooth(.33, .51, band - seed)
        a = lin(palette[seed % len(palette)])
        b = lin(palette[(seed + 1) % len(palette)])
        edge = smooth(9, 72, abs(v))
        return tuple((1-edge)*gold[j] + edge*((a[j] + blend*(b[j]-a[j]))*(.26+.8*shade)
                      + violet[j]*(1-shade)*.95) for j in range(3)) + (1,)

    def row(i):
        return [(point(i, v), colour(i, v)) for v in offsets]

    prev = row(0)
    for i in range(4, len(r.s), 4):
        current = row(i)
        for j in range(len(offsets)-1):
            vertices = prev[j], current[j], current[j+1], prev[j+1]
            b.quad(*(v[0] for v in vertices))
            b.colours.extend(v[1] for v in vertices)
        prev = current
    b.build(col)

    def sample(x, y):
        _, i, _ = r.tree.find((x,y,0))
        s = r.s[i]
        v = (y-s['y'])*math.cos(s['h']) - (x-s['x'])*math.sin(s['h'])
        return height(r, i, v)

    return None, sample


def lettering(art, at, x, y, z, text, size, colour):
    """Raised signwriter's capitals, left to right on the approach face."""
    paths = {
        'A': ['072', '35'], 'C': ['8763012'], 'E': ['8763012', '34'],
        'F': ['87630', '34'], 'L': ['63012'], 'O': ['678521036'], 'P': ['03678543'],
        'S': ['876345210'], 'U': ['6301258'], 'X': ['08', '62'],
    }
    for i, char in enumerate(text):
        def pt(index):
            j = int(index)
            u = (i-(len(text)-1)*.5)*2.8 + (j%3-1)*.87
            return at(x, y - size*u, z + (j//3-1)*size*1.55)
        for path in paths[char]:
            for a, b in zip(path, path[1:]):
                beam(art, pt(a), pt(b), size*.39, size*.34, lin(colour))


def shade(art,road,d,y,length,width,col,skew=0,level=-.019):
    """Low light rakes the yard. Follow its grade with a tapered patch."""
    def edge(j):
        a = math.tau*j/20
        t = math.cos(a)*length
        return road.pos(d+t, y+skew*t+width*math.sin(a),level)
    center = road.pos(d,y,level)
    for j in range(20):
        art.face((center,edge(j),edge(j+1)),(lin(col),)*3)


def field_edges(k,art):
    # Blades rise from the coarse margin near the wheel fence. Keep the bare
    # gravel apron continuous wherever a road or drive enters a field.
    sites = ((-14,64), (66,151), (2710,2761), (2794,2840), (5483,5566),
             (6124,6160), (7690,7745), (10800,10886), (12259,12412), (17539,17670))
    for a,b in sites:
        for side in (-1,1):
            if a==5483 and side<0:
                continue
            for d in range(a,b):
                for clump in range(3):
                    y = (4.54+clump*.36+k.rng.uniform(.03,.21))*side
                    at,h = site(k,d+k.rng.random(),y)
                    tint = k.rng.choice((0xA79036,0xA8852E,0xC29231,0xB79024,0x82712A))
                    for j in range(4):
                        u = k.rng.uniform(-.29,.29)
                        v = k.rng.uniform(-.16,.16)
                        c = k.rng.uniform(-.22,.08)
                        height = (.25+.12*clump)*k.rng.uniform(.45,1.17)
                        art.face((at(u-.036,v,-.22),at(u+.062,v+.04,-.22),at(u+c,v-.05,height)),
                                 (lin(0x6B5027),lin(tint),lin(0xEAC257)))

    # In the middle distance dark stands grow at field boundaries. Keep the
    # foreground open at the wheel fence and frame the cut slopes behind it.
    for start,side,count in ((165,-23,6),(242,36,12),(492,-34,9),(2738,-37,5),(2834,36,15),
                             (5682,-36,9),(12556,39,9),(17181,-33,6)):
        for j in range(count):
            d = start + j*5.6
            at,h = site(k,d,side+3.8*math.sin(.61*j))
            tall = k.rng.uniform(3.2,8.8)
            art.tube(at(0,0,-4.2),.38,.19,tall+3.34,lin(0x39282B),lin(0x665143),7)
            for l in range(4):
                x = 2.19*math.sin(2*l+.19*j)
                y = 1.9*math.cos(l)
                z = tall - k.rng.uniform(.61,2.84)
                r = k.rng.uniform(1.98,3.55)
                beam(art,at(0,0,tall-3.64),at(x,y,z-.78),.22,.23,lin(0x524332))
                art.tube(at(x,y,z-2.42),.68,r,2.42,lin(0x202636),lin(0x3D5528),7)
                art.tube(at(x,y,z),r,.98,1.55,lin(0x3D5528),lin(0x798338),7,lin(0x96A139))
                for m in (-1,1):
                    point = at(x+m*.61*r,y+1.03,z-1.59)
                    art.tube(point,.38,r*.57,1.42,lin(0x263928),lin(0x526B2E),8)
                    art.tube(at(x+m*.61*r,y+1.03,z-.17),r*.57,.38,1.71,lin(0x526B2E),lin(0x779138),8,lin(0x889942))


def wheel_fence(k, art):
    at, h = site(k, 94, 7.6)
    for side in (-1, 1):
        y = side*2.12
        art.box(at(0,y,-.29), (.72,.71,2.94), h, lin(0x82664B))
        for j in range(8):
            for b in (-1,1):
                art.box(at(-.03,y+b*.187,j*.32), (.74,.35,.297), h,
                        lin((0xC79F6A,0x99775E,0xE5BE88)[(j+b)%3]))
        art.box(at(0,y,2.64), (.9,.86,.16), h, lin(0xE6CC98))
    art.box(at(0,0,.56), (.21,3.91,1.99), h, lin(0xF5DEA1))
    art.box(at(-.12,0,.62), (.12,3.74,1.86), h, lin(0x124369))
    lettering(art, at, -.235, 0, 1.5, 'PALOUSE', .169, 0xFFF8DC)
    for j in range(12):
        a = j*math.tau/12
        b = (j+1)*math.tau/12
        for y in (-.8,.8):
            beam(art, at(-.23,y+.44*math.cos(a),2.08+.135*math.sin(a)),
                 at(-.23,y+.44*math.cos(b),2.08+.135*math.sin(b)), .034,.039,lin(0xEFB648))
    for z in (.86,1.91):
        art.box(at(-.198,0,z), (.04,3.31,.036), h, lin(0xEFB648))

    # One stretch of welded farm wheels, each rim resting on the bottom timber.
    for d in (74,79,84,89,94,99,104,109):
        at,h = site(k,d,-4.9)
        art.box(at(0,0,-.22), (.2,.22,1.74), h, lin(0x744431))
        art.box(at(0,0,1.52), (.232,.236,.08), h, lin(0xCB9766))
        if d == 109:
            continue
        for z in (.12,1.15):
            beam(art, at(0,0,z), k.road.pos(d+5,-4.9,z), .13,.115,lin(0x825539))
        for n in range(3):
            axle, _ = site(k, d+.87+1.65*n, -4.8)
            r = (.61,.74,.66,.55)[(d+n)%4]
            col = lin((0xA24323,0x693726,0x4D3735)[(d+n)%3])
            def spoke(a):
                return axle(r*math.cos(a),0,r+.17+r*math.sin(a))
            parts = 2*(9+n)
            for j in range(parts):
                a = j*math.tau/parts
                beam(art, spoke(a), spoke(a+math.tau/parts), .06,.068,col)
                if j%2 == 0:
                    beam(art, axle(0,0,r+.17), spoke(a), .034,.033,col)
            beam(art,axle(0,-.14,r+.17),axle(0,.14,r+.17),.19,.18,lin(0xCB723F))


def wires(k, art, start, end, side):
    last = []
    for d in range(start, end, 62):
        at,h = site(k,d,side*7.5)
        art.tube(at(0,0,-.37),.133,.085,9,lin(0x422918),lin(0x97683E),8)
        art.box(at(0,0,8.04),(.12,2.45,.16),h,lin(0x67442D))
        row = []
        for i,y in enumerate((-1, 0, 1)):
            art.tube(at(0,y,8.2),.082,.075,.24,lin(0x234F49),lin(0x519989),7)
            tip = at(0,y,8.39)
            if last:
                old = last[i]
                prev = old
                for j in range(1, 9):
                    t = j/8
                    p = tuple(old[n]+(tip[n]-old[n])*t - (3.4*t*(1-t) if n==2 else 0)
                              for n in range(3))
                    beam(art,prev,p,.023,.023,lin(0x47353A))
                    prev = p
            row.append(tip)
        last = row


def granary(art, at, x, y, z, r, ht, steel):
    """Drum with alternating narrow glints, anchor rings and a folded conical cap."""
    def ring(j, height, radius=r):
        a = j*math.tau/24
        return at(x+radius*math.cos(a), y+radius*math.sin(a), z+height)
    for j in range(24):
        angle = j*math.tau/24
        s = math.sin(angle-1.43)
        shade = .67+.3*s+.08*(j%2)
        c = tuple(q*shade for q in lin(0xBFCCD3 if steel else 0xF5E2BC)[:3])+(1,)
        art.face((ring(j,0),ring(j+1,0),ring(j+1,ht),ring(j,ht)),(c,)*4)
        top = (0x84949F, 0xAFBBC0, 0x738591)[j%3]
        art.face((ring(j,ht,r+.18),ring(j+1,ht,r+.18),at(x,y,z+ht+r*.51)),(lin(top),)*3)
    for i in range(1,int(ht)):
        if not steel and i % 4:
            continue
        art.tube(at(x,y,z+i), r+.033,r+.033,.063,lin(0x434D60),lin(0x8193A2),24)
    art.tube(at(x,y,z+ht+r*.44),.38,.38,.45,lin(0x637282),lin(0x889CA1),12,lin(0x9FADB2))
    for side in (-1,1):
        beam(art,at(x-r-.23,y+side*.29,z+.35),at(x-r-.23,y+side*.29,z+ht+.57),
             .067,.06,lin(0x4D4450))
    for j in range(int(ht/.4)):
        beam(art,at(x-r-.23,y-.29,z+.42+j*.4),at(x-r-.23,y+.29,z+.42+j*.4),
             .064,.05,lin(0x5B5562))


def truck(art, anchor, yaw, colour, slope=0, cross=0):
    """Open grain bed with a steel frame, hardwood slats and rounded wheel guards."""
    cs, sn = math.cos(yaw), math.sin(yaw)
    def at(u,v,w):
        return (anchor[0]+u*cs-v*sn,anchor[1]+u*sn+v*cs,anchor[2]+w)
    def box(x,y,z,a,b,c,t):
        art.box(at(x,y,z), (a,b,c), yaw,lin(t))
    def disk(x,y,z,r,width,c):
        def p(t,v):
            return at(x+r*math.cos(t),y+v,z+r*math.sin(t))
        for i in range(16):
            a = i*math.pi/8
            b = a+math.pi/8
            art.face((p(a,-width),p(a,width),p(b,width),p(b,-width)),(lin(c),)*4)
            for j in (-width,width):
                art.face((p(a,j),p(b,j),at(x,y+j,z)),(lin(c),)*3)
    box(.08,0,.56,7.16,1.42,.49,0x36313A)
    box(-1.72,0,.99,1.69,2.34,1.04,colour)
    box(-1.72,0,1.96,1.53,2.17,.7,0x223D50)
    box(-1.72,0,2.64,1.81,2.42,.16,colour)
    box(-2.55,0,1.94,.13,.08,.72,0xD17C37)
    box(-2.96,0,1.04,1.31,1.55,.85,colour)
    box(-3.63,0,1.07,.09,1.27,.72,0x282D38)
    for i in range(6):
        box(-3.694,0,1.13+.108*i,.066,1.17,.043,0xD4C3A1)
    box(-3.79,0,.76,.21,2.49,.25,0xB6B3A6)
    box(1.53,0,1.31,4.85,2.55,.27,0x5A3924)
    for side in (-1,1):
        for x in (-2.53,-.92):
            box(x,side*1.06,2,.13,.13,.71,colour)
        box(-1.74,side*1.18,1.74,.29,.055,.065,0xDFCEB4)
        box(-1.58,side*1.14,.82,1.2,.43,.18,0x635753)
        box(-3.4,side*.99,1.01,.51,.45,.46,colour)
        box(-3.69,side*.99,1.12,.083,.29,.27,0xFFF2BD)
        for x in (-2.71,1.65,2.96):
            y = side*1.11
            foot = .586+x*slope+y*cross
            disk(x,y,foot,.59,.21,0x262230)
            disk(x,y+side*.22,foot,.326,.04,0xBD5028)
            disk(x,y+side*.275,foot,.144,.03,0xD4A365)
            if x < 0:
                for j in range(8):
                    def guard(a):
                        return at(x+.74*math.cos(a),y,foot+.74*math.sin(a))
                    beam(art,guard(j*math.pi/8),guard((j+1)*math.pi/8),.53,.135,lin(colour))
        for i in range(6):
            shade = (0xB36636,0xCD874B,0x935232)[i%3]
            box(1.54,side*1.24,1.57+.209*i,4.84,.09,.191,shade)
            box(1.54+side*2.38,0,1.57+.209*i,.093,2.39,.191,shade)
        for i in range(6):
            box(-.82+i*.95,side*1.335,1.35,.099,.126,1.55,0x65504C)


def wind_pump(k, art):
    # The 18-blade wheel, crank and sliding rod are fixed to this head in PalouseHarvest.
    at, h = site(k, 2788, 8.1)
    iron = lin(0x495367)
    for a in (-1,1):
        for b in (-1,1):
            def post(j, side=1):
                span = 1.08-.147*j
                return at(span*a, span*b*side, -.32+j*1.32)
            beam(art, post(0), post(6), .12,.12,iron)
            for j in range(6):
                beam(art, post(j), post(j+1,-1), .064,.063,iron)
                if b > 0:
                    beam(art, post(j), post(j,-1), .075,.082,iron)
                if a > 0:
                    width = 2.16-.294*j
                    start = post(j)
                    end = (start[0]-width*math.cos(h), start[1]-width*math.sin(h), start[2])
                    beam(art, start, end, .08,.08,iron)
                    top = post(j+1)
                    tip = (top[0]-(width-.294)*math.cos(h),top[1]-(width-.294)*math.sin(h),top[2])
                    beam(art, start, tip, .056,.057,iron)
    art.box(at(0,0,7.18), (1.35,1.35,.1),h,lin(0x70544B))
    art.box(at(0,0,7.59), (.43,.45,.94),h,lin(0x59677B))
    beam(art,at(-.71,0,8.34),at(.59,0,8.34),.21,.21,iron)
    beam(art,at(.17,0,8.34),at(2.9,-1.85,8.67),.094,.091,iron)
    art.face((at(1.81,-1.1,8.12),at(3.35,-2.07,7.95),at(3.35,-2.07,9.43),at(1.81,-1.1,8.75)),
             (lin(0xB74525),)*4)
    art.tube(at(-.863,0,-.39),.21,.21,1.61,iron,iron,9,iron)
    beam(art,at(-.86,0,.73),at(-1.91,0,.73),.13,.13,lin(0x69788A))
    art.tube(at(-2.49,0,-.46),1.31,1.31,1.04,iron,lin(0xCFDADE),18,lin(0x3F7280))
    art.tube(at(-2.49,0,.54),1.34,1.34,.075,iron,lin(0x667282),18)


def dairy(k, art):
    # Yard and drive are continuous with the shoulder on this 5.5% ascent.
    road = k.road
    for d in range(2756, 2828, 4):
        width = 4.42 if 2772 <= d < 2780 else 6.1
        for a, b, c in ((width,12.8,0xBF9563),(12.8,28.7,0xBD8953),(28.7,39,0x927740)):
            art.face((road.pos(d,a,-.055),road.pos(d+4,a,-.055),road.pos(d+4,b,-.055),
                      road.pos(d,b,-.055)),(lin(c),)*4)
    for d, side in ((2771,-1),(2779,1)):
        for i in range(4):
            at, h = site(k,d+side*i*3.1,6.36)
            art.box(at(0,0,-.28),(.18,.16,1.56),h,lin(0x5A3825))
            if i == 3:
                continue
            for z in (.34,.99):
                beam(art,at(0,0,z),road.pos(d+side*(i+1)*3.1,6.36,z),.11,.11,lin(0xBB8247))

    at, h = site(k,2792,20.8)
    def box(x,y,z,a,b,c,t):
        art.box(at(x,y,z),(a,b,c),h,lin(t))
    cream, claret, red = 0xFFF2CC,0x76222C,0xD42A22
    box(0,0,-1.2,19.2,13.6,1.82,0x695550)
    box(0,0,-.56,19,13.5,5.63,red)
    # A high round-arched roof. Curved ribs overhang the gable on either side.
    profile = [(-7.05,4.53),(-6.51,6.52),(-5.62,8.37),(-4.2,9.84),(-2.34,11.18),(0,12)]
    profile.extend([(-y,z) for y,z in reversed(profile[:-1])])
    for j, ((a,z),(b,w)) in enumerate(zip(profile,profile[1:])):
        c = lin((0x384353,0x3B4759,0x475366,0x546577,0x68788C,
                 0x8F9DAB,0xBEC6C0,0xABBABB,0x9DA8B0,0x8D98A2)[j])
        art.face((at(-10,a,z),at(10,a,z),at(10,b,w),at(-10,b,w)),(c,)*4)
        for x in (-9.53,9.53):
            art.face((at(x,a,4.37),at(x,a,z),at(x,b,w),at(x,b,4.37)),(lin(red),)*4)
            beam(art,at(x*1.05,a,z),at(x*1.05,b,w),.22,.255,lin(cream))
        for i in range(-8,9,2):
            beam(art,at(i,a,z+.045),at(i,b,w+.045),.055,.077,lin(0x354757))
    for y in (-6.65,6.65):
        box(0,y,4.23,19.65,.34,.23,cream)
        for i in range(-9,10):
            box(i,y*1.02,-.33,.089,.14,4.67,0x9C2627)
            if i%3 == 0:
                box(i,y*1.035,1.62,1.28,.105,1.52,cream)
                box(i,y*1.045,1.73,1.07,.076,1.28,0x223445)
                box(i,y*1.055,1.72,.082,.085,1.32,cream)
    for x in (-5.85,5.85):
        box(x,0,11.43,1.68,1.58,1.72,cream)
        box(x,0,12.07,1.71,1.61,.85,0x334151)
        for i in range(3):
            box(x,0,12.13+i*.27,1.79,1.69,.063,cream)
        art.roof(at(x,0,13.13),1.62,1.56,.76,h,lin(0x4B5865))
    for i in range(-10,11):
        y = i*.622
        top = max(4.7,min(w for b,w in profile if abs(b) <= abs(y)+.92))
        box(-9.586,y,4.46,.15,.064,top-4.5,0xBD2F29)
    for y in (-6.58,6.58):
        box(-9.59,y,-.52,.19,.22,5,cream)
    box(-9.76,0,5.43,.21,13.37,.22,cream)
    box(-9.63,0,-.5,.23,6.52,5.92,claret)
    for side in (-1,1):
        y = side*1.62
        box(-9.78,y,-.52,.17,3.11,5.7,0xA61F21)
        for end in (-1,1):
            box(-9.91,y+end*1.54,-.5,.114,.143,5.78,cream)
            beam(art,at(-9.92,y-1.48*end,-.29),at(-9.92,y+1.48*end,5.13),.13,.16,lin(cream))
        box(-9.94,y,5.12,.12,3.16,.16,cream)
    for y,z in ((-4.87,1.67),(4.87,1.67),(0,7.16)):
        box(-9.71,y,z,.18,1.79,2.1,cream)
        box(-9.83,y,z+.13,.15,1.53,1.82,0x1E3544)
        box(-9.94,y,z+.1,.09,.112,1.89,cream)
        box(-9.94,y,z+1.01,.09,1.59,.1,cream)
    granary(art, at, -7.4,12.03,-1.36,3.24,15.3,True)
    shade(art,road,2790,25,13.8,12.5,0x755243,.084)
    shade(art,road,2788,9.24,4.1,2.36,0x74503A,.21)
    shade(art,road,2775.5,22.47,4.78,2.56,0x523936,-.426,.009)
    truck(art,road.pos(2776,22.05,-.042),h-.652,0xDB5519,.042,-.024)
    wind_pump(k,art)

    at,h = site(k,2809,-21)
    box(0,0,-.8,12,8,6.91,0xFBDEAE)
    art.roof(at(0,0,6.08),12.7,8.45,3.71,h,lin(0x3E4659))
    box(0,0,3.09,12.17,8.19,.18,0x8C7848)
    for x in range(-5,6,2):
        for z in (1,4):
            box(x,4.07,z,1.21,.24,1.44,0x2D4A59)
    for y in (-2.59,0,2.59):
        box(-6.13,y,3.83,.23,1.16,1.62,0x2D4A59)
        box(-6.94,y,-.33,.14,.14,3.28,0xFBEDCB)
    box(-7.11,0,2.87,2.7,8.52,.29,0x626275)
    box(-6.09,0,-.09,.23,1.5,2.59,0x735437)
    box(3,2.27,7.16,.81,.81,2.98,0x74443A)
    # The porch faces the drive. The roadside elevation catches the setting sun.
    for j in range(24):
        z = j*.232
        box(0,4.031,z,12,.06,.033,0xD1B696)
        box(-6.028,0,z,.054,8,.035,0xD1B696)
    for x in range(-5,6,2):
        for z in (1,4):
            box(x,4.218,z,.064,.051,1.43,0xF9E4B7)
            box(x,4.221,z+.81,1.25,.067,.069,0xF4CB9B)
            box(x,4.227,z,1.42,.31,.115,0xE2CBAC)
            for side in (-1,1):
                box(x+side*.75,4.17,z+.12,.23,.12,1.32,0x527063)
    box(-7.33,0,-.63,2.72,8.28,1.17,0xC5A677)
    for j in range(4):
        box(-8.79-j*.28,0,-.72,.381,2.49,1.21-j*.16,0xB79979)
    for side in (-1,1):
        box(-6.19,side*2.51,.92,.21,1.43,1.54,0x2B3F4F)
        for y in (1.1,2.13,3.77):
            box(-8.46,side*y,.51,.143,.146,2.44,0xEFF0D3)
        box(-8.41,side*2.52,1.42,.18,2.92,.13,0xF5E9C1)
        for j in range(8):
            box(-8.39,side*(1.18+j*.37),.49,.066,.064,.93,0xEFDCC2)
    shade(art,road,2808,-22,10.2,9.24,0x795539,.28)
    for side in (-1,1):
        y = -13+side
        for j in range(9):
            d = 2794+j*2.63
            art.tube(road.pos(d,y,-.35),.071,.068,1.46,lin(0x957247),lin(0xF5DFAF),6)
            if j:
                for z in (.41,.84):
                    beam(art,road.pos(d-2.63,y,z),road.pos(d,y,z),.1,.12,lin(0xDFCAA2))
        for j in range(13):
            p = road.pos(2795+j*1.62,y+.37*math.sin(1.45*j),-.38)
            art.tube(p,.91,.77,1+.45*math.sin(j*.32),lin(0x534B21),lin(0x6A823D),7,lin(0x829341))
    at,h = site(k,2771,-5.48)
    box(0,0,-.25,.13,.135,1.32,0x574233)
    box(0,0,1.07,.42,.64,.29,0x537788)
    box(0,0,1.36,.291,.64,.084,0x8FA7AF)
    box(-.24,0,1.26,.046,.036,.36,0xD43D29)
    box(-.24,-.073,1.57,.052,.165,.11,0xFA4121)



def country(k, art, flora, clouds):
    field_edges(k,art)
    wheel_fence(k,art)
    dairy(k,art)
    for a,b,side in ((-65,410,1),(858,1520,-1),(2365,3010,-1),(3700,4150,1),
                     (4890,5840,1),(6430,7230,1),(8819,9510,-1),(10300,11110,1),
                     (12170,12620,-1),(13490,14740,1),(15500,16420,-1)):
        wires(k,art,a,b,side)

    def crop(at, yaw, index, width, tall):
        x = width*.5*math.cos(yaw)
        y = width*.5*math.sin(yaw)
        a = index/3+.001
        b = (index+1)/3-.001
        picture(flora,(at(-x,-y),at(x,y),at(x,y,tall),at(-x,-y,tall)),
                ((a,0),(b,0),(b,1),(a,1)))

    def patch(d, side, start, end, count, height, variant):
        for j in range(count):
            y = side*k.rng.uniform(start,end)
            at,h = site(k,d+k.rng.uniform(-3.2,3.2),y)
            top = height*k.rng.uniform(.75,1.32)
            crop(lambda a,b,c=0: at(a,b,c-.26),h+k.rng.uniform(.45,2.61),variant,top*1.58,top)

    # Repeating windrows keep the close verge continuous. Different field edges emerge at the bends.
    for d in range(-62,18250,8):
        if 2742 < d < 2820 or 5435 < d < 5569 or 8070 < d < 8440 or 17570 < d < 17713:
            continue
        for side in (-1,1):
            if 64 <= d <= 252 or 12245 <= d <= 12440:
                patch(d,side,6.64,15,44,1.18,0)
                patch(d,side,5.39,8,12,.94,0)
            else:
                grain = int((d+side*183)/422)%2
                patch(d,side,5.8,10.7,5,1.13 if grain else 1.36,grain)
    for d in range(2726,2832,4):
        patch(d,-1,5.43,12.25,24,1.01,1)
        if d < 2764 or d > 2798:
            patch(d,1,5.45,6.25,4,.91,0)

    # Poplar windbreaks mark changes of parcel and give the houses a scale.
    for start,side,count in ((225,-16,6),(1322,17,5),(2769,40,11),(2791,-29,8),
                             (3810,-17,3),(5972,17,6),(6950,-16,7),(8281,48,13),
                             (9421,17,6),(11750,-17,8),(12972,-17,9),(14798,17,6),(15702,-16,3)):
        for j in range(count):
            d = start+j*5.7
            at,h = site(k,d,side+k.rng.uniform(-.5,.5))
            tall = k.rng.uniform(11.9,18.2)
            for angle in (.33,1.8):
                crop(lambda a,b,c=0: at(a,b,c-.42),h+angle,2,tall*.41,tall)
            art.tube(at(0,0,-.56),.31,.17,4.82,lin(0x332625),lin(0x654F31),6)

    # Broken banks of cumulus catch the low sun. Their bases stay above the nearby crests.
    for d in range(307, 18219, 421):
        y = k.rng.choice((-1,1))*k.rng.uniform(22,275)
        at,h = site(k,d,y)
        z = k.rng.uniform(59,109)
        w = k.rng.uniform(142,294)
        picture(clouds,(at(0,w*.5,z),at(0,-w*.5,z),at(0,-w*.5,z+w*.29),
                        at(0,w*.5,z+w*.29)),UV)


def harvest(k, art, flora, machines):
    road = k.road
    # The camera sees the machine in three-quarter view, with stubble extending
    # back from the reel and the next strip of standing wheat on its far side.
    def sheaves(d, y, count, height):
        for i in range(count):
            at,h = site(k, d+k.rng.uniform(-.47,.47), y+k.rng.uniform(-.21,.21))
            theta = h+k.rng.uniform(.51,2.51)
            w = k.rng.uniform(.59,.89)
            x = w*math.cos(theta)
            v = w*math.sin(theta)
            z = height*k.rng.uniform(.82,1.22)
            picture(flora, (at(-x,-v,-.264),at(x,v,-.264),at(x,v,z),at(-x,-v,z)),
                    ((0,0),(.331,0),(.331,1),(0,1)))

    for d in range(5440,5560):
        for y in (6.1,8.4,12.8):
            sheaves(d,y,3,1.03)
        for y in (-6,-7,-8):
            sheaves(d,y,2,.91)
        if d <= 5489:
            for y in range(-18,-8):
                sheaves(d,y,2,.84)
        if d < 5506:
            for y in (-20,-21,-23,-25,-27,-29):
                if d <= 5499 or y >= -21:
                    sheaves(d,y,2,1.17)
        for j in range(6):
            v = k.rng.uniform(-3.59,3.59)
            u = d+k.rng.uniform(-.4,.4)
            w = k.rng.uniform(.023,.086)
            tone = lin(k.rng.choice((0xCCA171,0x674933,0x876240,0xDAAF73)))
            art.face((road.pos(u,v,.064),road.pos(u-.05,v+w,.067),road.pos(u+w,v+w*.63,.071)),
                     (tone,)*3)

    for row in range(12):
        for d in range(5489,5550,2):
            y = -8.5-.83*row+.003*(d-5518)**2
            a = y+.17*math.sin(d*.7)
            for edge in range(2):
                colour = lin(0xEBC359 if edge else 0xAA6829)
                z = -.073+edge*.029
                art.face((road.pos(d,a,z),road.pos(d+2,a,z),road.pos(d+2,a+.29,z),
                          road.pos(d,a+.29,z)),(colour,)*4)
    shade(art,road,5495,-12.42,5.7,2.14,0x7A4A29,-.14,-.027)
    shade(art,road,5492,-13.19,1.52,4.81,0x80532E,1.17,-.034)
    shade(art,road,5500,-39.11,5.44,2.61,0x8E5E33,.14)
    shade(art,road,5500,-46.32,4.27,1.82,0x84522E,-.28)

    at,h = site(k,5500,-39)
    yaw = h-.28
    # Centre the bed beneath the spout, 7.19m to the right of the body.
    def offset(u,v,z):
        return at(math.cos(-.28)*u-math.sin(-.28)*v,math.sin(-.28)*u+math.cos(-.28)*v,z)
    truck(art, offset(-.03,-7.19,-.193), yaw, 0xF3E3BD,.026,.007)
    art.box(offset(1.51,-7.19,1.66),(4.56,2.24,.59),yaw,lin(0xDC9633))
    art.roof(offset(1.51,-7.19,2.24),3.94,1.58,.53,yaw,lin(0xE4AF48))

    # Farther machines are the original illustrated atlas at the edge of the field.
    for i, d in enumerate((5578,5588)):
        at,h = site(k,d,-21-i*6)
        x,y = 2.32,3.44
        a,b = i*.5+.001,(i+1)*.5-.001
        picture(machines,(at(-x,y,-.31),at(x,-y,-.31),at(x,-y,3.26),at(-x,y,3.26)),
                ((a,0),(b,0),(b,1),(a,1)))


def siding(k, art):
    # The mesh and runtime share a straight graded datum through this bend.
    # Keep the three cars clear of both stops at the two ends of the shunt.
    at,h = site(k,8288,13.5)
    grey = lin(0x495262)
    def rail(u,v,z):
        return at(u,v,z+.025*u)
    for i in range(-72,60,2):
        for lo,hi,z1,z2,tint in ((-2.78,-1.59,-1.2,.49,0x776653),
                                  (-1.59,1.59,.49,.49,0x87786A),(1.59,2.78,.49,-1.2,0x695E53)):
            art.face((rail(i,lo,z1),rail(i+2,lo,z1),rail(i+2,hi,z2),rail(i,hi,z2)),(lin(tint),)*4)
        for j in range(3):
            art.box(rail(i+2*j/3,0,.48), (.21,2.76,.162),h,lin(0x5A443B))
        for side in (-1,1):
            y = side*.73
            beam(art,rail(i,y,.731),rail(i+2,y,.731),.096,.189,grey)
            beam(art,rail(i,y,.827),rail(i+2,y,.827),.157,.07,lin(0xACABA3))
    for u in (-71,58):
        for side in (-1,1):
            beam(art,rail(u,side*.73,.84),rail(u,side*.73,1.71),.22,.29,grey)
        art.box(rail(u,0,1.38),(.37,2.62,.43),h,lin(0xAB3428))

    # Grain drums and side-by-side headhouses, with a transfer gallery and a
    # separate high loading frame. No chutes cut through a passing wagon.
    def box(x,y,z,a,b,c,t):
        art.box(at(x,y,z),(a,b,c),h,lin(t))
    at,h = site(k,8298,13.5)
    for j in range(5):
        x = -10.4+j*6.48
        granary(art,at,x,13.38,-1.37,3.14,19.4,False)
        box(x,13.38,18.27,1.22,1.62,3.02,0x6B7779)
        beam(art,at(x,11.82,17.89),at(x-1,4.72,8.71),.51,.58,lin(0x677987))
        box(x-1,4.72,6.41,1.16,1.19,2.92,0x7F8589)
        for y in (4.71,6.41):
            box(x+1,y,-1.07,.24,.26,9.64,0x525661)
        if j < 4:
            beam(art,at(x+1,4.71,1.26),at(x+7.48,4.71,7.74),.13,.15,grey)
            beam(art,at(x+1,4.71,7.74),at(x+7.48,4.71,1.26),.13,.15,grey)
        for u in (-2,2):
            box(x+u,12.31,19.07,.22,.21,2.37,0x675F5F)
    box(2.5,5.54,7.87,35.62,2.67,.68,0x697078)
    box(2.57,13.34,20.87,34.74,2.84,1.83,0xDBD7C6)
    box(2.57,13.34,22.69,35.23,3.19,.34,0x586575)
    for j in range(16):
        box(-13.46+2*j,11.86,21.42,1.34,.132,.72,0x475466)
    for y in (4.14,6.91):
        for j in range(30):
            box(-14.5+j*1.17,y,8.54,.066,.091,1.15,0xCA902D)
        box(2.51,y,9.59,35.19,.086,.094,0xDC9F3D)
    box(-16.39,12.16,-1.78,6.56,7.63,27.07,0xE5DCCC)
    box(-16.39,12.16,24.14,7.13,8.18,2.07,0x818E90)
    art.roof(at(-16.39,12.16,26.19),7.1,8.18,1.48,h,lin(0x586071))
    box(-19.79,12.16,15.45,.27,7.64,3.32,0x2C4B63)
    lettering(art,at,-20,12.16,17.04,'COLFAX',.388,0xFFE9B3)
    for j in range(4):
        box(-19.98,9.23+1.91*j,24.39,.193,1.1,1.06,0x1F394D)
    for j in range(7):
        box(-19.93,11.13,1.63+j*1.77,.16,2.67,.91,0x52636C)
    for x in (-7.71,-1.58,4.56):
        granary(art,at,x,21.62,-1.54,2.77,13.33,True)
    for y in (8.83,10.4):
        box(-14.1,y,-1.19,.49,.45,25.64,0x637583)

    # Timber depot and high platform.
    at,h = site(k,8288,13.5)
    box(-39,12,-2.46,22.41,9.64,2.52,0x63504A)
    box(-39,13,-.12,18.31,6.21,4.32,0xDAA25D)
    art.roof(at(-39,13,4.14),20,9.21,2.43,h,lin(0x6D3230))
    for j in range(6):
        x = -46+2.84*j
        box(x,8.11,-.12,.162,.169,4.67,0x53423F)
        if j%3:
            box(x,9.83,1.27,1.71,.19,1.81,0xFBE6C2)
            box(x,9.71,1.43,1.44,.17,1.52,0x294055)
            box(x,9.58,2.01,1.43,.092,.083,0xF4D99F)
        else:
            box(x,9.81,.13,2.62,.33,3.51,0x663C2B)
            for a in (-1,1):
                beam(art,at(x+a*1.19,9.61,.21),at(x-a*1.19,9.61,3.53),.091,.112,lin(0xD5BD9B))
    for j in range(5):
        box(-32+2.02*j,5.46,-1.43,1.77,1.36,2.27,0xA57743)
    for x in range(-34,-21,4):
        box(x,4.38,-.47,.115,.128,1.97,0x583F34)
    for z in (.29,1.38):
        box(-28,4.38,z,12,.11,.12,0x7C4930)


def main_street(k, art):
    road = k.road
    for d in range(8184,8396,4):
        for a,b,c,z in ((4.41,11.45,0xBB965D,-.058),(-4.39,-6.39,0x7C7774,.001),
                        (-6.39,-15,0xCEB993,.167)):
            art.face((road.pos(d,a,z),road.pos(d+4,a,z),road.pos(d+4,b,z),road.pos(d,b,z)),
                     (lin(c),)*4)
        beam(art,road.pos(d,-6.39,.032),road.pos(d+4,-6.39,.032),.221,.286,lin(0xAAA299))

    stores = ((8268,0xA24E31,0x266B6D),(8280,0xBE7146,0x962D2D),(8292,0xE5BE74,0x275B59),
              (8304,0x893727,0xC27931),(8316,0xF0C782,0x244C5E),(8328,0x8D5033,0x366449))
    for i,(d,brick,trim) in enumerate(stores):
        at,h = site(k,d,-16.3)
        def box(x,y,z,a,b,c,t):
            art.box(at(x,y,z),(a,b,c),h,lin(t))
        top = (8.42,9.64,8.33,8.94,10.79,8.46)[i]
        cream = 0xF4D9A6
        box(0,0,-1,11.78,11.4,top+1,brick)
        for z,w,t in ((top,.42,cream),(top-.58,.19,trim),(3.78,.16,cream)):
            box(0,0,z,12.04,11.85,w,t)
        for x in (-5.27,5.27):
            box(x,5.73,.08,.71,.45,top-.21,cream)
        for j in range(-2,3):
            x = j*2.04
            box(x,5.74,4.62,1.52,.22,2.64,cream)
            box(x,5.89,4.81,1.27,.122,2.28,0x26394E)
            box(x,6,6.04,1.34,.093,.106,cream)
            box(x,6.03,4.49,1.83,.392,.19,trim)
            box(x,5.83,.36,1.91,.32,2.88,trim)
            box(x,6,.69,1.63,.121,2.18,0x2A4652)
            box(x,6.06,2.18,1.79,.124,.094,cream)
            box(x,6.13,.31,1.89,.163,.39,0x654A35)
        for j in range(17):
            x = (j-8)*.594
            colour = lin(cream if j%2 else trim)
            art.face((at(x-.297,6,3.65),at(x+.297,6,3.65),
                      at(x+.297,7.63,2.95),at(x-.297,7.63,2.95)),(colour,)*4)
            art.box(at(x,7.59,2.68),(.589,.104,.29),h,colour)
        for j in range(12):
            box(-5.31+j*.96,5.949,top-.44,.29,.48,.44,cream)

        # Continue the window reveals and awning around the leading corner.
        if i==0:
            for y in (-4.21,-2.1,0,2.1,4.21):
                for z in (.78,4.67):
                    box(-5.96,y,z,.19,1.66,2.62,cream)
                    box(-6.1,y,z+.18,.11,1.36,2.26,0x273849)
                    box(-6.17,y,z+1.59,.083,1.39,.119,cream)
                box(-5.99,y,top-.42,.28,.48,.41,cream)
            box(-6.44,0,3.41,1.89,11.73,.33,trim)
            for j in range(19):
                box(-7.36,-5.39+j*.6,3.02,.124,.598,.48,cream if j%2 else trim)
            box(-6.23,4.77,3.98,.34,2.48,3.82,trim)
            for j in range(3):
                box(-6.44,4.77,4.36+j*1.46,.13,1.98,.113,cream)
            lettering(art,at,-6.55,4.77,6.55,'CAFE',.171,0xFFF8D6)
        for j in range(2):
            x = 3.11-6.22*j
            box(x,8.35,.074,1.76,.731,.56,0x713C2C)
            for m in range(7):
                pos = at(x-.68+m*.224,8.34,.61)
                art.tube(pos,.11,.249,.36,lin(0x405628),lin(0x698338),7,
                         lin(0xD12E26 if m%2 else 0xE85352))
        art.tube(at(-4.78,8.81,-.46),.135,.081,4.89,lin(0x2A3541),lin(0x313D44),8)
        art.tube(at(-4.78,8.81,4.42),.12,.29,.58,lin(cream),lin(0xFFEBB3),8)
        art.tube(at(-4.78,8.81,5),.38,.044,.37,lin(0x212433),lin(0x323743),8)


def summit(k,art):
    """A solid summit with a single climbing spiral cut into its flanks."""
    mesh = pictured(k,'ButteView')
    at,h = site(k,12620,584)
    base = 665-k.road.pos(12620)[2]
    def ring(t,q,shoulder=0,lift=0):
        # The silhouette bends on the same ridges that guide the service road.
        shape = 1+.084*math.sin(3*t+.27)+.047*math.cos(5*t)+.033*math.sin(8*t+3*q)
        radius = 20+441*shape*(1-q)**1.014
        return at((radius+shoulder)*math.cos(t)+31*q,
                  (.82*radius+shoulder)*math.sin(t),base+302*q+lift)
    for j in range(96):
        for i in range(20):
            def point(a,b):
                t = a*math.tau/96
                q = b/20
                u = .5+.46*(1-q)*math.sin(t+1.76)
                return ring(t,q),(u,.076+.765*q)
            quad = (point(j,i),point(j+1,i),point(j+1,i+1),point(j,i+1))
            picture(mesh,tuple(p for p,_ in quad),tuple(uv for _,uv in quad))
        art.face((ring(j*math.tau/96,1),ring((j+1)*math.tau/96,1),
                  at(31,0,base+302)),(lin(0x8F7958),)*3)
    def winding(j,shift,rise):
        t = j/364
        return ring(-2.14+5.41*math.pi*t,.185+t*.811,shift,rise)
    for j in range(364):
        for a,b,z1,z2,col in ((-1,1,1,1,0xE4C180),(1,10,1,1,0x48424A),
                             (10,13,1,1,0xD7BF93),(13,6,1,-9,0x93805D)):
            art.face((winding(j,a,z1),winding(j+1,a,z1),winding(j+1,b,z2),winding(j,b,z2)),
                     (lin(col),)*4)
    # Pale irregular ledges alternate with darker gullies, seated directly
    # against the same deformed slope as the winding road.
    for arc,limit in ((-2.6,23),(-1.68,13),(-1.18,17)):
        def ledge(i,low):
            q = .866+.033*math.sin(8*arc+.19*i)
            if low:
                q -= .074+.033*math.sin(i*1.474)
            return ring(arc+i*.028,q,6+1.53*math.cos(.87*i))
        for j in range(limit):
            top = lin((0xAE8F6C,0x937A60,0xC5A780,0x846C56)[j%4])
            soil = lin(0x58472D)
            art.face((ledge(j,True),ledge(j+1,True),ledge(j+1,False),ledge(j,False)),
                     (soil,soil,top,top))
    for i,(x,y,rise) in enumerate(((24,4,33),(34,-3,51),(43,1,25))):
        art.box(at(x,y,base+301),(4,4,4),h,lin(0xEDDAAF))
        def guy(j,side):
            return at(x+side*(1.56-.12*j),y,base+302+j*rise/9)
        for j in range(9):
            c = lin(0xAC452C if j%2 and i==1 else 0x4C4F52)
            for side in (-1,1):
                beam(art,guy(j,side),guy(j+1,side),.61,.62,c)
                beam(art,guy(j,side),guy(j+1,-side),.32,.31,c)
            if j%3 == 1:
                art.box(guy(j,1),(3.81,1.63,2.82),h,lin(0xDEE1D8))
        art.tube(guy(9,1),.34,.21,6.13,lin(0x41444C),lin(0xA2443A),6)

    # Gnarled apple trunks and small windfalls on the approach to the butte.
    for i in range(16):
        d = 12324+i*6.34
        for side in (-1,1):
            if side==1 and 12327<d<12365:
                continue
            at,h = site(k,d,side*(9.1+3.81*(i%2)))
            art.tube(at(0,0,-.49),.29,.194,2.17,lin(0x47312B),lin(0x775234),7)
            for j in range(5):
                x = 1.32*math.cos(j*1.26)
                y = 1.25*math.sin(j*1.26)
                z = 2.81+.51*math.sin(i+j*1.72)
                beam(art,at(0,0,1.02),at(x,y,z),.167,.151,lin(0x60422F))
                art.tube(at(x,y,z-.82),.52,1.22,.82,lin(0x283224),lin(0x466327),8)
                art.tube(at(x,y,z),1.22,.48,1.23,lin(0x466327),lin(0x889F36),8,lin(0x7E9031))
                for f in range(3):
                    art.tube(at(x-.924,y+.41*(f-1),z-.15+.26*math.sin(f+i+j)),
                             .098,.097,.169,lin(0xAA2D11),lin(0xEF4A24),6,lin(0xE79337))


def lookout(k, art):
    # A shallow sector carries the distant fields down behind the real folds.
    # Both ends roll under the terrain, removing the old vertical cut in the atlas.
    mesh = pictured(k,'PalouseOverlook')
    origin, _ = site(k,17620)
    def ridge(i,j):
        u = i/96
        q = j/16
        # Stop short of the return road, bearing 2.81 radians at km 16.95.
        angle = .39+2.17*u
        r = 95+742*q+13*math.sin(8*u+q)
        edge = .96+.047*math.sin(19*u)+.016*math.sin(35*u)
        return origin(r*math.cos(angle),r*math.sin(angle),
                      -148+210*q*edge+8*math.sin(5*u)),(1-u,q)
    for i in range(96):
        for j in range(16):
            quad = (ridge(i,j),ridge(i+1,j),ridge(i+1,j+1),ridge(i,j+1))
            picture(mesh,tuple(p for p,_ in quad),tuple(uv for _,uv in quad))

    # Two lower-contrast folds behind the edge of the valley. Give the
    # most distant silhouettes a cooler tint as they recede into the haze.
    for i, (r, tint, height) in enumerate(((878,0xA49F9F,40),(774,0xAD9075,21))):
        def far(j,z):
            a = .267+2.67*j/176
            return origin(r*math.cos(a),r*math.sin(a),z)
        def crest(j):
            fade = smooth(0,13,j)*(1-smooth(157,176,j))
            z = height+17*math.sin(.121*j+.9*i)+8*math.sin(.33*j)+4*math.sin(.81*j)
            return far(j,-71+(z+71)*fade)
        for j in range(176):
            art.face((far(j,-164),far(j+1,-164),crest(j+1),crest(j)),
                     (lin(0xB39366),lin(0xB39366),lin(tint),lin(tint)))

    # Small fieldsteads on the opposite slopes. Their foundations reach through
    # the coarse ground grid and the poplars echo the larger farms along the route.
    for d,v in ((17520,192),(17612,169),(17699,117),(17758,86),(17835,177),(17865,285)):
        at,h = site(k,d,v)
        x,y,z = at(0,0)
        ground = k.height_at(x,y)-z
        art.box(at(0,0,ground-8),(18,14,9),h,lin(0x887042))
        art.box(at(0,0,ground+1),(12,8,4.96),h,lin(0xD7B990))
        art.roof(at(0,0,ground+5.94),13,8.5,2.84,h,lin(0x852E20))
        art.tube(at(-5,6,ground-3),1.82,1.82,11,lin(0x8D827D),lin(0xC2C6BC),9,lin(0xA9A18E))
        for j in range(6):
            art.tube(at(-8+j*3,9,ground-6),1.4,.63,17.7+math.cos(j),lin(0x242A26),
                     lin(0x51602E),7,lin(0x6F7D39))

    road = k.road
    for j in range(46):
        d = 17564+3.41*j
        at,h = site(k,d,5.34)
        art.box(at(0,0,-.48),(.237,.21,1.44),h,lin(0x79523E))
        if j == 45:
            continue
        for z in (.26,.867):
            beam(art,at(0,0,z),road.pos(d+3.41,5.34,z),.18,.169,lin(0x966635))
        art.face((road.pos(d,4.27,-.046),road.pos(d+3.41,4.27,-.046),
                  road.pos(d+3.41,5.68,-.046),road.pos(d,5.68,-.046)),(lin(0xBCA076),)*4)
    # Oaks and upright poplars at the bend frame the right edge of the valley.
    for j in range(6):
        d = 17670+j*4.53
        at,h = site(k,d,12.32+.59*math.sin(j))
        art.tube(at(0,0,-5),.32,.139,11,lin(0x413639),lin(0x5B4834),7)
        art.tube(at(0,0,-.78),.52,1.91,4.32,lin(0x30311F),lin(0x54591C),8)
        art.tube(at(0,0,3.54),1.91,.23,4+1.81*math.sin(1.41*j),lin(0x54591C),
                 lin(0x898637),8,lin(0x948F43))

    # A broad, wind-shaped oak to one side of the panorama.
    at,h = site(k,17656,8.36)
    art.tube(at(0,0,-1.71),.66,.37,5.73,lin(0x382931),lin(0x674539),8)
    for i in range(24):
        a = math.tau*i/12
        r = 4.18 if i<12 else 2.16
        x = r*math.cos(a)
        y = r*.78*math.sin(a)
        z = 6.91+.84*math.sin(4.72*i)-(1.39 if i<12 else 0)
        beam(art,at(0,0,2.6),at(x*.81,y*.83,z-.89),.24,.23,lin(0x604238))
        beam(art,at(x*.81,y*.83,z-.89),at(x,y,z+.41),.134,.167,lin(0x664232))
        art.tube(at(x,y,z-1.22),.58,2.29,1.22,lin(0x212823),lin(0x535F26),8)
        art.tube(at(x,y,z),2.29,.83,1.59,lin(0x535F26),lin(0x8D9227),8,lin(0x948D2C))


def scenery(k):
    art=Painted(k);flora=pictured(k,'PalouseCrops');barns=pictured(k,'WhitmanBarn');machines=pictured(k,'PalouseMachines');clouds=pictured(k,'WheatClouds')
    def grounded(d,v):
        at,h=site(k,d,v);x,y,z=at(0,0);base=k.height_at(x,y)-z
        return lambda a,b,c:at(a,b,base+c),h
    def stripe(group,at,side,variant,count,w,h):
        u=variant/count
        dx=w*.5*math.cos(side);dy=w*.5*math.sin(side)
        picture(group,(at(-dx,-dy,0),at(dx,dy,0),at(dx,dy,h),at(-dx,-dy,h)),((u+.001,0),(u+1/count-.001,0),(u+1/count-.001,1),(u+.001,1)))
    def cylinder(at,h,rad,high,col):
        for j in range(18):
            a=j*math.tau/18;b=(j+1)*math.tau/18;x,y=rad*math.cos(a),rad*math.sin(a);u,v=rad*math.cos(b),rad*math.sin(b)
            c=lin(col+int(10*math.cos(a-1))*0x010101)
            art.face((at(x,y,0),at(u,v,0),at(u,v,high),at(x,y,high)),(c,)*4)
            art.face((at(x,y,high),at(u,v,high),at(0,0,high+rad*.48)),(c,)*3)
    def barn(d,v):
        at,h=grounded(d,v);red=lin(0x984939)
        art.box(at(0,0,0),(15,10,4.9),h,red)
        # Gambrel roof has two slopes on each side and a broad upper ridge.
        profile=((-5.45,4.7),(-4.0,7.18),(0,8.54),(4.0,7.18),(5.45,4.7))
        for (a,z),(b,y) in zip(profile,profile[1:]):
            c=lin(0x8E9694 if a<0 else 0xA9A69C);art.face((at(-7.81,a,z),at(7.81,a,z),at(7.81,b,y),at(-7.81,b,y)),(c,)*4)
        for side in (-1,1):
            x=side*7.54
            picture(barns,(at(x,-5.02,0),at(x,5.02,0),at(x,5.02,8.53),at(x,-5.02,8.53)),((.001,0),(.499,0),(.499,1),(.001,1)))
            y=side*5.05
            picture(barns,(at(-7.52,y,.04),at(7.52,y,.04),at(7.52,y,4.94),at(-7.52,y,4.94)),((.501,0),(.999,0),(.999,1),(.501,1)))
        at,h=grounded(d+21,v+9);cylinder(at,h,3.4,11.4,0xAAA69A)
        for i in range(7):
            tree,_=grounded(d-17+i*7,v+19);stripe(flora,tree,.58,2,3,4.1,12+i%3);stripe(flora,tree,2.1,2,3,4.1,12+i%3)
    country(k,art,flora,clouds)
    for d,v in ((525,-31),(1692,33),(3350,31),(4108,-33),(6371,26),(6980,-41),
                (9746,-31),(11832,-33),(14280,34),(14830,32),(16133,-35)):
        barn(d,v)
    harvest(k, art, flora, machines)
    siding(k, art)
    main_street(k, art)
    summit(k,art)
    lookout(k,art)
    return {'efforts':0}

THEME={'lay':route,'land_builder':land,'road_builder':road,'terrain':{'sea':False},'road_half_width':3.65,'land':{'mid':0xA6A45D},'sky':[0xFBD7A0,0xFAC694,0x9AC7D9,0x649ED1,0x3D74B5],'haze':0xEFCFAB,'light':[0xFFF0CC,2.17],'fill':[0xD3DDFF,0xF3C891],'sun_radius':9,'sun_altitude':.28,'sun_azimuth':-1.12}
