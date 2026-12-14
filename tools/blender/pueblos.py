"""A compressed Andalusian itinerary from olive terraces to the bridge over El Tajo."""
import math
from bondi import beam
from iten_landmarks import picture, pictured, site
from worldkit import Painted, lin, smooth

PROFILE=((0,492),(1200,506),(2480,537),(3420,574),(4750,539),(6210,493),(7880,525),
         (9320,597),(10660,654),(11980,613),(13600,585),(15280,588),(15470,597),(15664,631),
         (15800,632),(17000,593),(18300,611),(19700,644),(20910,685),(21377,683))
BRIDGE=15710
LAKE=472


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
    bay=smooth(5600,6020,d)*(1-smooth(6600,7040,d))*smooth(8,54,v)*(1-smooth(224,350,v))
    z+=(LAKE-5-z)*bay
    axis=d-BRIDGE+.53*v+5*math.sin(v/39)
    gorge=(1-smooth(27+4*math.sin(v/29),52+4*math.sin(v/41),abs(axis)))*smooth(14900,15150,d)*(1-smooth(16000,16260,d))
    # A second ravine meets the Tajo under the approach bend. A rider on its
    # stone rim can look across open air at the bridge piers before turning onto them.
    lookout=smooth(15350,15445,d)*(1-smooth(15513,15557,d))*smooth(4.1,12,-v)
    cut=max(gorge,lookout)
    return z-cut*(77+7*math.cos(v/41))-.13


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
        return min(z,z+(548-z)*cut*rim)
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
            gorge=abs(d-BRIDGE+.53*lateral+5*math.sin(lateral/39))<70 and 14900<d<16260
            idx=1 if gorge or (15395<d<15550 and lateral<-4) else 2 if 9540<d<11480 and abs(lateral)>58 else 0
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
            for u,v in ((27,76),(76,160),(160,270)):
                pts=[pt(n,t) for n,t in ((i,u),(j,u),(j,v),(i,v))]
                w.quad(*[(x,y,LAKE) for x,y,_ in pts]);w.colours.extend([lin(0x4A9C9C)]*4);w.uvs.extend(((0,0),(1,0),(1,1),(0,1)))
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
    def keep(d,v,t):
        at,h,z=place(d,v)
        art.box(at(0,0,z-.55),(11.3,9.2,t+.55),h,ochre)
        for side in (-1,1):
            panel(at,front,0,side*4.64,z,11.3,t,0,3,2,2)
            panel(at,front,side*5.69,0,z,9.2,t,math.pi/2,3,2,2)
            for x in range(-5,6,2):art.box(at(x,side*4.3,z+t),(1.02,.78,1.08),h,ochre)
            for y in range(-3,4,2):art.box(at(side*5.27,y,z+t),(.81,1.04,1.08),h,ochre)
        art.box(at(-5.74,0,z+t*.58),(.16,1.05,2.35),h,iron)
    for centre in (10709,21028):
        for j in range(38):
            d=centre+(j%9-4)*10.1+3*(j//9)
            v=24+(j//9)*15+(j%2)*2
            if centre==10709:v+=31+(j//9)*6
            house(d,v,7.7+j%4,7.3+j%3,5.5+j%4,j%3)
        if centre!=10709:keep(centre+15,94,17)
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

    # A pale limestone escarpment behind Grazalema, with tilted beds and distinct peaks.
    for j in range(36):
        d=10510+j*12
        for band in range(3):
            at,h,z=place(d,135+band*31)
            high=28+11*math.sin(j*.82)+7*math.sin(j*1.57)+band*18
            p=(at(-8,-12,z-5),at(8,-11,z-4),at(12,13,z+high-2),at(-5,17,z+high+4))
            picture(crag,p,((j/3,0),((j+1)/3,0),((j+1)/3,high/11),(j/3,high/11)))
    for d in range(9950,11080,15):
        for side in (-1,1):
            if 10560<d<10810 and side==1:continue
            tree(d,side*(19+d%45),2 if d%3==0 else 3,9+d%7)
    # Low, jointed parapet along the outside of winding mountain bends.
    for a,b,side in ((70,320,-1),(3350,3520,-1),(6110,6380,1),(10480,10800,-1),(BRIDGE-55,BRIDGE+58,-1)):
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
    for j in range(ny):
        for i in range(nx):
            if not filled(i,j):continue
            for di,dj,ia,ja,ib,jb in ((0,-1,i,j,i+1,j),(0,1,i,j+1,i+1,j+1),(-1,0,i,j,i,j+1),(1,0,i+1,j,i+1,j+1)):
                if filled(i+di,j+dj):continue
                pts=(pt(ia,ja,-6.1),pt(ib,jb,-6.1),pt(ib,jb,6.1),pt(ia,ja,6.1))
                picture(ashlar,pts,((0,j/10),(1/nx*14,j/10),(1/nx*14,j/10+1.6),(0,j/10+1.6)))
    bpy.data.images.remove(image)
    art.box(at(0,0,-.85),(98.6,11.95,.84),h,ochre)
    # Visible ledges and the Guadalévin below the light sandstone piers.
    river=pictured(k,'ZaharaWater') if 'ZaharaWater' not in k.B else k.B['ZaharaWater']
    for n in range(-132,131,4):
        drift=2.8*math.sin(n/17)
        a=at(drift-2.1,n,-79.1);b=at(drift+2.1,n,-79.1)
        c=at(drift+2.4,n+4,-79.1);e=at(drift-1.8,n+4,-79.1)
        picture(river,(a,b,c,e),((0,0),(1,0),(1,1),(0,1)))
        river.colours[-4:]=[lin(0x599394)]*4
    for j in range(22):
        d=BRIDGE+58+(j%9)*9+(j//9)*4;v=15+j//9*15
        house(d,v,7.8,7.4,6.2+j%4,j%3)
    # Pinch the reservoir shore into coves, with small islands of hillside scrub at water level.
    for d in range(5980,6530,14):
        tree(d,289+d%59,3,7.5+d%7)
    for j in range(7):
        d=6210+25*j;v=128+9*math.sin(j*.92);at,h=site(k,d,v);zz=LAKE-height(d)
        for n in range(18):
            a=n*math.tau/18;b=(n+1)*math.tau/18
            art.face((at(29*math.cos(a),12*math.sin(a),zz-.1),at(29*math.cos(b),12*math.sin(b),zz-.1),at(0,0,zz+2.5)),(lin(0x829154),lin(0x819057),lin(0x8C955C)))
        panel(at,trees,0,0,zz+2.3,7.3,6.7,1.24,j%2,3,2)
    for d in range(3340,3510,13):
        tree(d,-13-d%19,0,4.8)
    for d in range(20700,21140,13):
        for side in (-1,1):
            if 20897<d<20980 and side>0:continue
            house(d,side*(9.3+d%3),10.4,6.5,6.2+d%4,d%3)
            if d%3:tree(d+4,side*5.6,4,2.2)
    at,h,z=place(20944,13.3)
    art.box(at(0,0,z),(7.6,7.3,14.6),h,pale)
    for x in (-2.8,2.8):
        for y in (-2.65,2.65):art.box(at(x,y,z+14.6),(1.54,1.41,5),h,ochre)
    art.box(at(0,0,z+19.6),(8.1,7.75,.71),h,pale)
    art.roof(at(0,0,z+20.3),8.02,7.63,3.5,h,tile)
    art.tube(at(0,0,z+23.7),.13,.1,1.32,iron,iron,8,iron)
    for j in range(4):
        last=None
        for x in range(-2200,23400,76):
            y=(1 if j%2 else -1)*(1000+550*(j//2))
            z=675+77*math.sin(x/590+j)+45*math.sin(x/248-j)+18*math.sin(x/87)+118*math.exp(-((x-10500)/1200)**2)
            pts=((x,y,466),(x,y,z));col=lin((0x918F83,0x8D9589,0xA7A69C,0xAFACA3)[j])
            if last:art.face((last[0],pts[0],pts[1],last[1]),(col,)*4)
            last=pts
    return {'efforts':0}


THEME={'lay':route,'land_builder':land,'road_builder':road,'terrain':{'sea':False},'road_half_width':3.43,
       'land':{'mid':0xB7A482},'sky':[0xFFEFCF,0xD4EAF6,0x8BD9F6,0x64C0E8,0x319BE5],
       'haze':0xC3D2D6,'light':[0xFFF3D8,2.39],'fill':[0xBED7E5,0xCCBDA2],
       'sun_radius':7,'sun_altitude':.98,'sun_azimuth':-.8}
