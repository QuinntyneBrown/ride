"""The R756 over Wicklow Gap, from the Hollywood approach toward Laragh."""
import math
from wicklow_landmarks import hollywood, intake, glendalough, boundaries, lookout, hummock, mining_valley, pilgrim_posts
from iten_landmarks import site, pictured, picture
from worldkit import Painted, lin, smooth

PROFILE=[[0, 160], [1100, 194], [2240, 239], [3060, 256], [3940, 245], [5100, 291], [6240, 337], [7130, 363], [8200, 427], [8680, 460], [9360, 451], [10150, 475], [11300, 403], [12800, 304], [13900, 229], [14870, 177], [15892.5, 145]]

def elevation(d):
    for (a,z),(b,y) in zip(PROFILE,PROFILE[1:]):
        if d<=b:return z+(y-z)*max(0,(d-a)/(b-a))
    return PROFILE[-1][1]

def heading(d):
    return .36*math.sin(d/393)+.53*math.sin((d-275)/730)+.14*math.sin(d/143)

def route(course,theme,bc):
    stages=bc.stages(course['plan']);length=stages[-1]['to'];rows=[];x=y=0
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;h=heading(d)
        rows.append(dict(d=d,x=x,y=y,z=elevation(d),h=h,k=heading(d+.5)-heading(d-.5),g=100*(elevation(d+.5)-elevation(d-.5))))
        x+=bc.STEP*math.cos(heading(d+.5*bc.STEP));y+=bc.STEP*math.sin(heading(d+.5*bc.STEP))
    return rows,stages,length,sum((s['to']-s['from'])*s['level'] for s in stages)/length,1

def ground(d,v):
    base=elevation(d)-.23
    e=max(0,abs(v)-4)
    slope=.12 if v>0 else -.16
    z=base+e*slope+min(1,e/8)*min(17,e*.21)*(math.sin(d/71+v/26)*.32+math.cos(d/140-v/37)*.45)
    # Enclose the glacial valley. Keep the water level and near bank fixed.
    if v < -238:
        valley = smooth(13700, 14420, d) * (1 - smooth(15410, 16000, d))
        z += valley * ((69 + 17*math.sin(d/123)) * smooth(238, 301, -v) + (62 + 36*math.sin(d/86)) * smooth(305, 480, -v))
        # Return the distant slope to meet the panorama on the descent.
        z += (1-valley)*smooth(11100, 11900, d)*smooth(267, 455, -v)*(66+10*math.sin(d/104))
    if v > 68:
        z += smooth(68, 365, v) * (21 + 13*math.sin(d/163+v/270) + 15*math.cos(d/211))
    # Cut two different basins. The upper is pumped storage; the lower is glacial.
    for a,side,along,across,station,water in ((8680,1,260,110,134,455),(14870,-1,550,130,150,145)):
        r=((d-a)/along)**2+((v*side-station)/across)**2
        if r<1.3:
            w=max(0,min(1,(1.3-r)*2.7));z=z*(1-w)+(water-3.7)*w
    spur=((d-14951)/78)**2+((v+40)/32)**2
    if spur<1.7:
        w=max(0,min(1,(1.7-spur)/.72));z=z*(1-w)+(elevation(14951)-4.2)*w
    if 2900<d<3260 and 6<v<108:
        basin = smooth(2900,2960,d) * (1-smooth(3190,3260,d))
        z -= max(0,z-252) * basin * smooth(6,11,v) * (1-smooth(35,108,v))
    return z
def cloud_light(d,v):
    # Broad cloud banks span the road and moor together.
    wave=.5+.31*math.sin(d/114+v/127)+.19*math.cos(d/47-v/52)
    light=.44+.56*wave
    return (light,light*.95+.05,light*.78+.22,1)

def road(r,st,length,col,bc):
    mesh=bc.Builder('R756Tarmac','terrain');mesh.colours=[];mesh.uvs=[]
    for i in range(len(r.s)-1):
        p=[r.at(j,v,.056) for j,v in ((i,-3.05),(i+1,-3.05),(i+1,3.05),(i,3.05))]
        picture(mesh,p,[(x/5,y/5) for x,y,z in p])
        mesh.colours[-4:]=[cloud_light(r.s[j]['d'],v) for j,v in ((i,-3),(i+1,-3),(i+1,3),(i,3))]
    mesh.build(col)
