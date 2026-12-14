"""Valais summer meadows, old larch villages and the silent lifts above the Rhône."""
import math
from bisect import bisect_left
from arenberg import beam
from iten_landmarks import site,pictured,picture
from worldkit import Painted,lin

PROFILE=[[0, 1375], [800.0, 1386.44], [1600.0, 1415.08], [2000.0, 1417.36], [3600.0, 1474.64], [4400.0, 1489.52], [6000.0, 1546.8], [6800.0, 1561.68], [8400.0, 1618.96], [9200.0, 1633.84], [10800.0, 1691.12], [11600.0, 1706.0], [12000.0, 1708.28]]
def elevation(d):
    for (a,z),(b,y) in zip(PROFILE,PROFILE[1:]):
        if d<=b:return z+(y-z)*max(0,(d-a)/(b-a))
    return PROFILE[-1][1]

def heading(d):
    # Traverses turn back on the sunny slope above the Rhône.
    return .11*math.sin(d/283)+1.22*math.tanh(3.2*math.sin((d-690)*math.pi/1220))
def route(course,theme,bc):
    st=bc.stages(course['plan']);length=st[-1]['to'];x=y=0;rows=[]
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;h=heading(d)
        rows.append(dict(d=d,x=x,y=y,z=elevation(d),h=h,k=heading(d+.5)-heading(d-.5),g=100*(elevation(d+.5)-elevation(d-.5))))
        x+=bc.STEP*math.cos(heading(d+bc.STEP/2));y+=bc.STEP*math.sin(heading(d+bc.STEP/2))
    return rows,st,length,sum((s['to']-s['from'])*s['level'] for s in st)/length,1

def road(r,st,length,col,bc):
    m=bc.Builder('StationRoad','terrain');m.colours=[];m.uvs=[]
    for i,p in enumerate(r.s[:-1]):
        for a,b,za,zb in ((-3.2,0,.002,.011),(0,3.2,.011,.002)):
            pts=(r.at(i,a,za),r.at(i+1,a,za),r.at(i+1,b,zb),r.at(i,b,zb))
            # Meter coordinates drive the two edge lines on the crowned surface.
            picture(m,pts,[(a,0),(a,1),(b,1),(b,0)])
    m.build(col)
def land(r,col,theme,bc):
    m=bc.Builder('AlpineMeadow','terrain');m.colours=[];m.uvs=[]
    xs=[p['x'] for p in r.s];ys=[p['y'] for p in r.s]
    ox,oy,oz=r.pos(11777);oh=heading(11777)
    def height(x,y):
        j=max(1,min(len(xs)-1,bisect_left(xs,x)));a,b=r.s[j-1:j+1]
        base=a['z']+(b['z']-a['z'])*(x-a['x'])/max(.01,b['x']-a['x'])
        _,i,dist=r.tree.find((x,y,0));p=r.s[i]
        raw=base+min(18,dist*.061)*(math.sin(x/77)*math.cos(y/89)+.42*math.sin(y/49))
        weight=max(0,min(1,(dist-5)/34))
        z=p['z']-.55+(raw-p['z'])*weight
        # Keep the road corridor and village sites low, raise the treeline.
        cross=(y-p['y'])*math.cos(p['h'])-(x-p['x'])*math.sin(p['h'])
        slope=max(0, min(1,(cross-14)/90))
        z += min(79, max(0, dist-18)*.39)*slope*(.8+.17*math.sin(p['d']/256))
        along=(x-ox)*math.cos(oh)+(y-oy)*math.sin(oh)
        down=(x-ox)*math.sin(oh)-(y-oy)*math.cos(oh)
        if down>4 and abs(along)<180:
            fade=max(0,min(1,(180-abs(along))/55))
            z-=min(76,(down-4)*.32)*fade*min(1,dist/12)
        return z
    # Bridge the four-metre road samples to the coarser ground grid.
    for i in range(len(r.s)-1):
        for side in (-1,1):
            for a,b,z0,z1 in ((3.2,4.45,.002,-.13),(4.45,6.6,-.13,-.95)):
                pts=(r.at(i,side*a,z0),r.at(i+1,side*a,z0),r.at(i+1,side*b,z1),r.at(i,side*b,z1))
                picture(m,pts,[(x*.1,y*.1) for x,y,_ in pts])
    last=None
    for x in range(int(min(xs))-380,int(max(xs))+385,9):
        row=[(x,y,height(x,y)) for y in range(int(min(ys))-300,int(max(ys))+310,9)]
        if last:
            for a,b,c,d in zip(last,last[1:],row[1:],row):
                pts=(a,d,c,b);picture(m,pts,[(x*.1,y*.1) for x,y,_ in pts])
        last=row
    return m.build(col),height

