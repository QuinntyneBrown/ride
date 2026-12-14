"""Las Vegas Boulevard after midnight, from the Welcome sign to the northern skyline."""
import math
from arenberg import beam
from iten_landmarks import site,picture,pictured
from worldkit import Painted,lin
PROFILE=[[0, 610], [1860, 611], [3840, 613], [4780, 615], [6330, 614], [7700, 612], [9000, 611]]
def elevation(d):
    for (a,z),(b,y) in zip(PROFILE,PROFILE[1:]):
        if d<=b:return z+(y-z)*max(0,(d-a)/(b-a))
    return PROFILE[-1][1]
def heading(d):return .062*math.sin(d/970)+.022*math.sin(d/270)
def route(course,theme,bc):
    st=bc.stages(course['plan']);length=st[-1]['to'];x=y=0;rows=[]
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;h=heading(d)
        rows.append(dict(d=d,x=x,y=y,z=elevation(d),h=h,k=heading(d+.5)-heading(d-.5),g=100*(elevation(d+.5)-elevation(d-.5))))
        x+=bc.STEP*math.cos(heading(d+bc.STEP/2));y+=bc.STEP*math.sin(heading(d+bc.STEP/2))
    return rows,st,length,sum((s['to']-s['from'])*s['level'] for s in st)/length,1

def road(r,st,length,col,bc):
    m=bc.Builder('BoulevardAsphalt','terrain');m.colours=[];m.uvs=[]
    for i,p in enumerate(r.s[:-1]):
        for a,b in ((-5.8,7.8),(11.3,24.9)):
            pts=[r.at(i,a,.055),r.at(i+1,a,.055),r.at(i+1,b,.055),r.at(i,b,.055)]
            picture(m,pts,((0,0),(0,1),(1,1),(1,0)))
    m.build(col)
def land(r,col,theme,bc):
    m=bc.Builder('VegasPavement','terrain');m.colours=[];m.uvs=[]
    for i in range(0,len(r.s)-1,6):
        j=min(i+6,len(r.s)-1)
        for a,b,z in ((-330,-5.8,.02),(-5.8,7.8,-.11),(7.8,11.3,.15),(11.3,24.9,-.11),(24.9,330,.02)):
            pts=[r.at(i,a,z),r.at(j,a,z),r.at(j,b,z),r.at(i,b,z)]
            picture(m,pts,[(x*.15,y*.15) for x,y,_ in pts])
    return m.build(col),lambda x,y:610


class Light(Painted):
    """Self-lit panels share the boulevard's vertex colour batch."""
    def __init__(self, mesh):
        self.b = mesh

    def face(self, points, colours):
        super().face(points, colours)
        self.b.uvs.extend([(0, 0)] * len(points))


def panel(m, pts, idx=0, n=1):
    a, b = idx / n, (idx + 1) / n
    picture(m, pts, ((a+.001,0),(b-.001,0),(b-.001,1),(a+.001,1)))


def tower(hotels, at, u, v, width, depth, height, colour=0xE0C6AF, base=0):
    """Tint each wing's windows and shade the face across the boulevard."""
    for side in (-1, 1):
        for dx, dy, sx, sy, span, tint in (
            (0, side*width/2, 1, 0, depth, .74),
            (side*depth/2, 0, 0, 1, width, 1),
        ):
            points = [at(u+dx+x*sx, v+dy+x*sy, base+z)
                      for x,z in ((-span/2,0),(span/2,0),(span/2,height),(-span/2,height))]
            picture(hotels, points, ((0,0),(span/25,0),(span/25,height/37),(0,height/37)))
            c = tuple(n*tint for n in lin(colour)[:3])+(1,)
            hotels.colours[-4:] = [c]*4


