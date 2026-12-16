"""Castleton, the enclosed limestone gorge of Winnats Pass and the Great Ridge."""
import math
from winnats_landmarks import Castleton
from iten_landmarks import site, pictured, picture
from worldkit import Painted, smooth

PROFILE=[[0, 189], [1300, 213], [2500, 199], [4050, 224], [4820, 229], [5540, 246], [6060, 261], [6380, 280], [6860, 327], [7070, 369], [7300, 415], [7520, 435], [8330, 421], [9080, 451], [9860, 478], [10880, 451], [11930, 421], [12980, 408], [13503.3333, 397]]

def elevation(d):
    for (a,z),(b,y) in zip(PROFILE,PROFILE[1:]):
        if d<=b:return z+(y-z)*max(0,(d-a)/(b-a))
    return PROFILE[-1][1]

def heading(d):
    return .50*math.sin(d/580)+.25*math.sin(d/186)+(.31 if 4570<d<7840 else .07)*math.sin(d/97)

def route(course,theme,bc):
    stages=bc.stages(course['plan']);length=stages[-1]['to'];rows=[];x=y=0
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;h=heading(d)
        rows.append(dict(d=d,x=x,y=y,z=elevation(d),h=h,k=heading(d+.5)-heading(d-.5),g=100*(elevation(d+.5)-elevation(d-.5))))
        x+=bc.STEP*math.cos(heading(d+.5*bc.STEP));y+=bc.STEP*math.sin(heading(d+.5*bc.STEP))
    return rows,stages,length,sum((s['to']-s['from'])*s['level'] for s in stages)/length,1

def enclosure(d):
    return min(1,max(0,(d-4510)/760),max(0,(7990-d)/510))
def rock_height(d,v):
    e=enclosure(d);half=5.3+(1-e)*23+1.7*math.cos(d/63)
    a=max(0,abs(v)-half);side=1 if v>0 else -1
    slope=(.88+.29*math.sin(d/63+side)+.14*math.sin(d/23-side))*e
    z=a*slope/(1+a/103)
    ridge=31*e*math.exp(-((a-62-18*math.sin(d/140+side))/26)**2)
    z+=ridge*min(a/15,1)+min(a/45,1)*(5*math.sin(d/84+v/37)+7*math.cos(d/139-v/57))
    # The Castleton houses sit on a terrace below the spur carrying Peveril.
    if d < 700:
        spur=math.exp(-((d-374)/77)**2-((v-80)/46)**2)
        z+=min(36,52*spur)*smooth(7,59,v)
    terrace=1-smooth(530,710,d) if v<0 else 0
    grade=.085 if v>0 else -.075
    return elevation(d)-.20+z+(1-e)*max(0,abs(v)-9-28*terrace)*grade
def sky_light(d,v):
    # The shadow edge follows the changing width of the gorge.
    edge=1.5+8*math.cos((d-6380)/73)+3*math.sin(d/29)
    shade=min(1,max(0,(edge-v+3)/6))*enclosure(d)
    return 1-.56*shade

def bank_light(d,v):
    # Finite differences on the height field keep adjacent strips continuous.
    along=(rock_height(d+1,v)-rock_height(d-1,v))/2
    across=(rock_height(d,v+1)-rock_height(d,v-1))/2
    angle=heading(d)+.68
    sun=(.59-.83*(along*math.cos(angle)-across*math.sin(angle)))/math.sqrt(1+along**2+across**2)
    light=(.32+.86*max(0,sun))*sky_light(d,v)
    # Warmer hayfields on the upper slopes, blue-green turf in the shade.
    hay=.5+.5*math.sin(d/53+v/37)*math.cos(d/86-v/25)
    # Ground the wall, cliff toes and trees by darkening the grass at their roots.
    if 4818<d<4846 and v<0:
        light*=.77+.23*smooth(7,17,abs(v+10))
    if 12<abs(v)<42:
        light*=1-.12*enclosure(d)
    return ((.82+.23*hay)*light,.93*light,min(1,(1.62-.43*hay)*light+.09),1)

