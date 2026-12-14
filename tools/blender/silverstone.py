"""Hamilton Straight, the Wing and the GP circuit, compressed to Flat Out Efforts."""
from bisect import bisect_right
from pathlib import Path
import math
import random
import json
from mathutils import Vector
from worldkit import Painted,lin
from iten_landmarks import pictured,picture,site
from arenberg import beam

LAP=5543.75
PROFILE=((0,151),(520,149),(1220,151),(1770,148),(2440,150),(3300,147),(3830,146),(4630,152),(4970,150),(5250,148),(LAP,151))

def elevation(d):
    t=d%LAP
    for (a,h),(b,v) in zip(PROFILE,PROFILE[1:]):
        if t<=b:return h+(v-h)*(t-a)/(b-a)

def route(course,theme,bc):
    data=json.loads(Path(__file__).with_name('courses').joinpath('silverstone-line.geojson').read_text())
    coords=data['features'][0]['geometry']['coordinates'];origin=coords[70]
    raw=[((x-origin[0])*68550,(y-origin[1])*111195) for x,y in coords]
    stations=[0.]
    for a,b in zip(raw,raw[1:]):stations.append(stations[-1]+math.dist(a,b))
    scale=LAP/stations[-1]
    def sample(d):
        t=(d/scale+3120)%stations[-1];i=bisect_right(stations,t)-1
        f=(t-stations[i])/(stations[i+1]-stations[i]);return tuple((a+f*(b-a))*scale for a,b in zip(raw[i],raw[i+1]))
    def pos(d):
        # Preserve the straights. Smooth the surveyed vertices over a tyre-width at normal bends.
        a,b,c=sample(d-5),sample(d),sample(d+5);return tuple((u+2*v+w)/4 for u,v,w in zip(a,b,c))
    def heading(d):
        a,b=pos(d-2),pos(d+2);return math.atan2(b[1]-a[1],b[0]-a[0])
    st=bc.stages(course['plan']);length=st[-1]['to'];rows=[]
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;x,y=pos(d)
        rows.append(dict(d=d,x=x,y=y,z=elevation(d),h=heading(d),g=100*(elevation(d+.5)-elevation(d-.5)),k=math.sin(heading(d+1)-heading(d-1))/2))
    return rows,st,length,sum((s['to']-s['from'])*s['level'] for s in st)/length,1

def road(r,st,length,col,bc):
    track=bc.Builder('CircuitAsphalt','terrain');track.colours=[];track.uvs=[]
    edge=bc.Builder('PaintAndRunoff','terrain');edge.colours=[]
    def band(i,a,b,c,lift):
        edge.quad(r.at(i,a,lift),r.at(i+1,a,lift),r.at(i+1,b,lift),r.at(i,b,lift));edge.colours.extend((lin(c),)*4)
    def lane(i):
        # Ease the rubber track across the asphalt before each apex. The two
        # faces at each seam share exactly the same coordinates and shade.
        j=i+3
        bend=math.sin(r.s[j+7]['h']-r.s[j-7]['h'])/(14*bc.STEP)
        x=3.75*math.tanh(bend*135)
        return ((-8,1.),(x-1.64,.97),(x-.95,.69),(x-.5,.84),
                (x+.5,.84),(x+.95,.69),(x+1.64,.97),(8,1.))
    for i,p in enumerate(r.s[:-1]):
        if p['d']<0 or p['d']>=LAP:continue
        j=min(i+3,len(r.s)-1)
        # Survey vertices along an apex are tens of metres apart. Average the approaching
        # change of direction so a kerb and gravel trap remain continuous between them.
        bend=math.sin(r.s[min(j+7,len(r.s)-1)]['h']-r.s[max(0,j-7)]['h'])/(14*bc.STEP)
        d=p['d']
        if d < 218 or d >= 5440:
            band(i,-27.4,-17.9,0xAFB4B7,.007)
            band(i,-17.9,-16.9,0x3980AC,.048)
            band(i,-16.9,-8.03,0x606B73,.01)
            band(i,-14.67,-14.43,0xF3F6F2,.046)
            band(i,-8.63,-8.03,0xC03442,.049)
            band(i,-8.82,-8.63,0xF2EBDA,.049)
        if 1375<=d<1524:
            band(i,-24,-8.04,0x7C878C,.013)
            band(i,-10.02,-9.77,0xFBECBD,.046)
            band(i,-9.17,-8.04,0xB32E38,.044)
        if 4032<=d<4504 or 425<=d<1335 or 1952<=d<2792:
            for side in (-1,1):
                for strip in range(4):
                    start=8.04+strip*2.86
                    band(i,*sorted((side*start,side*(start+2.86))),0x73974E if strip%2 else 0x80A456,.027)
        # The entry and exit strips extend beyond the geometric turn, as at Becketts and Stowe.
        zones=((3150,3350,-1),(3360,3490,1),(3490,3595,-1),(3595,3740,1),(3740,3835,-1),
               (4580,4770,-1),(4770,4920,1),(5420,5510,1))
        kerb_side=next((side for start,end,side in zones if start<=d<end),0)
        lo,hi=lane(i),lane(i+1)
        for j in range(len(lo)-1):
            corners=((i,*lo[j]),(i+1,*hi[j]),(i+1,*hi[j+1]),(i,*lo[j+1]))
            picture(track,[r.at(index,x) for index,x,_ in corners],((0,0),(1,0),(1,1),(0,1)))
            track.colours[-4:]=[(v*.91,v*.95,v,1) for _,_,v in corners]
        for side in (-1,1):
            def ribbon(a,b,c,h=.035):band(i,*sorted((side*a,side*b)),c,h)
            ribbon(7.78,8.03,0xEFEBE0)
            if d>=5440 and side==-1:continue  # Paved pit entrance.
            if kerb_side or abs(bend)>.0016:
                if side==(kerb_side or (1 if bend>0 else -1)):
                    ribbon(7.93,10.28,0xBA2C3D if i%2 else 0xF2EEE4,.085)
                    ribbon(10.28,13.7,0x4A8C70)
                else:
                    ribbon(8.1,13.3,0x596664)
                    ribbon(13.4,36,0xB2A79A)
    track.build(col);edge.build(col)

