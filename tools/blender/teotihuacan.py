"""Model the Calzada de los Muertos, east-side Sun and north-end Moon monuments."""
import math
from arenberg import beam
from iten_landmarks import pictured, picture
from teotihuacan_landmarks import citadel, craft_court, guide, offset, painted, panel, platforms, pyramids, stairs
from worldkit import Painted, lin

PROFILE = [[0, 2280], [2125.0, 2282.9168], [2525.0, 2282.6738], [3025.0, 2284.3501], [3425.0, 2284.1071], [4425.0, 2287.4597], [5225.0, 2286.9738], [6725.0, 2292.0027], [7925.0, 2291.2738], [9925.0, 2297.979], [11525.0, 2297.0071], [14025.0, 2305.3886], [16025.0, 2304.1738], [19025.0, 2314.2316], [21425.0, 2312.7738], [21675.0, 2313.7769], [22275.0, 2313.4125]]

def elevation(d):
    for (a,z),(b,y) in zip(PROFILE,PROFILE[1:]):
        if d <= b:
            return z + (y-z)*max(0,(d-a)/(b-a))
    return PROFILE[-1][1]

def route(course,theme,bc):
    stages=bc.stages(course['plan'])
    length=stages[-1]['to']
    samples=[]
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN
        grade=(elevation(d+1)-elevation(d-1))*50
        samples.append(dict(d=d,x=d,y=0,z=elevation(d),h=0,k=0,g=grade))
    return samples,stages,length,sum((s['to']-s['from'])*s['level'] for s in stages)/length,1

def avenue_width(d):
    """The track fans out into open, level courts between the grassy verges."""
    extra = max(rise*max(0,min(1,(extent-abs(d-station))/50))
                for station,extent,rise in ((180,120,3),(8542,181,4),(17450,254,4.8),(22240,205,10)))
    return 6.21 + .35*math.sin(.074*d) + .22*math.sin(.59*d) + extra


def road(r,st,length,col,bc):
    dust = bc.Builder('AvenueDust','terrain')
    dust.colours, dust.uvs = [], []
    # Narrow wheel-worn strips and a softer buff edge, integrated into the UV mesh.
    strips = ((-1,0xB49863),(-.85,0xEDCF95),(-.52,0xFBEECB),
              (0,0xEED6B4),(.58,0xFFF5D7),(.87,0xEBCD97),(1,0xB99467))
    for i in range(len(r.s)-1):
        for (v,lo),(w,hi) in zip(strips,strips[1:]):
            corners = [r.at(j,f*avenue_width(r.s[j]['d']),.045)
                       for j,f in ((i,v),(i+1,v),(i+1,w),(i,w))]
            painted(dust,corners,[(x*.14,y*.14) for x,y,z in corners],
                    [lin(lo),lin(lo),lin(hi),lin(hi)])
    dust.build(col)


def land(r,col,theme,bc):
    grass = bc.Builder('HighlandGrass','terrain')
    grass.colours, grass.uvs = [], []
    for i in range(len(r.s)-1):
        for side in (-1,1):
            for a,b in ((0,11),(11,31),(31,1200)):
                corners = [r.at(j,side*v,-.005) for j,v in ((i,a),(i+1,a),(i+1,b),(i,b))]
                def swatch(j,v):
                    d = r.s[j]['d'] + side*10
                    if v == 0:
                        return lin(0xF9D895)
                    if v > 31:
                        return lin(0xDECD91)
                    wet = math.sin(.04*d)+.46*math.sin(.13*d)+.31*math.cos(.56*d)
                    return lin(0x89C158 if wet>.06 else 0xC5C671 if wet>-.72 else 0xEFCA82)
                painted(grass,corners,[(x*.123,y*.123) for x,y,z in corners],
                        [swatch(i,a),swatch(i+1,a),swatch(i+1,b),swatch(i,b)])
    return grass.build(col),lambda x,y:elevation(x)-.005


