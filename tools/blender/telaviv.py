"""The Tayelet from Gordon Pool to Old Jaffa."""
import math
from arenberg import beam
from iten_landmarks import site,pictured,picture
from worldkit import Painted,lin

PROFILE=[[0, 5.8], [1350.0, 5.5474], [1625.0, 5.8892], [2975.0, 5.6366], [3250.0, 5.9784], [4600.0, 5.7258], [4850.0, 6.0366], [6200.0, 5.784], [6425.0, 6.0636], [7775.0, 5.811], [7975.0, 6.0596], [9325.0, 5.807], [9500.0, 6.0245], [10700.0, 5.8]]

def elevation(d):
    for (a,z),(b,y) in zip(PROFILE,PROFILE[1:]):
        if d<=b:return z+(y-z)*max(0,(d-a)/(b-a))
    return PROFILE[-1][1]

def heading(d):return .13*math.sin(d/384)+.078*math.sin(d/162)+.044*math.cos(d/79)

def route(course,theme,bc):
    stages=bc.stages(course['plan']);length=stages[-1]['to'];rows=[];x=y=0
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;h=heading(d)
        rows.append(dict(d=d,x=x,y=y,z=elevation(d),h=h,k=heading(d+.5)-heading(d-.5),g=100*(elevation(d+.5)-elevation(d-.5))))
        x+=bc.STEP*math.cos(heading(d+.5*bc.STEP));y+=bc.STEP*math.sin(heading(d+.5*bc.STEP))
    return rows,stages,length,sum((s['to']-s['from'])*s['level'] for s in stages)/length,1

def shore(d):return 48+9*math.sin(d/152)+6*math.cos(d/318)
def sand(d,v):
    z=elevation(d);f=min(1,max(0,(-v-7)/(shore(d)-7)))
    return z-.19+(0.12-z)*f-max(0,-v-shore(d))*.14

def road(r,st,length,col,bc):
    m=bc.Builder('TayeletPaving','terrain');m.colours=[];m.uvs=[]
    for i in range(len(r.s)-1):
        d=r.s[i]['d'];end=r.s[i+1]['d'];picture(m,[r.at(j,v,.041) for j,v in ((i,-7),(i+1,-7),(i+1,7),(i,7))],((-7,d),(-7,end),(7,end),(7,d)))
    m.build(col)

def land(r,col,theme,bc):
    bed=bc.Builder('LevantSand','terrain');sea=bc.Builder('LevantSea','terrain');wash=bc.Builder('SeaWash','terrain')
    for m in (bed,sea,wash):m.colours=[];m.uvs=[]
    last=None
    for i in range(0,len(r.s),2):
        d=r.s[i]['d'];s=shore(d);row=[]
        for v in (-s-12,-s,-s*.72,-15,-7,0,8,20,60,180):
            x,y,_=r.at(i,v);row.append((x,y,sand(d,v)))
        water=[(*r.at(i,v)[:2],0) for v in (-s+1,-s-18,-s-85)]
        water.append((water[-1][0],-3200,0))
        surf=[(*r.at(i,v)[:2],.07) for v in (-s+.24,-s-15.2)]
        if last:
            for a,b,c,e in zip(last[0],last[0][1:],row[1:],row):
                pts=(a,e,c,b);picture(bed,pts,[(x*.25,y*.25) for x,y,z in pts])
            for j in range(3):
                pts=(last[1][j],water[j],water[j+1],last[1][j+1]);picture(sea,pts,[(j/3,0),(j/3,1),((j+1)/3,1),((j+1)/3,0)])
            picture(wash,(last[2][0],surf[0],surf[1],last[2][1]),((0,last[3]/10),(0,d/10),(1,d/10),(1,last[3]/10)))
        last=row,water,surf,d
    sea.build(col);wash.build(col)
    return bed.build(col),lambda x,y:elevation(r.s[r.tree.find((x,y,0))[1]]['d'])-.19

