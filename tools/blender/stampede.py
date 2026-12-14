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
        fair=p['d']>11500
        verge=14.1 if downtown else 19.26 if fair else 8.6
        for a,b in ((-verge,-5.2),(5.2,verge)):
            band(a,b,.12,0xAFA89D if downtown else 0xBAAF9A if p['d']<3900 or fair else 0xC2A178)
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
        art.tube(c,r*.41,r,.231*size,shadow,ink,7)
        if 8970<d<9290 or 12554<d<12895 or 4450<d<4656:
            art.tube(at(dx*size,dy*size,z+size*.231),r,.825*r,.162*size,ink,green,7)
            art.tube(at(dx*size,dy*size,z+size*.393),.825*r,.302*r,.097*size,green,lime,7,lime)
        else:
            art.tube(at(dx*size,dy*size,z+size*.231),r,.075,.267*size,ink,lime,7)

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

def river_park(k,art,city):
    path,stone,steel,grey,bright,white,lawn,turf,earth,bark,canvas,warm=map(lin,(
        0xE2CA9D,0xA4A49A,0x2E3C48,0x4F5B62,0x9CC3BC,0xDCEDE1,
        0x98AC5B,0x789142,0x815834,0x855F37,0xFDEBD3,0xE7CDA0))
    pos=k.road.pos
    # Leave a grassy bank on either side of the channel. Sampling the course
    # keeps the riprap and footpaths on the same descent as the cycle lane.
    levels=((-157,.044,turf),(-112,.062,lawn),(-56,.091,lawn),(-49,.106,path),
            (-47.1,.128,path),(-44.5,.136,turf),(-43.2,.231,stone),
            (-41.9,-.047,0x719581),(-39.1,-.05,0x548D84),(-34,-.047,0x30858B),
            (-26,-.043,0x357982),(-19,-.041,0x4F9394),(-15,-.043,0x719B84),
            (-13.7,.173,stone),(-12.7,.233,lawn),(-11.37,.163,path),(-8.51,.13,path))
    for d in range(8740,9490,3):
        for (v,z,c),(upper,h,t) in zip(levels,levels[1:]):
            start=lin(c) if isinstance(c,int) else c
            end=lin(t) if isinstance(t,int) else t
            art.face((pos(d,v,z),pos(d+3,v,z),pos(d+3,upper,h),pos(d,upper,h)),(start,start,end,end))
        for v in (-13.76,-43.04):
            for j in range(3):
                at,h=site(k,d+j,v+k.rng.uniform(-.395,.383))
                col=k.rng.choice((stone,grey,lin(0xB4A795),lin(0xDDCAB4)))
                art.tube(at(0,0,-.134),.636,.247,k.rng.uniform(.31,.647),grey,col,5,col)
        for j in range(4):
            v=k.rng.uniform(-41,-15)
            x=d+k.rng.random()*2.4
            art.face((pos(x,v,-.028),pos(x+k.rng.uniform(.75,2.683),v,-.026),pos(x+.32,v+.071,-.028)),(bright,)*3)
    # A single through arch with hung deck and cross braces. The 34.25 m
    # span and 7.5 m clear deck come from the Alberta bridge survey.
    at,h=site(k,9105.21,-28.5)
    for v in (-17,17):
        art.box(at(0,v,-.21),(8.69,2.91,1.35),h,stone)
        for j in range(7):
            art.box(at(0,v+math.copysign(1.56+j*.416,v),.116),(7.51,.433,1.12-j*.165),h,path)
    art.box(at(0,0,.875),(7.57,34.25,.364),h,grey)
    art.box(at(0,0,1.215),(7.56,34.25,.104),h,path)
    for i in range(49):
        art.box(at(0,i*.667-16,1.315),(7.53,.034,.021),h,steel)
    for side in (-1,1):
        x=3.75*side
        for z in (1.35,1.86,2.419):
            art.box(at(x,0,z),(.138,34.35,.115),h,steel)
        for i in range(41):
            art.box(at(x,34.25*(i/40-.5),1.25),(.084,.097,1.25),h,grey)
    def arch(i,side):
        v=i/12-1
        return at(side*3.83,v*17.125,1.288+7.28*(1-v*v))
    for j in range(24):
        for side in (-1,1):
            a=arch(j,side)
            b=arch(j+1,side)
            beam(art,a,b,.362,steel)
            if j and not j%2:
                beam(art,at(3.83*side,17.125*(j/12-1),1.19),a,.114,grey)
            if j%4==0 and 4<=j<20:
                beam(art,a,arch(j+4,-side),.128,steel)
        if j%4==0 and 4<=j<=20:
            beam(art,arch(j,1),arch(j,-1),.26,steel)

    # The view from the public path looks across a circle of lodges.
    # Only canvas, exterior seams, wooden poles and smoke flaps are shown.
    def circle(t,r):
        return 9151+r*math.cos(t), -92+r*math.sin(t)
    for i in range(104):
        a=i*math.tau/104
        b=(i+1)*math.tau/104
        art.face((pos(*circle(a,37.75),.14),pos(*circle(a,40.454),.14),
                  pos(*circle(b,40.454),.14),pos(*circle(b,37.75),.14)),(path,)*4)
    for i in range(26):
        a=i*math.tau/26
        d,v=circle(a,33.33)
        at,h=site(k,d,v)
        size=(.956,1,.921,1.017)[i%4]
        def point(r,t,z):
            return at(size*r*math.cos(t+a),size*r*math.sin(t+a),z*size)
        def surface(j,z):
            radius=3.393-z*.484
            return point(radius,math.pi+j*math.tau/22,z)
        for j in range(22):
            tone=canvas if j%3 else white
            art.face((surface(j,-.161),surface(j+1,-.161),surface(j+1,6.186),surface(j,6.186)),
                     (warm,warm,tone,tone))
            if j%2==0:
                beam(art,surface(j,.114),surface(j,6.11),.034,warm)
                beam(art,surface(j,5.561),point(.935,j*math.tau/22,8.28+(i+j)%4*.19),.071,bark)
        for side in (-1,1):
            flap=(surface(0,4.83),surface(side,6.048),point(1.47,math.pi+side*.998,7.21))
            art.face(flap if side>0 else flap[::-1],(canvas,)*3)
            beam(art,surface(side,5.247),flap[2],.052,bark)
        door=(point(3.46,math.pi-.219,.036),point(3.46,math.pi+.219,.036),point(2.39,math.pi,2.28))
        art.face(door,(earth,)*3)
        beam(art,door[0],door[2],.081,canvas)
        beam(art,door[1],door[2],.081,canvas)
    for i in range(53):
        a=i*math.tau/53
        if .36<a<2.039:continue
        d,v=circle(a,k.rng.uniform(44.56,56.11))
        trees(k,art,d,v,k.rng.uniform(7.54,15.26))
    for i,d in enumerate(range(7660,11540,23)):
        for side in (-1,1):
            if (side<0 and 9050<d<9255) or (side>0 and 10430<d<10790):continue
            for n in range(2):
                x=d+n*8
                offset=(14.55+n*19+7.566*(i%4))
                if side<0 and 8720<d<9490:offset=51+n*24+6.79*(i%4)
                trees(k,art,x,side*offset,k.rng.uniform(6.51,14.46))
    for j in range(52):
        d=8980+j*6.3
        v=-109-21*math.sin(j*.473)
        if 9073<d<9216:continue
        trees(k,art,d,v,k.rng.uniform(11.35,21.13))
    at,h=site(k,9177,-186)
    picture(city,(at(164,0,-19),at(-164,0,-19),at(-164,0,76),at(164,0,76)),((0,0),(1,0),(1,1),(0,1)))

