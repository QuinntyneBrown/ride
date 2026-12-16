"""Utrecht's two-level Oudegracht, red fietspaden, Stationsplein and Domtoren."""
import math
from arenberg import beam
from iten_landmarks import pictured,picture,site
from worldkit import Painted,lin
import utrecht_landmarks
from utrecht_canals import wharves

PROFILE=[[0, 4], [2930, 4], [3100, 6], [3275, 4], [6650, 4], [6820, 6], [6995, 4], [11170, 4], [11340, 6], [11515, 4], [16620, 4], [16790, 6], [16965, 4], [20030, 4], [20200, 6], [20375, 4], [22590, 4]]

def elevation(d):
    for (a,z),(b,y) in zip(PROFILE,PROFILE[1:]):
        if d<=b:return z+(y-z)*max(0,(d-a)/(b-a))
    return 4

def heading(d):
    # Four city quarters, with right-angle feeder streets inside each quarter.
    base=math.floor((d+400)/5700)*math.pi/2
    t=(d+400)%5700
    for c,angle in ((1050,.83),(1410,-.83),(2250,-.83),(2680,.83),(4260,.58),(4610,-.58)):
        base+=angle*(.5+.5*math.tanh((t-c)/35))
    if t<80:base-=math.pi/2*.5*(1-math.tanh(t/24))
    if t>5620:base+=math.pi/2*.5*(1+math.tanh((t-5700)/24))
    return base

def route(course,theme,bc):
    st=bc.stages(course['plan']);length=st[-1]['to'];x=y=0;rows=[]
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;h=heading(d)
        rows.append(dict(d=d,x=x,y=y,z=elevation(d),h=h,k=heading(d+.5)-heading(d-.5),g=100*(elevation(d+.5)-elevation(d-.5))))
        x+=bc.STEP*math.cos(heading(d+bc.STEP/2));y+=bc.STEP*math.sin(heading(d+bc.STEP/2))
    return rows,st,length,sum((s['to']-s['from'])*s['level'] for s in st)/length,1

def road(r,st,length,col,bc):
    paving=bc.Builder('Fietspad','terrain');paving.colours=[];paving.uvs=[]
    for i,p in enumerate(r.s[:-1]):
        pts=[r.at(i,-2.85,.04),r.at(i+1,-2.85,.04),r.at(i+1,2.85,.04),r.at(i,2.85,.04)]
        # Longitudinal metres and distance across the lane for the painted edges.
        start, end = p['d'], r.s[i+1]['d']
        picture(paving,pts,[(start,0),(end,0),(end,1),(start,1)])
    paving.build(col)

def land(r,col,theme,bc):
    ground=bc.Builder('WharfPaving','terrain');ground.colours=[];ground.uvs=[]
    for i in range(0,len(r.s)-1,4):
        end=min(i+4,len(r.s)-1)
        # Reserve a recessed ramp only under the garage. The through lane stays level.
        trench = -1.58 if 8352 <= r.s[i]['d'] < 8416 else -.09
        for a,b,h in ((-130,-32,-.09),(-32,-5.28,trench),(-5.28,-2.82,-.09),
                      (2.82,5.8,-.09),(5.8,30,-4.2),(30,130,-.09)):
            pts=[r.at(i,a,h),r.at(end,a,h),r.at(end,b,h),r.at(i,b,h)]
            picture(ground,pts,[(x*.43,y*.43) for x,y,_ in pts])
    return ground.build(col),lambda x,y:3.8