def directory(k, art, light, signs, d, v, idx):
    at, h = site(k,d,v)
    night, gold, bronze = map(lin,(0x1F1625,0xFFE0A4,0xA37243))
    for shift in (-3.96, 3.96):
        art.box(at(0,shift,0),(.55,.48,6.6),h,bronze)
    light.box(at(0,0,5.2),(.62,12.97,4.26),h,night)
    panel(signs,[at(-.38,y,z) for y,z in ((6.4,5.45),(-6.4,5.45),(-6.4,9.22),(6.4,9.22))],idx,6)
    for shift in (-1,1):
        light.box(at(0,shift*6.48,5.2),(.76,.17,4.26),h,gold)
        light.box(at(0,0,7.28+shift*2.08),(.76,13.1,.12),h,gold)


def blocks(k, art, light, hotels, boards, casinos):
    """Stepped, backlit hotels alternate with low setbacks along the Strip."""
    palette=(0x90B8FF,0xBC92EF,0xF6CEA3,0x5BBEAC,0x7480F7,0xDC6953)
    accents=(0x62DCFF,0xF15D96,0xFFCC74,0x85FFD6,0x7B8AFE,0xFF6438)
    for i, d in enumerate(range(-60,9200,104)):
        for side, v in ((-1,-22),(1,39)):
            at,h = site(k,d,v)
            idx=(i*5+(3 if side==1 else 0))%len(palette)
            # A second ring of rooms still shows behind the low landmark plazas.
            back = 117+11*(i%4)
            height = 27+(i*19+33*side)%61
            tower(hotels,at,25,side*back,38,84,height,palette[idx])
            light.box(at(25,side*back,height),(84.4,38.4,.42),h,lin(accents[idx]))
            if (60 < d < 600 or any(abs(d-c)<119 for c in (1930,3890,4860,6380,8940))):
                continue
            # Ledges project over the glass, catching indigo or amber room bands.
            top=32+(i*11+side*7)%46
            tower(hotels,at,0,side*36,39,90,top,palette[idx])
            for z in range(22,top,9):
                light.box(at(0,side*36,z),(90.5,39.6,.24),h,lin(accents[idx]))
            light.box(at(0,side*35,top),(90.5,41,.81),h,lin(accents[idx]))
            art.box(at(0,side*8,-.38),(96,15.88,15.74),h,lin(0x392739))
            for j in range(4):
                pts=[at(-36+j*24+side*x,0,z) for x,z in ((-12,.05),(12,.05),(12,15.45),(-12,15.45))]
                panel(casinos,pts,(i+side)%3,4)
            for u in (-48,48):
                panel(casinos,[at(u+math.copysign(.08,u),side*y,z) for y,z in ((0,0),(15.94,0),(15.94,15.45),(0,15.45))],idx%3,4)
            light.box(at(0,0,15.48),(97,1.25,.27),h,lin(accents[idx]))
            art.box(at(-24,-side*4,.01),(1.24,.72,16),h,lin(0x292637))
            panel(boards,[at(-24.8,y-side*4,z) for y,z in ((4.6,3),(-4.6,3),(-4.6,16),(4.6,16))],i%4,4)