def banks(k,art,tree):
    plants=pictured(k,'AlpineFlowers')
    rng=k.rng
    # Meadow sweeps alternate with thick stands of larch, leaving the exits open.
    for i in range(3890):
        d=rng.uniform(-60,12130)
        side=rng.choice((-1,1))
        dense=(3010<d<4250 or 5230<d<6150 or 7370<d<8650 or 9540<d<10900)
        close=(120<d<240 or 2210<d<2530 or 4510<d<4730 or 6610<d<6900 or 8820<d<9120)
        if 11370<d and side<0:
            continue
        v=rng.uniform(53 if close else 10 if dense else 28,106 if dense else 181)
        x,y,z=k.road.pos(d,v*side)
        _,_,distance=k.road.tree.find((x,y,0))
        if distance<9:
            continue
        root,_=site(k,d,v*side)
        height=rng.uniform(8,20)
        tree(root,height*rng.uniform(.31,.53),height,rng.randrange(4))

    for d in range(-68,12110,5):
        if 2280<d<2470 or 8880<d<8990:
            continue
        full=d<310 or 4510<d<4700 or 6520<d<6860 or d>11610
        for side in (-1,1):
            for i in range(4 if full else 1):
                s=d+rng.random()*5
                v=(3.98+rng.random()**2*.78)*side
                at,_=site(k,s,v)
                index=rng.randrange(4)
                height=rng.uniform(.81,1.25)
                width=rng.uniform(.85,1.86)
                # Upright clusters seen end-on and side-on as the rider passes.
                for angle in (-.81,.81):
                    c,sn=math.cos(angle),math.sin(angle)
                    pts=[at(x*c,x*sn,z-.33-.3*max(0,abs(v+x*sn)-4.15)) for x,z in
                         ((-width/2,0),(width/2,0),(width/2,height),(-width/2,height))]
                    a=index/4+.002;b=a+.246
                    picture(plants,pts,[(a,0),(b,0),(b,1),(a,1)])

    # Swiss roadside posts have a vertical strip to the right and two discs to the left.
    white,black,light=map(lin,(0xf4f4ea,0x161f2d,0xfffdec))
    for d in range(20,12050,48):
        if 2250<d<2500 or 8870<d<9030 or 6640<d<6830:
            continue
        for side in (-1,1):
            at,h=site(k,d,side*3.61)
            art.box(at(0,0,-.46),(.12,.14,1.42),h,white)
            art.box(at(0,0,.56),(.124,.146,.31),h,black)
            for z in ([.61] if side<0 else [.61,.75]):
                art.box(at(-.066,0,z),(.02,.063,.19 if side<0 else .069),h,light)

