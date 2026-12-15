"""Five circuits of a shared urban park. Distances and landmarks recur at each lap."""
import math
from worldkit import Painted,lin,smooth
from iten_landmarks import pictured,picture,site
from bondi import beam

LAP=2645
R=LAP/math.tau
PROFILE=((0,23),(390,27),(830,24),(1310,28),(1810,21),(2290,24),(2645,23))


def height(d):
    d%=LAP
    for (a,z),(b,y) in zip(PROFILE,PROFILE[1:]):
        if d<=b:return z+(y-z)*smooth(a,b,d)
    return 23


def pos(d,left=0,up=0):
    t=d/R
    return ((R-left)*math.sin(t), R-(R-left)*math.cos(t), height(d)+up)


def route(course,theme,bc):
    stages=bc.stages(course['plan']);length=stages[-1]['to'];rows=[]
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;x,y,z=pos(d)
        rows.append(dict(d=d,x=x,y=y,z=z,h=d/R,k=1/R,g=100*(height(d+bc.STEP)-z)/bc.STEP))
    mean=sum((s['to']-s['from'])*s['level'] for s in stages)/length
    return rows,stages,length,mean,.02


def road(r,st,length,col,bc):
    b=bc.Builder('ParkAsphalt','terrain');b.colours=[]
    def strip(d,e,v,w,z,c):
        b.quad(pos(d,v,z),pos(e,v,z),pos(e,w,z),pos(d,w,z));b.colours.extend([lin(c)]*4)
    for d in range(0,LAP,5):
        e=min(LAP,d+5);strip(d,e,-4.5,4.5,.035,0xB6AC99);strip(d,e,-4.23,4.23,.057,0x565956)
        for v in (-.105,.075):strip(d,e,v,v+.058,.070,0xE4CB79)
        if d%20==0:strip(d,d+2,3.44,3.52,.074,0xD4D0B9)
    b.build(col)


def land(r,col,theme,bc):
    b=bc.Builder('ParkLawn','terrain');b.colours=[]
    def surface(d,v):
        if v<0:return height(d)+max(0,min(1,(-v-25)/120))*(4+2*math.sin(d/115))
        return height(d)+(23-height(d))*smooth(25,130,v)
    bands=(-350,-155,-70,-32,-16,-4,4,16,32,70,130,210,300,R)
    for d in range(0,LAP,10):
        e=min(d+10,LAP)
        for j,(u,v) in enumerate(zip(bands,bands[1:])):
            q=[]
            for t,s in ((d,u),(e,u),(e,v),(d,v)):
                x,y,_=pos(t,s);q.append((x,y,surface(t,s)-.07))
            b.quad(*q)
            for t,s in ((d,u),(e,u),(e,v),(d,v)):
                warm=int(3*math.sin(t/36+s/18)+2*math.cos(s/29+t/19));b.colours.append(lin(0x75A344+warm*0x010101))
    b.build(col)
    def sample(x,y):
        t=math.atan2(x,R-y)%math.tau;return surface(t*R,R-math.hypot(x,y-R))-.07
    return None,sample


# Stations use Blender metres. A positive lateral offset is to the rider's left.
INK,BRONZE,STONE,CREAM,OCHRE=[lin(c) for c in (0x163F3E,0xB78545,0xAB9173,0xFFEBBD,0xFFBD2D)]
COBALT,SCARLET,TURQUOISE,LEMON=[lin(c) for c in (0x196AA6,0xE54332,0x04B3AA,0xFFDB49)]
CEDAR,BARK,HONEY=[lin(c) for c in (0xB36C3A,0x603924,0xE7A35D)]


def rail(art,points,r,color):
    for a,b in zip(points,points[1:]):
        beam(art,a,b,r,r,color)


def oval(art,at,x,y,z,a,b,c,base,top,n=8):
    # Two staggered rings keep the underside in shade.
    def edge(i,t):
        v=(i+t*.24)*math.tau/n
        return at(x+a*math.cos(v),y+b*math.sin(v),z+t*c*.34)
    for i in range(n):
        p,q,r,s=edge(i,-1),edge(i+1,-1),edge(i+1,1),edge(i,1)
        art.face((at(x,y,z-c),q,p),(base,)*3)
        art.face((p,q,r,s),(base,base,top,top))
        art.face((s,r,at(x,y,z+c)),(top,)*3)


def disk(art,at,x,y,z,r1,r2,c,n=16):
    def edge(i):
        a=i*math.tau/n
        return at(x+r1*math.cos(a),y+r2*math.sin(a),z)
    for i in range(n):
        art.face((at(x,y,z),edge(i),edge(i+1)),(c,)*3)


def oak(k,art,d,v,scale=1):
    at,h=site(k,d,v)
    z=k.height_at(*at(0,0)[:2])-at(0,0)[2]
    crown(at,k.B['PlaygroundTrees'],d,scale)
    shade(k,art,at,1.28*scale,0,5.42*scale,.72)
    def p(x,y,w):return at(x*scale,y*scale,z+w*scale)
    dark,lit,leaf,light=map(lin,(0x392F1B,0x876344,0x53823F,0x7FA53B))
    art.tube(p(0,0,-.18),.7*scale,.39*scale,4.6*scale,dark,lit,9)
    for i in range(8):
        a=i*2.4+d
        x,y=math.cos(a),math.sin(a)
        hi=6+.8*math.sin(a*3)
        beam(art,p(1.3*x,1.3*y,0),p(.3*x,.3*y,.62),.35*scale,.27*scale,dark)
        rail(art,[p(0,0,2.9+.34*(i%4)),p(1.9*x,1.9*y,hi-1.5),p(3*x,3*y,hi+.3)],.36*scale,lit)
        beam(art,p(1.9*x,1.9*y,hi-1.5),p(2*x-y,2*y+x,hi+.5),.17*scale,.22*scale,dark)
        oval(art,p,3.43*x,3.43*y,hi,2.65,2.8,1.78,leaf,light,7)
        oval(art,p,2.68*x,2.68*y,hi+1.9,2.98,2.76,1.96,leaf,lin(0xBCCE51 if i%2 else 0x8FAC3D),7)
    oval(art,p,0,0,8.9,4.2,4.1,2.5,leaf,light,9)


