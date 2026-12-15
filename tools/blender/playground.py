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


def bandstand(k,art):
    at,h=site(k,1887,13.46)
    roof,green,gold=map(lin,(0x156B67,0x41A282,0xDC9E3D))
    def pt(i,r,z):
        a=i*math.pi/4
        return at(math.cos(a)*r,math.sin(a)*r,z)
    for z,a,b,high,c in ((-.3,4.94,4.83,.54,STONE),(.24,4.68,4.68,.34,lin(0xCDA682)),(.58,4.74,4.74,.12,CREAM),
                         (4.73,5.19,5.19,.24,CREAM),(4.97,5.27,1.38,1.32,roof),(6.29,1.39,1.36,.53,INK),
                         (6.82,1.69,.09,1.41,green),(8.21,.081,.057,.61,gold)):
        art.tube(at(0,0,z),a,b,high,c,c,8,c)
    oval(art,at,0,0,8.85,.154,.154,.178,OCHRE,LEMON)
    for i in range(8):
        for z,a,b,high,c in ((.68,.213,.213,.33,INK),(1,.155,.139,3.37,CREAM),(4.36,.19,.237,.37,CREAM)):
            art.tube(pt(i,4.39,z),a,b,high,c,c,8,c)
        if i!=5:
            for z in (.759,1.69):rail(art,[pt(i,4.39,z),pt(i+1,4.39,z)],.101,INK)
            for j in range(1,11):
                a,b=pt(i,4.39,.759),pt(i+1,4.39,.759)
                base=tuple(x+(y-x)*j/11 for x,y in zip(a,b))
                art.tube(base,.029,.029,.95,INK,INK,6,INK)
        for j in (-1,1):
            beam(art,pt(i,4.39,3.63),pt(i+.35*j,4.07,4.79),.118,.102,CREAM)
        rail(art,[pt(i,5.27,4.973),pt(i,1.38,6.302),pt(i,1.38,6.804)],.082,green)
        art.tube(pt(i,1.41,6.29),.066,.066,.488,CREAM,CREAM,7,CREAM)
        oval(art,at,math.cos(i*math.pi/4)*4.99,math.sin(i*math.pi/4)*4.99,4.51,.168,.168,.263,BRONZE,LEMON)
    for j in range(4):
        art.box(pt(5.5,4.35+j*.32,0),(2.61,.37,.71-.17*j),h+5.5*math.pi/4+math.pi/2,STONE if j%2 else CREAM)


def willow(k,art,d,v,s):
    at,_=site(k,d,v)
    low=lin(0x597837);mid=lin(0x8BAA44);high=lin(0xBED65A)
    def p(i,r,z):
        a=math.tau*i/12
        return at(r*math.cos(a)*s,r*math.sin(a)*s,z*s)
    shade(k,art,at,0,.02,4.97*s,.74)
    art.tube(at(0,0,-.14),.71*s,.528*s,3.56*s,BARK,BRONZE,10,BARK)
    for i in range(12):
        top=6.3+1.23*math.sin(i*2.6)
        r=3.56+math.sin(i*4)
        rail(art,[p(i,0,2),p(i,2.53,top-.84),p(i,r,top-1.34)],.32*s,BARK)
        x,y,z=p(i,2.84,top)
        oval(art,lambda a,b,c:(x+a*s,y+b*s,z+c*s),0,0,0,2.71,2.42,1.85,low,mid if i%2 else high)
        for j in range(7):
            n=i+j/7
            a=.88+.46*math.cos(j*2.19)
            length=top-(.42+.96*(1+math.sin(n*4.73)))
            left,right=p(n-.138,2.8,top+1.01),p(n+.142,2.8,top+1.01)
            for f,w in ((.16,.153),(.44,.087),(.72,.053),(.93,.037),(1,.004)):
                radius=3.08+1.58*math.sin(f*2.22)+.56*a+.148*math.sin(f*10+i)
                z=top-length*f
                front,back=p(n-w+.038*math.sin(i+f*8),radius,z),p(n+w,radius,z-.072)
                leaf=mid if (j+i)%2 else low
                art.face((left,front,back,right),(high,leaf,leaf,mid))
                art.face((left,right,back,front),(mid,mid,low,low))
                if f>.5 and j%2==0:
                    beam(art,p(n,radius,z),p(n+.07,radius+.17,z-.43),.086,.059,mid)
                left,right=front,back
    oval(art,at,0,0,7.39*s,4.1*s,4.29*s,1.83*s,mid,high)