def boulevard(k, art, palm):
    """Plant the median and carry the steps down to the sand outside the pool and courts."""
    kerb, road, timber, hedge, grass, brass, milk, charcoal = map(
        lin, (0xD7C6A8, 0x504F56, 0xB68A58, 0x637B3D, 0x839549, 0x73503C, 0xFFF1CA, 0x34424B))
    for j, d in enumerate(range(-50, 10070, 17)):
        at, h = site(k, d)
        art.box(at(0, 12.6, -.21), (17.6, 11.4, .15), h, road)
        for v in (7.18, 17.8):
            art.box(at(0, v, -.15), (17.3, .42, .32), h, kerb)
        for u in (-6, 0, 6):
            art.box(at(u, 13.7, -.06), (3.1, .1, .02), h, milk)
        art.box(at(0, 8.65, -.08), (15.1, 2.5, .43), h, kerb)
        art.box(at(0, 8.65, .35), (14.7, 2.1, .37), h, hedge if j % 3 else grass)
        if j % 2 == 0:
            palm(site(k, d, 8.65)[0], h, 7.1, 10.5 + j % 4, j//2)
        # Shallow steps interleaved with the darker timber seat edges.
        if not (2050 < d < 2180 or 4210 < d < 4360 or 6350 < d < 6750):
            for step in range(4):
                v = -7.64 - 1.29 * step
                z = sand(d, v) - elevation(d)
                art.box(at(0, v, z - .45), (17.45, 1.31, .63), h, kerb)
                if j % 3 and step % 2:
                    art.box(at(0, v, z + .18), (14, .88, .17), h, timber)
        if j % 2 or 2050 < d < 2170 or 8340 < d < 8380 or 6440 < d < 6520:
            continue
        # Paired globes above a short cantilever, each with a bronze equator.
        lamp, _ = site(k, d + 8, 6.15 if j % 4 else -6.2)
        art.tube(lamp(0, 0), .114, .07, 4.86, charcoal, charcoal, 6)
        for s in (-1, 1):
            beam(art, lamp(0, 0, 4.35), lamp(0, s*.59, 4.79), .096, brass)
            art.tube(lamp(0, s*.59, 4.76), .12, .34, .28, milk, milk, 8)
            art.tube(lamp(0, s*.59, 5.04), .36, .36, .07, charcoal, charcoal, 8)
            art.tube(lamp(0, s*.59, 5.11), .34, .13, .28, milk, milk, 8, cap=milk)


def hotel(k, art):
    """A deep window grid, with different colours on the returns of each fin."""
    at, h = site(k, 161, 20.6)
    ivory, white, glass, sky, indigo = map(
        lin, (0xFFF7E4, 0xFFFFFF, 0x008CD2, 0x17D8FC, 0x19394F))
    fins = list(map(lin, (0x147AEF, 0x03C5C1, 0xFFCD37, 0xFF6729, 0xFF4713, 0xE73142, 0xEF5F25)))
    art.box(at(0, 8.3, -.32), (61, 15.4, 23.7), h, ivory)
    art.box(at(6, 7, 23), (25, 7, 3.8), h, ivory)
    art.box(at(0, -.5, 4.6), (63, 5.5, .58), h, white)
    for u in range(-30, 31, 6):
        art.box(at(u, -2.45, -.1), (.46, .46, 4.8), h, ivory)
        art.box(at(u, .13, 0), (5.75, 1.06, 4.54), h, indigo)
    for j in range(18):
        x = (j - 8.5) * 3.35
        c = fins[j * len(fins) // 18]
        art.box(at(x, -1, 3.67), (3.1, 1.6, .68), h, c)
        for level in range(5):
            z = 5.2 + level * 3.55
            art.box(at(x, .24, z), (3.32, .86, 3.55), h, sky if (j + level) % 3 == 1 else glass)
            art.box(at(x, -.28, z + 1.3), (3.28, .22, 1.66), h, indigo)
            art.box(at(x, -.43, z + 1.1), (.09, .12, 2.1), h, white)
            art.box(at(x, -.48, z), (3.3, .33, 1.13), h, c)
        art.box(at(x - 1.61, -.52, 5), (.25, 1.51, 18.2), h, ivory)
        art.box(at(x - 1.84, -.57, 5.1), (.19, 1.33, 17.91), h, c)
    for j in range(6):
        art.box(at(0, -.65, 5.12 + j*3.55), (61.4, 1.48, .21), h, white)
    # Rounded tower beyond the lower seafront strip.
    at, h = site(k, 231, 34)
    art.tube(at(0, 0, -.3), 12.2, 12.2, 63.3, indigo, glass, 24, cap=ivory)
    for i in range(20):
        art.tube(at(0, 0, i*3 + 3.2), 13.2, 13.2, .66, ivory, white, 24, cap=ivory)
    for i in range(20):
        a = i * math.tau / 20
        art.box(at(12.2*math.sin(a), 12.2*math.cos(a)), (.78, .78, 63.6), h, ivory)
    art.tube(at(0, 0, 63), 7.4, 7.4, 3, ivory, white, 20, cap=white)


def gordon(k, art, pool):
    at, h = site(k, 2116, -29)
    timber, dark, cobalt, plaster, cloth, mast, navy = map(
        lin, (0x875640, 0x4B3A37, 0x1050CD, 0xEFF8F8, 0xFFF3DD, 0xE4E3E3, 0x17416A))
    # The terrace is cut into the beach. The deeper seaward footing reaches the sand.
    art.box(at(0, 0, -5), (70, 38, 4.14), h, timber)
    for i in range(-34, 35):
        art.box(at(i, 0, -.86), (.055, 37.9, .015), h, dark)
    def basin(u, v, length, width):
        art.box(at(u, v, -.86), (length+.72, width+.72, .17), h, plaster)
        corners = ((-1,-1),(1,-1),(1,1),(-1,1))
        picture(pool, [at(u+a*length/2, v+b*width/2, -.67) for a,b in corners], corners)
    basin(1, -6, 50, 12)
    basin(6, 4.5, 40, 9)
    basin(-21.5, 5.2, 12, 9.8)
    for v in range(-9, 9, 3):
        for u in range(-24 if v <= 0 else -14, 26):
            art.box(at(u+.5, v, -.63), (1, .15, .11), h, cobalt if u%4 else plaster)
    for i in range(20):
        a, b = math.tau*i/20, math.tau*(i+1)/20
        def rim(t, r):
            return at(-30 + r*math.sin(t), -6 + r*math.cos(t), -.63)
        picture(pool, (rim(a, 0), rim(a, 3.9), rim(b, 3.9), rim(b, 0)), ((0,0),(1,0),(1,1),(0,1)))
        beam(art, rim(a, 3.96), rim(b, 3.96), .19, plaster)
    for v in (-15.7, 13):
        for i in range(-30, 32, 6):
            if v > 0 and i < 0:
                continue
            art.tube(at(i, v, -.87), .055, .055, 2.6, dark, timber, 6)
            art.tube(at(i, v, 1.56), 2.29, .14, .87, cloth, plaster, 8, cap=cloth)
            for u in (i-1.1, i+1.1):
                art.box(at(u, v, -.82), (.86, 2, .35), h, cloth)
                art.box(at(u, v+.73, -.5), (.84,.45,.39), h, plaster)
    # Tiered seating wraps back to the promenade along the short end.
    for i in range(6):
        art.box(at(-35.72 - i*1.44, 0, -5.1), (1.46, 37.9, 4.2 - i*.38), h, timber)
        art.box(at(-35.81 - i*1.44, 0, -.91 - i*.38), (1.09, 37.9, .12), h, plaster)
    for i in range(-33, 35, 3):
        art.tube(at(i, 18.85, -.9), .048, .048, 1.55, dark, dark, 6)
    beam(art, at(-34,18.85,.63), at(34,18.85,.63), .088, dark)
    # The distant berths use static hulls. The near row rocks on ride time.
    for i in range(35):
        d = 2076 + 3.2 * i
        berth, angle = site(k, d, -shore(d)-24 - (i % 3)*2)
        def moored(x, y, z):
            return (*berth(x, y)[:2], z)
        art.box(moored(0, 0, .02), (2.65, 7, .91), angle, plaster)
        art.box(moored(0, 0, .93), (2.16, 4, .76), angle, navy if i%3 else cloth)
        art.tube(moored(0, 0, 1.5), .09, .06, 9 + i % 7, mast, plaster, 6)
        beam(art, moored(0,0,10), moored(0,-3,.8), .058, cloth)
        beam(art, moored(0,0,2.4), moored(0,3,2.4), .09, mast)

def frishman(k, art, tape):
    def fabric(points):
        picture(tape,points,((4,0),)*4)
    yellow, dark, blue, white, rust = map(lin, (0xFFF200, 0x40302E, 0x005FFF, 0xFFFFE0, 0x763A20))
    for d in (4268, 4296, 4324):
        at, h = site(k, d, -17)
        def point(u, v, z=0):
            return at(u, v, sand(d+u, v-17)-elevation(d)+z)
        for side in (-1, 1):
            v = 4.45*side
            art.tube(point(0, v, -.35), .21, .17, 3.18, yellow, yellow, 8, cap=yellow)
            # Padded uprights and yellow boundary flags beside the nets.
            corners = [(-.29,-.29),(.29,-.29),(.29,.29),(-.29,.29)]
            for left,right in zip(corners,corners[1:]+corners[:1]):
                fabric([point(x,v+y,z) for x,y,z in
                        ((*left,-.09),(*right,-.09),(*right,2.29),(*left,2.29))])
            for z in (.26, 1.87):
                art.box(point(0,v,z),(.59,.59,.11),h,blue)
            art.tube(point(0, v, 2.31),.049,.049,1.79,dark,dark,6)
            fabric([point(x,v+x*.29,z) for x,z in ((0,4.14),(1.56,3.91),(1.56,3.14),(0,3.33))])
            beam(art, point(8*side, -4, .09), point(8*side, 4, .09), .158, blue)
            beam(art, point(-8, 4*side, .09), point(8, 4*side, .09), .158, blue)
            for end in (-1, 1):
                p = point(10.8*end, 6*side)
                art.tube(p, .13, .09, 8.5, rust, rust, 6)
                for x in (-.3,.3):
                    art.box((p[0]+x,p[1],p[2]+8.4), (.55,.24,.4), h, dark)
                    art.box((p[0]+x,p[1]+.04,p[2]+8.44), (.47,.27,.27), h, white)
        for i in range(7):
            z = 1.54 + i*.16
            border = i in (0,6)
            if border:
                fabric([point(0,y,z+dz) for y,dz in ((-4.34,-.1),(4.34,-.1),(4.34,.1),(-4.34,.1))])
            else:
                beam(art,point(0,-4.35,z),point(0,4.35,z),.022,dark)
        for i in range(-18,19):
            beam(art, point(0,i*.23,1.54), point(0,i*.23,2.5), .024, dark)
    # Timber beach seats and shade decks between the courts and the water.
    for d in range(4244, 4344, 4):
        at,h=site(k,d,-29)
        z=sand(d,-29)-elevation(d)
        for v in (-1,1):
            art.box(at(0,v,z-.2), (2.3, .83, .51),h,white)
            art.box(at(0,v,z+.31), (2.14, .75, .09),h, rust if d%8 else blue)
            art.box(at(.79,v,z+.39), (.63, .75, .24),h, white)
    # Low hip roofs in a second row on the far side of the court.
    for d in range(4243, 4345, 8):
        at,h = site(k,d,-34)
        z = sand(d,-34) - elevation(d)
        for u in (-2.6,2.6):
            for v in (-2,2):
                art.box(at(u,v,z-.66),(.17,.17,3.08),h,rust)
        corners=[at(u,v,z+2.38) for u,v in ((-2.92,-2.43),(2.92,-2.43),(2.92,2.43),(-2.92,2.43))]
        for i in range(4):
            a,b=corners[i],corners[(i+1)%4]
            peak=at(0,0,z+3.65)
            art.face((a,b,peak), (white,white,white))
            beam(art,a,peak,.087,rust)
            beam(art,a,b,.108,white)


def beach_bar(k, art, cafe):
    teal, oak, red, cream, brass, dark = map(lin, (0x00FFCF, 0xC28340, 0xF13425, 0xFFF4DF, 0xCE8637, 0x43322D))
    at,h = site(k,6488,-15.6)
    art.box(at(0,0,-4),(61,16.2,3.85),h,oak)
    for i in range(-30,31):
        art.box(at(i,0,-.15),(.03,16.1,.02),h,dark)
    # Open shade deck with a recessed service window underneath.
    art.box(at(3,0,-.15),(6.4,11.6,4.75),h,teal)
    picture(cafe, [at(-.22,v,z) for v,z in ((-5.6,0),(5.6,0),(5.6,4.1),(-5.6,4.1))],
            ((0,0),(1,0),(1,1),(0,1)))
    art.box(at(-1,0,-.15),(1.3,10,1.42),h,teal)
    art.box(at(-1,0,1.27),(1.6,10.3,.16),h,oak)
    for v in range(-5,6,2):
        art.tube(at(-2.34,v,-.1),.11,.07,.85,dark,dark,6)
        art.tube(at(-2.34,v,.75),.42,.42,.12,red,red,10,cap=red)
    for u in (-4.8,6.3):
        for v in (-6,6):
            art.box(at(u,v,-.16),(.31,.31,5.07),h,teal)
    for i in range(-12,16):
        art.box(at(.44*i,0,4.86),(.3,13.4,.27),h,oak)
    for v in (-6.38,6.38):
        art.box(at(.6,v,4.21),(12.7,.26,.63),h,teal)
    art.box(at(-5.54,0,4.21),(.35,13.1,.63),h,teal)
    # The cafe material reserves three paint swatches outside the photo UV range.
    for i in range(-4,5):
        picture(cafe,[at(-1.66,i+v,z) for v,z in ((-.46,0),(.46,0),(.46,1.25),(-.46,1.25))], ((2,0),)*4)
    for i in range(-6,7):
        picture(cafe,[at(-5.73,i+v,z) for v,z in ((-.48,4.27),(.48,4.27),(.48,4.8),(-.48,4.8))], ((2,0),)*4)
    def glow(u,v,z,r):
        for dx,dy in ((r,0),(0,r)):
            picture(cafe,[at(u+dx*x,v+dy*x,z+y*r) for x,y in ((-1,0),(0,-1),(1,0),(0,1))],
                    ((3,0),)*4)
    # Slats and a cut-out timber sign face the cycle lane.
    for i in range(24):
        art.box(at(.27*i, 5.84, -.08),(.094,.12,2.73),h,oak)
    art.box(at(3,5.92,2.54),(5.6,.13,1.52),h,dark)
    # Saucer, cup and handle in cream against the dark slatted wall.
    for x in (1.38,3,4.62):
        art.box(at(x,6.11,2.79),(1.29,.12,.13),h,cream)
        art.box(at(x,6.11,3.01),(.86,.12,.69),h,cream)
        art.box(at(x-.52,6.09,3.17),(.45,.12,.41),h,cream)
        art.box(at(x-.58,6.16,3.27),(.18,.12,.21),h,dark)
    # Festoon arcs run from the roofline towards the terrace edge.
    for row in range(4):
        start = -5.5 + row * 3.8
        art.box(at(-15,start,-.16),(.13,.13,4.46),h,dark)
        for i in range(13):
            u = -15 + i*.79
            v = start + (2 if row%2==0 else -2)*i/12
            z = 4.26 - .94 * math.sin(i*math.pi/12)
            if i:
                beam(art, previous, at(u,v,z), .041, dark)
            previous = at(u,v,z)
            glow(u,v,z-.19,.18)
    for u in (-23,-17,-11,-6,11,16,21,26):
        for v in (-5,0,5):
            art.tube(at(u,v,-.15),.09,.085,1,brass,dark,7)
            art.tube(at(u,v,.84),.84,.84,.11,oak,cream,10,cap=cream)
            for j in range(4):
                a=j*math.pi/2
                x,y=math.cos(a),math.sin(a)
                c=cream if j%2 else red
                art.box(at(u+x*1.14,v+y*1.14,.32),(.54,.54,.08),h,c)
                art.box(at(u+x*1.39,v+y*1.39,.38),(.075,.54,.47),h+a,c)
                for left in (-.19,.19):
                    for rear in (.94,1.35):
                        foot=at(u+x*rear-y*left, v+y*rear+x*left, -.14)
                        art.box(foot,(.045,.045,.46),h,dark)
            if v<0 or u>7:
                art.tube(at(u,v,.95),.055,.055,2.31,dark,oak,6)
                folded = u in (-11,16)
                art.tube(at(u,v,1.32 if folded else 2.52),.34 if folded else 2.19,.06,
                         2.24 if folded else .83,cream,cream,10,cap=cream)
            else:
                glow(u,v,1.1,.145)

def lifeguard(k, art):
    "A watch deck on stilts above the high-water mark, with a stair down to the sand."
    timber, dark, red, yellow, teal, white, glass = map(
        lin, (0xCF8441, 0x734325, 0xF53B24, 0xFFCE12, 0x07C9A5, 0xFFF4D6, 0x245F73))
    d=8384
    at,h=site(k,d,-25)
    for u in (-3, 0, 3):
        for v in (-2.5, 2.5):
            art.box(at(u,v,-4.7),(.34,.33,4.9),h,dark)
    for s in (-1,1):
        beam(art,at(-3,2.5*s,-3.7),at(3,2.5*s,.2),.19,timber)
        beam(art,at(3,2.5*s,-3.7),at(-3,2.5*s,.2),.19,timber)
    art.box(at(0,0,.07),(7.86,6.47,.45),h,timber)
    art.box(at(0,0,.52),(5.57,4.16,3.38),h,white)
    for s in (-1,1):
        for x in range(-2,3):
            art.box(at(x,s*2.12,.58),(.95,.12,1.28),h,(teal,white,yellow,white,red)[x+2])
            art.box(at(x,s*2.12,2),(.93,.12,1.48),h,glass)
        for v in (-1.46,0,1.46):
            art.box(at(2.81*s,v,2),(.12,1.32,1.48),h,glass)
        beam(art,at(-3.8,3.12*s,1.43),at(3.8,3.12*s,1.43),.16,timber)
        for u in (-3.75,-2,-1,0,1,2,3.75):
            art.box(at(u,s*3.1,.5),(.12,.12,.96),h,dark)
    art.box(at(0,0,3.88),(7.2,5.67,.25),h,red)
    art.roof(at(0,0,4.13),6.7,5.4,.51,h,white)
    # Timber steps, flagpoles and folded rescue boards.
    for i in range(15):
        art.box(at(-4-i*.44,0,.34-i*.22),(.52,1.8,.18),h,timber)
    for s in (-1,1):
        beam(art,at(-3.7,s,.43),at(-11,s,-3.04),.22,dark)
        beam(art,at(-3.7,s,1.43),at(-11,s,-2.04),.13,timber)
        for i in range(5):
            art.box(at(-4-1.68*i,s,.31-i*.78),(.13,.13,1.1),h,dark)
        art.tube(at(2.3*s,0,4),.05,.04,3.39,dark,dark,6)
        a,b=at(2.3*s,0,7.37),at(2.3*s,0,6.18)
        c,e=at(2.3*s-1.98,.84,7.16),at(2.3*s-1.98,.84,6.09)
        art.face((a,b,e,c),(yellow if s>0 else red,)*4)
    for j,tint in enumerate((yellow,teal,red)):
        u=1+j*1.09
        def p(x,z):
            return at(u+x,4.9-z*.37,z-2.53)
        pts=[p(x,z) for x,z in ((-.29,0),(-.45,1.78),(-.28,3),(0,3.49),(.28,3),(.45,1.78),(.29,0))]
        art.face(pts,(tint,)*len(pts))
        beam(art,p(0,.12),p(0,3.31),.119,white)


def clock_tower(k, art):
    sand, honey, bronze, light, dark = map(lin,(0xF8B568,0xFFD48A,0x377E6A,0xFFF5D9,0x293639))
    at,h=site(k,10448,11.9)
    art.box(at(0,0,-.37),(5.2,5.2,18.6),h,sand)
    for z in (.03,1.1,6,10.88,13.8,17.95):
        art.box(at(0,0,z),(5.86,5.86,.44),h,honey)
    for r in range(4):
        cs,sn=math.cos(math.pi*r*.5),math.sin(math.pi*r*.5)
        def p(x,z,out=2.636):
            return at(x*sn-out*cs,-x*cs-out*sn,z)
        # Recessed arch and paired lower windows on each side.
        art.box(p(0,0),(.25,2.39,3.31),h+r*math.pi/2,dark)
        art.face([p(1.2*math.cos(i*math.pi/10),3.31+1.2*math.sin(i*math.pi/10),2.71)
                  for i in range(11)],(dark,)*11)
        # The clock is visible on each approach.
        for radius,tint,depth in ((1.64,bronze,2.65),(1.4,light,2.68)):
            art.face([p(radius*math.cos(i*math.pi/12),15.92+radius*math.sin(i*math.pi/12),depth)
                      for i in range(24)],(tint,)*24)
        for x,z in ((-.72,.61),(.51,1.12)):
            beam(art,p(0,15.92,2.81),p(x,15.92+z,2.81),.17,dark)
        for i in range(12):
            angle=i*math.pi/6
            art.box(p(math.cos(angle)*1.2,15.84+math.sin(angle)*1.2,2.75),(.15,.15,.19),h,dark)
        for x in (-.77,.77):
            for z in (7.2,11.64):
                art.box(p(x,z),(.15,.88,1.39 if z>9 else 2.34),h+r*math.pi/2,dark)
        for s in (-1,1):
            art.box(p(s*2.2,1.56),(.21,.46,12.3),h+r*math.pi/2,honey)
        art.face((p(-2.96,18.34,2.82),p(0,20.79,2.82),p(2.96,18.34,2.82)),(honey,)*3)
    art.box(at(0,0,18.31),(4,4,2.56),h,dark)
    for x in (-2,2):
        for y in (-2,2):
            art.box(at(x,y,18.31),(.59,.59,2.7),h,sand)
    art.box(at(0,0,20.8),(5.43,5.43,.43),h,honey)
    art.tube(at(0,0,21.23),3.68,.45,3.24,bronze,bronze,8)
    art.tube(at(0,0,24.47),.46,.03,1.61,dark,bronze,8)


def south_park(k, art, palm):
    limestone, lawn, sage, shrubs, timber, gold, dark = map(
        lin, (0xD4AF81,0x74B544,0x4C9734,0x377640,0x944121,0xFFE595,0x3D3131))
    # Stitch the same contours between adjacent samples, leaving room for
    # the clock square in the bank and a clear strip next to the rider.
    last=None
    for i,d in enumerate(range(10058,10786,8)):
        at,h=site(k,d)
        rise=2.3+1.72*math.sin(d/22)
        row=[at(0,v,z) for v,z in ((7,-.17),(7.1,.17),(13,.26),(22,rise),(39,rise+1.2),(86,3.3))]
        if last:
            for j,colour in enumerate((limestone,lawn,lawn,sage,shrubs)):
                art.face((last[j],row[j],row[j+1],last[j+1]),(colour,)*4)
        last=row
        art.box(at(0,7.11,-.23),(8.3,.39,.56),h,limestone)
        art.box(at(0,-7.46,-1.19),(8.25,1.08,1.79),h,limestone)
        art.box(at(0,-7.46,.6),(8.25,1.19,.13),h,timber)
        if 10358 < d < 10560 and i%2==0:
            for v in (26,31,41):
                height=rise+3.19+(i+v)%4
                for dx,dz in ((-1,-.91),(1,-.36),(0,.46)):
                    width=1.59+.14*((v+i)%6)
                    base=height+dz-1.35
                    art.tube(at((v%5)-1+dx,v,base),.49,width,1.45,shrubs,shrubs,9)
                    art.tube(at((v%5)-1+dx,v,base+1.45),width,.62,1.36,shrubs,sage,9,cap=sage)
                art.box(at((v%5)-1,v,0),(.48,.45,height+.2),h,dark)
        if 10390 < d < 10441 and i%2==0:
            art.tube(at(0,10.4,.13),1.72,1.7,.54,limestone,timber,10,cap=shrubs)
            for flower in range(9):
                a=math.tau*flower/9
                art.tube(at(1.14*math.cos(a),10.4+1.14*math.sin(a),.65),
                         .37,.28,.44,shrubs,gold if flower%3 else timber,6,cap=gold if flower%3 else timber)
        if i%3==0 and abs(d-10448)>12:
            art.tube(at(0,17,.22),2.76,2.3,1.39,shrubs,sage,8,cap=sage)
            palm(site(k,d+2,18)[0],h,10.8,13.7+(i%5),i%4)
        if i%4==0 and abs(d-10410)>9:
            # Heritage promenade lamps with a glazed lantern and copper cap.
            art.tube(at(0,6.35,0),.21,.09,4.19,dark,timber,8)
            art.tube(at(0,6.35,4.19),.34,.52,.94,gold,gold,6)
            art.tube(at(0,6.35,5.13),.64,.04,.54,timber,dark,6)
    clock_tower(k, art)


def old_jaffa(k, art, jaffa):
    stone, wheat, peach, cream, rust, glass, teal, blue, rock = map(
        lin,(0xF8A047,0xFFC059,0xFF9C44,0xFFF4D5,0xB74623,0x382E33,0x276A65,0x165CA0,0x9C7A5E))
    at,h=site(k,10520,-58)
    # Stepped kurkar headland with the lower quay and the old town
    # above. Leave the waterfront lane clear all the way to the finish.
    art.tube(at(0,0,-9),49,44,8.79,rock,stone,24,cap=stone)
    for i in range(41):
        a=math.pi*.42+i*math.pi*.043
        x,y=46*math.cos(a),46*math.sin(a)
        art.tube(at(x,y,-6.65),3.11,1.74,3.08+1.54*(i%3),rock,rock,7,cap=rock)
    for tier in range(3):
        r=42-11*tier
        art.tube(at(0,0,tier*5-.34),r,r-2,5.44,stone,wheat,20,cap=wheat)
        number=21-5*tier
        for i in range(number):
            angle=i*math.tau/number
            x,y=math.cos(angle),math.sin(angle)
            w=(math.tau*(r-4)/number)-.56
            width=w*(.91+.04*(i%4))
            # Local x follows the quay, y points radially out of the hill.
            def pt(u,v,z):
                radius=r-4+v
                return at(radius*x+y*u,radius*y-x*u,5*tier+z)
            yaw=h+angle-math.pi/2
            floors=2+(i%3==1)
            height=floors*3.24
            shade=(stone,wheat,peach,wheat,cream)[(tier+i)%5]
            art.box(pt(0,0,-.58),(width,8.2,height+.58),yaw,shade)
            art.box(pt(0,0,height),(width+.51,8.55,.44),yaw,cream)
            if i%3==0:
                art.roof(pt(0,0,height+.4),width,8.17,1.84,yaw,rust)
            elif i%3==1:
                art.box(pt(1.22,0,height+.4),(3.61,3.61,1.43),yaw,shade)
            for row in range(floors):
                for side in (-1,0,1):
                    u,z=width*.31*side,3.24*row
                    door=not (row or side)
                    tint=glass if door or i%3 else teal
                    if not door:
                        art.box(pt(u,4.29,z+.76),(2.16,.41,.21),yaw,cream)
                        if (i+row+side)%4==0:
                            tint=lin(0xFFDC85)
                    if row==1 and side==0:
                        art.box(pt(u,4.58,z+.37),(3.43,1.35,.28),yaw,cream)
                        art.box(pt(u,5.19,z+.61),(3.38,.21,.59),yaw,teal)
                    art.box(pt(u,4.15,z+(.1 if door else .91)),(1.39,.17,2.18 if door else 1.36),yaw,tint)
                    # The rounded fanlight above each opening.
                    arc=[pt(u+.69*math.cos(j*math.pi/6),4.23,z+2.21+.69*math.sin(j*math.pi/6)) for j in range(7)]
                    art.face(arc,(tint,)*7)
    # Nave, tiled ridge, two tiers of open belfry and a separate dome.
    art.box(at(0,0,14.74),(27,12,10.9),h,peach)
    art.roof(at(0,0,25.64),27,12,3.63,h,rust)
    for x in range(-12,14,5):
        art.box(at(x,6.13,16.43),(2.38,.34,6.53),h,glass)
        art.box(at(x+1.92,6.36,14.98),(.82,.99,10.71),h,cream)
    art.box(at(-9,3,15),(6.75,6.75,13),h,wheat)
    for side in (-1,1):
        art.box(at(-12.54,3+side*2.71,15),(.53,.79,13),h,cream)
    art.box(at(-12.52,3,21),(.44,2.16,4.97),h,glass)
    art.box(at(-13,0,20.73),(.45,6.44,.4),h,cream)
    for i in range(2):
        z=28+5.42*i
        art.box(at(-9,3,z),(7.74,7.74,.59),h,cream)
        art.box(at(-9,3,z+.59),(4.47,4.47,4.96),h,glass)
        for x in (-2.61,2.61):
            for y in (-2.61,2.61):
                art.box(at(x-9,y+3,z+.59),(1.63,1.63,4.99),h,wheat)
                art.box(at(x-9,y+3,z+4.58),(2.56,2.56,1),h,cream)
    art.box(at(-9,3,38.84),(7.75,7.75,.68),h,cream)
    art.tube(at(-9,3,39.5),3.67,2.93,2.71,teal,teal,12)
    art.tube(at(-9,3,42.2),2.93,.45,1.95,teal,teal,12)
    art.box(at(-9,3,44),(.28,.28,2.6),h,glass)
    art.box(at(-9,3,45.46),(.31,1.82,.24),h,glass)
    # Keep the photographic ridge in the distance, grounded well away from
    # the lane. The visible waterfront and skyline are built in the round.
    far,_=site(k,10620,-90)
    picture(jaffa,[far(0,y,z) for y,z in ((-54,-6),(54,-6),(54,23),(-54,23))],
            ((0,0),(1,0),(1,1),(0,1)))
    for i in range(9):
        d=10419+i*5.6
        boat,yaw=site(k,d,-shore(d)-8-(i%3)*4.16)
        z=-elevation(d)
        paint=(teal,rust,blue)[i%3]
        art.box(boat(0,0,z),(3.49,7.82,.94),yaw,paint)
        art.box(boat(0,0,z+.94),(3.76,7.97,.21),yaw,cream)
        art.box(boat(0,.71,z+1.12),(2.31,2.94,1.16),yaw,cream)
        art.box(boat(0,.71,z+2.28),(2.19,2.83,.76),yaw,glass)
        art.box(boat(0,.71,z+3.04),(2.68,3.36,.19),yaw,paint)
        beam(art,boat(0,-1,z+1.08),boat(0,-1,z+7.8+i%4),.117,cream)
        beam(art,boat(0,-1,z+7.71+i%4),boat(0,3.64,z+1.09),.05,glass)


def scenery(k):
    cafe=pictured(k,'TayeletCafe');art=Painted(k);facade=pictured(k,'TelAvivHotels');palms=pictured(k,'DatePalms');jaffa=pictured(k,'JaffaStone');pool=pictured(k,'GordonPool');sky=pictured(k,'WesternSky')
    cream,stucco,wood,steel,gold,blue,red,stone,leaf=map(lin,(0xE6D4BB,0xC6BBAC,0x977E61,0x656D73,0xF1D7A1,0x567D8D,0xA3594A,0x9F988C,0x757C51))
    def panel(group,pts,idx=0,cols=1):
        u=idx/cols;v=(idx+1)/cols;picture(group,pts,((u+.0005,0),(v-.0005,0),(v-.0005,1),(u+.0005,1)))
    def palm(at,h,w,ht,j):
        # The four trunks are unevenly spaced across this atlas.
        u,v=((0,.293),(.304,.507),(.531,.722),(.749,1))[j%4]
        for angle in (.03,1.54):
            dx=w*.5*math.cos(angle)
            dy=w*.5*math.sin(angle)
            picture(palms,[at(x,y,z) for x,y,z in ((-dx,-dy,0),(dx,dy,0),(dx,dy,ht),(-dx,-dy,ht))],
                    ((u,0),(v,0),(v,1),(u,1)))
    for j,d in enumerate(range(-50,10790,17)):
        at,h=site(k,d)
        for v in (-6.66,6.78):art.box(at(0,v,-.05),(17.1,.21,.19),h,cream)
        if j%2==0 and min(abs(d-i) for i in (120,2080,4250,6470,8360,10410))>54:
            side=-1 if j%4==0 else 1
            palm(site(k,d,side*6.1)[0],h,7.5+k.rng.random()*2,10+j%6,j//2)
        if j%3==0 and abs(d-2080)>43:
            at,h=site(k,d+4,-5.8);art.box(at(0,0,.46),(2.25,.62,.13),h,wood);art.box(at(0,-.27,.55),(2.25,.12,.50),h,wood)
            for u in (-.78,.78):art.box(at(u,0,0),(.12,.43,.53),h,steel)
        if d<10040 and j%2==0 and not 111<d<253:
            centre=36+4*math.sin(d/57);at,h=site(k,d,centre);ht=16+(j*7%8)*3.7;w=28+j%6;dep=15
            art.box(at(0,0,-.2),(w,dep,ht),h,stucco)
            for v in (-dep*.5-.04,dep*.5+.04):
                panel(facade,[at(x,v,z) for x,z in ((-w/2,.05),(w/2,.05),(w/2,ht),(-w/2,ht))],j//2%4,4)
            for u in (-w/2-.04,w/2+.04):panel(facade,[at(u,v,z) for v,z in ((-dep/2,0),(dep/2,0),(dep/2,ht),(-dep/2,ht))],(j//2+1)%4,4)
            for f in range(1,int(ht/3.1),2):art.box(at(0,-7.68,f*3.1),(w+.33,.87,.19),h,cream)
        if j%11==0 and d<9800 and not 6360<d<6650 and min(abs(d-i) for i in (120,2080,4250,8360))>117:
            at,h=site(k,d,-18);base=sand(d,-18)-elevation(d)
            for u in (-2.4,2.4):
                for v in (-1.8,1.8):art.box(at(u,v,base),(.2,.2,2.52),h,wood)
            art.box(at(0,0,base+2.1),(5.3,4.1,.18),h,wood);art.box(at(0,0,base+2.27),(4.6,3.5,1.80),h,cream)
            art.box(at(-2.34,0,base+3.05),(.11,2.8,.72),h,blue);art.roof(at(0,0,base+4.07),5.3,4.04,.9,h,red)
    boulevard(k, art, palm)
    hotel(k, art)
    gordon(k, art, pool)
    for d in (2117,2170):
        at,h=site(k,d,-shore(d)-9)
        art.box((at(0,0)[0],at(0,0)[1],.61),(19,2,.37),h,wood)
    for d in (2100,2750,4350,6380,8480):
        for j in range(36):
            at,h=site(k,d+j*2.4,-shore(d)-33-j*.39);x,y,z=at(0,0)
            art.tube((x,y,-.37),2.9,1.75,1.65+(j%3)*.19,stone,stone,7,cap=stone)
    frishman(k, art, cafe)
    beach_bar(k, art, cafe)
    for d in (6380,6422,6543,6580,6620,6660,6700,6740):
        at,h=site(k,d,-14);base=sand(d,-14)-elevation(d)
        for u in (-4.9,4.9):
            for v in (-2.7,2.7):art.box(at(u,v,base-.45),(.19,.19,3.75),h,wood)
        for n in range(-6,7):art.box(at(n*.84,0,base+3.35),(.55,6,.16),h,wood)
        at,h=site(k,d,-23);base=sand(d,-23)-elevation(d)
        art.tube(at(0,0,base),.068,.055,2.17,wood,wood,7)
        art.tube(at(0,0,base+2.1),2.16,.17,.88,cream,cream,10,cap=cream)
        for v in (-1.1,1.1):art.box(at(0,v,base+.26),(2.06,.72,.15),h,cream)
    lifeguard(k,art)
    south_park(k,art,palm)
    old_jaffa(k,art,jaffa)
    # Extend around both sides of the promenade so that the shared sky
    # can't peek above the sunset during the wide, sea-facing shots.
    for j in range(192):
        a=math.tau*j/192
        b=math.tau*(j+1)/192
        def e(t,z):
            return 5200+10800*math.cos(t),11200*math.sin(t),z
        picture(sky,(e(a,-1500),e(b,-1500),e(b,20000),e(a,20000)),((0,0),(1,0),(1,1),(0,1)))
    return {'efforts':0}

THEME={'lay':route,'road_builder':road,'land_builder':land,'road_half_width':1.95,'terrain':{'sea':False},'land':{'mid':0xBBAB92},'sky':[0xE8C6A4,0xE2C8B8,0xC7C6CD,0xA4B6CC,0x8CA6C5],'haze':0xDBC8B3,'light':[0xFFE1AC,1.46],'fill':[0xE6D2C6,0xAC998A],'sun_altitude':.31,'sun_azimuth':-1.33}