def border(art,at,x,y,z,n):
    for i in range(n):
        u=x+.17*i
        v=y+.21*math.cos(i*2.4)
        h=z+.34+.14*math.sin(i*1.7)
        art.tube(at(u,v,z-.11),.29,.18,.35,lin(0x245128),lin(0x739629),6,lin(0x6E992F))
        for offset in (0,.21):
            hi=h+offset
            warm=i%8<4
            beam(art,at(u,v,z),at(u,v-offset,hi),.025,.028,lin(0x355225))
            art.tube(at(u,v-offset,hi),.13,.075,.085,lin(0xFF9B18 if warm else 0xAD1764),LEMON if warm else lin(0xFF5197),7,lin(0x5D260E))


def commuter(art,at,h,x,y,c):
    def p(u,z,side=0):return at(x+u,y+side,.03+z)
    steel,tyre=lin(0xA0BBB0),lin(0x192325)
    for u in (-.57,.57):
        wheel=[p(u+.342*math.cos(i*math.pi/10),.36+.342*math.sin(i*math.pi/10)) for i in range(21)]
        rail(art,wheel,.051,tyre)
        for end in wheel[:-1:2]:beam(art,p(u,.36),end,.014,.014,steel)
    rail(art,[p(-.57,.36),p(-.23,.83),p(-.02,.31),p(.43,.84),p(.57,.36)],.054,c)
    rail(art,[p(-.57,.36),p(-.02,.31),p(.38,.69)],.048,c)
    beam(art,p(-.25,.87),p(.40,.96),.048,.051,c)
    beam(art,p(-.22,.75),p(-.30,1),.038,.038,steel)
    oval(art,at,x-.30,y,1.05,.16,.11,.046,tyre,BARK)
    rail(art,[p(.47,.74),p(.34,1.18),p(.34,1.18,-.3)],.05,steel)
    beam(art,p(.34,1.18),p(.34,1.18,.3),.045,.045,tyre)
    for i in range(3):
        art.box(at(x+.63,y,.86+i*.10),(.29,.42,.075),h,BRONZE)
    # Parks Department post-and-ring stand.
    art.tube(at(x,y-.18,-.1),.045,.04,1.18,steel,INK,8,INK)
    ring=[p(.29*math.sin(i*math.pi/8),.72+.29*math.cos(i*math.pi/8),-.18) for i in range(17)]
    rail(art,ring,.048,INK)


def gateway(k,art):
    at,h=site(k,91,0)
    for side in (-1,1):
        v=side*5.35
        for i in range(11):
            w=1.36 if i in (0,1,9) else 1.16
            art.box(at(0,v,-.13+.38*i),(w,w,.383),h,lin((0xAE916D,0xC0A078,0xD6BD90)[i%3]))
        art.box(at(0,v,4.03),(1.62,1.62,.22),h,CREAM)
        art.tube(at(0,v,4.24),.5,.22,.36,INK,BRONZE,8,BRONZE)
        oval(art,at,0,v,4.93,.35,.35,.49,OCHRE,CREAM)
        art.tube(at(0,v,5.29),.37,.04,.26,INK,INK,8,BRONZE)
        for u in (-.22,.22):
            for i in range(10):
                x=1.16+i*.385
                art.tube(at(x,v+u,-.04),.043,.043,1.57,INK,INK,6,OCHRE)
            for z in (.22,1.35):
                beam(art,at(.55,v+u,z),at(4.62,v+u,z),.08,.08,INK)
        # Clear paving from the ring stands to the cycling path.
        art.box(at(-5.52,side*6.61,-.185),(9.5,4.31,.182),h,lin(0xC4B296))
        art.box(at(-7.85,side*5.31,0),(5.51,1.2,.36),h,STONE)
        art.box(at(-7.85,side*5.31,.34),(5.67,1.25,.075),h,CREAM)
        border(art,at,-10.35,side*5.33,.41,30)
        x,y=-6.62,side*5.39
        art.tube(at(x,y,.4),.097,.058,2.66,INK,BRONZE,9,INK)
        beam(art,at(x-.19,y,2.94),at(x+.14,y,2.94),.085,.08,INK)
    for i,c in enumerate((TURQUOISE,SCARLET)):
        commuter(art,at,h,-3.81+2.28*i,-5.33,c)
    gate=pictured(k,'ParkSign')
    art.box(at(-2,5.86,.65),(.23,2.67,1.6),h,INK)
    for y in (4.66,7.06):
        art.box(at(-2,y,-.17),(.16,.16,2.61),h,INK)
    picture(gate,(at(-2.127,7.06,.73),at(-2.127,4.66,.73),at(-2.127,4.66,2.14),at(-2.127,7.06,2.14)),((0,0),(1,0),(1,1),(0,1)))
    def arc(v):
        return 5.69-.061*v*v
    # Ironwork, two bands of rivets and an open spandrel on each side.
    for i in range(32):
        y=i/3-16/3
        for z in (0,1.33):
            for u in (-.08,.08):
                beam(art,at(u,y,z+arc(y)),at(u,y+1/3,z+arc(y+1/3)),.19,.15,INK)
        beam(art,at(0,y,arc(y)),at(0,y,arc(y)+1.33),.055,.058,INK)
        if i%2==0:
            art.tube(at(0,y,arc(y)+1.36),.08,.017,.31,INK,BRONZE,6,OCHRE)
    for side in (-1,1):
        for i in range(3):
            y=(3.12+i*.80)*side
            scroll=[at(-.17,y+side*math.sin(t*.42)*.364,arc(y)+.64+.54*math.cos(t*.42)) for t in range(16)]
            rail(art,scroll,.07,BRONZE)
        rail(art,[at(0,side*5.1,3.4),at(0,side*4.35,4.15),at(0,side*3.38,4.99)],.21,INK)
    # Raised brass stroke letters read from the approach.
    letters=(
        ((0,0),(0,1),(.7,1),(.87,.86),(.87,.63),(.7,.5),(0,.5)),
        ((0,0),(.43,1),(.55,1),(1,0),(.8,.4),(.18,.4)),
        ((0,0),(0,1),(.7,1),(.87,.86),(.87,.63),(.7,.5),(0,.5),(.45,.5),(.96,0)),
        ((0,1),(0,0),(0,.39),(.97,1),(.32,.6),(.97,0)))
    art.box(at(0,0,5.53),(.44,5.56,1.43),h,INK)
    for i,char in enumerate(letters):
        rail(art,[at(-.23,2.42-1.31*i-x,5.77+z) for x,z in char],.166,LEMON)
    # Cast iron pendant is centred over the path.
    art.tube(at(0,0,5.12),.029,.035,.46,INK,INK,6)
    oval(art,at,0,0,4.92,.27,.27,.36,BRONZE,CREAM)
    art.tube(at(0,0,5.13),.36,.06,.18,INK,BRONZE,8)
    for d,v,s in ((75,12.1,1.09),(78,-13,1.18),(106,13.8,.87),(104,-15,1.13),(126,10,1),(129,-7,.82),
                  (420,-13,1.25),(453,-12,1.17),(463,15,.7),(472,9,.88),(451,24,.89),(429,22,.81)):
        oak(k,art,d,v,s)


