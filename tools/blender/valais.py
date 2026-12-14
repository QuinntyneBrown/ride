"""Valais summer meadows, old larch villages and the silent lifts above the Rhône."""
import math
from bisect import bisect_left
from arenberg import beam
from iten_landmarks import site,pictured,picture
from worldkit import Painted,lin

PROFILE=[[0, 1375], [800.0, 1386.44], [1600.0, 1415.08], [2000.0, 1417.36], [3600.0, 1474.64], [4400.0, 1489.52], [6000.0, 1546.8], [6800.0, 1561.68], [8400.0, 1618.96], [9200.0, 1633.84], [10800.0, 1691.12], [11600.0, 1706.0], [12000.0, 1708.28]]
def elevation(d):
    for (a,z),(b,y) in zip(PROFILE,PROFILE[1:]):
        if d<=b:return z+(y-z)*max(0,(d-a)/(b-a))
    return PROFILE[-1][1]

def heading(d):
    # Traverses turn back on the sunny slope above the Rhône.
    return .11*math.sin(d/283)+1.22*math.tanh(3.2*math.sin((d-690)*math.pi/1220))
def route(course,theme,bc):
    st=bc.stages(course['plan']);length=st[-1]['to'];x=y=0;rows=[]
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;h=heading(d)
        rows.append(dict(d=d,x=x,y=y,z=elevation(d),h=h,k=heading(d+.5)-heading(d-.5),g=100*(elevation(d+.5)-elevation(d-.5))))
        x+=bc.STEP*math.cos(heading(d+bc.STEP/2));y+=bc.STEP*math.sin(heading(d+bc.STEP/2))
    return rows,st,length,sum((s['to']-s['from'])*s['level'] for s in st)/length,1

def road(r,st,length,col,bc):
    m=bc.Builder('StationRoad','terrain');m.colours=[];m.uvs=[]
    for i,p in enumerate(r.s[:-1]):
        for a,b,za,zb in ((-3.2,0,.04,.1),(0,3.2,.1,.04)):
            pts=(r.at(i,a,za),r.at(i+1,a,za),r.at(i+1,b,zb),r.at(i,b,zb))
            # Meter coordinates drive the two edge lines on the crowned surface.
            picture(m,pts,[(a,0),(a,1),(b,1),(b,0)])
    m.build(col)
def land(r,col,theme,bc):
    m=bc.Builder('AlpineMeadow','terrain');m.colours=[];m.uvs=[]
    xs=[p['x'] for p in r.s];ys=[p['y'] for p in r.s]
    ox,oy,oz=r.pos(11777);oh=heading(11777)
    def height(x,y):
        j=max(1,min(len(xs)-1,bisect_left(xs,x)));a,b=r.s[j-1:j+1]
        base=a['z']+(b['z']-a['z'])*(x-a['x'])/max(.01,b['x']-a['x'])
        _,i,dist=r.tree.find((x,y,0));p=r.s[i]
        raw=base+min(18,dist*.061)*(math.sin(x/77)*math.cos(y/89)+.42*math.sin(y/49))
        weight=max(0,min(1,(dist-5)/34))
        z=p['z']-.55+(raw-p['z'])*weight
        # Keep the road corridor and village sites low, raise the treeline.
        cross=(y-p['y'])*math.cos(p['h'])-(x-p['x'])*math.sin(p['h'])
        slope=max(0, min(1,(cross-14)/90))
        z += min(79, max(0, dist-18)*.39)*slope*(.8+.17*math.sin(p['d']/256))
        along=(x-ox)*math.cos(oh)+(y-oy)*math.sin(oh)
        down=(x-ox)*math.sin(oh)-(y-oy)*math.cos(oh)
        if down>4 and abs(along)<180:
            fade=max(0,min(1,(180-abs(along))/55))
            z-=min(76,(down-4)*.32)*fade*min(1,dist/12)
        return z
    # Bridge the four-metre road samples to the coarser ground grid.
    for i in range(len(r.s)-1):
        for side in (-1,1):
            for a,b,z0,z1 in ((3.2,4.45,.04,-.13),(4.45,6.6,-.13,-.95)):
                pts=(r.at(i,side*a,z0),r.at(i+1,side*a,z0),r.at(i+1,side*b,z1),r.at(i,side*b,z1))
                picture(m,pts,[(x*.1,y*.1) for x,y,_ in pts])
    last=None
    for x in range(int(min(xs))-380,int(max(xs))+385,9):
        row=[(x,y,height(x,y)) for y in range(int(min(ys))-300,int(max(ys))+310,9)]
        if last:
            for a,b,c,d in zip(last,last[1:],row[1:],row):
                pts=(a,d,c,b);picture(m,pts,[(x*.1,y*.1) for x,y,_ in pts])
        last=row
    return m.build(col),height

