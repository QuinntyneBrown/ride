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
            if (60 < d < 600 or 8740 < d < 9038 or any(abs(d-c)<119 for c in (1930,3890,4860,6380,8940))):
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
        if j%2 and not any(abs(d-a)<w for a,w in ((165,24),(1890,29),(3860,97),(4840,72),(6370,77),(8890,78))):
            for v in (9.6,-10.3,30):
                size=9.2+(j%5)*.83
                panel(palms,[at(0,v+y,z) for y,z in ((3.36,.22),(-3.36,.22),(-3.36,size),(3.36,size))],j%3,3)
        if j%4==2 and abs(d-3840)>24 and abs(d-6350)>22:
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



def venetian(k, art, light, hotels, casinos, crowd, lake):
    ivory, gold, bronze, brick, cream, dark, green = map(lin,(
        0xFFF2CC,0xFFD176,0xA85A22,0xA13C27,0xD6A47C,0x191426,0x24534B))
    at,h=site(k,6410,-39)
    # Palazzo Ducale: a patterned arcade in front of the higher gilded wings.
    for i in range(-5,6):
        panel(casinos,[at(i*16+u,-25,z) for u,z in ((-8,0),(8,0),(8,21),(-8,21))],1,4)
    for u,ht in ((-55,48),(0,57),(55,49)):
        tower(hotels,at,u,-53,42,55,ht,0xE6B174)
        for v in (-50,-32):
            light.box(at(u,v,ht),(55.4,20.4,1.18),h,gold)
        for j in range(-6,7):
            light.box(at(u+j*4.4,-31.92,20),(.58,.38,ht-20),h,cream)
    # The tower's fluted brick shaft and five open bays on each face.
    light.box(at(0,0,.06),(8.9,8.9,32),h,brick)
    for side in (-1,1):
        for axis in (0,1):
            def wall(u,z):
                return at(u,side*4.51,z) if axis else at(side*4.51,u,z)
            for j in range(-3,4):
                beam(light,wall(j*1.3,0),wall(j*1.3,32),.36,lin(0xF27B48))
            for j in range(-3,3):
                beam(light,wall(j*1.52,33),wall(j*1.52,39),.55,ivory)
            for j in range(-2,3):
                for n in range(6):
                    def arch(a):
                        return wall(j*1.52+.77*math.cos(a),37.5+.84*math.sin(a))
                    beam(light,arch(n*math.pi/6),arch((n+1)*math.pi/6),.31,ivory)
    for z,w,ht,c in ((.06,10,2.5,cream),(31,9.46,.57,cream),(31.6,10.24,.31,gold),
                     (31.91,9.58,1.18,ivory),(38.46,10.26,.66,ivory),(39.12,9,2.96,cream),
                     (42,9.83,.44,gold)):
        light.box(at(0,0,z),(w,w,ht),h,c)
    light.box(at(0,0,33),(7.4,7.4,5.5),h,dark)
    for x,y in ((1,1),(1,-1),(-1,-1),(-1,1)):
        light.face((at(5*x,5*y,42.44),at(-5*y,5*x,42.44),at(0,0,55)),(green,lin(0x508176),green))
        beam(light,at(5*x,5*y,42.44),at(0,0,55),.18,gold)
    light.tube(at(0,0,54.95),.42,.09,2.58,gold,ivory,8,cap=gold)
    # Turquoise lagoon, striped moorings and open boats with upswept ends.
    for offset,span in ((-37,54),(43,66)):
        picture(lake,[at(offset+u,v,.15) for u,v in ((-span/2,-23),(span/2,-23),(span/2,16),(-span/2,16))],
                ((0,0),(1,0),(1,1),(0,1)))
        light.box(at(offset,16,.12),(span,1.1,.67),h,cream)
        light.box(at(offset,16,.78),(span,.81,.12),h,ivory)
        for u in range(offset-17,offset+20,7):
            for j in range(8):
                light.tube(at(u,14,.15+.4*j),.18,.18,.4,ivory if j%2 else brick,ivory if j%2 else brick,7)
            light.tube(at(u,14,3.35),.23,0,.56,gold,gold,7)
        for y in (-6,9):
            x=offset+y
            light.box(at(x,y,.18),(8.2,1.72,.46),h,dark)
            light.box(at(x,y,.64),(3,1.5,.55),h,brick)
            for sign in (-1,1):
                beam(light,at(x+sign*3.96,y,.48),at(x+sign*5.43,y,1.68),.53,dark)
                beam(light,at(x+sign*5.43,y,1.68),at(x+sign*5.61,y,2.30),.18,gold)

    # A supported steel-and-glass overpass. Its stairs land on the sidewalk.
    at,h=site(k,6365,9.6)
    violet=lin(0x9221FE)
    light.box(at(0,0,6.22),(5.16,43,1.19),h,lin(0x413475))
    light.face([at(u,v,6.21) for u,v in ((-2.6,-21.5),(-2.6,21.5),(2.6,21.5),(2.6,-21.5))],(bronze,)*4)
    for sign in (-1,1):
        light.box(at(2.62*sign,0,6.43),(.26,43,.72),h,violet)
        for z in (6.25,7.28,8.67):
            light.box(at(2.61*sign,0,z),(.24,43,.12),h,gold if z==8.67 else ivory)
        for v in range(-21,22,2):
            light.box(at(2.58*sign,v,7.36),(.11,.12,1.32),h,cream)
        v=sign*19
        art.box(at(0,v,.0),(4.68,2.5,6.23),h,cream)
        light.box(at(0,v,5.56),(5.2,4.25,.62),h,cream)
        for j in range(18):
            light.box(at(-3-j*.61,v,6.98-.389*j),(.65,3.22,.43),h,cream)
        for shift in (-1.67,1.67):
            beam(light,at(-2.61,v+shift,7.2),at(-13.89,v+shift,.31),.5,violet)
            beam(light,at(-2.61,v+shift,8.24),at(-13.89,v+shift,1.35),.15,ivory)
    for j,v in enumerate(range(-15,16,6)):
        panel(crowd,[at(-1.18,v+y,z) for y,z in ((2.3,7.39),(-2.3,7.39),(-2.3,9.48),(2.3,9.48))],j%4,4)


