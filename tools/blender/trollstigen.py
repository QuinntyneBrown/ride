"""The Troll's Ladder from Isterdalen past Stigfossen to the summit platform."""
import math
import random
from bisect import bisect_left
from arenberg import beam
from iten_landmarks import site, pictured, picture
from worldkit import Painted,lin

PROFILE = [[0, 50.0], [400.0, 62.7883], [800.0, 82.4395], [1200.0, 111.2413], [1600.0, 142.3308], [2000.0, 155.1191], [3200.0, 241.5245], [4000.0, 312.8539], [4400.0, 325.6422], [5600.0, 412.0476], [6400.0, 483.3771], [6800.0, 496.1654], [8000.0, 582.5708], [8800.0, 653.9002], [9200.0, 666.6885], [10400.0, 753.0939], [11200.0, 824.4234], [12000.0, 850.0]]

def elevation(d):
    for (a,z),(b,y) in zip(PROFILE,PROFILE[1:]):
        if d<=b:return z+(y-z)*max(0,(d-a)/(b-a))
    return PROFILE[-1][1]

def heading(d):
    # Eleven reversals; long traverses between compact steering arcs.
    rack=max(0,min(1,(d-520)/420,(11380-d)/570))
    return .08*math.sin(d/230)+rack*1.41*math.tanh(9*math.sin((d-1320)*math.pi/920))

def route(course,theme,bc):
    stages=bc.stages(course['plan']);length=stages[-1]['to'];x=y=0;rows=[]
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;h=heading(d)
        rows.append(dict(d=d,x=x,y=y,z=elevation(d),h=h,k=heading(d+.5)-heading(d-.5),g=100*(elevation(d+.5)-elevation(d-.5))))
        x+=bc.STEP*math.cos(heading(d+bc.STEP/2));y+=bc.STEP*math.sin(heading(d+bc.STEP/2))
    return rows,stages,length,sum((s['to']-s['from'])*s['level'] for s in stages)/length,1

def road(r,st,length,col,bc):
    asphalt=bc.Builder('RaumaAsphalt','terrain');asphalt.colours=[];asphalt.uvs=[]
    for i,p in enumerate(r.s[:-1]):
        for a,b,za,zb in ((-2.9,0,.04,.09),(0,2.9,.09,.04)):
            verts=[r.at(i,a,za),r.at(i+1,a,za),r.at(i+1,b,zb),r.at(i,b,zb)]
            picture(asphalt,verts,[(a,p['d']*.19),(a,r.s[i+1]['d']*.19),(b,r.s[i+1]['d']*.19),(b,p['d']*.19)])
    asphalt.build(col)


BRIDGE = 5048


def land(r,col,theme,bc):
    turf=bc.Builder('RaumaSlope','terrain');turf.colours=[];turf.uvs=[]
    xs=[p['x'] for p in r.s];ys=[p['y'] for p in r.s]
    bx,by,bz=r.pos(BRIDGE);bh=heading(BRIDGE)
    tx,ty,tz=r.pos(11780)
    def height(x,y):
        j=max(1,min(len(xs)-1,bisect_left(xs,x)));a,b=r.s[j-1:j+1]
        base=a['z']+(b['z']-a['z'])*(x-a['x'])/max(.01,b['x']-a['x'])
        _,idx,dist=r.tree.find((x,y,0));p=r.s[idx]
        # Lift the valley walls above the forest and carve a steeper outside edge.
        cliff=max(0,abs(y+130)-727)
        fold=math.sin(x*.019+y*.006)*math.cos(y*.022)+.38*math.sin(y*.076+x*.021)
        raw=base+cliff*(.68+.14*fold)+min(26,dist*.31)*fold
        if 1150<p['d']<11000:
            raw+=min(25,dist*.83)*math.tanh((x-p['x'])*.31)
        z=p['z']-1.22+(raw-p['z'])*min(1,max(0,(dist-11)/27))
        u=(x-bx)*math.cos(bh)+(y-by)*math.sin(bh)
        v=(x-bx)*math.sin(bh)-(y-by)*math.cos(bh)
        if abs(u)<100 and -100<v<140:
            cut=max(0,min(1,(98-abs(u))/29,(140-v)/44,(v+100)/36))
            top=bz+max(0,v-18)*1.62-8
            throat=bz+min(0,v)*.92-14
            bed=throat+(top-throat)*min(1,max(0,(abs(u)-10)/21))
            z+=(min(bed,z)-z)*cut
        if abs(x-tx)<118 and 0<y-ty<127:
            # Keep a rock shelf under the weirs and drop away beyond the lip.
            drop=max(0,min(1,(y-ty-31+(x-tx)*.24)/23))
            z-=(2+drop*33)*min(1,max(0,(107-abs(x-tx))/34))*min(1,(y-ty)/11)
        return z
    last=None
    for x in range(int(min(xs))-310,int(max(xs))+380,9):
        row=[(x,y,height(x,y)) for y in range(int(min(ys))-390,int(max(ys))+396,9)]
        if last:
            for a,b,c,d in zip(last,last[1:],row[1:],row):
                verts=(a,d,c,b);picture(turf,verts,[(x*.11,y*.11) for x,y,_ in verts])
        last=row
    return turf.build(col),height


