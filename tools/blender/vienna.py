"""Vienna's Ringstrasse. The same physical circuit carries every lap of the class."""
import math
from arenberg import beam
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin
from vienna_landmarks import city_square, church_lawn, museums, parliament, tree, opera, stadtpark, street_lamps, background

LAP = 5300
SIDE = LAP / 8
STRAIGHT = 475
TURN = math.pi / 4
RADIUS = (SIDE - STRAIGHT) / TURN
PROFILE = [(0,171),(800,173),(1500,175),(2300,174),(3200,171),(4120,168),(4660,169),(5300,171)]


def centre(d):
    side, s = divmod(d % LAP, SIDE)
    angle = int(side) * TURN
    # Rotate the displacement of each preceding side about the circuit centre.
    span = complex(STRAIGHT + RADIUS * math.sin(TURN), RADIUS * (1 - math.cos(TURN)))
    def rotate(a): return complex(math.cos(a), math.sin(a))
    start = sum(span * rotate(i * TURN) for i in range(int(side)))
    arc = max(0, s - STRAIGHT) / RADIUS
    delta = complex(min(s, STRAIGHT) + RADIUS * math.sin(arc), RADIUS * (1 - math.cos(arc)))
    p = start + rotate(angle) * delta
    return p.real, p.imag, angle + arc


def elevation(d):
    s = d % LAP
    for (a,z),(b,y) in zip(PROFILE, PROFILE[1:]):
        if s <= b: return z + (y-z)*(s-a)/(b-a)


def route(course, theme, bc):
    stages = bc.stages(course['plan'])
    length = stages[-1]['to']
    rows = []
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d = i * bc.STEP - bc.LEAD_IN
        x,y,h = centre(d)
        delta = centre(d+.5)[2] - centre(d-.5)[2]
        rows.append(dict(d=d,x=x,y=y,z=elevation(d),h=h,k=math.atan2(math.sin(delta),math.cos(delta)),g=100*(elevation(d+.5)-elevation(d-.5))))
    return rows, stages, length, sum(s['level']*(s['to']-s['from']) for s in stages)/length, 1


LANDMARKS = [(180,-1),(1220,1),(2053,1),(2584,1),(3154,1),(880,-1),(2370,-1),(4730,1)]


def forecourt(d,side):
    return any(s==side and abs(d-t)<(175 if t in (1220,2584,3154) else 114) for t,s in LANDMARKS)