def boulevard(k, art, light, palms, crowd):
    ivory, asphalt, turf, kerb, glow = map(lin,(0xEEE8D5,0x171625,0x295338,0xB9AB94,0xFFB971))
    def stripe(u,v,z,l,w,colour):
        art.face([at(u+x*l,v+y*w,z) for x,y in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))],(colour,)*4)

    for j,d in enumerate(range(-80,9120,16)):
        at,h=site(k,d)
        crossing=j%20==0
        if not crossing:
            for v in (-2.4,1,4.4,14.7,18.1,21.5):
                stripe(2,v,.087,4.15,.147,ivory)
            for v in (7.85,11.25):
                art.box(at(0,v,.025),(16.08,.25,.245),h,kerb)
            stripe(0,9.55,.22,16.04,3.23,turf)
        if j%2 and not any(abs(d-a)<w for a,w in ((165,24),(1890,29),(3860,97),(4840,72),(6365,30),(8890,43))):
            for v in (9.6,-10.3,30):
                size=9.2+(j%5)*.83
                panel(palms,[at(0,v+y,z) for y,z in ((3.36,.22),(-3.36,.22),(-3.36,size),(3.36,size))],j%3,3)
        if j%4==2:
            for s,v in ((-1,-8.2),(1,27.53)):
                panel(crowd,[at(s*x,v,z) for x,z in ((-2.93,.07),(2.93,.07),(2.93,2.14),(-2.93,2.14))],(j//4+s)%4,4)
        if crossing:
            for v in (-6.6,25.7):
                art.tube(at(0,v,0),.19,.13,7.8,asphalt,asphalt,8)
                sign=1 if v<0 else -1
                beam(art,at(0,v,7.4),at(0,v+sign*11,7.4),.22,asphalt)
                for lane in (v+sign*5.85,v+sign*9.07):
                    art.box(at(0,lane,5.85),(.61,.71,1.52),h,asphalt)
                    for n,col in enumerate((0x26FFA5,0x543B28,0x472636)):
                        light.box(at(-.33,lane,6.01+n*.44),(.13,.38,.35),h,lin(col))
            for i in range(7):
                stripe(-6+i*.91,1,.087,.43,13.25,ivory)
    for j,d in enumerate(range(0,9020,32)):
        at,h=site(k,d)
        for v in (-6.07,25.19):
            art.box(at(0,v,-.05),(32.04,.35,.27),h,kerb)
            if j%3==0:
                for shift in range(-14,17,5):
                    art.box(at(shift,v,.22),(.19,.19,1),h,asphalt)
                    light.box(at(shift,v,.88),(.198,.198,.076),h,glow)


def south_strip(k, art, light, hotels):
    gold, white, red, stone, steel = map(lin,(0xFFD281,0xEFF6FF,0xFF2011,0xB8967D,0xB7BFD3))
    # Warm footlights and flanking fan palms make the landscaped median legible.
    palms=k.B["StripPalms"]
    for i,d in enumerate((131,148,165,181,198,215,1881,1902,1922,1944,1966)):
        at,h=site(k,d)
        for v in (-12.8,31.8):
            light.box(at(0,v,.04),(11,3.1,.72),h,lin(0x5B4C56))
            art.box(at(0,v,.76),(10.5,2.8,.47),h,lin(0x346627))
            light.box(at(0,v,.1),(11.23,3.4,.22),h,gold)
            for u in (-3.5,1.8):
                panel(palms,[at(u+y*.71,v+y*.71,z) for y,z in ((3.7,1.2),(-3.7,1.2),(-3.7,13+i%3),(3.7,13+i%3))],i%3,3)
    at,h=site(k,165)
    for v in (8.2,10.9):
        for u in range(-12,13,3):
            light.tube(at(u,v,.23),.11,.1,.43,gold,white,6,cap=white)
    # Luxor on the west side. A widening shaft fades to the night colour overhead.
    at,h=site(k,367,117)
    pts=[at(u,v,0) for u,v in ((-47,-47),(47,-47),(47,47),(-47,47))]
    for i,p in enumerate(pts):
        light.face((p,pts[(i+1)%4],at(0,0,56)),(lin(0x051324),lin(0x121D36),lin(0x24314B)))
        beam(light,p,at(0,0,56),.38,steel)
    light.tube(at(0,0,56),1.1,4.2,221,white,lin(0x192243),10)
    tower(hotels,at,-102,14,53,24,49,0xFFA843)
    for z in range(7,52,7):
        light.box(at(-102,14,z),(24.6,53.4,.4),h,gold)
    # Opposite the gold glass, emerald wings step down towards the corner.
    at,h=site(k,1947,-64)
    for u,v,ht in ((0,0,47),(-35,14,34),(36,16,39)):
        tower(hotels,at,u,v,33,35,ht,0x27FD9B)
        for z in range(ht,ht-6,-2):
            light.box(at(u,v,z),(35.6,33.4,.44),h,lin(0x44FF91))

    # A cluster of staggered stone, copper and blue-glass facades. Separate
    # setbacks and distinct crowns give each silhouette a recognisable profile.
    at,h=site(k,1954,78)
    for i,(u,v,z) in enumerate(((-50,1,32),(-36,-7,43),(-24,6,51),(-12,-9,34),
                                (1,0,64),(15,-9,47),(29,8,56),(43,-1,41),
                                (55,-8,31),(-43,19,56),(20,22,59))):
        tint=(0xF38C47,0xF9CF80,0x8EBBFE,0xE9AB99)[i%4]
        tower(hotels,at,u,v,18,14,z,tint)
        for sign in (-1,1):
            light.box(at(u+sign*6.56,v-9.2,0),(.5,.42,z),h,lin(tint))
            light.box(at(u-7.14,v+sign*8.45,0),(.43,.68,z),h,lin(tint))
        light.box(at(u,v,z),(14.35,18.32,.76),h,gold)
        for step in range(2):
            y=z+.76+step*3
            tower(hotels,at,u,v,14-step*3,11-step*3,3,tint,y)
            light.box(at(u,v,y+2.78),(11.3-step*3,14.3-step*3,.34),h,gold)
        if i in (2,4,6,9):
            tone=white if i==2 else gold
            for j in range(4):
                light.tube(at(u,v,z+6.76+j*1.68),5-j,3.4-j,1.7,steel,tone,8)
            light.tube(at(u,v,z+13.46),.58,.16,10,tone,white,8)

    # Coaster rails, sleepers, bent supports and the circular inversion.
    def track(points):
        for j,(p,q) in enumerate(zip(points,points[1:])):
            for t in (-.77,.77):
                beam(light,at(p[0],p[1]+t,p[2]),at(q[0],q[1]+t,q[2]),.57,red)
            beam(light,at(p[0],p[1]-.92,p[2]),at(p[0],p[1]+.92,p[2]),.21,red)
    run=[]
    for j in range(91):
        u=-65+j*1.56
        v=-29+4*math.sin(j*.116)
        z=19+7.5*math.cos(j*.137)+5*math.sin(j*.21)
        run.append((u,v,z))
        if j%5==0:
            for tilt in (-1,1):
                beam(light,at(u+tilt*2.4,v+tilt*2),at(u,v,z),.38,steel)
    track(run)
    track([(-13+12.5*math.sin(j*math.pi/24),-35+j*.04,17.2-12.5*math.cos(j*math.pi/24))
           for j in range(49)])
    # Twin masonry bridge towers, suspension chains and fine deck hangers.
    light.box(at(0,-41,2.7),(112,5,.84),h,stone)
    for u in (-28,28):
        for y in (-43.5,-41,-38.5):
            art.box(at(u,y,.0),(3.44,1.08,12.64),h,stone)
        light.box(at(u,-41,12.4),(3.8,6.6,1.93),h,stone)
        light.box(at(u,-41,14.33),(3.93,6.9,.29),h,gold)
    for y in (-43.5,-38.5):
        def crest(u): return 4.1+9.92*((abs(u%56-28))/28)**2
        for u in range(-56,56,2):
            beam(light,at(u,y,crest(u+28)),at(u+2,y,crest(u+30)),.14,gold)
            beam(art,at(u,y,3.54),at(u,y,crest(u+28)),.10,steel)



def bellagio(k, art, light, casinos, lake):
    """Wrap a single central cupola with arcing, progressively recessed wings."""
    at,h=site(k,3890,60)
    honey, cream, blue, shadow = map(lin,(0xFFCE82,0xFFF0CD,0x3044B4,0x201828))
    def shore(t,r,z=0.17):
        return at(r*math.cos(t)*89,r*math.sin(t)*31,z)
    for j in range(72):
        a,b=j*math.tau/72,(j+1)*math.tau/72
        picture(lake,(shore(a,.001),shore(b,.001),shore(b,1),shore(a,1)),((0,0),(0,.01),(1,1),(1,0)))
        beam(art,shore(a,1,.38),shore(b,1,.38),.63,cream)
        beam(light,shore(a,.996,.73),shore(b,.996,.73),.13,honey)
        if j%3==0:
            light.tube(shore(a,1,.71),.18,.11,.58,honey,cream,6)
            light.tube(shore(a,1,1.29),.25,.22,.4,cream,cream,8,cap=cream)
    for i in range(-5,6):
        x0,x1=-35+min(i,0)*14,35+max(i,0)*14
        if i<0: x1=x0+14
        if i>0: x0=x1-14
        def wall(x): return 48-.0023*x*x
        base=5.2
        top=base+49-abs(i)*2.8
        # Only the centre uses the dome. Crop the straight side bays from
        # either edge of that same existing atlas cell for the wings.
        u,v,cap=(.751,.999,1) if not i else (.755,.827,.89) if i<0 else (.924,.996,.89)
        picture(casinos,[at(x,wall(x),z) for x,z in ((x0,base),(x1,base),(x1,top),(x0,top))],
                ((u,0),(v,0),(v,cap),(u,cap)))
        if i:
            beam(light,at(x0,wall(x0)-.2,top-.43),at(x1,wall(x1)-.2,top-.43),.44,honey)
        else:
            light.tube(at(0,wall(x0)+7,43.6),6.37,6.2,7.2,cream,honey,14,cap=cream)
            light.tube(at(0,wall(x0)+7,50.8),6.34,.45,4.4,honey,cream,14,cap=cream)
        beam(light,at(x0,wall(x0),4.66),at(x1,wall(x1),4.66),1.42,cream)
        for j in range(round((x1-x0)/3.5)):
            x=x0+1.75+j*3.5
            light.box(at(x,wall(x),0),(3.67,2.4,4.21),h,blue)
            light.box(at(x-1.56,wall(x)-2,0),(.56,.75,4.2),h,honey)
            for n in range(6):
                def arch(a):
                    return at(x+1.48*math.cos(a),wall(x)-1.89,2.68+1.32*math.sin(a))
                beam(light,arch(n*math.pi/6),arch((n+1)*math.pi/6),.25,cream)
    for i in range(-17,18):
        v=34-.0017*(i*6.3)**2
        art.box(at(i*6.3,v,.12),(6.35,3.27,1.38),h,shadow)
        art.tube(at(i*6.3,v,1.5),2.7,1.1,2.15,lin(0x366429),lin(0x668951),7)


def paris(k, art, light, hotels, casinos, boards):
    gold, ivory, amber, oxide, dark = map(lin,(0xFFB649,0xFFF3C3,0xE07B1D,0x642812,0x271E30))
    at,h=site(k,4899,-57)
    # Amber lattice, four flared feet framing open arches, lit platforms.
    def radius(z): return 15*(1-z/82)**2.13+.92
    for i in range(15):
        z0,z1=5*i,5*i+5
        a,b=radius(z0),radius(z1)
        for sx in (-1,1):
            for sy in (-1,1):
                beam(light,at(sx*a,sy*a,z0),at(sx*b,sy*b,z1),.73 if i<5 else .44,gold)
                # Leave the lower central arch open between the feet.
                far=b if i<3 else -b
                near=a*.55 if i<3 else a
                beam(light,at(sx*near,sy*a,z0),at(sx*far,sy*b,z1),.24,amber)
                beam(light,at(sx*a,sy*near,z0),at(sx*b,sy*far,z1),.24,amber)
                beam(light,at(sx*b,sy*b,z1),at(sx*b,-sy*b,z1),.16,gold)
                if i<3:
                    beam(light,at(sx*a,sy*a,z0),at(sx*b*.55,sy*b,z1),.26,gold)
                    beam(light,at(sx*a,sy*a,z0),at(sx*b,sy*b*.55,z1),.26,gold)
        if i in (2,6,14):
            width=b*2+3.92
            light.box(at(0,0,z1-1.5),(width,width,1.93),h,oxide)
            for z in (z1-1.52,z1+.39):
                light.box(at(0,0,z),(width+.22,width+.22,.24),h,ivory)
            for j in range(-int(b),int(b)+1):
                for s in (-1,1):
                    light.box(at(j,s*(width/2+.1),z1-1.07),(.53,.22,.91),h,gold)
                    light.box(at(s*(width/2+.1),j,z1-1.07),(.22,.53,.91),h,gold)
    for sign in (-1,1):
        def arch(a,cross):
            x,z=11.2*math.cos(a),3+10.8*math.sin(a)
            y=sign*radius(z)
            return at(x,y,z) if cross else at(y,x,z)
        for j in range(20):
            for cross in (True,False):
                beam(light,arch(j*math.pi/20,cross),arch((j+1)*math.pi/20,cross),.73,gold)
    light.tube(at(0,0,75.58),1.44,.1,7,gold,ivory,8,cap=ivory)
    for i in range(-5,5):
        panel(casinos,[at(i*19+u,-33,z) for u,z in ((-9.5,0),(9.5,0),(9.5,26),(-9.5,26))],2,4)
    for u in (-53,43): tower(hotels,at,u,-53,22,62,44,0xFFD09A)
    # Jewel-blue balloon on a display pylon, with tapering neck, gilded ribs,
    # double waist bands and a collar of diamond-shaped bulbs.
    at,h=site(k,4815,-34)
    red, blue, cobalt, deep=map(lin,(0xFF2615,0x0433FD,0x0077FF,0x072596))
    light.tube(at(0,0,.1),3.5,2.8,10.1,dark,dark,10)
    panel(boards,[at(-3.32,v,z) for v,z in ((3.3,1),(-3.3,1),(-3.3,9.4),(3.3,9.4))],1,4)
    shape=((9.9,2.4,deep),(11.3,3.54,blue),(14.1,6.55,cobalt),(17.4,8.1,blue),
           (20.7,8.5,deep),(23.6,7.8,blue),(26.1,6.2,cobalt),(28.3,3.15,blue),(29,.1,deep))
    def point(z,r,j): return at(r*math.cos(j*math.pi/8),r*math.sin(j*math.pi/8),z)
    for (z,r,c),(zz,rr,cc) in zip(shape,shape[1:]):
        light.tube(at(0,0,z),r,rr,zz-z,c,cc,32)
        for j in range(16):
            beam(light,point(z,r,j),point(zz,rr,j),.13,gold)
    for z,r,ht,c in ((9.6,3.6,.64,gold),(11.04,3.65,.43,red),(17.4,8.4,.37,red),
                     (17.86,8.44,.2,gold),(22.15,8.45,.49,red),(22.6,8.32,.17,ivory),
                     (28.36,3.29,.28,gold)):
        light.tube(at(0,0,z),r,r,ht,c,c,32,cap=c)
    for j in range(16):
        for s in (-.48,.48):
            beam(light,point(24.25,7.71,j),point(25.45,6.97,j+s),.18,ivory)
            beam(light,point(26.44,5.95,j),point(25.45,6.97,j+s),.18,ivory)
    # Planter boxes and the hotel forecourt flank the balloon's pylon.
    for u in (-12,12,31,50,69,88,107):
        for v in (4,10):
            art.box(at(u,v,.08),(11.2,3.24,1.42),h,lin(0xDBAD84))
            light.box(at(u,v,.15),(11.56,3.5,.22),h,ivory)
            for x in (-3,0,3):
                art.tube(at(u+x,v,1.5),1.61,.97,1.26,lin(0x32482E),lin(0x83AD57),7,cap=lin(0x83AD57))
        light.tube(at(u,12.3,.08),.16,.1,3.8,oxide,gold,6)
        light.tube(at(u,12.3,3.87),.39,.39,.66,gold,ivory,8,cap=ivory)
    # Facing south east across the median, a Roman portico on a plinth.
    at,h=site(k,4860,43)
    for i in range(-4,5):
        x=i*5.5
        light.tube(at(x,-3,.3),.75,.58,10.58,lin(0x8C5949),ivory,10)
        for z in (.22,10.64):
            light.box(at(x,-3,z),(1.84,1.84,.71),h,gold)
    light.box(at(0,0,11.23),(49,10,1.32),h,ivory)
    art.roof(at(0,0,12.55),49,10,4,h,gold)
    for i in range(-3,4):
        panel(casinos,[at(i*16-u,6,z) for u,z in ((-8,0),(8,0),(8,23),(-8,23))],0,4)
    for u in (-25,25):
        tower(hotels,at,u,23,27,46,53,0xFFB664)


def scenery(k):
    art=Painted(k);casinos=pictured(k,'CasinoFronts');hotels=pictured(k,'HotelWindows');boards=pictured(k,'VegasMarquees');palms=pictured(k,'StripPalms');crowd=pictured(k,'StripVisitors');lake=pictured(k,'BellagioWater');sky=pictured(k,'DesertMidnight');neon=pictured(k,'BoulevardNeon');signs=pictured(k,'BoulevardSigns')
    amber,brass,dark,red,cream,slate,blue,green,white=map(lin,(0xf2ad47,0xc8a05c,0x292630,0xb85244,0xdfcdb0,0x4b4656,0x536282,0x426a5d,0xe1d8c1))
    light=Light(neon)
    blocks(k,art,light,hotels,boards,casinos)
    boulevard(k,art,light,palms,crowd)
    for d,v,idx in ((3899,34,0),(4850,-15,1),(1910,31,2),(4810,34,3),(6395,-20,4),(8890,-20,5)):
        directory(k,art,light,signs,d,v,idx)
    south_strip(k,art,light,hotels)
    bellagio(k,art,light,casinos,lake)
    paris(k,art,light,hotels,casinos,boards)
    # The Venetian campanile and pedestrian bridge at the intersection.
    at,h=site(k,6380,-37)
    art.box(at(0,0,0),(8.8,8.8,38),h,red);art.box(at(0,0,38),(10,10,6.8),h,cream)
    for s in (-1,1):
        for u in (-3,0,3):art.box(at(u,s*5.04,39),(.96,.1,4.5),h,dark)
    art.tube(at(0,0,44.8),7.35,.15,13.7,green,green,4,cap=brass)
    at,h=site(k,6365)
    art.box(at(0,10.8,7.6),(5.2,45,.8),h,slate)
    for v in range(-11,34,2):
        for u in (-2.5,2.5):
            art.box(at(u,v,8.35),(.11,.13,1.13),h,cream)
            beam(art,at(u,v,9.5),at(u,v+2,9.5),.10,brass)
        if v%4==1:
            panel(crowd,[at(-2.2,v+y,z) for y,z in ((-1.65,8.4),(1.65,8.4),(1.65,10.3),(-1.65,10.3))],v%4,4)
    at,h=site(k,9025,82)
    art.tube(at(0,0),4,2.5,112,cream,cream,10,cap=cream)
    art.tube(at(0,0,112),3.5,9,5,brass,cream,14);art.tube(at(0,0,117),9,7,6.4,slate,cream,14,cap=cream)
    art.tube(at(0,0,123.4),3.5,.25,30,brass,white,9,cap=white)
    for j in range(72):
        a=j*math.tau/72;b=(j+1)*math.tau/72;u=j%18/18;v=u+1/18
        if j//18%2:u,v=1-u,1-v
        def e(t,z):return 4500+15000*math.cos(t),14500*math.sin(t),z+610
        picture(sky,(e(a,-1190),e(b,-1190),e(b,7800),e(a,7800)),((u,0),(v,0),(v,1),(u,1)))
        picture(sky,(e(a,7800),e(b,7800),e(b,25800),e(a,25800)),((u,1),(v,1),(v,1),(u,1)))
    return {'efforts':0}
THEME={'lay':route,'road_builder':road,'land_builder':land,'road_half_width':5.8,'terrain':{'sea':False},'land':{'mid':0x37303f},'night':True,'sky':[0x28182d,0x1c1828,0x131321,0x0e1020,0x0a0a15],'haze':0x302436,'light':[0xffcfb4,1.05],'fill':[0x9ba7d4,0x715774],'sun_altitude':.74,'sun_azimuth':-.81}