def timber_fort(k,art):
    at,h=site(k,444,12.25)
    # The mat tapers to the path, leaving the full riding surface intact.
    for z,r,b,c in ((-.005,14.62,7.83,STONE),(.026,14.25,7.61,lin(0x307DAB)),(.04,12.23,6.75,lin(0x2DAFB8))):
        disk(art,at,0,0,z,r,b,c,44)
    for i in range(15):
        a=i*math.tau/15
        disk(art,at,13*math.cos(a),6.91*math.sin(a),.053,.28,.25,CREAM,7)
    # Three different deck levels and open front bays.
    def tower(x,y,deck,tip,cap):
        eaves=deck+2.55
        for u in (-1.25,1.25):
            for v in (-1.25,1.25):
                art.box(at(x+u,y+v,-.24),(.22,.22,eaves+.5),h,CEDAR)
                art.box(at(x+u,y+v,deck+.03),(.27,.27,.18),h,cap)
        art.box(at(x,y,deck-.2),(2.93,2.93,.26),h,BARK)
        art.box(at(x,y,eaves-.21),(3.15,3.15,.25),h,CEDAR)
        for i in range(4):
            a=i*math.pi/2
            def p(u,v,z):
                return at(x+u*math.cos(a)-v*math.sin(a),y+v*math.cos(a)+u*math.sin(a),z)
            for j in range(11):
                v=(j-5)*.23
                if abs(v)<.60 and (i in (0,2) or (x==4.6 and i==1) or (x==6.7 and i==3)):continue
                top=1.04+.19*(j%2==0)
                art.box(p(1.29,v,deck),(.16,.211,top),h+a,HONEY if j%3 else CEDAR)
            # The openings sit under a timber arch and a row of bolts.
            rail(art,[p(1.26,1.18*math.cos(j*math.pi/12),eaves-.99+.78*math.sin(j*math.pi/12)) for j in range(13)],.184,CEDAR)
            for j in range(4):
                z=eaves+j*(tip-eaves)/4
                b=1.7-j*.41
                art.face((p(b,b,z),p(b,-b,z),p(b-.47,.47-b,z+(tip-eaves)/4),p(b-.47,b-.47,z+(tip-eaves)/4)),(cap,cap,cap,cap))
                beam(art,p(b,b,z),p(b,-b,z),.078,.08,CREAM if j==0 else cap)
        art.tube(at(x,y,tip-.26),.078,.037,1.15,INK,INK,7,OCHRE)
        art.face((at(x,y,tip+.87),at(x+.8,y-.6,tip+.75),at(x,y,tip+.38)),(LEMON,SCARLET,OCHRE))

    tower(-1.55,1.15,2.1,6.48,SCARLET)
    tower(6.7,1.15,2.1,5.75,COBALT)
    tower(4.6,-3.31,1.58,5.39,TURQUOISE)
    # The rope bridge sags between matching deck edges.
    def planks(i,v,up=0):
        t=i/17
        return at(-.18+5.47*t,1.15+v,2.08-.42*math.sin(math.pi*t)+up)
    for i in range(17):
        art.box(planks(i+.5,0,-.058),(.286,1.36,.11),h,CEDAR if i%2 else HONEY)
        for s in (-.72,.72):
            beam(art,planks(i,s,1.12),planks(i+1,s,1.12),.093,.093,COBALT)
            for j in (0,1):beam(art,planks(i,s,1.08*j),planks(i+1,s,1.08*(1-j)),.037,.037,SCARLET)
    # Two channels end on the rubber landing, each with raised rounded sides.
    for lane,c in ((-1,LEMON),(1,SCARLET)):
        def chute(i,v,z=0):
            t=i/21
            return at(-2.86-5.65*t,1.15+.56*lane+v+1.32*smooth(.12,1,t),2.17-1.88*smooth(.03,.93,t)+z)
        for i in range(21):
            for a,b,z0,z1 in ((-.51,-.38,.29,0),(-.38,.38,0,0),(.38,.51,0,.29)):
                art.face((chute(i,a,z0),chute(i+1,a,z0),chute(i+1,b,z1),chute(i,b,z1)),(c,c,c,c))
            for v in (-.51,.51):beam(art,chute(i,v,.29),chute(i+1,v,.29),.085,.085,c)
        for i in (6,14,21):
            x,y,z=chute(i,0)
            art.tube((x,y,at(0,0)[2]),.077,.077,z-at(0,0)[2],INK,COBALT,7)
    for i in range(12):
        art.box(at(-2.95+i*.31,-1.99,.079+i*.114),(.35,1.57,.161),h,HONEY)
    for s in (-2.82,-1.16):
        for i in range(0,12,2):
            art.tube(at(-2.95+i*.31,s,.18+i*.114),.061,.061,.93,COBALT,COBALT,7)
        beam(art,at(-3.14,s,1.03),at(.9,s,2.49),.09,.09,COBALT)
    art.box(at(2.06,-2.47,1.40),(2.64,2.48,.24),h,CEDAR)
    for v in (-1.4,-3.48):
        for u in (1.09,2.94):
            art.box(at(u,v,-.13),(.158,.158,1.76),h,CEDAR)
        beam(art,at(1.08,v,2.57),at(3.2,v,2.57),.101,.101,COBALT)
        for i in range(8):
            art.tube(at(1.05+.27*i,v,1.61),.039,.039,.96,CEDAR,CEDAR,6)
    for i in range(6):
        art.box(at(5.73,-1.87+.285*i,1.41+.107*i),(1.24,.30,.213),h,CEDAR)
    for x in (5,6.46):
        beam(art,at(x,-1.92,2.59),at(x,-.10,3.13),.071,.071,COBALT)
    # Ramp, rails and short landing on the far side of the fort.
    for i in range(20):
        t=i/20
        art.box(at(8.2+i*.32,1.15,1.94*(1-t)),(.34,1.4,.17),h,HONEY)
        if i%3==0:
            for y in (.42,1.88):
                art.tube(at(8.2+i*.32,y,-.22),.045,.045,1.94*(1-t)+1.3,CEDAR,CEDAR,7)
    for y in (.42,1.88):
        beam(art,at(8.2,y,3.26),at(14.42,y,1.13),.077,.077,COBALT)
    # Low balancing steps and a counting panel at a child's height.
    for i,c in enumerate((COBALT,SCARLET,OCHRE,TURQUOISE,COBALT)):
        art.tube(at(-1.9+i*1.11,-4.9-.23*math.sin(i),0),.14,.32,.24+.16*(i%2),INK,c,11,c)
    for u in (2.95,5.94):
        art.tube(at(u,-4.92,-.19),.062,.061,1.63,INK,COBALT,7,OCHRE)
    for i in range(3):
        beam(art,at(2.98,-4.91,.49+.34*i),at(5.94,-4.91,.49+.34*i),.03,.03,INK)
        for j in range(8):
            x=3.2+.26*j+(.6 if j>=4-i else 0)
            oval(art,at,x,-4.91,.49+.34*i,.116,.144,.148,BARK,(LEMON,TURQUOISE,SCARLET)[i],7)
    # Two suspension points share the same axis as the ride-clock pivot.
    at,h=site(k,437,7.25)
    disk(art,at,0,0,.061,3.2,2.6,lin(0x3C7190),26)
    for x in (-1.77,1.77):
        for y in (-1.47,1.47):
            beam(art,at(x,y,-.12),at(x,0,3.37),.154,.154,SCARLET)
            art.tube(at(x,y,0),.22,.167,.34,INK,COBALT,8,COBALT)
    beam(art,at(-2.02,0,3.36),at(2.02,0,3.36),.18,.18,LEMON)
    for x in (-.67,.67):
        oval(art,at,x,0,3.3,.13,.18,.16,INK,COBALT)
    at,h=site(k,433,11.56)
    disk(art,at,0,0,.07,2.13,2.22,lin(0x167882),25)
    disk(art,at,0,0,.08,1.71,1.71,INK,29)


