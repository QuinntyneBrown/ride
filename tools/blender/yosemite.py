"""Northside Drive on the floor of Yosemite Valley."""
import math
import random
from arenberg import beam
from iten_landmarks import site, pictured, picture
from worldkit import Painted, lin

PROFILE=[[0, 1213], [980, 1214], [2900, 1218], [3950, 1214], [4820, 1216], [6110, 1212], [6910, 1213], [8270, 1216], [9640, 1219], [11130, 1222], [12740, 1220], [13150, 1221]]

def elevation(d):
    for (a,z),(b,y) in zip(PROFILE,PROFILE[1:]):
        if d<=b:return z+(y-z)*max(0,(d-a)/(b-a))
    return PROFILE[-1][1]

def heading(d):
    return .13*math.sin(d/378)+.18*math.sin(d/903)+.06*math.sin(d/151)

def route(course,theme,bc):
    stages=bc.stages(course['plan']);length=stages[-1]['to'];rows=[];x=y=0
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;h=heading(d)
        rows.append(dict(d=d,x=x,y=y,z=elevation(d),h=h,k=heading(d+.5)-heading(d-.5),g=100*(elevation(d+.5)-elevation(d-.5))))
        x+=bc.STEP*math.cos(heading(d+.5*bc.STEP));y+=bc.STEP*math.sin(heading(d+.5*bc.STEP))
    return rows,stages,length,sum((s['to']-s['from'])*s['level'] for s in stages)/length,1

def river_edge(d):
    return 5.3 + (1-math.exp(-((d-6920)/150)**2))*(6+4*math.cos(d/90)+2*math.sin(d/43))

def ground(d,v):
    verge=max(0,abs(v)-4)
    base=elevation(d)-.16+min(2,verge/10)*math.sin(d/47+v/32)*.55
    if 5440 < d < 8000 and v < -4:
        gap = -v-river_edge(d)
        if 0 < gap < 58:
            return elevation(d)-.16-min(3.9, gap*.28, (58-gap)*.145)
    # Bring the gravel up to the tarmac without a hard step at the edge.
    return base + .196 * max(0, min(1, (5.5-abs(v))/1.7))
def canopy(d):
    # Ease shade out as the road reaches an open meadow or the Merced.
    return min(1, *(max(0, (abs(d-centre)-span)/60) for centre,span in
                    ((3040,415),(4820,320),(6780,974),(9660,310),(12740,460))))

def road(r,st,length,col,bc):
    m=bc.Builder('NorthsideAsphalt','terrain');m.colours=[];m.uvs=[]
    for i in range(len(r.s)-1):
        p=[r.at(j,v,.055) for j,v in ((i,-3.8),(i+1,-3.8),(i+1,3.8),(i,3.8))]
        for_uv = [(r.s[j]['d'],1-v) for j,v in ((i,-3.8),(i+1,-3.8),(i+1,3.8),(i,3.8))]
        picture(m,p,for_uv)
        m.colours[-4:] = [(1,canopy(d),1,1) for d,_ in for_uv]
    m.build(col)
CLEARINGS = ((2900, 1, None), (4820, -1, 4860), (9640, 1, 9700), (12740, 1, None))

def meadow_light(d, v):
    # Bake the darker forest floor in the existing vertex colour. Keep the
    # meadow itself sunlit and open towards the two waterfalls.
    for centre, side, fall in CLEARINGS:
        if abs(d - centre) > 385 or side * v < 0:
            continue
        gap = abs(d - centre - (fall - centre) * abs(v) / 200) if fall else 100
        shade = min(1, max(0, (gap - 11) / 16), max(0, (385 - abs(d - centre)) / 70))
        depth = math.exp(-((abs(v) - 109 - 8 * math.sin(d / 31)) / 54) ** 2)
        return 1 - shade * depth * (.81 + .08 * math.cos(d / 8))
    return 1

