"""Nevada and California shore highway around Lake Tahoe."""
import math
from arenberg import beam
from iten_landmarks import site,pictured,picture
from worldkit import Painted,lin

PROFILE=[[0, 1896], [2000.0, 1872.6911], [3000.0, 1888.9367], [3450.0, 1892.0622], [4450.0, 1908.3078], [4650.0, 1904.1169], [5150.0, 1912.2397], [6050.0, 1918.4907], [6550.0, 1926.6135], [8550.0, 1884.7046], [13050.0, 1915.9597], [13850.0, 1899.1961], [16100.0, 1914.8237], [16350.0, 1920.4351], [16550.0, 1916.2442], [16800.0, 1921.8556], [17000.0, 1917.6647], [17900.0, 1923.9157], [18150.0, 1929.5271], [19750.0, 1896.0]]

def stage_height(d):
    for (a,z),(b,y) in zip(PROFILE,PROFILE[1:]):
        if d<=b:return z+(y-z)*max(0,(d-a)/(b-a))
    return PROFILE[-1][1]

def elevation(d):
    # The highway stays close to water at Sand Harbor, Zephyr Cove and Tahoe City.
    # Its rollers follow the class grade and climb to the Emerald Bay overlook.
    cove=max(math.exp(-((d-centre)/550)**2) for centre in (3820,7180,15630))
    overlook=26*math.exp(-((d-11240)/900)**2)
    class_grade=.24*(stage_height(d)-1872)
    roller=4.58906*(1+math.sin(d/298))+.9*(1+math.sin(d/137))
    return 1874.8+(class_grade+roller)*(1-cove)+overlook

def heading(d):return .30*math.sin(d/670)+.17*math.sin(d/254)+.10*math.sin(d/116)

def route(course,theme,bc):
    stages=bc.stages(course['plan']);length=stages[-1]['to'];rows=[];x=y=0
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;h=heading(d)
        rows.append(dict(d=d,x=x,y=y,z=elevation(d),h=h,k=heading(d+.5)-heading(d-.5),g=100*(elevation(d+.5)-elevation(d-.5))))
        x+=bc.STEP*math.cos(heading(d+.5*bc.STEP));y+=bc.STEP*math.sin(heading(d+.5*bc.STEP))
    return rows,stages,length,sum((s['to']-s['from'])*s['level'] for s in stages)/length,1

LAKE=1870

def shore(d):
    base=80+17*math.sin(d/135)+28*math.cos(d/390)
    cove=max(math.exp(-((d-c)/230)**2) for c in (3860,7215,15670))
    return base*(1-cove)+24*cove

def ground(d,v):
    z=elevation(d)
    if v<0:return z-.06+max(0,-v-8)*(.29+.11*math.sin(d/126))*(1-.9*math.exp(-((d-5660)/185)**4))+.48*math.sin(v*.33)*min(1,max(0,(-v-7)/6))
    if v<7:return z-.06
    shoulder=.58*math.exp(-((d-11240)/60)**2)
    f=min(1,max(0,(v-7)/(shore(d)-7)))
    return z-.06-shoulder+(LAKE-z-2+shoulder)*f**.82-max(0,v-shore(d))*.14

def road(r,st,length,col,bc):
    m=bc.Builder('ShoreHighway','terrain');m.colours=[];m.uvs=[]
    for i in range(len(r.s)-1):
        picture(m,[r.at(j,v,.045) for j,v in ((i,-4.65),(i+1,-4.65),(i+1,4.65),(i,4.65))],((0,0),(0,1),(1,1),(1,0)))
    m.build(col)

def land(r,col,theme,bc):
    bed=bc.Builder('TahoeVerge','terrain');water=bc.Builder('TahoeWater','terrain')
    for m in (bed,water):m.colours=[];m.uvs=[]
    last=None
    for i in range(0,len(r.s),2):
        d=r.s[i]['d'];s=shore(d);row=[]
        for v in (-190,-42,-18,-9,-5,0,5,7,s*.55,s*.83,s,s+12,s+42):
            x,y,_=r.at(i,v);row.append((x,y,ground(d,v)))
        # The distant water extends in a fixed world direction, so bends never fold the lake over the road.
        wet=[]
        for v in (s*.82,s,s+12,s+42):
            x,y,_=r.at(i,v);wet.append((x,y,LAKE))
        wet.append((wet[-1][0],5000,LAKE))
        if last:
            for j in range(len(row)-1):
                pts=(last[0][j],row[j],row[j+1],last[0][j+1]);picture(bed,pts,[(x/12,y/12) for x,y,z in pts])
            levels=(0,.07,.28,.92,1)
            for j in range(4):
                pts=(last[1][j],wet[j],wet[j+1],last[1][j+1]);picture(water,pts,[(levels[j],0),(levels[j],1),(levels[j+1],1),(levels[j+1],0)])
        last=row,wet
    water.build(col);return bed.build(col),lambda x,y:ground(r.s[r.tree.find((x,y,0))[1]]['d'],0)