def shade(k,art,at,x,y,r,ratio=1):
    def pt(i,scale):
        a=i*math.tau/20
        f=scale*(1+.064*math.sin(a*5)+.1*math.sin(a*3))
        p,q,_=at(x+r*f*math.cos(a),y+r*f*ratio*math.sin(a))
        return p,q,k.height_at(p,q)+.029
    dark,leaf,sun=map(lin,(0x36542B,0x577B36,0x759F44))
    for j in range(20):
        art.face((pt(j,0),pt(j,.72),pt(j+1,.72)),(dark,leaf,leaf))
        art.face((pt(j,.72),pt(j+1,.72),pt(j+1,1),pt(j,1)),(leaf,leaf,sun,sun))


def crown(at,tree,d,s):
    # Leaf edges use small overlapping slices of the course tree atlas.
    u,v0=((d//4)%3)/3,.5 if d%2 else 0
    for i in range(6):
        a=.741+i*math.pi/3
        x,y=3.83*s*math.cos(a),3.83*s*math.sin(a)
        w=3.08*s
        h=(6.99+.78*math.sin(a*3))*s
        def p(f,t):return at(x+f*math.sin(a)*w,y-f*math.cos(a)*w,h+t*s)
        picture(tree,(p(-1,-1.62),p(1,-1.62),p(1,1.97),p(-1,1.97)),
                ((u+.001,v0+.245),(u+.332,v0+.245),(u+.332,v0+.496),(u+.001,v0+.496)))



def reader(k,art,d,v):
    # Both feet meet the grass below the seat, the book rests across the lap.
    place,h=site(k,d,v)
    def at(x,y,z):return place(x,y,z) if v>0 else place(-x,-y,z)
    skin,shirt,hair,navy=map(lin,(0xBD7B56,0xCA5042,0x5E3623,0x27384D))
    oval(art,at,0,0,.89,.233,.163,.386,lin(0x962E24),shirt)
    oval(art,at,0,-.04,1.352,.132,.143,.17,skin,lin(0xF3B47F))
    oval(art,at,0,.006,1.445,.156,.152,.147,BARK,hair)
    oval(art,at,-.02,.171,1.445,.089,.076,.078,hair,BARK)
    for s in (-1,1):
        u=.107*s
        rail(art,[at(u,.06,.62),at(u,-.353,.57),at(u,-.426,.074)],.153,navy)
        oval(art,at,u,-.467,.031,.093,.15,.082,INK,lin(0x425A76))
        rail(art,[at(.184*s,0,1.095),at(.265*s,-.12,.887),at(.19*s,-.39,.905)],.096,skin)
        oval(art,at,.194*s,-.017,1.067,.103,.103,.142,lin(0xAF352C),shirt)
        oval(art,at,.18*s,-.39,.905,.047,.052,.047,skin,skin)
        art.box(at(.08*s,-.395,.887),(.164,.039,.238),h+.43*s,TURQUOISE)
        art.box(at(.08*s,-.38,.916),(.155,.023,.214),h+.43*s,CREAM)


def squirrel(k,art):
    at,h=site(k,81,6.7)
    coat=lin(0xFAEAD7)
    buff=lin(0xC2AD9E)
    for i in range(7):
        a=i*.51
        oval(art,at,.22+.102*math.sin(a),.037,.666-.124*math.cos(a),.086,.064,.074,buff,coat,7)
    oval(art,at,.08,.0,.665,.082,.079,.143,buff,coat)
    oval(art,at,.042,-.035,.804,.076,.069,.066,buff,coat)
    oval(art,at,.026,-.11,.683,.037,.04,.054,BRONZE,BARK)
    oval(art,at,.023,-.112,.80,.015,.015,.013,INK,INK)
    for s in (-1,1):
        oval(art,at,.08+.038*s,-.012,.872,.023,.019,.047,buff,coat)
        oval(art,at,.045+s*.035,-.092,.826,.009,.009,.009,INK,INK)
        oval(art,at,.024+.051*s,-.092,.685,.028,.036,.019,buff,coat)
        oval(art,at,.04+.054*s,-.031,.559,.043,.091,.031,buff,coat)

def opening_details(k,art,people,quad):
    for d,v in ((77,-6.82),(81,6.74),(103,-6.05),(111,5.87),(428,9.84),(461,6.42)):
        seat(k,art,d,v)
    for d,v in ((83,-7.46),(83,7.39),(107,6.7),(109,-7),(428,11.73),(459,6.7)):
        globe(k,art,d,v)
    # Large visitors near the rider use solid geometry from every angle.
    reader(k,art,428,9.84)
    squirrel(k,art)
    for d,v,j,w,high in ((450,6.42,6,1.58,1.52),(106,-7.6,0,1.86,1.5)):
        at,h=site(k,d,v)
        quad(at,people,0,-.33 if v>0 else .24,0,w,high,1.72,j,4,2)
    for side in (-1,1):
        cycle_mark(art,k,83,2.08*side,-side)
        at,h=site(k,91,side*7.24)
        for i in range(14):
            x=i*.47-3.4
            c=lin(0x3F703C)
            oval(art,at,x,.15,-.015,.47,.45,.72,c,lin(0xA0B036 if i%3 else 0x80A937),7)
        border(art,at,-3,-side*.27,.11,35)

def seat(k,art,d,v):
    at,h=site(k,d,v)
    side=1 if v>0 else -1
    for i in range(4):
        art.box(at(0,(i-1.5)*.146,.452),(2.27,.126,.074),h,lin(0x328165))
    for i in range(3):
        art.box(at(0,(.33+.019*i)*side,.629+i*.131),(2.27,.068,.104),h,lin(0x35775A))
    for x in (-.93,.93):
        for y in (-.217,.217):
            beam(art,at(x,y*1.3,-.08),at(x,y*.8,.467),.073,.066,INK)
        beam(art,at(x,.23*side,.38),at(x,.405*side,1.07),.063,.058,INK)
        rail(art,[at(x,side*(-.245+.525*i/9),.51+.21*math.sin(math.pi*i/10)) for i in range(10)],.056,INK)


def globe(k,art,d,v):
    at,h=site(k,d,v)
    for z,r,b,t,c in ((-.07,.246,.187,.5,INK),(.39,.20,.11,.25,INK),(.60,.112,.061,3.31,INK),(3.88,.127,.24,.153,BRONZE),(4.73,.241,.05,.21,INK)):
        art.tube(at(0,0,z),r,b,t,c,c,9,c)
    oval(art,at,0,0,4.388,.31,.31,.468,lin(0xE3B86A),CREAM,12)
    for i in range(5):
        a=i*math.tau/5
        rail(art,[at(.21*math.cos(a),.21*math.sin(a),4.0),at(.331*math.cos(a),.331*math.sin(a),4.39),at(.215*math.cos(a),.215*math.sin(a),4.73)],.027,INK)


def cycle_mark(art,k,d,v,side):
    at,_=site(k,d,v)
    def stroke(points,r=.065):
        path=[at(x*side,y*side,.075+height(d+x*side)-height(d)) for x,y in points]
        for p,q in zip(path,path[1:]):
            beam(art,p,q,r,.005,CREAM)
    for x in (-.59,.59):
        stroke([(x+.37*math.cos(i*math.tau/16),-.12+.37*math.sin(i*math.tau/16)) for i in range(17)])
    stroke([(-.59,-.12),(-.24,.34),(-.04,-.1),(.42,.336),(.59,-.12)])
    stroke([(-.59,-.12),(-.04,-.1)])
    stroke([(-.19,.29),(.42,.29),(.35,.482),(.51,.49)])
    stroke([(-.39,.38),(-.12,.38)])
    stroke([(1.19,-.575),(1.54,0),(1.19,.575)],.11)


def ellipse_strip(art,at,z,a,b,w,c,n=60):
    def p(i,s):
        t=i*math.tau/n
        return at((a+w*s)*math.cos(t),(b+w*s)*math.sin(t),z)
    for i in range(n):
        art.face((p(i,0),p(i,1),p(i+1,1),p(i+1,0)),(c,)*4)


def shade_sails(art,at,d):
    # A scalloped edge rises from the low corner to a pair of high masts.
    dark,light=lin(0x068976),lin(0x8BC747)
    def post(x,y,z):
        art.tube(at(x,y,-.34),.116,.076,z+.35,INK,INK,10,INK)
        oval(art,at,x,y,z,.135,.135,.14,OCHRE,LEMON)
    a,b,c,e=(-9,d,4.93),(1,d+1.2,3.5),(-4,d+6.2,6.23),(8,d+4.6,5.43)
    for point in (a,b,c,e):post(*point)
    for corners,col in (((a,b,c),dark),((b,e,c),light)):
        mid=at(*(sum(p[i] for p in corners)/3-(.39 if i==2 else 0) for i in range(3)))
        for i,left in enumerate(corners):
            right=corners[(i+1)%3];opposite=corners[(i+2)%3]
            def pt(t):
                s=t*(1-t)
                return at(*((1-t)*l+t*r+s*((opposite[i]-.5*(l+r))*.26 if i<2 else -1.4) for i,(l,r) in enumerate(zip(left,right))))
            edge=[pt(i/6) for i in range(7)]
            rail(art,edge,.056,CREAM)
            for p,q in zip(edge,edge[1:]):
                art.face((p,q,mid),(col,col,tuple(.77*u for u in col)))
                art.face((p,mid,q),(col,)*3)



def splash(k,art):
    at,h=site(k,901,12)
    # Deck and wet play zones follow the same outline. A deep edge closes the
    # step where the grass descends under the far end.
    sea,aqua,foam=map(lin,(0x0A83B3,0x18BBDB,0xC5F8FB))
    disk(art,at,0,0,.11,11.1,7.12,lin(0xDDD0AB),60)
    for i in range(60):
        def p(j,z):return at(11.1*math.cos(j*math.tau/60),7.12*math.sin(j*math.tau/60),z)
        art.face((p(i,-.42),p(i+1,-.42),p(i+1,.11),p(i,.11)),(STONE,)*4)
    disk(art,at,0,0,.115,9.76,6.14,sea,60)
    disk(art,at,0,0,.121,8.89,5.53,aqua,60)
    ellipse_strip(art,at,.126,8.05,4.93,.128,foam)
    ellipse_strip(art,at,.128,5.27,2.97,.18,sea)
    for x,y in ((-5,.5),(4,-2.45),(-1,3.1)):
        for i,col in enumerate((sea,foam,aqua)):
            disk(art,at,x,y,.13+.005*i,1.56-i*.32,1.29-i*.29,col,32)
    for j in range(8):
        x=(j%4-1.5)*1.65-.95
        y=(j//4-.5)*2.14-1.18
        disk(art,at,x,y,.153,.41,.41,LEMON)
        disk(art,at,x,y,.161,.183,.183,INK)
    for x in (-4.14,-2.49,-.84):
        points=[at(x,-2.6+1.37*math.cos(i*math.pi/24),.14+2.52*math.sin(i*math.pi/24)) for i in range(25)]
        rail(art,points,.174,COBALT)
        for y in (-3.97,-1.23):
            art.tube(at(x,y,.115),.259,.194,.24,SCARLET,SCARLET,12,LEMON)
    # Coral rain mushroom.
    x,y=6.17,-2.53
    for z,a,b,l,col,cap in ((.14,.251,.19,2.73,COBALT,COBALT),(2.84,1.79,1.79,.13,LEMON,LEMON),(2.97,1.79,1.44,.32,SCARLET,SCARLET),(3.29,1.44,.99,.18,SCARLET,SCARLET),(3.47,.99,.03,.12,SCARLET,SCARLET)):
        art.tube(at(x,y,z),a,b,l,col,col,24,cap)
    for i in range(9):
        a=i*math.tau/9
        oval(art,at,x+1.23*math.cos(a),y+1.23*math.sin(a),3.37,.19,.2,.108,CREAM,CREAM)
    # Yellow tipping bucket pivots about the beam.
    for y in (2.21,4.1):
        art.tube(at(-2,y,.14),.145,.129,2.9,SCARLET,SCARLET,12,LEMON)
        oval(art,at,-2,y,3.07,.211,.21,.22,OCHRE,LEMON)
    rail(art,[at(-2,2.21,2.85),at(-2,4.1,2.85)],.125,COBALT)
    art.tube(at(2.93,2.25,.14),.22,.13,3.34,COBALT,COBALT,12,LEMON)
    rail(art,[at(2.93,2.25,3.44),at(2.55,1.98,3.44)],.16,COBALT)
    shade_sails(art,at,6.31)
    for d in (895,899,904):seat(k,art,d,21.92)
    reader(k,art,899,21.92)
    for d,v,s in ((881,11,1.1),(888,26,1.27),(905,27,1.12),(920,8,1.16),(932,15,.83)):
        oak(k,art,d,v,s)
    for d,v in ((889,8.62),(913,6.4),(917,6.25)):globe(k,art,d,v)
    for x in (-8.76,5.75):border(art,at,x,-5.89,.068,16)


def ice_cream(k,art,d,v):
    at,h=site(k,d,v)
    steel,tyre,mint=map(lin,(0xA0BBB0,0x192325,0x11BE9D))
    art.box(at(.58,0,.346),(1.45,1.05,.76),h,mint)
    art.box(at(.58,0,1.109),(1.54,1.096,.096),h,CREAM)
    for x in (.29,.87):
        art.box(at(x,0,1.205),(.53,.771,.052),h,steel)
        beam(art,at(x-.12,0,1.282),at(x+.12,0,1.282),.064,.05,INK)
    for x,y in ((-1.19,0),(.72,.627),(.72,-.627)):
        wheel=[at(x+.342*math.cos(i*math.pi/10),y,.335+.342*math.sin(i*math.pi/10)) for i in range(21)]
        rail(art,wheel,.066,tyre)
        for end in wheel[:-1:2]:beam(art,at(x,y,.335),end,.013,.013,steel)
        oval(art,at,x,y,.335,.069,.103,.069,SCARLET,OCHRE)
    rail(art,[at(-1.19,0,.335),at(-.825,0,.731),at(-.58,0,.265),at(-.096,0,.474)],.076,mint)
    rail(art,[at(-1.19,0,.335),at(-.58,0,.265),at(-.825,0,.98)],.071,INK)
    rail(art,[at(-.12,0,.493),at(-.28,0,1.16),at(-.28,.41,1.16)],.065,INK)
    beam(art,at(-.28,-.41,1.16),at(-.28,0,1.16),.06,.05,INK)
    oval(art,at,-.91,0,1.012,.182,.112,.081,INK,BARK)
    rail(art,[at(.72,-.652,.335),at(.72,.652,.335)],.082,INK)
    for side in (-1,1):
        art.tube(at(.113,.565*side,.61),.012,.144,.243,OCHRE,HONEY,9,HONEY)
        oval(art,at,.113,.565*side,.897,.148,.154,.156,lin(0xDF436C),lin(0xFFA0B2))
    art.tube(at(.499,-.448,.973),.055,.043,2.42,INK,BRONZE,10,BRONZE)
    def roof(i,r,z):
        a=i*math.tau/16
        return at(.499+math.cos(a)*r,-.448+math.sin(a)*r,z)
    for i in range(16):
        c=SCARLET if i%2 else CREAM
        p,q=roof(i,1.79,2.38),roof(i+1,1.79,2.38)
        a,b=roof(i,.762,3.074),roof(i+1,.762,3.074)
        cap=roof(0,0,3.37)
        art.face((cap,a,b),(c,)*3)
        art.face((a,p,q,b),(c,)*4)
        r,t,u=roof(i+1,1.79,2.147),roof(i+.5,1.79,2.081),roof(i,1.79,2.147)
        art.face((p,u,r,q),(c,)*4)
        art.face((u,t,r),(c,)*3)
        rail(art,[cap,a,p],.034,CREAM)
    oval(art,at,.499,-.448,3.374,.127,.127,.115,OCHRE,LEMON)


def promenade(k,art):
    at,h=site(k,1329,-10.56)
    # Same two 12.6 m straights and circular turns as the moving wheels.
    def edge(r,z):
        return [at(side*(6.3+r*math.cos(i*math.pi/26)),side*r*math.sin(i*math.pi/26),z)
                for side in (1,-1) for i in range(-13,14)]
    def band(a,b,col):
        for p,q,r,s in zip(a,a[1:]+a[:1],b[1:]+b[:1],b):
            art.face((p,q,r,s),(col,)*4)
    band(edge(5.45,-.19),edge(5.45,.034),STONE)
    for a,b,z,col in ((1.4,5.45,.034,lin(0xE0CFAB)),(1.65,5.3,.044,lin(0xB68D62)),(3.38,3.433,.05,CREAM)):
        band(edge(b,z),edge(a,z),col)
    for i in range(-6,7):
        x=.89*i
        oval(art,at,x,0,.038,.71,.52,.396,lin(0x45632D),lin(0x819A33 if i%2 else 0x78A237))
    for side in (-1,1):
        for x in (-5.75,2.84):border(art,at,x,.66*side,.11,17)
    # Keep the parked tricycle and benches beyond both tracks.
    ice_cream(k,art,1333,-16.9)
    for d in (1314,1320,1324,1328,1338,1341):
        seat(k,art,d,-17.7)
    for d in (1323,1329,1336,1344,1351):
        globe(k,art,d,-16.8)
    reader(k,art,1320,-17.7)
    for d,v,s in ((1312,-7,1.03),(1318,-22,1.27),(1328,-24,1.39),(1336,-22,1.06),(1342,-24,.93),(1346,-9,1.24),(1352,-6,.97)):
        oak(k,art,d,v,s)
    for d in (1312,1345):
        at,h=site(k,d,-11)
        for x in (-.85,.85):
            for z,r,a,l,c in ((0,.215,.162,1,INK),(.95,.165,.37,.17,INK),(1.12,.37,.38,.066,BRONZE)):
                art.tube(at(x,0,z),r,a,l,c,c,12,c)
            rail(art,[at(x,.21,1.16),at(x,.18,1.35),at(x,.05,1.36)],.071,BRONZE)
            disk(art,at,x,0,1.19,.31,.31,lin(0xABD4CE))
    for d in (896,1323):
        for side in (-1,1):cycle_mark(art,k,d,2.08*side,-side)
    for n in range(7):
        at,h=site(k,1316+17*n,-66-(n%3)*6)
        wall=lin((0xBE8265,0xD4BD99,0xAB6959)[n%3])
        high=14+3*(n%4)
        art.box(at(0,0,-4),(14.35,10,high+4),h,wall)
        art.box(at(0,0,high-.274),(15,10.5,.34),h,STONE)
        art.box(at(0,.73,high),(5.1,4.2,1.48),h,STONE)
        for z in range(3,high-1,3):
            for x in range(-6,7,2):
                art.box(at(x,5,z),(1.22,.21,1.68),h,lin(0x536674 if (x+z)%5 else 0xA0BCC0))
                art.box(at(x,5.24,z),(1.39,.39,.12),h,CREAM)


def scenery(k):
    art=Painted(k);trees=pictured(k,'PlaygroundTrees');people=pictured(k,'ParkFamilies')
    red,yellow,blue,green,metal,wood=[lin(c) for c in (0xC64F3D,0xE3B84F,0x417A9B,0x567E5F,0x6B7777,0x9D7451)]
    def slab(at,x,y,z,along,across,h,angle,color):art.box(at(x,y,z),(along,across,h),angle,color)
    def tube(at,x,y,z,r,high,c):art.tube(at(x,y,z),r,r,high,c,c,10,c)
    def quad(at,mesh,x,y,z,w,h,angle,j,cols,rows):
        dx=math.cos(angle)*w*.5;dy=math.sin(angle)*w*.5;u=j%cols/cols;v=1-(1+j//cols)/rows
        picture(mesh,(at(x-dx,y-dy,z),at(x+dx,y+dy,z),at(x+dx,y+dy,z+h),at(x-dx,y-dy,z+h)),((u+.001,v+.001),(u+1/cols-.001,v+.001),(u+1/cols-.001,v+1/rows-.001),(u+.001,v+1/rows-.001)))
    def bench(d,v):
        at,h=site(k,d,v);side=1 if v>0 else -1
        for x in (-.86,.86):
            for y in (-.24,.24):slab(at,x,y,0,.09,.09,.47,h,metal)
            beam(art,at(x,.25*side,.38),at(x,.34*side,.99),.07,.08,metal)
        for i in range(4):slab(at,0,(i-1.5)*.14,.44,2.13,.12,.09,h,wood)
        for z in (.69,.86):slab(at,0,.32*side,z,2.13,.09,.14,h,wood)
    for d in range(17,LAP,69):
        if 70<=d<=126 or 412<=d<=464 or 870<=d<=930 or 1290<=d<=1360:continue
        side=1 if (d//69)%3 else -1;v=5.85*side;bench(d,v)
        at,h=site(k,d+3,v);tube(at,0,0,0,.115,4.48,metal)
        for x in (-.68,.68):
            beam(art,at(0,0,4.08),at(x,0,4.64),.075,.075,metal)
            art.tube(at(x,0,4.40),.28,.21,.26,lin(0xF4E4B7),lin(0xE7D8AD),8,metal)
            art.tube(at(x,0,4.65),.32,.055,.17,metal,metal,8,metal)
    for d in range(2,LAP,7):
        for row in range(2):
            side=k.rng.choice((-1,1));v=side*k.rng.uniform(9 if row==0 else 44,39 if row==0 else 95)
            if 69<d<134 and abs(v)<22:continue
            if side>0 and any(a<d<b for a,b in ((405,515),(860,975),(1790,2050),(2255,2370))):continue
            if side<0 and 1290<d<1390:continue
            at,_=site(k,d,v);x,y,z=at(0,0);floor=k.height_at(x,y)-z
            high=k.rng.uniform(8,17);j=k.rng.randrange(6);angle=k.rng.uniform(.9,1.8)
            quad(at,trees,0,0,floor,high*.97,high,angle,j,3,2)
            quad(at,trees,0,0,floor,high*.91,high,angle+math.pi*.50,j,3,2)
    # The open sightlines have a second treeline across the lawns behind the landmarks.
    for station,side in ((80,1),(430,1),(890,1),(1320,-1),(1850,1),(2300,1)):
        for n in range(20):
            d=station-30+5*n;v=side*(74+6*math.sin(n*2.1)) if station==1850 else side*(31+3*math.sin(n*2.1))
            at,_=site(k,d,v);x,y,z=at(0,0);floor=k.height_at(x,y)-z
            high=10.4+(n%5)*1.7
            for angle in (.30,1.87):quad(at,trees,0,0,floor,high*.95,high,angle,n%6,3,2)
    gateway(k,art)
    timber_fort(k,art)
    opening_details(k,art,people,quad)
    for station,v in ((1859,8),(2297,8),(2321,8)):bench(station,v)
    splash(k,art)
    promenade(k,art)
    # A low stone pond edge with concentric ripples around the fountain nozzle.
    at,h=site(k,1880,48)
    for j in range(72):
        def pt(n,scale,z):
            a=n*math.tau/72;return at(66*scale*math.cos(a),35*scale*math.sin(a),z)
        art.face((at(0,0,.04),pt(j,1,.04),pt(j+1,1,.04)),(lin(0x719DA1),lin(0x81AAA4),lin(0x739B99)))
        art.face((pt(j,1,.04),pt(j+1,1,.04),pt(j+1,1.035,.29),pt(j,1.035,.29)),(lin(0xB4AE95),)*4)
    art.tube(at(0,0,.04),2,1.8,.44,metal,metal,26,metal)
    art.tube(at(-10,-15,.45),1.35,.57,1.39,metal,wood,24,wood)
    art.tube(at(-10,-15,1.84),.58,2.30,.58,metal,lin(0xA8AB93),32,lin(0xA9BCC2))
    for j in range(90):
        a=j*2.39996;r=1.08+.035*(j%6);x=66*r*math.cos(a);y=35*r*math.sin(a)
        for dx in (-.19,.18):
            beam(art,at(x,y,.04),at(x+dx,y+.23,.83+.15*(j%4)),.045,.07,green)
    for j in range(7):
        at,h=site(k,2288+j*9,10+5*(j%3))
        slab(at,0,0,.03,3.4,2.25,.055,h,(red,blue,yellow)[j%3])
        quad(at,people,0,0,.12,2.65,1.21,1.56+j*.2,4,4,2)
    for d,v,j in ((1864,8,7),):
        at,h=site(k,d,v);quad(at,people,0,0,.01,1.8,1.67,1.22,j,4,2)
    at,h=site(k,2341,28)
    for x in (-4.4,4.4):
        for y in (-3.1,3.1):tube(at,x,y,0,.15,3.1,wood)
    art.roof(at(0,0,3.10),10.4,7.6,2.2,h,green)
    for j in range(36):
        d=1390+j*35;at,h=site(k,d,-130-(j%4)*28);w=11+j%4;high=14+5*(j%6)
        slab(at,0,0,-4,w,12,high,h,lin((0xB79E84,0x9DA8A8,0xC1B39B)[j%3]))
        for x in range(-4,5,3):
            for z in range(2,high-5,3):slab(at,x,6,z,1.4,.15,1.45,h,lin(0x718991))
    return {'efforts':0}


THEME={'lay':route,'land_builder':land,'road_builder':road,'terrain':{'sea':False},'road_half_width':4.23,'land':{'mid':0x87994D},'sky':[0xFBEBD3,0xB2DBEA,0x78BFE5,0x419CD6,0x2D78C7],'haze':0xD2E8E5,'light':[0xFFF3C6,2.67],'fill':[0xC6DDE5,0x7D8655],'sun_radius':7,'sun_altitude':.89,'sun_azimuth':-.86}