def fountain(art,at):
    chalk,sand,shadow,water=map(lin,(0xF3E5C0,0xD6B889,0x715D45,0xAEE6E9))
    for z,a,b,high,c in ((.111,2.9,2.9,.41,shadow),(.52,2.94,2.97,.17,sand),(.69,2.47,1.86,.18,chalk),
        (.87,1.35,.81,.51,sand),(1.38,.81,2.34,.73,chalk),(2.11,2.34,2.68,.21,shadow),
        (2.32,2.68,2.79,.21,sand),(2.53,2.79,2.82,.117,chalk),(2.647,2.77,2.77,.058,water),
        (2.68,.823,.463,.68,sand),(3.36,.46,.73,.32,shadow),(3.68,.73,1.46,.44,sand),
        (4.12,1.46,1.58,.14,chalk),(4.26,1.53,1.53,.06,water),(4.32,.353,.167,.51,BRONZE)):
        art.tube(at(0,0,z),a,b,high,c,c,40,c)
    for i in range(12):
        for z,r,a,c in ((.995,1.13,.187,BRONZE),(2.18,2.43,.127,BRONZE),(3.41,.52,.11,chalk)):
            oval(art,at,r*math.cos(i*math.pi/6),r*math.sin(i*math.pi/6),z,a,a,a*1.49,c,chalk)
    for r in (3.17,4.05,5.72,6.51):
        ellipse_strip(art,at,.193,r,r,.061,water)
    for i in range(48):
        a=i*math.pi/24
        for r,z in ((3.27,.19),(1.84,2.73),(6,.172)):
            oval(art,at,r*math.cos(a),r*math.sin(a),z,.258,.242,.103+.122*math.cos(i*3)**2,lin(0x6FBBC8),lin(0xDEFFFF),5)


def skyline(k,art,d,v):
    for i in range(7):
        loc,h=site(k,d+22*i,v+11.2*math.sin(i*2))
        floor=loc(0,0,0)
        high=14+(i*7)%17
        shade=lin((0xADAEA7,0xC5B09B,0xBDD1DB,0xA09E9D)[i%4])
        light=lin(0xABAFB1)
        art.box(loc(0,0,-4),(15.1,13.52,high+4),h,shade)
        art.box(loc(.81,-.42,high),(7.72,6.39,1.94),h,light)
        if i==4:
            art.tube(loc(.7,1,high+1.91),.27,.043,6.33,INK,INK,6,INK)
        for j in range(6,high,3):
            art.box(loc(0,0,j-.16),(15.65,14,.41),h,light)
            for x in (-5.52,-2.82,.04,2.76,5.52):
                art.box(loc(x,-6.8,j-1.37),(1.73,.24,1.73),h,lin(0x76909D))
                art.box(loc(-7.53,.92*x,j-1.37),(.21,1.52,1.71),h,lin(0x7893A6))


