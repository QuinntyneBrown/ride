import math,bisect
# Westward from the South Bank. Sweep around Parliament Square, up Whitehall,
# over the northern crossing and back along the South Bank to Westminster.
STREETS=[(-80,0),(730,0),(730,240),(1000,240),(1000,-205),(795,-205),(795,-1220),(650,-1480),(45,-1480),(-180,-1240),(-180,-530),(-25,-400),(-25,-90),(-220,-90),(-220,270),(-12,480),(90,240),(0,0),(620,0)]
def path():
    pts=[STREETS[0]]
    for a,b,c in zip(STREETS,STREETS[1:],STREETS[2:]):
        scale=min(46,math.dist(a,b)*.22,math.dist(b,c)*.22)
        def towards(p):
            n=math.dist(b,p);return tuple(b[i]+(p[i]-b[i])*scale/n for i in (0,1))
        left,right=towards(a),towards(c)
        pts.append(left)
        for j in range(1,17):
            t=j/16
            pts.append(tuple((1-t)**2*left[i]+2*t*(1-t)*b[i]+t*t*right[i] for i in (0,1)))
    pts.append(STREETS[-1])
    ds=[0]
    for a,b in zip(pts,pts[1:]):ds.append(ds[-1]+math.dist(a,b))
    return pts,ds
PTS,DS=path()
def centre(d):
    s=d+80;i=max(0,min(len(DS)-2,bisect.bisect_right(DS,s)-1));a,b=PTS[i:i+2]
    f=(s-DS[i])/(DS[i+1]-DS[i])
    return a[0]+f*(b[0]-a[0]),a[1]+f*(b[1]-a[1]),math.atan2(b[1]-a[1],b[0]-a[0])
from arenberg import beam
from iten_landmarks import pictured,picture,site
from worldkit import Painted,lin
from westminster_streets import furniture, whitehall
from westminster_river import bus_lane, crossings, elizabeth, lanterns, metalwork, palace_bank, south_bank

PROFILE=[[0, 7], [190, 12], [420, 7], [790, 8], [1220, 11], [1950, 12], [2380, 10], [2930, 13], [3550, 10], [4100, 8], [4620, 6], [5110, 7], [5580, 9], [6120, 7], [6450, 8]]
def elev(d):
    for (a,z),(b,y) in zip(PROFILE,PROFILE[1:]):
        if d<=b:return z+(y-z)*max(0,(d-a)/(b-a))
    return PROFILE[-1][1]
def route(course,theme,bc):
    st=bc.stages(course['plan']);length=st[-1]['to'];r=[]
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;x,y,h=centre(d);dh=centre(d+1)[2]-centre(d-1)[2]
        r.append(dict(d=d,x=x,y=y,z=elev(d),h=h,k=math.atan2(math.sin(dh),math.cos(dh))/2,g=100*(elev(d+.5)-elev(d-.5))))
    return r,st,length,sum(s['level']*(s['to']-s['from']) for s in st)/length,1

def road(r,st,length,col,bc):
    for name,sections in (('LondonAsphalt',[(-9.4,4,.05)]),('LondonBusLane',[(4,7.4,.055)]),('LondonPaving',[(-13,-9.4,.18),(7.4,11.4,.18)])):
        mesh=bc.Builder(name,'terrain');mesh.colours=[];mesh.uvs=[]
        for i in range(len(r.s)-1):
            # Beyond the finish the path rejoins the opening bridge. Stop
            # the extra deck before it can cover the first lamp and lane.
            if r.s[i]['d']>=6520:break
            for a,b,z in sections:
                pts=[r.at(j,v,z) for j,v in ((i,a),(i+1,a),(i+1,b),(i,b))]
                # The glTF exporter reverses V. Keep station and cross-road
                # distance in metres for the wet reflections beneath each lamp.
                picture(mesh,pts,[(r.s[j]['d'],1-v) for j,v in ((i,a),(i+1,a),(i+1,b),(i,b))])
        mesh.build(col)
def on_land(x,y):
    return x<7 or x>392 or y>39
def land(r,col,theme,bc):
    mesh=bc.Builder('LondonBanks','terrain');mesh.colours=[];mesh.uvs=[]
    for d in range(-80,6540,6):
        x,y,h=centre(d)
        if not on_land(x,y):continue
        sections = ((-85,0),(0,12.25)) if 5998<=d<6490 else ((-85,0),(0,85))
        for a,b in sections:
            pts=[r.pos(t,v,-.15) for t,v in ((d,a),(d+6,a),(d+6,b),(d,b))]
            picture(mesh,pts,[(x/8,y/8) for x,y,_ in pts])
    return mesh.build(col),lambda x,y:elev(r.s[r.tree.find((x,y,0))[1]]['d'])-.16