def lake_site(k, d, v):
    """Local axes parallel to the road, with heights measured from the water."""
    origin, yaw = site(k, d, v)
    dz = LAKE - origin(0, 0)[2]
    return lambda u, side, z=0: origin(u, side, z + dz), yaw


def trail(k, art, start, count, offset):
    # A separate path with 50-foot spans and trout plates on the lake side.
    iron, deck, cable, bronze = map(lin, (0x854725, 0xC2AE8D, 0x474448, 0xD3AC6F))
    span = 15.24
    for j in range(count):
        d = start + j * span
        at, h = site(k, d, offset)
        z = ground(d, offset - 2) - elevation(d) + .5
        art.box(at(0, 0, z-.45), (span+.2, 3.45, .48), h, iron)
        art.box(at(0, 0, z), (span+.22, 3.35, .12), h, deck)
        for v in (-1.62, 1.62):
            art.tube(at(-7.45, v*.74, z-6), .29, .29, 6, cable, iron, 7)
            for height in (.23, 1.35):
                art.box(at(0, v, z+height), (span+.21, .12, .12), h, iron)
            for height in (.48, .79, 1.08):
                beam(art, at(-7.65, v, z+height), at(7.65, v, z+height), .027, cable)
            for n in range(13):
                u = (n-6)*span/12
                art.box(at(u, v, z+.12), (.085, .1, 1.23), h, iron)
                if v < 0 or n == 12:
                    continue
                def plate(points):
                    art.face([at(u+.64+x, v-.035, z+.81+y) for x,y in points],
                             (bronze,)*len(points))
                plate([(-.48,0),(-.17,-.17),(.35,-.05),(.35,.05),(-.13,.19)])
                plate([(.32,0),(.53,-.15),(.53,.15)])