def banks(k,art,tree):
    plants=pictured(k,'AlpineFlowers')
    rng=k.rng
    # Meadow sweeps alternate with thick stands of larch, leaving the exits open.
    for i in range(2360):
        d=rng.uniform(-60,12130)
        side=rng.choice((-1,1))
        dense=(3010<d<4250 or 5230<d<6150 or 7370<d<8650 or 9540<d<10900)
        close=(120<d<240 or 2210<d<2530 or 4510<d<4730 or 6610<d<6900 or 8820<d<9120)
        if 11370<d and side<0:
            continue
        v=rng.uniform(53 if close else 10 if dense else 28,106 if dense else 181)
        x,y,z=k.road.pos(d,v*side)
        _,_,distance=k.road.tree.find((x,y,0))
        if distance<9:
            continue
        root,_=site(k,d,v*side)
        height=rng.uniform(8,20)
        tree(root,height*rng.uniform(.31,.53),height,rng.randrange(4))

    for d in range(-68,12110,5):
        if 2280<d<2470 or 8880<d<8990:
            continue
        full=d<310 or 4510<d<4700 or 6520<d<6860 or d>11610
        for side in (-1,1):
            for i in range(4 if full else 1):
                s=d+rng.random()*5
                v=(3.98+rng.random()**2*.78)*side
                at,_=site(k,s,v)
                index=rng.randrange(4)
                height=rng.uniform(.81,1.25)
                width=rng.uniform(.85,1.86)
                # Upright clusters seen end-on and side-on as the rider passes.
                for angle in (-.81,.81):
                    c,sn=math.cos(angle),math.sin(angle)
                    pts=[at(x*c,x*sn,z-.33-.3*max(0,abs(v+x*sn)-4.15)) for x,z in
                         ((-width/2,0),(width/2,0),(width/2,height),(-width/2,height))]
                    a=index/4+.002;b=a+.246
                    picture(plants,pts,[(a,0),(b,0),(b,1),(a,1)])

    # Swiss roadside posts have a vertical strip to the right and two discs to the left.
    white,black,light=map(lin,(0xf4f4ea,0x161f2d,0xfffdec))
    for d in range(20,12050,48):
        if 2250<d<2500 or 8870<d<9030 or 6640<d<6830:
            continue
        for side in (-1,1):
            at,h=site(k,d,side*3.61)
            art.box(at(0,0,-.46),(.12,.14,1.42),h,white)
            art.box(at(0,0,.56),(.124,.146,.31),h,black)
            for z in ([.61] if side<0 else [.61,.75]):
                art.box(at(-.066,0,z),(.02,.063,.19 if side<0 else .069),h,light)

