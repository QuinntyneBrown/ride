"""The Sierra Nevada road from Pradollano to the Veleta summit ridge."""
import math
from arenberg import beam
from iten_landmarks import site, pictured, picture
from worldkit import Painted, lin, smooth

PROFILE=[[0, 2140], [2000.0, 2212.1121], [2850.0, 2251.6099], [3300.0, 2280.3294], [5200.0, 2381.807], [5650.0, 2410.5265], [7550.0, 2512.0041], [8000.0, 2540.7236], [9900.0, 2642.2012], [10350.0, 2670.9208], [12250.0, 2772.3983], [14250.0, 2830.6279], [14700.0, 2859.3474], [16600.0, 2960.825], [17050.0, 2989.5445], [18950.0, 3091.0221], [19400.0, 3119.7416], [21300.0, 3221.2192], [21750.0, 3249.9388], [23650.0, 3351.4163], [25250.0, 3398.0]]

def elevation(d):
    for (a,z),(b,y) in zip(PROFILE,PROFILE[1:]):
        if d<=b:return z+(y-z)*max(0,(d-a)/(b-a))
    return PROFILE[-1][1]

def heading(d):
    return 1.21*math.tanh(4.2*math.sin((d-5485)/520))+.18*math.sin(d/310)+.13

def route(course,theme,bc):
    stages=bc.stages(course['plan']);length=stages[-1]['to'];rows=[];x=y=0
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;h=heading(d)
        rows.append(dict(d=d,x=x,y=y,z=elevation(d),h=h,k=heading(d+.5)-heading(d-.5),g=100*(elevation(d+.5)-elevation(d-.5))))
        x+=bc.STEP*math.cos(heading(d+.5*bc.STEP));y+=bc.STEP*math.sin(heading(d+.5*bc.STEP))
    return rows,stages,length,sum((s['to']-s['from'])*s['level'] for s in stages)/length,1

def ground(d,v):
    bench=36 if d<720 or abs(d-15270)<160 else 5+31*(1-smooth(70,210,abs(d-20645)))
    e=max(0,abs(v)-bench)
    fall=-.31 if v<0 else .23
    if v<0 and abs(d-10620)<500:fall=-.54
    if d>24730 and v<0:fall=-.82
    if v>0 and abs(d-5470)<200:fall=.085
    return elevation(d)-.24+e*fall+min(1,e/15)*(1+e*.035)*math.sin(d/39+v/14)*math.cos(d/73-v/16)

def road(r,st,length,col,bc):
    lower=bc.Builder('VeletaTarmac','terrain');upper=bc.Builder('SummitTrack','terrain')
    for m in (lower,upper):m.colours=[];m.uvs=[]
    for i in range(len(r.s)-1):
        d=r.s[i]['d'];w=3.9-1.55*max(0,min(1,(d-17100)/2800));m=lower if d<19100 else upper
        pts=[r.at(j,v,.042) for j,v in ((i,-w),(i+1,-w),(i+1,w),(i,w))]
        picture(m,pts,[(x/6,y/6) for x,y,z in pts])
    lower.build(col);upper.build(col)

def land(r,col,theme,bc):
    m=bc.Builder('NevadaSlate','terrain');m.colours=[];m.uvs=[];last=None
    for i in range(0,len(r.s),3):
        d=r.s[i]['d'];row=[]
        for v in (-115,-60,-35,-20,-6,-3,0,3,6,20,35,60,115):
            n=v if d>24730 and v<0 else max(-32,min(v,32))
            x,y,_=r.at(i,n)
            y+=v-n
            row.append((x,y,ground(d,v)))
        if last:
            for a,b,c,e in zip(last,last[1:],row[1:],row):
                pts=(a,e,c,b);picture(m,pts,[(x/9,y/9) for x,y,z in pts])
        last=row
    return m.build(col),lambda x,y:elevation(r.s[r.tree.find((x,y,0))[1]]['d'])-.24