def land(r,col,theme,bc):
    b=bc.Builder('AirfieldGrass','terrain');b.colours=[]
    # A single terrain mesh covers the airfield. Outfield at one corner cannot cover a neighbouring racing surface.
    size=18
    points={}
    for p in r.s[::4]:
        if not 0<=p['d']<=LAP:continue
        ix,iy=math.floor(p['x']/size),math.floor(p['y']/size)
        for i in range(ix-9,ix+10):
            for j in range(iy-9,iy+10):points[(i,j)]=None
    for i,j in points:
        x,y=i*size,j*size
        near=r.tree.find_n((x,y,0),20)
        z=min(r.s[n]['z'] for _,n,_ in near)-.72
        points[(i,j)]=b.v((x,y,z))
    for i,j in points:
        coords=((i,j),(i+1,j),(i+1,j+1),(i,j+1))
        if all(q in points for q in coords):
            b.faces.append(tuple(points[q] for q in coords))
            for a,c in coords:
                tone=.94+.055*math.sin(a*.54+c*.09)+.035*math.cos(c*.42)
                b.colours.append(tuple(v*tone for v in lin(0x879B63)[:3])+(1,))
    return b.build(col),lambda x,y:r.s[r.tree.find((x,y,0))[1]]['z']-.4

def sheet(art,points,tint):
    """Two-sided fabric, glazing, or the underside of a deck."""
    # Separate the two sides. Coincident reverse faces collapse when the
    # course builder welds vertices, leaving the canopy invisible from below.
    a,b,c=map(Vector,points[:3])
    n=(b-a).cross(c-a).normalized()*.017
    art.face([tuple(Vector(p)+n) for p in points],(tint,)*len(points))
    art.face([tuple(Vector(p)-n) for p in reversed(points)],(tint,)*len(points))


def garage_number(art,at,h,u,number):
    # Seven stroke labels on the fascia. The driver looks towards local -Y.
    white=lin(0xFBFAE9)
    digits=('abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg')
    strokes=((0,.48,.59,.115),(.29,.24,.11,.46),(.29,-.24,.11,.46),
             (0,-.48,.59,.115),(-.29,-.24,.11,.46),(-.29,.24,.11,.46),(0,0,.59,.115))
    for n,digit in enumerate(f'{number:02d}'):
        for key in digits[int(digit)]:
            x,z,width,height=strokes[ord(key)-97]
            art.box(at(u+.445-n*.89-x,11.67,5.76+z-height/2),(width,.07,height),h,white)


def trainer_apron(k,art):
    # The three axle centres align with SilverstoneTrack.addTrainers. The front
    # rests on a small chock and the back sits on an A-frame beside the roller.
    steel,slate,scarlet,cream=map(lin,(0x97AAB7,0x1B2631,0xE3362F,0xF1F0E7))
    for i in range(3):
        at,h=site(k,103.5+i*3,-10.35)
        art.box(at(0,0,.069),(1.7,2.12,.035),h,slate)
        art.box(at(0,.5,.104),(.19,.36,.046),h,steel)
        art.box(at(0,-.72,.11),(.32,.19,.125),h,steel)
        for side in (-1,1):
            x=side*.189
            for y in (-.92,-.12):
                beam(art,at(x*1.7,y,.125),at(x,-.5,.49),.048,scarlet)
            beam(art,at(0,-.5,.49),at(x,-.5,.49),.059,steel)
        for v in (-.92,-.12):beam(art,at(-.4,v,.13),at(.4,v,.13),.06,steel)
    # A peaked service tent, open on the rider side.
    at,h=site(k,106.5,-11.15)
    for u in (-4.8,0,4.8):
        for v in (-1.82,1.82):
            art.box(at(u,v,0),(.085,.085,2.62),h,steel)
            beam(art,at(u,v,2.57),at(u,0,3.34),.07,slate)
    for v in (-1.82,1.82):
        sheet(art,[at(u,w,z) for u,w,z in [(-4.88,v,2.6),(4.88,v,2.6),(4.88,0,3.34),(-4.88,0,3.34)]],cream)
        art.box(at(0,v,2.35),(9.78,.09,.27),h,scarlet)
    for x in (-4.82,4.82):
        art.box(at(x,0,2.35),(.08,3.64,.27),h,slate)
        sheet(art,[at(x,-1.82,2.6),at(x,0,3.34),at(x,1.82,2.6)],cream)
    for i in range(5):
        art.box(at(-4.83,1.44-i*.72,2.36),(.09,.7,.245),h,cream if i%2 else slate)