def dixie(k, art):
    """The excursion boat at its berth, broadside beyond the swimmers."""
    at, h = lake_site(k, 7223, 77)
    white, red, black, pane, gold = map(lin, (0xFFFDF5, 0xFF1C0C, 0x1C2229, 0x213443, 0xE7B25C))
    def box(x,y,z,a,b,c,col):
        art.box(at(x,y,z),(a,b,c),h,col)
    # Flat transom, tapered foredeck and dark waterline.
    for z, rise, col in ((-.5,1.38,black),(.88,.23,red),(1.11,.16,white)):
        box(0,0,z,36,10,rise,col)
        for side in (-1,1):
            prow=[at(18,5*side,z),at(22,2.6*side,z),at(22,2.6*side,z+rise),at(18,5*side,z+rise)]
            art.face(prow,(col,)*4)
        art.face([at(18,-5,z+rise),at(22,-2.6,z+rise),at(22,2.6,z+rise),at(18,5,z+rise)],(col,)*4)
        box(22,0,z,.12,5.2,rise,col)
    for floor,(end,ports) in enumerate(((17,20),(14,17))):
        z = 1.27 + floor*3.42
        box((end-16)/2,0,z,end+16,9.3,3.25,white)
        box((end-16)/2,0,z+3.22,end+18,10,.38,red)
        for j in range(6):
            box(end+.035,(j-2.5)*1.47,z+1.15,.1,1.22,1.4,pane)
        for side in (-1,1):
            y=side*4.7
            for j in range(ports):
                box(end-.98-j*1.18,y,z+1.15,1.03,.13,1.48,pane)
            box(-8.5,y,z,1.12,.14,2.72,pane)
            if floor:
                for x in (-14.4,-13,-11.6):
                    box(x,y,z+1.15,1.18,.13,1.48,pane)
            else:
                box(-12.7,y,z+1.02,5.5,.12,.29,red)
    for side in (-1,1):
        y=side*4.9
        for x in range(-17,16):
            box(x,y,8.14,.073,.073,1,white)
        box(-1,y,9.1,32.1,.1,.1,red)
        for x in (-4,-1,2):
            box(x,y,8.5,1.95,.67,.68,white)
        for x in (18, 14):
            box(x,side*4.4,1.27,.095,.1,3.3,white)
        # Paired flared black funnels with brass bands and crown points.
        y=side*3.1
        for z,r,R,rise,c in ((4.7,.55,.43,10.4,black),(15.1,.54,.54,.26,gold),
                             (15.36,.53,.57,.45,black),(15.81,.58,.73,.87,gold)):
            art.tube(at(13.1,y,z),r,R,rise,c,c,12,cap=black)
        for j in range(10):
            a=j*math.tau/10
            art.tube(at(13.1+.68*math.cos(a),y+.68*math.sin(a),16.67),.1,.02,.46,black,gold,4)
    box(6,0,8.14,4.75,5.55,3.4,white)
    box(6,0,11.54,5.12,5.92,.26,red)
    box(.45,0,10.43,6.4,5.4,.18,red)
    for side in (-1,1):
        for j in (-1,0,1):
            box(6+j*1.38,side*2.79,9.42,1.19,.09,1.6,pane)
            box(8.39,j*1.6,9.42,.09,1.4,1.6,pane)
        box(-2.6,side*2.5,8.11,.09,.09,2.38,white)
    # Spoked wheel and open water between the red blades.
    def spoke(angle,r,y):
        return at(-19.98+r*math.cos(angle),y,2.28+r*math.sin(angle))
    for j in range(14):
        a=j*math.tau/14
        art.face([spoke(a,r,y) for y,r in ((-4.34,2.2),(4.34,2.2),(4.34,3.29),(-4.34,3.29))],(red,)*4)
        for y in (-4.22,0,4.22):
            beam(art,spoke(a,0,y),spoke(a,3.33,y),.14,white)
            beam(art,spoke(a,3.33,y),spoke(a+math.tau/14,3.33,y),.19,red)
    for side in (-1,1):
        beam(art,at(-16,side*4.48,4.2),at(-20,side*4.48,2.3),.25,white)
    box(-20,0,2,.78,9.36,.79,red)
    # Gate on the first passenger deck opens onto the outer arm of the pier.
    box(-8.5,-7.55,1.01,1.93,5.78,.25,white)
    for x in (-9.41,-7.59):
        box(x,-7.55,2.18,.12,5.8,.13,red)
        for y in (-10.3,-8.5,-6.75,-4.8):
            box(x,y,1.23,.1,.1,.98,white)
    box(20,0,1,.11,.11,12,black)
    for j in range(5):
        box(19,0,12.6-j*.24,2,.065,.24,red if j%2==0 else white)
    box(19.6,-.045,12.08,.82,.065,.75,lin(0x23437D))


def marina(k, art):
    wood, white, slate, green = map(lin, (0x7D5236,0xFAF6E7,0x324654,0x385B51))
    at, h = lake_site(k,15675,36)
    def deck(u,v,a,b):
        art.box(at(u,v,.48),(a,b,.48),h,wood)
        art.box(at(u,v,.88),(a+.08,b+.08,.13),h,lin(0xBAA685))
        for i in (-1,1):
            for j in (-1,1):
                art.tube(at(u+i*a*.46,v+j*b*.46,-1),.15,.15,2.5,slate,slate,6,cap=white)
    deck(0,16,3.2,66)
    deck(-12,49,61,2.2)
    deck(-41.6,22,1.8,54)
    for y in (-3,8,19,30):
        deck(-27,y,28,1.42)
        for j in range(5):
            u=-37+j*4.72
            deck(u-2.05,y+4.2,.61,8.2)
            art.tube(at(u,y+4,0),1.55,1.5,1.03,slate,white,8,cap=white)
            art.box(at(u,y+4,.39),(2.94,7.2,.78),h,white)
            cap=(slate,green,lin(0x934539),lin(0x587693))[(y+j)%4]
            art.box(at(u,y+4,1.17),(2.45,4.1,.45),h,cap)
            art.box(at(u,y+5,1.62),(2.32,1.03,.69),h,lin(0x65859A))
            if j%3==0:
                art.box(at(u,y+4,2),(.125,.125,10+j*.6),h,white)
                beam(art,at(u,y+.5,1.2),at(u,y+4,11.9+j*.6),.044,white)
                art.box(at(u,y+3,3.1),(.31,3.41,.35),h,slate)
    for u in (-10,10):
        for v in (-3,10,23):
            deck(u,v,18,1.18)
    deck(0,42,9,8)
    art.box(at(0,42,1),(4.5,4,3),h,white)
    art.box(at(0,42,2),(4.65,4.12,1.6),h,slate)
    art.roof(at(0,42,4),5.65,5.65,1.6,h,green)
    # A few spinnakers outside the breakwater, rigging left bare in the slips.
    for n,(u,v) in enumerate(((-2,90),(27,115),(64,98),(88,95),(104,120))):
        art.box(at(u,v,0),(9,2,1.34),h,white)
        art.box(at(u,v,1),(.15,.14,14.1),h,slate)
        art.face([at(u,v,15),at(u+.35,v,2.4),at(u+5,v,2.4)],(slate,)*3)
        sail = (white,lin(0x2E76C1),white,lin(0xEC623F),white)[n]
        for i in range(7):
            def hem(j,side):
                t=j/7
                bulge=math.sin(t*math.pi)
                return at(u-.3-t*(6.2 if side else 1.1)-bulge*(3 if side else 0),
                          v-bulge*1.8,14.8-t*12.65)
            art.face([hem(i,0),hem(i,1),hem(i+1,1),hem(i+1,0)],(sail,)*4)