def scenery(k):
    art=Painted(k);wall=pictured(k,'RaumaGranite');sky=pictured(k,'RaumaPeaks')
    falls=pictured(k,'Stigfossen');visitors=pictured(k,'RaumaVisitors')
    granite,shadow,rust,metal,glass,snow,foam=map(lin,(0x73797a,0x323f48,0xbd6037,0x273138,0x6299ad,0xf2f6fe,0xb8d8de))
    bark,wood,oak,red,cream,ink,blue=map(lin,(0x513932,0x9d4d28,0xbc8041,0xcb2826,0xffedd1,0x111a21,0x132f74))
    greens=list(map(lin,(0x39542b,0x607735,0x849d43,0x7f8d34,0x435e40,0x406126)))
    rng=random.Random(2235)

    def solid(pts,c):
        art.face(pts,(c,)*len(pts))
    def stone(pts):
        w=math.dist(pts[0],pts[1])/6;h=math.dist(pts[1],pts[2])/6
        picture(wall,pts,((0,0),(w,0),(w,h),(0,h)))
    def local(where,dx,dy,dz=0,angle=0):
        cs,sn=math.cos(angle),math.sin(angle)
        return lambda x,y,z=0:where(dx+x*cs-y*sn,dy+x*sn+y*cs,dz+z)
    def rock(p,w,d,h,c=None):
        x,y,z=p
        a0=rng.random()*6.28
        rings=[]
        for v,r in ((-.44,1),(.59,.83),(.97,.43)):
            row=[]
            for i in range(5):
                a=a0+i*math.tau/5+rng.uniform(-.22,.22)
                row.append((x+w*(math.cos(a)*r+.18*v),y+d*math.sin(a)*r,z+(v+rng.uniform(-.14,.14))*h))
            rings.append(row)
        for a,b in zip(rings,rings[1:]):
            for i in range(5):
                pts=(a[i-1],a[i],b[i],b[i-1])
                if c:
                    low=tuple(f*.67 for f in c[:3])+(1,)
                    art.face(pts,(low,low,c,c))
                else: stone(pts)
        solid(rings[-1],c or granite)
    def birch(p,height):
        x,y,z=p
        beam(art,(x,y,z-.5),(x+.24,y,z+.71*height),.047*height,lin(0xbdbbaa))
        for i in range(5):
            a=i*2.37+height
            r=height*(.209-.016*i)
            u,v=x+math.cos(a)*r*1.03,y+math.sin(a)*r*.69
            rock((u,v,z+height*(.41+.095*i)),r,r,height*.31,rng.choice(greens))
    def place(d,v,z=0):
        return k.road.pos(d,v,z)

    # Narrow granite shoulders and a continuous plinth under the guard stones.
    # Leave a break for the vaulted crossing, the coach bay and the café.
    granite_caps=list(map(lin,(0x777975,0x9d9a8d,0x898c89,0x707777,0x8f8b80)))
    for d in range(-44,12088,4):
        if abs(d+2-BRIDGE)<14:continue
        h=heading(d+2)
        outside=1 if h>0 else -1
        for s in (-1,1):
            edge=3.69 if s==outside else 4.17
            def strip(a,z,b,t):
                stone([place(m,s*v,w) for m,v,w in ((d,a,z),(d+4,a,z),(d+4,b,t),(d,b,t))])
            strip(2.88,.022,edge,-.08)
            strip(edge,-.08,edge+.37,-12 if abs(d-BRIDGE)<50 else -4.5)
        if d<580 or d>11380 or 7270<d<7350:continue
        arc=abs(heading(d+10)-heading(d-10))>.12
        w=1.995 if arc else rng.uniform(.99,1.79)
        top=rng.uniform(.51,.69)
        v=outside*3.32
        # A slightly battered face, tapered cap and narrow gaps seen in silhouette.
        row=[place(d+2+x,v+y,z) for z,width,depth in ((-.14,1,.33),(top,.94,.23))
             for x,y in ((-w*width,-depth),(w*width,-depth),(w*width,depth),(-w*width,depth))]
        for j in range(4):
            a=(j+1)%4
            stone([row[j],row[a],row[a+4],row[j+4]])
        solid(row[4:],rng.choice(granite_caps))
        if not arc and w<1.32:
            art.box(place(d+.07,outside*3.32,-.089),(.73,.49,.82),h,granite_caps[d%5])
        if d%24==0:
            art.box(place(d+2,v,top-.05),(.14,.18,.14),h,cream)

    # Cut faces above the inside verge. Keep the road visible at reversals.
    for d in range(730,11354,16):
        s=-1 if heading(d)>0 else 1
        if abs(heading(d))<1.29 or abs(d-BRIDGE)<105 or abs(d-7312)<56:continue
        if (d//240)%3==2 and not 2400<d<2660:continue
        scale=1 if d>1240 else .48
        for i in range(2):
            r=rng.uniform(4.1,9.6)
            z=scale*rng.uniform(4,19)
            v=max(r,10)+7+rng.random()*2
            rock(place(d+8*i,s*v,-1.85),rng.uniform(6,10),r,z)
            if rng.random()<.72:
                rock(place(d+8*i,s*8.4,-.84),rng.uniform(2.2,4.3),2.15,rng.uniform(1,2.6),rng.choice(greens))
    for turn in range(1320,11100,920):
        sign=1 if heading(turn-40)>0 else -1
        at,h=site(k,turn-31,sign*4.1)
        for x in (-.62,.62):
            art.box(at(0,x,-2),(.07,.07,3.28),h,metal)
        art.box(at(0,0,1.21),(.086,2.11,.65),h,ink)
        for j in (-.65,0,.65):
            for dt in (-1,1):
                solid([at(-.05,j+sign*v,1.535+dt*w)
                       for v,w in ((-.289,0),(-.05,.295),(.213,.295),(-.03,0))],lin(0xffca15))
    # The upper traverse seen across the face on the approach to the second wall.
    at,h=site(k,2450)
    for row in range(2):
        for n in range(32):
            u=40+n*4
            def ledge(t,v,z):
                return at(t,32+row*14+v+6*math.sin(t*.042),16+row*17+z+(.093*t if not row else -.08*t))
            stone([ledge(x,v,z) for x,v,z in ((u,1,-13),(u+4,1,-13),(u+4,0,0),(u,0,0))])
            solid([ledge(x,v,0) for x,v in ((u,0),(u+4,0),(u+4,6),(u,6))],shadow)
            art.box(ledge(u+2,0,-.18),(3,.58,.88),h,granite)

    # Isterdalen, a clearing in the birches with interlocking turf roofs.
    def cabin(at,h,w,eaves):
        ridge=eaves+.34*w
        art.box(at(0,3,-1.8),(w,6,eaves+1.8),h,wood)
        art.box(at(0,-.77,-1.39),(w+1,1.6,1.65),h,oak)
        for j in range(3,int(eaves*4)):
            art.box(at(0,-.016,j*.25),(w,.055,.038),h,bark)
        for side in (-1,1):
            x=side*(w*.5+.51)
            solid([at(0,0,ridge),at(x,0,eaves),at(0,0,eaves)],wood)
            solid([at(0,y,z) if not u else at(x,y,z)
                   for u,y,z in ((0,-1.75,ridge),(1,-1.75,eaves),(1,6.48,eaves),(0,6.48,ridge))],greens[1 if side<0 else 2])
            for j in range(11):
                t=(j+.5)/11
                rock(at(x*t,-1.58,ridge*(1-t)+eaves*t),.31,.27,.19,rng.choice(greens))
            beam(art,at(x,-1.78,eaves-.1),at(0,-1.78,ridge-.1),.22,bark)
            beam(art,at(x,-1.83,eaves-.19),at(0,-1.83,ridge-.19),.074,cream)
            art.box(at(side*(w/2-.08),-1.3,.22),(.22,.2,eaves),h,bark)
            cx=w*.296*side
            art.box(at(cx,-.05,1),(w*.259,.08,1.51),h,cream)
            art.box(at(cx,-.105,1.096),(w*.23,.06,1.32),h,glass)
            for j in (-1,1):
                art.box(at(cx+w*.04*j,-.145,1.05),(.055,.05,1.4),h,cream)
                art.box(at(cx,-.145,1.76+.22*j),(w*.235,.05,.055),h,cream)
            for j in range(6):
                art.box(at(side*(.86+(w/2-.86)*j/5),-1.41,.21),(.078,.1,.96),h,bark)
            art.box(at(side*(.43+w/4),-1.41,1.15),(w/2-.69,.14,.09),h,oak)
        art.box(at(0,-.073,.24),(1.2,.1,2.32),h,cream)
        art.box(at(0,-.15,.28),(1,.06,2.19),h,bark)
        art.box(at(0,-.2,1.26),(.75,.05,1.06),h,glass)
        art.box(at(0,-1.85,-.84),(1.8,.62,.99),h,granite)

    at,h=site(k,163)
    art.box(at(0,13.5,-2.9),(33,20,2.48),h,lin(0x8b877a))
    for i in range(9):
        rock(at(-17-rng.random()*3,5+i*2,-2.4),4,2.6,rng.uniform(2,3.8),rng.choice(greens))
    for i in range(8):
        birch(at(-16+i*4,22+rng.uniform(-2,4),-1.8),rng.uniform(8,13))
    for u,v,w,e in ((-7.5,12.1,6.6,3.58),(0,12.6,8.4,4.6),(7.5,12.1,6.6,3.58)):
        cabin(local(at,u,v),h,w,e)
    art.box(at(3,13.8,4.21),(2.6,2.8,2.9),h,wood)
    for x in (1.8,3,4.2):
        for y in (12.52,15.09):
            art.box(at(x,y,7.08),(.13,.13,1.26),h,cream)
    art.roof(at(3,13.8,8.23),3.3,3.5,1.3,h+math.pi/2,greens[1])
    for x in (-7.5,7.5):
        art.box(at(x,11.9,3.76),(3.1,.14,.38),h,oak)
        for j in range(10):
            for side in (-1,1):
                beam(art,at(x-1.64+j*.326,5,.47),at(x-1.64+(j+side)*.326,5,.9),.034,cream)
        for z in (.13,.33,.5,.93):
            art.box(at(x,5,z),(3.56,.096,.122),h,oak)
    for f in (1.43,3.02,4.61):
        art.box(at(-10.86,12.1+f,1.01),(.072,1.21,1.37),h,cream)
        art.box(at(-10.92,12.1+f,1.08),(.066,1.05,1.22),h,glass)
        art.box(at(-10.97,12.1+f,1.07),(.04,.065,1.25),h,bark)
        art.box(at(-10.97,12.1+f,1.68),(.04,1.12,.073),h,bark)
    for n in range(4):
        hut,yaw=site(k,189+13*n,9+n%2*3)
        cabin(hut,yaw,5.8,2.92)
    for x in (-9,-5,5,9):
        for v in (-.74,0,.74):
            z=.36 if v else .66
            art.box(at(x,6.83+v,z),(2.18,.32 if v else .8,.094),h,oak)
            for s in (-.82,.82):
                art.box(at(x+s,6.83+v,-.16),(.11,.18,z+.18),h,bark)
    for u,v in ((-10,6),(2.6,7.12),(12,5.8)):
        art.tube(at(u,v,-.22),.075,.048,7.95,cream,snow,6)
        for i,j in enumerate((0,6,7,9,10)):
            a=(0,6,7,9,10,22)[i+1]
            for p,q in ((0,6),(6,7),(7,9),(9,10),(10,16)):
                c=blue if 7 in (j,p) else cream if 6 in (j,p) or 9 in (j,p) else red
                solid([at(u+.047*x,v+x*.128+.11*math.sin(x*.43),7.48-y*.127-.01*x) for x,y in ((j,p),(a,p),(a,q),(j,q))],c)

    # A folkloric troll crossing sign on a stickered post, across from the shop.
    at,h=site(k,152,-4.14)
    rock(at(0,0,-1),1,1,1.63)
    art.tube(at(0,0,.3),.081,.075,2.12,metal,granite,8)
    for j in range(19):
        art.box(at(-.067,rng.uniform(-.06,.06),.71+j*.064),(.062,.111,.063),h,rng.choice([red,cream,ink,snow]))
    for u,r,c in ((0,1.1,red),(-.02,.857,snow)):
        solid([at(u,x*r,2.52+z*r) for x,z in ((-.895,-.52),(.895,-.52),(0,1.03))],c)
    for path in (((.13,.32),(.26,.003),(.35,-.29),(.09,-.17),(-.12,-.34),(-.29,-.34),(-.09,-.1),(-.24,.15),(-.42,.18),(-.16,.23),(-.1,.38)),((.1,.15),(.38,-.03),(.49,.09),(.43,-.095),(.12,-.07))):
        solid([at(-.041,x,2.52+z) for x,z in path],ink)

    for d in range(-23,2100,9):
        for s in (-1,1):
            if s==1 and 123<=d<250:continue
            if 141<d<166:continue
            for n in range(2 if d<850 else 1):
                v=s*rng.uniform(9.7+19*n,22+30*n)
                if d>810 and (abs(heading(d))<.86 or (s*heading(d)<0 and abs(v)<14)):continue
                x,y,z=place(d,v)
                birch((x,y,min(z-1.44,k.height_at(x,y)-.84)),rng.uniform(5,11))
    for d in range(1,928,7):
        for s in (-1,1):
            if (s==1 and 146<d<248) or 146<d<162:continue
            rock(place(d,s*7.7,-1.05),rng.uniform(3.1,5.1),3,rng.uniform(1.6,2.7),rng.choice(greens))

    # Split the upper flow at a buttress, meet on a shelf, then drop into
    # the throat. UVs run bottom to top so the material can animate downstream.
    at,h=site(k,BRIDGE)
    def cascade(top,foot,mirror=False):
        x,y,z,w=top
        u,v,t,b=foot
        l,r=(1,0) if mirror else (0,1)
        picture(falls,[at(u-b,-v,t),at(u+b,-v,t),at(x+w,-y,z),at(x-w,-y,z)],
                ((l,0),(r,0),(r,1),(l,1)))
    tiers=[(3,93,139,9),(-3,68,72,17),(4,47,49,14),(-1,31,18,16),(1,12,-6,9),(0,-10,-9,10),(-4,-29,-34,12),(-7,-56,-63,14)]
    for n,(a,b) in enumerate(zip(tiers,tiers[1:])):
        x,y,z,w=a;u,v,t,f=b
        cascade(a,b,n%2==0)
        if n<4:
            cascade((x+w*.36,y-1,z,w*.64),(u+f*.31,v-.62,t,f*.68),n%2==1)
        for s in (-1,1):
            if n==4:continue
            for j in range(4):
                def bank(pt,i):
                    x,y,z,w=pt
                    return at(s*(w*.42+i*11)+x,-y-6-3*math.sin(i*3.71),z+min(11,i*3))
                stone([bank(b,j),bank(b,j+1),bank(a,j+1),bank(a,j)])
        if n<3:
            stone([at(u-f,-v-2,t),at(u+f,-v-2,t),at(x+w,-y-2,z),at(x-w,-y-2,z)])
    for side in (-1,1):
        for n in range(36):
            v=rng.uniform(18,101)
            u=side*rng.uniform(16,63)
            w=rng.uniform(6,14)
            z=(v-18)*1.35+rng.uniform(-28,13)
            rock(at(u,-v,z),w,w,rng.uniform(13,48))

        rock(at(16*side,0,-17),7,10,13)
    rock(at(3,-45,23),4,9,21)
    cascade((0,9,-6,8),(-2,-21,-24,8.8))
    # Packhorse steps beside the torrent and their chain.
    for j in range(56):
        p=at(13.5+2*math.sin(j*.14),-5-j*.37,-1+j*.245)
        art.box(p,(1.7,.58,.82),h,rng.choice(granite_caps))
        if j%5==0:
            top=at(12.73+2*math.sin(j*.14),-5-j*.37,.71+j*.245)
            beam(art,p,top,.061,metal)
            if j:beam(art,last,top,.038,metal)
            last=top

    def crossing(u,v,z):
        return place(BRIDGE+u,v,z)
    def arch(a,v,trim=0):
        return crossing((8.7+trim)*math.cos(a),v,-7.35+(6.04+trim)*math.sin(a))
    for j in range(29):
        a=j*math.pi/29;b=(j+1)*math.pi/29
        stone([arch(a,-3.37),arch(b,-3.37),arch(b,3.37),arch(a,3.37)])
        for s in (-1,1):
            v=s*3.37
            stone([arch(a,v),arch(b,v),crossing(8.7*math.cos(b),v,-.1),crossing(8.7*math.cos(a),v,-.1)])
            solid([arch(a,v*1.006),arch(b,v*1.006),arch(b,v*1.006,.82),arch(a,v*1.006,.82)],rng.choice(granite_caps))
    for s in (-1,1):
        v=s*3.22
        for end in (-1,1):
            rock(crossing(end*13,v,-11),4.3,2.18,9.27)
            stone([crossing(end*x,s*3.37,z) for x,z in ((8.7,-15),(15,-13),(15,-.06),(8.7,-.06))])
            art.box(crossing(end*10.36,v,-.52),(.92,.71,1.96),h,granite)
            art.box(crossing(end*10.36,v,1.44),(1.03,.87,.14),h,lin(0xb6b7aa))
            for n in range(3):
                art.box(crossing(end*(11.47+n*1.34),v*1.13,-.37),
                        (1.1,.51,.98+(n%2)*.11),h,granite_caps[1+n])
        for j in range(15):
            x=-15+2*j
            beam(art,crossing(x,v,-.22),crossing(x+2,v,-.22),.65,shadow)
            beam(art,crossing(x,v,.12),crossing(x+2,v,.12),.33,lin(0xbbb9b3))
        for j in range(16):
            x=(j-7.5)*1.31
            art.box(crossing(x,v,.22),(.083,.083,1.02),h,ink)
            if not j:continue
            for z in (.46,.7,.94,1.19):
                beam(art,crossing(x-1.31,v,z),crossing(x,v,z),.063,metal)

    # Blue-nosed coach and a granite viewing bench on the widened shelf.
    def guests(at,tile):
        picture(visitors,[at(0,y,z) for y,z in ((1.45,0),(-1.45,0),(-1.45,1.83),(1.45,1.83))],
                ((tile/3,0),((tile+1)/3,0),((tile+1)/3,1),(tile/3,1)))
    for d in range(7272,7352,4):
        for s in (1,-1):
            def kerb(x,y):
                return place(x,s*(2.89+min(1,(x-7272)/17,(7352-x)/17)*y),.003)
            solid([kerb(x,y) for x,y in ((d,0),(d+4,0),(d+4,6.4),(d,6.4))],lin(0x686c72))
            stone([kerb(d,6.4),kerb(d+4,6.4),place(d+4,s*9.31,-8),place(d,s*9.31,-8)])
            if d>=7288 and d<7336:
                art.box(place(d+2,s*8.98,-.24),(3.95,.38,.96),heading(d),granite)
    at,h=site(k,7301,5.61)
    slope=(elevation(7307)-elevation(7295))/12
    def bus(u,v,z):
        return at(u,v,z+slope*u)
    def coach(x,y,z,l,w,t,c):
        for i,sgn in enumerate((-1,1)):
            solid([bus(x+u*l*.5,y+sgn*w*.5,z+v*t) for u,v in ((-1,0),(1,0),(1,1),(-1,1))],c)
            solid([bus(x+sgn*l*.5,y+u*w*.5,z+v*t) for u,v in ((-1,0),(1,0),(1,1),(-1,1))],c)
        solid([bus(x+u*l*.5,y+v*w*.5,z+t) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],c)
    paint=lin(0x2375ba)
    coach(0,0,.28,12,2.45,1.41,snow)
    coach(-5.54,0,.28,1,2.48,3.13,paint)
    coach(0,0,1.61,11.98,2.46,1.66,ink)
    coach(0,0,3.23,12.1,2.5,.22,paint)
    coach(.19,0,3.44,11.46,2.39,.12,snow)
    coach(1.96,0,3.55,3.28,1.36,.16,granite)
    coach(-6.08,0,1.27,.1,2.36,1.88,lin(0x23384b))
    coach(-6.15,0,2.82,.08,1.56,.24,ink)
    for j in range(9):
        coach(-6.2,.125*(j-4),2.88,.04,.07,.109,lin(0xffba36))
    for s in (-1,1):
        for i in range(8):
            coach(i*1.45-5.05,1.238*s,1.82,1.383,.022,1.31,lin(0x304b5f if i%3 else 0x3a5c70))
        coach(-6.11,1.06*s,.64,.08,.35,.23,cream)
        beam(art,bus(-5.53,s*1.22,3.25),bus(-6.36,s*1.58,3.17),.085,ink)
        coach(-6.35,1.58*s,2.53,.18,.24,.68,metal)
        for i in (-3.97,3.27,4.61):
            for radius,v,c in ((.52,1.25,ink),(.296,1.27,granite),(.17,1.29,metal)):
                solid([bus(i+radius*math.cos(j*math.pi/8),v*s,.536+radius*math.sin(j*math.pi/8)) for j in range(16)],c)
        for i in (-2.7,-.85,1,2.6):
            coach(i,1.234*s,.42,.028,.03,1.14,granite)
    for d in (7296,7317):
        at,h=site(k,d,-6.33)
        art.box(at(0,0,-.13),(2.87,.64,.53),h,shadow)
        art.box(at(0,0,.4),(3,.8,.124),h,oak)
        guests(local(at,2.66,0,.21,.65),d%3)

    # Folded faces rise above a saddle. The caps lean towards the valley.
    def summit(x,y,z,w,depth,rise,lean):
        last=None
        for lift,width in ((-.24,1.13),(.18,.93),(.41,.62),(.69,.43),(.91,.27),(1,.103)):
            row=[]
            for j in range(21):
                a=j*math.tau/21
                r=width*(.94+.16*(j%2)+rng.uniform(-.09,.09))
                row.append((x+w*r*math.cos(a)+lean*lift,y+depth*(r*math.sin(a)-.21*lift),
                            z+rise*.84*(lift+rng.uniform(-.061,.061))))
            if last:
                for j in range(21):
                    pts=[last[j-1],last[j],row[j],row[j-1]]
                    stone(pts)
            last=row
        solid(row,shadow)
    for args in ((2468,650,622,171,145,303,46),(2661,694,611,191,178,428,68),(2848,618,619,179,164,337,47)):
        summit(*args)
    for i in range(47):
        d=8810+i*61
        s=1 if i%3==0 else -1
        if abs(heading(d))<.77:continue
        v=s*rng.uniform(12,41)
        for j in range(5):
            x,y,_=place(d+j*4,v+rng.uniform(-3.5,3.5))
            rock((x,y,k.height_at(x,y)-.4),rng.uniform(3,6),rng.uniform(2.4,5),rng.uniform(1.1,2.9),snow)
    for d in (9458,9474,9515):
        rock(place(d,-8.5,-1.56),3.45,5.6,2.83,snow)
    for d in (9428,9466,9491,9526,11243,11450):
        s=1 if heading(d)>0 else -1
        p=place(d,s*4.79,-1.3)
        rock(p,1.6,1.4,2.07)
        for j in range(4):
            w=.69-j*.096
            rock(place(d+.1*math.sin(j),s*4.79,.68+.25*j),w,w*.81,.35,rng.choice(granite_caps))

    # The pools of the Istra. Break the water at each angled concrete weir.
    at,h=site(k,11810)
    pale=lin(0xc5c6c1)
    for j in range(4):
        z=.26-.42*j
        def edge(i,n,dz=0):
            return at(22-8*n+2.2*(i%2),5.8+6.15*i+1.66*math.sin(n+2*i),z+dz)
        for i in range(5):
            p,q=edge(i,j+1),edge(i+1,j+1)
            art.face((edge(i,j),edge(i+1,j),q,p),(lin(0x42747c),lin(0x55929a),lin(0x73abb4),lin(0x639eaa)))
            solid([p,q,edge(i+1,j+1,-1),edge(i,j+1,-1)],foam)
            beam(art,p,q,.15,snow)
            beam(art,edge(i,j+1,-.55),edge(i+1,j+1,-.55),.34,foam)
        for i in (0,5):
            beam(art,edge(i,j),edge(i,j+1),.56,granite)
    # A glazed wall ends in canted ribs, two overlapping folds.
    art.box(at(34,22,-39),(24,37,39),h,shadow)
    art.box(at(34,22,0),(24,37,.29),h,pale)
    for u,v,depth,width,rise in ((24.29,23,16,28,9.8),(29,13.3,13,16,6.9)):
        hall=local(at,u,v,.32)
        def ridge(y):
            return rise-(width*.5-y)*(rise-1.1)/width if rise>7 else 6.9-y*.034
        for j in range(12):
            a=width*(j/12-.5);b=a+width/12
            def panel(y,z):
                return hall(-z*.23,y,z)
            art.face([panel(a,ridge(a)),panel(b,ridge(b)),panel(b,0),panel(a,0)],
                     (glass,lin(0x86afbf),shadow,metal))
            beam(art,panel(a,0),panel(a,ridge(a)),.123,ink)
        for y in (-width/2,width/2):
            z=ridge(y)
            solid([panel(y,0),hall(depth,y),hall(depth,y,z*.64),panel(y,z)],metal)
            beam(art,panel(y,0),panel(y,z),.63,pale)
        beam(art,panel(-width/2,ridge(-width/2)),panel(width/2,ridge(width/2)),.65,pale)
        solid([panel(-width/2,ridge(-width/2)),panel(width/2,ridge(width/2)),hall(depth,width/2,ridge(width/2)*.64),hall(depth,-width/2,ridge(-width/2)*.64)],granite)

    # Two flights share a concrete spine. Solid weathering-steel parapets
    # give way to a glass edge at the lower cantilever over the gorge.
    def walk(start,end,width,steps=1,rail=True):
        u,v,z=start
        x,y,t=end
        angle=math.atan2(y-v,x-u)
        length=math.hypot(y-v,x-u)
        path=local(at,u,v,z,angle)
        for j in range(steps):
            art.box(path(length*(j+.5)/steps,0,(t-z)*(j+1)/steps-.49),
                    (length/steps+.01,width,.49),h+angle,pale)
        for side in (-1,1):
            edge=width*.5*side
            a=path(0,edge,1.15);b=path(length,edge,t-z+1.15)
            if side<0 and rail:
                for j in range(7):
                    d=j/6
                    beam(art,path(length*d,edge,(t-z)*d-.19),path(length*d,edge,(t-z)*d+1.16),.067,metal)
                for up in (.31,.62,.91):beam(art,path(0,edge,up),path(length,edge,t-z+up),.032,metal)
            else:
                solid([path(0,edge,-.47),path(length,edge,t-z-.47),b,a],rust)
            beam(art,a,b,.081,lin(0xb6afa5))
    walk((-14,6,.42),(22,6,.42),2.2)
    walk((-14,3.5,.42),(-14,22,.42),3.32)
    walk((-14,22,.42),(-8,27,-1.03),3.32,10,False)
    walk((-8,27,-1.03),(-8,32,-1.03),3.32)
    walk((-8,32,-1.03),(-16,36,-2.81),3.72,11,False)
    walk((-16,36,-2.81),(-15,45,-2.81),6.8,1,False)
    walk((-7,33,-1.03),(7,36,-1.03),3.1)
    for x,y,z in ((-14,22,.42),(-8,27,-1.03),(-8,32,-1.03),(-16,36,-2.81)):
        art.box(at(x,y,z-2),(3.42,3.43,2),h,granite)
        rock(at(x,y,z-25),6,6,23.6)
        for u in (-1.34,1.34):
            beam(art,at(x+u,y,z-15),at(x+u,y,z-.38),.42,shadow)
            beam(art,at(x+u,y,z-4),at(x+u,y+3,z-1.33),.31,rust)
    # Short, offset panes return into the folded end of the plate.
    for j in range(6):
        u=-18.38+j*1.13
        art.box(at(u+.55,45,-2.84),(1.08,.091,1.23),h-.17,glass)
        art.box(at(u,45,-2.84),(.074,.29,1.31),h,rust)
        beam(art,at(u,45.09,-1.6),at(u+1.14,44.91,-1.6),.065,metal)
    for j in range(3):
        rock(at(-14,5+j*6,-12),4.8,6,10.67)
    for u in (-18,-8,4,17,30):
        rock(at(u,36,-30),8.26,9.14,25)
    for i,(x,y,z) in enumerate(((-14,18,.43),(-15,42,-2.8),(2,35,-1.02))):
        guests(local(at,x,y,z,-1.11),i)

    for j in range(96):
        a=(j-22)*math.tau/96;b=(j-21)*math.tau/96;u=j%48/48;v=u+1/48
        if j>=48:u,v=1-u,1-v
        def rim(t,z):
            return 1850+7900*math.cos(t),7900*math.sin(t),z+450
        picture(sky,(rim(a,-4000),rim(b,-4000),rim(b,21800),rim(a,21800)),((u,0),(v,0),(v,2.60),(u,2.60)))
    return {'efforts':0}

THEME={'lay':route,'road_builder':road,'land_builder':land,'road_half_width':2.9,'terrain':{'sea':False},'land':{'mid':0x65745c},'sky':[0xbcc8ce,0xa8bac3,0x8c9da7,0x7d929f,0x637987],'haze':0xb6c1c5,'light':[0xe8ece6,1.24],'fill':[0xcdd9df,0x869289],'sun_altitude':.66,'sun_azimuth':-.79}