def convention_centre(k,art):
    copper,rust,amber,glass,shadow,white=map(lin,(0xAE4D33,0x713422,0xDE8B57,0x284754,0x142A2D,0xE9E3D6))
    at,h=site(k,10605,42)
    art.box(at(0,0,-3.27),(146,24,22),h,rust)
    art.box(at(0,-15,-3),(133,8,18),h,glass)
    for i in range(-25,26):
        art.box(at(i*2.55,-19.13,-3),(.122,.177,16.73),h,white)
    for i in range(56):
        x=i*2.8-78
        def canopy(a,edge,up=0):
            t=(a+78)/156
            y=-18-(9.21+6.6*math.sin(t*math.pi))*edge
            return at(a,y,5.99+.134*(78-a)+.51*math.sin(t*math.tau)+up)
        for j in range(2):
            u=x+j*1.4
            bottom=canopy(u,1)
            next=canopy(u+1.4,1)
            art.face((canopy(u,0),canopy(u+1.4,0),next,bottom),((copper if j else rust),)*4)
            for q in range(4):
                t=q*.949
                art.face((canopy(u,1,t),canopy(u+1.4,1,t),canopy(u+1.4,1,t+.949),canopy(u,1,t+.949)),
                         ((copper,rust,copper,amber)[(i+j+q*2)%4],)*4)
            beam(art,bottom,next,.204,amber)
        if i%4==0:beam(art,canopy(x,.68),at(x,-21,-2),.466,shadow)
    for n in (-1,1):
        for j in range(8):
            d=10605+n*(86+j*11)
            trees(k,art,d,13+6.21*(j%3),k.rng.uniform(8.14,11.84))