def pond(k,art):
    at,h=site(k,1863,19.9)
    def pt(i,r,z):
        a=i*math.tau/112
        return at((22+r)*math.cos(a),(13.92+r)*math.sin(a),z)
    motion,deep,shallow=map(lin,(0x7ABDC2,0x256D88,0x46978F))
    for i in range(112):
        a,b=pt(i,0,.164),pt(i+1,0,.164)
        art.face((at(0,0,.164),a,b),(deep,shallow,shallow))
        art.face((a,pt(i,.026,.356),pt(i+1,.026,.356),b),(STONE,)*4)
        art.face((pt(i,.57,-.46),pt(i+1,.57,-.46),pt(i+1,.57,.356),pt(i,.57,.356)),(STONE,)*4)
        tile=lin((0xD3C098,0xBFA57D,0xEFD8AC)[i%3])
        art.face((pt(i,.026,.356),pt(i,.57,.356),pt(i+1,.57,.356),pt(i+1,.026,.356)),(tile,)*4)
        # Pale broken lines on the water pick up reflections from the far edge.
        for j in range(5):
            r=.17+.73*((i*37+j*17)%99)/100
            a=i*1.924+j*2.39
            x,y=21*r*math.cos(a),13.33*r*math.sin(a)
            c=deep if j%2 else motion
            disk(art,at,x,y,.17+.0011*j,.074+.157*r,.031+.017*((i+j)%4),c,5)
    for n in (0,9,24,47,58,69,94,101):
        for i in range(18):
            a=(n+.16*i)*math.tau/112
            r=.15+.86*math.sin(i*2.91)**2
            x=(22-r)*math.cos(a);y=(13.92-r)*math.sin(a)
            col=lin(0x6D9636 if i%2 else 0x97AF46)
            for side in (-1,1):beam(art,at(x,y,.153),at(x+side*.158,y+.143,.63+.24*math.cos(i*2.56)),.056,.092,col)
            if i%3==0:
                beam(art,at(x,y,.17),at(x+.01,y,.91),.041,.041,INK)
                oval(art,at,x,y,.96,.079,.08,.207,lin(0x793F87),lin(0xDC9CCC))
        for i in range(11):
            a=(n+.336*i)*math.tau/112
            r=1.43+.94*math.sin(i*2.77)**2
            x=(22-r)*math.cos(a);y=(13.92-r)*math.sin(a)
            disk(art,at,x,y,.197,.286,.278,lin(0x7EAA44 if i%3 else 0x38784B),9)
            if i%4==0:
                for j in range(5):
                    oval(art,at,x+.09*math.cos(j*1.26),y+.08*math.sin(j*1.26),.264,.076,.065,.12,
                         lin(0xD94980),lin(0xFCB7C4),5)
    skyline(k,art,1890,118)
    fountain(art,at)
    bandstand(k,art)
    # A willow island anchors the tall drooping crown at the near end.
    loc,_=site(k,1846,16.52)
    art.tube(loc(0,0,-.224),2.92,2.51,.717,STONE,lin(0x587744),19,lin(0x7FA03C))
    for i in range(21):
        a=i*math.tau/21
        oval(art,loc,2.53*math.cos(a),2.53*math.sin(a),.311,.45,.352,.247,lin(0x726A57),lin(0xB3B190),6)
    for d,v,scale in ((1846,16.52,1.08),(1864,38,1.07),(1881,33,.878)):
        willow(k,art,d,v,scale)
    for d,v,s in ((1835,10,1.15),(1848,34,1.21),(1892,32,1.17),(1899,14,1.05),(1903,7.8,.86),(1908,28,1.01)):
        oak(k,art,d,v,s)
    for d in (1843,1882,1894):
        seat(k,art,d,6.31)
        globe(k,art,d+1.69,6.16)
    reader(k,art,1882,6.31)
    for side in (-1,1):cycle_mark(art,k,1856,2.08*side,-side)
    for d in (1840,1854,1874,1879,1894):
        loc,_=site(k,d,6.15)
        border(art,loc,-1,0,.077,14)


def rotated(at,x,y,z,yaw):
    cs,sn=math.cos(yaw),math.sin(yaw)
    def local(u,v,w):
        return at(x+u*cs-v*sn,y+u*sn+v*cs,z+w)
    return local


