"""The Sierra Nevada road from Pradollano to the Veleta summit ridge."""
import math
from arenberg import beam
from iten_landmarks import site, pictured, picture
from worldkit import Painted, lin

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
    bench=36 if d<720 or abs(d-15270)<160 else 5
    e=max(0,abs(v)-bench)
    fall=-.31 if v<0 else .23
    if v<0 and abs(d-10620)<500:fall=-.54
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
            n=max(-32,min(v,32));x,y,_=r.at(i,n);y+=v-n;row.append((x,y,ground(d,v)))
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
        gully = v - (44 + 8*math.sin(u*.081))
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
            u,v = 2.7*i-6+math.sin(j)*3, 2.3*j+61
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
        v=55+14*math.sin(u*.3)
        art.tube(at(u,-v,bank(u,v)-1.7),1.36,.32,2+k.rng.uniform(1,3.3),green,lin(0x718151),7)
    for u in (-19,-14,21,24,29,32):
        z=bank(u,61)
        art.tube(at(u,-61,z-1),.9,.12,7,green,green,7)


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
            art.box(at(0,side*3.1,-1),(width,6,high*.78+1),h,roof)
            panel(village,[at(x,0,z) for x,z in ((-width/2,0),(width/2,0),(width/2,high),(-width/2,high))],(0,.25,.51)[idx],(.25,.51,.78)[idx])
            # Texture each gable as it comes into the uphill rider's sightline.
            panel(village,[at(-width/2-.02,v,z) for v,z in ((side*6,0),(0,0),(0,high*.80),(side*6,high*.80))],(0,.25,.51)[idx],(.25,.51,.78)[idx])
            art.roof(at(0,side*3.1,high*.78-.1),width,6,1.2,h,roof)
    for d in range(110,740,72):
        at,h=site(k,d,-9)
        art.tube(at(0,0,-.4),.45,.23,10,steel,white,10)
        beam(art,at(0,-2.2,9.4),at(0,2.2,9.4),.24,steel)
        for v in (-1.7,1.7):beam(art,at(0,v,9.6),k.road.pos(d+72,-9+v,9.6),.046,steel)
    for j,d in enumerate(range(-40,25290,16)):
        if d<17500:
            pts=[k.road.pos(d+x,v,.065) for x,v in ((-1.7,-.06),(1.7,-.06),(1.7,.06),(-1.7,.06))]
            art.face(pts,(white,)*4)
        v=(-1 if j%2 else 1)*k.rng.uniform(5.6,19)
        at,h=site(k,d,v);base=ground(d,v)-elevation(d)
        if d<7400 and (d<3800 or j%3==0):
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
    for d in (20585,20642,22510):
        at,h=site(k,d,-3.25);art.box(at(0,0,-.3),(.32,.38,1.65),h,red)
        for i in range(6):beam(art,at(i*.84,0,1.05+i*.15),at((i+1)*.84,0,1.20+i*.15),.11,red if i%2 else white)
    for d in (260,5490,10640,15304,20634,25009):
        at,h=site(k,d,-4.3);idx=d>24000
        card(signs,at,2.4 if idx else 1.05,2.15 if idx else 1.5,.77 if idx else 0,1 if idx else .212)
    observatories(k,art)
    windbreaks(k,art)
    overlook(k,art)
    hillside=pictured(k,'NevadaSlateBanks')
    # Old service ramps climb the opposite shoulder in three connected traverses.
    # Interpolate the turn ends so each upper ramp is joined by a rounded hairpin.
    at,h=site(k,5512,0)
    def ramp(u,v):
        x,y,_=at(u,v);return (x,y,elevation(5512)+9+(v-38)*.52+u*.018)
    path=[]
    for n in range(3):
        side=1 if n%2==0 else -1
        path.extend([(-63*side+side*j*3,38+n*14) for j in range(43)])
        if n<2:
            path.extend([(63*side+side*7*math.sin(j*math.pi/12),38+n*14+7*(1-math.cos(j*math.pi/12))) for j in range(1,13)])
    for (u,v),(x,y) in zip(path,path[1:]):
        length=math.hypot(x-u,y-v)
        if length<.1:continue
        dv,du=(x-u)/length*2.2,-(y-v)/length*2.2
        corners=[ramp(a+du*b,c+dv*b) for a,c,b in ((u,v,-1),(x,y,-1),(x,y,1),(u,v,1))]
        art.face(corners,(lin(0x686460),)*4)
        for j in (0,2):
            A,B=corners[j],corners[j+1]
            bank=(A,B,(B[0]+3,B[1]-3,B[2]-25),(A[0]+3,A[1]-3,A[2]-25))
            picture(hillside,bank,[(x/8+z/5,y/8) for x,y,z in bank])
    # Laguna de la Caldera occupies a rock basin beneath the final crest.
    at,h=site(k,25028,-45)
    centre=elevation(25028)-12.3
    water=lin(0x27617A);shore=lin(0x969391)
    rings=[]
    for radius in (0,.54,.91,1.12):
        row=[]
        for j in range(38):
            t=math.tau*j/38;rag=1+.08*math.sin(3*t)+.055*math.cos(7*t)
            x,y,_=at(25*radius*rag*math.cos(t),10*radius*rag*math.sin(t))
            row.append((x,y,centre+max(0,radius-.91)*6))
        rings.append(row)
    for i,(lo,hi) in enumerate(zip(rings,rings[1:])):
        for j in range(38):
            n=(j+1)%38;art.face((lo[j],hi[j],hi[n],lo[n]),(water if i<2 else shore,)*4)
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
