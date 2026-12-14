"""Calgary, from the downtown parade to the Stampede Park midway."""
import math
from worldkit import Painted,lin
from iten_landmarks import site,pictured,picture
from arenberg import beam
PROFILE=[[0, 12], [400.0, 1.4303], [1200.0, -10.1091], [1600.0, -20.6788], [2500.0, -8.4606], [3700.0, -40.1697], [6200.0, 23.7697], [6600.0, 11.6], [7800.0, -5.7091], [8700.0, -0.6909], [9900.0, -32.4], [12400.0, 31.5394], [12800.0, 19.3697], [13200.0, 12.0]]

def height(d):
    if d<=0:return PROFILE[0][1]
    for (a,z),(b,h) in zip(PROFILE,PROFILE[1:]):
        if d<=b:return z+(h-z)*(d-a)/(b-a)
    return PROFILE[-1][1]

def heading(d):return .39*math.sin(d/920)+.24*math.sin(d/371)+.12*math.cos(d/185)

def route(course,theme,bc):
    stages=bc.stages(course['plan']);length=stages[-1]['to'];rows=[];x=y=0
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;h=heading(d)
        rows.append(dict(d=d,x=x,y=y,z=height(d),h=h,k=heading(d+.5)-heading(d-.5),g=100*(height(d+.5)-height(d-.5))))
        x+=bc.STEP*math.cos(heading(d+.5*bc.STEP));y+=bc.STEP*math.sin(heading(d+.5*bc.STEP))
    return rows,stages,length,sum((s['to']-s['from'])*s['level'] for s in stages)/length,1

def road(r,st,length,col,bc):
    pavement=bc.Builder('ParadeRoad','terrain');pavement.uvs=[];pavement.colours=[]
    paint=bc.Builder('ParadeMarkings','terrain');paint.colours=[]
    for i,p in enumerate(r.s[:-1]):
        picture(pavement,[r.at(i,-5.2),r.at(i+1,-5.2),r.at(i+1,5.2),r.at(i,5.2)],((0,0),(0,1),(1,1),(1,0)))
        def band(a,b,z,c):
            paint.quad(r.at(i,a,z),r.at(i+1,a,z),r.at(i+1,b,z),r.at(i,b,z));paint.colours.extend((lin(c),)*4)
        downtown = p['d'] < 2660
        verge=14.1 if downtown else 8.6
        for a,b in ((-verge,-5.2),(5.2,verge)):
            band(a,b,.12,0xAFA89D if downtown else 0xBAAF9A if p['d']<3900 else 0xC2A178)
        if downtown:
            for side in (-1,1):
                band(5.01*side,5.13*side,.017,0xEEEBDC)
                band(5.2*side,5.41*side,.133,0xD7CDBC)
                band(5.43*side,5.46*side,.132,0x766F66)
                band(9.09*side,9.29*side,.133,0x94745F)
                a,b=5.2*side,13.2*side
                def seam(v):return r.pos(p['d']+.046,v,.136)
                paint.quad(r.at(i,a,.136),r.at(i,b,.136),seam(b),seam(a))
                paint.colours.extend((lin(0x645F57),)*4)
        if p['d']<3900 and i%3==0:
            band(0.96,1.113,.026,0xEFEDDA)
            band(-1.11,-.96,.026,0xEFEDDA)
    pavement.build(col);paint.build(col)

def land(r,col,theme,bc):
    turf=bc.Builder('Prairie','terrain');turf.colours=[];last=None
    for i in range(0,len(r.s),4):
        row=[r.at(i,v,-.28+(math.sin(i*.17+v*.12)*min(abs(v)/350,1)*1.3)) for v in (-700,-200,-68,-21,0,21,68,200,700)]
        if last:
            for j in range(len(row)-1):
                turf.quad(last[j],row[j],row[j+1],last[j+1]);turf.colours.extend((lin((0xACAC78,0x9DAD71,0xBEBC8A)[j%3]),)*4)
        last=row
    return turf.build(col),lambda x,y:r.s[r.tree.find((x,y,0))[1]]['z']-.25