def hamper(art,at,h,x,y,z):
    # Strips of willow wrapped over a low frame. Two curved handles meet
    # above the loaf and fruit, leaving the top of the basket open.
    def pt(u,v,w):return at(x+u,y+v,z+w)
    art.box(pt(0,0,0),(.543,.351,.222),h,lin(0x8A4D28))
    for j in range(4):
        art.box(pt(0,0,.056*j+.022),(.569,.372,.041),h,HONEY)
    for u in (-.218,.218):
        for v in (-.184,.184):art.box(pt(u,v,0),(.04,.023,.225),h,CEDAR)
    for side in (-1,1):
        rail(art,[pt(.257*math.cos(i*math.pi/12),side*.131,.225+.215*math.sin(i*math.pi/12))
                  for i in range(13)],.027,CEDAR)
    beam(art,pt(-.132,0,.216),pt(-.244,.095,.614),.103,.091,HONEY)
    oval(art,pt,-.244,.095,.614,.061,.06,.063,HONEY,CREAM)
    for i,c in enumerate((SCARLET,lin(0x88B731),LEMON)):
        oval(art,pt,.083+.069*i,.058*math.cos(math.pi*i),.251,.073,.076,.067,c,c,6)


def thermos(art,p,x,y,z,c):
    for off,r,hi,col in ((0,.073,.041,INK),(.041,.071,.203,c),(.244,.071,.062,CREAM),(.306,.046,.044,INK)):
        art.tube(p(x,y,z+off),r,r,hi,col,col,8,col)


def seated(art,at,size,shirt,skin,hair,style):
    # Face the centre of the mat. Bent knees leave room to lean over
    # a plate, while the reclining figure props their weight on one arm.
    def p(x,y,z):return at(x*size,y*size,z*size)
    jeans=lin(0x214A65 if style==0 else 0x283047)
    lean=.142 if style==0 else -.127
    oval(art,p,0,0,.126,.229,.174,.152,jeans,jeans)
    oval(art,p,0,lean*.48,.404,.228,.157,.377,shirt,shirt)
    oval(art,p,0,lean,.674,.237,.167,.142,shirt,shirt)
    oval(art,p,0,lean,.802,.086,.082,.136,skin,skin)
    def head(x,y,z):return p(x,lean+y+.036,z+.937)
    oval(art,head,0,0,0,.134,.152,.177,skin,skin,9)
    oval(art,head,0,-.025,.107,.166,.167,.136,hair,hair)
    if style==0:
        oval(art,head,0,-.119,-.022,.141,.098,.196,hair,hair)
        oval(art,head,0,-.216,.081,.082,.09,.09,hair,hair)
    elif style==2:
        oval(art,head,0,0,.121,.186,.198,.139,COBALT,COBALT)
        oval(art,head,0,.15,.087,.185,.149,.032,COBALT,COBALT)
    for side in (-1,1):
        oval(art,head,.14*side,0,-.011,.029,.031,.043,skin,skin,6)
        oval(art,head,.059*side,.139,.002,.014,.014,.022,INK,INK,5)
        hip=p(side*.091,.021,.142)
        if style==0:
            knee=p(side*.371,.319,.136)
            shoe=p(-side*.083,.448+side*.09,.114)
        else:
            knee=p(side*.147,.342,.362 if side<0 else .184)
            shoe=p(side*.25,.642 if side<0 else .789,.095)
        rail(art,[hip,knee,shoe],.153*size,jeans)
        oval(art,lambda x,y,z:(shoe[0]+size*x,shoe[1]+size*y,shoe[2]+size*z),0,0,0,.106,.107,.093,
             STONE,CREAM if style else SCARLET,7)
        shoulder=p(.196*side,lean,.651)
        elbow=p(.26*side,.116+lean,.412)
        if style==1 and side>0:
            elbow=p(.27,-.264,.348)
            hand=p(.381,-.309,.064)
        elif side<0:
            hand=p(-.154,.49,.459 if style else .296)
        else:
            hand=p(.14,.32,.494 if style else .16)
        oval(art,p,.201*side,lean,.623,.101,.123,.152,shirt,shirt)
        beam(art,shoulder,elbow,.117*size,.126*size,shirt)
        beam(art,elbow,hand,.097*size,.094*size,skin)
        oval(art,lambda x,y,z:(hand[0]+size*x,hand[1]+size*y,hand[2]+size*z),0,0,0,.074,.056,.087,skin,skin,6)