def canopy(d,v):
    # Project each row's crowns toward the same afternoon sun direction.
    # Work in the road frame so the long shadow rotates across the Ring.
    d %= LAP
    heading = centre(d)[2]
    along = d + 14 * math.sin(heading)
    across = v + 14 * math.cos(heading)
    tree = round(along / 22) * 22
    side = 1 if across > 0 else -1
    if forecourt(tree % LAP, side):
        return (1, 1, 1, 1)
    radius = 5.2 + .4 * ((tree // 22) % 4)
    r2 = ((along-tree)/radius)**2 + ((abs(across)-17)/7)**2
    shade = max(0, 1-r2) ** 2
    return (1-.70*shade, 1-.63*shade, 1-.51*shade, 1)


def strip(builder, r, d, end, left, right, z):
    points = [r.pos(t,v,z) for t,v in ((d,left),(end,left),(end,right),(d,right))]
    picture(builder, points, [(x/6,y/6) for x,y,_ in points])
    if builder.name in ('RingAsphalt','RingPaving','RingCycle'):
        builder.colours[-4:] = [canopy(t,v) for t,v in ((d,left),(end,left),(end,right),(d,right))]


CROSSINGS = (145, 223, 648, 880, 1206, 1816, 2042, 2486, 3056, 3792, 4428, 4749, 5002)


def road(r,st,length,col,bc):
    for name, sections in (
        ('RingAsphalt',[(v,w,.04) for v,w in ((-5.3,-4),(-4,0),(0,4),(4,5.3))]),
        ('RingPaving',[(-20,-8.3,.12),(8.3,20,.12),(-8.3,-5.3,.04),(5.3,8.3,.04)]),
        ('RingCycle',[(11.7,14.6,.14)]),
    ):
        m=bc.Builder(name,'terrain');m.colours=[];m.uvs=[]
        for d in range(0,LAP,4):
            for a,b,z in sections: strip(m,r,d,d+4,a,b,z)
        m.build(col)
    # At Opernring the two trams run on opposite sides of the three traffic lanes.
    m=bc.Builder('RingRails','terrain');m.colours=[];m.uvs=[]
    groove, steel, white, kerb, grass = map(lin,(0x433E3B,0xC0C6C7,0xEAE8DB,0x938D83,0x819248))
    def paint(d,end,v,w,z,tint):
        strip(m,r,d,end,v-w/2,v+w/2,z)
        m.colours[-4:] = [tint]*4
    for d in range(0,LAP,4):
        for sign in (-1,1):
            for v in (5.98,7.42):
                rail = sign*v
                paint(d,d+4,rail,.18,.065,groove)
                paint(d,d+4,rail+sign*.044,.067,.076,steel)
            paint(d,d+4,sign*8.37,.26,.133,kerb)
            if not forecourt(d,sign) and all(abs(d-t)>8 for t in CROSSINGS):
                paint(d,d+4,sign*16.9,3.7,.155,grass)
    for d in range(0,LAP,12):
        if all(abs(d-t)>6 for t in CROSSINGS):
            for v in (-1.77,1.77): paint(d,d+4,v,.135,.055,white)
    for d in CROSSINGS:
        for j in range(-9,10): paint(d,d+4.8,j*.87,.46,.057,white)
    m.build(col)


def land(r,col,theme,bc):
    m=bc.Builder('RingLawns','terrain');m.colours=[];m.uvs=[]
    for d in range(0,LAP,10): strip(m,r,d,d+10,-210,210,-.14)
    return m.build(col), lambda x,y:elevation(r.s[r.tree.find((x,y,0))[1]]['d'])-.14


def scenery(k):
    art=Painted(k); gothic=pictured(k,'RingGothic')
    oper=pictured(k,'Staatsoper'); palaces=pictured(k,'RingPalaces'); trees=pictured(k,'RingTrees')
    stone, light, bronze, copper, iron, slate = map(lin,(0xC8BCA5,0xE7D9BC,0x73684F,0x749182,0x5A5A57,0x645F61))
    def facade(mesh,at,width,height,uv=(0,0,1,1),side=1):
        a,b,c,e=uv; w=side*width/2
        picture(mesh,[at(x,0,z) for x,z in ((-w,0),(w,0),(w,height),(-w,height))],((a,b),(c,b),(c,e),(a,e)))
    def spire(at,x,v,z,height):
        art.tube(at(x,v,z),height*.12,height*.092,height*.55,stone,light,8,cap=stone)
        art.tube(at(x,v,z+height*.55),height*.106,.10,height*.45,copper,iron,8)
    # The park frontage interrupts the blocks. Keep views across the forecourts open.
    for j,d in enumerate(range(0,LAP,22)):
        for side in (-1,1):
            open_view=forecourt(d,side)
            if not open_view:
                for i in range(3):
                    pos = (d+7*i)%LAP
                    if any(abs(pos-t)<6 for t in CROSSINGS): continue
                    at,_ = site(k,pos,side*(16.9+(i%3)*.22))
                    tree(trees,at,j+i+side,12+(j*3+i)%5)
                at,_ = site(k,d+3,side*23)
                tree(trees,at,j+side+2,16+j%4)
            if j%2==0 and not open_view and not (side>0 and 4400<d<5000 or side<0 and (570<d<820 or 1740<d<1900)):
                at,h=site(k,d,side*(29+j%4))
                ht=15+j%5
                art.box(at(0,side*6,-.3),(40,12,ht),h,stone)
                face=lambda x,v,z:at(x,v-side*.03,z)
                facade(palaces,face,40,ht+3,(.55,.02,.95,.5),side)
                for edge in (-1,1):
                    flank=lambda x,v,z: at(edge*20.07,side*(6+x),z)
                    facade(palaces,flank,12,ht+3,(.563,.02,.695,.5),edge)
                if j%4 == 0:
                    art.box(at(0,-side*.54,3.67),(17,1.8,.23),h,bronze)
                    art.box(at(0,-side*1.4,3.24),(17,.17,.46),h,lin(0xA83B39))
    street_lamps(k,art,LAP)
    background(k,palaces,facade,trees)
    opera(k,art,oper,facade)
    for loc,sign,idx in ((880,-1,1),(2370,-1,0)):
        at,h=site(k,loc,sign*26)
        uv=((0,.50,.49,1),(.51,.50,1,1))[idx]
        facade(palaces,at,71,23,uv,sign)
        art.box(at(0,sign*9,.1),(65,16,15),h,stone)
        for edge in (-1,1):
            flank=lambda x,v,z: at(edge*32.57,sign*(9+x),z)
            facade(palaces,flank,16,18,(.012,.01,.136,.27),edge)
    museums(k,art,palaces,facade,trees)
    parliament(k,art,palaces,facade)
    for d,kind in ((2584,'rathaus'),(3154,'votiv')):
        at,h=site(k,d,140) if kind=='rathaus' else site(k,d-24,116)
        width=73 if kind=='rathaus' else 34
        art.box(at(0,5,0),(width,13,18),h,stone)
        art.roof(at(0,5,18),width,14,7,h,slate)
        # Recess the modeled tower returns behind the pierced stone elevation.
        for x in ((0,) if kind=='rathaus' else (-10,10)):
            spire(at,x,1,17,23)
        front=lambda x,v,z:at(x,-12+v,z)
        facade(gothic,front,130 if kind=='rathaus' else 47,97 if kind=='rathaus' else 80,(0,0,.55,1) if kind=='rathaus' else (.595,0,.964,1))
        for edge in (-1,1):
            flank=lambda x,v,z: at(edge*(width/2+.12),x+5,z)
            facade(palaces,flank,14,18,(.023,.01,.124,.268),edge)
        if kind == 'rathaus':
            city_square(k, art, trees, d, front, h)
        else:
            church_lawn(k, art, trees, d)
        for x in range(-width//2+3,width//2,4):
            art.box(at(x,-1.64,3),(1.9,.2,7.2),h,iron)
    stadtpark(k,art,trees)
    return {'efforts':0}


# The same road positions recur across three laps. Group long, low-detail
# ribbons so their overlapping distance cells do not each need a draw.
THEME={'chunks':{'RingAsphalt':3,'RingPaving':3,'RingCycle':4,'RingRails':2,
                 'RingLawns':5,'RingPalaces':3,'RingTrees':2},
       'lay':route,'road_builder':road,'land_builder':land,'road_half_width':3.5,
       'terrain':{'sea':False},'land':{'mid':0x869759},
       'sky':[0xE1E6D9,0x9BCDEB,0x4D93CB,0x3971AA,0x285788],
       'haze':0xBAD6E1,'light':[0xFFE6BE,1.3],'fill':[0xE3EDF3,0xB5B29C],
       'sun_altitude':.69,'sun_azimuth':-.81}