def sunbreak(d, v):
    return .69 + .31*smooth(-.7, .48, math.sin(d/74 + v/48) + .33*math.sin(d/19-v/24))


def land(r, col, theme, bc):
    # Use the existing detailed turf batch for the low valleys and sunlit
    # grass. Preserve the original peat texture on exposed, wetter ground.
    turf = bc.Builder('ValleyGrass', 'terrain')
    turf.colours = []
    peat = bc.Builder('WicklowPeat', 'terrain')
    peat.colours, peat.uvs = [], []
    last = None
    for i in range(0, len(r.s), 3):
        d = r.s[i]['d']
        row = []
        for v in (-500,-300,-235,-180,-140,-105,-75,-46,-23,-11,-4,0,4,11,23,46,75,105,140,180,235,300,500):
            x,y,_ = r.at(i,v)
            p = (x,y,ground(d,v))
            patch = math.sin(d/64+v/41) + .53*math.sin(d/22-v/13)
            meadow = d < 1850 or d > 12380
            grass = meadow or abs(v) >= 11
            if abs(v) > 250 and d > 14000:
                shade = 0x33432F if v > -400 else 0x586044
            elif meadow:
                shade = 0x899144 if patch > .22 else 0x607035
            else:
                shade = 0x846B43 if patch > .58 else 0x74703B if patch > -.54 else 0x694759
                if abs(v) < 20: shade = 0x58462C
            if not grass:
                shade = 0xDDFFD5 if patch < .27 else 0xFFC3EC
            c = lin(shade)
            sun = sunbreak(d, v)
            row.append((p, (c[0]*sun,c[1]*sun,c[2]*sun,1), grass))
        if last:
            for a,b,c,e in zip(last,last[1:],row[1:],row):
                quad = (a,e,c,b)
                points = [q[0] for q in quad]
                colours = [q[1] for q in quad]
                if all(q[2] for q in quad):
                    turf.quad(*points)
                    turf.colours.extend(colours)
                else:
                    picture(peat, points, [(x/8,y/8) for x,y,z in points])
                    # Avoid blending the valley palette into the bog twice.
                    peat.colours[-4:] = [colour if not q[2] else (.62,.88,.74,1) for q,colour in zip(quad,colours)]
        last = row
    turf.build(col)
    return peat.build(col),lambda x,y:elevation(r.s[r.tree.find((x,y,0))[1]]['d'])-.23