def land(r,col,theme,bc):
    m=bc.Builder('ValleyMeadow','terrain');m.colours=[];m.uvs=[];last=None
    for i in range(0,len(r.s),3):
        d=r.s[i]['d'];row=[]
        for v in (-1000,-440,-180,-98,-79,-72,-64,-59,-54,-46,-32,-21,-13,-9,-6,-5.5,-3.8,0,3.8,5.5,13,28,63,130,290,590,1150):
            x,y,_=r.at(i,v);row.append(((x,y,ground(d,v)), meadow_light(d,v), (d, 1-v)))
        if last:
            for a,b,c,e in zip(last,last[1:],row[1:],row):
                points, light, coords = zip(a, e, c, b)
                picture(m, points, coords)
                m.colours[-4:] = [(value, canopy(t), 1, 1) for value,(t,_) in zip(light,coords)]
        last=row
    return m.build(col),lambda x,y:elevation(r.s[r.tree.find((x,y,0))[1]]['d'])-.16

def valley_rim(mesh):
    """Two continuous ridges, including the head and mouth of the valley.
    Use world coordinates here. Large lateral offsets from road bends fold over.
    """
    for layer, radius in enumerate((980, 1960)):
        rng = random.Random(508 + layer)
        corners = [(-radius, -radius), (13100+radius, -radius),
                   (13100+radius, radius+520), (-radius, radius+520)]
        path = []
        for (x,y), (u,v) in zip(corners, corners[1:]+corners[:1]):
            n = math.ceil(math.hypot(x-u, y-v)/34)
            for j in range(n):
                path.append((x+(u-x)*j/n, y+(v-y)*j/n))
        dark, light = ((0x153345, 0x486680), (0x344D6A, 0x7393AE))[layer]
        last = first = None
        for i,(x,y) in enumerate(path+[path[0]]):
            t = i*math.tau/len(path)
            wave = math.sin(19*t)+.48*math.cos(47*t)+.28*math.sin(93*t)
            height = (185+layer*385)*(1+.35*wave+rng.uniform(-.054,.054))
            ridge = 56*wave+rng.uniform(-22,22)
            row = []
            for f in (0,.35,.75,1):
                inset = (1-f)**2*275 + ridge + rng.uniform(-15,15)
                row.append((x+inset*(1 if x<0 else -1 if x>13100 else 0),
                            y+inset*(1 if y<0 else -1 if y>520 else 0),
                            1170+f*height))
            if first is None:
                first = row
            if i == len(path):
                row = first
            if last:
                shade = rng.uniform(.55,1)
                for j in range(3):
                    points = [last[j], row[j], row[j+1], last[j+1]]
                    picture(mesh, points, [(a/170+b/230,z/175) for a,b,z in points])
                    mesh.colours[-4:] = [tuple(shade*(a+(b-a)*f) for a,b in
                        zip(lin(dark)[:3],lin(light)[:3]))+(1,) for f in
                        (j/3,j/3,(j+1)/3,(j+1)/3)]
            last = row