def blanket(k,art,d,v,yaw,col,family):
    loc,h=site(k,d,v)
    at=rotated(loc,0,0,-.034,yaw)
    h+=yaw
    pale=tuple(.43*a+.57*b for a,b in zip(col,CREAM))
    art.box(at(0,0,-.029),(3.64,2.68,.027),h,col)
    for i in range(14):
        for j in range(10):
            x,y=i*.26-1.82,j*.268-1.34
            tint=(CREAM,pale,col)[i%2+j%2]
            art.face((at(x,y,0),at(x+.26,y,0),at(x+.26,y+.268,0),at(x,y+.268,0)),(tint,)*4)
    for side in (-1,1):
        for i in range(23):
            y=-1.27+i*.112
            beam(art,at(1.813*side,y,0),at(1.934*side,y+.018,-.033),.037,.018,col if i%2 else CREAM)
    for x,y in ((-.288,.024),(.231,.305),(.4,-.322)):
        art.tube(at(x,y,.012),.146,.152,.028,STONE,CREAM,12,CREAM)
        for i,c in enumerate((SCARLET,LEMON,lin(0x7AB13E))):
            oval(art,at,x+.069*i-.071,y,.069,.039,.047,.039,c,c,5)
    hamper(art,at,h,-.42,-.811,.029)
    thermos(art,at,.114,-.768,.014,TURQUOISE)
    thermos(art,at,.792,.143,.014,OCHRE)
    if family==0:
        seated(art,rotated(at,-1.13,.361,.029,-1.98),1,SCARLET,lin(0xAC6B48),BARK,0)
        seated(art,rotated(at,1.22,.631,.029,2.04),.93,TURQUOISE,lin(0xEDAF77),HONEY,1)
        seated(art,rotated(at,.887,-.769,.029,.583),.716,LEMON,lin(0xB8734D),INK,2)
    elif family==1:
        seated(art,rotated(at,-1.27,.291,.029,-1.78),1,COBALT,lin(0xEC9462),INK,1)
        seated(art,rotated(at,.64,.786,.029,2.376),.924,LEMON,lin(0x8A4F39),BARK,0)
    else:
        seated(art,rotated(at,-.93,.51,.026,-2.045),.967,lin(0xD04C72),lin(0xDEA66F),INK,0)
        seated(art,rotated(at,.998,.667,.026,2.239),.739,LEMON,lin(0xA14B36),INK,2)
    # Cooler and ball beside the blanket.
    art.box(at(1.998,-.676,-.029),(.517,.386,.344),h,TURQUOISE)
    art.box(at(1.998,-.676,.315),(.552,.41,.064),h,CREAM)
    rail(art,[at(x,-.68,z) for x,z in ((1.722,.276),(1.722,.51),(2.267,.51),(2.267,.276))],.023,CREAM)
    for i,c in enumerate((COBALT,LEMON,SCARLET,CREAM)):
        def edge(j,top):
            a=j*math.pi/4
            return at(-1.763+.22*math.cos(a),-1.67+.22*math.sin(a),.177+.081*top)
        for j in (i,i+4):
            a,b,c0,d0=edge(j,-1),edge(j+1,-1),edge(j+1,1),edge(j,1)
            art.face((a,b,c0,d0),(c,)*4)
            art.face((at(-1.763,-1.67,.412),d0,c0),(c,)*3)
            art.face((at(-1.763,-1.67,-.024),b,a),(c,)*3)