def scenery(k):
    art=Painted(k);plants=pictured(k,'WicklowFlora');water=pictured(k,'WicklowWater')
    rock=pictured(k,'WicklowGranite');vista=pictured(k,'WicklowRidges');signs=pictured(k,'WicklowSigns')
    road,peat,stone,light,iron,white,pine,slate=map(lin,(0x656465,0x68523D,0x96938B,0xC1BBA8,0x666A62,0xDEDACA,0x394F3C,0x6D6B68))
    def patch(mesh,pts,uv=(0,0,1,1)):
        a,b,c,e=uv;picture(mesh,pts,((a,b),(c,b),(c,e),(a,e)))
    def sprite(mesh,at,w,ht,uv):
        patch(mesh,[at(0,v,z) for v,z in ((w/2,0),(-w/2,0),(-w/2,ht),(w/2,ht))],uv)
    def sedge(at, w, height):
        sprite(plants,at,w,height,(.5,0,.75,1))
        plants.colours[-4:] = [(.19,.16,.085,1)]*2 + [(.41,.31,.10,1)]*2

    def pool(d,v,l,w,z,jag,phase):
        at,h=site(k,d,v)
        border=[]
        for i in range(44):
            a=i*math.tau/44;rr=1+jag*(math.cos(5*a+phase)*.65+math.sin(3*a-phase)*.35)
            x,y,_=at(l*math.cos(a)*rr,w*math.sin(a)*rr);border.append((x,y,z))
        cx,cy,_=at(0,0)
        for j in range(0,44,2):
            pts=((cx,cy,z),border[j],border[(j+1)%44],border[(j+2)%44])
            picture(water,pts,[(x/10,y/10) for x,y,_ in pts])
        return border
    def bush(d,v,idx,w,ht):
        at,_=site(k,d,v)
        base=ground(d,v)-elevation(d)
        if idx == 2:
            sedge(lambda x,y,z:at(x,y,base+z),w,ht)
            return
        sprite(plants,lambda x,y,z:at(x,y,base+z),w,ht,(idx/4,0,(idx+1)/4,1))
        # Darker woody base, flowering tips above. The atlas is also
        # shared with spruce and rushes.
        tip=(1,.49,1,1) if idx==0 else (1,.96,.41,1)
        plants.colours[-4:]=[(.4,.37,.39,1)]*2+[tip]*2
    for j,d in enumerate(range(-48,15965,9)):
        if j%2==0:
            stripe=[k.road.pos(d+x,v,.073) for x,v in ((-1.3,-.06),(1.3,-.06),(1.3,.06),(-1.3,.06))]
            art.face(stripe,(white,)*4)
        for side in (-1,1):
            for row in range(2):
                v=side*(k.rng.uniform(3.9,7.1) if row==0 else k.rng.uniform(10,35))
                if 2890<d<3200 and v>6:continue
                if 10145<d<10178 and v>0:continue
                if 6220<d<6300 and abs(v)<10:continue
                if 12055 < d < 12113 and (v < -5 or v > 12):continue
                if 143<d<190 and v>7:continue
                offset=k.rng.uniform(-2,2)
                idx=(j+row+side)%2;w=k.rng.uniform(1.5,3.5);ht=w*.48
                bush(d+offset,v,idx,w,ht)
            # Stagger clusters to leave sightlines to water, signs and sheep.
            if (d<1520 or 3250<d<5700 or 11000<d<12050 or 12125<d<14000) and (j%3!=0 or 90<d<420):
                lane=side*(4.72+.29*math.sin(j+side))
                bush(d+1.6*side,lane,0,2.85,1.6)
                bush(d+4.4+side*1.6,lane+side*.32,1,3.22,1.84)
            if (d<1520 or 12350<d<14150 or d>15240) and j%2==0:
                if 121 < d < 210 and side > 0:continue
                for row in range(2):
                    v=side*(16+row*17+k.rng.uniform(-4,4));at,h=site(k,d,v);bottom=ground(d,v)-elevation(d)
                    ht=k.rng.uniform(8,14);sprite(plants,lambda x,y,z:at(x,y,z+bottom),ht*.55,ht,(.75,0,1,1))
        if j%3==0:
            v=k.rng.choice((-1,1))*k.rng.uniform(5.9,32);at,h=site(k,d,v);bottom=ground(d,v)-elevation(d)
            r=k.rng.uniform(.31,1.7);p=[at(x*r,y*r,z*r+bottom) for x,y,z in ((-1,-.8,0),(1,-.65,0),(.87,.8,0),(-.64,1,0),(-.6,-.39,.65),(.57,-.53,.85),(.54,.53,.73),(-.37,.54,.6))]
            for f in ((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)):patch(rock,[p[i] for i in f])
    boundaries(k, art)
    lookout(k, art, ground, elevation)
    yellow = lin(0xE3B545)
    for d in range(-76, 16080, 4):
        if abs(d-8510) < 7 or abs(d-157) < 3 or abs(d-6259) < 3:
            continue
        for side in (-1, 1):
            points = [k.road.pos(d+u,side*2.81+v,.075)
                      for u,v in ((1,-.061),(3,-.061),(3,.061),(1,.061))]
            art.face(points,(yellow,)*4)
    for j,(d,v,l,w) in enumerate(((2990,17,11,4),(3030,23,16,7),(3073,19,17,6),(3090,33,20,5),(3135,21,13,8))):
        rim = pool(d,v,l,w,252.64,.24,j)
        for x,y,z in rim[::2]:
            radius = k.rng.uniform(.53, 1.4)
            hummock(art,x,y,z,radius,k.rng)
            for _ in range(3):
                a = k.rng.uniform(-1.25,1.25)
                def reed(u,offset,height):
                    return x+offset*math.sin(a), y+offset*math.cos(a), z+.03+height
                sedge(reed,radius*1.71,k.rng.uniform(.55,.81))
    bank=pool(8680,134,218,87,455,.045,0)
    for a,b in zip(bank,bank[1:]+bank[:1]):
        dx=b[0]-a[0];dy=b[1]-a[1];width=math.hypot(dx,dy)
        art.box(((a[0]+b[0])/2,(a[1]+b[1])/2,452.1),(width+.14,4.1,4.35),math.atan2(dy,dx),stone)
    at,h=site(k,8510,0)
    for i in range(32):
        def lane(n,v):
            x=3.0*n;y=3.3+1.52*n+v;return at(x,y,ground(8510+x,y)-elevation(8510)+.65)
        art.face((lane(i,-2),lane(i+1,-2),lane(i+1,2),lane(i,2)),(road,)*4)
    pool(14870,-150,432,104,145,.14,.9)
    at,h=site(k,14951,-40);base=ground(14951,-40)-elevation(14951)
    glendalough(k,art,base)
    # The steep shore is triangulated between -300 and -235. Interpolate
    # between these rows so the trees follow the exported surface.
    for start, stop, low, high, count in ((-40,430,23,46,128), (-40,430,-46,-23,128),
                                           (14280,15410,-300,-235,1670), (14430,15400,23,46,308),
                                           (14980,15160,-46,-23,60), (11630,13200,-180,-140,580)):
        for _ in range(count):
            d = k.rng.uniform(start, stop)
            if math.sin(d/39)+math.cos(d/118) < -1.51: continue
            t = k.rng.random()
            lane = low+(high-low)*t
            tree, _ = site(k,d,lane)
            bottom = ground(d,low)*(1-t) + ground(d,high)*t - elevation(d) - 1.55
            a = k.rng.uniform(-1.35, 1.35)
            def crown(x,y,z):
                return tree(y*math.sin(a), y*math.cos(a), z+bottom)
            height = k.rng.uniform(9,22)
            if low < -150 and t > .52:
                # Rounded crowns break up the darker conifer silhouettes.
                sprite(plants,crown,height*1.18,height*.83,(.25,0,.5,1))
                plants.colours[-4:] = [(.06,.10,.05,1)]*2 + [(.23,.39,.19,1)]*2
            else:
                sprite(plants,crown,.87*height,height,(.75,0,1,1))
                plants.colours[-4:] = [(.07,.11,.06,1)]*2+[(.38,.51,.34,1)]*2
    for start, stop, stride in ((119,168,2),(184,288,3),(2950,3190,3),(6080,6230,5),(10153,10184,4)):
        for d in range(start,stop,stride):
            lane = k.rng.uniform(4.16,6.33)
            if start == 10153: lane = -lane
            bush(d,lane,2,k.rng.uniform(1.6,3.35),k.rng.uniform(.81,1.35))
    mining_valley(k,art,ground,elevation)
    pilgrim_posts(k,art,ground,elevation)
    hollywood(k,art)
    intake(k,art)
    # Original race chalk and the bilingual summit/route signs.
    for j,d in enumerate((164,5970,8689,10176,14380)):
        at,h=site(k,d,-4.1);art.tube(at(0,0,-.23),.061,.061,2.3,iron,iron,7)
        sprite(signs,lambda x,y,z:at(x,y,z+1.2),2.38,.98,(0,0,.5,1))
    for j,d in enumerate((95,116,133,6070,10090)):
        pts=[k.road.pos(d+x,v,.091) for x,v in ((-1.15,1.32),(-1.15,-1.32),(1.15,-1.32),(1.15,1.32))]
        patch(signs,pts,(.5,0,1,1))
    for j in range(72):
        a=j*math.tau/72;b=(j+1)*math.tau/72;u=j%18/18;v=u+1/18
        if j//18%2:u,v=1-u,1-v
        def rim(t,z):return 7100+17500*math.cos(t),12500*math.sin(t),z
        patch(vista,(rim(a,-880),rim(b,-880),rim(b,2780),rim(a,2780)),(u,0,v,1))
    return {'efforts':0}
THEME={'lay':route,'road_builder':road,'land_builder':land,'road_half_width':2.9,'terrain':{'sea':False},'land':{'mid':0x7D795E},'sky':[0xCBD0D1,0xCDD1D1,0xB3C1CA,0x9DAFBC,0x829BAF],'haze':0xB5BEBD,'light':[0xF2E3C9,1.17],'fill':[0xD7DFE3,0xAAA799],'sun_altitude':.52,'sun_azimuth':-.76}
