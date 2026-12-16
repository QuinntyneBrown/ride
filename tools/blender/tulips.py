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
    # Keep the asphalt at the rider contact plane, including at the shallow crown.
    for i,p in enumerate(r.s[:-1]):
        for a,b,za,zb in ((-2.45,0,-.006,.003),(0,2.45,.003,-.006)):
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
            if side<0 and 424<=j<=428:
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


def mill_body(k,art,mill,folk,billboard,d,offset,gallery):
    at,h=site(k,d,offset)
    cream,green,red,brick,trim,black,oak=map(lin,(0xfff5dd,0x14503a,0xb82b22,0x943c28,0xc99563,0x252221,0x75523c))
    def ring(z,r,n):
        angle=(n+.5)*math.tau/8
        return at(r*math.cos(angle),r*math.sin(angle),z)
    def belt(z,ra,y,rb,tint):
        for n in range(8):
            art.face((ring(z,ra,n),ring(z,ra,n+1),ring(y,rb,n+1),ring(y,rb,n)),(tint,)*4)

    def cladding(rows,cell):
        for (z,r),(y,s) in zip(rows,rows[1:]):
            for n in range(8):
                pts=(ring(z,r,n),ring(z,r,n+1),ring(y,s,n+1),ring(y,s,n))
                picture(mill,pts,((cell+.002,0),(cell+.498,0),(cell+.498,1),(cell+.002,1)))
    if gallery:
        belt(-.29,4.15,6.1,3.81,brick)
        for i in range(1,10):belt(.4*i,4.17-.022*i,.4*i+.029,4.17-.022*i,oak)
        # White braces fan out over the red-brick tower. The walkway starts
        # 6.1 metres above the turf, with a light board skirt underneath.
        belt(5.78,6.77,6.04,6.77,oak)
        belt(6.04,6.77,6.1,1.0,oak)
        belt(6.1,3.87,7.54,3.87,trim)
        for n in range(8):
            for i in range(5):
                a=n+i/5;b=n+(i+1)/5
                def edge(t,z):
                    x=ring(z,6.8,n);y=ring(z,6.8,n+1)
                    return tuple(p+(q-p)*(t-n) for p,q in zip(x,y))
                beam(art,ring(2.2,4.0,a),edge(a,5.87),.14,cream)
                beam(art,edge(a,5.82),edge(a,7.34),.09,cream)
            for z in (6.17,6.71,7.34):
                beam(art,ring(z,6.8,n),ring(z,6.8,n+1),.12,cream)
        cladding(((7.48,4.05),(9.3,3.27),(12.1,2.65),(15.3,2.29)),0)
        for n in range(8):
            beam(art,ring(7.5,4.12,n),ring(9.23,3.31,n),.095,black)
            beam(art,ring(9.23,3.31,n),ring(12,2.67,n),.095,black)
            beam(art,ring(12,2.67,n),ring(15.3,2.34,n),.095,black)
        billboard(folk,at,-4.72,1.7,2.12,1.76,2,3,6.11)
        billboard(folk,at,-5.03,-2.61,1.93,1.81,1,3,6.11)
        art.box(at(-3.79,0,-.29),(.24,1.8,2.49),h,cream)
        art.box(at(-3.95,0,-.29),(.23,1.55,2.32),h,green)
    else:
        belt(-.28,5.24,2.17,4.94,brick)
        cladding(((2.12,5.16),(5.26,4.06),(9.42,3.07),(13.2,2.47)),.5)
        for n in range(8):
            a=(n+1)*math.tau/8
            x=-4.65*math.cos(a);y=-4.65*math.sin(a)
            art.box(at(x,y,.24),(.22,1.72,1.61),h+a,cream)
            art.box(at(x*1.025,y*1.025,.36),(.16,1.46,1.39),h+a,green)
            art.box(at(x*1.044,y*1.044,.36),(.07,.74,1.39),h+a,black)
        art.box(at(-3.01,0,8.17),(.83,1.72,1.97),h,cream)
        art.box(at(-3.46,0,8.28),(.1,1.48,1.72),h,green)
    cap=15.25 if gallery else 13.14
    belt(cap-.19,2.78,cap+.33,2.84,green)
    belt(cap+.35,2.87,cap+1.73,2.36,black)
    belt(cap+1.73,2.36,cap+2.81,1.13,black)
    belt(cap+2.81,1.13,cap+2.94,0,black)
    belt(cap+.30,2.88,cap+.43,2.88,cream)
    art.box(at(-2.6,0,cap-.09),(.39,3.41,.91),h,green)
    art.box(at(-2.79,0,cap+.01),(.14,3.19,.13),h,cream)
    # Aft trestle for turning the cap. The lower end is on the gallery or turf.
    end=6.15 if gallery else -.07
    for side in (-1,1):
        beam(art,at(.61,side*4.31,cap+.29),at(6.33,0,end),.16,oak)
        beam(art,at(-2.44,side*3.38,cap+.29),at(6.33,0,end+1.8),.13,cream)
    beam(art,at(.61,-4.6,cap+.29),at(.61,4.6,cap+.29),.28,trim)
    beam(art,at(1.3,0,cap+2.01),at(6.33,0,end),.31,trim)
    beam(art,at(-2,0,cap+.94),at(-7.34 if gallery else -5.84,0,cap+.94),.43,black)