def scenery(k):
    art=Painted(k);river=pictured(k,'ThamesWater');palace=pictured(k,'WestminsterStone');county=pictured(k,'CountyHall');people=pictured(k,'LondonTourists');clocks=pictured(k,'BigBenFace')
    stone,light,iron,green,cream,coal,lamp=map(lin,(0xB2966A,0xE4CCA1,0x41474A,0x46786C,0xDBD2BB,0x373944,0xFFDC96))
    def panel(m,pts,uv=(0,0,1,1)):
        a,b,c,e=uv;picture(m,pts,((a,b),(c,b),(c,e),(a,e)))
    for x in range(-110,410,20):
        for y in range(-1900,920,40):
            pts=((x,y,1),(x+20,y,1),(x+20,y+40,1),(x,y+40,1))
            picture(river,pts,[(a/22,b/22) for a,b,_ in pts])
    # The seven segmental arches spring from independent stone piers above the river.
    for j in range(7):
        cx=25+j*53.2
        for side in (-13.2,11.6):
            for n in range(16):
                u=n/16;v=(n+1)/16
                a=cx+53.2*u;b=cx+53.2*v
                floor=lambda t:2.0+5.1*math.sin(math.pi*t)**.72
                art.face(((a,side,floor(u)),(b,side,floor(v)),(b,side,elev(b)-.15),(a,side,elev(a)-.15)),(green,green,green,light))
                beam(art,(a,side,floor(u)),(b,side,floor(v)),.22,green)
        art.box((cx,-.8,.32),(5.4,26.1,3.9),0,stone)
    for j,d in enumerate(range(-34,6501,4)):
        x,y,h=centre(d)
        bridge = 10 < d < 408
        if bridge or (3200 < d < 3800 and 0<x<410):
            for side in (-12.85,11.24):
                at,_ = site(k,d,side)
                if bridge:
                    metalwork(k,art,d,side)
                else:
                    art.box(at(2,0,.13),(4.04,.57,.74),h,cream)
                    beam(art,at(0,0,1.21),at(4,0,1.21),.12,iron)
                    beam(art,at(0,0,.63),at(0,0,1.24),.1,iron)
        if j%8==0:
            for side in (-12,10.55):
                at,_ = site(k,d,side)
                lanterns(art,at,bridge)
        if j%4==1 and not (d>1700 and d<1870):
            at,_=site(k,d,9.32 if j%3 else -11.08);idx=(j//4)%4
            panel(people,[at(0,y,z) for y,z in ((1.5,.18),(-1.5,.18),(-1.5,2.12),(1.5,2.12))],(idx/4,0,(idx+1)/4,1))
        if j%3==0:
            for v in (-6.3,-2.6,4):
                dash=[k.road.pos(d+x,v+y,.113) for x,y in ((-1.55,-.07),(1.55,-.07),(1.55,.07),(-1.55,.07))]
                art.face(dash,(cream,)*4)
        if not bridge and j%10==0 and (530<d<710 or 3020<d<3190 or 3830<d<4010):
            at,h=site(k,d,-24-j%5)
            art.box(at(0,-6,-.15),(38,11.7,14+j%7),h,stone)
            panel(county,[at(x,0,z) for x,z in ((-19,0),(19,0),(19,18+j%7),(-19,18+j%7))],(0,0,1,.5))
    bus_lane(k,art)
    whitehall(art)
    furniture(k,art)
    for d in (680,1230,2375,4110):
        at,h=site(k,d)
        for x in range(-4,5,2):art.box(at(x,0,.09),(.8,15,.014),h,cream)
        for side in (-10.4,8.4):
            art.tube(at(0,side,.14),.10,.09,3.5,iron,iron,8)
            art.box(at(0,side,2.7),(.35,.4,.95),h,coal)
            art.tube(at(-.19,side,3.19),.13,.13,.13,lamp,lamp,8)
            for n in range(6):
                a=at(-8-n*3,side*.78,.084);b=at(-11-n*3,side*.78+.42*(-1)**n,.084);beam(art,a,b,.047,cream)
    elizabeth(art,panel,clocks)
    palace_bank(art,palace,panel)
    crossings(art)
    south_bank(k,art,county,panel)
    return {'efforts':0}


THEME = {
    'lay':route, 'road_builder':road, 'land_builder':land,
    'road_half_width':3.6, 'terrain':{'sea':False}, 'land':{'mid':0x615E62},
    'sky':[0xB35D3A,0x415C99,0x123572,0x1B315F,0x1B3460], 'haze':0x777E90,
    'light':[0xFFCF94,1.44], 'fill':[0xD9D8F0,0x9495A5],
    'sun_altitude':.113, 'sun_azimuth':-.81,
}