def cabin(k, art, d, v, pier=False):
    at, h = site(k, d, v)
    wall, roof, sash, trim = map(lin,(0x904930,0x434749,0xA3C2C7,0x386358))
    z = LAKE+.95 if pier else ground(d,v)+.42
    def pos(x,y,w):
        return at(x,y,z+w-elevation(d))
    if pier:
        length = v-shore(d)+12
        art.box(pos(0,-length/2, -.41),(2.75,length,.39),h,wall)
        art.box(pos(0,0,-.42),(14,12,.45),h,wall)
        for y in range(0,int(length),6):
            for s in (-1,1):
                art.tube(pos(s*1.16,-y,-2),.15,.15,3,wall,wall,6)
        for x in (-6,-4):
            for y in (-3,2):
                art.tube(pos(x,y,0),.055,.055,2.66,trim,trim,5)
                art.tube(pos(x,y,2.64),1.45,.14,.59,lin(0xEB802A),lin(0xFFB04D),8)
    art.box(pos(0,0,-1.9),(6.5,7.1,5.7),h,wall)
    art.roof(pos(0,0,3.8),7.3,6.6,2.9,h+math.pi*.5,roof)
    art.box(pos(2.26,.14,3.4),(.94,1.07,3.19),h,lin(0x897A70))
    for side in (-1,1):
        for u in (-1.89,1.89):
            art.box(pos(u,side*3.6,.95),(1.76,.16,1.92),h,trim)
            art.box(pos(u,side*3.7,1.15),(1.22,.08,1.55),h,sash)
            art.box(pos(side*3.3,u,.98),(.16,2.1,1.9),h,trim)
            art.box(pos(side*3.4,u,1.12),(.08,1.7,1.6),h,sash)
        art.box(pos(0,side*3.6,0),(1.35,.18,2.66),h,roof)


