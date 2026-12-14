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
            if side>0 and 105<d<184:continue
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
    at,h=site(k,299,29)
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
            art.face((bow(j,z),bow(j+1,z),bow(j+1,z+12),bow(j,z+12)),(tint,)*4)
            i=(j+m)%2
            beam(art,bow(j+i,z),bow(j+1-i,z+12),.52,sky)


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
            if not urban:
                for v in (.52,1.06):art.box(at(0,0,v),(22.9,.12,.14),h,wood)
                for a in (-10,0,10):art.box(at(a,0,0),(.16,.16,1.28),h,wood)
            if d>2660 and i%4==0:art.box(at(3,side*.6,.07),(1.62,.85,.79),h,gold)
        if 2650<d<3690 or midway or 6450<d<7300:
            for side in (-1,1):
                for j in range(15 if urban or midway else 7):
                    crowdD=d+(j%8)*2.72+k.rng.uniform(-.55,.55);crowdV=side*(6.05+(j//8)*1.18+k.rng.uniform(-.28,.28));
                    at,h=site(k,crowdD,crowdV);dx=.40;dy=-side*.38;ht=1.59+.13*((i+j)%4)
                    tile(crowd,[at(-dx,-dy,.13),at(dx,dy,.13),at(dx,dy,ht+.13),at(-dx,-dy,ht+.13)],(i*3+j+side)%8,4,2)
    # A half-mile dirt oval lies beside the rider; two 215 m straights connect the turns.
    at,h=site(k,4665,85)
    last=None
    for j in range(97):
        a=math.tau*j/96
        line=[at(107.5*math.tanh(math.cos(a)*8)+r*math.cos(a),r*math.sin(a),.2) for r in (48,65)]
        if last:art.face((last[0],line[0],line[1],last[1]),(dirt,)*4)
        last=line
    at,h=site(k,6944,45)
    for j in range(18):
        for row in range(8):
            art.box(at((j-8)*6.55,row*1.28,1+row*.57),(6.51,1.31,.56),h,(blue,cream,red)[(row//3)%3])
        art.box(at((j-8)*6.55,5,10.2),(6.60,16,.37),h,cream)
        beam(art,at((j-8)*6.55,8,0),at((j-8)*6.55,9.7,10.2),.22,steel)
        art.box(at((j-8)*6.55,-9,.3),(5.9,.55,1.65),h,cream)
        for q in (-2,0,2):art.box(at((j-8)*6.55+q,-9.4,.2),(.11,.13,1.79),h,steel)
    bleachers=pictured(k,'RodeoStand')
    for j in range(3):
        a=-56+j*39; b=a+39
        picture(bleachers,(at(a,-.8,1.3),at(b,-.8,1.3),at(b,7.9,9.9),at(a,7.9,9.9)),((0,0),(1,0),(1,1),(0,1)))
    # The dirt infield, chute boxes and paddock surround the track.
    art.face((at(-99,-33,.26),at(98,-33,.26),at(98,1,.26),at(-99,1,.26)),(dirt,)*4)
    for j in range(7):
        a=-22+j*6
        art.box(at(a,-16,.21),(5.5,2.2,1.54),h,cream)
        for b in (-2,0,2):art.box(at(a+b,-17.18,.28),(.13,.16,1.55),h,blue)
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
        picture(city,(at(-136,0,-6),at(136,0,-6),at(136,0,84),at(-136,0,84)),((0,0),(1,0),(1,1),(0,1)))
    return {'efforts':0}

THEME={'lay':route,'road_builder':road,'land_builder':land,'road_half_width':5.2,'terrain':{'sea':False},'land':{'mid':0xABAD76},
       'sky':[0xE3DDC5,0xCCDDE2,0x9ACBE6,0x72B4DC,0x5598D0],'haze':0xD5D4BF,'light':[0xFFE0AE,1.5],'fill':[0xCFDEEC,0xB8A181],
       'sun_altitude':.81,'sun_azimuth':-.71}
