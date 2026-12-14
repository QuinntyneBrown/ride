"""A compressed Andalusian itinerary from olive terraces to the bridge over El Tajo."""
import math
from bondi import beam
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin, smooth

PROFILE=((0,492),(1200,506),(2480,537),(3420,574),(4750,539),(6210,493),(7880,525),
         (9320,597),(10660,654),(11980,613),(13600,585),(15280,588),(15470,597),(15664,631),
         (15800,632),(17000,593),(18300,611),(19700,644),(20910,685),(21377,683))
BRIDGE=15710
LAKE=486


def height(d):
    for (a,z),(b,y) in zip(PROFILE,PROFILE[1:]):
        if d<=b:return z+(y-z)*smooth(a,b,d)
    return PROFILE[-1][1]


def heading(d):
    normal=.37*math.sin(d/190)+.22*math.sin(d/76)+.40*math.sin(d/513)
    approach=1.43*(1-smooth(15565,15665,d))
    return normal*(1-smooth(15225,15345,d)+smooth(15792,15920,d))+approach*smooth(15225,15345,d)


def route(course,theme,bc):
    st=bc.stages(course['plan']);length=st[-1]['to'];rows=[];x=y=0
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;h=heading(d);z=height(d)
        rows.append(dict(d=d,x=x,y=y,z=z,h=h,k=heading(d+.5)-heading(d-.5),g=100*(height(d+bc.STEP)-z)/bc.STEP))
        x+=bc.STEP*math.cos(heading(d+bc.STEP/2));y+=bc.STEP*math.sin(heading(d+bc.STEP/2))
    return rows,st,length,sum((s['to']-s['from'])*s['level'] for s in st)/length,.05


def ground(d,v):
    outside=smooth(5,95,abs(v))
    z=height(d)+outside*(7.7*math.sin(d/257+v/97)+5.3*math.sin(v/61))
    # Rolling ground behind the first orchard. The 5 m inner apron
    # remains level with the route to carry the stone trough and yard.
    z+=smooth(19,106,abs(v))*(1-smooth(312,625,d))*(21+7*math.sin(d/38+v/41))
    zahara=smooth(2950,3380,d)*(1-smooth(3500,3900,d))
    z+=zahara*smooth(17,112,v)*34
    forest=smooth(9600,10300,d)*(1-smooth(11020,11600,d))
    z+=forest*smooth(21,248,abs(v))*(39+56*math.sin(v/210)**2)
    bay=smooth(5600,6020,d)*(1-smooth(6600,7040,d))*smooth(7,18,v)*(1-smooth(224,350,v))
    z+=(LAKE-5-z)*bay
    if 5600<d<7040:
        z+=smooth(217,388,v)*smooth(5600,6030,d)*(1-smooth(6600,7040,d))*(47+16*math.sin(d/137+v/227))
    axis=d-BRIDGE-.53*v+5*math.sin(v/39)
    gorge=(1-smooth(27+4*math.sin(v/29),52+4*math.sin(v/41),abs(axis)))*smooth(14900,15150,d)*(1-smooth(16000,16260,d))
    # A second ravine meets the Tajo under the approach bend. A rider on its
    # stone rim can look across open air at the bridge piers before turning onto them.
    lookout=smooth(15350,15445,d)*(1-smooth(15513,15557,d))*smooth(4.1,12,-v)
    cut=max(gorge,lookout)
    return z-cut*(112+7*math.cos(v/41))-.13


def road(r,st,length,col,bc):
    asphalt=bc.Builder('SierraRoad','terrain');asphalt.colours=[]
    setts=bc.Builder('VillageSetts','terrain');setts.colours=[];setts.uvs=[]
    for i,p in enumerate(r.s[:-1]):
        village=20680<p['d']<21220
        for u,v,z,c in ((-3.94,3.94,.033,0xB6A78D),(-3.43,3.43,.064,0x756F63 if village else 0x555759),(-3.33,-3.24,.073,0xDBD8CF),(3.24,3.33,.073,0xDBD8CF)):
            b=setts if village and abs(u+3.43)<.01 else asphalt
            pts=((i,u),(i+1,u),(i+1,v),(i,v))
            b.quad(*[r.at(n,w,z) for n,w in pts]);b.colours.extend([lin(c)]*4)
            if b is setts:b.uvs.extend((r.s[n]['d']/3.6,w/3.6) for n,w in pts)
    asphalt.build(col);setts.build(col)


def land(r,col,theme,bc):
    layers=[]
    for name in ('OliveEarth','TajoCliff','SierraCrag','ZaharaWater'):
        b=bc.Builder(name,'terrain');b.colours=[];b.uvs=[];layers.append(b)
    bx,by,_=r.pos(BRIDGE)
    vx,vy,_=r.pos(15470)
    span=(bx-vx)**2+(by-vy)**2
    def ravine(x,y,z,d,v):
        if not 14900<d<16250:return z
        t=max(0,min(1,((x-vx)*(bx-vx)+(y-vy)*(by-vy))/span))
        distance=math.hypot(x-vx-t*(bx-vx),y-vy-t*(by-vy))
        cut=smooth(.023,.14,t)*(1-smooth(25,84,distance))
        # Drop the surfaces in the sightline to the river; keep the approach road on its rim.
        rim=smooth(3.7,6.4,abs(v)) if abs(d-BRIDGE)>50 else 1
        return min(z,z+(520-z)*cut*rim)
    def pt(i,v):
        p=r.s[i];x,y,_=r.at(i,v);f=smooth(51,166,abs(v))
        x+=(p['x']-x)*f;y+=(p['y']+v-y)*f
        return (x,y,ravine(x,y,ground(p['d'],v),p['d'],v))
    widths=(-540,-255,-132,-78,-49,-28,-12,-4,4,12,28,49,78,132,205,310,540)
    i=0
    while i<len(r.s)-1:
        d=r.s[i]['d'];j=min(i+(1 if abs(d-BRIDGE)<420 else 4),len(r.s)-1)
        for u,v in zip(widths,widths[1:]):
            pts=[pt(n,w) for n,w in ((i,u),(j,u),(j,v),(i,v))]
            lateral=(u+v)*.5
            gorge=abs(d-BRIDGE-.53*lateral+5*math.sin(lateral/39))<70 and 14900<d<16260
            idx=1 if (15340<d<15758 and lateral<-3.99) or gorge or (15395<d<15550 and lateral<-4) else 2 if 9540<d<11480 and abs(lateral)>58 else 0
            b=layers[idx];b.quad(*pts)
            # Patches of green cover alternate with dusty tracks. Leave
            # a strip of pale exposed earth along the water's edge.
            for x,y,z in pts:
                if idx or (5650<d<7050 and z<LAKE+3):
                    b.colours.append(lin(0xFFFFFF))
                else:
                    a=.47+.29*math.sin(x/34+y/23)+.21*math.cos(y/11+x/19)
                    b.colours.append((.174+.341*a,.37+.421*a,.068+.125*a,1))
            b.uvs.extend(((x+.23*y)/(11 if idx else 16),(z+.20*y)/(11 if idx else 16) if idx else y/16) for x,y,z in pts)
        if 5680<d<6930:
            w=layers[3]
            for u,v in ((10,76),(76,160),(160,270)):
                pts=[pt(n,t) for n,t in ((i,u),(j,u),(j,v),(i,v))]
                w.quad(*[(x,y,LAKE) for x,y,_ in pts]);w.colours.extend([lin(0x17888E)]*4);w.uvs.extend(((0,0),(1,0),(1,1),(0,1)))
        i=j
    for b in layers:b.build(col)
    def sample(x,y):
        _,i,_=r.tree.find((x,y,0));p=r.s[i];v=-(x-p['x'])*math.sin(p['h'])+(y-p['y'])*math.cos(p['h'])
        return ground(p['d'],v)
    return None,sample


