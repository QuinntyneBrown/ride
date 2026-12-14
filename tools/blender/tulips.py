"""Dutch bulb country: parcelled polder fields, sloten, willow rows and smock mills."""
import math
from arenberg import beam
from iten_landmarks import site,picture,pictured
from worldkit import Painted,lin

PROFILE=((0,1),(1800,1),(2150,2),(2400,1),(5200,1),(5650,2),(5900,1),(8900,1),(9400,2),(9700,1),(10100,1))
def elevation(d):
    for (a,z),(b,y) in zip(PROFILE,PROFILE[1:]):
        if d<=b:return z+(y-z)*max(0,(d-a)/(b-a))
    return 1

def heading(d):
    # The farm lanes follow the long boundaries, with a dogleg to cross each waterway.
    h=.04
    for at,delta in ((1740,.94),(2320,-.96),(3920,-.72),(4430,.72),(5550,1.16),(5970,-1.16),(7390,-.72),(7830,.72),(9250,.83),(9630,-.83)):
        h+=delta*(.5+.5*math.tanh((d-at)/31))
    return h

def route(course,theme,bc):
    st=bc.stages(course['plan']);length=st[-1]['to'];x=y=0;rows=[]
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;h=heading(d)
        rows.append(dict(d=d,x=x,y=y,z=elevation(d),h=h,k=heading(d+.5)-heading(d-.5),g=100*(elevation(d+.5)-elevation(d-.5))))
        x+=bc.STEP*math.cos(heading(d+bc.STEP/2));y+=bc.STEP*math.sin(heading(d+bc.STEP/2))
    return rows,st,length,sum((s['to']-s['from'])*s['level'] for s in st)/length,1

def road(r,st,length,col,bc):
    paving=bc.Builder('PolderLane','terrain');paving.colours=[];paving.uvs=[]
    for i,p in enumerate(r.s[:-1]):
        for a,b,za,zb in ((-2.45,0,.045,.1),(0,2.45,.1,.045)):
            pts=[r.at(i,a,za),r.at(i+1,a,za),r.at(i+1,b,zb),r.at(i,b,zb)]
            picture(paving,pts,[((v+2.45)/4.9,0) for v in (a,a,b,b)])
    paving.build(col)

def land(r,col,theme,bc):
    ground=bc.Builder('PolderGrass','terrain');ground.colours=[];ground.uvs=[]
    for i in range(0,len(r.s)-1,4):
        end=min(i+4,len(r.s)-1)
        for a,b in ((-530,-5),(-5,-3.97),(-3.97,-2.42),(-2.42,2.42),(2.42,3.97),(3.97,5),(5,530)):
            def height(x):return -.94 if abs(x)>4 else (-.075 if abs(x)>3 else -.018)
            za=height(a);zb=height(b)
            pts=[r.at(i,a,za),r.at(end,a,za),r.at(end,b,zb),r.at(i,b,zb)]
            picture(ground,pts,[(x*.1,y*.1) for x,y,_ in pts])
    return ground.build(col),lambda x,y:.23

def crossing(k,art):
    # The little yellow steel bridge carries a cycle path across the side ditch.
    # Its deck runs across the water, never across the racing line.
    at,h=site(k,2180)
    yellow,amber,blue,oak=map(lin,(0xffc116,0xf9a108,0x445354,0xb08c67))
    art.box(at(0,13,-.09),(3.15,21,.15),h,oak)
    for s in (-1,1):
        x=1.52*s
        for y in (4,7,16,19):
            art.box(at(x,y,-.83),(.32,.32,.95),h,blue)
        art.box(at(x,12,-.17),(.22,15,.32),h,amber)
        for y in range(4,21,2):
            rise=1.23
            art.box(at(x,y,.09),(.12,.12,rise-.1),h,yellow)
            if y<20:
                beam(art,at(x,y,rise),at(x,y+2,rise),.07,blue)
                if s<0:
                    def edge(v):return .13+.99*math.sin(math.pi*(v-4)/16)
                    art.face((at(x-.11,y,edge(y)),at(x-.11,y+2,edge(y+2)),at(x-.11,y+2,.06),at(x-.11,y,.06)),(amber,amber,yellow,yellow))
                    beam(art,at(x-.11,y,edge(y)),at(x-.11,y+2,edge(y+2)),.11,yellow)
        for z in (.52,1.06):
            beam(art,at(x,4,z),at(x,20,z),.08,blue)