def midway(k,art,shops,tile):
    steel,cream,red,blue,rose,gold,teal,black,orange,glass=map(lin,(
        0xA2A8A8,0xFFF4DC,0xBF231E,0x326390,0xDF4482,0xFFD367,0x039891,0x262B37,0xF05917,0x455C66))
    # The saddle roof spans a circular bowl. Lift the sides above the
    # entrance and lower the centre of the eaves along the other axis.
    at,h=site(k,12802,-62)
    def roof(j,r=1,up=0):
        t=j*math.tau/64
        a=t+.71
        return at(48*r*math.cos(a),48*r*math.sin(a),29.8+13.63*r*r*math.cos(2*t)+up)
    art.tube(at(0,0,-2.77),42.8,44.36,16.63,black,steel,64,steel)
    for j in range(64):
        p=roof(j,.942,-.82)
        q=roof(j+1,.942,-.82)
        def wall(v,z):return (v[0],v[1],at(0,0,z)[2])
        art.face((wall(p,10.14),wall(q,10.14),q,p),(glass,glass,steel,steel))
        for a,z,col in ((6.54,-2.83,red),(10.13,6.54,glass)):
            art.face((wall(p,z),wall(q,z),wall(q,a),wall(p,a)),(col,)*4)
        art.face((p,q,roof(j+1,1,-1.23),roof(j,1,-1.23)),(cream,)*4)
        if j%2==0:
            beam(art,wall(p,-1.51),p,.86,cream)
        beam(art,wall(p,10.11),wall(q,10.11),.581,cream)
        beam(art,wall(p,6.411),wall(q,6.411),.387,steel)
        beam(art,wall(p,6.27),wall(p,10.162),.331,steel)
        beam(art,p,q,.636,red)
        art.face((roof(j,1,-1.23),roof(j+1,1,-1.23),roof(j+1),roof(j)),(cream,)*4)
        beam(art,roof(j,1,-.25),roof(j+1,1,-.25),.47,red)
        for m in range(7):
            a,b=m/7,(m+1)/7
            art.face((roof(j,a),roof(j,b),roof(j+1,b),roof(j+1,a)),(cream,)*4)
            if j%2==0:beam(art,roof(j,a,.04),roof(j,b,.04),.113,steel)
    art.box(at(0,46,-1.42),(27,7.29,7.21),h,red)
    art.box(at(0,47,5.79),(34,8.2,.717),h,cream)
    for i in range(7):
        art.box(at(0,52+.54*i,.141),(28,.568,.978-i*.138),h,steel)
    for i in range(-5,6):art.box(at(2.13*i,49.75,1.31),(1.76,.34,3.546),h,glass)

    # Two cables with short spans and square crossheads. Both chair lines
    # follow the same sag in StampedeGrounds.
    for d in range(12535,12776,48):
        at,h=site(k,d,9.7)
        art.tube(at(0,0,-.28),.273,.167,10.13,steel,cream,12,cream)
        art.box(at(0,-3.36,9.646),(.39,7.39,.352),h,cream)
        beam(art,at(0,0,6.976),at(0,-5.13,9.816),.213,steel)
        for v in (3.96,7.83):
            art.box(at(0,v-9.7,9.307),(1.88,.327,.31),h,black)
            if d==12775:continue
            def point(i):
                t=i/12
                return k.road.pos(d+i*4,v,9.36-1.372*4*t*(1-t))
            for i in range(12):beam(art,point(i),point(i+1),.067,black)

    # Return stations hide the chair turnarounds above the promenade.
    for d in (12535,12775):
        at,h=site(k,d,5.895)
        art.box(at(0,0,4.781),(9.943,7.427,.443),h,steel)
        art.box(at(0,0,9.566),(10.187,7.942,.658),h,cream)
        for y in (-3.63,3.63):
            art.box(at(0,y,5.124),(10.026,.226,4.535),h,teal)
            art.box(at(0,y*1.039,6.46),(8.805,.131,1.966),h,glass)
        for x in (-4.011,4.011):
            art.box(at(x,3.26,-.262),(.625,.614,5.133),h,steel)
            beam(art,at(x,3.26,3.401),at(x,-2.464,4.82),.322,cream)
        art.box(at(0,0,5.2),(.43,7.293,4.453),h,black)
    for x in (12687,12697,12707,12731,12742,12857):
        trees(k,art,x,-25.96-(x%4)*3,7.61+x%4)
    for d in (12686,12704,12713,12728,12742,12778):
        trees(k,art,d,42+(d%5),9+d%7)
    # Boarding lane and booths leave a view of the wheel from the road.
    at,h=site(k,12693,22.13)
    art.box(at(0,0,-.744),(19.6,11.52,.827),h,steel)
    art.box(at(-4.174,-3.59,.076),(3.277,2.721,2.394),h,teal)
    art.box(at(-4.174,-3.59,2.461),(3.405,2.916,.338),h,gold)
    art.box(at(-4.174,-4.97,1.112),(2.44,.087,.917),h,black)
    for n in range(4):
        art.box(at(2.104,-4.71+n*.81,.863),(6.15,.077,.103),h,cream)
        for x in (-.97,2.1,5.144):art.box(at(x,-4.71+n*.81,.053),(.093,.121,.913),h,red)

    # Food stalls on both sides of the midway.
    for i,d in enumerate(range(11515,13200,14)):
        close=12580<d<12800
        for side in (-1,1):
            if 12612<d<12665 and side<0:continue
            if 12671<d<12709 and side>0:continue
            at,h=site(k,d,side*(14.544+(i%3)*1.21))
            flavour=(i+side)%5
            tint=(red,rose,teal,blue,orange)[flavour]
            art.box(at(0,0,-.628),(7.118,6.06,4.317),h,tint)
            if close:
                # The end displays also face the approaching rider.
                if flavour==0:
                    tile(shops,[at(-3.61,b,z) for b,z in ((3.06,.0),(-3.06,.0),(-3.06,3.76),(3.06,3.76))],2,3,1)
                else:
                    art.box(at(-3.61,0,.395),(.12,5.78,2.96),h,cream)
                    art.box(at(-3.705,0,.554),(.117,5.386,2.63),h,tint)
                    for n in (-1,0,1):
                        # Gilt marquee stars, inset on the painted end panels.
                        points=[]
                        for j in range(10):
                            r=(.444 if j%2 else .848)
                            angle=j*math.tau/10
                            points.append(at(-3.813,1.654*n+r*math.sin(angle),1.793+r*math.cos(angle)))
                        for j in range(10):
                            art.face((at(-3.813,1.654*n,1.793),points[j-1],points[j]),(gold,)*3)
                    art.box(at(-3.768,0,.76),(.187,4.927,.125),h,cream)
                art.box(at(-3.694,0,3.783),(.421,6.371,.19),h,tint)
                for j in range(12):
                    art.box(at(-3.906,j*.521-2.859,3.819),(.141,.154,.132),h,gold)
            if flavour==0:
                tile(shops,[at(a,-3.136*side,z) for a,z in ((-side*3.55,-.04),(side*3.55,-.04),(side*3.55,5.327),(-side*3.55,5.327))],2,3,1)
                art.box(at(0,-2.926*side,3.58),(7.18,.308,1.774),h,cream)
                continue
            art.box(at(0,-side*3.117,.648),(6.611,.485,2.405),h,black)
            art.box(at(0,-side*3.526,.85),(7.232,.91,.224),h,cream)
            for x in (-3.205,0,3.205):
                art.box(at(x,-side*3.431,.93),(.141,.158,2.05),h,cream)
            for n in range(9):
                x=(n-4)*.799
                c=tint if n%2 else cream
                art.box(at(x,-side*3.625,2.821),(.797,1.561,.205),h,c)
                art.box(at(x,-side*4.355,2.544),(.797,.108,.353),h,c)
                if close:
                    art.box(at(x,-side*3.211,3.273),(.236,.171,.152),h,gold)
                    art.tube(at(x,-side*3.571,1.071),.125,.187,.437,tint,gold,8,cream)
            # Oversized cups and ice cream scoops rise over the stalls.
            if i%2:
                for n in range(3):
                    c=(rose,cream,gold)[n]
                    art.tube(at(0,-2,3.694+n*.661),1.395-n*.346,1.326-n*.346,.666,c,c,12,c)
                art.tube(at(0,-2,5.69),.377,.111,.535,red,red,10)
            else:
                art.tube(at(0,-2,3.483),1.001,1.308,1.957,tint,tint,14,cream)
                art.tube(at(0,-2,5.427),1.36,1.411,.229,cream,cream,14,cream)
                beam(art,at(.151,-2,5.53),at(.569,-2,6.67),.164,orange)
            for x in (-2.83,2.83):
                art.box(at(x,0,3.68),(.125,.113,2.58),h,steel)
                art.face((at(x,0,4.858),at(x+1.411,0,5.494),at(x,0,6.166)),(tint,)*3)