def scenery(k):
    masonry = pictured(k,'VolcanicStone')
    sun,moon = pictured(k,'SunPyramid'),pictured(k,'MoonPyramid')
    flora,people = pictured(k,'HighlandPlants'),pictured(k,'ValleyVisitors')
    atlas,sky = pictured(k,'QuetzalFaces'),pictured(k,'AnahuacSky')
    art = Painted(k)
    rng = k.rng

    def pos(d,v,z):
        return (d,v,elevation(d)+z)

    def shade(d,v,w,r):
        pts = [pos(d+x,v+y,.059 if abs(v+y)<avenue_width(d+x)+.45 else .012)
               for x,y in ((-r,w),(-r,-w),(r,-w),(r,w))]
        picture(atlas,pts,((.751,.501),(.999,.501),(.999,.749),(.751,.749)))

    def cutout(mesh,d,lane,w,height,kind,tilt=0):
        def point(x,z):
            return pos(d+x*math.sin(tilt), lane-x*math.cos(tilt), z)
        u,v = (kind+.012)/4,(kind+.988)/4
        picture(mesh,[point(y,z) for y,z in ((-w/2,-.058),(w/2,-.058),(w/2,height),(-w/2,height))],
                ((u,0),(v,0),(v,1),(u,1)))

    def tuft(d,v,kind,size=1,tilt=0):
        w,h = ((1.96,1.46),(2.12,2.49),(1.05,.84),(9.4,7.48))[kind]
        cutout(flora,d,v,w*size,h*size,kind,tilt)
        if kind != 2:
            shade(d-.25,v+w*.29,w*size*.92,w*size*.39)

    citadel(masonry,atlas,art,lambda u,v,z:pos(175+u,-19.6+v,z))
    pyramids(sun,moon,art,pos)
    # The palaces alternate with lower, wider sections and open courtyards.
    for j,d in enumerate(range(-40,22100,71)):
        for side in (-1,1):
            if side<0 and (abs(d-8542)<188 or abs(d-181)<69): continue
            if abs(d-17450)<110: continue
            count = 3 if (j+(side>0))%5 == 0 else 2
            depth = rng.uniform(8.5,12.8)
            v = side*(depth+rng.uniform(14,21))
            f = lambda u,y,z: pos(d+y,v+side*u,z)
            platforms(masonry,f,depth,rng.uniform(21,32),count,1.72,.91,False)
            stairs(masonry,offset(f,-depth-2),count*7,1.72/7,.345,3.82)
            if j%2 == 0:
                tuft(d-14,v+side*18,3,rng.uniform(.84,1.38))

    # Keep vegetation lower in the eastern sightline across the wide Sun plaza.
    for d in range(-20,22240,18):
        for side in (-1,1):
            if side<0 and (abs(d-8542)<158 or abs(d-181)<41): continue
            if 17315<d<17598 or d>22114: continue
            edge = side*(avenue_width(d)+rng.uniform(.36,3.13))
            n = rng.randrange(5)
            if n < 3:
                tuft(d,edge,n,rng.uniform(.71,1.19),rng.uniform(-.42,.42))
            for j in range(3):
                tuft(d+rng.uniform(1,9),edge+side*rng.uniform(-.27,2.1),2,rng.uniform(.49,1.03),j*.34)
        if d%72 == 52:
            lane = (1 if d%144==52 else -1)*rng.uniform(4.96,7.4)
            cutout(people,d+8,lane,2.08,1.78,2)
            shade(d+8,lane,1.11,.72)

    for d,v,tile in ((162,-5.63,0),(4217,6.6,1),(8501,-7.2,2),(22070,-7.4,3)):
        guide(art,atlas,lambda u,y,z:pos(d+u,v+y,z),tile)
        shade(d,v,1.29,.53)

    for d,v,n,size in ((149,6.9,1,1.28),(157,9,0,1.17),(150,-8.66,0,1.17),(146,-11.9,1,1.44),
                       (4211,7.6,1,1.24),(4213,-7.9,0,1.39),(4221,-8.1,1,1.26),
                       (4227,12,3,1.18),(4234,-11,3,1.17),
                       (8496,-10.7,1,1.26),(8473,-10,0,1.68),(8483,-9.6,0,1.18),
                       (12792,8,1,1.36),(12800,-9,0,1.24),(12829,13,3,1.26),
                       (22064,-8.5,1,1.21),(22062,9.1,0,1.62),(22089,14,3,1.14),(22082,-13,3,1.08)):
        tuft(d,v,n,size,-1.13 if 8400<d<8700 else -.61 if d<170 else 0)
    for d,v in ((172,7.2),(4234,-6.8),(4261,8),(8490,-19),(8509,-22),(8533,-16.5),
                (12831,6.5),(22092,7.5),(22137,-8),(22144,-12),(22169,18)):
        cutout(people,d,v,2.21,1.79,2,-1.13 if 8400<d<8700 else 0)
        shade(d,v,1.26,.91)

    # Low visitor ropes run in sections, leaving breaks between courts.
    wood = lin(0x906242)
    cord = lin(0xECB969)
    for a,b,side,v in ((120,148,1,9),(157,210,1,6.66),(4072,4204,-1,6.9),
                       (4206,4331,1,5.56),(4200,4328,-1,5.52),
                       (8457,8534,-1,8.24),(12730,12908,1,6.24),
                       (12788,12920,-1,6.77),(22052,22147,-1,6.52),
                       (22052,22125,1,6.58),(22166,22258,1,9)):
        for d in range(a,b,6):
            v0 = v*side
            art.box(pos(d,v0,-.07),(.129,.129,.92),0,wood)
            art.box(pos(d,v0,.82),(.14,.14,.09),0,cord)
            if d+6 < b:
                mid = pos(d+3,v0,.52)
                beam(art,pos(d,v0,.77),mid,.062,cord)
                beam(art,mid,pos(d+6,v0,.77),.062,cord)

    # The Puma mural belongs to the east side of the northern approach.
    wall = lambda u,v,z: pos(19243+v,-12-u,z)
    platforms(masonry,wall,1.62,8.8,1,3.14)
    panel(atlas,offset(wall,-.33),13.52,1.75,2.81,6)

    craft_court(art,atlas,pos,cutout,tuft,shade,people)

    # Pepper trees and maguey at the edges of the two open squares.
    for d,v,n,s in ((140,-16,0,1.82),(144,-19,3,1.39),(151,-18,1,1.19),
                    (147,-12,2,1.49),(135,-22,3,1.19),(148,-24,3,.93),
                    (17454,-10.88,1,1.42),(17458,-12.95,0,1.58),
                    (17451,-13.12,3,1.72),(17455,-14.36,3,1.52),
                    (17456,7.52,0,1.52),(17485,-17.6,3,1.76)):
        tuft(d,v,n,s,-.87 if d<180 else -.53)

    # The upper extension closes the gap above the cylindrical panorama in raised views.
    for j in range(96):
        a = j*math.tau/96
        b = (j+1)*math.tau/96
        column = j+10
        u,v = column%24/24,(column%24+1)/24
        if column//24%2: u,v = 1-u,1-v
        def point(t,z):
            return 11100+19800*math.cos(t),14800*math.sin(t),z+2280
        for bottom,top,lo,hi in ((-3500,12200,0,1),(12200,39500,1,.928)):
            picture(sky,(point(a,bottom),point(b,bottom),point(b,top),point(a,top)),
                    ((u,lo),(v,lo),(v,hi),(u,hi)))
    return {'efforts':0}

THEME={'lay':route,'road_builder':road,'land_builder':land,'road_half_width':14,'terrain':{'sea':False},'land':{'mid':0xA8A26C},'sky':[0xD1C6B1,0xC0CBCA,0x9DB8CF,0x6797C3,0x4676A7],'haze':0xC8C3A9,'light':[0xFFE2B9,1.46],'fill':[0xB9D1E4,0xA68A65],'sun_altitude':.57,'sun_azimuth':-.87}