def sky_bridge(k,art):
    """Low angled glass, steel Warren truss and the hotel terrace."""
    white,steel,navy,glass,red=map(lin,(0xE7EAEC,0x8EA1AB,0x182E40,0x7299B5,0xD3293C))
    at,h=site(k,151)
    for v in (-20,20):
        art.box(at(0,v,-1),(2.75,1.38,11.4),h,steel)
        for side in (-1,1):beam(art,at(0,v,6.3),at(0,v+side*4.8,10.2),.82,navy)
    for z in (10,14.3):
        art.box(at(0,1,z),(4.9,52,.38),h,navy)
        sheet(art,[at(u,v,z) for u,v in [(-2.45,-25),(2.45,-25),(2.45,27),(-2.45,27)]],steel)
    art.box(at(0,1,10.3),(4.14,52,4.1),h,glass)
    for x in (-2.22,2.22):
        art.box(at(x,1,10.4),(.16,52,.67),h,navy)
        art.box(at(x,1,11.12),(.15,52,.09),h,white)
        for i in range(13):
            y=i*4-25
            lo,hi=(10.45,14.36) if i%2 else (14.36,10.45)
            beam(art,at(x,y,lo),at(x,y+4,hi),.24,white)
            for v in (y,y+2):art.box(at(x,v,10.4),(.085,.08,3.92),h,navy)
    # The terrace steps out beyond the dark glass curtain wall.
    at,h=site(k,150,39)
    art.box(at(0,0,-1),(119,21,19),h,navy)
    for floor in range(5):
        z=floor*3.55+.74
        art.box(at(0,-10.6,z),(119.5,3.2,.28),h,white)
        art.box(at(0,-10.66,z+.32),(118.88,.23,2.97),h,glass)
        for u in range(-58,59,4):
            art.box(at(u,-10.94,z+.31),(.23,.72,3.36),h,navy)
        for dz in (.8,1.26):art.box(at(0,-12.12,z+dz),(119,.08,.09),h,steel)
    art.box(at(0,-9.6,18.42),(121,7,.48),h,white)
    for u in range(-58,59,6):
        art.box(at(u,-11,15),(.19,.21,3.44),h,navy)
    # Real track lights have five stacks of circular lenses on a black frame.
    at,h=site(k,145)
    for v in (-14,14):
        for u in (-.58,.58):art.box(at(u,v,-.7),(.23,.41,8.8),h,steel)
        beam(art,at(.55,v,4),at(-.55,v,7.1),.16,navy)
    art.box(at(0,0,7.68),(1.38,29,1.12),h,navy)
    art.box(at(-.73,0,8.53),(.07,29,.16),h,red)
    art.box(at(-.73,0,7.75),(.07,29,.1),h,white)
    for i in range(-2,3):
        v=i*.91
        art.box(at(-.1,v,5.52),(.54,.77,2.18),h,navy)
        for j in range(3):
            centre=6.0+j*.636
            rim=[at(-.39,v+.263*math.cos(j*math.pi/6),centre+.263*math.sin(j*math.pi/6)) for j in range(12)]
            sheet(art,rim,lin(0x9A3340 if j<2 else 0x506973))


def pit_details(k,art,at,h):
    white,navy,red,chrome=map(lin,(0xF5F4F0,0x172D3D,0xD72F3D,0xAABCBE))
    art.box(at(0,11.2,6.4),(256,1.6,.31),h,navy)
    art.box(at(0,11.9,6.51),(256,.23,.18),h,red)
    art.box(at(0,12.03,10.44),(255,.64,.48),h,navy)
    art.box(at(0,12.43,10.8),(255,.35,.27),h,red)
    for i in range(22):
        u=-121.225+11.55*i
        art.box(at(u,11.11,5.03),(11.48,.99,1.42),h,navy)
        art.box(at(u-5.48,10.95,-.8),(.6,.74,6.11),h,white)
        art.box(at(u-5.48,11.4,1.1),(.65,.31,1.9),h,red)
        art.box(at(u-5.49,11.6,6.72),(.19,.2,3.76),h,chrome)
        beam(art,at(u-4.62,10.68,7.02),at(u-5.5,12.35,10.38),.13,white)
        garage_number(art,at,h,u,i+1)
        if i%2:
            for j in range(3):
                art.box(at(u-2+j*2,11.2,-.12),(1.6,.95,1.39),h,red if j==1 else navy)
                art.box(at(u-2+j*2,11.2,1.19),(1.68,.96,.11),h,chrome)
    # Podium, with a chequer board, flanking access stairs and stepped rostrum.
    centre=66
    art.box(at(centre,12.66,6.4),(17.2,3.46,.51),h,navy)
    for i in range(16):
        for j in range(4):
            art.box(at(centre+i-7.5,11.94,6.9+j*.96),(.99,.12,.958),h,white if (i+j)%2 else navy)
    art.box(at(centre,14.4,6.4),(17.25,.32,.31),h,red)
    for u,z in ((-1.6,.51),(0,.86),(1.6,.32)):
        art.box(at(centre+u,13.8,6.9),(1.54,1.09,z),h,white)
    for side in (-1,1):
        for i in range(14):
            art.box(at(centre+side*(8.86+i*.59),13.41,6.5-.44*i),(.61,1.69,.47),h,chrome)
        beam(art,at(centre+8.45*side,14.1,7.92),at(centre+16.85*side,14.1,1.65),.12,navy)
        for i in range(0,14,3):
            art.box(at(centre+side*(8.86+i*.59),14.08,6.65-.44*i),(.085,.085,1.06),h,navy)