def garden(k,art,trees,folk,billboard):
    # White timber footbridge with overhead balance beams. Long counterweights
    # hang back over the mill bank, leaving the cyclist's shoulder open.
    at,h=site(k,4180)
    white,oak,dark,green=map(lin,(0xfff8df,0x895835,0x263e41,0x1e5440))
    art.box(at(0,-9,-.22),(2.65,12,.36),h,oak)
    art.box(at(0,-9,.12),(2.68,12,.07),h,lin(0xb98056))
    for x in (-1.3,1.3):
        for j in range(6):
            art.box(at(x,-4-2*j,-.64),(.18,.19,2),h,white)
        for z in (.24,.88,1.31):
            beam(art,at(x,-3.35,z),at(x,-14.16,z),.14,white)
        art.box(at(x,-11.75,-.65),(.26,.29,5.8),h,white)
        beam(art,at(x,-16,5.58),at(x,-6.8,3.95),.29,white)
        beam(art,at(x,-6.8,3.95),at(x,-5.14,.26),.055,dark)
        beam(art,at(x,-11.75,4.1),at(x,-14.41,.21),.16,white)
    art.box(at(0,-15.4,5.28),(2.91,.96,.58),h,green)
    art.box(at(0,-11.75,4.92),(2.84,.28,.23),h,white)
    art.face((at(-1.91,-11.7,-.48),at(1.43,-11.7,-.48),at(1.43,-4.53,-.48),at(-1.91,-4.53,-.48)),(lin(0x32464b),)*4)
    at,h=site(k,4222,-22)
    for i in range(2):
        art.box(at(-11-i*3,2+i*4,-.19),(1.86,.46,.46),h,oak)
        art.box(at(-11-i*3,1.82+i*4,.14),(1.86,.12,.61),h,oak)
    for j in range(8):
        billboard(trees,at,-18+6*j,-13+1.2*math.cos(j),9,11+2.3*math.sin(j),1 if j%2 else 2,4,-.26)
    for i,x in enumerate((-12,-9,5,11)):
        billboard(folk,at,x,3,2.31,1.78,1+i%2,3,-.19)
    # Yellow and cream flowers follow the bank in irregular drifts.
    for i in range(90):
        y=7.89+math.sin(i*.38)*.66
        x=-32+.53*i
        if -45<x<-40:continue
        tint=lin(0xffdc22 if i%4 else 0xfff8d8)
        art.tube(at(x,y,-.2),.46,.32,.45,green,tint,5,tint)
        art.tube(at(x+.23,y-.43,-.2),.39,.27,.34,green,tint,5,tint)