def scenery(k):
    art=Painted(k);shops=pictured(k,'WesternShops');crowd=pictured(k,'WhiteHats');city=pictured(k,'CalgarySkyline')
    wood,cream,red,gold,blue=map(lin,(0x986D4A,0xF4E6C9,0xB43836,0xD8AC63,0x58778D))
    def tile(m,pts,n,cols,rows):
        u=n%cols/cols;v=1-(n//cols+1)/rows
        picture(m,pts,((u+.002,v+.002),(u+1/cols-.002,v+.002),(u+1/cols-.002,v+1/rows-.002),(u+.002,v+1/rows-.002)))
    avenue(k,art,crowd,tile)
    for i,d in enumerate(range(0,13200,23)):
        urban=d<3690;fair=d>11500
        if 2650<d<3690:
            for side in (-1,1):
                at,h=site(k,d,side*(15+2*(i%4)));w=22;ht=8.8+1.6*(i%3)
                art.box(at(0,0,-.28),(w,8,ht+.26),h,wood if i%3 else cream)
                v=-side*4.03
                tile(shops,[at(a,v,z) for a,z in ((-side*w/2,0),(side*w/2,0),(side*w/2,ht),(-side*w/2,ht))],i%2,3,1)
                art.box(at(0,v,ht-.18),(w+.2,.55,.29),h,cream)
                art.box(at(0,v-side*.4,2.95),(w*.95,1.74,.17),h,(red,gold,blue)[i%3])
                if i%4==1:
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
            if not urban and not fair and not infield and not (side<0 and 8740<d<9490):
                for v in (.52,1.06):beam(art,k.road.pos(d-11.5,side*6.8,v),k.road.pos(d+11.5,side*6.8,v),.123,wood)
                for a in (-10,0,10):art.box(k.road.pos(d+a,side*6.8,.02),(.16,.16,1.28),h,wood)
            if not infield and not fair and d>2660 and i%4==0 and not 8740<d<9490:art.box(at(3,side*.6,.07),(1.62,.85,.79),h,gold)
        if 2650<d<3690 or fair or 6450<d<7300:
            for side in (-1,1):
                if 6770<d<7030:continue
                near=12585<d<12762
                for j in range(18 if near else 15 if urban or fair else 7):
                    crowdD=d+(j%8)*2.72+k.rng.uniform(-.55,.55);crowdV=side*((7.18 if near else 6.05)+(j//8)*1.09+k.rng.uniform(-.28,.28))
                    at,h=site(k,crowdD,crowdV);dx=.40;dy=-side*.38;ht=1.59+.13*((i+j)%4)
                    tile(crowd,[at(-dx,-dy,.13),at(dx,dy,.13),at(dx,dy,ht+.13),at(-dx,-dy,ht+.13)],(i*3+j+side+(j//8)*3)%8,4,2)
    foothills(k)
    paddocks(k,art)
    derby(k,art,city)
    grandstand(k,art)
    river_park(k,art,city)
    convention_centre(k,art)
    midway(k,art,shops,tile)
    campers=pictured(k,'RiverCamp')
    for i,(d,v,t) in enumerate(((155,5.98,2),(184,-5.99,0),(2267,6.4,2),(8948,-10.31,1),(9119,-10.4,1),(9138,-9.51,0),(9150,-9,1),(9202,-10.21,0))):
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