def picnic_table(art,at,h):
    # Leave the long end of the planks clear of the two bent steel supports.
    for x in (-.801,.58):
        rail(art,[at(x,y,z) for y,z in ((-.828,.419),(-.504,.045),(-.297,.742),(.297,.742),(.504,.045),(.828,.419))],
             .086,INK)
        rail(art,[at(x,-.826,.41),at(x,.826,.41)],.061,INK)
    for j in range(5):
        art.box(at(0,(j-2)*.166,.724),(2.57,.151,.087),h,lin(0xC4874A if j%2 else 0xBB713D))
    for side in (-1,1):
        for y in (.696,.874):
            art.box(at(-.071,y*side,.412),(2.23,.165,.083),h,CEDAR)
    thermos(art,at,-.77,-.085,.812,COBALT)
    thermos(art,at,-.425,.138,.812,SCARLET)


def shelter(k,art):
    loc,h=site(k,2320,20.1)
    at=rotated(loc,0,0,0,-.648)
    h-=.648
    floor,green,light=map(lin,(0xCCB68D,0x155D4B,0x2D9578))
    art.box(at(0,0,-.22),(10,12.46,.309),h,floor)
    art.box(at(0,0,.09),(9.83,12.28,.017),h,lin(0xA79773))
    # Braced open trusses with stone feet, exposed rafters and a raised
    # ridge vent. The dark undersides keep the seats out of direct sun.
    for i in range(4):
        y=(i-1.5)*3.448
        beam(art,at(-4.05,y,3.316),at(4.05,y,3.316),.21,.292,CEDAR)
        beam(art,at(0,y,3.423),at(0,y,5.38),.208,.217,HONEY)
        for side in (-1,1):
            x=side*4.04
            for z,w,ht,col in ((.106,.598,.685,STONE),(.791,.649,.122,CREAM),(.913,.31,2.373,CEDAR)):
                art.box(at(x,y,z),(w,w,ht),h,col)
            beam(art,at(x,y,2.359),at(.72*x,y,3.384),.211,.17,HONEY)
            beam(art,at(x*1.107,y,3.302),at(0,y,5.44),.213,.189,BARK)
            beam(art,at(.579*x,y,4.084),at(.026*x,y,3.341),.171,.19,CEDAR)
            if i<3:
                beam(art,at(x,y,2.374),at(x,y+1.13,3.338),.192,.19,CEDAR)
                beam(art,at(x,y+3.448-1.13,3.338),at(x,y+3.448,2.374),.192,.19,CEDAR)
    for side in (-1,1):
        eave=side*4.968
        rail(art,[at(eave,-5.908,3.168),at(eave,5.908,3.168)],.236,green)
        rail(art,[at(side*4.04,-5.908,3.39),at(side*4.04,5.908,3.39)],.271,BARK)
        for j in range(20):
            y=(j-10)*.591
            def strip(a,b):return (at(0,a,5.657),at(eave,a,3.212),at(eave,b,3.212),at(0,b,5.657))
            top=strip(y,y+.591)
            if side==-1:top=top[::-1]
            art.face(top,((light if j%2 else green),)*4)
            art.face(top[::-1],(BARK,)*4)
            rail(art,[at(0,y,5.688),at(eave,y,3.236)],.061,green)
        for end in (-5.923,5.923):
            beam(art,at(eave,end,3.212),at(0,end,5.657),.164,.203,HONEY)
        for j in range(4):
            art.box(at(side*.571,0,5.39+j*.123),(.176,8.134,.068),h,green)
    art.roof(at(0,0,5.893),8.01,1.069,.381,h+math.pi/2,green)
    for x in (-2.116,2.116):
        for y in (-3.315,0,3.315):
            picnic_table(art,rotated(at,x,y,.113,0),h)
    hamper(art,at,h,2.515,-3.268,.926)
    hamper(art,at,h,-1.714,-3.319,.926)
    for side in (-1,1):
        border(art,at,side*3.541-1,-6.409,.046,12)