def boat(k,art):
    # A shallow open punt at the foot of the working mill.
    at,h=site(k,9940,10.25)
    hull,oak,paint,shade=map(lin,(0x255947,0x9a613c,0xfff4d6,0x273a32))
    art.box(at(0,0,-.62),(5.4,1.81,.39),h,hull)
    art.box(at(0,0,-.24),(5.04,1.43,.06),h,shade)
    for s in (-1,1):
        art.box(at(0,s*.85,-.28),(5.42,.12,.34),h,hull)
        art.box(at(0,s*.86,.035),(5.47,.13,.075),h,paint)
        art.box(at(s*2.62,0,-.24),(.16,1.79,.34),h,hull)
        art.box(at(s*1.14,0,-.03),(.53,1.55,.11),h,oak)
        art.tube(at(s*3.14,1.36,-.86),.133,.133,1.42,shade,oak,8,paint)
        beam(art,at(s*2.68,.73,.1),at(s*3.14,1.35,.28),.052,paint)
    # Timber rails follow the bank but leave a gap at the landing.
    for i in range(18):
        at,h=site(k,9927+i*3.1,14.22)
        if i in (3,4,5):continue
        art.box(at(0,0,-.24),(.18,.18,1.36),h,oak)
        if i not in (2,17):
            for z in (.41,.91):
                beam(art,at(0,0,z),at(3.1,0,z),.124,oak)


def farmyard(k,art,trees,billboard):
    # Brick farm with projecting gables and capped central steps. Long green
    # shutters on both floors of the neighbouring bulb drying shed.
    at,h=site(k,7664,-34)
    brick,mortar,cream,roof,slate,glass,green,soil,leaves=map(lin,(
        0xbb5035,0xcc7b4d,0xfff9dd,0xb23922,0x433733,0x304b54,0x125441,0xa99268,0x416320))
    def box(x,y,z,w,d,t,hue):
        art.box(at(x,y,z),(w,d,t),h,hue)
    def window(x,y,z,w=1.27,t=2.32,doors=False):
        box(x,y,z,w+.26,.16,t+.25,cream)
        box(x,y+.1,z+.12,w,.14,t,green if doors else glass)
        box(x,y+.21,z+.12,.064,.06,t,cream)
        if not doors:
            for i in (1,2):box(x,y+.21,z+.12+i*t/3,w,.06,.065,cream)
            for s in (-1,1):box(x+s*(w/2+.36),y+.12,z+.06,.43,.11,t+.14,green)
        else:
            for i in range(5):box(x,y+.18,z+.4+.5*i,w,.04,.067,slate)
    box(8,1,-.25,45,24,.12,soil)
    box(0,0,-.18,18,10,5.24,brick)
    for j in range(10):
        box(0,0,j*.49,18.065,10.065,.052,mortar)
    for side in (-1,1):
        pts=(at(-9,side*5,5),at(9,side*5,5),at(9,0,9),at(-9,0,9))
        art.face(pts[::-side],(roof,)*4)
        art.face((at(side*9,-5,5),at(side*9,5,5),at(side*9,0,9))[::side],(brick,)*3)
        for i in (-2.5,2.5):
            box(side*9.08,i,.6,.2,1.6,2.79,cream)
            box(side*9.2,i,.74,.09,1.36,2.51,glass)
            box(side*9.3,i,.78,.06,.08,2.49,cream)
            box(side*9.3,i,2.31,.06,1.36,.12,cream)
        beam(art,at(-9.21,side*5.2,5),at(-9.21,0,9.16),.21,cream)
        box(side*7,-.7,7.81,.82,.95,2.7,brick)
        box(side*7,-.7,10.3,1.1,1.18,.34,slate)
        x=side*6.41
        box(x,5.49,-.18,4.01,1.24,5.37,brick)
        window(x,6.1,.67,1.62,2.92)
        window(x,6.14,5.06,.78,1.29)
        art.face((at(x+2,6.1,5),at(x-2,6.1,5),at(x,6.1,8.03)),(brick,)*3)
        for s in (-1,1):
            pts=(at(x+s*2.21,6.44,5.03),at(x+s*2.21,1,5.03),at(x,1,8.18),at(x,6.44,8.18))
            art.face(pts[::-s],(roof,)*4)
            beam(art,pts[0],pts[-1],.17,cream)
        window(side*3.18,5.08,.86,1.05,2.42)
    box(0,5.28,-.21,3.54,.88,6.35,brick)
    for j in range(5):
        box(0,5.28,6+j*.72,3.43-j*.68,.88,.77,brick)
        box(0,5.28,6.67+j*.72,3.69-j*.68,1.02,.15,cream)
    window(0,5.8,4.21,1.1,1.96)
    box(0,5.81,-.15,1.87,.31,3.61,cream)
    box(0,6,-.15,1.54,.19,3.34,green)
    box(0,6.18,2.61,1.32,.11,.52,glass)
    box(0,6.4,-.12,2.41,1,.21,slate)
    # Wide paired air doors and a flat overhanging cornice.
    box(22,1,-.25,21,10,7.77,brick)
    box(22,1,7.48,21.71,10.54,.42,slate)
    box(22,1,7.35,21.39,10.21,.19,cream)
    for i in range(7):
        for j in range(2):
            window(13+i*3,6.08,.19+3.5*j,1.96,2.78,True)
    for i in range(13):
        billboard(trees,at,-12+i*4.1,-12+math.sin(i),6.23,15+2*math.sin(i*1.5),3,4,-.22)
    for i in range(20):
        if abs(i-6)>1:box(-12+i*2,12,-.24,2.03,1,1+.11*math.sin(i),leaves)
    for i in range(5):
        billboard(trees,at,34,.42-3.58*i,10,10.67+.8*math.cos(i),2,4,-.29)