def scenery(k):
    art=Painted(k);trees=pictured(k,'IberianTrees');front=pictured(k,'PuebloFacades');ashlar=pictured(k,'RondaMasonry')
    pale,tile,iron,ochre,bronze=[lin(c) for c in (0xE7E0CD,0xA56549,0x383D3E,0xBDA177,0x79725D)]
    def place(d,v):
        at,h=site(k,d,v);return at,h,ground(d,v)-height(d)
    def panel(at,mesh,x,y,z,w,h,ang,i,n,m):
        dx=math.cos(ang)*w/2;dy=math.sin(ang)*w/2;u=i%n/n;v=1-(1+i//n)/m
        picture(mesh,(at(x-dx,y-dy,z),at(x+dx,y+dy,z),at(x+dx,y+dy,z+h),at(x-dx,y-dy,z+h)),
                ((u+.002,v+.002),(u+1/n-.002,v+.002),(u+1/n-.002,v+1/m-.002),(u+.002,v+1/m-.002)))
    def tree(d,v,i,high):
        at,h,z=place(d,v);w=high*(1.23 if i in (0,1,3) else .74)
        for a in (.47,2.03):panel(at,trees,0,0,z,w,high,a,i,3,2)
    # Plant parallel rows on the near terraces and carry the silvery grid up the slopes.
    for station in range(384,21300,28):
        if 3280<station<3650 or 5870<station<6900 or 10190<station<11060 or 15160<station<16010 or station>20400:continue
        side=1 if station%3 else -1
        for row in range(3):tree(station+row*2,side*(12+row*16),row%2,4.8+(station%7)*.22)

    # Darker bases below rounded crowns, narrow cypresses and trailing
    # geraniums. Only the nearest trees carry individual trunks and fruit.
    white,cream,blue,leaf,clay,gold,shadow=[lin(c) for c in
        (0xFFF8E9,0xE9D6B2,0x275581,0x3E6134,0xAE5035,0xDA943E,0x322E30)]

    def bunch(p,r,low,mid,hi):
        x,y,z=p
        art.tube((x,y,z),r*.43,r,.51*r,low,mid,7)
        art.tube((x,y,z+.51*r),r,r*.64,.67*r,mid,hi,7,hi)

    def cypress(at,x,y,z,t):
        art.tube(at(x,y,z),.18,.14,t*.29,bronze,shadow,7)
        art.tube(at(x,y,z+t*.15),.23,t*.107,t*.27,lin(0x213D31),leaf,7)
        art.tube(at(x,y,z+t*.42),t*.107,.07,t*.58,leaf,lin(0x62833F),7,leaf)

    def citrus(at,x,y,z):
        trunk=lin(0x553C28)
        art.tube(at(x,y,z),.13,.09,2.21,trunk,bronze,8)
        for j in range(5):
            a=j*2.4;r=.72 if j else 0
            u=x+r*math.cos(a);v=y+r*math.sin(a);b=z+(1.82 if j else 2.48)
            beam(art,at(x,y,z+1.34),at(u,v,b+.3),.105,.112,trunk)
            bunch(at(u,v,b),1.29 if not j else 1.11,lin(0x2C4829),leaf,lin(0x778B36))
        for j in range(27):
            a=j*2.4;b=z+2.15+(j%5)*.16
            art.tube(at(x+1.51*math.cos(a),y+1.51*math.sin(a),b),.069,.066,.123,clay,lin(0xF9A21E),6,gold)

    def pot(at,x,y,z,s=1):
        art.tube(at(x,y,z),.167*s,.25*s,.401*s,lin(0x90422C),tile,9)
        art.tube(at(x,y,z+.36*s),.27*s,.265*s,.09*s,tile,lin(0xD27D52),9,shadow)
        bunch(at(x,y,z+.4*s),.38*s,leaf,lin(0x487536),lin(0x728F3C))
        for j in range(6):
            a=j*2.4
            art.tube(at(x+.27*s*math.sin(a),y+.27*s*math.cos(a),z+s*(.615+.105*(j%2))),
                     .105*s,.089*s,.13*s,lin(0x8E1732),lin(0xE33749),6,lin(0xF76764))

    def ramble(at,h,x,y,z,w,b,high):
        # Eroded white garden walls with a double overhang of clay tile.
        art.box(at(x,y,z),(w,b,high),h,pale)
        art.box(at(x,y,z+high),(w+.084,b+.114,.112),h,clay)
        art.box(at(x,y,z+high+.11),(w+.111,b+.163,.072),h,tile)
        for sign in (-1,1):
            art.box(at(x+sign*w*.47,y,z),(.525,b+.14,high+.25),h,white)
            art.box(at(x+sign*w*.47,y,z+high+.25),(.615,b+.212,.123),h,clay)

    def lantern(at,h,x,y,z,s):
        art.tube(at(x,y,z),.146*s,.091*s,.538*s,shadow,iron,8)
        art.tube(at(x,y,z+.43*s),.152*s,.21*s,.38*s,gold,lin(0xFFE39F),4)
        art.tube(at(x,y,z+.79*s),.293*s,.075*s,.188*s,iron,shadow,4,iron)
        for j in range(4):
            a=j*math.pi/2
            beam(art,at(x+.151*s*math.cos(a),y+.151*s*math.sin(a),z+.4*s),
                 at(x+.212*s*math.cos(a),y+.212*s*math.sin(a),z+.79*s),.022*s,.023*s,iron)

    def portal(at,h,x,y,z,r,t,trim=cream,door=shadow):
        # Recessed door, radial voussoirs and a slightly proud keystone.
        art.box(at(x,y,z),(r*2,.095,t),h,door)
        for side in (-1,1):
            art.box(at(x+side*r*1.095,y,z),(.21*r,.19,t+.015),h,trim)
            art.box(at(x+side*r*1.093,y,z+t-.12*r),(.37*r,.247,.167*r),h,trim)
        for j in range(13):
            a=j*math.pi/13;b=(j+1)*math.pi/13
            def arch(q,u,off):
                return at(x+u*r*math.cos(q),y-off,z+t+u*r*math.sin(q))
            cap=1.32 if j==6 else 1.203
            art.face((arch(a,1,.059),arch(a,cap,.094),arch(b,cap,.094),arch(b,1,.059)),(trim,)*4)
            art.face((arch(a,1,.046),arch(b,1,.046),at(x,y-.046,z+t)),(door,)*3)

    def villa(d,v,w,b,high,i,raise_by=0,depth=5):
        # Pad runs down into the slope. Cover all four façades so the
        # stepped blocks show on the approach, on the bend and on exit.
        at,h,z=place(d,v);z+=raise_by
        art.box(at(0,0,z-depth),(w+.22,b+.24,depth),h,lin(0xAF9070))
        art.box(at(0,0,z),(w,b,high),h,white)
        for side in (-1,1):
            panel(at,front,0,side*(b/2+.045),z,w,high,0,i%3,2,2)
            panel(at,front,side*(w/2+.049),0,z,b,high,math.pi/2,(i+1)%3,2,2)
        art.box(at(0,0,z+high-.17),(w+.4,b+.32,.22),h,cream)
        art.roof(at(0,0,z+high),w+.24,b+.17,min(b*.27,1.61),h,[tile,clay,lin(0xBF7554)][i%3])
        if i%3:
            art.box(at(w*.34,.53,z+high+1.21),(.76,.72,1.27),h,pale)
            art.box(at(w*.34,.53,z+high+2.48),(.92,.87,.18),h,tile)

    def balcony(at,h,x,y,z,w):
        art.box(at(x,y+.37,z-.18),(w+.25,.94,.22),h,cream)
        for up in (.17,.9,1.04):
            art.box(at(x,y,z+up),(w,.049,.042),h,iron)
        n=math.ceil(w/.14)
        for i in range(n+1):
            art.box(at(x+w*(i/n-.5),y,z),(.027,.031,1.04),h,iron)
        for side in (-1,1):
            art.box(at(x+side*w/2,y+.37,z+1.03),(.05,.79,.048),h,shadow)
            pot(at,x+side*(w/2-.27),y+.341,z+.048,.86)
    def summit(at,h,z):
        # Square in plan, with straight uninterrupted parapet and flush
        # corners. The thinner curtain wall descends around the spur.
        art.box(at(0,0,z-.39),(12,12.6,15.07),h,ochre)
        for r in range(8):
            u=-5.96+r*1.5
            for side in (-1,1):
                for level in (2.1,9.3,12.6):
                    art.box(at(u+.6,side*6.328,z+level),(.18,.13,.19),h,bronze)
                    art.box(at(side*6.034,u+.6,z+level),(.13,.186,.19),h,bronze)
        for side in (-1,1):
            for level in (5.32,11.03):
                art.box(at(-1.679,side*6.344,z+level),(.75,.141,1.527),h,shadow)
                art.box(at(side*6.061,2.258,z+level),(.161,.649,1.741),h,shadow)
            art.box(at(0,side*5.87,z+14.68),(12.13,.83,1.06),h,ochre)
            art.box(at(side*5.61,0,z+14.68),(.81,11.02,.994),h,ochre)
        art.box(at(-6.063,-3.2,z),(.176,1.627,3.19),h,iron)
        for end in (-1,1):
            for i in range(7):
                x=end*(7.89+3.45*i)
                y=-1.81-.52*i
                art.box(at(x,y,z-19),(3.62,2.35,21.2-2.24*i),h,ochre)

    def escarpment(at,x,y,z,rx,ry,depth,seed):
        # Tapered bedrock with distinct sloping strata. The summit plane
        # meets the full foot of the keep. Break the profile at every ledge.
        n=29
        def rim(i,layer):
            t=(i%n)*math.tau/n;noise=math.sin(t*11+seed)+.36*math.cos(t*7)
            slope=(.16*math.sin(t)+.022*noise)*math.sin(math.pi*layer/5)
            r=(1,.79,.67,.54,.47,.272)[layer]*(1+.084*noise)
            return at(x+rx*(r*math.cos(t)+.06*math.sin(seed)*(layer/5-1)),
                      y+ry*r*math.sin(t),z+depth*(layer/5-1+slope))
        for i in range(n):
            for j in range(5):
                a=i*rx/53;b=(i+1)*rx/53
                p=(rim(i,j),rim(i+1,j),rim(i+1,j+1),rim(i,j+1))
                picture(crag,p,((a,j+.2),(b,j),(b,j+1),(a,j+1.2)))
                v=.65+.1*math.sin(i*1.45+seed)+.046*j
                crag.colours[-4:]=[(v,v*.96,v*.916,1)]*4
            art.face((rim(i,5),rim(i+1,5),at(x,y,z)),(bronze,)*3)

    def crown(at,x,y,z,r):
        for i in range(5):
            a=i*math.pi/11;b=(i+1)*math.pi/11
            art.tube(at(x,y,z+r*math.sin(a)),r*math.cos(a),r*math.cos(b),r*(math.sin(b)-math.sin(a)),tile,clay,16,tile if i==4 else None)
        art.tube(at(x,y,z+.94*r),r*.153,r*.143,.3*r,cream,white,8,cream)
        art.tube(at(x,y,z+1.24*r),r*.18,.05,.26*r,clay,tile,8,clay)

    def cross(at,h,x,y,z,t):
        art.box(at(x,y,z),(.079*t,.081*t,t),h,iron)
        art.box(at(x,y,z+.62*t),(.677*t,.082*t,.082*t),h,iron)
    # The entrance to the olive mill. Stagger trees across successive
    # terraces, with many more distant rows behind the shoulder trees.
    for station in range(-31,393,11):
        for side in (-1,1):
            for row in range(10):
                d=station+row*2;v=side*(11+row*11)
                if side==1 and 61<d<127 and v<37:continue
                tree(d,v,row%2,5.07+.216*((station+row)%6)+.16*row)
    for d,v in ((66,6.67),(79,14),(113,6.6),(122,7),(90,-8.2),(104,-8),(144,8)):
        at,h,z=place(d,v)
        art.tube(at(0,0,z-.21),.551,.337,1.98,lin(0x544236),bronze,8)
        for j in range(8):
            a=math.tau*j/8+.245
            x,y=math.sin(a)*1.31,math.cos(a)*1.31
            beam(art,at(0,0,z+.92),at(x,y,z+2.69+.36*math.sin(d+j)),.268,.242,bronze)
            bunch(at(x,y,z+2.11+.36*math.sin(d+j)),1.28+.24*math.sin(d+j),lin(0x304331),lin(0x53693E),lin(0x899661))
        bunch(at(0,0,z+3.141),1.64,lin(0x415037),lin(0x647949),lin(0xA3AF79))
        panel(at,trees,0,0,z,7.23,5.6,1.39,d%2,3,2)

    at,h=site(k,88,5.8)
    art.box(at(0,4.27,-.51),(11.5,11.8,.606),h,lin(0xC4AF88))
    # A shallow trough centred on the muzzle's lowest point. Its long
    # dimension runs across the nose. Keep the inner lip below the jaw.
    def stone(x,y,z,w,b,t,c):
        cs=math.cos(.5);sn=math.sin(.5)
        art.box(at((x-1.33)*cs+y*sn,-(x-1.33)*sn+y*cs,z),(w,b,t),h-.5,c)
    stone(0,0,.096,.91,2.03,.465,lin(0x549992))
    for sign in (-1,1):
        stone(sign*.514,0,.096,.124,2.06,.496,ochre)
        stone(0,sign*1.075,.096,1.142,.103,.507,cream)
        stone(sign*.514,0,.563,.149,2.064,.047,pale)
    # Axle and stone from the former press on a short plinth at the wall.
    art.box(at(-1.8,3.7,.09),(3.12,1.26,.239),h,ochre)
    art.tube(at(-1.8,3.7,.321),.76,.76,.448,bronze,ochre,20,pale)
    art.tube(at(-1.8,3.7,.77),.13,.123,.316,shadow,iron,10,iron)
    ramble(at,h,-7,4.94,-.3,16,.4,2.04)
    ramble(at,h,9.6,4.94,-.28,10,.44,2.41)
    for x in (.9,4.84):
        art.box(at(x,4.91,-.11),(.83,.85,3.461),h,white)
        art.box(at(x,4.91,3.33),(1.11,1.129,.22),h,tile)
        art.roof(at(x,4.91,3.54),.45,.482,.29,h,clay)
        lantern(at,h,x,4.91,3.793,.9)
        pot(at,x,4.01,.097,1.47)
    for j in range(-10,11):
        x=2.87+j*.148;t=2.31+.286*math.cos(j*.261)
        art.box(at(x,4.71,.096),(.041,.047,t),h,iron)
        art.tube(at(x,4.71,t+.096),.053,.009,.14,iron,shadow,5,bronze)
        if j<10:beam(art,at(x,4.71,t-.092),at(x+.148,4.71,2.218+.286*math.cos((j+1)*.261)),.076,.045,iron)
    for z in (.36,1.49):art.box(at(2.87,4.71,z),(3.21,.054,.062),h,iron)
    for j in range(3):pot(at,-5.21+j*.81,4.11,.096,1+.21*j)
    for x,y,t in ((-8,6.4,8.6),(-.26,7.22,9.85),(6.5,7.3,8.4),(16,6.6,10.7)):
        cypress(at,x,y,0,t)
    citrus(at,9.4,4.22,.04)
    # Long low oil press below its taller end block and terracotta flue.
    art.box(at(3,14,-.67),(22.5,7.7,5.5),h,white)
    art.roof(at(3,14,4.83),22.85,7.84,1.68,h,clay)
    for i in range(7):
        x=-5.37+2.79*i
        portal(at,h,x,10.124,.09,1.01,2.42,ochre,lin(0x25534B))
        art.box(at(x,10.005,.11),(.06,.07,3.27),h,iron)
    art.box(at(16.43,12.56,-.96),(6.77,6.97,9.86),h,white)
    art.roof(at(16.43,12.56,8.9),7.09,7.11,1.81,h,tile)
    for i in range(3):
        portal(at,h,14.671+i*1.734,9.048,5.96,.57,1.377)
    art.tube(at(24,14,-1),1.04,.62,16.4,lin(0x784232),tile,10,iron)
    art.tube(at(24,14,15.15),.759,.759,.42,tile,clay,10,shadow)
    for d in range(114,299,23):
        at,h,z=place(d,6.63)
        ramble(at,h,0,0,z-.354,16.83,.43,1.37)

    def house(d,v,w,b,t,i):
        at,h,z=place(d,v);art.box(at(0,0,z-.58),(w,b,t+.58),h,pale)
        for side in (-1,1):
            panel(at,front,0,side*(b/2+.04),z,w,t,0,i,2,2)
            panel(at,front,side*(w/2+.04),0,z,b,t,math.pi/2,i,2,2)
        art.roof(at(0,0,z+t),w+.31,b+.26,1.69,h,tile)
        art.box(at(w*.27,0,z+t+.75),(.62,.60,1.53),h,pale)
    # Limestone spine of Zahara. The towers and ramparts sit clear
    # above the tiled roofline on a second, much narrower ledge.
    crag=pictured(k,'ZaharaRock')
    at,h,z=place(3496,111)
    escarpment(at,0,0,z+13.03,61,49,49,2)
    escarpment(at,-27,2,z-6,28,31,31,5)
    escarpment(at,28,0,z-4,24,37,32,7)
    summit(at,h,z+13.01)
    for j in range(3):
        for i in range(15):
            d=3371+i*10.78+3*(j%2);v=25+j*12+1.49*math.sin(i*3.05+j)
            if 3450<d<3484 and j<3:continue
            villa(d,v,9.46+.47*(i%3),8.41+1.25*(i%2),6.42+.62*((i+j)%4),i+j,1.02+.14*j,9.1+j)
    for d,v in ((3450,38),(3456,49),(3491,26),(3488,34),(3439,19),(3415,16),(3422,22),(3432,27)):
        at,h,z=place(d,v)
        cypress(at,0,0,z-.62,10.7+d%4)

    # Santa María de la Mesa. A raised nave, domed crossing, ochre
    # pilasters, rose-coloured portal and a blue and white tiled spire.
    at,h,z=place(3467,37)
    z+=3.7
    rose=lin(0xBF7867)
    art.box(at(0,0,z-18),(28,22,18),h,lin(0xB88965))
    art.box(at(0,0,z),(18,18.31,9.81),h,cream)
    art.roof(at(0,0,z+9.81),18,18.37,3.2,h,tile)
    art.box(at(-2,0,z),(9.8,19.4,12.73),h,white)
    art.roof(at(-2,0,z+12.7),9.9,19.4,1.84,h,clay)
    crown(at,-2,2,z+13.83,4.076)
    portal(at,h,-2,-9.744,z,2.06,4.39,rose,shadow)
    for side in (-1,1):
        for u in (2.63,4.45):
            art.box(at(-2+side*u,-9.872,z),(.51,.346,11.95),h,rose)
    art.box(at(-2,-9.77,z+11.4),(10.31,.95,.456),h,cream)
    art.tube(at(-2,-9.66,z+11.73),2.31,1.24,2.037,rose,cream,12,cream)
    cross(at,h,-2,-9.66,z+13.76,2.082)
    x,y=6.13,-6.9
    art.box(at(x,y,z),(5.91,5.94,17.72),h,cream)
    for lo in (5.77,12.71,17.52,23.57):
        art.box(at(x,y,z+lo),(6.34,6.455,.413),h,gold)
        art.box(at(x,y,z+lo+.41),(6.15,6.283,.285),h,pale)
    for u in (-1,1):
        for v in (-1,1):
            art.box(at(x+u*2.23,y+v*2.236,z+.13),(1.427,1.466,23.607),h,white)
            art.box(at(x+u*2.91,y+v*2.921,z),(.331,.341,23.71),h,gold)
    art.tube(at(x,y,z+20.09),1.089,.36,1.497,shadow,bronze,10,iron)
    for j in range(9):
        r=3.64-.39*j;b=3.25-.39*j
        for i in range(8):
            a=math.tau*i/8
            def pt(angle,r,t):return at(x+r*math.cos(angle),y+r*math.sin(angle),z+24.234+t*.879)
            q=(pt(a,r,j),pt(a+math.pi/4,r,j),pt(a+math.pi/4,b,j+1),pt(a,b,j+1))
            art.face(q,([white,blue][(i+j)%2],)*4)
    cross(at,h,x,y,z+32.11,2.37)

    for i,d in enumerate((3413,3422,3444,3455,3465,3476,3486)):
        villa(d,15.33+.81*(i%3),8.62,7.28,4.71+i%3,i,.153,4.56)
        at,h=site(k,d,9.88)
        ramble(at,h,.26,-.19,-.35,8.94,.417,1.091)
        if i%2:citrus(at,-1.7,.92,-.031)
        else:cypress(at,-2.4,.96,-.047,6.25+d%3)
        for x in (-2.9,1.18,2.4):pot(at,x,-.974,-.079,1.35)
    # Fountain terrace and the projecting balcony. The rail carries
    # the moving cloth at station 3432, 10.3 m left of the road.
    at,h=site(k,3432,10.3)
    art.box(at(0,1.33,-1.41),(14.7,13.91,1.56),h,cream)
    art.box(at(0,4.47,.15),(8.74,7.31,6.42),h,white)
    art.box(at(0,4.47,6.47),(9.035,7.43,.219),h,ochre)
    art.roof(at(0,4.47,6.67),8.92,7.37,1.42,h,clay)
    for i in range(-1,2):
        portal(at,h,2.827*i,.795,.148,.953,1.86,pale,lin(0x244D43))
        art.box(at(2.827*i,.765,3.385),(1.306,.11,2.27),h,shadow)
        for sign in (-1,1):
            art.box(at(2.827*i+sign*.789,.674,3.385),(.411,.27,2.27),h,blue)
    balcony(at,h,0,.06,3.269,7.902)
    citrus(at,5.75,-2.71,.15)
    pot(at,5.68,-4.24,.15,1.42)
    pot(at,4.61,-4.447,.15,.98)
    for i,(r,hi,tone) in enumerate(((1.58,.27,ochre),(1.4,.62,cream),(1.237,.641,blue),(.368,1.041,pale),(.847,1.22,white),(.221,1.59,cream))):
        base=(0,.27,.62,.641,1.041,1.22)[i]
        art.tube(at(-5.3,-2.51,base+.148),r,r,hi-base,tone,tone,12,tone)
    art.tube(at(-5.3,-2.51,1.683),.088,.056,1.53,shadow,iron,10,bronze)
    lantern(at,h,-5.3,-2.51,3.191,1.227)

    def pinsapo(at,x,y,z,t):
        # A Spanish fir carries horizontal whorls of short, dense foliage.
        dark,mid,tip=lin(0x193729),lin(0x2A5241),lin(0x587461)
        art.tube(at(x,y,z),.217,.082,.88*t,bronze,iron,7)
        for j in range(5):
            r=t*(.225-j*.0341)
            art.tube(at(x,y,z+(.201+.139*j)*t),r,.115*r,t*.291,dark,tip if j>2 else mid,9)

    # Tilt individual beds of the limestone sierra above the town. Buttresses,
    # joints and summits overlap rather than repeating one continuous cliff face.
    for j in range(14):
        at,h,z=place(10433+j*39,168+27*math.sin(j))
        escarpment(at,0,0,z+18+26*math.sin(j*1.656)+12*math.cos(j),44,53,94,j+3)
    for j in range(17):
        at,h,z=place(10404+j*32,104+11*math.sin(j))
        escarpment(at,0,0,z+6+13*math.sin(j*1.656),32,39,44,j+8)
        for i in range(4):
            panel(at,trees,-7+4*i,-19,z-17,12+i,21+i,1.227*i+.371,3 if i%2 else 2,3,2)
    for d in range(9950,11080,13):
        for side in (-1,1):
            if 10560<d<10810 and side==1:continue
            for j in range(4):
                tree(d+1.42*j,side*(16+j*13+d%8),2 if (d+j)%3==0 else 3,9+(d+j)%7)
            if abs(d-10660)<229:
                at,h,z=place(d,side*(12.84+d%5))
                pinsapo(at,0,0,z-.48,11.64+d%3)

    # Grazalema's whitewashed blocks follow the slope up to tree line.
    for j in range(5):
        for i in range(16):
            d=10570+i*10.52+3.16*(j%2);v=36+j*11+math.sin(d*2)
            if (10651<d<10723 and j<2) or (10674<d<10710 and j==2):continue
            villa(d,v,8.57+.612*((i+j)%3),7.3+.92*(i%3),5.86+.57*((i+j)%3),i+2*j,1.32+j*1.39,8.69)
            if (i+j)%4==0:
                at,h,z=place(d,v-5.91)
                pinsapo(at,0,0,z,8.9+i%6)
    for d,v in ((10632,14.81),(10643,16.62),(10651,17.25),(10723,17.1),(10733,18.04),(10746,23.05)):
        villa(d,v,8.684,8.151,6.276+d%3,d,.791,6.2)
    for d,v in ((10634,20),(10645,22),(10649,32),(10689,27),(10723,24),(10733,28),(10737,36)):
        at,h,z=place(d,v)
        for dx,dy in ((0,0),(3.66,4.938),(-2.91,6.429)):
            pinsapo(at,dx,dy,z-1.2,11+d%4+dy*.495)

    # Gardener's wall below the plaza, low flowerbeds on both sides.
    for j in range(10):
        d=10632+9.61*j
        at,h,z=place(d,21.24+1.31*math.sin(j))
        ramble(at,h,0,0,z-.77,9.314,.81,2.01)
        for i in range(5):
            bunch(at(-3.54+i*1.751,-1.348,z-.39),1.063+.312*(i%3),leaf,lin(0x3C6D32),lin(0x769543))
            for q in range(3):
                art.tube(at(-3.64+i*1.751+.355*q,-2.025,z+.874-.13*q),.162,.136,.25,lin(0xAC1F2B),lin(0xE63763),5,lin(0xF37F98))
        if j%3!=1:citrus(at,-1.61,1.21,z)
    # The clock is on the town hall, directly over the three arches.
    at,h,z=place(10672,36)
    z+=1.97
    art.box(at(0,0,z-6.311),(18.41,12,6.311),h,bronze)
    art.box(at(0,0,z),(17.97,11.3,8.89),h,white)
    art.roof(at(0,0,z+8.89),18.022,11.71,1.762,h,clay)
    for q in (-1,0,1):
        x=5.25*q
        portal(at,h,x,-5.681,z,1.901,2.194,ochre,shadow)
        portal(at,h,x,-5.691,z+4.631,.88,1.87,pale,lin(0x275647))
        art.box(at(x,-5.752,z+4.631),(.097,.117,2.72),h,cream)
        for side in (-1,1):
            art.box(at(x+side*1.191,-5.811,z+4.758),(.572,.269,2.251),h,leaf)
    balcony(at,h,0,-6.476,z+4.572,15.946)
    for x in (-5.43,-2.67,2.67,5.43):pot(at,x,-6.231,z+4.68,1.03)
    for x in (-7.731,0,7.731):
        beam(art,at(x,-6.447,z+4.581),at(x,-7.64,z+8.68),.055,.053,shadow)
        for j in range(3):
            c=([leaf,white,leaf] if x<0 else [clay,gold,clay] if x==0 else [blue,blue,blue])[j]
            art.box(at(x+.829,-7.59+j*.112,z+8.183-.461*j),(1.791,.091,.475),h,c)
    art.box(at(0,-3.41,z+8.89),(3.51,4.33,4.193),h,pale)
    art.box(at(0,-3.41,z+13.02),(3.81,4.671,.31),h,ochre)
    art.roof(at(0,-3.41,z+13.33),3.41,4.175,1.39,h,clay)
    for i in range(24):
        a=math.tau*i/24;b=math.tau*(i+1)/24
        def clock(q,r,y):return at(r*math.cos(q),y,z+11.094+r*math.sin(q))
        art.face((clock(a,1.188,-5.652),clock(b,1.188,-5.652),at(0,-5.652,z+11.094)),(white,)*3)
        art.face((clock(a,1.188,-5.652),clock(a,1.31,-5.647),clock(b,1.31,-5.647),clock(b,1.188,-5.652)),(shadow,)*4)
        if i%2==0:beam(art,clock(a,.913,-5.706),clock(a,1.123,-5.706),.112,.116,shadow)
    for a,r in ((2.42,1.034),(.611,.73)):
        beam(art,at(0,-5.729,z+11.094),clock(a,r,-5.731),.143,.137,shadow)
    art.tube(at(0,-3.41,z+14.7),.052,.047,1.291,iron,iron,6,shadow)
    art.box(at(.27,-3.41,z+15.66),(1.283,.099,.198),h,iron)

    # Nuestra Señora de la Aurora has rough grey masonry, open twin
    # bell bays, a smaller third bay and a dome on an octagonal drum.
    at,h,z=place(10702,42)
    z+=3.148
    grey=lin(0x9B8C7C)
    art.box(at(0,0,z-7.341),(24.644,26.62,7.341),h,bronze)
    art.box(at(.93,0,z),(17.72,25.88,9.41),h,pale)
    art.roof(at(.93,0,z+9.41),18.11,26.06,3.917,h,clay)
    art.box(at(-4.44,0,z),(9.1,26.411,13.72),h,white)
    art.roof(at(-4.44,0,z+13.72),9.13,26.4,2.591,h,tile)
    art.tube(at(.13,2.947,z+12.64),6.49,6.49,4.457,pale,cream,8,cream)
    crown(at,.13,2.947,z+17.095,6.147)
    for n in range(7):
        y=-10.919+n*3.66
        art.box(at(-9.254,y,z),(.711,.724,13.86),h,cream)
        art.box(at(-9.317,y+1.644,z+6.217),(.286,1.59,4.516),h,iron)
        for u in (-.81,.81):
            art.box(at(-9.387,y+1.644+u,z+6.053),(.296,.155,4.882),h,ochre)
    art.box(at(.72,-12.81,z),(18.92,2.184,11.91),h,grey)
    portal(at,h,-3.67,-13.927,z,2.237,4.27,cream,shadow)
    for x in (-7.65,.27,2.14,9.23):
        art.box(at(x,-14.031,z),(.624,.64,12.221),h,ochre)
    for lo,w,x in ((11.8,19.33,.73),(17.12,10.797,5.48),(21.74,5.34,5.48)):
        art.box(at(x,-12.827,z+lo),(w,2.82,.512),h,grey)
        art.box(at(x,-12.827,z+lo+.45),(w+.133,3.14,.216),h,cream)
    for i in range(2):
        for x in ((1.24,5.48,9.72) if not i else (3.616,7.344)):
            art.box(at(x,-12.81,z+12.436+5.351*i),(1.51,2.184,4.83-i*.873),h,grey)
        for x in ((3.36,7.60) if not i else (5.48,)):
            y=z+14.12+5.19*i
            art.tube(at(x,-12.863,y),1.062-.21*i,.489,1.581,bronze,shadow,9,iron)
            art.box(at(x,-12.864,y+1.55),(3.12-i*.178,.278,.304),h,shadow)
    art.roof(at(5.48,-12.827,z+22.391),4.892,2.931,1.71,h,grey)
    cross(at,h,5.48,-12.827,z+24.11,2.133)

    # An open pasture below the mirador. Match the same flat patch
    # to the flock's footprint before letting the meadow roll away.
    at,h=site(k,10668,6.26)
    art.box(at(0,4.362,-.458),(15.34,12.516,.514),h,lin(0x798441))
    for j in range(32):
        x=-7.341+j*.476
        for side in (-1,1):
            yy=-1.817 if side<0 else 11.12
            art.tube(at(x,yy,-.13),.271,.213,.221+.126*math.sin(j*.886),bronze,ochre,6,pale)
    for j in range(51):
        x=-7.44+j*.296;y=6.46+.979*math.cos(j*.713)
        bunch(at(x,y,.015),.743+.214*math.sin(j*.863),leaf,lin(0x7A8134),lin(0x9DAB52))
        if j%2==0:
            for i in range(3):
                art.tube(at(x+i*.143,y,.83+.132*i),.057,.056,.124,leaf,lin(0xBD8CC8),6,lin(0xDA9BD8))
    for j in range(15):
        x=j-7
        art.box(at(x,8.72,-.42),(.151,.167,1.946),h,bronze)
    for up in (.65,1.349):
        art.box(at(0,8.731,up),(14.091,.138,.172),h,bronze)
    for d in range(10556,10770,9):
        if 10650<d<10686:continue
        at,h,z=place(d,7.89)
        for j in range(4):
            art.tube(at(j-2,math.sin(d+j),z-.169),.741,.524,.586+.462*math.cos(j),bronze,pale,6,cream)
        if d%2==1:tree(d,13,2,7.771+d%4)

    # Low, jointed parapet along the outside of winding mountain bends.
    for a,b,side in ((70,320,-1),(3350,3520,-1),(6110,6380,1),(10480,10800,-1),(BRIDGE+54,BRIDGE+95,-1)):
        last=None
        for d in range(a,b,4):
            pt=k.road.pos(d,side*4.08,.34)
            if last:beam(art,last,pt,.58,.72,ochre)
            if d%12==a%12:
                at,h,z=place(d,side*4.08);art.box(at(0,0,0),(.72,.7,.9),h,pale)
            last=pt
    # Puente Nuevo deck and its deep masonry spandrels. The upper gallery is supported by
    # two smaller arches; the central arch rises above a narrow river between tall piers.
    at,h=site(k,BRIDGE)
    # Extrude the silhouette of the original side elevation. The arch soffits,
    # recessed upper windows and battered piers then align on both elevations.
    import bpy
    from array import array
    from pathlib import Path
    elevation=pictured(k,'PuenteElevation')
    source=Path(__file__).resolve().parents[2]/'frontend/projects/ride/public/courses/pueblos-puente.webp'
    image=bpy.data.images.load(str(source),check_existing=False)
    w,hpx=image.size[:];pix=array('f',[0])*(w*hpx*4)
    image.pixels.foreach_get(pix)
    nx,ny=185,145
    def filled(i,j):
        if not(0<=i<nx and 0<=j<ny):return False
        return pix[(int((j+.5)*hpx/ny)*w+int((i+.5)*w/nx))*4+3]>.59
    def pt(i,j,v):return at((i/nx-.5)*99,v,-74+j/ny*78)
    for side in (-1,1):
        v=side*6.14
        picture(elevation,(pt(0,0,v),pt(nx,0,v),pt(nx,ny,v),pt(0,ny,v)),((0,0),(1,0),(1,1),(0,1)))
    # Keep the raised gallery relief on the outside elevations. Extending
    # its skyline across the full width would put stone through the lane.
    for j in range(ny):
        if (j+1)*78/ny>=74:continue
        for i in range(nx):
            if not filled(i,j):continue
            for di,dj,ia,ja,ib,jb in ((0,-1,i,j,i+1,j),(0,1,i,j+1,i+1,j+1),(-1,0,i,j,i,j+1),(1,0,i+1,j,i+1,j+1)):
                if filled(i+di,j+dj):continue
                pts=(pt(ia,ja,-6.1),pt(ib,jb,-6.1),pt(ib,jb,6.1),pt(ia,ja,6.1))
                picture(ashlar,pts,((0,j/10),(1/nx*14,j/10),(1/nx*14,j/10+1.6),(0,j/10+1.6)))
    bpy.data.images.remove(image)
    # Match the shallow climb across the bridge. A level slab here would
    # pierce the asphalt before the rider reaches the crown.
    for d in range(15664,15760,4):
        p,q=k.road.pos(d,0,-.51),k.road.pos(d+4,0,-.51)
        beam(art,p,q,11.95,.81,ochre)
    # The earlier relief covers the gallery, the upper central arch and
    # both side spans. Carry both battered piers to the lower river arch.
    for side in (-1,1):
        art.box(at(side*26.21,0,-104.2),(23.26,12.27,30.47),h,ochre)
        for face in (-1,1):
            for z0,z1 in ((-103.76,-90.6),(-90.57,-73.87)):
                picture(ashlar,tuple(at(side*xx,6.18*face,zz) for xx,zz in
                               ((14.57,z0),(37.89,z0),(37.89,z1),(14.57,z1))),((0,0),(2.4,0),(2.4,1.51),(0,1.51)))
        for z in (-92.72,-75.06):
            art.box(at(side*26.21,0,z),(23.72,13.14,.809),h,ochre)
    # Radial stones follow each soffit. Their individual returns make
    # the thickness of the masonry visible as the camera swings around.
    for i in range(25):
        a=math.pi*i/25;b=math.pi*(i+1)/25
        def vault(q,y,r):return at(r*math.cos(q),y,-96.7+r*math.sin(q))
        picture(ashlar,(vault(a,-6.17,14.6),vault(a,6.17,14.6),vault(b,6.17,14.6),vault(b,-6.17,14.6)),((0,0),(1.56,0),(1.56,.31),(0,.31)))
        for sign in (-1,1):
            f=6.16*sign
            q=(vault(a,f,14.6),vault(b,f,14.6),at(14.6*math.cos(b),f,-73.91),at(14.6*math.cos(a),f,-73.91))
            picture(ashlar,q,((i/5,0),((i+1)/5,0),((i+1)/5,1.7),(i/5,1.7)))
            col=cream if i%4 else ochre
            art.face((vault(a,f*1.02,14.6),vault(b,f*1.02,14.6),vault(b,f*1.02,16.26),vault(a,f*1.02,16.26)),(col,)*4)

    # The southwest shoulder drops away across a ravine. Keep its edge
    # clear of the approaching road. Offset strata by the depth of each
    # broken ledge to reveal parallax from the lookout.
    def lip(side,j,t):
        y=46-j*2.516
        x=side*(40.79+2.153*math.sin(j*.982)+1.43*math.cos(j*.413+t))+.341*y
        x+=side*(6+3.28*math.cos(j*.396))*math.sin(t*math.pi)
        z=-102+98*t+math.sin(.39*j+.5*t)*t*2.04-16.3*smooth(15,55,-y)
        return at(x,y,z)
    for sign in (-1,1):
        for j in range(39):
            for level in range(5):
                u=level/5;v=(level+1)/5
                q=(lip(sign,j,u),lip(sign,j+1,u),lip(sign,j+1,v),lip(sign,j,v))
                picture(crag,q,((j*.18,u*3.19),((j+1)*.18,u*3.19),((j+1)*.18,v*3.19),(j*.18,v*3.19)))
                c=.71+.13*math.sin(j+sign*3)+.031*level
                crag.colours[-4:]=[(c,c*.642,c*.371,1)]*4
            if j%3==0:
                bunch(lip(sign,j,.48+.32*math.sin(j*.72)),2.98,leaf,lin(0x486832),lin(0x92984C))
            x,y,z=lip(sign,j,1)
            x2,y2,z2=lip(sign,j+1,1)
            rise=.61*math.sin(j*.251+sign)
            s1=(x+sign*17,y,z+rise);s2=(x2+sign*17,y2,z2+rise)
            art.face(((x,y,z),(x2,y2,z2),s2,s1),(bronze,ochre,ochre,bronze))
            far1=s1[0],s1[1],s1[2]-99
            far2=s2[0],s2[1],s2[2]-99
            picture(crag,(s1,s2,far2,far1),((0,0),(.15,0),(.15,3.16),(0,3.16)))
            if j==38:
                picture(crag,((x2,y2,z2),s2,far2,(x2,y2,z2-99)),((0,0),(.83,0),(.83,4.12),(0,4.12)))
            if j%3==0 and abs(46-(j+1)*2.516)>8:
                bunch((s2[0]-8.73*sign,y2,z2-.871),2.067,leaf,lin(0x4F652D),lin(0x728034))
    # Just upstream of the arches, expose the pale ravine and
    # a dark belt of waterside vegetation through the central opening.
    for j in range(16):
        x=j*6.63-44.15
        z=-22.72-9.62*math.sin(.5*j)
        picture(crag,(at(x,33,-94),at(x+8,33,-94),at(x+8,33,z),at(x,33,z)),
                ((j/5,0),((j+1)/5,0),((j+1)/5,4.31),(j/5,4.31)))
        panel(at,trees,x,32,z-5.54,14.41,10.41,.441,j%2,3,2)
    # Stagger a second terrace on both banks, away from the bridge
    # axis, to break up the distant rim on the climb to the deck.
    for j in range(6):
        x=78.461+j*10.127;y=-43.014+j*4.311
        art.box(at(x,y,-19.423),(10.841,9.762,23.892+j%4),h,cream)
        panel(at,front,x,y-4.923,-2.961,10.771,7.318+j%4,0,j%3,2,2)
        art.roof(at(x,y,4.462+j%4),10.924,9.987,1.848,h,tile)
    # Guard stones, iron standards and paired lamps along the actual deck.
    for side in (-1,1):
        art.box(at(0,side*5.37,-.04),(98.07,.664,1.18),h,ochre)
        art.box(at(0,side*5.37,1.127),(98.12,.834,.157),h,cream)
        for j in range(-4,5):
            x=11.32*j;y=side*5.36
            art.box(at(x,y,.178),(.891,.931,1.442),h,pale)
            if j%2:
                art.tube(at(x,y,1.541),.137,.076,2.537,iron,shadow,8,iron)
                for sign in (-1,1):
                    beam(art,at(x,y,3.467),at(x+sign*.63,y,3.93),.072,.069,iron)
                    lantern(at,h,x+sign*.63,y,3.91,1.04)
    for i in range(7):
        x=-45.1-i*5.043
        y=-12.749-(i%2)*3.72
        art.box(at(x,y,-41.6),(5.742,10.637,41.46),h,ochre)
        art.box(at(x,y,-.221),(5.413,9.317,7.072+i%3),h,cream)
        panel(at,front,x,y-4.716,-.127,5.347,7.093+i%3,0,i%3,2,2)
        art.roof(at(x,y,6.82+i%3),5.934,9.625,1.338,h,tile)
    # Parador and houses on the far shoulder, with three rows of stone
    # arches looking back across the valley and shaded dining terraces.
    for i in range(6):
        x=47.251+i*12.16;y=-12.41-(i%3)*3.27
        art.box(at(x,y,-48.271),(12.45,12.536,48.478),h,bronze)
        art.box(at(x,y,.141),(12.03,11.688,12.43+1.93*(i%2)),h,pale)
        art.roof(at(x,y,12.51+1.93*(i%2)),12.137,11.93,2.263,h,tile)
        for level in range(3):
            for j in (-1,0,1):
                portal(at,h,x+3.816*j,y-5.901,.187+4.071*level,1.29,2.24,ochre,iron)
            art.box(at(x,y-6.181,4.132+4.079*level),(12.06,.931,.311),h,cream)
        art.box(at(x,y-8.471,-.51),(12.356,5.841,.589),h,pale)
        for side in (-1,1):
            art.tube(at(x+side*3.31,y-8.24,0),.062,.061,2.681,iron,bronze,8)
            art.tube(at(x+side*3.31,y-8.24,2.521),1.986,.132,.711,cream,white,8,pale)
    at,h=site(k,BRIDGE)
    for i in range(7):
        x=-45.1-i*5.043
        y=-12.749-(i%2)*3.72
        panel(at,front,x,y+4.722,-.116,5.29,7.119+i%3,0,(i+1)%3,2,2)
        if i==6:panel(at,front,x-2.796,y,-.148,9.333,7.136+i%3,math.pi/2,1,2,2)
    # Give the near lookout its own masonry juts, planted face and
    # cypress silhouettes to frame the opening from above.
    for d in range(15404,15593,6):
        at,h,z=place(d,8.873)
        if d%4==0:tree(d,18.362+d%4,0,8.672+d%3)
        if 15452<d<15483:continue
        ramble(at,h,.1,.1,z-.21,5.624,.55,1.481)
        cypress(at,0,1.118,z,7.612+d%4)
        if d>15503:
            at,h,z=place(d,-7.8)
            art.box(at(0,0,-51.94),(6.228,6.354,51.415),h,ochre)
            for j in range(3):bunch(at(j*1.2-1,0,-1.4+j*.421),2.221,leaf,lin(0x627641),lin(0x9A9A52))
            tree(d,6.25,1,6.91)
    for d in range(15448,15512,5):
        at,h=site(k,d,5.614)
        ramble(at,h,0,0,-.462,4.882,.44,1.756)
        if d%3==0:pot(at,-1.337,-.662,-.071,1.524)
    for d in range(15444,15511,5):
        at,h,z=place(d,-4.44)
        art.box(at(0,0,-.47),(4.77,.716,.835),h,bronze)
        art.box(at(0,0,.367),(4.871,.73,.097),h,cream)
        if d%4==0:
            pot(at,0,.11,.464,1.076)
    # The Guadalévín drops in steps below the small arch. Split the
    # cascade over dark wet rock and widen the water between falls.
    at,h=site(k,BRIDGE)
    river=pictured(k,'ZaharaWater') if 'ZaharaWater' not in k.B else k.B['ZaharaWater']
    def channel(n,side,bank=0):
        y=n*2
        x=.495*y+1.721*math.sin(n/3.61)+side*(4.36+.73*math.sin(n/2)+bank)
        z=-95.04-6.13*(1-smooth(-8,-5,n))-4.1*(1-smooth(-17,-15,n))
        return at(x,y,z+bank*.184)
    for n in range(-62,37):
        q=(channel(n,-1),channel(n,1),channel(n+1,1),channel(n+1,-1))
        picture(river,q,((0,0),(1,0),(1,1),(0,1)))
        river.colours[-4:]=[lin(0xECF8EC if -9<n<-4 or -19<n<-14 else 0x2D7871)]*4
        for sign in (-1,1):
            q=(channel(n,sign),channel(n,sign,6),channel(n+1,sign,6),channel(n+1,sign))
            art.face(q,(bronze,ochre,bronze,iron))
            if n%3==0:bunch(channel(n,sign,3),1.813,bronze,leaf,lin(0x5F8647))
    for j in range(22):
        d=BRIDGE+58+(j%9)*9+(j//9)*4;v=15+j//9*15
        house(d,v,7.8,7.4,6.2+j%4,j%3)
    # Recessed bights in a green bank, with exposed red earth where
    # reservoir levels fluctuate. Give each spit its own cap and shore.
    water_level=LAKE-height(6240)
    for d in range(5960,6570,10):
        for band in range(4):
            v=274+14*band+6*math.sin(d*1.776)
            # Far terrain vertices gradually align to the map y axis.
            # Plant into the same frame rather than rotating around a bend.
            px,py,_=k.road.pos(d)
            def stand(a,b,c):return (px+a,py+v+b,c)
            for a in (.42,2.062):
                panel(stand,trees,0,0,ground(d,v)-3.74,15.77,12.8+d%6,a,(band+1)%2,3,2)
    at,h=site(k,6240,0)
    for i,(x,y,rx,ry,t) in enumerate(((-127,120,62,75,23),(-61,173,89,46,29),
                                      (-31,93,21,14,3.6),(41,139,37,23,6.2),
                                      (98,95,57,31,9.6),(163,85,61,49,7.4),
                                      (126,164,99,67,32),(87,202,143,33,28))):
        levels=((-1.4,1),(.76,.938),(1.49,.898),(t*.58,.573),(t,.073))
        def shore(j,k):
            a=(j%27)*math.tau/27
            dz,r=levels[k]
            wobble=1+.069*math.sin(7*a+i)+.08*math.cos(4*a)
            return at(x+rx*math.cos(a)*r*wobble,y+ry*math.sin(a)*r*wobble,water_level+dz)
        for j in range(27):
            tones=[lin(0xA75935),lin(0xCD7645),lin(0xD39757),lin(0x7C9241),lin(0x71833E)]
            for q in range(4):
                a,b=tones[q:q+2]
                art.face((shore(j,q),shore(j+1,q),shore(j+1,q+1),shore(j,q+1)),(a,a,b,b))
            art.face((shore(j,4),shore(j+1,4),at(x,y,water_level+t)),(leaf,)*3)
        for j in range(13):
            a=j*2.4+i;r=.14+(j%3)*.177
            panel(at,trees,x+rx*math.cos(a)*r,y+ry*math.sin(a)*r,
                  water_level+t*(.93-.78*r)-1.11,6.89+j%5,6.41+j%4,.816+j*.37,j%2,3,2)
    # Ramp down from a small landing beside the turnout to an L-shaped
    # floating pontoon. Boats are tied across the far side of its fingers.
    at,h=site(k,6260,0)
    z=LAKE-height(6260)
    art.box(at(0,8.81,-.713),(4.34,4.51,.78),h,ochre)
    beam(art,at(0,10.67,-.03),at(0,28.08,z+.31),2.87,.217,bronze)
    for side in (-1,1):
        for j in range(8):
            y=10.67+j*17.41/7;zz=-.03+j*(z+.34)/7
            art.box(at(side*1.344,y,zz),(.085,.094,1.126),h,pale)
        for up in (1.096,.533):
            beam(art,at(side*1.344,10.67,up-.03),at(side*1.344,28.08,z+.31+up),.077,.077,white)
    for j in range(32):
        art.box(at(-16+j*.89,28.87,z-.241),(.877,2.81,.671),h,pale if j%4 else ochre)
    for j in range(6):
        x=-15.64+5.352*j
        art.box(at(x,33.477,z-.224),(.947,6.44,.644),h,pale)
        for y in (30.45,36.31):
            art.tube(at(x,y,z+.393),.133,.133,.929,iron,iron,8,pale)
        if j==5:continue
        sail=lin((0xDE4932,0x2D85AB,0xFABD19,0x4C8572,0xD8324C)[j])
        for sign in (-1,1):
            u=x+2.676+sign*1.07
            art.box(at(u,33.73,z-.094),(.781,4.69,.617),h,white)
            art.box(at(u,33.73,z+.5),(.831,4.75,.164),h,sail)
            for y in (32.46,34.83):
                art.box(at(u,y,z+.609),(.075,.076,1.964),h,iron)
        art.box(at(x+2.676,33.687,z+.11),(2.52,3.46,.351),h,pale)
        art.box(at(x+2.676,33.08,z+.431),(1.776,.543,.547),h,sail)
        art.box(at(x+2.676,33.633,z+2.495),(2.82,3.41,.122),h,sail)
        for y in (31.923,35.362):
            art.box(at(x+2.676,y,z+2.265),(2.85,.114,.28),h,sail)
    # The white farmhouse on the opposite headland helps gauge its
    # distance from the tower. Site it directly on the capped summit.
    at,h=site(k,6240,0)
    for i in range(3):
        x=-61+(i-1)*7.367
        y=173-.42*i
        z=water_level+28.17
        art.box(at(x,y,z-2.1),(7.651,7.38,7.117+1.02*(i%2)),h,white)
        art.roof(at(x,y,z+4.981+1.02*(i%2)),7.93,7.4,1.42,h,tile)
        panel(at,front,x,y-3.761,z-.3,7.51,5.317+1.02*(i%2),0,i,2,2)
    cypress(at,-47,172,water_level+26.486,10.5)
    # A small intake tower catches the light between the peninsulas.
    at,h=site(k,6232,71)
    z=LAKE-height(6232)
    art.tube(at(0,0,z-.8),2.13,1.97,6.95,bronze,cream,12,cream)
    art.tube(at(0,0,z+6.15),2.37,2.37,.34,pale,white,12,pale)
    art.box(at(0,0,z+6.46),(2.61,2.51,2.14),h,white)
    art.roof(at(0,0,z+8.58),2.59,2.49,.79,h,tile)
    art.box(at(0,-1.275,z+6.45),(.944,.11,1.866),h,iron)
    for j in range(12):
        a=math.tau*j/12
        art.box(at(2.18*math.cos(a),2.18*math.sin(a),z+6.49),(.083,.081,.91),h,iron)
        beam(art,at(2.18*math.cos(a),2.18*math.sin(a),z+7.38),at(2.18*math.cos(a+math.pi/6),2.18*math.sin(a+math.pi/6),z+7.38),.068,.064,shadow)
    for d in range(6180,6300,4):
        if 6203<d<6235 or 6254<d<6268:continue
        at,h,z=place(d,7.93)
        for j in range(7):
            x=.74*j-2;y=.75*math.sin(d*.042+j)
            bunch(at(x,y,z-.31),.493+.219*math.sin(j*2+d),leaf,lin(0x67712D),lin(0xA5AC57))
            if j%4==0:
                for q in range(3):
                    art.tube(at(x+.08*q,y,z+.202+.048*q),.073,.082,.083,leaf,gold,5,lin(0xFFF1AA))
    for j in range(15):
        d=6076+j*21
        tree(d,-8.57-(j%3)*1.393,j%2,5.914+.86*(j%3))
        if d<6189 or d>6267:
            at,h,z=place(d,7.48)
            art.tube(at(0,0,z-.049),.21,.15,1.014,bronze,ochre,8)
            bunch(at(0,0,z+.422),.884,leaf,lin(0x648239),lin(0x90A54C))
    for d in range(6100,6320,9):
        at,h,z=place(d,-12.3)
        cypress(at,0,0,z,7.33+d%4)
        tree(d,-17.73-d%26,d%2,5.25+d%5)

    for d in range(3340,3510,13):
        tree(d,-13-d%19,0,4.8)
    # Shade the steps and windows beside the square, leaving a
    # view up the slope towards the broken walls of the castle.
    for d in (20896,20905,20914,20923):
        villa(d,11.28,8.854,7.609,6.78+d%3,d//9,.341,2.814)
        at,h=site(k,d,6.61)
        balcony(at,h,.16,.01,3.315,5.221)
        for x in (-2.73,2.73):pot(at,x,-.163,.029,1.192)
        if d==20923:citrus(at,3.811,.539,.056)
    for d in (20913,20929):
        villa(d,-13.17,11.27,7.28,6.281,d,.27,4.6)
        at,h=site(k,d,-6.668)
        ramble(at,h,0,0,-.24,12.549,.417,1.221)
        citrus(at,-.917,-1.96,0)
    # Olvera opens out into the church plaza below a second limestone
    # spur. Keep the octagonal lanterns distinct from Zahara's single spire.
    for d in range(20700,21140,12):
        for side in (-1,1):
            if 20889<d<20996 and side>0 or 20907<d<20935 and side<0:continue
            house(d,side*(10.822+d%3),10.422,6.82,6.484+d%4,d%3)
            at,h,z=place(d,side*6.898)
            if side>0 and d%5:balcony(at,h,0,.029,z+3.214,5.778)
            for i in (-1,1):
                pot(at,i*3.64,.022,z,1.322)
            if d%5==0:citrus(at,-2.23,0,z)
    for i in range(3):
        for j in range(11):
            d=20874+j*11.272;v=40+11*i+.561*math.sin(j)
            villa(d,v,10.23,8.172,6.12+(j+i)%4,j+i,3.172+4.17*i,14.9)
    at,h,z=place(20960,84)
    escarpment(at,0,0,z+36,40,35,48,7)
    summit(at,h,z+35.9)
    for x in (-11.331,13.44):
        art.tube(at(x,-3,z+20),4.842,4.141,18.476,bronze,ochre,12,ochre)
        for j in range(10):
            a=j*math.tau/10
            art.box(at(x+3.73*math.cos(a),-3+3.73*math.sin(a),z+38.472),(1.132,1.129,1.37),h+a,ochre)

    at,h=site(k,20944,13.3)
    art.box(at(6.57,5.487,-1.243),(43.62,28.742,1.42),h,lin(0xC5B499))
    for j in range(5):
        art.box(at(6.36,-6.63+j*.525,.159), (30.54-j*.853,1.359,.147*(j+1)),h,cream)
    art.box(at(6.36,9.057,.173),(25.243,26.51,1.057),h,pale)
    art.box(at(6.36,10.462,1.207),(20.94,24.832,12.251),h,cream)
    art.roof(at(6.36,10.462,13.447),21.365,24.832,2.993,h,clay)
    for j in range(5):
        y=1.65+4.51*j
        art.box(at(-4.382,y,1.217),(.65,.841,12.246),h,ochre)
        art.box(at(-4.234,y+2.134,5.883),(.231,1.613,4.013),h,iron)
        for k1 in (0,4.02):
            art.box(at(-4.341,y+2.134,5.797+k1),(.346,1.958,.245),h,cream)
        art.box(at(-4.241,y+2.13,1.611),(.27,2.311,2.784),h,ochre)
    art.tube(at(6.36,10.394,14.282),7.61,7.61,4.152,white,cream,12,cream)
    crown(at,6.36,10.394,18.42,7.411)
    cross(at,h,6.36,10.394,29.47,1.475)
    art.box(at(6.36,-2.747,1.198),(12.97,1.79,12.374),h,white)
    portal(at,h,6.36,-3.669,1.218,1.684,3.322,ochre,lin(0x392920))
    for x in (2.157,3.88,8.84,10.564):
        art.box(at(x,-3.873,1.17),(.752,.742,11.956),h,pale)
        for z in (1.207,2.331,12.522):
            art.box(at(x,-3.847,z),(.933,.919,.37),h,ochre)
    for z in (6.986,12.948):
        art.box(at(6.36,-3.846,z),(11.494,1.048,.462),h,ochre)
    portal(at,h,6.36,-3.68,8.183,1.134,1.69,cream,iron)
    art.roof(at(6.36,-2.431,13.332),1.8,11.822,2.971,h+math.pi/2,tile)
    cross(at,h,6.36,-3.671,16.251,1.668)
    for x in (0,12.72):
        art.box(at(x,0,.819),(6.271,6.284,13.86),h,white)
        for sign in (-1,1):
            art.box(at(x+sign*2.782,-3.227,1.181),(.593,.317,13.456),h,ochre)
            art.box(at(x-3.197,sign*2.796,1.172),(.323,.603,13.488),h,ochre)
        for z in (2.31,7.066,14.399):
            art.box(at(x,0,z),(6.621,6.626,.268),h,ochre)
        for z in (3.216,8.178):
            portal(at,h,x,-3.197,z,1.042,1.971,cream,shadow)
            art.box(at(x-3.175,0,z),(.153,1.753,2.521),h,shadow)
        for j in range(8):
            a=math.tau*(j+.5)/8
            art.box(at(x+2.917*math.cos(a),2.917*math.sin(a),14.66),(.739,.693,5.063),h+a,cream)
        for z in (14.636,19.627):
            art.tube(at(x,0,z),3.163,3.292,.431,ochre,white,8,pale)
        art.tube(at(x,0,20.058),3.17,1.391,2.137,tile,clay,8,clay)
        art.tube(at(x,0,22.19),1.223,1.141,2.056,cream,white,8,ochre)
        art.tube(at(x,0,24.209),1.391,.113,1.572,clay,tile,8,clay)
        cross(at,h,x,0,25.782,1.859)
    for j in range(4):
        ramble(at,h,-11.74,1.291+6.128*j,.174,8.822,.529,1.541)
        cypress(at,-8.79,2.722+6.128*j,.174,8.04+(j%3)*1.69)
        pot(at,-10.17,.487+6.128*j,.174,2.13)
    art.tube(at(12.72,0,16.232),1.154,.467,1.977,bronze,shadow,12,iron)
    for side in (-1,1):
        x=6.36+15.44*side
        citrus(at,x,-4.428,.174)
        for j in range(3):
            pot(at,x-1.632+j*1.57,-6.883,.174,1.382)
        art.tube(at(x,-7.168,.169),.119,.074,2.778,shadow,iron,8)
        lantern(at,h,x,-7.168,2.897,1.268)
    for j in range(4):
        last=None
        for x in range(-2200,23400,76):
            # The Olvera climb crosses map y=1000 twice. Keep both
            # far hill ribbons outside the entire riding corridor.
            y=(1 if j%2 else -1)*(1420+550*(j//2))
            z=675+77*math.sin(x/590+j)+45*math.sin(x/248-j)+18*math.sin(x/87)+118*math.exp(-((x-10500)/1200)**2)
            pts=((x,y,466),(x,y,z));col=lin((0x918F83,0x8D9589,0xA7A69C,0xAFACA3)[j])
            if last:art.face((last[0],pts[0],pts[1],last[1]),(col,)*4)
            last=pts
    return {'efforts':0}


THEME={'lay':route,'land_builder':land,'road_builder':road,'terrain':{'sea':False},'road_half_width':3.43,
       'land':{'mid':0xB7A482},'sky':[0xFFEFCF,0xD4EAF6,0x8BD9F6,0x64C0E8,0x319BE5],
       'haze':0xC3D2D6,'light':[0xFFF3D8,2.39],'fill':[0xBED7E5,0xCCBDA2],
       'sun_radius':7,'sun_altitude':.98,'sun_azimuth':-.8}