def gateway(k, art, light, hotels, boards, casinos):
    white, cyan, blue, violet, pink, steel, slate = map(lin,(
        0xFFFEF0,0x22E5FF,0x3554FF,0xC136FF,0xFF4285,0xA4B2CA,0x212230))
    # The STRAT sits farther down the avenue so the needle clears the frame.
    at,h=site(k,9010,29)
    x=109
    light.tube(at(x,0,.1),5,3.7,108,lin(0x565571),steel,14)
    for i in range(3):
        a=i*math.tau/3
        beam(light,at(x+11.5*math.cos(a),11.5*math.sin(a),0),
             at(x+4*math.cos(a),4*math.sin(a),107),3.74,steel)
    for z,r0,r1,ht,col,top in (
            (107,5,12.4,6,steel,white),(113,12.4,13,.8,white,violet),
            (113.8,13,16,4,slate,blue),(117.8,16,16,.88,white,white),
            (118.68,16,12,6,slate,steel),(124.68,12,11.7,1,white,white),
            (125.68,11.7,6.2,4,violet,white),(129.68,6.2,1.6,2.2,steel,white),
            (131.88,1.6,.2,31,white,lin(0xFE193A)),(162.88,.65,.3,2,pink,pink)):
        light.tube(at(x,0,z),r0,r1,ht,col,top,20,cap=top)
    # Crossing gateway ribbons, supporting hangers and a suspended nameplate.
    at,h=site(k,8897,9.56)
    for s in (-1,1):
        def ribbon(i,dz=0):
            t=i*math.pi/40
            return at(s*5.4*math.cos(t),22.57*math.cos(t),23.8*math.sin(t)+dz)
        for i in range(40):
            for dz,w,col in ((0,1.32,cyan),(.71,.21,white),(-.75,.34,blue)):
                beam(light,ribbon(i,dz),ribbon(i+1,dz),w,col)
        light.box(at(0,s*22.5,.08),(13,1.89,1.64),h,slate)
        beam(light,at(-1.4,s*6.4,14.56),at(-1.4,s*6.4,22.85),.12,white)
    light.box(at(-1.4,0,12.6),(.55,18.89,5.89),h,pink)
    for z in (12.5,18.53):
        light.box(at(-1.4,0,z),(.71,18.98,.19),h,white)

    # Low shopfronts along the compressed LINQ promenade, canopy bulbs and planters.
    at,h=site(k,8950,-75)
    for side in (-1,1):
        for i in range(6):
            u,v=side*39,-3+i*9
            colour=(violet,blue,cyan,pink)[i%4]
            light.box(at(u,v,0),(19,8.95,10.8+i%3),h,slate)
            light.box(at(u,v,10.61),(19.48,9.13,.35),h,colour)
            panel(boards,[at(u-side*9.57,v+side*y,z) for y,z in ((-4.1,1),(4.1,1),(4.1,10),(-4.1,10))],i%4,4)
            panel(casinos,[at(u+side*9.64,v+side*y,z) for y,z in ((4.46,0),(-4.46,0),(-4.46,10.5),(4.46,10.5))],i%3,4)
            light.box(at(u+side*9.73,v,9.7),(.41,8.98,.29),h,colour)
            light.box(at(u+side*9.91,v,4.47),(.91,9.03,.42),h,colour)
            light.tube(at(side*24,v,.1),.58,1.53,1.74,slate,colour,9,cap=colour)
            panel(casinos,[at(u+side*9.64,v+side*y,z) for y,z in ((4.46,0),(-4.46,0),(-4.46,10.5),(4.46,10.5))],i%3,4)
            light.box(at(u+side*9.73,v,9.7),(.41,8.98,.29),h,colour)
            light.box(at(u+side*9.91,v,4.47),(.91,9.03,.42),h,colour)
            light.tube(at(side*24,v,1.84),1.49,.09,1.63,lin(0x2A402C),lin(0x589445),8)
        tower(hotels,at,side*52,-13,34,17,26,0xBB59E2)
    for i in range(8):
        u=-116+16*i
        panel(casinos,[at(u+x,30,z) for x,z in ((-8,0),(8,0),(8,9.1),(-8,9.1))],(i//3)%3,4)
        light.box(at(u,30,8.49),(16.23,.51,.34),h,(pink,cyan,violet)[i%3])
        for z in (4.13,4.67):
            light.box(at(u,31,z),(16.23,2.4,.23),h,white)
        if i%2:
            panel(boards,[at(u-2,y+35,z) for y,z in ((3.3,1),(-3.3,1),(-3.3,10.2),(3.3,10.2))],i%4,4)
    for v in (10,30,45):
        for i in range(-15,15):
            def lamp(j): return at(j*2,v,6.4+.015*j*j)
            beam(art,lamp(i),lamp(i+1),.08,slate)
            light.tube(lamp(i),.14,.13,.37,white,white,6,cap=white)


def scenery(k):
    art=Painted(k);casinos=pictured(k,'CasinoFronts');hotels=pictured(k,'HotelWindows');boards=pictured(k,'VegasMarquees');palms=pictured(k,'StripPalms');crowd=pictured(k,'StripVisitors');lake=pictured(k,'BellagioWater');sky=pictured(k,'DesertMidnight');neon=pictured(k,'BoulevardNeon');signs=pictured(k,'BoulevardSigns')
    light=Light(neon)
    blocks(k,art,light,hotels,boards,casinos)
    boulevard(k,art,light,palms,crowd)
    for d,v,idx in ((3899,34,0),(4850,-15,1),(1910,31,2),(4810,34,3),(6431,-14,4),(8915,-22,5)):
        directory(k,art,light,signs,d,v,idx)
    south_strip(k,art,light,hotels)
    bellagio(k,art,light,casinos,lake)
    paris(k,art,light,hotels,casinos,boards)
    venetian(k,art,light,hotels,casinos,crowd,lake)
    gateway(k,art,light,hotels,boards,casinos)
    for j in range(72):
        a=j*math.tau/72;b=(j+1)*math.tau/72;u=j%18/18;v=u+1/18
        if j//18%2:u,v=1-u,1-v
        def e(t,z):return 4500+15000*math.cos(t),14500*math.sin(t),z+610
        picture(sky,(e(a,-1190),e(b,-1190),e(b,7800),e(a,7800)),((u,0),(v,0),(v,1),(u,1)))
        picture(sky,(e(a,7800),e(b,7800),e(b,25800),e(a,25800)),((u,1),(v,1),(v,1),(u,1)))
    return {'efforts':0}
THEME={'lay':route,'road_builder':road,'land_builder':land,'road_half_width':5.8,'terrain':{'sea':False},'land':{'mid':0x37303f},'night':True,'sky':[0x28182d,0x1c1828,0x131321,0x0e1020,0x0a0a15],'haze':0x302436,'light':[0xffcfb4,1.05],'fill':[0x9ba7d4,0x715774],'sun_altitude':.74,'sun_azimuth':-.81}