def clubhouse(k,art):
    """Glass drum, projecting decks and eight saddles of white cloth."""
    at,h=site(k,1453,-29)
    steel,iron,white,teal,black,red=map(lin,(0xA9BEC9,0x354D5E,0xFFF5E5,0x52849A,0x172C42,0xC52A39))
    def pt(a,r,z):return at(r*math.sin(a),r*math.cos(a)-16,z)
    def strip(a,b,r,z,rr,zz,colour):
        sheet(art,[pt(a,r,z),pt(b,r,z),pt(b,rr,zz),pt(a,rr,zz)],colour)
    # Drum below the roof. Upper windows set further back for balcony depth.
    for n in range(32):
        a=(n-16)*.072
        b=a+.072
        strip(a,b,25.8,-1,25.8,1.45,iron)
        for z,r in ((1.45,25.8),(5.61,24.2)):
            strip(a,b,r,z,r,z+3.7,teal if n%5 else lin(0x6299AD))
            strip(a,b,r+.08,z,r+.08,z+.48,black)
            strip(a,b,r+.08,z+2.8,r+.08,z+3.61,lin(0x90B9CB))
            beam(art,pt(a,r+.15,z),pt(a,r+.15,z+3.68),.14,white)
        for z,r in ((1.45,27.2),(5.61,28.42),(9.78,27.75)):
            strip(a,b,1,z,r,z,steel)
            strip(a,b,r,z-.45,r,z,white)
            strip(a,b,r,z-.6,r,z-.45,black)
            for dz in (.35,.69,1):beam(art,pt(a,r,z+dz),pt(b,r,z+dz),.063,white)
            beam(art,pt(a,r,z),pt(a,r,z+1),.084,steel)
        if n%2==0:beam(art,pt(a,26.6,.04),pt(a,27.55,5.35),.21,white)
    for a in (-1.152,1.152):
        sheet(art,[pt(a,2,0),pt(a,25,0),pt(a,25,9.5),pt(a,2,9.5)],iron)
    for i in range(8):
        a=(i-4)*.288
        # The front of the sail sags to a low seam on either side of the peak.
        def sail(u,v):
            span=math.sin(u*math.pi)
            return pt(a+u*.288,15.6+v*(12.4+span),12.02+.45*v+span*(1.49+1.94*v*v))
        peak=sail(.5,1)
        beam(art,sail(0,1),pt(a,26.9,9.72),.147,steel)
        beam(art,pt(a+.144,18,9.7),peak,.13,iron)
        beam(art,peak,pt(a+.144,26.8,17.09),.068,iron)
        for j in range(6):
            u=j/6
            beam(art,sail(u,1),sail(u+1/6,1),.13,white)
            for l in range(3):
                v=l/3
                sheet(art,[sail(u,v),sail(u+1/6,v),sail(u+1/6,v+1/3),sail(u,v+1/3)],
                      lin((0xD4E2E4,0xE5EFED,0xFFF8E2)[l]))
    art.box(at(0,-10,-1),(43,12,11.6),h,iron)
    # Low service curb and rail keep the trolley visible in front of the paddock.
    for d in range(1388,1524,8):
        pos,yaw=site(k,d,-15.82)
        art.box(pos(0,0,-.72),(8.02,.64,1.13),yaw,white)
        for z in (.51,.78,1.05):art.box(pos(0,0,z),(8.02,.37,.19),yaw,red if d%48 else white)