# Architectural details are baked into the distance-culled street. The
# course path and the surface used by the bike stay on the original grade.
def avenue(k, art, crowd, tile):
    stone, light, smoke, sill, buff, glass, deep, red, amber, black, sky, cream = map(lin, (
        0xBD9A75, 0xEEE1BE, 0x454B54, 0x856B58, 0xD1B591, 0x598598,
        0x233B4C, 0xC4262D, 0xF4BB51, 0x242831, 0x95C3D3, 0xFFF5DF))

    def palliser(d):
        # Arched cut stone, five-globe pavement lights and an iron canopy.
        at,h=site(k,d,16.6)
        art.box(at(0,0,-1),(52,8,25),h,buff)
        for z in (6.8,7.3,12.7,21,23.6):
            art.box(at(0,-4.24,z),(52,.65,.28),h,light)
        for col in range(-6,7):
            x=col*4
            art.box(at(x,-4.06,-.38),(2.43,.09,4.68),h,deep)
            for i in range(12):
                a=math.pi*i/12
                b=math.pi*(i+1)/12
                def arc(t,r): return at(x+math.cos(t)*r,-4.15,4.3+math.sin(t)*r)
                art.face((arc(a,1.22),arc(b,1.22),at(x,-4.15,4.3)),(deep,)*3)
                art.face((arc(a,1.22),arc(b,1.22),arc(b,1.63),arc(a,1.63)),((light if i%2 else buff),)*4)
            for dx in (-1.38,-.45,.45,1.38):
                art.box(at(x+dx,-4.26,-.54),(.31 if abs(dx)>1 else .085,.13,4.87),h,light)
            art.box(at(x,-4.2,4.26),(2.55,.11,.105),h,light)
            for z in (8.1,10.6,13.7,16.2,18.7,21.4):
                art.box(at(x,-4.12,z),(1.61,.16,1.82),h,glass if col%3 else deep)
                art.box(at(x,-4.23,z),(.08,.16,1.8),h,cream)
                art.box(at(x,-4.23,z),(1.87,.24,.14),h,light)
        art.box(at(0,-5.52,3.76),(12.1,3.27,.35),h,black)
        for i in range(-10,11):
            art.box(at(i*.56,-7.17,3.86),(.23,.12,.12),h,amber)
            art.box(at(i*.56,-5.52,4.12),(.49,3.22,.089),h,glass)
        for side in (-1,1):
            beam(art,at(side*5,-7,3.92),at(side*5,-4.2,7.02),.062,black)
            lamp,_=site(k,d+side*7.2,9.54)
            art.tube(lamp(0,0,.08),.138,.08,3.49,black,smoke)
            for j in range(5):
                x=.407*math.cos(j*math.pi*.5) if j else 0
                y=.407*math.sin(j*math.pi*.5) if j else 0
                z=3.42 if j else 3.91
                beam(art,lamp(0,0,2.94),lamp(x,y,z),.071,black)
                art.tube(lamp(x,y,z),.105,.24,.215,light,cream)
                art.tube(lamp(x,y,z+.215),.24,.092,.21,cream,cream,10,cream)

    palliser(145)
    for d in range(0,2660,26):
        close=d<303 or 2080<d<2380
        for side in (-1,1):
            if side>0 and (105<d<184 or 275<d<325):continue
            at,h=site(k,d,side*18.1)
            col=(d//26+side+1)%5
            wall=(stone,deep,smoke,light,buff)[col]
            view=(glass,sky,glass,deep,deep)[col]
            levels=(4,10,13,6,5)[col]
            H=levels*3+4.5
            art.box(at(0,0,-1.1),(26.15,10,H+1.1),h,wall)
            art.box(at(0,-5.13*side,0),(25.4,.32,3.58),h,deep)
            art.box(at(0,-5.45*side,3.58),(26.22,1.09,.25),h,(red,sill,cream)[col%3])
            art.box(at(0,-5.1*side,H-.27),(26.5,.74,.57),h,light)
            for j in range(levels):
                z=4.55+3*j
                art.box(at(0,-5.08*side,z),(25.43,.195,1.95),h,view)
                if close: art.box(at(0,-5.18*side,z+.42),(25.43,.09,.58),h,glass)
            for j in range(-4,5):
                art.box(at(j*2.72,-5.21*side,-.65),(.68 if col in (0,3,4) else .18,.35,H+.51),h,wall)
                if close and j%2:
                    art.box(at(j*2.72,-5.83*side,2.72),(4.95,1.72,.32),h,(red,black,amber)[col%3])
                    art.box(at(j*2.72,-6.63*side,2.62),(4.94,.17,.105),h,light)
            if col in (1,3):
                art.box(at(2,side*12,-2),(16,16,H+15),h,deep)
                for j in range(7):
                    art.box(at(-4+2*j,side*3.9,H-.4),(1.84,.29,12.91),h,glass)
        # A street crossing in glass, lifted clear of the riding corridor.
        if d in (182,702,1430,2028,2314):
            at,h=site(k,d)
            art.box(at(0,0,6.6),(4.65,29,.43),h,smoke)
            art.box(at(0,0,7.03),(4.41,29,2.43),h,glass)
            art.box(at(0,0,9.46),(4.61,29,.294),h,cream)
            for j in range(-9,10):
                art.box(at(-2.24,1.45*j,6.94),(.18,.11,2.5),h,light)
                if j%2==0:beam(art,at(-2.27,1.45*j,7.08),at(-2.27,1.45*(j+1),9.45),.091,sky)

    for i,d in enumerate(range(0,2660,13)):
        close=d<230 or 2130<d<2340
        for side in (-1,1):
            # Beside the two moving groups the barriers pull back to the kerb.
            offset=10.06 if side>0 and 2150<d<2300 else 7.69
            at,h=site(k,d,side*offset)
            art.box(at(0,0,.21),(13.04,.11,.63),h,(red,red,deep)[i%3])
            art.box(at(0,0,.88),(13.04,.094,.073),h,cream)
            art.box(at(0,0,.14),(13.04,.124,.071),h,black)
            for j in (-5,-2,1,4):
                art.box(at(j,0,.12),(.091,.21,.93),h,smoke)
                if close:
                    # Eight-point gilt studs and raised end stops.
                    for a in range(4):
                        beam(art,at(j-.224*math.cos(a*math.pi/4),-.091*side,.51-.224*math.sin(a*math.pi/4)),
                              at(j+.224*math.cos(a*math.pi/4),-.091*side,.51+.224*math.sin(a*math.pi/4)),.057,amber)
            if close and offset<9:
                for j in range(3):art.box(at(0,(1.2+j*.88)*side,-.23),(12.97,.89,.66+.431*j),h,smoke)
            for j in range(42 if close and offset<9 else 18):
                row=j//14
                along=d+(j%14-6.5)*.871+k.rng.uniform(-.164,.164)
                base=.134+(.31+.431*row if close and offset<9 else 0)
                delta=1.2+row*.88 if close and offset<9 else .612+row*.61
                pt,_=site(k,along,side*(offset+delta))
                top=base+1.56+.095*((j+i)%4)
                tile(crowd,[pt(u,v,z) for u,v,z in ((-.395,.31*side,base),(.395,-.31*side,base),(.395,-.31*side,top),(-.395,.31*side,top))],k.rng.randrange(8),4,2)
            if i%2==0 and not (2180<d<2290):
                art.tube(at(0,0,.1),.061,.045,5.4,black,smoke,8)
                for n in range(6):
                    a=n*.354
                    b=(n+1)*.354
                    def flag(x,z):return at(x,math.sin(5*x)*.125,z-.11*x)
                    art.face((flag(a,3.99),flag(b,3.99),flag(b,5.28),flag(a,5.28)),((red if n<2 or n>=4 else cream),)*4)
    # A flared concrete base, dark glazing and a white crown. Keep only
    # one tower in view instead of doubling it in the skyline texture.
    at,h=site(k,299,18)
    for low,hi,r0,r1,colour in (
        (0,11,5.1,3.04,buff),(11,66,3.04,2.52,light),(66,69,2.52,6.64,smoke),
        (69,70,6.64,7.1,red),(70,74,7.1,7.85,red),(74,75.66,7.85,7.85,deep),
        (75.66,76.79,7.85,7.84,red),(76.79,77.19,7.84,7.2,cream),
        (77.19,79.65,7.2,4.36,cream),(79.65,80.2,4.36,1.15,smoke),
        (80.2,83,1.15,.65,black),(83,90,.18,.12,light)):
        art.tube(at(0,0,low),r0,r1,hi-low,colour,colour,36,colour)
    for j in range(36):
        x,y=math.cos(j*math.tau/36),math.sin(j*math.tau/36)
        beam(art,at(7.13*x,7.13*y,70.07),at(7.81*x,7.81*y,73.96),.116,smoke)
        beam(art,at(7.86*x,7.86*y,74),at(7.86*x,7.86*y,75.69),.083,cream)
        beam(art,at(6.47*x,6.47*y,77.92),at(5.64*x,5.64*y,78.89),.35,smoke)
    # The curved glass facade of the Bow carries a six-storey diagonal grid.
    at,h=site(k,395,-60)
    def bow(n,z):
        a=(n-5)*.128
        return at(-48*math.cos(a),48*math.sin(a),z)
    for j in range(10):
        for m in range(9):
            z=12*m
            tint=(deep,glass,smoke,glass)[(j+m//5)%4]
            art.face((bow(j,z),bow(j,z+12),bow(j+1,z+12),bow(j+1,z)),(tint,)*4)
            i=(j+m)%2
            beam(art,bow(j+i,z),bow(j+1-i,z+12),.52,sky)


def derby(k,art,city):
    cream,steel,post,blue,red,canvas,dark,black,sand,turf,hedge,glow=map(lin,(
        0xFFF2DB,0x80848B,0xFAF6EA,0x557F91,0xA43728,0xE1DED4,
        0x263946,0x252930,0xBA8F67,0x6C913F,0x475735,0xFFEEA5))

    # Follow the local grade through both straights and around the bends.
    # A straight, flat strip cuts through the hillside behind the horses.
    def oval(q,r,z):
        straight=214
        centre=4540
        if q<80:
            d=centre-straight/2+straight*q/80
            v=76-r
        elif q<152:
            a=math.pi*(q-80)/72
            d=centre+straight/2+r*math.sin(a)
            v=76-r*math.cos(a)
        elif q<232:
            d=centre+straight/2-straight*(q-152)/80
            v=76+r
        else:
            a=math.pi*(q-232)/72
            d=centre-straight/2-r*math.sin(a)
            v=76+r*math.cos(a)
        return k.road.pos(d,v,z)

    strips=(49,50.7,53,53.36,57,59.2,59.42,61.56,62.02,63.98,64.22,66.3,66.77,68.8)
    tones=(0xCEB697,0x976E4E,0xB48963,0x995F3D,0x9A6343,0x855939,
           0x945E3B,0xB07B52,0x925533,0x74432B,0x9D6944,0xAE7B51,0xC59E73)
    for q in range(304):
        def run(a,b,z,ink):
            art.face((oval(q,a,z),oval(q,b,z),oval(q+1,b,z),oval(q+1,a,z)),(ink,)*4)
        for a,b,c in zip(strips,strips[1:],tones):
            run(a,b,.158,lin(c))
        run(45,49,.157,turf)
        for r,top in ((49.12,1.31),(68.49,.96)):
            p=oval(q,r,top)
            beam(art,p,oval(q+1,r,top),.094,post)
            if q>80 and q%2:continue
            direction=1 if r>55 else -1
            bend=oval(q,r+.234*direction,top-.26)
            beam(art,p,bend,.092,post)
            beam(art,bend,oval(q,r+.234*direction,.15),.089,cream)
        if q%2==0:
            beam(art,oval(q,46.99,.396),oval(q+2,46.99,.396),.986,hedge)
    for _ in range(990):
        d=4540+k.rng.uniform(-57,67)
        v=k.rng.uniform(7.81,25.72)
        w=k.rng.uniform(.009,.121)
        rake=k.rng.uniform(.084,.787)
        art.face((k.road.pos(d,v,.166),k.road.pos(d+rake,v,.166),k.road.pos(d,v+w,.166)),
                 (k.rng.choice((sand,lin(0x75482B),lin(0x995431))),)*3)

    # Marker with a lantern cap beside the inside rail.
    for d in (4464,4528,4604):
        at,h=site(k,d,31)
        for i in range(11):
            art.tube(at(0,0,.128+.408*i),.291,.291,.411,red if i%2 else cream,red if i%2 else cream)
        art.tube(at(0,0,4.61),.442,.014,.573,post,cream,16,post)
        art.box(at(0,0,.156),(1.15,1.15,.24),h,dark)

    # Western Event Centre. The red stepped front sits beneath a shallow
    # barrel vault. The observation gallery cantilevers over the entrance.
    at,h=site(k,4551,64)
    art.box(at(0,0,-1.71),(73,31,12.56),h,red)
    art.box(at(0,-16.224,-1.29),(78,5.16,7.25),h,red)
    art.box(at(0,-18.9,.112),(73,.51,3.91),h,dark)
    art.box(at(0,-19.41,4.01),(76,2.32,.41),h,black)
    art.box(at(0,-15.76,7.62),(66,.65,1.87),h,blue)
    for i in range(-11,12):
        art.box(at(i*2.87,-16.13,7.59),(.121,.231,1.92),h,steel)
        art.box(at(i*3.13,-19.25,-1.56),(.35,.48,5.63),h,canvas)
    for i in range(-12,12):
        x=3.0417*i
        y=x+3.0417
        def top(u):return 14.778-.00311*u*u
        left=at(x,-15.61,top(x))
        right=at(y,-15.61,top(y))
        art.face((at(x,-15.61,10.72),at(y,-15.61,10.72),right,left),(canvas,)*4)
        art.face((left,right,at(y,16,top(y)),at(x,16,top(x))),(post,)*4)
        beam(art,left,right,.321,steel)
        beam(art,left,at(x,16,top(x)),.111,steel)
    for d in (4460,4521,4603,4659):
        at,h=site(k,d,49)
        art.tube(at(0,0,-.29),.242,.149,19.05,dark,steel,8)
        art.box(at(0,0,18.36),(5.25,.53,1.53),h,dark)
        for j in range(7):
            for z in (18.49,19.14):
                art.box(at(.703*(j-3),-.304,z),(.59,.136,.541),h,glow)

    # The skyline rises above the roof, well outside the track.
    for d in (4461,4471,4480,4488,4605,4613,4623,4633,4649,4656,4668):
        trees(k,art,d,51+(d%5),11.21+d%4)
    at,h=site(k,4540,160)
    picture(city,(at(-164,0,-18),at(215,0,-18),at(215,0,94),at(-164,0,94)),((0,0),(1,0),(1,1),(0,1)))

def grandstand(k,art):
    stand=pictured(k,'RodeoStand')
    deck,steel,glass,red,brown,cream,dirt,blue,dark,grey,lamp=map(lin,(
        0xC9B38D,0x81858C,0x537080,0xB32924,0x996341,0xF7F3E9,
        0xAC815F,0x458094,0x1F2631,0x545966,0xFFE6A1))

    # Loose earth and two sweeps of hoof prints on the infield.
    for d in range(6800,7020,4):
        for v,c in ((7.28,dirt),(32,brown)):
            y=32 if v<10 else 55
            art.face((k.road.pos(d,v,.158),k.road.pos(d+4,v,.158),k.road.pos(d+4,y,.158),k.road.pos(d,y,.158)),(c,)*4)
    for i in range(2):
        for j in range(240):
            a=j*math.pi/120
            x=6923+34*math.cos(a)
            y=21+7*math.sin(a)+i*1.15+k.rng.uniform(-.101,.101)
            at,h=site(k,x,y)
            art.face((at(0,0,.175),at(.18,-.066,.175),at(.216,.05,.175),at(.077,.09,.175)),(brown,)*4)

    # Two tiers separated by a glass gallery. Crop the existing atlas below
    # its own roof, so only the modelled concrete scallops cast a silhouette.
    at,h=site(k,6917,43)
    for j in range(-2,2):
        a,b=j*40.58,(j+1)*40.58
        mid=(a+b)*.5
        art.box(at(mid,13.5,-2.1),(40.56,5.5,23.08),h,dark)
        for v,z,V,Z,u,w,c in ((-4,1,4,7.97,.01,.501,grey),(2.24,11.35,10.43,19.066,.404,.719,dark)):
            picture(stand,(at(a,v,z),at(b,v,z),at(b,V,Z),at(a,V,Z)),((.002,u),(.998,u),(.998,w),(.002,w)))
            art.box(at(mid,v+.47,z-.67),(40.55,1.152,.669),h,c)
            art.box(at(mid,v-.32,z+.079),(40.56,.148,.108),h,cream)
            for x in (a+.17,a+12.77,a+20.59,a+32.79):
                beam(art,at(x,v,z-.266),at(x,V,Z-.245),.377,deck)
                beam(art,at(x,v,z),at(x,v,z+.851),.085,steel)
        art.box(at(mid,3.04,7.76),(40.57,5.35,.587),h,deck)
        art.box(at(mid,3.04,8.34),(40.57,5.06,1.85),h,glass)
        art.box(at(mid,3.04,10.18),(40.57,5.63,.559),h,deck)
        art.box(at(mid,.088,7.73),(9.472,.221,.6),h,red)
        for q in range(16):
            art.box(at(a+q*2.54,.42,8.27),(.108,.229,2.032),h,steel)
            art.box(at(a+q*2.54,.384,9.711),(2.414,.158,.247),h,blue)
        for q in range(5):
            x=a+q*8.116
            art.box(at(x,11.12,-2),(.445,.685,22.6),h,steel)
            beam(art,at(x,10.88,17.45),at(x,-2.63,21.29),.33,grey)
            for m in range(8):
                def arch(j,y):
                    t=j/8
                    return at(x+8.116*t,y,20.578+math.sin(t*math.pi)*.816-y*.033)
                p=arch(m,-5)
                e=arch(m+1,-5)
                art.face((p,arch(m,13),arch(m+1,13),e),(deck,)*4)
                art.face((p,e,at(x+8.116*(m+1)/8,-5,21.93),at(x+8.116*m/8,-5,21.93)),(cream,)*4)
            art.box(at(x+4.058,4,21.92),(8.117,18,.134),h,steel)
            art.box(at(x+4.058,-3.62,20.255),(1.014,1.52,.669),h,grey)
            art.box(at(x+4.058,-4.414,20.38),(.833,.165,.411),h,lamp)
    # Projecting press booth under the central roof.
    art.box(at(0,3.27,16.66),(17.99,7,3.41),h,grey)
    art.box(at(0,-.251,17.17),(17.37,.355,1.95),h,dark)
    for q in range(-8,9):
        art.box(at(q,-.499,17.141),(.125,.144,1.99),h,deck)
    for z in (16.97,19.08):
        art.box(at(0,-.51,z),(17.66,.227,.192),h,cream)
    # Chute numbers cut from straight battens match the red saddle cloths.
    digits=('bc','abged','abgcd','fgbc','afgcd','afgecd','abc','abcdefg')
    bars={'a':(0,.41),'b':(.209,.203),'c':(.209,-.203),'d':(0,-.41),
          'e':(-.209,-.203),'f':(-.209,.203),'g':(0,0)}
    for j in range(8):
        d=6917+(j-3.5)*5.866
        at,h=site(k,d,31.78)
        art.box(at(0,0,.149),(5.69,1.781,1.848),h,cream)
        for t in range(4):
            art.box(at(0,-.932,.474+t*.371),(5.33,.14,.137),h,steel)
        for x in (-2.753,-1.714,1.714,2.753):
            art.box(at(x,-1.012,.16),(.178,.21,1.965),h,cream)
        art.box(at(0,-1.003,.81),(1.328,.227,1.262),h,red)
        for glyph in digits[j]:
            x,z=bars[glyph]
            horizontal=glyph in 'adg'
            art.box(at(x,-1.135,1.419+z-(.043 if horizontal else .194)),
                    (.458 if horizontal else .103,.083,.095 if horizontal else .39),h,cream)
    for d in (6825,6831,6836,6843,6997,7005,7013,7021):
        trees(k,art,d,27+d%5,7.55+d%6)
    for d in (6857,6977):
        at,h=site(k,d,29)
        for x in (-3,3):
            art.box(at(x,0,-.266),(.505,.555,8.6),h,steel)
        art.box(at(0,0,4.466),(10.36,1.514,6.926),h,dark)
        art.box(at(0,-.812,4.6),(10.12,.18,.779),h,red)
        picture(stand,(at(-4.942,-.817,5.5),at(4.942,-.817,5.5),at(4.942,-.817,11.131),at(-4.942,-.817,11.131)),((0,.04),(.43,.04),(.43,.73),(0,.73)))

def foothills(k):
    # A single, distant western horizon. Its lower and bluer eastern
    # foothills are in front of the thin snow break on the skyline.
    peak=Painted(k,'peaks')
    haze,ridge,ice,shadow,dusk=map(lin,(0xD3C9AB,0x929CAA,0xE8E9E6,0x768DA7,0xB1B7B4))
    for band in range(2):
        last=None
        for i in range(176):
            x=-2100+i*97
            y=-1690+band*398+93*math.sin(i*.332)
            high=158+39*math.cos(i*.411)+18*math.sin(i*.713)+k.rng.uniform(-28,41)
            low=43+8*math.sin(i*.515)+k.rng.uniform(-7,11)
            edge=high if not band else low
            line=[(x,y,-146),(x-23,y+47,edge*.53),(x+19,y,edge*k.rng.uniform(.776,.986)),(x,y,edge)]
            if last:
                for a,c in enumerate([haze,(ridge if i%3 else shadow) if not band else dusk,ice if not band and high>154 else dusk]):
                    peak.face((line[a],last[a],last[a+1],line[a+1]),(c,c,c,c))
            last=line

def trees(k,art,d,v,size):
    at,h=site(k,d,v)
    bark,shadow,lime,green,olive=map(lin,(0x655446,0x345330,0x9DA844,0x768F32,0x547134))
    art.tube(at(0,0,-.57),size*.027,size*.015,size*.622,bark,bark,6)
    for i in range(4):
        a=i*math.tau/3+.7
        dx,dy=(math.cos(a)*.12,math.sin(a)*.12) if i<3 else (0,0)
        z=(.309+i*.056)*size
        r=k.rng.uniform(.132,.186)*size
        ink=k.rng.choice((olive,green,lime))
        c=at(dx*size,dy*size,z)
        art.tube(c,r*.41,r,.231*size,shadow,ink,6)
        art.tube(at(dx*size,dy*size,z+size*.231),r,.075,.267*size,ink,lime,6)

def paddocks(k,art):
    red,paint,steel,timber,chalk,door=map(lin,(0x9B342F,0xD2AA6B,0x626268,0x775037,0xFFEFDC,0x3C3941))
    for i,d in enumerate(range(3766,7610,123)):
        side=1 if i%2 else -1
        if 4280<d<4785 or 6710<d<7090:continue
        offset=side*(22+5*(i%4))
        at,h=site(k,d,offset)
        for n in range(-2,3):
            trees(k,art,d+29*n+42,-side*(47+12*(n%3)),k.rng.uniform(6.5,14.21))
        if i%3==0:continue
        art.box(at(0,0,-1.03),(43,14,5.98),h,red if i%3==1 else paint)
        art.roof(at(0,0,4.89),44,15.1,3.63,h,steel)
        for n in range(-3,4):
            x=5.66*n
            art.box(at(x,-side*7.11,-.39),(4.3,.296,4.523),h,door)
            art.box(at(x,-side*7.32,4.061),(4.85,.196,.235),h,chalk)
            for s in (-1,1):art.box(at(x+s*2.127,-side*7.31,-.579),(.18,.249,4.88),h,chalk)
            if (i+n)%3:
                art.box(at(x,-side*7.345,-.43),(4.072,.249,2.56),h,timber)
                for t in (-1,1):beam(art,at(x+1.96*t,-side*7.52,.122),at(x-1.96*t,-side*7.52,2.059),.121,chalk)
        for row in range(4):
            x=row*4.67+26
            for z in (.47,1.041,1.553):art.box(at(x,0,z),(4.782,.159,.171),h,timber)
            art.box(at(x+2.33,0,-.973),(.18,.18,2.812),h,chalk)
            art.tube(at(x,side*2,-.93),1.011,1.011,2.21,paint,paint,10,paint)
        for n in (-26,34,44):trees(k,art,d+n,offset-side*9,k.rng.uniform(6.33,10.82))

def scenery(k):
    art=Painted(k);shops=pictured(k,'WesternShops');crowd=pictured(k,'WhiteHats');city=pictured(k,'CalgarySkyline')
    wood,steel,cream,red,gold,blue,dirt=map(lin,(0x986D4A,0x92999D,0xF4E6C9,0xB43836,0xD8AC63,0x58778D,0xAB7752))
    def tile(m,pts,n,cols,rows):
        u=n%cols/cols;v=1-(n//cols+1)/rows
        picture(m,pts,((u+.002,v+.002),(u+1/cols-.002,v+.002),(u+1/cols-.002,v+1/rows-.002),(u+.002,v+1/rows-.002)))
    avenue(k,art,crowd,tile)
    for i,d in enumerate(range(0,13200,23)):
        urban=d<3690;midway=d>11500
        if 2650<d<3690 or midway:
            for side in (-1,1):
                at,h=site(k,d,side*(15+2*(i%4)));w=22 if urban else 13.5;ht=(8.8+1.6*(i%3)) if urban else 4.6
                art.box(at(0,0,-.28),(w,8,ht+.26),h,wood if i%3 else cream)
                v=-side*4.03
                tile(shops,[at(a,v,z) for a,z in ((-side*w/2,0),(side*w/2,0),(side*w/2,ht),(-side*w/2,ht))],i%2 if urban else 2,3,1)
                art.box(at(0,v,ht-.18),(w+.2,.55,.29),h,cream)
                art.box(at(0,v-side*.4,2.95),(w*.95,1.74,.17),h,(red,gold,blue)[i%3])
                if urban and i%4==1:
                    for start in (-7,0,7):art.box(at(start,5,ht-.3),(6.8,9,5.1+((i+start)%6)*1.8),h,blue)
            if i%2==0:
                at,h=site(k,d,0)
                for j in range(11):
                    v=-9+j*1.7;z=6.3+.012*v*v
                    beam(art,at(0,v,z),at(0,v+1.7,6.3+.012*(v+1.7)**2),.026,wood)
                    art.face([at(0,v,z),at(0,v+.83,z),at(.04,v+.42,z-.63)],((red,cream,blue)[j%3],)*3)
        for side in (-1,1):
            at,h=site(k,d,side*6.8)
            infield=side>0 and (4350<d<4730 or 6790<d<7030)
            if not urban and not infield:
                for v in (.52,1.06):art.box(at(0,0,v),(22.9,.12,.14),h,wood)
                for a in (-10,0,10):art.box(at(a,0,0),(.16,.16,1.28),h,wood)
            if not infield and d>2660 and i%4==0:art.box(at(3,side*.6,.07),(1.62,.85,.79),h,gold)
        if 2650<d<3690 or midway or 6450<d<7300:
            for side in (-1,1):
                if 6770<d<7030:continue
                for j in range(15 if urban or midway else 7):
                    crowdD=d+(j%8)*2.72+k.rng.uniform(-.55,.55);crowdV=side*(6.05+(j//8)*1.18+k.rng.uniform(-.28,.28));
                    at,h=site(k,crowdD,crowdV);dx=.40;dy=-side*.38;ht=1.59+.13*((i+j)%4)
                    tile(crowd,[at(-dx,-dy,.13),at(dx,dy,.13),at(dx,dy,ht+.13),at(-dx,-dy,ht+.13)],(i*3+j+side)%8,4,2)
    foothills(k)
    paddocks(k,art)
    derby(k,art,city)
    grandstand(k,art)
    for i,d in enumerate(range(8750,9520,24)):
        at,h=site(k,d,-(13+(i%3)*13))
        art.tube(at(0,0,0),3.3,.19,5.9,cream,gold,14)
        for j in range(4):
            a=j*math.pi*.5;beam(art,at(3.24*math.cos(a),3.24*math.sin(a),0),at(-.5*math.cos(a),-.5*math.sin(a),6.79),.065,wood)
        art.face((at(-.78,.2,.03),at(.78,.2,.03),at(0,-2.34,2.25)),(wood,)*3)
    campers=pictured(k,'RiverCamp')
    for i,(d,v,t) in enumerate(((155,5.98,2),(184,-5.99,0),(2267,6.4,2),(8948,-12,1),(9119,-11.4,1),(9138,-15,0),(9150,-9,1),(9202,-13,0))):
        at,h=site(k,d,v);w=1.35 if t==1 else 3.55;ht=1.84 if t==1 else 3.3
        dx=.36*w;dy=.32*w
        tile(campers,[at(-dx,-dy,.10),at(dx,dy,.10),at(dx,dy,ht),at(-dx,-dy,ht)],t,3,1)
    # A background on the verge never cuts across the bike path.
    for d,lane in ((2407,106),(6982,159),(12752,142)):
        at,h=site(k,d,lane)
        picture(city,(at(-136,0,-18),at(136,0,-18),at(136,0,84),at(-136,0,84)),((0,0),(1,0),(1,1),(0,1)))
    return {'efforts':0}

THEME={'lay':route,'road_builder':road,'land_builder':land,'road_half_width':5.2,'terrain':{'sea':False},'land':{'mid':0xABAD76},
       'sky':[0xE3DDC5,0xCCDDE2,0x9ACBE6,0x72B4DC,0x5598D0],'haze':0xD5D4BF,'light':[0xFFE0AE,1.5],'fill':[0xCFDEEC,0xB8A181],
       'sun_altitude':.81,'sun_azimuth':-.71}