def flowers(k,art):
    at,h=site(k,154,-3.58)
    cream,red,green,navy,oak=map(lin,(0xfff4da,0xe71b30,0x145b45,0x24598b,0xad7843))
    art.tube(at(0,0,-.22),.08,.065,3.5,navy,cream,8)
    for j in range(3):
        art.tube(at(0,0,.35+j*.44),.087,.087,.21,navy,navy,8)
    at,h=site(k,160,3.54)
    # Roadside tulip stall. Lower shelf and three buckets of cut blooms.
    art.face((at(-1.4,-.93,-.018),at(1.5,-.93,-.018),at(1.5,.37,-.018),at(-1.4,.37,-.018)),(lin(0x27361e),)*4)
    art.box(at(0,0,-.08),(2.5,1.65,.96),h,green)
    art.box(at(0,0,.88),(2.57,1.76,.09),h,oak)
    for u in (-1.15,1.15):
        for v in (-.68,.68):
            art.box(at(u,v,-.22),(.09,.09,2.66),h,cream)
    for j in range(8):
        art.box(at(-1.26+j*.36,0,2.36),(.36,2,.18),h,cream if j%2 else red)
    for j,hue in enumerate((0xf11f11,0xffce00,0xff69a9)):
        y=(j-1)*.54
        art.tube(at(-1,y,.97),.15,.22,.38,navy,green,8,green)
        for n in range(7):
            x=-1+.17*math.sin(2.4*n);v=y+.17*math.cos(2.4*n)
            z=1.57+.11*math.sin(n)
            beam(art,at(-1,y,1.3),at(x,v,z),.047,green)
            art.tube(at(x,v,z),.09,.095,.15,lin(hue),lin(hue),6,lin(hue))
    art.tube(at(.92,.53,-.19),.055,.045,5.45,oak,cream,8)
    for j,tint in enumerate((red,cream,navy)):
        for n in range(5):
            def flag(i,edge):
                return at(.92+.21*math.sin(i*1.7),.53+i*.4,5.05-(j+edge)*.4-.035*i)
            art.face((flag(n,0),flag(n+1,0),flag(n+1,1),flag(n,1)),(tint,)*4)