def scenery(k):
    blocks=pictured(k,'ShoreGranite')
    art=Painted(k)
    pines=pictured(k,'TahoePines')
    rim=pictured(k,'SierraRim')
    lodge=pictured(k,'MarinaLodge')
    sign=pictured(k,'CurveWarning')
    wood,steel,gold,white,stone,bark=map(lin,(0x71452E,0x757777,0xFFC133,0xEEECD8,0xABA79B,0x76553E))
    sage, moss, leaf, butter = map(lin,(0x76814F,0x414D26,0x677631,0xECC436))
    rng = k.rng

    def pine(x,y,z,w,h,variant):
        u=variant*.25
        # Leave a gutter between atlas cells, especially around the broad crown.
        left=u+(.022 if variant in (1,2) else .007)
        right=u+(.226 if variant in (0,2) else .24)
        for a in (.25,1.82):
            dx=w*.5*math.cos(a)
            dy=w*.5*math.sin(a)
            picture(pines,[(x-dx,y-dy,z),(x+dx,y+dy,z),(x+dx,y+dy,z+h),(x-dx,y-dy,z+h)],
                    ((left,0),(right,0),(right,1),(left,1)))

    def shrub(x,y,z,r,height,tint):
        # Loose mounds with dark undersides, including the low cover on the island.
        shade=tuple(c*.36 for c in tint[:3])+(1,)
        phase = x+y
        crown=[]
        roots=[]
        for i in range(6):
            a=i*math.tau/6+.3*math.sin(phase)
            dx=r*math.cos(a)
            dy=r*math.sin(a)
            roots.append((x+dx,y+dy,z-.34*height))
            f=.66+.16*math.sin(phase+a*2)
            crown.append((x+dx*f,y+dy*f,z+height*(.64+.21*math.sin(phase+3*a))))
        light=tuple(c*1.39 for c in tint[:3])+(1,)
        for i in range(6):
            art.face([roots[i-1],roots[i],crown[i],crown[i-1]],(shade,shade,tint,tint))
            art.face([crown[i-1],crown[i],(x+.08*r,y,height+z)],(tint,tint,light))

    def rock_faces(lower,upper):
        for j in range(len(upper)):
            q=(j+1)%len(upper)
            corners=(lower[j],lower[q],upper[q],upper[j])
            picture(blocks,corners,[((a+.34*b)/3.25,(c+.29*b)/3.25) for a,b,c in corners])

    def boulder(x,y,z,w,h,dep,lean=0,facets=8):
        phase=rng.random()*math.tau
        last=None
        profile=((.44,-.9),(.93,-.27),(1,.19),(.78,.69),(.36,.94),(0,1))
        if facets<8:
            profile=((.73,-.86),(1,.12),(.62,.87),(0,1))
        for ring,rise in profile:
            pts=[]
            for j in range(facets):
                a=j*math.tau/facets+phase
                size=ring*(1+.105*math.sin(3*a+phase))
                pts.append((x+w*size*math.cos(a)+lean*rise,y+dep*size*math.sin(a),
                            z+h*(rise+.075*ring*math.sin(2*a))))
            if last:
                rock_faces(last,pts)
            last=pts

    def roadside(d,v):
        x,y,_=k.road.pos(d,v)
        return x,y,ground(d,v)

    for j,d in enumerate(range(-35,19800,8)):
        at,h=site(k,d)
        for v in (-4.24,-.12,.12,4.24):
            pts=[k.road.pos(d+u,v+side,.062) for u,side in ((-4,-.065),(4,-.065),(4,.065),(-4,.065))]
            art.face(pts,((gold if abs(v)<1 else white),)*4)
        rail = math.sin(d/144)>.22 or min(abs(d-i) for i in (120,11240,19380))<90
        if rail and abs(d-11240)>21:
            for u in (-4,0):
                art.box(k.road.pos(d+u,5.29,-.25),(.17,.21,1.04),h,wood)
            for z in (.47,.74):
                beam(art,k.road.pos(d-4,5.15,z),k.road.pos(d+4,5.15,z),.145,steel)
        if j%4==0:
            art.box(at(0,-5.3,-.23),(.09,.12,1.25),h,white)
            art.box(at(-.06,-5.3,.75),(.04,.14,.14),h,gold)
        if j%29==0 or d==19405:
            art.box(at(0,-5.85,-.22),(.11,.12,2.55),h,steel)
            picture(sign,[at(-.05,v,z) for v,z in ((-6.48,1.78),(-5.22,1.78),(-5.22,3.05),(-6.48,3.05))],
                    ((0,0),(1,0),(1,1),(0,1)))

        # Mixed stands of different ages, with openings through to each cove.
        meadow = abs(d-5660)<180
        vista = min(abs(d-i) for i in (155,3865,7225,11255,15675))<102
        far = abs(d-19380)<160
        for row in range(5):
            if meadow and row<4 or row==3 and j%2 and not far:
                continue
            dd=d+rng.uniform(-4,4)
            v=-(9+row*9+rng.uniform(0,6))
            if row==4:
                if vista or meadow:
                    continue
                v=rng.uniform(10, min(36,shore(dd)-5))
            x,y,z=roadside(dd,v)
            height=rng.uniform(11,31) if row!=3 else rng.uniform(27,42)
            # Keep both crossed planes outside the paved shoulder, even for mature trees.
            width=min(2*(abs(v)-4.9),height*rng.uniform(.31,.45))
            pine(x,y,z-.74,width,height,rng.randrange(4))

        if not meadow:
            for row in range(3):
                dd=d+rng.uniform(-5,5)
                v=-rng.uniform(8,22) if row else rng.uniform(7.7,15)
                if v>0 and vista:
                    continue
                x,y,z=roadside(dd,v)
                size=min(abs(v)-5.1,rng.uniform(1.15,2.68))
                height=size*rng.uniform(.43,.78)
                shrub(x,y,z-.31,size,height,rng.choice((sage,moss,leaf)))
                if row==1 or (j%3==1 and row==0):
                    for delta in (-1,1):
                        a,b,c=roadside(dd+delta*size,v)
                        shrub(a,b,c-.16,size*.61,height*.72,sage if delta>0 else leaf)
            if j%3==0 or math.sin(d/89)>.64:
                v=-rng.uniform(11.7,19.6)
                x,y,z=roadside(d,v)
                r=rng.uniform(2.6,5.5)
                boulder(x,y,z-.9,r,r*rng.uniform(.86,2),r*.87,r*.19,6)
        if j%3==0 and not vista:
            v=shore(d)+rng.uniform(-10,13)
            x,y,z=roadside(d,v)
            r=rng.uniform(1,4.7)
            boulder(x,y,z+r*.3,r,r*.96,r*.82,0,6)

    for start in (105,1160,2600):
        trail(k,art,start,6,16)
    # The aspen transition at Spooner Meadow interrupts the evergreen corridor.
    for i in range(65):
        dd=5480+i*5.55
        x,y,z=roadside(dd,-8.34)
        beam(art,(x,y,z-.2),(x+rng.uniform(-.31,.31),y,z+1.18),.12,wood)
        for _ in range(14):
            x,y,z=roadside(dd+rng.uniform(-2.8,2.8),-rng.uniform(9.3,27))
            shrub(x,y,z-.1,rng.uniform(.4,1),.55,rng.choice((leaf,sage,butter)))
        if i%13<6:
            x,y,z=roadside(dd,-rng.uniform(21,31))
            art.tube((x,y,z-.45),.27,.13,11,stone,white,7)
            for height in (7,9,11):
                rise=rng.uniform(4,7)
                for n in range(5):
                    a=n*2.4+height*i
                    dx,dy=1.7*math.cos(a),1.7*math.sin(a)
                    tint=lin((0x7B973E,0xA2B951,0x879A51,0xB3B455)[(i+n+height)%4])
                    beam(art,(x,y,z+height-1.6),(x+dx,y+dy,z+height+.9),.095,bark)
                    shrub(x+dx,y+dy,z+height,1.65,rise*.66,tint)
                shrub(x,y,z+height+2,1.92,rise*.68,tint)

    # Bonsai Rock has a high blunt end and a sloping toe. Leave clear water
    # behind the four saplings so their crowns read at cycling speed.
    for centre in (3823,3885,3925,7334):
        for j in range(25):
            d=centre+rng.uniform(-14,14)
            v=shore(d)+rng.uniform(-5,47)
            x,y,_=k.road.pos(d,v)
            rad=rng.uniform(.76,3.38)
            boulder(x,y,LAKE+rng.uniform(-.94,.6),rad,.78*rad,rad*.92,0,10)
    at,h=lake_site(k,3845,37)
    x,y,_=at(0,0)
    boulder(x,y,LAKE,6.2,2.95,3.45,-1.5,12)
    boulder(x-2,y,LAKE+1.57,3.68,3.05,2.99,-1.36,12)
    for n,(u,height) in enumerate(((-4.7,1.25),(-3.7,2.28),(-2.7,1.9),(-1.8,2.55))):
        pine(x+u,y,LAKE+3.99,height*.94,height*1.28,n%3)

    # The rental pier runs out past the swimmers and finishes beside Dixie.
    at,h=lake_site(k,7251,20)
    art.box(at(0,24,.63),(3.6,61,.4),h,wood)
    art.box(at(-19,46,.62),(41,3.1,.43),h,wood)
    for i in range(13):
        for side in (-1,1):
            art.tube(at(1.69*side,i*4.5,-1.7),.17,.17,3.36,wood,wood,7,cap=white)
    for j in range(9):
        d=7190+j*2.3
        x,y,z=roadside(d,16.8)
        art.box((x,y,z-.16),(1.26,3.55,.52),h,(gold,lin(0xE65A22),gold)[j%3])
        art.box((x,y,z+.36),(.84,1.86,.11),h,steel)
    dixie(k,art)
    for d in (7060,7085,7110,7348,7376):
        cabin(k,art,d,13.3)
    for d in (13763,14227):
        cabin(k,art,d,shore(d)+17,True)
    # The joint at Balancing Rock on the west shore.
    x,y,z=roadside(12548,-12.2)
    boulder(x,y,z,3.82,4.3,3.5)
    boulder(x,y,z+6.3,3.7,2.65,2.87,-1.48)

    # The long axis runs along the shore. The summit sits near the steep
    # end, with a lower, more wooded toe projecting towards the bay.
    island,h=lake_site(k,11278,264)
    def at(u,v,z=0):
        return island(u*1.15,v*1.14,z)
    def ridge(u):
        return 32.6*max(0,1-(abs(u)/(30 if u<0 else 68))**1.26)**.82
    def surface(u,v):
        return ridge(u)*max(0,1-(v/29)**2)**.71
    last=None
    for j in range(49):
        u=-30+j*98/48
        row=[]
        for n in range(24):
            v=(n-11.5)*2.66
            z=surface(u,v)+rng.uniform(-1.55,.23)
            if n in (0,23) or j in (0,48):
                z=-2
            row.append(at(u,v,z))
        if last:
            for n in range(23):
                wall=(last[n],row[n],row[n+1],last[n+1])
                picture(blocks,wall,[((x+.33*y)/6,(z+.52*y)/6) for x,y,z in wall])
                blocks.colours[-4:]=[lin(0xADB39A if z>LAKE+2 else 0x909294) for x,y,z in wall]
        last=row
    for i in range(234):
        u=rng.uniform(-27,62)
        v=rng.uniform(-27,27)
        if abs(u)<5 and abs(v)<7:
            continue
        x,y,z=at(u,v,surface(u,v)-.79)
        radius=rng.uniform(1.55,5.3)
        if i%3==0:
            boulder(x,y,z,radius,radius*.75,radius,0,7)
        else:
            shrub(x,y,z-.9,radius*1.27,radius*.96,rng.choice((sage,leaf,moss)))
        if i%4==1 and u>15:
            pine(x,y,z-1.31,6.5,rng.uniform(8,14),i%3)
    for u, v, height in ((19,-12,11),(27,4,14),(41,-8,15),(45,-13,9),(50,-10,12),(61,0,10)):
        pine(*at(u,v,surface(u,v)-1),height*.52,height,u%4)
    # Break up the sheer waterline with an apron of scattered granite.
    for i in range(64):
        u=-28+94*i/64
        x,y,_=at(u,-28-2.7*math.sin(1.8*i))
        size=1.65+1.24*math.sin(2.41*i)
        boulder(x,y,LAKE-.23,size,1.2*size,.89*size,.42*size,7)
    # Unroofed square granite tea house. The front window has actual depth.
    pale=lin(0xDFD3BD)
    art.box(at(0,0,30.7),(7,7,2.1),h,stone)
    for side in (-1,1):
        for q in (-1,1):
            art.box(at(q*2.04,side*2.76,32.8),(2.08,.67,3.61),h,pale)
            art.box(at(side*2.76,q*2.04,32.8),(.67,2.04,3.61),h,pale)
        for z,rise in ((32.8,1.04),(35.75,.73)):
            art.box(at(0,side*2.76,z),(2.68,.67,rise),h,pale)
            if side==1 or z>34:
                art.box(at(side*2.76,0,z),(.67,2.68,rise),h,pale)
        for n in range(10):
            u=(n-4.5)*.55
            art.box(at(u,side*2.76,36.4),(.48,.54,rng.uniform(.26,.77)),h,pale)
            art.box(at(side*2.76,u,36.4),(.54,.48,rng.uniform(.21,.78)),h,pale)
    art.box(at(2,2.14,32.8),(1.13,1.12,5.05),h,stone)
    # Successive glacial ridges rise from a low shingle beach. Share the
    # slope with the tree roots so the forest follows the changing ridgeline.
    forest=lin(0x597A78)
    scree=lin(0xC1C5B9)
    for side in (-1,1):
        def slope(t, depth):
            u=178+side*(68+t*(850 if side>0 else 610))
            v=405-228*t+22*math.sin(9*t+side)+depth
            crest=(12+118*t**.94)*(1+.19*math.sin(15*t+side))
            z=crest*max(0,1-abs(depth-93)/93)**.87*min(1,8*t)
            return island(u,v,z-1.4)
        last=None
        for i in range(61):
            t=i/60
            row=[slope(t,d) for d in (0,4,22,47,76,93,136,186)]
            if last:
                for j in range(len(row)-1):
                    quad=(last[j],row[j],row[j+1],last[j+1])
                    picture(blocks,quad,[((x+.32*z)/13,(y+.51*z)/13) for x,y,z in quad])
                    blocks.colours[-4:]=[forest if z>LAKE+2 else scree for x,y,z in quad]
            last=row
        for i in range(1350):
            t=rng.uniform(.01,.995)
            dep=rng.uniform(6,125)
            x,y,z=slope(t,dep)
            height=rng.uniform(14,34)*min(1,.36+7*t)
            pine(x,y,z-5,height*.51,height,rng.randrange(4))
    # Granite-paved turnouts are lower than the road, outside the chase view.
    for d in (11211,11263):
        ledge,angle=site(k,d,11)
        art.box(ledge(0,0,-6),(17,9,4.74),angle,stone)
        for n in range(12):
            art.box(ledge(n*1.4-7.7,4,-1.26),(1.35,.56,.66),angle,pale)
        art.box(ledge(0,2,-.83),(3,.56,.14),angle,wood)
        art.box(ledge(0,1.7,-.48),(3,.14,.5),angle,wood)
        for s in (-1,1):
            art.box(ledge(s,1.75,-1.33),(.11,.14,1.14),angle,steel)

    marina(k,art)
    at,h=site(k,15706,16)
    z=ground(15706,16)-elevation(15706)+1.6
    art.box(at(0,0,z-4),(35,12,8.7),h,wood)
    art.roof(at(0,0,z+4.7),35,12,3.7,h,lin(0x435D4D))
    for side in (-1,1):
        picture(lodge,[at(u,side*6.13,z+t) for u,t in ((-18,0),(18,0),(18,8.7),(-18,8.7))],
                ((0,0),(1,0),(1,1),(0,1)))
        for x in (-7.8,7.8):
            art.roof(at(x,side*3.3,z+5),5.6,7.94,3.1,h+math.pi/2,lin(0x425F56))
        art.box(at(0,side*6.94,z-.5),(35,2.3,.53),h,wood)
        for u in range(-16,17,4):
            art.box(at(u,side*7.4,z),(.2,.21,3.7),h,white)
        art.box(at(0,side*7.33,z+3.5),(35,2.8,.23),h,lin(0x3B5947))
    for side in (-1,1):
        # Clapboard end walls, sash windows and porch posts meet the illustrated verandah.
        for j in range(22):
            art.box(at(side*17.54,0,z+j*.212),(.13,12.05,.10),h,lin(0x805B43))
        for v in (-3.4,0,3.4):
            art.box(at(side*17.65,v,z+1.25),(.11,2.38,2.2),h,lin(0xB3936C))
            art.box(at(side*17.73,v,z+1.36),(.08,2.15,1.96),h,lin(0x688594))
            art.box(at(side*17.79,v,z+1.35),(.045,.10,1.99),h,wood)
            art.box(at(side*17.79,v,z+2.25),(.045,2.16,.10),h,wood)
    for i in range(96):
        a=i*math.tau/96;b=(i+1)*math.tau/96;u=i%16/16;v=u+1/16
        if i//16%2:u,v=1-u,1-v
        def e(t,z):return 9100+16500*math.cos(t),14800*math.sin(t),z
        picture(rim,(e(a,LAKE-125),e(b,LAKE-125),e(b,LAKE+6400),e(a,LAKE+6400)),((u,0),(v,0),(v,1),(u,1)))
    return {'efforts':0}

THEME={'lay':route,'road_builder':road,'land_builder':land,'road_half_width':4.65,'terrain':{'sea':False},'land':{'mid':0x8E876F},'sky':[0xA5CADF,0x85B7DB,0x629BCC,0x518DD3,0x4279BE],'haze':0xBDD2DB,'light':[0xFFF1D1,1.48],'fill':[0xC1E1ED,0x958677],'sun_altitude':.87,'sun_azimuth':-.69}