def road(r,st,length,col,bc):
    mesh=bc.Builder('WinnatsLane','terrain');mesh.colours=[];mesh.uvs=[]
    for i in range(len(r.s)-1):
        w=2.65-.31*enclosure(r.s[i]['d'])
        p=[r.at(j,v,.051) for j,v in ((i,-w),(i+1,-w),(i+1,w),(i,w))]
        picture(mesh,p,[(x/6,y/6) for x,y,z in p])
        shade=[sky_light(r.s[j]['d'],v) for j,v in ((i,-w),(i+1,-w),(i+1,w),(i,w))]
        mesh.colours[-4:]=[(s,s,.13+.87*s,1) for s in shade]
        # A narrow seam of road grit and worn limestone along each verge.
        for side in (-1,1):
            pts=[];colours=[]
            for j,outer in ((i,0),(i+1,0),(i+1,1),(i,1)):
                d=r.s[j]['d']
                width=2.65-.31*enclosure(d)
                wear=.143+.07*math.sin(d*.58+side)+.05*math.sin(d*.27)
                pts.append(r.at(j,side*(width-.01+wear*outer),.036-.134*outer))
                s=sky_light(d,side*width)
                colours.append((s*(.7+.75*outer),s*(.68+.57*outer),s*(.62+.42*outer),1))
            picture(mesh,pts,[(x/5,y/5) for x,y,z in pts])
            mesh.colours[-4:]=colours
    mesh.build(col)
def land(r,col,theme,bc):
    m=bc.Builder('DerbyshireGrass','terrain');m.colours=[];m.uvs=[];last=None
    for i in range(0,len(r.s),2):
        d=r.s[i]['d'];row=[]
        for v in (-310,-180,-120,-86,-64,-49,-35,-23,-15,-9,-5,-3,0,3,5,9,15,23,35,49,64,86,120,180,310):
            x,y,_=r.at(i,v);row.append(((x,y,rock_height(d,v)),bank_light(d,v)))
        if last:
            for a,b,c,e in zip(last,last[1:],row[1:],row):
                pts,light=zip(a,e,c,b)
                picture(m,pts,[(x/8,y/8) for x,y,z in pts])
                m.colours[-4:]=light
        last=row
    return m.build(col),lambda x,y:elevation(r.s[r.tree.find((x,y,0))[1]]['d'])-.20
def scenery(k):
    art=Painted(k);cliffs=pictured(k,'WinnatsCrags');vista=pictured(k,'HopeValley');fans=pictured(k,'WinnatsWalkers')
    dale=Castleton(k,art,cliffs,lambda d,v:rock_height(d,v)-elevation(d),sky_light)
    dale.village()
    dale.pass_entrances()
    dale.limestone()
    dale.great_ridge()
    dale.pastures()

    def panel(mesh,pts,uv):
        a,b,c,e=uv;picture(mesh,pts,((a,b),(c,b),(c,e),(a,e)))
    for j,d in enumerate((6060,6140,6290,6370,6870,7020,7100,7290,7630,9760,9890)):
        v=-3.45 if j%2 else 3.73;at,h=site(k,d,v);idx=j%4;lift=rock_height(d,v)-elevation(d)
        panel(fans,[at(0,y,z+lift) for y,z in ((1.7,0),(-1.7,0),(-1.7,2.02),(1.7,2.02))],(idx/4,0,(idx+1)/4,1))
    for j in range(72):
        a=j*math.tau/72;b=(j+1)*math.tau/72;u=j%18/18;v=u+1/18
        if j//18%2:u,v=1-u,1-v
        def rim(t,z):return 5800+14500*math.cos(t),9900*math.sin(t),z
        # Carry the valley floor below every line of sight, including the descent.
        panel(vista,(rim(a,-3400),rim(b,-3400),rim(b,-235),rim(a,-235)),(u,0,v,.245))
        panel(vista,(rim(a,-235),rim(b,-235),rim(b,2130),rim(a,2130)),(u,.245,v,1))
    return {'efforts':0}
THEME={'lay':route,'road_builder':road,'land_builder':land,'road_half_width':2.4,'terrain':{'sea':False},'land':{'mid':0x779052},'sky':[0xCDD5D4,0xC8D6DD,0xAABDCB,0x829CB7,0x6E8FAE],'haze':0xAABABC,'light':[0xFFEDCC,1.26],'fill':[0xD3E2ED,0xA7AD99],'sun_altitude':.59,'sun_azimuth':-.68}