def scenery(k):
    art=Painted(k);water=pictured(k,'OudegrachtWater');cellars=pictured(k,'WerfCellars');homes=pictured(k,'UtrechtGables')
    trees=pictured(k,'WharfElms');bikes=pictured(k,'WharfBikes');dom=pictured(k,'Domtoren');rim=pictured(k,'UtrechtSky');station=pictured(k,'StationspleinSign')
    brick,stone,dark,white,timber,zinc,green,red,lit=map(lin,(0x87594b,0xa79c8e,0x343c3e,0xeee6cf,0x724d3c,0x556968,0x527951,0xb14131,0xe5ce90))
    def panel(mesh,pts,idx=0,count=1):
        a=idx/count;b=(idx+1)/count;picture(mesh,pts,((a+.001,0),(b-.001,0),(b-.001,1),(a+.001,1)))
    def facade(mesh,at,u,v,w,h,idx,count,base=0):
        panel(mesh,[at(u+x,v,base+z) for x,z in ((-w/2,0),(w/2,0),(w/2,h),(-w/2,h))],idx,count)
    def cross(mesh,at,u,v,w,h,idx,count,base=0):
        panel(mesh,[at(u,v+x,base+z) for x,z in ((-w/2,0),(w/2,0),(w/2,h),(-w/2,h))],idx,count)
    for j,d in enumerate(range(-80,22760,16)):
        at,h=site(k,d)
        pts=[k.road.pos(d+u,v,-3.4) for u,v in ((0,11),(16,11),(16,25),(0,25))]
        picture(water,pts,[(d,11),(d+16,11),(d+16,25),(d,25)])
        at_station = 8208 <= d < 8544
        at_dom = 4480 <= d < 4512
        at_junction = 12320 <= d < 12352
        featured = (64 <= d < 264 or 4150 <= d < 4610 or at_station or
                    12280 <= d < 12424 or 16700 <= d < 16896 or 22248 <= d < 22464)
        for wall,deck in ((5.85,8.45),(29.85,27.4)):
            panel(cellars,[k.road.pos(d+u,wall,z) for u,z in ((0,-2.98),(16,-2.98),(16,-.04),(0,-.04))])
            outer=11.2 if wall<10 else 24.8
            art.box(at(8,(wall+outer)/2,-3.4),(16.18,abs(outer-wall),.48),h,stone)
            if j%4==1 and not featured:
                art.tube(at(6,deck,-2.9),.11,.1,1.35,dark,timber,6)
                art.tube(at(6,deck,-1.57),1.25,.16,.45,timber,lit,8,cap=lit)
                art.box(at(5.4,deck+.5,-2.9),(.58,.52,.62),h,dark)
        # Keep views into the lower level from the near bank between the iron posts.
        if not at_dom and not at_junction:
            for u in (3,11):
                art.box(at(u,5.64,-.11),(.1,.11,1),h,dark)
            beam(art,at(0,5.64,.84),at(16,5.64,.84),.085,dark)
            if featured:
                beam(art,at(0,5.64,.32),at(16,5.64,.32),.06,dark)
        if not at_station and not at_junction:
            for side in (-1,1):
                if side < 0 and (at_dom or 12352 <= d < 12384):
                    continue
                if side > 0 and 22336 <= d < 22368:
                    continue
                v=-8.5 if side<0 else 33.2
                idx=(j*3+(1 if side<0 else 0))%4
                high=9+(j*7+idx)%6
                facade(homes,at,8,v,15.8,high,idx,4)
                # Solid side returns give each frontage depth up to its roofline.
                if j%3==0:art.box(at(.22,v+side*2.9,-.04),(.36,5.7,high*.75),h,brick)
        if j%4==0 and not featured:
            for side,v in ((0,4.1),(1,31.1)):
                cross(trees,at,4+j%9,v,8.3,9.2+j%4,(j//4+side)%4,4,-.1)
        if j%5==1 and not featured:
            facade(bikes,at,7,-3.6,5.8,1.6,0,3,-.04)
        if j%2==0 and not featured:
            art.box(at(3,0,.049),(.96,.1,.012),h,white)
        if j%44==0 and not featured:
            # Shallow segmental brick bridge over the canal, with a shaped arch opening.
            for n in range(16):
                a=n*math.pi/16;b=(n+1)*math.pi/16
                def arch(t,u,extra):return at(u,18+7.6*math.cos(t),-3.75+3.24*math.sin(t)+extra)
                for u in (-1.8,1.8):
                    art.face((arch(a,u,0),arch(b,u,0),at(u,18+7.6*math.cos(b),.12),at(u,18+7.6*math.cos(a),.12)),(brick,)*4)
                art.face((arch(a,-1.8,0),arch(b,-1.8,0),arch(b,1.8,0),arch(a,1.8,0)),(stone,)*4)
            art.box(at(0,18,.1),(3.7,27,.2),h,stone)
            for u in (-1.7,1.7):
                for i in range(8):art.box(at(u,5+i*3.6,.3),(.10,.14,.86),h,dark)
                beam(art,at(u,5,1.14),at(u,31,1.14),.1,dark)
    utrecht_landmarks.dom(k, art, dom)
    utrecht_landmarks.station(k, art, bikes, station)
    utrecht_landmarks.crossing(k, art, bikes)
    wharves(k, art, bikes, trees)
    for j in range(72):
        a=j*math.tau/72;b=(j+1)*math.tau/72;u=j%18/18;v=u+1/18
        if j//18%2:u,v=1-u,1-v
        def sky(t,z):return 2600+13800*math.cos(t),2000+13800*math.sin(t),z
        # Keep the cloud horizon, extending the upper sky beyond the highest chase angle.
        for z0,z1,t0,t1 in ((-1300,7500,0,.95),(7500,24800,.95,1)):
            picture(rim,(sky(a,z0),sky(b,z0),sky(b,z1),sky(a,z1)),((u,t0),(v,t0),(v,t1),(u,t1)))
    return {'efforts':0}

THEME={'lay':route,'road_builder':road,'land_builder':land,'road_half_width':2.85,'terrain':{'sea':False},'land':{'mid':0x81756b},'sky':[0xd6dfdf,0xc4d6df,0xa6bac9,0x91abbe,0x7997ac],'haze':0xcbdbdc,'light':[0xffefd4,1.45],'fill':[0xd3e4ed,0x8c8075],'sun_altitude':.69,'sun_azimuth':-.86}
