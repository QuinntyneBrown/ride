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
        surf=[(*r.at(i,v)[:2],.07) for v in (-s-.3,-s-5.8)]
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
        if j % 2 or 2050 < d < 2170 or 8340 < d < 8380:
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

def frishman(k, art):
    yellow, dark, blue, white, rust = map(lin, (0xFFEA00, 0x40302E, 0x005FFF, 0xFFFFE0, 0x763A20))
    for d in (4268, 4296, 4324):
        at, h = site(k, d, -17)
        def point(u, v, z=0):
            return at(u, v, sand(d+u, v-17)-elevation(d)+z)
        for side in (-1, 1):
            v = 4.45*side
            art.tube(point(0, v, -.35), .27, .22, 3.08, yellow, yellow, 8, cap=yellow)
            beam(art, point(8*side, -4, .09), point(8*side, 4, .09), .158, blue)
            beam(art, point(-8, 4*side, .09), point(8, 4*side, .09), .158, blue)
            for end in (-1, 1):
                p = point(9*end, 6*side)
                art.tube(p, .13, .09, 8.5, rust, rust, 6)
                for x in (-.3,.3):
                    art.box((p[0]+x,p[1],p[2]+8.4), (.55,.24,.4), h, dark)
                    art.box((p[0]+x,p[1]+.04,p[2]+8.44), (.47,.27,.27), h, white)
        for i in range(7):
            z = 1.54 + i*.16
            border = i in (0,6)
            beam(art, point(0,-4.35,z), point(0,4.35,z), .148 if border else .022, yellow if border else dark)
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
    # The cafe material reserves two solid swatches outside the photo UV range.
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
    for n,letter in enumerate((
        ((.9,1),(.12,1),(.12,0),(.9,0)),
        ((0,0),(.44,1),(.55,1),(1,0)),
        ((.13,0),(.13,1),(.9,1)),
        ((.9,1),(.13,1),(.13,0),(.9,0)),
    )):
        def glyph(x,z):
            return at(5.31-1.23*n-.92*x,6.03,2.79+z)
        for start,end in zip(letter,letter[1:]):
            beam(art, glyph(*start), glyph(*end), .117, cream)
        if n:
            beam(art, glyph(.16,.44), glyph(.8,.44), .107, cream)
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

def scenery(k):
    cafe=pictured(k,'TayeletCafe');art=Painted(k);facade=pictured(k,'TelAvivHotels');palms=pictured(k,'DatePalms');jaffa=pictured(k,'JaffaStone');pool=pictured(k,'GordonPool');sky=pictured(k,'WesternSky')
    cream,stucco,wood,steel,gold,blue,red,stone,leaf=map(lin,(0xE6D4BB,0xC6BBAC,0x977E61,0x656D73,0xF1D7A1,0x567D8D,0xA3594A,0x9F988C,0x757C51))
    def panel(group,pts,idx=0,cols=1):
        u=idx/cols;v=(idx+1)/cols;picture(group,pts,((u+.0005,0),(v-.0005,0),(v-.0005,1),(u+.0005,1)))
    def palm(at,h,w,ht,j):
        for angle in (.03,1.54):
            dx=w*.5*math.cos(angle);dy=w*.5*math.sin(angle);panel(palms,[at(x,y,z) for x,y,z in ((-dx,-dy,0),(dx,dy,0),(dx,dy,ht),(-dx,-dy,ht))],j%4,4)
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
    frishman(k, art)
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
    # Static headland and the church and clock towers sit beyond the curving southern path.
    at,h=site(k,10565,-26);art.box(at(0,0,-1.7),(41,58,2.12),h,stone)
    panel(jaffa,[at(0,v,z) for v,z in ((-49,.13),(49,.13),(49,30),(-49,30))])
    at,h=site(k,10588,9);art.box(at(0,0,0),(4.8,4.8,16.4),h,cream);art.box(at(0,0,16.4),(5.34,5.34,.6),h,stucco)
    art.roof(at(0,0,17),5.2,5.2,3,h,red)
    for j in range(96):
        a=math.pi*(1+j/48);b=math.pi*(1+(j+1)/48);u=j/96;v=(j+1)/96
        def e(t,z):return 5200+10800*math.cos(t),11200*math.sin(t),z
        picture(sky,(e(a,-570),e(b,-570),e(b,3800),e(a,3800)),((u,0),(v,0),(v,1),(u,1)))
    return {'efforts':0}

THEME={'lay':route,'road_builder':road,'land_builder':land,'road_half_width':1.95,'terrain':{'sea':False},'land':{'mid':0xBBAB92},'sky':[0xE8C6A4,0xE2C8B8,0xC7C6CD,0xA4B6CC,0x8CA6C5],'haze':0xDBC8B3,'light':[0xFFE1AC,1.46],'fill':[0xE6D2C6,0xAC998A],'sun_altitude':.31,'sun_azimuth':-1.33}