def fields(k,art,beds,water,trees,homes,folk,billboard):
    # The beds nearest the road follow 18 m parcels. The card flowers in
    # bulb-country.ts use the same parcel index, cultivar and breaks for water.
    for j in range(-4,561):
        d=j*18
        for side in (-1,1):
            bank=7.25
            if side>0 and 118<=j<=122:bank=19
            if side>0 and 551<=j<=556:bank=13
            if side<0 and 232<=j<=236:bank=12
            def quad(a,b,za,zb):
                return [k.road.pos(d+u,side*v,z) for u,v,z in ((0,a,za),(18,a,za),(18,b,zb),(0,b,zb))]
            picture(water,quad(4.42,bank,-.52,-.52),((0,0),(0,1),(1,1),(1,0)))
            art.face(quad(bank-.28,bank+.43,-.86,-.18)[::side],(lin(0x312013),)*2+(lin(0x4c7b31),)*2)
            art.face(quad(bank+.43,151,-.18,-.24)[::side],(lin(0x699433),)*4)
            # Keep farmyards, the gallery and working sails clear.
            first=0
            if bank>8:first=2
            if side<0 and 424<=j<=427:
                first=3
                # A short red nursery bed between the ditch and the farmhouse.
                picture(beds,quad(9,19,.24,.24),((.06,0),(.06,12),(.94,12),(.94,0)))
            kind=(j//4+(3 if side>0 else 0))%6
            if 7<=j<=10:kind=0
            if 325<=j<=330:kind=5 if side>0 else 6
            if 549<=j<=556:kind=0 if side<0 else 4
            for n in range(first,8):
                a=9+n*17
                cult=(kind+n)%7
                if 7<=j<=10:cult=(0,4,1,2,3,0,4,1)[n]
                if 325<=j<=330:cult=(kind,6,4,5,2,6,5,4)[n]
                if 549<=j<=556:cult=(kind,0,4,0,4,0,3,1)[n]
                picture(beds,quad(a,a+16.7,.24,.24),((cult+.05,0),(cult+.05,12),(cult+.95,12),(cult+.95,0)))
                if n==first:
                    art.face(quad(a,a,-.2,.24)[::side],(lin(0x316030),)*4)
            if j%20 in (1,2,3):
                at,_=site(k,d+3,side*145)
                billboard(trees,at,0,0,7.6,16,3,4,-.35)
            if j%26==0:
                at,_=site(k,d+8,side*126)
                billboard(homes,at,0,0,28,14,j//26%4,4,-.22)
            if j%8==2 and first==0 and not (324<=j<=331 or 548<=j<=556):
                at,_=site(k,d+11,side*7.89)
                billboard(trees,at,0,0,4.1,6.2,0,4,-.22)
            if j%6==2 or first:
                for i in range(11):
                    at,_=site(k,d+i*.28+1,side*4.44)
                    colour=lin(0x9d9336 if i%2 else 0x437025)
                    for m in (-1,1):
                        art.face((at(-.11,0,-.58),at(.11,0,-.58),at(.2*m,.23*m,.15+.36*math.sin(i))),(colour,)*3)
    # Dark reflections spread below the span towards the rider.
    at,h=site(k,2180)
    art.face((at(-2.42,4.72,-.477),at(2.33,4.72,-.477),at(2.33,18.78,-.477),at(-2.42,18.78,-.477)),(lin(0x273e42),)*4)
    for d in (5675,9345):
        at,h=site(k,d)
        for side in (-1,1):
            for u in range(-6,7,3):
                art.box(at(u,side*2.92,-.14),(.14,.14,1.14),h,lin(0xe6e4ce))
            for z in (.54,.91):
                beam(art,at(-6,side*2.92,z),at(6,side*2.92,z),.08,lin(0xe6e4ce))
    for d,v in ((2178,-3.64),(2191,20),(5904,3.62),(5913,-3.51),(7700,3.55)):
        at,_=site(k,d,v)
        billboard(folk,at,0,0,1.85,1.94,1 if d in (5904,2178) else 2,3,-.08)
    for i in range(7):
        at,_=site(k,2187+i*5,19.8 if i<4 else 8.2)
        billboard(trees,at,0,0,4.7,5.85+.3*math.cos(i),0,4,-.24)
    crossing(k,art)
    flowers(k,art)


def scenery(k):
    art=Painted(k);beds=pictured(k,'BulbBeds');water=pictured(k,'Sloten');trees=pictured(k,'PolderTrees');homes=pictured(k,'BulbFarms');folk=pictured(k,'BulbVisitors');rim=pictured(k,'PolderHorizon');mill=pictured(k,'SmockTimber')
    wood,dark,cream,green,slate=map(lin,(0x80553c,0x32352e,0xe4dfc6,0x5d6d44,0x57636a))
    def billboard(mesh,at,u,v,w,h,cell,count,base=-.5):
        a=cell/count;b=(cell+1)/count
        picture(mesh,[at(u,v+dx,base+z) for dx,z in ((-w/2,0),(w/2,0),(w/2,h),(-w/2,h))],((a+.001,0),(b-.001,0),(b-.001,1),(a+.001,1)))
    fields(k,art,beds,water,trees,homes,folk,billboard)
    for d,v in ((4222,-22),(9974,23)):
        at,h=site(k,d,v)
        def ring(z,r,a):return at(r*math.cos(a),r*math.sin(a),z)
        for n in range(12):
            a=n*math.tau/12;b=(n+1)*math.tau/12
            for lo,hi,ra,rb in ((-.7,4.2,4.55,4.1),(4.2,12.8,3.6,2.15),(12.8,14.45,2.4,.55)):
                pts=(ring(lo,ra,a),ring(lo,ra,b),ring(hi,rb,b),ring(hi,rb,a))
                cell=0 if lo<4 or lo>12 else .5
                picture(mill,pts,((cell+.002,0),(cell+.498,0),(cell+.498,1),(cell+.002,1)))
            beam(art,ring(4.2,4.7,a),ring(4.2,4.7,b),.58,wood)
            beam(art,ring(5.4,4.7,a),ring(5.4,4.7,b),.12,cream)
            beam(art,ring(4.3,4.7,a),ring(5.4,4.7,a),.12,cream)
            beam(art,ring(.5,4.0,a),ring(4.1,4.7,a),.17,wood)
    for idx,(u,v) in enumerate(((7635,-35),(7655,-43),(7700,-57))):
        at,h=site(k,u,v);billboard(homes,at,0,0,25,12,idx,4)
    for j in range(72):
        a=j*math.tau/72;b=(j+1)*math.tau/72;u=j%18/18;v=u+1/18
        if j//18%2:u,v=1-u,1-v
        def e(t,z):return 4900+14500*math.cos(t),14500*math.sin(t),z
        picture(rim,(e(a,-800),e(b,-800),e(b,8200),e(a,8200)),((u,0),(v,0),(v,1),(u,1)))
        picture(rim,(e(a,8200),e(b,8200),e(b,27500),e(a,27500)),((u,1),(v,1),(v,3.14),(u,3.14)))
    return {'efforts':0}

THEME={'lay':route,'road_builder':road,'land_builder':land,'road_half_width':2.45,'terrain':{'sea':False},'land':{'mid':0x81965d},'sky':[0xd6e3de,0xc8dfee,0xa8cde5,0x81b2d7,0x6da4cf],'haze':0xd4e1df,'light':[0xfff2d9,1.62],'fill':[0xd3e6ee,0x96987a],'sun_altitude':.75,'sun_azimuth':-.82}