def scenery(k):
    art=Painted(k);beds=pictured(k,'BulbBeds');water=pictured(k,'Sloten');trees=pictured(k,'PolderTrees');homes=pictured(k,'BulbFarms');folk=pictured(k,'BulbVisitors');rim=pictured(k,'PolderHorizon');mill=pictured(k,'SmockTimber')
    wood,dark,cream,green,slate=map(lin,(0x80553c,0x32352e,0xe4dfc6,0x5d6d44,0x57636a))
    def billboard(mesh,at,u,v,w,h,cell,count,base=-.5):
        a=cell/count;b=(cell+1)/count
        picture(mesh,[at(u,v+dx,base+z) for dx,z in ((-w/2,0),(w/2,0),(w/2,h),(-w/2,h))],((a+.001,0),(b-.001,0),(b-.001,1),(a+.001,1)))
    fields(k,art,beds,water,trees,homes,folk,billboard)
    mill_body(k,art,mill,folk,billboard,4222,-22,True)
    garden(k,art,trees,folk,billboard)
    mill_body(k,art,mill,folk,billboard,9974,23,False)
    boat(k,art)
    farmyard(k,art,trees,billboard)
    for j in range(72):
        a=j*math.tau/72;b=(j+1)*math.tau/72;u=j%18/18;v=u+1/18
        if j//18%2:u,v=1-u,1-v
        def e(t,z):return 4900+14500*math.cos(t),14500*math.sin(t),z
        picture(rim,(e(a,-800),e(b,-800),e(b,8200),e(a,8200)),((u,0),(v,0),(v,1),(u,1)))
        picture(rim,(e(a,8200),e(b,8200),e(b,27500),e(a,27500)),((u,1),(v,1),(v,3.14),(u,3.14)))
    return {'efforts':0}

THEME={'lay':route,'road_builder':road,'land_builder':land,'road_half_width':2.45,'terrain':{'sea':False},'land':{'mid':0x81965d},'sky':[0xd6e3de,0xc8dfee,0xa8cde5,0x81b2d7,0x6da4cf],'haze':0xd4e1df,'light':[0xfff2d9,1.62],'fill':[0xd3e6ee,0x96987a],'sun_altitude':.75,'sun_azimuth':-.82}