def scenery(k):
    art=Painted(k); granite=pictured(k,'SierraGranite');trees=pictured(k,'YosemiteTrees');signs=pictured(k,'ParkSigns');water=pictured(k,'MercedWater'); visitors=pictured(k,'ParkVisitors')
    wood,iron,pale,rock,cream,green,sand,gold=map(lin,(0x957657,0x4D5951,0xD3C5A8,0x96948C,0xE2D9C4,0x567047,0xCABB94,0xDABD68))
    def quad(mesh,pts,uv=(0,0,1,1)):
        a,b,c,e=uv
        if mesh is trees:
            inset = math.copysign(.004,c-a)
            a,c=a+inset,c-inset
        picture(mesh,pts,((a,b),(c,b),(c,e),(a,e)))
    valley_rim(granite)
    # The camera stays on the valley floor. Trace each crest across its face
    # and pull the ends back into the surrounding ridges.
    def escarpment(station, offset, width, height, crest, nose):
        rng = random.Random(station)
        at, _ = site(k, station, offset)
        side = math.copysign(1, offset)
        prev = None
        sections = 96
        for i in range(sections + 1):
            t = i/sections
            u = t*(len(crest)-1)
            j = min(len(crest)-2, int(u))
            crown = crest[j]+(crest[j+1]-crest[j])*(u-j)
            dome = station == 12950
            buttress = (math.exp(-((t-nose-.08)/.25)**2) if dome else
                        max(0, 1-abs(t-nose)*4.5))
            shoulder = math.sin(19*t+station)+.42*math.sin(51*t)+rng.uniform(-.25,.25)
            top = height*(crown+.016*shoulder+rng.uniform(-.009,.009))
            row = []
            for level in range(13):
                z = level/12
                # Talus apron, granite flutes, then a rolled lip.
                apron = (1-z)**6
                x = (t-.5)*width + 19*math.sin(t*19+z*2) + rng.uniform(-3,3)
                cut = (1-buttress)*height*.25 - 22*shoulder
                depth = cut + height*(.13*z**8-.24*apron+.07*z)
                depth += 260*abs(t*2-1)**5 + rng.uniform(-3,3)
                point = at(x,side*depth,z*top-22)
                row.append((point,(x/510,(z*top-22)/335)))
            if prev:
                for k0 in range(12):
                    points, coords = zip(prev[k0],row[k0],row[k0+1],prev[k0+1])
                    picture(granite, points, coords)
                    # Bake the incidence of raking light and deep shadow on
                    # the sheltered side of the Nose into the green channel.
                    a,b,_,c = points
                    dx,dy = b[0]-a[0], (b[1]-a[1])*side
                    slope = dy/math.hypot(dx,dy)
                    roll = (c[1]-a[1])*side/max(1,c[2]-a[2])
                    sun = .38-.45*slope+.54*roll+.19*math.sin(shoulder*3+k0*.45)
                    if dome and t>nose and k0>=10:
                        sun = .91
                    elif nose < t < nose+.14:
                        sun *= .23
                    shade = max(.04,min(1,sun))
                    granite.colours[-4:] = [(1,shade,1,1)]*4
                # Return the crest towards the high country. Without these
                # sloping ends the sheer face reads edge-on as a paper fin.
                summit, _ = row[-1]
                back = at(x, side*(depth+490), top*.55-35)
                foot = at(x, side*(depth+720), -24)
                for a,b,c,e in ((prev[-1][0],summit,back,last_back),
                                (last_back,back,foot,last_foot)):
                    picture(granite,(a,b,c,e),[(u/430+v/330,z/470) for u,v,z in (a,b,c,e)])
                    granite.colours[-4:] = [(1,.24,1,1)]*4
            last_back = at(x, side*(depth+490), top*.55-35)
            last_foot = at(x, side*(depth+720), -24)
            prev = row

    escarpment(3290, 1030, 1890, 900,
                [.29,.39,.46,.52,.57,.85,.98,1,.96,.91,.87,.84,.79,.74,.63,.52,.38,.26], .38)
    escarpment(12950, 1130, 1800, 825,
                [.14,.22,.29,.36,.4,.42,.54,.63,.99,1,1,.987,.94,.885,.78,.56,.47,.41,.32,.31,.19], .4)
    for d,v,w,ht in ((4680,-625,1470,325),(9676,595,1810,530),
                     (10250,805,1635,434),(6860,950,2140,538),(8130,-880,1960,449)):
        escarpment(d,v,w,ht,[.23,.42,.51,.48,.72,.88,.87,1,.89,.85,.64,.61,.38,.31,.19],.51)
    # Cross-sections through the lips and stepped channel. The wings turn
    # back into the main wall so there is no floating edge seen from upstream.
    for station,side,bands in (
        (4860,-1,[(-6,188),(52,205),(127,218),(146,224),(150,260)]),
        (9700,1,[(-6,192),(60,214),(71,237),(85,250),(103,287),(164,300),(209,311),(215,350)])):
        at,_=site(k,station)
        rng = random.Random(station)
        previous = None
        for j in range(-32,33):
            x = j*7
            flank = min(1,abs(x)/65)
            spur = 17*math.sin(x/18)+9*math.sin(x/9)+rng.uniform(-3,3)
            row=[]
            for z,depth in bands:
                wing = depth + (x/200)**4*535
                inset = flank*(spur-24+rng.uniform(-3,3))
                lift = z + flank*(.14*z+spur)*min(1,max(0,z/80))
                row.append(at(x,side*(wing+inset),lift))
            if previous:
                for i in range(len(row)-1):
                    points = previous[i],row[i],row[i+1],previous[i+1]
                    picture(granite,points,[(u/113+v/197,z/95) for u,v,z in points])
                    light = (.06+.75*flank)*rng.uniform(.53,1.2)
                    granite.colours[-4:] = [(1,light,1,1)]*4
            previous = row
    at,h=site(k,3290,1270)
    for j in range(5):
        x=-170+j*10;z=427+j*7
        art.tube(at(x,-290,z),1.5,1.15,3.1,iron,gold,6)
    # Dark, broken rows behind the large foreground trunks. Stagger their
    # bearings to avoid an edge-on view on the straighter parts of the drive.
    grove = random.Random(154)
    for d in range(-60,13320,5):
        for side in (-1,1):
            if canopy(d)<.5 and (side>0) != (4400<d<8000):
                continue
            offset = side*grove.uniform(25,58)
            at,_ = site(k,d,offset)
            cell = grove.choice((0,1,1,3))
            height = grove.uniform(17,39)
            span = height*grove.uniform(.20,.33)
            base = ground(d,offset)-elevation(d)-.5
            quad(trees, [at(x,-side*x*.95,base+z) for x,z in
                        ((-span,0),(span,0),(span,height),(-span,height))],
                 (cell/4,0,(cell+1)/4,1))
            trees.colours[-4:] = [(.16,.24,.29,1)]*2+[(.65,.83,.91,1)]*2
    for j,d in enumerate(range(-50,13210,9)):
        for side in (-1,1):
            meadow=((2490<d<3710 or 9270<d<10080 or d>12100) and side==1) or ((4430<d<5210 or 5730<d<7850) and side==-1)
            if not meadow or j%9==0:
                for row in range(1+(1 if not meadow and j%2==0 else 0)):
                    off=side*(k.rng.uniform(8.5,23) if row==0 and not meadow else k.rng.uniform(32,90));a,b=site(k,d+k.rng.uniform(-3,3),off)
                    if meadow and abs(off)<65:continue
                    idx=grove.choice((0,0,1,1,2,3))
                    ht=k.rng.uniform(15,31)
                    w=ht*(.49 if idx!=2 else .92)
                    lift=ground(d,off)-elevation(d)-.33
                    for axis in (0,1):
                        quad(trees,[a(x if not axis else 0,x if axis else 0,z+lift) for x,z in ((-w/2,0),(w/2,0),(w/2,ht),(-w/2,ht))],(idx/4,0,(idx+1)/4,1))
                        trees.colours[-4:] = [(.34,.39,.51,1)]*2+[(1,1,.92,1)]*2
            if j%5==0 and not (side<0 and 5440<d<8000):
                v=side*k.rng.uniform(6.2,10);a,b=site(k,d,v);rad=k.rng.uniform(.35,1.12)
                art.tube(a(0,0,-.33),rad,rad*.45,rad*.78,rock,pale,7,cap=rock)
        if 2550<d<3550 or 12000<d<13000:
            a,b=site(k,d,5.6)
            art.box(a(0,0,-.19),(.18,.21,1.39),b,wood)
            for z in (.47,.98):beam(art,a(0,0,z),k.road.pos(d+9,5.6,z+.02),.097,wood)
    # The far bank of each meadow is a broken forest, not an empty horizon.
    # One broadside card per distant tree shares the existing grove batches.
    # Keep this RNG separate so adding trees never moves a roadside object.
    forest = random.Random(2646)
    for centre, side, fall in CLEARINGS:
        for row, depth in enumerate((88, 139)):
            for station in range(centre - 335, centre + 336, 5):
                d = station + forest.uniform(-2, 2)
                offset = depth + forest.uniform(-12, 12) + 8 * math.sin(d / 31)
                # Leave an opening along the line of sight to the spray.
                if fall and abs(d - centre - (fall - centre) * offset / 200) < 16:
                    continue
                at, _ = site(k, d, side * offset)
                height = (19 + 6 * row + 4 * math.sin(d / 21)) * forest.uniform(.66, 1.31)
                width = height * forest.uniform(.46, .68)
                base = ground(d, side * offset) - elevation(d) - .4
                cell = forest.choice((0, 1, 1, 3))
                left, right = cell / 4, (cell + 1) / 4
                if forest.random() < .5:
                    left, right = right, left
                quad(trees, [at(x, 0, base + z) for x, z in
                             ((-width/2, 0), (width/2, 0), (width/2, height), (-width/2, height))],
                     (left, 0, right, 1))
    # Gravel bars and broken lines of pines on the far bank.
    bank = random.Random(6910)
    for d in range(5450,7990,4):
        reach = river_edge(d)
        a,_=site(k,d,-reach-bank.uniform(65,91))
        ht=bank.uniform(12,31)
        span=ht*bank.uniform(.21,.35)
        cell=bank.choice((0,1,3))
        quad(trees,[a(x,0,z-.9) for x,z in ((-span,0),(span,0),(span,ht),(-span,ht))],
             (cell/4,0,(cell+1)/4,1))
        if abs(d-6920)<230:
            # A second, lower bank fills the gaps between the trunks.
            for w in (0,2):
                a,_=site(k,d+w,-reach-bank.uniform(57,62))
                cell=bank.choice((1,2,3))
                height=bank.uniform(4,12)
                quad(trees,[a(x,0,z-.85) for x,z in ((-3,0),(3,0),(3,height),(-3,height))],
                     (cell/4,0,(cell+1)/4,1))
        if abs(d-6920)<140:
            for j in range(4):
                x = d+bank.uniform(-2,2)
                gap = bank.uniform(50,56)
                p = k.road.pos(x,-river_edge(x)-gap,-.16-(58-gap)*.145)
                rad=bank.uniform(.17,.98)
                art.tube(p,rad,rad*.48,rad*.78,rock,pale,7,cap=pale)
    for d in range(5460,7980,12):
        a=river_edge(d);b=river_edge(d+12)
        pts=[]
        for t,v in ((d,-a),(d+12,-b),(d+12,-b-58),(d,-a-58)):
            pts.append(k.road.pos(t,v,-.84))
        # Merced coordinates, metres downstream and out from the beach.
        picture(water,pts,((d,1),(d+12,1),(d+12,-57),(d,-57)))
        for near,far,drop in ((0,3,.28),(58,52,.145)):
            beach = [k.road.pos(t,-edge-dist,-.1-drop*abs(dist-near))
                     for t,edge,dist in ((d,a,near),(d+12,b,near),(d+12,b,far),(d,a,far))]
            art.face(beach if near else beach[::-1],(sand,pale,sand,pale))

    # A gently cambered timber footbridge. Tie the diagonal braces and
    # paired stringers into the same piers, with a clear span over the pool.
    at,h=site(k,6931,-4.35)
    oak, rail, tar = map(lin,(0x895236,0xD49A5E,0x412E29))
    def deck(n):
        return -.07+1.12*math.sin(n*math.pi/62)
    for n in range(124):
        art.box(at(0,-n/2,deck(n/2)),(3.42,.506,.16),h,oak if n%3 else wood)
    for x in (-1.57,1.57):
        for n in range(0,61,3):
            a,b = deck(n),deck(n+3)
            beam(art,at(x,-n,a-.15),at(x,-n-3,b-.15),.26,tar)
            beam(art,at(x,-n,a),at(x,-n,a+1.23),.14,oak)
            for z in (.55,1.15):
                beam(art,at(x,-n,a+z),at(x,-n-3,b+z),.115,rail)
            beam(art,at(x,-n,a+.12),at(x,-n-3,b+1.1),.09,oak)
            if n%12==0:
                beam(art,at(x,-n,-4.3),at(x,-n,a),.42,tar)
                for sign in (-1,1):
                    beam(art,at(x,-n,-.66),at(x,-n+sign*2.1,a-.09),.23,oak)
    for j,d in enumerate((183,2880,4829,6880,9647,12790)):
        side = 1 if d == 6880 else -1
        at,h=site(k,d,side*5.3)
        for v in (-.95,.95):art.box(at(0,v,-.2),(.16,.18,1.48),h,wood)
        row,cell=divmod((0,1,3,4,2,5)[j],3)
        quad(signs,[at(0,v,z) for v,z in ((1.45,.88),(-1.45,.88),(-1.45,2.17),(1.45,2.17))],(cell/3,(1-row)/2,(cell+1)/3,1-row/2))
        for n in range(3):
            a,_=site(k,d+5*n+5,side*(5.2+.27*n));i=(j+n)%4
            quad(visitors,[a(0,v,z) for v,z in ((1.25,0),(-1.25,0),(-1.25,1.84),(1.25,1.84))],(i/4,0,(i+1)/4,1))
    return {'efforts':0}
THEME={'lay':route,'road_builder':road,'land_builder':land,'road_half_width':3.5,'terrain':{'sea':False},'land':{'mid':0x8F9761},'sky':[0xFFE8C7,0x9FD8F1,0x459ED6,0x1459A1,0x07285D],'haze':0x92BEDD,'light':[0xFFE9BE,1.32],'fill':[0xCBDDEA,0xA9AA91],'sun_altitude':.71,'sun_azimuth':-.87}