def trackside_suites(k,art):
    """Shift and rotate the upper units, looking back towards the turn."""
    timber,coal,glazing,metal,trim=map(lin,(0xC4A47E,0x1E2A37,0x53788B,0x75868D,0xE5E6DC))
    for j,d in enumerate(range(2998,3320,21)):
        at,h=site(k,d,41+2*math.cos(j))
        if k.road.tree.find((*at(0,0)[:2],0))[2]<30:continue
        art.box(at(0,0,-1),(16,14,5.8),h,coal)
        art.box(at(0,-7.16,.59),(13.2,.48,3.48),h,glazing)
        centre=at(0,-1,4.59)
        yaw=h-.32
        def upper(u,v,z):return (centre[0]+u*math.cos(yaw)-v*math.sin(yaw),
                               centre[1]+u*math.sin(yaw)+v*math.cos(yaw),centre[2]+z)
        art.box(upper(0,0,0),(17.9,12.2,4.6),yaw,coal)
        art.box(upper(0,-6.22,.15),(15,.29,3.97),yaw,glazing)
        art.box(upper(0,-6.56,0),(18.2,4.1,.42),yaw,timber)
        art.box(upper(0,0,4.47),(18.4,13.78,.34),yaw,trim)
        for j in range(6):
            x=j*2.78-7
            art.box(upper(x,-6.49,.34),(.15,.17,4.2),yaw,metal)
            art.box(upper(x,-8.25,.34),(.09,.13,1.1),yaw,metal)
        art.box(upper(0,-8.25,1.32),(17.8,.12,.11),yaw,trim)
        for side in (-1,1):
            for p in range(6):
                art.box(upper(side*(8.82-.31*p),-6.68,.19),(.187,.21,4.31),yaw,timber)