def meadow(k,art):
    # The kite sweeps across the open space between the near blankets.
    blanket(k,art,2301,9.45,-.376,SCARLET,0)
    blanket(k,art,2312,8.16,.274,COBALT,1)
    blanket(k,art,2326,11.31,.19,SCARLET,2)
    blanket(k,art,2291,14.1,-.49,TURQUOISE,1)
    shelter(k,art)
    for d,v,yaw in ((2297,18,-.244),(2301,21.46,.436),(2304,20,.036),(2335,12,-.248)):
        loc,h=site(k,d,v)
        picnic_table(art,rotated(loc,0,0,-.059,yaw),h+yaw)
    for d,v,s in ((2292,10.31,1.13),(2295,24.14,1.22),(2301,25.8,.951),(2328,25.6,1.268),
                  (2332,16.93,1.046),(2333,7.2,1.057),(2341,9.36,1.16),(2348,6.9,1.01),(2351,18.3,.846)):
        oak(k,art,d,v,s)
    for d in (2288,2295,2319,2337,2353):
        seat(k,art,d,6.18)
        globe(k,art,d+1.77,6.427)
    for d in (2293,2304,2323,2329,2344):
        at,h=site(k,d,5.74)
        border(art,at,-1.12,0,.036,14)
    for side in (-1,1):
        cycle_mark(art,k,2305,2.08*side,-side)
    skyline(k,art,2251,111)


def scenery(k):
    art=Painted(k);trees=pictured(k,'PlaygroundTrees');people=pictured(k,'ParkFamilies')
    metal,wood=lin(0x6B7777),lin(0x9D7451)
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
        if 70<=d<=126 or 412<=d<=464 or 870<=d<=930 or 1290<=d<=1360 or 1810<=d<=1919 or 2255<=d<=2364:continue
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
            high=k.rng.uniform(8,17);j=k.rng.randrange(6);angle=k.rng.uniform(.9,1.8)
            # Keep both crossed billboards outside the kerb, including
            # their transparent lower corners and branches on the bend.
            v=side*max(abs(v),4.91+.49*high)
            at,_=site(k,d,v);x,y,z=at(0,0);floor=k.height_at(x,y)-z
            quad(at,trees,0,0,floor,high*.97,high,angle,j,3,2)
            quad(at,trees,0,0,floor,high*.91,high,angle+math.pi*.50,j,3,2)
    # The open sightlines have a second treeline across the lawns behind the landmarks.
    for station,side in ((80,1),(430,1),(890,1),(1320,-1),(1850,1),(2300,1)):
        for n in range(20):
            d=station-30+5*n;v=side*(74+6*math.sin(n*2.1)) if station in (1850,2300) else side*(31+3*math.sin(n*2.1))
            at,_=site(k,d,v);x,y,z=at(0,0);floor=k.height_at(x,y)-z
            high=10.4+(n%5)*1.7
            for angle in (.30,1.87):quad(at,trees,0,0,floor,high*.95,high,angle,n%6,3,2)
    gateway(k,art)
    timber_fort(k,art)
    opening_details(k,art,people,quad)
    splash(k,art)
    promenade(k,art)
    pond(k,art)
    meadow(k,art)
    for j in range(36):
        d=1390+j*35;at,h=site(k,d,-130-(j%4)*28);w=11+j%4;high=14+5*(j%6)
        slab(at,0,0,-4,w,12,high,h,lin((0xB79E84,0x9DA8A8,0xC1B39B)[j%3]))
        for x in range(-4,5,3):
            for z in range(2,high-5,3):slab(at,x,6,z,1.4,.15,1.45,h,lin(0x718991))
    return {'efforts':0}


# All five laps share one lawn and one strip of asphalt. Keep each in one
# coordinate frame so adjacent quantised edges still meet. Trees stay local.
THEME={'chunks':{'ParkLawn':64,'ParkAsphalt':64,'PlaygroundTrees':4},'lay':route,'land_builder':land,'road_builder':road,'terrain':{'sea':False},'road_half_width':4.23,'land':{'mid':0x87994D},'sky':[0xFBEBD3,0xB2DBEA,0x78BFE5,0x419CD6,0x2D78C7],'haze':0xD2E8E5,'light':[0xFFF3C6,2.67],'fill':[0xC6DDE5,0x7D8655],'sun_radius':7,'sun_altitude':.89,'sun_azimuth':-.86}