def observatories(k, art):
    """The reflector and bearing rotate in VeletaRidge above this plinth."""
    slate, silver, glass, cream, dark = map(lin, (0x57606D, 0xACBFD2, 0x344D66, 0xFBFAEF, 0x182030))
    def block(at, h, u, v, length, width, height):
        art.box(at(u,v,-2),(length,width,height+2),h,cream)
        art.box(at(u,v,height),(length+.3,width+.3,.24),h,slate)
        for side in (-1,1):
            for x in range(-length//2+1,length//2,2):
                art.box(at(u+x,v+side*width/2,height-2.3),(.94,.13,1.5),h,glass)
            for y in range(-width//2+1,width//2,2):
                art.box(at(u+side*length/2,v+y,height-2.3),(.13,1.3,1.5),h,glass)
    at,h = site(k,15344,25)
    art.tube(at(0,0,-1.6),9,9,3.4,slate,cream,32)
    art.tube(at(0,0,1.8),9,6.2,4.8,silver,cream,32,cap=cream)
    block(at,h,-6,16,11,15,4.4)
    for i in range(4):
        beam(art,at(-4,17+i*1.4,4.5),at(-4,17+i*1.4,6+i),.11,slate)
    # Unequal slotted metal domes sit on one long white rectangular housing.
    at,h = site(k,15311,-16)
    block(at,h,0,0,10,20,6)
    for y,r in ((-5.4,3.25),(4.5,4)):
        art.tube(at(0,y,6.2),r,r,1.45,slate,cream,24,cap=cream)
        art.tube(at(0,y,7.6),r+.12,r+.12,.25,slate,dark,24)
        def dome(a,b):
            return at(-r*math.cos(a)*math.cos(b),y+r*math.sin(a)*math.cos(b),7.85+r*math.sin(b))
        for i in range(24):
            a,b = (i-12)*math.tau/24,(i-11)*math.tau/24
            c = dark if -1<=i-12<1 else silver if i%4==1 else cream
            for j in range(6):
                u,v = j*math.pi/12,(j+1)*math.pi/12
                colour = c if j else slate
                art.face((dome(a,u),dome(a,v),dome(b,v),dome(b,u)),(colour,c,c,colour))
                if i in (11,13):
                    beam(art,dome(a,u),dome(a,v),.17,cream)
    for y in range(-10,11,2):
        beam(art,at(-5,y,6.2),at(-5,y,7.1),.06,slate)
    beam(art,at(-5,-10,7.1),at(-5,10,7.1),.07,slate)


def windbreaks(k,art):
    snow,ice = lin(0xFAFCFA),lin(0xBECEDA)
    for d,v,l in ((15277,18,10),(15280,-17,8),(15314,12,10),(15368,-15,11)):
        last=None
        for j in range(l+1):
            f=j/l
            distance=d+j*2.2
            drift=2*math.sin(f*math.pi*2) + v
            width=.1+(2+1.9*math.sin(j*.6)**2)*math.sin(math.pi*f)
            lower,upper = drift-width,drift+width
            row = [k.road.pos(distance,t,-.06+.25*math.sin((i+1)*.91)) for i,t in enumerate((lower,drift,upper))]
            if last:
                for i in range(2):
                    art.face((last[i],row[i],row[i+1],last[i+1]),(ice,snow,snow,ice))
            last=row
    wood, amber = lin(0x62412E), lin(0x95663A)
    for d,v,count in ((15228,12,15),(15255,-11,10),(15340,-18,7),(15456,8,13)):
        for i in range(count+1):
            u = d+i*3.3
            at,h = site(k,u,v)
            beam(art,at(0,0,-.56),at(0,0,1.59),.13,wood)
            if i%3==0:
                beam(art,at(0,0,1.2),at(0,math.copysign(1.26,v),-.3),.15,amber)
            if i<count:
                for j in range(6):
                    z=.12+j*.249
                    beam(art,at(0,0,z),k.road.pos(u+3.3,v,z),.136,amber if j%2 else wood)


def overlook(k, art):
    """Ahí de Cara looks down across Canales to the hazy Granada plain."""
    stone, cedar, ochre, green, blue, pale, umber = map(lin,(
        0xA69A88,0x985531,0xEFB24D,0x315D4D,0x477893,0xEEE1C9,0xAC6341))
    base_at,h = site(k,10624,-7.7)
    def at(u,v,z=0):
        return base_at(u,v,z+u*.053-.018)
    corners = [(-11.5,-4.1),(11.5,-4.1),(11.5,3.7),(-11.5,3.7)]
    art.face([at(*xy) for xy in corners],(stone,)*4)
    for (x,y),(u,v) in zip(corners,corners[1:]+corners[:1]):
        art.face((at(x,y),at(x,y,-9),at(u,v,-9),at(u,v)),(stone,green,green,stone))
    for i in range(-5,6):
        beam(art,at(i*2,-4,0),at(i*2,3.6,0),.045,cedar)
    for i in (-1,1):
        for j in range(4):
            x=i*10.8
            y=-3.6+j*2.15
            art.box(at(x,y,-.09),(.46,.46,1.2),h,stone)
            if j<3:
                for z in (.24,.95):
                    beam(art,at(x,y,z),at(x,y+2.15,z),.16,cedar)
    for i in range(6):
        x = -10+4*i
        art.box(at(x,-3.6,0),(.52,.55,1.16),h,stone)
        art.box(at(x,-3.6,1.16),(.62,.63,.1),h,pale)
        if i==5:
            break
        for z in (.28,1.03):
            beam(art,at(x,-3.6,z),at(x+4,-3.6,z),.15,cedar)
        for j in range(1,11):
            u = x+j*4/11
            beam(art,at(u,-3.6,.3),at(u,-3.6,1.02),.075,cedar)
    for x in (-3.9,-2.2):
        beam(art,at(x,-2.2,0),at(x,-2.2,1.18),.094,green)
    def panel(u,v,z=0):
        return at(-3+u,-2.2+v,1.2-.54*v+z)
    def stripe(u1,u2,v1,v2,z,c):
        art.face([panel(u,v,z) for u,v in ((u1,v1),(u2,v1),(u2,v2),(u1,v2))],(c,)*4)
    stripe(-1.25,1.25,-.49,.49,0,cedar)
    stripe(-1.2,1.2,-.44,.44,.02,ochre)
    stripe(-1.16,1.16,-.17,.22,.04,blue)
    for x in range(10):
        stripe(x*.22-1.1,x*.22-1,-.16,.13-.08*math.sin(x),.055,pale)
    # A folded foreground descends into the reservoir and climbs to Güéjar.
    # The same surface positions the whitewashed houses and their cypresses.
    at,h = site(k,10620)
    def bank(u,v):
        gully = v - (42 + 7*math.sin(u*.081))
        village = math.exp(-((u-9)/32)**2-((v-68)/18)**2)
        return -5 + 4.8*village - 11*math.exp(-(gully/13)**2) + 1.6*math.sin(.11*u+.33*v) + .74*math.sin(.34*u-.1*v)
    for i in range(-25,43):
        x = i*4
        for j in range(4,23):
            v = j*4
            def hill(u,d):
                return at(u,-d,bank(u,d))
            points = [hill(u,d) for u,d in ((x,v),(x,v+4),(x+4,v+4),(x+4,v))]
            tint = lin(k.rng.choice((0x696F45,0x5D6A49,0x8D8556,0x8F7854)))
            art.face(points,(green,tint,tint,green))
        b,c = at(x,-16,bank(x,16)),at(x+4,-16,bank(x+4,16))
        art.face((b,c,at(x+4,-9,-2.4),at(x,-9,-2.4)),(green,)*4)
    art.face([at(u,v,-8.4) for u,v in ((-95,-74),(155,-74),(155,-24),(-95,-24))],(blue,)*4)
    for j in range(4):
        for i in range(11):
            u,v = 2.7*i-6+math.sin(j)*3, 2.3*j+64
            z = bank(u,v)
            top = k.rng.uniform(1.2,2.35)
            art.box(at(u,-v,z-2.5),(2,1.8,2.5+top),h,pale)
            art.roof(at(u,-v,z+top),2,1.8,.52,h,umber)
            for y in (-.46,.46):
                art.box(at(u+y,-v+.9,z+.2),(.34,.14,.66),h,green)
            if (i+j)%4==0:
                art.tube(at(u-1.45,-v,z-1),.61,.1,5.8,green,green,6)
    z=bank(13,66)
    art.box(at(13,-66,z-2),(2.6,2.6,7),h,umber)
    art.roof(at(13,-66,z+5),2.6,2.6,.84,h,cedar)
    for u in range(-37,57,2):
        v=66+4*math.sin(u*.3)
        art.tube(at(u,-v,bank(u,v)-1.7),1.36,.32,2+k.rng.uniform(1,3.3),green,lin(0x718151),7)
    for u in (-19,-14,21,24,29,32):
        z=bank(u,61)
        art.tube(at(u,-61,z-1),.9,.12,7,green,green,7)


def terraced_bends(k,art,hillside):
    """Bench three connected road shelves around the shoulder below Mojón del Trigo."""
    at,h=site(k,5470)
    ochre,stone,olive,gold,iron,pale,white,blue=map(lin,(
        0xE87026,0x635345,0x696E37,0xFFC20D,0x394251,0xB4AC95,0xF5F0E3,0x2855AC))
    def level(u,v):
        return 9+.57*(v-62)+.022*u
    def surface(u,v):
        edge = max(0,(abs(u-19)-80)*.68)
        return level(u,v)-edge-1.2+.43*math.cos(u*.17+v*.28)+.26*math.sin(v*.61+u*.13)
    for i in range(-12,18):
        for j in range(3,18):
            x,y = i*7, j*7
            points=[]
            for u,v in ((x,y),(x+7,y),(x+7,y+7),(x,y+7)):
                z=surface(u,v) if j<17 else -9
                points.append(at(u,v,z))
            picture(hillside,points,[(x/8+z/5,y/8) for x,y,z in points])
    path=[]
    for n in range(3):
        side=1 if n%2==0 else -1
        path.extend([(19+side*(3*j-60),62+n*18) for j in range(41)])
        if n<2:
            path.extend([(19+side*(60+9*math.sin(j*math.pi/14)),62+n*18+9*(1-math.cos(j*math.pi/14))) for j in range(1,14)])
    last=None
    for i,(x,y) in enumerate(path):
        u,v=path[max(0,i-1)]
        a,b=path[min(len(path)-1,i+1)]
        length=math.hypot(a-u,b-v)
        dx,dy=(v-b)/length,(a-u)/length
        z=level(x,y)
        row=[at(x+dx*s,y+dy*s,z) for s in (-3,3)]
        if last:
            art.face((last[0],row[0],row[1],last[1]),(pale,)*4)
            for left,right in zip(row,last):
                beam(art,left,right,.42,white)
                bank=(left,right,(*right[:2],right[2]-4),(*left[:2],left[2]-4))
                art.face(bank,(pale,pale,stone,stone))
        if i%4==0:
            beam(art,row[0],(*row[0][:2],z+1.1),.2,iron)
        last=row
    # The rebuilt observatory has one small silver dome on an orange block.
    u,v=46,113
    high=level(u,v)+.8
    art.box(at(u,v,high-6),(18,9,6),h,stone)
    art.box(at(u,v,high),(16,7,5.9),h,ochre)
    art.box(at(u-4,v,high+5.9),(8,7,2.6),h,ochre)
    for i in range(4):
        art.box(at(u-5.9+i*4,v-3.52,high+1.4),(1.85,.28,2.7),h,iron)
    for j in range(6):
        a,b=j*math.pi/12,(j+1)*math.pi/12
        art.tube(at(u-4,v,high+8.5+3.8*math.sin(a)),3.8*math.cos(a),3.8*math.cos(b),3.8*(math.sin(b)-math.sin(a)),pale,white,18)
    art.face([at(u+x,v+y,high+z) for x,y,z in ((-.5,-4,8.5),(9,-4,5.9),(9,4,5.9),(-.5,4,8.5))],(iron,)*4)
    for j in range(180):
        x,y=k.rng.uniform(-25,78),k.rng.uniform(44,113)
        if min(abs(y-p) for p in (62,80,98))<3.6:
            continue
        w=k.rng.uniform(.6,1.6)
        art.tube(at(x,y,surface(x,y)-.66),w,w*.71,1.13,olive,olive,6,cap=gold if j%4==0 else olive)
    for j in range(156):
        d=5430+k.rng.uniform(0,128)
        v=k.rng.uniform(5.6,35)
        z=ground(d,v)-elevation(d)
        w=k.rng.uniform(.55,1.47)
        art.tube(k.road.pos(d,v,z-.39),w,w*.25,w*.74,lin(0x434A22),olive,8,cap=gold)
        for i in range(4):
            top=z+w*k.rng.uniform(.03,.36)
            col=gold if (i+j)%3 else lin(0x8B923F)
            a=math.pi*i*.5
            art.tube(k.road.pos(d+.43*w*math.sin(a),v+.39*w*math.cos(a),top-.17),w*.57,w*.17,w*.49,olive,col,5,cap=col)
    for d in range(5410,5554,3):
        for z in (.46,.71):
            beam(art,k.road.pos(d,-4.4,z),k.road.pos(d+3,-4.4,z),.17,pale)
        beam(art,k.road.pos(d,-4.4,-.32),k.road.pos(d,-4.4,.8),.14,iron)
    for d in (5450,5483,5510,5534,5557):
        for i in range(6):
            beam(art,k.road.pos(d,4.8,i*.58-.39),k.road.pos(d,4.8,(i+1)*.58-.39),.14,gold if i%2 else blue)


def village_square(k,art):
    """Paving, counters and a terrace under the two Borreguiles cables."""
    pale,cream,slate,stone,blue,red,oak,pink,iron,glass = map(lin,(
        0xF1F1E7,0xFFD49C,0x354354,0x938071,0x1158AF,0xFF2724,0x784427,0xE1A088,0x223439,0x1F384D))
    for side in (-1,1):
        for d in range(-60,635,5):
            a,b,c,e = [k.road.pos(i,side*v,z) for i,v,z in
                       ((d,3.95,.018),(d+5,3.95,.018),(d+5,27,.018),(d,27,.018))]
            art.face((a,b,c,e) if side==1 else (e,c,b,a),(pink,cream,pink,pink))
            if 58<d<285:
                beam(art,a,c,.098,stone)
                beam(art,a,b,.14,pale)
        for d in range(72,270,24):
            at,h=site(k,d,side*5.4)
            art.tube(at(0,0,-.08),.28,.26,.87,stone,pale,9,cap=pale)
            art.tube(at(0,0,.78),.087,.074,5.35,iron,iron,7)
            beam(art,at(0,-.95,6.04),at(0,.95,6.04),.11,iron)
            for j in (-1,1):
                art.box(at(0,j*.84,5.85),(.44,.51,.23),h,pale)
                art.box(at(0,j*.84,6.02),(.51,.55,.17),h,slate)
        for j,d in enumerate((98,112,127,155,163,175,194,210,248,266)):
            if side<0 and j in (1,5,7):continue
            at,h=site(k,d,side*(8.6 if j%2 else 9.3))
            art.tube(at(0,0,0),.073,.056,3.15,iron,pale,8)
            art.tube(at(0,0,2.51),2.72,.08,.95,red,lin(0xFF7653),10,cap=red)
            art.tube(at(0,0,2.13),2.72,2.72,.39,red,red,10)
            art.tube(at(0,0,.82),.83,.83,.12,oak,cream,12,cap=cream)
            for u,v in ((-1.23,0),(0,1.24),(1.24,0),(0,-1.24)):
                art.box(at(u,v,-.04),(.46,.46,.51),h,oak)
                art.box(at(u*1.17,v*1.17,.4),(.42 if v else .12,.42 if u else .12,.48),h,pale)
        def shadow(d,v,r):
            # Contact shade on the paved plaza follows the road gradient.
            edge,centre = lin(0xB48676),lin(0x6D5247)
            p=k.road.pos(d,v,.052)
            def point(j):
                a=j*math.tau/12
                return k.road.pos(d+r*math.cos(a),v+r*.73*math.sin(a),.052)
            for j in range(12):
                art.face((p,point(j),point(j+1)),(centre,edge,edge))
        for j,d in enumerate((4,32,60,118,164,197,232,266,304,352)):
            v=side*(12.8 if d>=100 else 9.4)
            d=d+(j%3-1)*side*4
            at,h=site(k,d,v)
            shadow(d,v,3.4)
            art.tube(at(0,0,.02),1.08,1.08,.44,stone,cream,10,cap=oak)
            art.tube(at(0,0,.39),.29,.14,8,oak,stone,7)
            # Open, uneven boughs leave the bark visible through the crown.
            for i in range(7):
                high=1.9+i*1.07
                w=(2.92-i*.337)*(1-.12*(j%3))
                tint=lin((0x37553D,0x345137,0x43633D,0x658955)[i%4])
                for q in range(8):
                    a=q*math.tau/8+i*1.6
                    r=w*(.7+.35*math.sin(q*7+i*.83)**2)
                    tip=at(.18*math.cos(a),.18*math.sin(a),high+2.16)
                    end=at(r*math.cos(a),r*math.sin(a),high+.27*math.sin(a*5))
                    for sign in (-1,1):
                        b=a+sign*.51
                        sidept=at(r*.62*math.cos(b),r*.62*math.sin(b),high+.34)
                        pts=(end,sidept,tip) if sign==1 else (sidept,end,tip)
                        art.face(pts,(tint,lin(0x1B3D28),lin(0x314932)))
        for d in (98,112,127,155,163,175,194,210,248,266):
            shadow(d,side*9,2.35)
        for d in ((143,187,232,270) if side<0 else (141,172,224,258)):
            at,h=site(k,d,side*6.6)
            art.box(at(0,0,0),(2,1,.62),h,oak)
            shadow(d,side*6.6,1.6)
            for i in range(7):
                centre=(i-3)*.25
                art.tube(at(centre,0,.58),.48,.09,.46+.19*math.sin(i),lin(0x315332),lin(0x7A9341),7,cap=lin(0x859F4A))
                art.tube(at(centre,-.29,.74),.1,.12,.19,red,lin(0xFF5444),6,cap=red)
        # Stagger a second row above the stepped street frontage.
        for j,d in enumerate(range(30,347,26)):
            at,h=site(k,d,side*(27+j%2*5))
            high=13+j%3*3
            art.box(at(0,0,-5),(21,10,high+5),h,cream if j%2 else pale)
            art.roof(at(0,0,high),21,10,2,h,slate)
            for u in (-7,-3,1,5,9):
                for n in range(3):
                    art.box(at(u,-side*5,high-3*n-2), (1.68,.17,1.5),h,glass)
                art.box(at(u,1,high),(1,1,3),h,pale)
            for n in range(3):
                art.box(at(-10.5,0,high-3*n-2),(.2,6,1.6),h,glass)
    at,h=site(k,169,5.5)
    for i in (-1,1):
        art.box(at(0,i*.9,-.08),(.14,.14,3.06),h,oak)
    for n in range(3):
        art.box(at(0,0,1.49+n*.51),(.21,2.56,.46),h,blue)
        art.box(at(-.11,.17,1.66+n*.51),(.05,1.27,.088),h,pale)
        art.box(at(-.11,-.95,1.57+n*.51),(.04,.23,.24),h,pale)
    for d in range(110,687,72):
        at,h=site(k,d,-9)
        art.tube(at(0,0,-.4),.46,.29,10,slate,stone,10)
        beam(art,at(0,-2.2,9.29),at(0,2.2,9.29),.32,slate)
        for j in (-1,1):
            beam(art,at(0,0,7.8),at(0,j*1.83,9.29),.17,iron)
            beam(art,at(.46,j*.26,0),at(.46,j*.26,9.4),.061,iron)
        for i in range(19):
            beam(art,at(.46,-.26,.43+i*.45),at(.46,.26,.43+i*.45),.045,iron)
        for v in (-1.7,1.7):
            art.box(at(0,v,9.31),(1.9,.29,.31),h,iron)
            def cable(j):
                return k.road.pos(d+j*6,-9+v,9.6-.74*math.sin(math.pi*j/12))
            if d<686:
                for j in range(12):
                    beam(art,cable(j),cable(j+1),.067,iron)


def barrel(art,at,h,x,y,z,across,length,rise,tint):
    """Vault along the road, with stone or sheet-metal infill at both ends."""
    for i in range(16):
        a,b=math.pi*i/16,math.pi*(i+1)/16
        def p(side,t):
            return at(x+side*length/2,y+across*.5*math.cos(t),z+rise*math.sin(t))
        art.face((p(-1,a),p(-1,b),p(1,b),p(1,a)),(tint,)*4)
        for side in (-1,1):
            pts=(at(x+side*length/2,y,z),p(side,a),p(side,b))
            art.face(pts if side>0 else pts[::-1],(tint,)*3)


def mora(k,art):
    """The open boom and two kiosks beneath the matching green refuge roofs."""
    wood,oak,red,cream,iron,slate,sage,stone,light,gold,blue = map(lin,(
        0x613418,0xB4602C,0xFF2021,0xFFF8E7,0x1A2738,0x423D38,
        0xADC976,0x756557,0xD5BF9D,0xFFD12A,0x1768A4))
    at,h=site(k,20627,-3.19)
    art.box(at(0,0,-.26),(.79,.77,1.82),h,red)
    art.box(at(0,0,1.56),(.85,.81,.15),h,cream)
    art.box(at(.15,-.56,.43),(.72,.77,.69),h,red)
    for i in range(9):
        beam(art,at(0,.61*i,1.47+.54*i),at(0,.61*(i+1),2.01+.54*i),.236,red if i%2==0 else cream)
    art.box(at(-.41,0,1.17),(.12,.36,.36),h,iron)
    # Small summer ranger huts assembled from horizontal timber courses.
    for d,v in ((20632,6.36),(20639,-7.85)):
        at,h=site(k,d,v)
        art.box(at(0,0,-.41),(4.8,4.6,3.48),h,wood)
        for i in range(13):
            z=.21*i+.12
            art.box(at(0,0,z),(4.84,4.66,.18),h,oak if i%4 else wood)
        art.roof(at(0,0,3.06),5.4,4.95,1.24,h,slate)
        for side in (-1,1):
            beam(art,at(-2.97,0,4.32),at(-2.97,side*2.84,3.05),.19,wood)
            art.box(at(-2.51,side*2.18,-.15),(.21,.24,3.31),h,wood)
        art.box(at(-2.47,1.17,0),(.12,1.17,2.29),h,wood)
        art.box(at(-2.46,-.87,.82),(.11,1.95,1.51),h,cream)
        for i in (-1,1):
            for j in (-1,1):
                art.box(at(-2.53,-.87+.45*i,1.58+.34*j),(.08,.78,.56),h,iron)
    # Freestanding trail board on the outside of the bend.
    at,h=site(k,20628,-5.65)
    for side in (-1,1):
        art.box(at(0,side*.96,-.28),(.19,.21,2.89),h,wood)
    art.box(at(0,0,.75),(.23,1.91,1.65),h,wood)
    art.box(at(-.14,0,.93),(.1,1.68,1.24),h,light)
    art.box(at(-.21,0,1.9),(.07,1.44,.21),h,sage)
    for i in range(4):
        art.box(at(-.2,.3,1.13+i*.17),(.07,.64,.07),h,wood)
    art.roof(at(0,0,2.45),1.92,.76,.46,h+math.pi/2,wood)
    at,h=site(k,20670,-21)
    art.box(at(0,0,-2),(15,25,6.54),h,stone)
    art.box(at(0,0,4.54),(15.5,25.5,.28),h,cream)
    for v in (-6.25,6.25):
        barrel(art,at,h,0,v,4.8,12.5,15,5.88,sage)
        for axis in (-1,1):
            for z in (1.07,5.68):
                y=v+axis*1.86
                art.box(at(-7.55,y,z),(.27,1.47,1.85),h,cream)
                art.box(at(-7.74,y,z+.11),(.15,.98,1.45),h,iron)
                if z>5: art.roof(at(-7.7,y,z+1.8),.49,1.49,.46,h,cream)
        beam(art,at(-5.5,v,10.5),at(-5.5,v,13.91),.09,iron)
    art.box(at(-7.57,0,0),(.23,2.14,3.27),h,cream)
    art.box(at(-7.66,0,3.68),(.27,4.4,.53),h,red)
    # Low slate ledges and pale stone edging join the hut to the parking apron.
    for d,v in ((20611,-9),(20650,13),(20678,-9),(20692,12)):
        for j in range(18):
            w=k.rng.uniform(.51,1.63)
            u=d+k.rng.uniform(0,12)
            side=v+k.rng.uniform(-3,3)
            art.tube(k.road.pos(u,side,-.46),w,.58*w,.51*w+.36,slate,stone,5,cap=light)
    for d in range(20616,20664,4):
        at,h=site(k,d,-13)
        art.box(at(0,0,-.47),(.58,.62,1.6),h,stone)
        art.box(at(0,0,1.11),(.7,.72,.13),h,light)
        if d<20660:
            for z in (.34,.91):
                beam(art,at(0,0,z),k.road.pos(d+4,-13,z),.18,wood)
    # The pointed arch rises nine metres above the scree, with a 3m pale figure.
    at,h=site(k,20661,27.5)
    art.box(at(0,0,-.82),(5.4,14,1),h,stone)
    for side in (-1,1):
        for i in range(26):
            u=i/26
            v=(1-u)*5.6*side
            colour=(slate,stone,slate,stone,light)[i%5]
            art.box(at(0,v,9*u), (2.28-.8*u,2.45-.91*u,.51),h,colour)
    art.box(at(-1.6,0,.18),(1.4,4,.93),h,stone)
    art.box(at(-1.6,0,1.11),(1.89,4.41,.3),h,light)
    art.tube(at(0,0,9),.71,.32,2.48,light,cream,10,cap=cream)
    art.tube(at(0,0,11.43),.34,.23,.56,cream,cream,8,cap=cream)
    art.tube(at(-.42,.31,10.56),.21,.25,.65,cream,cream,8,cap=cream)
    for d in (20560,20589,20623,20648,20681,20716):
        for j in range(6):
            beam(art,k.road.pos(d,3.54,j*.57-.29),k.road.pos(d,3.54,(j+1)*.57-.29),.14,blue if j%2 else gold)


def summit(k,art):
    """Fold the rock around a flat, irregular lake instead of laying water on a slope."""
    stone,slate,dusk,cream,rust,ice,snow,sea,water,shallows=map(lin,(
        0x8C7970,0x544B48,0x292839,0xE1DBCA,0x814828,0xADCFE3,
        0xF5FFFF,0x174963,0x137DA4,0x4FB9C5))
    at,h=site(k,24980)
    def basin(i,r,z):
        a=i*math.tau/80
        rag=1+.086*math.sin(3*a)+.049*math.cos(7*a)
        return at(81+63*r*rag*math.cos(a),-66+39*r*rag*math.sin(a),z)
    def profile(i):
        a=i*math.tau/80
        rear=(1-math.sin(a))/2
        rim=rear*(13+9*math.sin(3*a)**2+7*math.sin(7*a)**2+1.4*math.sin(23*a))
        return [(basin(i,r,z),tone) for r,z,tone in (
            (.64,-14,water),(.86,-14,water),(.947,-14,shallows),
            (1,-13.79,cream),(1.12,-13.1,stone),(1.27,-11+rim*.17,slate),
            (1.43,-11+rim*.62,ice if i%13<4 else stone),
            (1.61,-10+rim,snow if i%13<6 else slate),(1.89,-36,dusk))]
    last=profile(0)
    for i in range(1,81):
        row=profile(i)
        # Quads with repeated centre points can be discarded by the exporter.
        art.face((at(81,-66,-14),last[0][0],row[0][0]),(sea,water,water))
        for j in range(len(row)-1):
            quad=(last[j],last[j+1],row[j+1],row[j])
            art.face([v[0] for v in quad],[v[1] for v in quad])
        last=row
    for i in range(95):
        x,y=81+k.rng.uniform(-42,42),-66+k.rng.uniform(-17,17)
        span=k.rng.uniform(.9,3.3)
        art.face([at(x+u,y+v,-13.94) for u,v in ((-span,-.07),(span,-.07),(span,.07),(-span,.07))],(shallows,water,water,shallows))
    # Caldera's barrel-vaulted shelter has a small dark entry and stone steps.
    for j in range(6):
        art.tube(at(49,-24,-15+1.33*j),16-j*1.78,14-j*1.78,1.4,slate,stone,14,cap=stone)
    art.box(at(49,-24,-7),(9,6,1.6),h,slate)
    barrel(art,at,h,49,-24,-5.4,6,9,2.87,stone)
    art.box(at(44.36,-24,-7),(.34,1.43,2.91),h,dusk)
    art.box(at(44.35,-24,-3.98),(.26,2.09,.46),h,cream)
    for i in range(4):
        art.box(at(44.1-i*.43,-24,-7.92),(1.03,2.12,.91-i*.22),h,slate)
    # Survey pillar beyond the last bend. One metre plinth, 30cm shaft.
    at,h=site(k,25242,4.6)
    art.box(at(0,0,-.36),(1,1,.79),h,cream)
    art.tube(at(0,0,.43),.15,.15,1.2,stone,cream,12,cap=cream)
    art.box(at(-.15,0,1.16),(.041,.21,.19),h,rust)
    # A broken band of gravel eats into the asphalt on both margins.
    for d in range(19102,25268,7):
        v=k.rng.choice((-1,1))*2.34
        length=k.rng.uniform(.43,2.78)
        inner=v*k.rng.uniform(.78,.99)
        pts=[k.road.pos(d+u,w,.073) for u,w in ((-length,v),(-.24,inner),(.34,inner*.98),(length,v))]
        if v<0:pts.reverse()
        art.face(pts,(stone,slate,stone,stone))
    for d in range(19112,25260,17):
        side=k.rng.choice((-1,1))
        for j in range(3):
            x=d+j*k.rng.uniform(1.2,2.7)
            v=side*k.rng.uniform(2.38,4.5)
            w=k.rng.uniform(.12,.52)
            art.tube(k.road.pos(x,v,-.31),w,.51*w,.29+.39*w,slate,stone,5,cap=stone)
    for d in (24585,24831,24999,25076,25141,25246):
        for i in range(12):
            u=d+k.rng.uniform(-9,9)
            v=k.rng.uniform(6.7,12)
            w=k.rng.uniform(.42,1.18)
            z=ground(u,v)-elevation(u)
            art.tube(k.road.pos(u,v,z-.47),w,.65*w,.81*w+.26,slate,stone,5,cap=stone)
    # Broken drift edges at the verge, interleaved with exposed gravel.
    for d in (20220,20598,20645,21034,21640,21997,22464,22989,23799,24445,24798,24984,25059,25144):
        last=None
        for i in range(16):
            u=d+i*1.68
            f=math.sin(i*math.pi/15)
            v=(4.78-.92*f+.27*math.sin(i*2))
            top=f*(1.27+.23*math.sin(i*.71))
            row=[k.road.pos(u,x,z) for x,z in ((v,-.29),(v+.46,.62*top),(v+1.2,top),(v+3.8,top*.82),(v+6,-.39))]
            if last:
                for j in range(4):
                    c=ice if j==0 else snow
                    art.face((last[j],row[j],row[j+1],last[j+1]),(c,c,snow,snow))
            last=row


def scenery(k):
    art=Painted(k);village=pictured(k,'Pradollano');plants=pictured(k,'NevadaFlora');signs=pictured(k,'VeletaPosts')
    peaks=pictured(k,'Mulhacen');valley=pictured(k,'GranadaVega')
    stone,steel,white,roof,snow,ice,red=map(lin,(0x736A63,0x687078,0xCFCAC4,0x62544B,0xE6E8E5,0xBAC9D0,0xA93834))
    def panel(mesh,pts,lo,hi):
        picture(mesh,pts,((lo,0),(hi,0),(hi,1),(lo,1)))
    def card(mesh,at,w,h,lo,hi):
        panel(mesh,[at(0,v,z) for v,z in ((w/2,0),(-w/2,0),(-w/2,h),(w/2,h))],lo,hi)
    for j,d in enumerate(range(-40,620,39)):
        for side in (-1,1):
            at,h=site(k,d,side*(15+j%4));idx=(j+int(side==1))%3
            width=(11,15,12)[idx];high=(15,8,9)[idx]
            base = high*(.68 if idx==1 else .75)
            art.box(at(0,side*3.1,-1),(width,6,base+1),h,white)
            art.box(at(0,side*3.1,base-.28),(width+.16,6.22,.32),h,roof)
            panel(village,[at(x,0,z) for x,z in ((-width/2,0),(width/2,0),(width/2,high),(-width/2,high))],(0,.25,.51)[idx],(.25,.51,.78)[idx])
            # Texture each gable as it comes into the uphill rider's sightline.
            panel(village,[at(-width/2-.02,v,z) for v,z in ((side*6,0),(0,0),(0,high),(side*6,high))],(0,.25,.51)[idx],(.25,.51,.78)[idx])
            art.roof(at(0,side*3.1,base),width,6,1.37,h,lin(0x32404C))
            for u in (-3,3):
                art.box(at(u,side*3.3,high*.78),(1.07,.95,2.3),h,white)
                art.box(at(u,side*3.3,high*.78+2.3),(1.3,1.13,.22),h,steel)
    village_square(k,art)
    for j,d in enumerate(range(-40,25290,16)):
        if d<17500:
            pts=[k.road.pos(d+x,v,.065) for x,v in ((-1.7,-.06),(1.7,-.06),(1.7,.06),(-1.7,.06))]
            art.face(pts,(white,)*4)
        v=(-1 if j%2 else 1)*k.rng.uniform(5.6,19)
        at,h=site(k,d,v);base=ground(d,v)-elevation(d)
        if d<645:
            card(plants,lambda u,n,z:at(u,n+math.copysign(14,v),z-.12),8,10,0,.245)
        elif d<7400 and (d<3800 or j%3==0):
            idx=j%4 if d<3100 else 1+j%3;w=(5.8,3.2,2.5,3.5)[idx];height=(7.7,2,1.4,1.2)[idx]
            card(plants,lambda u,n,z:at(u,n,z+base),w,height,(0,.255,.51,.755)[idx],(.255,.51,.755,1)[idx])
        elif j%3==0:
            radius=k.rng.uniform(.45,1.75);art.tube(at(0,0,base-.21),radius,radius*.58,radius*.69,stone,roof,6,cap=stone)
        if d>11200 and j%23==0:
            last=None
            for s in range(9):
                n=14+3*s;along=d+s*1.6;w=1+4*math.sin(math.pi*s/8)
                row=[]
                for x in (-w,w):
                    a,_=site(k,along+x,n);row.append(a(0,0,ground(along+x,n)-elevation(along+x)+.38))
                if last:art.face((last[0],row[0],row[1],last[1]),(ice,snow,snow,ice))
                last=row
    mora(k,art)
    summit(k,art)
    for d in (260,5490,10640,15304,20634,25009):
        at,h=site(k,d,-4.3);idx=d>24000
        card(signs,at,2.4 if idx else 1.05,2.15 if idx else 1.5,.77 if idx else 0,1 if idx else .212)
    observatories(k,art)
    windbreaks(k,art)
    overlook(k,art)
    hillside=pictured(k,'NevadaSlateBanks')
    terraced_bends(k,art,hillside)
    for j in range(80):
        a=j*math.tau/80;b=(j+1)*math.tau/80;u=(j%20)/20;v=u+.05
        if j//20%2:u,v=1-u,1-v
        def ring(t,z):return 5600+19500*math.cos(t),17500*math.sin(t),z
        panel(peaks,[ring(a,-7100),ring(b,-7100),ring(b,12900),ring(a,12900)],u,v)
        picture(peaks,[ring(a,12900),ring(b,12900),ring(b,32000),ring(a,32000)],
                ((u,1),(v,1),(v,1),(u,1)))
    at,h=site(k,10620)
    def backdrop(t,z):
        a = (t-.5)*2.65+.41
        return at(122*math.sin(a),-122*math.cos(a),z)
    for i in range(26):
        u,v = i/26,(i+1)/26
        panel(valley,[backdrop(a,z) for a,z in ((u,-42),(v,-42),(v,41),(u,41))],u,v)
    return {'efforts':0}

THEME={'lay':route,'road_builder':road,'land_builder':land,'road_half_width':3.9,'terrain':{'sea':False},'land':{'mid':0x746C66},'sky':[0xBFC9CF,0x91A8C3,0x628ABC,0x3165A5,0x194984],'haze':0xADBBC8,'light':[0xFFF2DF,1.5],'fill':[0xCBDDF2,0xA09582],'sun_altitude':.93,'sun_azimuth':-.96}