def hangar(k,art):
    """Green bridge and grassed approaches over the long straight."""
    at,h=site(k,4204)
    jade,shadow,white,steel=map(lin,(0x006451,0x003932,0xEBEBCD,0x94A09E))
    art.box(at(0,0,7.02),(6.8,65,3.83),h,jade)
    art.box(at(-3.5,0,7.04),(.26,65,.33),h,shadow)
    art.box(at(-3.61,0,10.53),(.06,64,.105),h,white)
    sheet(art,[at(u,v,7.02) for u,v in ((3.4,32),(-3.4,32),(-3.4,-32),(3.4,-32))],shadow)
    for side in (-1,1):
        art.box(at(0,side*22.8,-1),(7,8.8,8.7),h,jade)
        art.box(at(0,side*18.42,-.61),(6.9,.61,7.63),h,steel)
        beam(art,at(-3.6,side*18.65,5.18),at(-3.6,side*16.82,7.17),.53,jade)
        # End the grass below the parapet, with the cut verge on the inside.
        for i in range(-9,10):
            u=i*5
            def slope(x,y):
                return at(x,side*y,-.35+7.56*min(1,(y-19)/10,(72-y)/25)*max(0,1-abs(x)/45))
            for l,r in ((19,29),(29,47),(47,72)):
                sheet(art,[slope(u,l),slope(u,r),slope(u+5,r),slope(u+5,l)],
                      lin(0x77994D if i%2 else 0x688D48))
        for n in range(-11,12):
            u=n*8
            # Separate sections of red and white rail over the turf.
            for z in (.43,.73,1.03):
                art.box(at(u,side*17.2,z),(8.02,.18,.22),h,white if (n//4)%2 else lin(0xCA3E31))
            art.box(at(u,side*17.36,-.92),(.15,.22,2.13),h,steel)
        for d in (4118,4145,4185,4235,4295):
            mark,angle=site(k,d,side*11.4)
            art.box(mark(0,0,-.09),(.24,3.34,1.18),angle,jade)
            for n in (-1,0,1):
                for z in (-1,1):
                    beam(art,mark(-.14,n*.74+.21,.52),mark(-.14,n*.74-.21,.52+z*.29),.107,white)
    # A track section label replaces the sponsor board at riding height.
    letters={'H':(17,17,17,31,17,17,17),'A':(14,17,17,31,17,17,17),
             'N':(17,25,25,21,19,19,17),'G':(14,17,16,23,17,17,14),'R':(30,17,17,30,20,18,17)}
    for i,key in enumerate('HANGAR'):
        for j,mask in enumerate(letters[key]):
            for p in range(5):
                if mask & 16>>p:
                    art.box(at(-3.52,7.23-i*2.48-p*.42,9.78-j*.39),(.13,.43,.4),h,white)
    for n in range(3):
        for side in (-1,1):
            for z in (-1,1):
                y=side*(11+n*1.54)
                beam(art,at(-3.61,y-.66,8.91),at(-3.61,y+.27,8.91+z*.94),.274,white)


def stowe(k,art,panel):
    """Uncovered bleachers on gravel, marshal platforms, the turn to Vale."""
    navy,steel,white,red,orange=map(lin,(0x1D344D,0x9AACBF,0xF5F3E5,0xC93035,0xFC6B23))

    def bleachers(d,offset,n):
        # Empty rows, stepped aisles and an exposed underside. At Stowe the
        # rider sees the raking steelwork rather than a covered grandstand.
        sign=1 if offset>0 else -1
        at,h=site(k,d,offset)
        for i in range(n):
            a=(i-n/2)*8.99
            b=a+8.98
            panel(at,[(a,-sign*5,1.58),(b,-sign*5,1.58),(b,sign*5,9.75),(a,sign*5,9.75)],2)
            art.box(at(a+4.5,-sign*5,-1.67),(8.94,.39,3.24),h,navy)
            art.box(at(a+4.5,-sign*5,1.62),(8.94,.23,.115),h,white)
            art.box(at(a+4.5,sign*5,9.73),(8.94,.18,.55),h,steel)
            art.box(at(a+4.5,sign*5,10.7),(8.94,.09,.12),h,navy)
            for u in ((a,b) if i==n-1 else (a,)):
                for v,z in ((0,5.63),(5.01,10.87)):
                    art.box(at(u,sign*v,-1.6),(.15,.15,z+1.63),h,steel)
                beam(art,at(u,-sign*5,1.54),at(u,sign*5,9.71),.19,white)
                beam(art,at(u,-sign*5,2.59),at(u,sign*5,10.73),.11,white)
                for j in (-4.5,0,4.5):
                    z=1.56+(j+5)*.818
                    art.box(at(u,sign*j,z),(.111,.11,1.07),h,steel)
            for s in (a,b):
                beam(art,at(s,sign*5,1.02),at(a+b-s,sign*5,9.43),.157,navy)

    bleachers(4907,42,12)
    bleachers(4769,-53,9)
    bleachers(5044,-49,8)
    for d in (4598,4762,4886,5060):
        pos,yaw=site(k,d,-19.3)
        art.box(pos(0,0,-1.12),(5.7,2.9,1.68),yaw,navy)
        art.box(pos(0,0,.56),(5.87,3.1,.18),yaw,white)
        for u in (-2.65,2.65):
            for v in (-1.24,1.24):art.box(pos(u,v,.72),(.12,.12,2.61),yaw,steel)
        art.box(pos(0,0,3.2),(6.72,3.6,.23),yaw,orange)
        art.box(pos(0,0,3.42),(6.78,3.83,.17),yaw,white)
        art.box(pos(0,1.4,.68),(5.42,.14,.74),yaw,orange)
        art.box(pos(0,1.4,1.4),(5.51,.143,.11),yaw,navy)
        # The radios, white tabards and caps pick up light behind the rail.
        for u in (-1.41,.65):
            for sign in (-1,1):
                art.box(pos(u+sign*.12,.3,.76),(.16,.22,.8),yaw,orange)
                beam(art,pos(u+sign*.23,.3,2.14),pos(u+sign*.31,.51,1.63),.147,orange)
            art.tube(pos(u,.3,1.5),.21,.268,.68,red,orange,8)
            art.tube(pos(u,.3,1.83),.248,.266,.22,white,white,8)
            art.tube(pos(u,.3,2.17),.138,.169,.3,lin(0xAA785B),lin(0xD49D7E),8)
            art.tube(pos(u,.3,2.43),.187,.167,.113,navy,navy,8,cap=navy)
            art.box(pos(u,.45,2.437),(.3,.19,.03),yaw,navy)
            art.box(pos(u+.149,.32,2.32),(.094,.11,.145),yaw,navy)
    # White concrete and metal rails beneath the catch fence, with gaps at the posts.
    for d in range(4616,5116,8):
        for side in (-1,1):
            pos,yaw=site(k,d,side*(24.8 if side==1 else 16.8))
            art.box(pos(0,0,-.76),(8.08,.41,1.41),yaw,red if d%80<35 else white)
            art.box(pos(0,0,.68),(8.11,.48,.18),yaw,white)
            art.box(pos(0,0,.86),(.13,.15,2.65),yaw,navy)
            beam(art,pos(0,0,3.51),pos(0,side*.48,4.02),.122,steel)
            for z in (1.29,2.11,3.31):
                beam(art,pos(-4,0,z),pos(4,0,z),.046,steel)
    # Woodlands at Club. Bring two short rows forward to sit beyond the fencing.
    for d in (4972,4998,5024,5050,5076,5102):
        pos,yaw=site(k,d,48)
        for x in (-8,0,8):
            for row in (0,1):
                u=x+2.3*row
                v=row*8
                low,high=lin(0xC4B89E),lin(0xFBEAC6 if (x+row+d)%3 else 0xFFFFED)
                art.tube(pos(u,v,-2.1),3.12,3.12,3.65,low,high,14)
                art.tube(pos(u,v,1.55),3.12,.48,2.44,high,white,14)
                art.tube(pos(u,v,3.99),.48,.103,.6,white,high,14,cap=steel)
                beam(art,pos(u,v,4.45),pos(u,v,4.88),.097,navy)
                for sign in (-1,1):
                    beam(art,pos(u+sign*2.66,v-1.61,1.52),pos(u+sign*3.51,v-2.6,-1.1),.042,white)
                sheet(art,[pos(u-1.31,v-3.18,-1),pos(u+1.31,v-3.18,-1),pos(u,v-3.17,1.97)],navy)
                for sign in (-1,1):
                    beam(art,pos(u+sign*1.32,v-3.19,-1),pos(u,v-3.18,1.97),.069,white)


def outfield(k,art):
    """Airfield perimeter hedges and uneven belts of broadleaf trees."""
    rng=random.Random(2210)
    bark=lin(0x594C3D)
    greens=list(map(lin,(0x3C6051,0x4B6941,0x5C803E,0x3F6647)))
    tops=list(map(lin,(0x8FA957,0x8BA663,0x6D935F,0x578166)))
    for d in range(0,5540,57):
        for side in (-1,1):
            at,h=site(k,d,side*rng.uniform(81,112))
            if k.road.tree.find((*at(0,0,0)[:2],0))[2]<69:continue
            art.box(at(0,0,-1.82),(rng.uniform(26,51),4.3,rng.uniform(3.8,6.27)),h,rng.choice(greens))
            for j in range(rng.randint(3,7)):
                u,v=rng.uniform(-22,22),rng.uniform(-5,9)
                x,y,z=at(u,v,-2.5)
                if k.road.tree.find((x,y,0))[2]<51:continue
                radius=rng.uniform(3.2,6.37)
                art.tube((x,y,z),.61,.45,7.68,bark,bark,5)
                mid,top=rng.choice(greens),rng.choice(tops)
                art.tube((x,y,z+5.1),.63*radius,radius,.76*radius,greens[0],mid,6)
                art.tube((x,y,z+5.1+.76*radius),radius,.54*radius,.94*radius,mid,top,6,cap=top)


def scenery(k):
    art=Painted(k);sky=Painted(k,'peaks');atlas=pictured(k,'PaddockAtlas');boards=pictured(k,'CircuitBoards')
    metal,iron,white,red=map(lin,(0xACB1B3,0x4B5054,0xE9E8DF,0xB93A41))
    def panel(at,pts,tile,m=atlas):
        n=2 if m==atlas else 3;rows=2 if m==atlas else 3
        u=tile%n/n;v=1-(tile//n+1)/rows
        picture(m,[at(*p) for p in pts],[(u+.002,v+.002),(u+1/n-.002,v+.002),(u+1/n-.002,v+1/rows-.002),(u+.002,v+1/rows-.002)])
    # Continuous pit galleries, with the Wing's rising, folded aluminium roof and painted red fascia.
    at,h=site(k,60,-37)
    art.box(at(0,0,-1),(255,21,10.6),h,metal)
    for i in range(22):
        a=-127+i*11.55;b=a+11.55
        panel(at,[(a,10.55,.1),(b,10.55,.1),(b,10.55,6.5),(a,10.55,6.5)],0)
        panel(at,[(a,10.58,6.45),(b,10.58,6.45),(b,10.58,10.8),(a,10.58,10.8)],1)
    roof=[(-135,15),(-112,20),(-82,13.6),(-39,12),(-8,13.1),(34,17),(64,15.6),(103,12.2),(124,22),(138,26)]
    for (a,z),(b,zz) in zip(roof,roof[1:]):
        for v,w,drop,rise,c in ((-14,2,-1.5,1.1,metal),(2,14,1.1,.12,white)):
            art.face([at(a,v,z+drop),at(b,v,zz+drop),at(b,w,zz+rise),at(a,w,z+rise)],(c,)*4)
        art.face([at(a,14,z-.32),at(b,14,zz-.32),at(b,14,zz+.12),at(a,14,z+.12)],(red,)*4)
        # Solid silver soffit and end cheeks make the folded roof readable from rider height.
        pts=[at(a,13.8,10.5),at(b,13.8,10.5),at(b,13.8,zz-.35),at(a,13.8,z-.35)]
        sheet(art,pts,metal)
        for endpoint,top in ((a,z),(b,zz)):
            if endpoint not in (-135,138):continue
            side=[at(endpoint,-13.9,10.4),at(endpoint,-13.9,top-1.5),at(endpoint,14,top),at(endpoint,14,10.4)]
            sheet(art,side,metal)
        beam(art,at(a,11,8.2),at(a,14,z),.27,iron)
        # Red coping, pale gutter and dark joints define the faceted fascia from below.
        beam(art,at(a,14.1,z-.41),at(b,14.1,zz-.41),.53,red)
        beam(art,at(a,14.1,z-.84),at(b,14.1,zz-.84),.22,white)
        n=max(1,round((b-a)/4))
        for j in range(n):
            u=a+(b-a)*j/n
            top=z+(zz-z)*j/n
            beam(art,at(u,13.96,10.55),at(u,13.96,top-.67),.118,iron)
    pit_details(k,art,at,h)
    sky_bridge(k,art)
    trainer_apron(k,art)
    # Start line and grid boxes painted flush with Hamilton Straight.
    start,sh=site(k,148,0)
    for i in range(24):
        for row in (0,1):
            v=-7.8+i*.65;u=row*.65
            art.face([start(u+a,v+b,.075) for a,b in ((0,0),(.65,0),(.65,.65),(0,.65))],
                     (white if (i+row)%2 else iron,)*4)
    for i in range(24):
        d=139-i*8
        y=4.8 if i%2 else -4.8
        def paint(back,front,left,right,tint):
            pts=[k.road.pos(d+u,y+v,.063) for u,v in
                 ((back,left),(front,left),(front,right),(back,right))]
            art.face(pts,(tint,)*4)
        paint(-.12,0,-1.49,1.49,white)
        for v in (-1.49,1.37):paint(-1.76,-.12,v,v+.12,white)
        paint(-1.09,-.96,-1.46,1.46,lin(0xEEB039))
    for i in range(-123,133,7):
        p,ph=site(k,60+i,-14)
        art.box(p(0,0,-.6),(6.99,.48,1.42),ph,white)
        art.box(p(0,0,.69),(6.99,.5,.15),ph,red)
        if i%21==3:
            # Gaps in the raised rail over the concrete pit wall.
            continue
        for z in (.98,1.31):
            art.box(p(0,0,z),(7.02,.075,.09),ph,metal)
        for u in (-3.4,0):art.box(p(u,0,.84),(.09,.085,.51),ph,iron)
        if i%28==17:
            art.box(p(0,-1.87,.61),(5.8,2.25,.19),ph,iron)
            for u in (-2.64,2.64):art.box(p(u,-1.87,.12),(.14,.13,2.14),ph,metal)
            art.box(p(0,-1.87,2.22),(5.96,2.66,.22),ph,red)
            for j in (-1,0,1):
                art.box(p(j*1.53,-1.2,.85),(1.36,.28,.72),ph,iron)
                art.box(p(j*1.53,-1.04,.97),(1.21,.12,.51),ph,lin(0x4C879F))
    def stand(d,side,span):
        at,h=site(k,d,side);away=1 if side>0 else -1
        for j in range(0,span,9):
            a=j-span/2;b=a+8.98
            panel(at,[(a,-away*5,1.2),(b,-away*5,1.2),(b,away*4,8.1),(a,away*4,8.1)],2)
            art.box(at(a,away*4,0),(.22,.25,11.4),h,iron)
            beam(art,at(a,away*4,10.8),at(a,-away*6,12.5),.23,metal)
            for n in range(4):
                # Four folded panels under the roof carry a dark front gutter.
                lo=-7+n*3
                z=12.48-.326*n
                sheet(art,[at(a,away*lo,z),at(b,away*lo,z),at(b,away*(lo+3),z-.326),at(a,away*(lo+3),z-.326)],lin(0xB3C1CA))
                art.box(at(a+4.5,away*lo,z-.2),(9.02,.31,.24),h,metal)
            beam(art,at(a,away*4,10.9),at(b,away*-7,12.2),.16,iron)
            art.box(at(a+4.5,-away*7,12.01),(9.02,.18,.53),h,lin(0x1D3D55))
            art.box(at(a+4.5,-away*7,12.5),(9.02,.23,.18),h,white)
            art.box(at(a+4.5,-away*5,-.98),(9.02,.48,2.31),h,lin(0xCFD1D3))
            art.box(at(a+4.5,-away*5,.67),(9.02,.51,.47),h,lin(0xB42334))
            for v in (-3,1):
                art.box(at(a,away*v,-1),(.22,.25,6+v*.73),h,iron)
            beam(art,at(a,-away*5,1.05),at(a,away*4,8.11),.26,iron)
            beam(art,at(a,away*3.97,8.45),at(a,-away*6,12.41),.17,white)
            beam(art,at(a,away*3.9,.23),at(b,away*3.9,8.21),.23,metal)
    for d,s,w in ((27,30,90),(1450,37,72),(3220,-43,126),(3600,38,90)):stand(d,s,w)
    clubhouse(k,art)
    trackside_suites(k,art)
    hangar(k,art)
    stowe(k,art,panel)
    # Braking boards, gravel walls and screened marshal posts.
    for idx,d in enumerate((540,1380,3120,3260,3520,4580,4625,4670,4850,5480)):
        side=13 if idx%2 else -13;at,h=site(k,d,side)
        art.box(at(0,0,0),(.12,.15,1.7),h,iron)
        panel(at,[(0,-1.2,.65),(0,1.2,.65),(0,1.2,2.05),(0,-1.2,2.05)],idx%9,boards)
        if idx in (2,4,8,9):
            art.box(at(3,side*.46,0),(3.4,2.6,2.4),h,lin(0xD46A31));art.box(at(3,side*.46,2.4),(3.9,3.1,.25),h,iron)
    for d in range(0,5544,14):
        for side in (-1,1):
            if side==-1 and (d<225 or d>5420 or 1375<d<1524):continue
            if 4595<d<5115:
                if side==1:
                    at,h=site(k,d,23.9)
                    panel(at,[(0,0,-.15),(14,0,-.15),(14,0,1.12),(0,0,1.12)],3)
                continue
            at,h=site(k,d,side*(27 if 2800<d<4900 else 19))
            art.tube(at(0,0,-.55),.069,.058,3.85,iron,metal,6)
            for z in (1.24,2.15,3.05):beam(art,at(0,0,z),at(14,0,z+.015),.025,metal)
            if 3090<d<3660 or 4580<d<4930:
                panel(at,[(0,0,-.05),(14,0,-.05),(14,0,1.05),(0,0,1.05)],3)
            elif d%42==0:
                art.box(at(0,side*64,-1),(35,3.25,2.35),h,lin(0x687D4F))
    outfield(k,art)
    return {'efforts':0}

THEME={'lay':route,'land_builder':land,'road_builder':road,'terrain':{'sea':False},'road_half_width':8,
       'land':{'mid':0x8D9A70},'haze':0xB2C8D1,'sky':[0xF6E5CE,0xC1DCE6,0x80B4D6,0x5993C6,0x407CB7],
       'light':[0xFFE5BE,1.67],'fill':[0xD1E5F5,0xC0B9AE],'sun_altitude':.49,'sun_azimuth':-.66}