def tile(sign, index, pts):
    """Clipped atlas squares, ordered bottom left to top right from the rider."""
    u = (index % 4) / 4 + .001
    v = 1 - (1 + index // 4) / 4 + .001
    picture(sign, pts, [(u,v),(u+.248,v),(u+.248,v+.248),(u,v+.248)])


def waymarks(k, art, sign):
    silver, black, crown = map(lin,(0x8f999d,0x27313a,0xffc916))
    for i,(d,v) in enumerate(((147,5.06),(2356,-5.08),(4660,5.15),(6737,5.06),(8927,-5.08),(11791,-5.35))):
        at,h=site(k,d,v)
        art.tube(at(0,0,-.65),.053,.052,3.49,silver,silver,7)
        art.tube(at(0,0,2.83),.068,.06,.085,crown,crown,7,cap=crown)
        for direction in range(2):
            a,b=(-1.57,.07) if direction==0 else (-.07,1.57)
            z=2.44-.31*direction
            tile(sign,4+2*i+direction,[at(-.06,y,t) for y,t in
                ((b,z),(a,z),(a,z+.25),(b,z+.25))])
            art.box(at(0,0,z+.015),(.11,.11,.18),h,black)
    at,h=site(k,8945,4.83)
    art.tube(at(0,0,-.72),.067,.067,3.62,black,silver,8)
    tile(sign,3,[at(-.085,y,z) for y,z in ((.52,1.95),(-.52,1.95),(-.52,2.93),(.52,2.93))])
    for j,(d,v) in enumerate(((162,-5.7),(2370,5.75),(2381,-5.3),(8940,-5.2),(8954,5.3),(11790,6.4))):
        at,h=site(k,d,v)
        art.tube(at(0,0,-.79),.078,.041,6.9,silver,silver,7,cap=crown)
        # A shallow fold gives the flags a silhouette from both bends.
        for n in range(8):
            points=[]
            for t,z in ((n/8,0),((n+1)/8,0),((n+1)/8,1),(n/8,1)):
                points.append(at(.21*math.sin(t*7),-1.62*t,4.23+1.62*z-.21*t))
            u=(j%2)/4+.001+n*.031
            picture(sign, points, ((u,.751),(u+.031,.751),(u+.031,.999),(u,.999)))


def pitched_roof(art,at,h,length,width,base,rise,end):
    # Gable infill, projecting slate courses and narrow shadow under the eaves.
    slate,light,edge,soffit=map(lin,(0x464956,0x626575,0x848890,0x322322))
    a,b=length/2,width/2
    slope=rise/b
    for side in (-1,1):
        u=a*side
        art.face((at(u,-side*b,base),at(u,side*b,base),at(u,0,base+rise)),(end,)*3)
        eave=base-slope*.54
        for row in range(11):
            v0=side*(b+.54)*row/11
            v1=side*(b+.54)*(row+1)/11
            z0=base+rise-abs(v0)*slope
            z1=base+rise-abs(v1)*slope
            left,right=-(a+.61)*side,(a+.61)*side
            art.face((at(left,v0,z0+.17),at(right,v0,z0+.17),
                      at(right,v1,z1+.18),at(left,v1,z1+.18)),(slate,slate,light,light))
            art.face((at(right,v0,z0),at(left,v0,z0),at(left,v1,z1),at(right,v1,z1)),(soffit,)*4)
        beam(art,at(-a-.65,side*(b+.54),eave+.09),at(a+.65,side*(b+.54),eave+.09),.2,edge)
        for along in (-a-.61,a+.61):
            beam(art,at(along,side*(b+.54),eave+.085),at(along,0,base+rise+.085),.21,edge)
    beam(art,at(-a-.72,0,base+rise+.19),at(a+.72,0,base+rise+.19),.21,slate)


def grimentz(k,art,sign,clad,houses):
    lime,stone,slab,log,larch,trim,shade,glass,slate=map(lin,(
        0xe9dfc7,0x948479,0x706765,0x301b12,0x593320,0xad7449,0x1f1918,0x456173,0x475064))
    plans=[
        (2365,10,9,9,6.1),(2364,-8.6,5.5,5.2,3.4),
        (2380,11.6,11,12,7.3),(2376,-11,10,9,6.1),(2391,-9,6,6,3.6),
        (2400,14,12,14,7.8),(2408,-12,12,11,8.4),(2431,13,9,10,6.7),
        (2452,-14,12,11,8.2),(2473,10,9,9,6.2),
        (8943,12,10,9,6),(8972,-13,11,12,8),(8965,11,11,11,8.3),
        (8990,-11,9,10,6.2),(8992,12,10,11,6.4),(9020,-10,6,6,3.4)]
    for i,(d,v,length,width,height) in enumerate(plans):
        at,h=site(k,d,v)
        raised=height<4
        ground=-.57
        a,b=length/2,width/2
        base=ground+1.63 if raised else ground+1.79
        if raised:
            # The mushroom stones actually touch the bearing beams.
            art.box(at(0,0,-1.12),(length-.46,width-.48,.97),h,stone)
            for u in (-a+.67,a-.67):
                for y in (-b+.68,b-.68):
                    art.box(at(u,y,-.15),(.48,.48,.82),h,larch)
                    art.tube(at(u,y,.67),.72,.75,.21,slab,stone,11,cap=stone)
                art.box(at(u,0,.88),(.54,width+.17,.18),h,log)
        else:
            art.box(at(0,0,-1.1),(length,width,base+1.1),h,lime)
            art.box(at(-a-.04,0,ground),(.22,1.29,1.94),h,log)
            art.box(at(-a-.16,0,ground+.05),(.09,1.06,1.84),h,larch)
            art.box(at(-a-.23,0,ground+.09),(.13,.053,1.83),h,log)
            art.box(at(-a-.78,0,ground-.19),(1.35,2.17,.41),h,slab)
            for s in (-1,1):
                art.box(at(-a-.15,s*b*.63,ground+.44),(.19,1.41,1.24),h,log)
                art.box(at(-a-.25,s*b*.63,ground+.50),(.08,1.24,1.12),h,glass)
                art.box(at(-a-.3,s*b*.63,ground+.46),(.07,.08,1.23),h,trim)
                art.box(at(-a-.3,s*b*.63,ground+1.1),(.07,1.33,.08),h,trim)
            art.box(at(a*.6,-b*.4,base+height*.73),(.62,.71,height*.6),h,stone)
            art.box(at(a*.6,-b*.4,base+height*1.33),(.78,.86,.19),h,slate)
        art.box(at(0,0,base),(length,width,height),h,log)
        for side in (-1,1):
            def wall(u,y):return at(u,side*(b+.055),base+y)
            picture(clad,(wall(-a,0),wall(a,0),wall(a,height),wall(-a,height)),
                    ((0,0),(length/3,0),(length/3,height/2),(0,height/2)))
            # The rear and distant gables keep the original façade studies.
            if side>0 or (i>4 and not raised):
                idx=1 if raised else (i%2)*2
                p=(idx+.01)/4;q=p+.245
                picture(houses,[at(side*(a+.055),y,base+z) for y,z in
                     ((-b,0),(b,0),(b,height+.12),(-b,height+.12))],((p,0),(q,0),(q,1),(p,1)))
            for u in (-.62*a,0,.62*a):
                for z in ([.66] if raised else [.62,height*.55]):
                    art.box(at(u,side*(b+.08),base+z),(1.24,.19,1.54),h,trim)
                    art.box(at(u,side*(b+.164),base+z+.09),(1.02,.11,1.31),h,glass)
                    art.box(at(u,side*(b+.22),base+z+.09),(.082,.05,1.31),h,log)
                    for j in (-1,1):
                        art.box(at(u+.89*j,side*(b+.14),base+z),(.47,.1,1.52),h,larch)
                if not raised:
                    tile(sign,2,[at(x,side*(b+.39),base+z) for x,z in
                         ((u-.87,-.15),(u+.87,-.15),(u+.87,.82),(u-.87,.82))])
            for j in range(0,round(height/.28),2):
                art.box(at(0,side*(b-.13),base+j*.28),(length+.39,.29,.25),h,larch)
        for j in range(round(height/.26)):
            art.box(at(-a-.04,0,base+j*.26),(.21,width+.28,.247),h,
                    (log,larch,log,larch,shade)[j%5])
        for z in ([.07] if raised else [.07,height*.48]):
            for y in (-.62*b,0,.62*b):
                art.box(at(-a-.14,y,base+z+.4),(.14,1.33,1.67),h,trim)
                art.box(at(-a-.21,y,base+z+.48),(.09,1.12,1.46),h,shade if raised else glass)
                art.box(at(-a-.28,y,base+z+.48),(.07,.082,1.47),h,trim)
                art.box(at(-a-.28,y,base+z+1.31),(.07,1.12,.082),h,trim)
            art.box(at(-a-.52,0,base+z), (1.08,width+.38,.16),h,larch)
            art.box(at(-a-1.03,0,base+z+.96),(.12,width+.39,.13),h,trim)
            for j in range(int(width/.24)+1):
                y=j*.24-b
                art.box(at(-a-.99,y,base+z+.15),(.092,.141,.84),h,larch)
            if not raised:
                for y in (-b*.69,0,b*.69):
                    art.box(at(-a-1.12,y,base+z+.66),(.39,width*.265,.29),h,trim)
                    tile(sign,2,[at(-a-1.34,y+v,base+z+t) for v,t in
                         ((b*.308,.25),(-b*.308,.25),(-b*.308,1.36),(b*.308,1.36))])
        for y in (-b,b):
            art.box(at(-a-.97,y,base),(.16,.16,height+.2),h,larch)
        pitched_roof(art,at,h,length,width,base+height,width*.236,larch)


def church(k,art):
    wall,edge,door,night,slate,iron,gold=map(lin,(
        0xfff9e8,0xd2c7b5,0x5b3022,0x15171f,0x566078,0x253042,0xdeac42))
    at,h=site(k,8953,-12)
    art.box(at(0,0,-1.37),(16,9,7.34),h,wall,.86)
    pitched_roof(art,at,h,16,9,5.97,2.9,wall)
    for i in range(4):
        u=-5.7+3.8*i
        art.box(at(u,4.54,1.71),(1.04,.16,2.74),h,slate)
        art.box(at(u,4.67,1.70),(.083,.07,2.78),h,edge)
    # One arched porch and a square, open belfry. Two tapered caps form the spire.
    at,h=site(k,8943,-11)
    art.box(at(0,0,-1.28),(4.38,4.38,11.31),h,wall,.88)
    art.box(at(0,0,9.83),(4.67,4.67,.32),h,edge)
    for x in (-1.76,1.76):
        for y in (-1.76,1.76):
            art.box(at(x,y,10.12),(.63,.63,2.84),h,iron)
    for az in (0,math.pi/2):
        for v in (-1,1):
            xx=-v*math.sin(az);yy=v*math.cos(az)
            for j in (-1,1):
                art.box(at(1.96*xx+j*.86*yy,1.96*yy-j*.86*xx,10.14),(.19,.31,2.81),h+az,iron)
    for i in range(4):
        art.box(at(0,0,9.64+i*.19),(4.52,4.52,.127),h,iron)
    art.box(at(0,0,12.89),(4.68,4.68,.28),h,iron)
    art.face([at(u,v,12.89) for u,v in ((-2.34,-2.34),(-2.34,2.34),(2.34,2.34),(2.34,-2.34))],(iron,)*4)
    art.tube(at(0,0,10.59),.87,.42,1.08,gold,door,11,cap=gold)
    art.tube(at(0,0,11.67),.19,.19,1.24,iron,iron,8)
    for i,(radius,z,tint) in enumerate(((1.29,1.61,edge),(1.04,1.61,door),(.54,7.11,night))):
        x=-2.23-i*.11
        foot=5.68 if i==2 else -.62
        art.box(at(x,0,foot),(.11,2*radius,z-foot),h,tint)
        for j in range(12):
            def arc(t):return at(x-.055,radius*math.cos(t),z+radius*math.sin(t))
            art.face((at(x-.055,0,z),arc((j+1)*math.pi/12),arc(j*math.pi/12)),(tint,)*3)
    art.box(at(-2.42,0,-.59),(.12,.074,3.19),h,night)
    for lo,hi,z,up in ((2.54,1.45,13.14,.93),(1.45,.08,14.07,6.24)):
        for j in range(4):
            def corner(i,r,t):return at((-r,r,r,-r)[i%4],(-r,-r,r,r)[i%4],t)
            art.face((corner(j,lo,z),corner(j+1,lo,z),corner(j+1,hi,z+up),corner(j,hi,z+up)),
                     (iron,iron,slate,slate))
    art.box(at(0,0,20.29),(.13,.13,1.61),h,iron)
    art.box(at(0,0,21.27),(.13,1.23,.13),h,iron)


def chairlift(k, art):
    """A fixed six-place return lift. The same line determines both sheaves and hangers."""
    silver,iron,black,blue,glaze,base=map(lin,(
        0x9caebe,0x3f4858,0x131923,0x0034d7,0x1549f2,0x736e68))
    at,h=site(k,4666)
    c,s=math.cos(h),math.sin(h)
    def local(p,u,v,z):
        return p[0]+u*c-v*s,p[1]+u*s+v*c,p[2]+z
    def tower(v):
        x,y,_=at(v*.43,v)
        return x,y,k.height_at(x,y)+10.84
    spans=(-126,-69,-12,45,102)
    for v in spans:
        p=tower(v)
        def f(u,y,t):return local(p,u,y,t)
        art.box(f(0,0,-12),(1.92,2.29,2.19),h,base)
        art.tube(f(0,0,-10),.51,.34,9.08,iron,silver,10,cap=iron)
        art.box(f(0,0,-1.07),(7.37,.67,.46),h,iron)
        art.box(f(0,0,-.61),(7.3,1.18,.15),h,silver)
        for side in (-1,1):
            beam(art,f(0,0,-2.57),f(side*2.22,0,-.98),.22,iron)
            beam(art,f(-.62,.195*side,-10),f(-.62,.195*side,-.34),.066,silver)
            for i in range(4):
                beam(art,f(side*3.19,i*.51-.81,-.43),f(side*3.19,i*.51-.81,-.057),.38,black)
            for i in (-1.48,1.48):
                art.box(f(3.2*side,i,-.4),(.31,.44,.36),h,iron)
        for j in range(26):
            beam(art,f(-.62,-.21,-9.73+j*.35),f(-.62,.21,-9.73+j*.35),.042,silver)
    for va,vb in zip(spans,spans[1:]):
        a,b=tower(va),tower(vb)
        for side in (-1,1):
            line=[]
            for j in range(25):
                t=j/24
                q=tuple(x+(y-x)*t for x,y in zip(a,b))
                line.append(local(q,side*3.2,0,-4.6*t*(1-t)))
            for p,q in zip(line,line[1:]):
                beam(art,p,q,.077,black)
            for p in (line[5],line[17]):
                def f(u,v,t):return local(p,u,v*side,t)
                art.box(f(0,0,-.11),(.43,.77,.23),h,iron)
                beam(art,f(0,0,0),f(0,.16,-1.30),.146,silver)
                art.box(f(0,.16,-1.39),(3.43,.17,.19),h,silver)
                for j in (-1,1):
                    beam(art,f(1.65*j,.16,-1.36),f(1.65*j,.24,-2.87),.089,silver)
                    beam(art,f(1.65*j,.24,-2.86),f(1.65*j,-.48,-2.86),.087,silver)
                    beam(art,f(1.65*j,.24,-2.36),f(1.65*j,-.64,-2.36),.092,black)
                # Tinted weather hood folded over the six back rests.
                art.box(f(0,.4,-2.75),(3.43,.28,1.19),h,glaze)
                art.box(f(0,.21,-1.85),(3.43,.48,.33),h,blue)
                art.box(f(0,.07,-2.99),(3.47,.87,.15),h,black)
                for j in range(6):
                    u=(j-2.5)*.55
                    art.box(f(u,-.11,-2.85),(.519,.78,.16),h,blue)
                    art.box(f(u,.12,-2.76),(.519,.2,.82),h,blue)
                beam(art,f(-1.72,-.64,-2.36),f(1.72,-.64,-2.36),.075,silver)
                beam(art,f(-1.55,-.6,-3.35),f(1.55,-.6,-3.35),.088,black)
                for u in (-1,0,1):
                    beam(art,f(u,-.64,-2.36),f(u,-.6,-3.35),.056,silver)


def pasture(k,art):
    dark,oak,cap,water=map(lin,(0x463029,0x96694b,0xc29d79,0x2c7f85))
    # A gate and rail fence with a clear view of the dam and calf over the wire.
    for side,d0,d1,offset in ((1,115,218,6.7),(1,6695,6795,6),
                              (-1,6694,6730,5.2),(-1,6749,6801,5.2),(-1,6727,6761,15)):
        old=None
        for d in range(d0,d1,4):
            at,h=site(k,d,offset*side)
            x,y,_=at(0,0)
            base=k.height_at(x,y)-.17
            art.box((x,y,base),(.16,.15,1.53),h,oak)
            art.box((x,y,base+1.53),(.17,.16,.048),h,cap)
            if old:
                for t in (.77,1.32):
                    beam(art,(*old[:2],old[2]+t),(x,y,base+t),.115,dark)
            old=(x,y,base)
    at,h=site(k,6742,5.58)
    art.box(at(0,0,-.85),(3.96,.9,.95),h,dark)
    art.box(at(0,0,.11),(3.81,.8,.14),h,water)
    for y in (-.42,.42):
        art.box(at(0,y,-.51),(4.19,.14,.86),h,oak)
    for u in (-1.94,1.94):
        art.box(at(u,0,-.52),(.15,.91,.86),h,oak)
    art.box(at(1.59,.56,-.65),(.28,.28,1.99),h,dark)
    beam(art,at(1.59,.56,1.13),at(1.59,0,1.09),.14,cap)
    beam(art,at(1.59,0,1.09),at(1.59,0,.23),.033,water)


def masonry(k,art):
    stone=[lin(c) for c in (0x7b7571,0x928476,0x9e9991,0x978e82,0x595353)]
    for side,d0,d1 in ((1,2331,2356),(-1,2369,2398),(1,8909,8938),
                       (-1,11709,11832),(1,695,765),(-1,1883,1938),(1,5515,5556)):
        for d in range(d0,d1,2):
            at,h=site(k,d,(4.3 if d>11600 else 3.71)*side)
            art.box(at(0,0,-.56),(2.11,.46,1.18),h,stone[-1])
            # The irregular grey courses are capped with stones set on edge.
            for row in range(3):
                for j in range(3):
                    u=-.66+j*.66
                    art.box(at(u,-side*(.2+k.rng.random()*.035),-.057+row*.23),
                            (.644,.12,.218),h,k.rng.choice(stone[:4]))
            for j in range(6):
                art.box(at(-.83+j*.332,0,.621),(.312,.57,.19+k.rng.random()*.04),h,stone[2])


def terraces(k,art):
    leaf=[lin(c) for c in (0x338124,0x688f22,0x839c27,0x4e8316,0x9ea628)]
    rock,hit,wood=map(lin,(0x877463,0xae9d8b,0x5c4029))
    for row in range(9):
        v=-10-row*8.5
        for j in range(28):
            # The wall follows the switchback. A tangent row here would cross the road at either end.
            at,h=site(k,11777+(j-14)*4.4,v)
            x,y,_=at(0,0)
            z=k.height_at(x,y)
            art.box((x,y,z-2.93),(4.48,1.56,3.27),h,rock)
            art.box((x,y,z+.31),(4.47,1.69,.23),h,hit)
            art.tube((x,y,z+.41),.12,.09,1.62,wood,wood,5,cap=wood)
            for i in range(3):
                x,y,_=at((i-1)*1.48,-.15)
                art.box((x,y,z+.71),(1.63,1.02,.78+k.rng.random()*.59),h,
                         k.rng.choice(leaf),.51)


def scenery(k):
    art=Painted(k);houses=pictured(k,'ValaisTimber');trees=pictured(k,'ValaisPines');rim=pictured(k,'ValaisRange');clad=pictured(k,'MazotLogs');valley=pictured(k,'RhoneValley');sign=pictured(k,'ValaisSigns')
    white,stone,slate,wood,iron,glass,earth,leaf,bell=map(lin,(0xdddcd0,0x9a978c,0x687178,0x644b3b,0x545e60,0x859cab,0x75614d,0x79844f,0xb6a06c))
    def panel(mesh,pts,idx,count):
        a=idx/count;b=(idx+1)/count;picture(mesh,pts,((a+.001,0),(b-.001,0),(b-.001,1),(a+.001,1)))
    def tree(at,w,h,idx):
        x,y,_=at(0,0);z=k.height_at(x,y)-at(0,0)[2]-.28
        for c,s in ((1,0),(0,1)):
            panel(trees,[at(c*u,s*u,z+v) for u,v in ((-w/2,0),(w/2,0),(w/2,h),(-w/2,h))],idx,4)
    banks(k,art,tree)
    # Woodland rises above the grazed pasture and frames the two villages.
    for d0,side in ((2354,1),(2383,-1),(4568,1),(6740,1),(6772,-1),(8956,-1),(8962,1)):
        for i in range(148):
            d=d0+k.rng.uniform(-79,79)
            v=side*k.rng.uniform(30,103)
            at,_=site(k,d,v)
            x,y,_=at(0,0)
            if k.road.tree.find((x,y,0))[2] > 21:
                tree(at,k.rng.uniform(4,9),k.rng.uniform(11,23),k.rng.randrange(4))
    grimentz(k,art,sign,clad,houses)
    church(k,art)
    chairlift(k,art)
    pasture(k,art)
    waymarks(k,art,sign)
    masonry(k,art)
    terraces(k,art)
    # Place the Rhône valley below the rider, beyond the modelled vine rows.
    view,_=site(k,11777)
    for j in range(18):
        a=(j-9)*17;b=a+17
        def valley_point(u,z):return view(u,-118+.0016*u*u,z)
        picture(valley,(valley_point(a,-38),valley_point(b,-38),valley_point(b,16),valley_point(a,16)),((j/18,0),((j+1)/18,0),((j+1)/18,1),(j/18,1)))
    # One continuous skyline. The seam is on the far side of the ridge
    # behind every heading, unlike a reflected panorama repeated each turn.
    def sky(t,z):
        return 2650+14800*math.cos(t),14800*math.sin(t),1540+z
    for j in range(108):
        u=j/108;v=(j+1)/108
        a=(u-.5)*math.tau;b=(v-.5)*math.tau
        for lo,hi,low,high in ((-9800,8300,0,1),(8300,22900,1,1)):
            picture(rim,(sky(a,lo),sky(b,lo),sky(b,hi),sky(a,hi)),
                    ((u,low),(v,low),(v,high),(u,high)))
    return {'efforts':0}

THEME={'lay':route,'road_builder':road,'land_builder':land,'road_half_width':3.2,'terrain':{'sea':False},'land':{'mid':0x869465},'sky':[0xd8e2de,0xbcd6e4,0x9bbfdb,0x7ca6ce,0x6696c3],'haze':0xc8d8dd,'light':[0xffefd0,1.56],'fill':[0xd5e4ed,0x9b967a],'sun_altitude':.81,'sun_azimuth':-.83}