def scenery(k):
    art=Painted(k);houses=pictured(k,'ValaisTimber');trees=pictured(k,'ValaisPines');rim=pictured(k,'ValaisRange');clad=pictured(k,'MazotLogs');valley=pictured(k,'RhoneValley');sign=pictured(k,'ValaisSigns')
    white,stone,slate,wood,iron,glass,earth,leaf,bell=map(lin,(0xdddcd0,0x9a978c,0x687178,0x644b3b,0x545e60,0x859cab,0x75614d,0x79844f,0xb6a06c))
    def panel(mesh,pts,idx,count):
        a=idx/count;b=(idx+1)/count;picture(mesh,pts,((a+.001,0),(b-.001,0),(b-.001,1),(a+.001,1)))
    def tree(at,w,h,idx):
        x,y,_=at(0,0);z=k.height_at(x,y)-at(0,0)[2]-.28
        for c,s in ((1,0),(0,1)):
            panel(trees,[at(c*u,s*u,z+v) for u,v in ((-w/2,0),(w/2,0),(w/2,h),(-w/2,h))],idx,4)
    banks(k,art,tree)
    for idx,(d,v) in enumerate(((175,5),(2360,-5),(4690,-5),(6745,5),(8950,5),(11795,-5))):
        at,h=site(k,d,v)
        panel(sign,[at(0,y,z) for y,z in ((-1.05,0),(1.05,0),(1.05,3.4),(-1.05,3.4))],idx%3,3)
    def chalet(d,v,idx,w,depth,high):
        at,h=site(k,d,v)
        x,y,z=at(0,0);ground=k.height_at(x,y)-z
        base=ground+(1.35 if idx==1 else .01)
        if idx==1:
            for u in (-depth*.34,depth*.34):
                for a in (-w*.34,w*.34):
                    art.tube(at(u,a,ground),.39,.33,.91,stone,stone,7,cap=stone)
                    art.tube(at(u,a,ground+.88),.84,.91,.23,stone,stone,9,cap=stone)
        art.box(at(0,0,base),(depth,w,high*.67),h,wood)
        for s in (-1,1):
            facade_height=high*.69 if idx==1 else high
            panel(houses,[at(s*(depth/2+.06),y,base+z) for y,z in ((-w/2,0),(w/2,0),(w/2,facade_height),(-w/2,facade_height))],idx,4)
            if idx!=3:
                picture(clad,[at(u,s*(w/2+.045),base+z) for u,z in ((-depth/2,0),(depth/2,0),(depth/2,high*.68),(-depth/2,high*.68))],((0,0),(4,0),(4,2),(0,2)))
            for u in (-depth*.28,0,depth*.28):
                art.box(at(u,s*(w*.5+.05),base+high*.27),(1.05,.15,1.31),h,white)
                art.box(at(u,s*(w*.5+.14),base+high*.28),(.81,.08,1.13),h,glass)
            for j in range(8):
                art.box(at(0,s*(w*.5+.015),base+j*high*.081),(depth,.08,.075),h,wood)
        art.roof(at(0,0,base+high*.68),depth+.6,w+.66,high*.26,h,slate)
        if idx==3:
            art.box(at(-depth*.3,-w*.52,base),(2.7,2.7,high+2.8),h,white)
            art.tube(at(-depth*.3,-w*.52,base+high+2.8),2.05,.13,4.8,slate,iron,4,cap=iron)
    for d,v,idx,w,dep,high in ((2375,-14,1,8,7,6.5),(2403,17,0,13,12,9),(2441,-24,2,13,11,11),(2473,-18,0,12,11,8),(8964,-19,3,11,15,9),(8986,17,2,12,11,8),(9029,-27,0,13,10,9),(11797,-53,0,11,12,8)):
        chalet(d,v,idx,w,dep,high)
    # An idle summer chairlift climbs across the road; the seats stay under the sagging cable.
    at,h=site(k,4700)
    def lift(v):
        x,y,_=at(v*.22,v);return x,y,k.height_at(x,y)+10.6
    for v in (-84,-29,26,81):
        x,y,z=lift(v)
        art.tube((x,y,z-10.9),.39,.27,10.55,iron,iron,8,cap=iron)
        art.box((x,y,z-.54),(5.4,.4,.34),h,iron)
    for v0 in (-84,-29,26):
        for side in (-1,1):
            pts=[]
            for j in range(13):
                t=j/12;v=v0+55*t;x,y,z=lift(v);u=side*2.25
                pts.append((x+u*math.cos(h),y+u*math.sin(h),z-.85*math.sin(math.pi*t)))
            for a,b in zip(pts,pts[1:]):beam(art,a,b,.072,iron)
            for a in (pts[3],pts[9]):
                x,y,z=a;art.tube((x,y,z-1.9),.065,.065,1.9,iron,iron,5)
                art.box((x,y,z-2.19),(1.9,.64,.18),h,wood);art.box((x,y+.23,z-2.04),(1.9,.12,.64),h,glass)
    # Place the Rhône valley below the rider, beyond the modelled vine rows.
    view,_=site(k,11777)
    for j in range(18):
        a=(j-9)*17;b=a+17
        def valley_point(u,z):return view(u,-118+.0016*u*u,z)
        picture(valley,(valley_point(a,-38),valley_point(b,-38),valley_point(b,29),valley_point(a,29)),((j/18,0),((j+1)/18,0),((j+1)/18,1),(j/18,1)))
    # Terraced vine lines below the last overlook.
    at,h=site(k,11777,-64)
    for j in range(22):
        v=-j*3.8
        a=at(-38,v);b=at(38,v);za=k.height_at(*a[:2]);zb=k.height_at(*b[:2])
        beam(art,(*a[:2],za+.75),(*b[:2],zb+.75),.91,leaf)
        for i in range(7):
            a=at(-36+i*12,v);z=k.height_at(*a[:2]);art.tube((*a[:2],z),.12,.09,1.16,wood,wood,5)
    for i in range(12):
        a=at((i%6)*9-26,-93-(i//6)*14);z=k.height_at(*a[:2])
        art.box((*a[:2],z),(6.7,5.5,4.3),h,white);art.roof((*a[:2],z+4.3),7.3,6.1,1.95,h,slate)
    # One continuous skyline. The seam is on the far side of the ridge
    # behind every heading, unlike a reflected panorama repeated each turn.
    def sky(t,z):
        return 2650+14800*math.cos(t),14800*math.sin(t),1540+z
    for j in range(108):
        u=j/108;v=(j+1)/108
        a=(u-.5)*math.tau;b=(v-.5)*math.tau
        for lo,hi,low,high in ((-9800,8300,0,1),(8300,22900,1,1)):
            picture(rim,(sky(a,lo),sky(b,lo),sky(b,hi),sky(a,hi)),
                    ((u,low),(v,low),(v,high),(u,high)))
    return {'efforts':0}

THEME={'lay':route,'road_builder':road,'land_builder':land,'road_half_width':3.2,'terrain':{'sea':False},'land':{'mid':0x869465},'sky':[0xd8e2de,0xbcd6e4,0x9bbfdb,0x7ca6ce,0x6696c3],'haze':0xc8d8dd,'light':[0xffefd0,1.56],'fill':[0xd5e4ed,0x9b967a],'sun_altitude':.81,'sun_azimuth':-.83}
