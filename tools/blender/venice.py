"""Ocean Front Walk and the separate Marvin Braude cycle path."""
import math
from arenberg import beam
from iten_landmarks import pictured,picture,site
from worldkit import Painted,lin

PROFILE=[[0, 4], [1350, 5], [2720, 4], [3820, 6], [5110, 4], [6200, 5], [6950, 4]]
def elev(d):
    for (a,z),(b,y) in zip(PROFILE,PROFILE[1:]):
        if d<=b:return z+(y-z)*max(0,(d-a)/(b-a))
    return PROFILE[-1][1]
def heading(d):
    return .07*math.sin(d/260)+.16*math.sin(d/91)*math.exp(-((d-2680)/510)**2)
def route(course,theme,bc):
    st=bc.stages(course['plan']);length=st[-1]['to'];rows=[];x=y=0
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;h=heading(d);rows.append(dict(d=d,x=x,y=y,z=elev(d),h=h,k=heading(d+.5)-heading(d-.5),g=100*(elev(d+.5)-elev(d-.5))))
        x+=bc.STEP*math.cos(heading(d+bc.STEP/2));y+=bc.STEP*math.sin(heading(d+bc.STEP/2))
    return rows,st,length,sum(s['level']*(s['to']-s['from']) for s in st)/length,1

def road(r,st,length,col,bc):
    m=bc.Builder('BraudeConcrete','terrain');m.colours=[];m.uvs=[]
    for i in range(len(r.s)-1):
        for lo,hi in ((-2.8,2.8),(-20.6,-5.2)):
            pts=[r.at(n,v,.05) for n,v in ((i,lo),(i+1,lo),(i+1,hi),(i,hi))]
            picture(m,pts,[(x/6,y/6) for x,y,z in pts])
    m.build(col)

def land(r,col,theme,bc):
    m=bc.Builder('VeniceSand','terrain');m.colours=[];m.uvs=[];last=None
    for i,station in enumerate(r.s):
        d=station['d']
        if i%3 and not 2640<=d<=2716:continue
        row=[]
        for v in (-200,-30,-18,-4,3,6.25,7,22,36.5,37,41,50,62,65,75,106):
            x,y,z=r.at(i,v);z-=.09+max(0,v-14)*.039
            # Sink the sand beneath the skate deck, which has real cavities.
            if 2652<=d<=2704 and 6.25<v<37:
                z-=3.6
            row.append((x,y,z))
        if last:
            for a,b,c,e in zip(last,last[1:],row[1:],row):
                pts=(a,e,c,b);picture(m,pts,[(x/6,y/6) for x,y,z in pts])
        last=row
    return m.build(col),lambda x,y:elev(r.s[r.tree.find((x,y,0))[1]]['d'])-.15

def scenery(k):
    art=Painted(k);shops=pictured(k,'WalkShops');palms=pictured(k,'FanPalms')
    walls=pictured(k,'VeniceMurals');players=pictured(k,'BeachPerformers');coast=pictured(k,'SantaMonicaBay')
    ocean=pictured(k,'BeachSurf')
    white,iron,wood,teal,skin,concrete,ochre,gymblue=map(lin,(0xEBDCBE,0x555858,0x846247,0x5897AD,0xAC7659,0xA3A19B,0xB89A71,0x202B35))
    def panel(m,pts,lo,hi):picture(m,pts,((lo,0),(hi,0),(hi,1),(lo,1)))
    shade=pictured(k,'VeniceShade')
    def quad(pts,tint):
        art.face(pts,(tint,)*len(pts))
        if max(p[2] for p in pts)-min(p[2] for p in pts)>.1:
            # The exporter welds coincident vertices, which would discard the
            # reverse face of a thin awning, arch or sign. Give it a 3 mm skin.
            art.face([(x,y,z-.003) for x,y,z in reversed(pts)],(tint,)*len(pts))
    def shadow(points):
        picture(shade,points,((0,0),(1,0),(1,1),(0,1)))
    def stripe(d,lo,hi,wide,tint):
        quad([k.road.pos(d+x,y,.086) for x,y in ((-wide,lo),(wide,lo),(wide,hi),(-wide,hi))],tint)
    def palm(d,v,high,idx):
        at,h=site(k,d,v);w=high*.305
        z=-.19-max(0,v-14)*.039
        # Atlas cells have different feet and crown centres. Keep the two
        # planes joined along each trunk, including the leaning middle palm.
        foot,neck,split=((.57,.65,.64),(.29,.43,.45),(.25,.30,.39))[idx]
        for angle in (.16,1.21):
            dx,dy=math.sin(angle)*w,math.cos(angle)*w
            # Only spread to the full cell above the narrow trunk.
            for lo,hi in ((0,split),(split,1)):
                corners=[]
                for t,s in ((lo,-1),(lo,1),(hi,1),(hi,-1)):
                    mid=foot+(neck-foot)*min(1,t/split)
                    u=mid+s*.13 if lo==0 else .5+s*.5
                    corners.append((at((mid-u)*dx,(mid-u)*dy,z+(high-z)*t),((idx+u)/3,t)))
                picture(palms,*zip(*corners))
        # Project the stems along the road samples to avoid floating above bends.
        if -20<v<16:
            end=v-.76*high
            previous=None
            for lane in (v,*[l for l in (2.8,-2.8,-5.2,-20) if end<l<v],end):
                q=(v-lane)/.76
                def pt(x,y):return k.road.pos(x,y,.105-max(0,y-14)*.039)
                x=d+q*.41;w=.18-.087*q/high
                pair=(pt(x-w,lane),pt(x+w,lane))
                if previous:shadow((*previous,*reversed(pair)))
                previous=pair
            # Fronds arc away from the crown, with broken tips and a dry skirt.
            for leaf in range(15):
                a=leaf*2.4+.131*d
                dx,dy=math.cos(a),math.sin(a)
                length=1.38+.56*math.sin(leaf*1.33)+.34*dx
                def blade(r,t):
                    return pt(x+length*r*dx-t*dy,end+length*r*dy+t*dx)
                shadow((blade(.07,-.04),blade(.08,.02),blade(.8,.22),blade(.64,-.13)))
                for tip in (-.11,.055,.2):
                    shadow((blade(.65,tip-.055),blade(.67,tip+.07),
                            blade(.99+tip,tip+.115),blade(.81,tip)))
    blue,cream,red,ink,gold,turf,sea,plum=map(lin,(0x0965AD,0xFFFBED,0xEF3F32,0x243449,0xFFCA1E,0x78A343,0x2397A3,0x8A4798))
    def lawn(start,finish,lo,hi):
        prev=None
        for d in range(start,finish+1,4):
            r=min(1,(d-start)/14,(finish-d)/14)
            edge=lo+(hi-lo)*r*(.86+.09*math.sin(d*.043))
            p=[k.road.pos(d,y,.039) for y in (lo,(lo+edge)/2,edge)]
            if prev:
                for i in (0,1):
                    art.face((prev[i],prev[i+1],p[i+1],p[i]),(lin(0x98B451),turf,turf,lin(0x98B451)))
            prev=p
    for a,b in ((-40,870),(975,1603),(1725,2813),(3168,3740),(3910,5050),(5370,6222),(6260,6784)):
        lawn(a,b,-2.83,-5.32)
    for a,b,v in ((0,150,10),(206,530,15),(985,1625,13),(2100,2632,17),(2632,2720,6.7),
                  (2720,2920,14),(3250,3782,11),(4200,4512,9),(5320,5632,12),(6030,6482,9)):
        lawn(a,b,2.82,v)
    # Each crossing threads together the promenade, cycle path and shore.
    for d in (92,162,480,838,1216,1340,1380,1800,2150,2582,2662,2787,3136,3560,3780,3830,4020,4500,4970,5130,5360,5650,6020,6290,6634,6795,6822):
        for i in range(7):
            stripe(d,-2.7+i*.8,-2.33+i*.8,1.56,cream)
        stripe(d,-5.3,-2.8,1.55,white)
        for s in (-1,1):
            a,h=site(k,d-7.7*s,-1.32*s)
            def paint(pts):
                quad([a(s*x,s*y,.087) for x,y in pts],cream)
            paint([(-1.37,-.105),(.24,-.105),(.24,.105),(-1.37,.105)])
            paint([(.19,-.47),(1.21,0),(.19,.47)])
            a,h=site(k,d-2*s,-3.53*s)
            beam(art,a(0,0,-.12),a(0,0,2.35),.06,iron)
            for x,size,c in ((0,.48,ink),(-s*.01,.435,gold)):
                quad([a(x,y,2.24+z) for y,z in ((0,-size),(size,0),(0,size),(-size,0))],c)
    for j,d in enumerate(range(-40,7000,10)):
        at,h=site(k,d)
        pts=[k.road.pos(d+x,v,.073) for x,v in ((-1.6,-.071),(1.6,-.071),(1.6,.071),(-1.6,.071))]
        art.face(pts,(lin(0xF9AE17),)*4)
        for lo,hi in ((-20,-5.2),(-2.8,2.8)):
            pts=[k.road.pos(d+x,v,.068) for x,v in ((-.025,lo),(.025,lo),(.025,hi),(-.025,hi))]
            art.face(pts,(lin(0x8F8B83),)*4)
        if j%3==0 and not any(abs(d-t)<32 for t in (151,1334,2658,3832,5129,6787,6850)):
            for side in (-1,1):
                if side>0 and (d%4==0 or 5600<d<5860 or 6620<d<6920):continue
                off=-4.55 if side<0 else k.rng.uniform(6.1,14)
                palm(d,off,k.rng.uniform(14,22),(j//3+side)%3)
        if j%2==0 and d<4610 and not 1290<d<1390:
            idx=k.rng.randrange(4);at,h=site(k,d,-20);width=19.95;high=(8.2,6.3,5.6,7.5)[idx]
            art.box(at(0,-4.2,-.2),(width,8.3,high-.4),h,(teal,ochre,white,wood)[idx])
            panel(shops,[at(x,0,z) for x,z in ((-width/2,0),(width/2,0),(width/2,high),(-width/2,high))],(idx+1)*.25,idx*.25)
            # Shade the storefronts with projecting cloth awnings.
            for q in (-5,5):
                c=(teal,red,blue,cream,sea)[(idx+q//5)%5]
                quad([at(q+x,y,z) for x,y,z in ((-4.5,0,3.65),(4.5,0,3.65),(4.5,1.68,3.01),(-4.5,1.68,3.01))],c)
                art.box(at(q,1.64,2.79),(9,.105,.23),h,c)
            shadow([at(x,y,.094) for x,y in ((-9.8,.06),(9.8,.06),(9.8,2.5),(-9.8,2.5))])
            # Wrap the corners of the arcades so the rider sees the shops on approach.
            panel(shops,[at(-width/2-.03,v,z) for v,z in ((-8,0),(0,0),(0,high-.55),(-8,high-.55))],idx*.25,(idx+1)*.25)
            for n in range(3):
                dv=-13+n*.9+(j%4)*.6;cx=j%3+n*2;idx2=(j+n)%4
                panel(players,[at(cx+x,dv+20,z) for x,z in ((-1.04,0),(1.04,0),(1.04,1.94),(-1.04,1.94))],idx2/4,(idx2+1)/4)
            if j%6==0:
                art.box(at(2,1.8,-.15),(2.7,.9,1.05),h,wood)
                for q in range(5):art.box(at(.9+q*.5,1.8,.92),(.33,.66,.18),h,(teal,white,ochre)[q%3])
        if j%7==0 and d<5550:
            at,h=site(k,d,-8-(j%4));idx=j%4;w=2.15
            panel(players,[at(0,v,z) for v,z in ((w/2,0),(-w/2,0),(-w/2,2.05),(w/2,2.05))],idx*.25,(idx+1)*.25)
    at,h=site(k,175,16)
    art.box(at(0,0,-.41),(34,15,.48),h,gymblue)
    for j in range(-17,18,2):
        for v in (-7.5,7.5):
            beam(art,at(j,v,0),at(j,v,1.45),.115,blue)
            if j<16:
                beam(art,at(j,v,1.46),at(j+2,v,1.46),.12,blue)
                for z in (.16,.65,1.09):beam(art,at(j,v,z),at(j+2,v,z),.05,blue)
    for j in range(-13,15,6):
        for v in (-2,2):beam(art,at(j,v,.1),at(j,v,3),.12,iron)
        beam(art,at(j,-2,3),at(j,2,3),.10,iron)
        art.box(at(j+1.5,0,.35),(2.4,.65,.39),h,iron)
        beam(art,at(j+1,-1.4,1.3),at(j+1,1.4,1.3),.08,iron)
        for v in (-.96,.96):art.tube(at(j+1,v,.95),.4,.4,.25,iron,iron,10)
    for j,(x,v) in enumerate(((-9,-2),(-5,2),(1,-2),(8,2),(12,0))):
        # Lifters and spotters, with a barbell above the bench.
        at,h=site(k,175+x,16+v)
        col=lin((0x44658C,0x923D37,0x347566)[j%3])
        art.tube(at(0,0,.88),.2,.31,.58,col,col,8)
        art.tube(at(0,0,1.45),.14,.13,.25,skin,skin,8,cap=skin)
        for side in (-1,1):
            beam(art,at(0,side*.14,.9),at(.16,side*.23,.42),.13,col)
            beam(art,at(.16,side*.23,.42),at(0,side*.24,.05),.1,skin)
            beam(art,at(0,side*.24,1.4),at(.25,side*.39,1.12),.09,skin)
            beam(art,at(.25,side*.39,1.12),at(.38,side*.41,1.43),.075,skin)
        beam(art,at(.38,-.65,1.43),at(.38,.65,1.43),.052,iron)

    def circle(at,x,y,z,r,depth,c,steps=20):
        def edge(side,i):
            a=i*math.tau/steps
            return at(x+side,y+r*math.cos(a),z+r*math.sin(a))
        for i in range(steps):
            quad((edge(0,i),edge(depth,i),edge(depth,i+1),edge(0,i+1)),c)
            for side in (0,depth):
                quad((at(x+side,y,z),edge(side,i),edge(side,i+1)),c)

    # A thirty-foot arm and weight above the seating at Muscle Beach.
    at,h=site(k,168,24)
    for s in (-1,1):
        art.box(at(0,3.38*s,-.4),(1.25,1.2,6.25),h,concrete)
        beam(art,at(0,3.38*s,5.26),at(0,0,7.54),.83,white)
        circle(at,-1,3.38*s,5.2,1.15,2,concrete)
        for j in range(5):
            art.box(at(3+j*.78,3.2*s,-.65),(.8,6,1.05+j*.34),h,white)
    beam(art,at(0,-3.7,4.46),at(0,3.7,4.46),.69,concrete)
    circle(at,-.81,0,7.61,1.67,1.62,concrete)
    at,h=site(k,188,15.5)
    art.box(at(0,0,-.6),(8.2,13.5,6.1),h,concrete)
    for s in (-1,1):
        art.box(at(-2,3.29*s,2.81),(6.43,5.1,2.86),h,lin(0xB6D1D8))
        art.box(at(-4,3.29*s,.07),(3.4,4.57,3.65),h,ink)
        for r,x,c in ((2.22,0,concrete),(1.74,-.44,white),(1.23,-.88,concrete),(.59,-1.27,white)):
            circle(at,-5.65+x,s*6.18,4.48,r,.58,c)
    art.box(at(-.1,-6.76,2.69),(8.32,.13,.39),h,blue)
    for u in range(-17,18,2):
        at,h=site(k,175+u,8.48)
        if u%4==1:art.box(at(0,0,.17),(1.68,.08,.79),h,blue)
    at,h=site(k,158,16)
    art.box(at(.2,0,-.25),(3.05,15.03,.34),h,ink)
    for s in (-1,1):
        art.box(at(-.9,s*4.49,.1),(.13,6.04,1.1),h,blue)
        for v in (-7.5,-1.44):
            beam(art,at(-.9,s*v,.1),at(-.9,s*v,1.57),.13,blue)
        beam(art,at(-.9,s*1.44,1.57),at(-.9,s*7.5,1.57),.16,blue)
    for d,v in ((154,29),(165,34),(191,26),(199,10),(204,-4.3)):
        palm(d,v,15+d%6,d%3)
    signage=pictured(k,'BeachSigns')
    for station,lane,index,wide,top in ((181,15.4,0,8.8,5.95),(2658,6.9,1,4,2.66),(3828,6.2,2,3.8,2.65),(5146,22,3,3.4,2.62)):
        at,h=site(k,station,lane)
        for v in (-wide*.44,wide*.44):
            beam(art,at(0,v,-.6),at(0,v,top),.115,blue if index==0 else iron)
        panel(signage,[at(-.099,v,z) for v,z in ((wide/2,top-wide*.25),(-wide/2,top-wide*.25),(-wide/2,top),(wide/2,top))],index/4,(index+1)/4)

    def arch(at,x,v,z,r,tint):
        for i in range(10):
            a,b=math.pi*i/10,math.pi*(i+1)/10
            def tip(q,rad):return at(x+rad*math.cos(q),v,z+rad*math.sin(q))
            quad((tip(a,r),tip(a,r+.25),tip(b,r+.25),tip(b,r)),tint)
            quad((tip(a,r+.25),at(x+(r+.25)*math.cos(a),v,z+r+.3),
                  at(x+(r+.25)*math.cos(b),v,z+r+.3),tip(b,r+.25)),tint)

    def windows(at,x,v,z,w,tint):
        quad([at(x+u,v,z+j) for u,j in ((-w,0),(w,0),(w,1.76),(-w,1.76))],tint)
    # Side street at Windward. The promenade opens between colonnades.
    at,h=site(k,1337,-18)
    art.box(at(0,-23,-.34),(28,48,.37),h,iron)
    for s in (-1,1):
        for q in (0,1):
            def front(x,y,z):
                return at(s*25+x,y,z) if not q else at(s*(12.4-y),-22.6+x,z)
            angle=h+q*math.pi/2
            c=lin(0x46A6CB) if s>0 else lin(0xEBB87C)
            art.box(front(0,-5.3,-.31),(25.1,9.48,11.87),angle,c)
            art.box(front(0,.21,11.21),(25.5,2.2,.44),angle,white)
            art.box(front(0,1.16,5.17),(25.1,3.5,.47),angle,white)
            shadow([front(u,v,.096) for u,v in ((-12,0),(12,0),(12,3.65),(-12,3.65))])
            for i in range(7):
                x=-12.45+4.15*i
                art.tube(front(x,2.55,-.16),.4,.29,3.22,concrete,white,9)
                art.box(front(x,2.55,2.89),(.98,.98,.3),angle,cream)
                art.tube(front(x,2.55,2.58),.31,.59,.33,white,cream,9)
                art.tube(front(x,2.55,.03),.5,.43,.47,white,cream,9)
                if i==6:continue
                x+=2.075
                arch(front,x,2.64,3.16,1.84,cream)
                art.box(front(x,-.49,.03),(3.7,.26,3.82),angle,ink)
                beam(art,front(x,1.61,5.27),front(x,1.61,4.16),.043,iron)
                art.tube(front(x,1.61,3.79),.16,.21,.41,gold,cream,8,cap=cream)
                if not q:
                    u=(i%4)/4
                    picture(shops,[front(x+ds,.03,t) for ds,t in ((-1.94,.06),(1.94,.06),(1.94,4.23),(-1.94,4.23))],
                            ((u+.248,0),(u+.002,0),(u+.002,.59),(u+.248,.59)))
                for z in (6.02,8.95):
                    windows(front,x,-.51,z,.85,ink)
                    art.box(front(x,-.36,z-.17),(2.05,.52,.18),angle,white)
                    for dx in (-.8,0,.8):
                        beam(art,front(x+dx,-.41,z),front(x+dx,-.41,z+1.76),.088,cream)
            if not q:
                # Surf and deck racks facing Ocean Front Walk.
                for j in range(9):
                    x=-5.6+j*.53;z=1.64+(j%3)*.26
                    col=(gold,red,blue,cream,sea)[j%5]
                    art.tube(front(x,3,.15),.12,.23,z-.51,col,col,8)
                    art.tube(front(x,3,z-.36),.23,.026,.58,col,white,8)
                panel(walls,[front(x,-.525,z) for x,z in ((-12.44,5.60),(12.41,5.60),(12.41,11.2),(-12.44,11.2))],0,1)
    # Letters sit between two catenaries, clear of the bike path.
    glyphs=(((0,1),(.5,0),(1,1)),((1,1),(0,1),(0,0),(1,0),None,(0,.5),(.78,.5)),
            ((0,0),(0,1),(1,0),(1,1)),((.5,0),(.5,1)),
            ((1,1),(.22,1),(0,.76),(0,.24),(.22,0),(1,0)))
    def wire(x,z):return at(-x,2.74,6.98+.010*x*x+z)
    for dz in (0,1.41):
        for i in range(-14,14):beam(art,wire(i,dz),wire(i+1,dz),.036,ink)
    for i,g in enumerate((*glyphs,glyphs[1])):
        x=(i-2.5)*3.42
        for a,b in zip(g,g[1:]):
            if a and b:
                def pt(p):return wire(x+1.45*(p[0]-.5),p[1]*1.41)
                beam(art,pt(a),pt(b),.31,cream)
    def canopy(d,v,c):
        at,h=site(k,d,v)
        for x in (-1.55,1.55):
            for y in (-1.39,1.39):
                beam(art,at(x,y,-.1),at(x,y,2.21),.067,white)
        for i in range(4):
            def corner(j):return at((1 if j%4 in (1,2) else -1)*1.73,(1 if j%4>1 else -1)*1.55,2.26)
            quad((corner(i),corner(i+1),at(0,0,3.2)),c)
        art.box(at(0,0,.03),(2.85,.85,.84),h,c)
        panel(walls,[at(x,.5,z) for x,z in ((-1.28,.22),(1.28,.22),(1.28,1.51),(-1.28,1.51))],(d%3)/3,(d%3+1)/3)
        shadow([at(x,y,.091) for x,y in ((-1,-2),(2,-2),(2,.87),(-1,.87))])
    for i,d in enumerate(range(52,4520,83)):
        if 1260<d<1390 or 2610<d<2720:continue
        canopy(d,-7.5,(red,cream,teal,cream,gold)[i%5])
        if i%3==2:canopy(d+4,-7.5,cream)
    for d,c in ((1313,sea),(1320,cream),(1349,red),(1354,gold),(1359,cream)):
        canopy(d,-9,c)
    for d in range(19,6600,61):
        if any(abs(d-d0)<36 for d0 in (140,1334,2640,3810,4680,5110,6770)):continue
        at,h=site(k,d,-5.75)
        art.tube(at(0,0,.02),.19,.066,5.7,ink,iron,7)
        for s in (-1,1):
            beam(art,at(0,0,5.49),at(s*.87,0,4.85),.072,ink)
            art.tube(at(s*.87,0,4.52),.32,.1,.4,ink,iron,8)
            art.tube(at(s*.87,0,4.4),.14,.22,.14,cream,cream,7)


    for j in range(32):
        at,h=site(k,1314+j*1.51,-14.51+(j%4)*1.63)
        i=(j+j//5)%4
        panel(players,[at(x,x*.42,z) for x,z in ((-.98,.063),(.98,.063),(.98,1.92),(-.98,1.92))],i*.25,(i+1)*.25)
    for j in range(24):
        at,h=site(k,1352+j*.65,-13.8)
        c=red if j%2 else cream
        quad([at(x,y,z) for x,y,z in ((-.34,-1.52,3.87),(.34,-1.52,3.87),(.34,.65,3.04),(-.34,.65,3.04))],c)
        art.box(at(0,.59,2.71),(.65,.07,.35),h,c)
        if j%6==0:beam(art,at(0,.61,.01),at(0,.61,3.04),.064,iron)
    # The common deck is tessellated around each opening. Transition height is
    # piecewise linear in radius and shared with the moving skaters in ocean-front-walk.
    for i,(d,v,sx,sy,amp) in enumerate(((2665,15,11.5,7.3,.14),(2692,22,11.1,8.1,-.13),(2665,30,12,5.1,.27))):
        n=64
        lo,hi=((6.2,23.5),(6.2,37),(23.5,37))[i]
        def at(u,y,z):return k.road.pos(d+u,v+y,z)
        def point(j,r,z):
            a=j*math.tau/n
            x=math.cos(a);y=math.sin(a)
            if r is None:
                # Rectangle around the depression, with exact shared corners.
                m=max(abs(x),abs(y))
                return at(13.5*x/m,(lo+hi)*.5-v+(hi-lo)*.5*y/m,z)
            return at(sx*r*x,sy*r*y*(1+amp*math.sin(3*a)),z)
        levels=[(.018,-1.58),(.34,-1.52),(.56,-1.3),(.72,-.93),(.83,-.5),(.92,.01),(.97,.33),(1,.55),(1.018,.57),(1.03,.55),(None,.55)]
        colors=[0x999493,0xBABAB8,0xACACB0,0xAAA8A2,0xC4C4BB,0xC7C6C6,0xDCDCD5,0x416D80,0x5F726F,0xE2DBCD,0xD4CEBF]
        rings=[[point(j,r,z) for j in range(n)] for r,z in levels]
        for j in range(n):
            q=(j+1)%n
            quad((at(0,0,-1.58),rings[0][j],rings[0][q]),iron)
            for ix,(a,b) in enumerate(zip(rings,rings[1:])):
                c,e=map(lin,colors[ix:ix+2])
                art.face((a[j],b[j],b[q],a[q]),(c,e,e,c))
            beam(art,rings[-4][j],rings[-4][q],.079,cream)
        for j in range(0,n,2):
            a,b=rings[-1][j],rings[-1][(j+2)%n]
            quad((a,b,(b[0],b[1],b[2]-4),(a[0],a[1],a[2]-4)),concrete)
    for j in range(19):
        a,h=site(k,2651+j*2.88,6.4 if j%3==1 else 33.3)
        i=(j+1)%4
        panel(players,[a(x*.68,x,z) for x,z in ((.93,.54),(-.93,.54),(-.93,2.49),(.93,2.49))],i/4,(i+1)/4)
    for d in range(2652,2706,2):
        a,h=site(k,d,6.15)
        if not 2664<=d<2670:
            beam(art,a(0,0,.54),a(0,0,1.54),.056,iron)
            for z in (.8,1.48):beam(art,a(0,0,z),a(2,0,z),.066,iron)
        if d%6==0:
            a,h=site(k,d,35)
            i=d//6%4
            panel(players,[a(x,0,z) for x,z in ((-1,.55),(1,.55),(1,2.41),(-1,2.41))],i/4,(i+1)/4)
    at,h=site(k,2715,19)
    art.box(at(0,0,-.54),(18,24,1.09),h,concrete)
    for j in range(6):
        art.box(at(j*.56-2,0,.54),(.58,8,.18*(j+1)),h,white)
    for v in (-4,0,4):beam(art,at(-2.4,v,1.42),at(1.3,v,2.51),.081,iron)
    for d in (2657,2679,2697):
        palm(d,39,14+d%6,d%3)
    # Venice Beach blue courts, with a wave in each key.
    at,h=site(k,2630,29)
    art.box(at(0,0,-1.42),(30,17,1.56),h,blue)
    for x in (-14,0,14):
        beam(art,at(x,-7.5,.176),at(x,7.5,.176),.071,cream)
    for s in (-1,1):
        beam(art,at(-14,s*7.5,.176),at(14,s*7.5,.176),.071,cream)
        for j in range(3):
            art.box(at(0,s*(8.6+j*.49),-1),(27,.55,1.43+j*.36),h,white)
        for j in range(12):
            a,b=j*.4-2.4,j*.4-2
            def mark(y,z):return at(s*(13.98-z),y,.195)
            quad((mark(a,0),mark(b,0),mark(b,4.5+math.sin(b*3)),mark(a,4.5+math.sin(a*3))),teal)
        beam(art,at(s*14.31,0,0),at(s*14.31,0,4),.16,iron)
        art.box(at(s*13.3,0,3.03),(.13,1.94,1.23),h,cream)
        beam(art,at(s*14.31,0,3.42),at(s*13.3,0,3.42),.15,iron)
        for i in range(24):
            def line(j,x,z,r):return at(x+r*math.cos(j*math.pi/12),r*math.sin(j*math.pi/12),z)
            beam(art,line(i,s*13,3.21,.28),line(i+1,s*13,3.21,.28),.055,red)
            if s==1:beam(art,line(i,0,.204,1.84),line(i+1,0,.204,1.84),.068,cream)

    # Remnants of the Pavilion. Turn a mural around the ends and the cones.
    for i,(d,v,w,z,yaw) in enumerate(((3832,14,13,3.64,-.74),(3844,15,8,1.46,.12),
            (3857,11,16,3.1,-.62),(3868,19,12,3.51,.24),(3849,22,5,1.11,.51))):
        at,h=site(k,d,v)
        art.box(at(0,0,-.56),(w,.5,z+.56),h+yaw,concrete)
        def pt(x,y,t):return at(x*math.cos(yaw)-y*math.sin(yaw),y*math.cos(yaw)+x*math.sin(yaw),t)
        for s in (-1,1):
            panel(walls,[pt(x,s*.275,t) for x,t in ((-w/2,-.4),(w/2,-.4),(w/2,z),(-w/2,z))],(i%3)/3,(i%3+1)/3)
            panel(walls,[pt(s*(w/2+.01),x,t) for x,t in ((-.28,-.4),(.28,-.4),(.28,z),(-.28,z))],.3,.39)
    for j,(d,v,z) in enumerate(((3825,11,4.3),(3838,8,5.45),(3849,16,4.7),(3862,9,3.27))):
        a,h=site(k,d,v)
        for i in range(20):
            def face(q,r,t):return a(r*math.cos(q*math.pi/10),r*math.sin(q*math.pi/10),t)
            panel(walls,[face(i,1.9,-.46),face(i+1,1.9,-.46),face(i+1,.18,z),face(i,.18,z)],(j%3+i/20)/3,(j%3+(i+1)/20)/3)
            quad((face(i,.18,z),face(i+1,.18,z),a(0,0,z)),ink)
        if j<2:
            for u in (-.36,.36):beam(art,a(u,-2.6,0),a(u,-.7,3.18),.068,white)
            for q in range(9):beam(art,a(-.38,-2.6+q*.2,q*.335),a(.38,-2.6+q*.2,q*.335),.059,iron)
            for q,c in enumerate((red,gold,blue,sea,ink)):
                art.tube(a(.54+q*.21,-2.22,-.11),.07,.07,.28,c,c,7,cap=white)
    for d,v in ((150,6.32),(141,15),(169,-5),(1327,12),(1331,7),(1342,-5.8),(2651,11),(2644,18),
                 (2662,-6),(3818,10),(3829,22),(3839,6),(3850,-6),(4696,7),(5109,17),(5119,9),(5150,11),(6789,-6.4),(6821,-18)):
        palm(d,v,14+d%5,d%3)
    for d in (3830,3840,3858,3871):palm(d,23,14+d%6,d%3)
    at,h=site(k,3841,5.6)
    art.box(at(-.28,-1.05,.04),(.52,.75,.73),h,ink)
    circle(at,-.57,-1.05,.43,.24,.031,iron)
    art.box(at(-.68,.39,.045),(.56,1.15,.11),h,wood)
    for d in (3825,3835,3838,3846,3851):
        at,h=site(k,d,5.5+d%2)
        i=d%3+1
        panel(players,[at(0,x,z) for x,z in ((.92,.02),(-.92,.02),(-.92,1.89),(.92,1.89))],i/4,(i+1)/4)


    def hut(d,v,pride):
        at,h=site(k,d,v)
        paint=[lin(c) for c in (0x7839B2,0x146BC9,0x16A553,0xFFC619,0xFC781D,0xD93936)] if pride else [lin(0x65B1D5)]*6
        for s in (-1,1):
            art.box(at(-.1,s*1.71,-1.26),(6.1,.34,.63),h,paint[0])
            for x in (-2.27,2.27):
                beam(art,at(x,s*1.71,-1.2),at(x,s*1.71,2.26),.26,paint[0])
                beam(art,at(x,s*1.71,-.63),at(-x,s*1.71,2.24),.144,paint[1])
            beam(art,at(2.9,s*.86,2.31),at(12.55,s*.86,-.92),.24,paint[1])
            beam(art,at(2.9,s*.86,3.47),at(12.55,s*.86,.22),.135,paint[2])
            for i in range(7):
                x=2.93+1.58*i;z=2.31-i*.529
                beam(art,at(x,s*.86,z),at(x,s*.86,z+1.14),.107,paint[1])
            for i in range(8):
                x=-3.2+i*.91
                beam(art,at(x,s*2.53,2.43),at(x,s*2.53,3.55),.099,paint[2])
            for z in (2.9,3.54):
                beam(art,at(-3.22,s*2.53,z),at(3.22,s*2.53,z),.115,paint[2])
        for i in range(31):
            art.box(at(3.1+i*.31,0,2.3-i*.104),(.29,1.79,.163),h,paint[min(5,5-i//6)])
        art.box(at(0,0,2.16),(6.61,5.3,.35),h,paint[1])
        for q in range(4):art.box(at(-.55,.1,2.51+q*.35),(4.26,3.68,.35),h,paint[2+q//2])
        art.box(at(-.55,.1,3.91),(4.43,3.93,1.17),h,lin(0x20455B))
        for s in (-1,1):
            for q in range(5):art.box(at(-2.76+q*1.11,.1+s*1.98,3.91),(.14,.14,1.24),h,paint[4])
        art.box(at(-.55,.1,5.08),(5.54,4.74,.31),h,paint[5])
        beam(art,at(-2,1.1,5.38),at(-2,1.1,7.85),.058,white)
        for i in range(7):
            quad([at(-2+x,1.11+.26*x,7.82-z*.128) for x,z in ((0,i),(1.53,i),(1.53,i+1),(0,i+1))],red if i%2==0 else cream)
        art.box(at(-1.65,1.18,7.31),(.71,.202,.53),h,blue)
        for i in range(2):
            a=at(-2.81,i-.7,-.76)
            art.tube(a,.23,.26,2.53,(red,white)[i],(red,white)[i],8,cap=white)

    # Windbreaks, loungers and striped shade on the open beach.
    for i,d in enumerate((142,150,219,1192,1335,1357,2575,2646,3774,3828,3854,4670,4696,4722,5101,5118,5140,5159,5450,5555,6029,6634,6718,6787,6807)):
        v=26+(i*7)%24
        at,h=site(k,d,v)
        z=-.09-(v-14)*.039
        for s in (-1,1):
            art.box(at(s,0,z+.19),(.67,1.83,.15),h,teal)
            for side in (-1,1):
                beam(art,at(s+side*.25,-.67,z-.22),at(s+side*.25,-.67,z+.28),.062,iron)
            quad([at(s+x,y,z+t) for x,y,t in ((-.34,-.82,.82),(.34,-.82,.82),(.34,-.3,.25),(-.34,-.3,.25))],teal)
        beam(art,at(0,0,z-.4),at(0,0,z+2.45),.061,white)
        for j in range(12):
            def rim(q):return at(1.75*math.cos(q*math.pi/6),1.75*math.sin(q*math.pi/6),z+1.78)
            quad((rim(j),rim(j+1),at(0,0,z+2.43)),cream if j%2 else (blue,gold,red)[i%3])
    for d,v in ((520,39),(1460,42),(2950,38),(4210,42),(4702,18),(5134,21),(6002,37)):
        hut(d,v,d==4702)

    # A separate six-sided lookout above the garages on the beach.
    at,h=site(k,3240,26)
    art.box(at(0,0,-1.51),(27,13,5.1),h,white)
    for i in (-8,0,8):art.box(at(i,-6.55,-.71),(6.6,.14,3.19),h,iron)
    art.tube(at(0,0,3.51),2.34,2.32,4.5,concrete,white,6)
    art.tube(at(0,0,7.9),6,6,.61,concrete,cream,6,cap=cream)
    art.tube(at(0,0,8.51),4.17,4.45,3.3,ink,teal,6)
    art.tube(at(0,0,11.8),5.31,.14,1.12,ink,iron,6)
    for i in range(18):
        def point(j,r,z):return at(r*math.cos(j*math.pi/9),r*math.sin(j*math.pi/9),z)
        beam(art,point(i,5.2,8.15),point(i,5.2,9.36),.066,iron)
        beam(art,point(i,5.2,9.36),point(i+1,5.2,9.36),.066,iron)
        beam(art,point(i,4,8.51),point(i,4.22,11.8),.16,white)

    # Low apartments step down from the two setback Ocean Park towers.
    for d in (5414,5508):
        at,h=site(k,d,-79)
        art.box(at(0,0,-1),(58,18,48),h,cream)
        art.box(at(8,0,47),(14,11,2.1),h,white)
        for j in range(14):
            z=1+j*3.27
            art.box(at(0,9.21,z),(56,.54,2.43),h,ink)
            art.box(at(-29.1,0,z),(.49,16,2.43),h,ink)
            art.box(at(0,9.74,z-.4),(58,1.8,.4),h,cream)
        for i in range(-5,6):
            art.box(at(i*5.48,9.96,.5),(.56,1.22,46.5),h,cream)
    # The brick walk-ups give way to pale terraces and red tile along Ocean Park.
    for d in range(4625,6930,32):
        if 6810<d<6890 or 6235<d<6365 or 6120<d<6160:continue
        v=-26-d%11
        at,h=site(k,d,v)
        floors=2+int(d%3==0)+int(d<5030)
        c=lin(0xA4553F) if d<5030 else (cream,white,lin(0xB0D7DB),lin(0xEFE9E4))[d%7%4]
        art.box(at(0,-6,-.31),(27,12,floors*3.15+.54),h,c)
        art.roof(at(0,-6,floors*3.15+.23),27,12,1.31,h,lin(0xAA5336) if d<6400 else white)
        for j in range(floors):
            z=j*3.15
            for i in range(-3,4):
                x=i*3.64
                art.box(at(x,.25,z+.78),(2.79,.52,1.95),h,ink if i%3 else teal)
                art.box(at(x,.52,z+.55),(2.97,.7,.25),h,cream)
                art.box(at(x,.6,z+.77),(.096,.18,1.96),h,cream)
            for side_y in (-2,-6,-10):
                art.box(at(-13.63,side_y,z+.85),(.42,2.5,1.73),h,ink)
                art.box(at(-13.7,side_y,z+.66),(.54,2.75,.2),h,cream)
            if d<5030:
                art.box(at(0,.81,z+.4),(4.1,1.64,.14),h,red)
                beam(art,at(-2,1.29,z+.5),at(2,1.29,z+3.65),.28,red)
            elif j:
                art.box(at(0,.98,z+.41),(27,2,.19),h,cream)
                art.box(at(0,1.92,z+1.44),(27,.2,.093),h,cream)
                for i in range(-6,7):art.box(at(i*2.18,1.92,z+.6),(.095,.095,.9),h,cream)
        if d>5030:
            # Paired chimney cowls, canopies and patio walls.
            for x in (-8,8):
                art.box(at(x,.94,.03),(1.08,2.3,floors*3.15+1.48),h,cream)
                for i in (-.28,.28):
                    art.tube(at(x+i,.94,floors*3.15+1.51),.225,.19,.48,ink,iron,6,cap=ink)
            art.box(at(0,3.16,-.2),(26,.3,1.4),h,white)
            art.box(at(0,3.12,1.2),(26,.65,.32),h,lin(0x557139))
            for x in (-11,-4,5):
                palm(d+x,v+4,6+(x%3),x%3)
    # Casa del Mar's arched base and glazed terrace connect two brick wings.
    at,h=site(k,6274,-26)
    clay=lin(0xAC573B)
    art.box(at(0,-10,-.3),(54,20,9.5),h,white)
    for x,w,y,z in ((-18,17,0,20),(0,19,-6,18),(18,17,0,20)):
        art.box(at(x,y-7,9.2),(w,14,z-9.2),h,clay if x else cream)
        art.roof(at(x,y-7,z),w,14,1.36,h,clay)
        for s in (-1,1):art.box(at(x+s*(w/2-.48),y+.13,9.2),(.94,.45,z-9.2),h,white)
        for j in range(3):
            for i in (-6,-4,-1,1,4,6):
                art.box(at(x+i,y+.16,9.94+j*3.19),(1.29,.51,2.24),h,ink)
        for i in range(-2,3):
            u=x+i*3.22
            art.box(at(u,.17,.08),(2.62,.44,3.87),h,ink)
            arch(at,u,.55,2.61,1.33,white)
            art.box(at(u,.17,5.06),(2.76,.46,3.25),h,teal)
            art.box(at(u,.48,5.06),(.16,.24,3.25),h,cream)
    for z in (4.67,8.73):art.box(at(0,.29,z),(54,1,.44),h,white)
    for x in (-22,-17,-12,13,17,24):palm(6274+x,-22,12+x%6,x%3)
    at,h=site(k,6334,-25)
    for j in range(-2,3):
        x=j*10
        art.box(at(x,-10,0),(10,20,14),h,lin(0xBCC8D0))
        art.roof(at(x,-10,14),20,10,3.7,h+math.pi/2,iron)
        for z in (1,4.4,7.8,11.2):
            art.box(at(x,.08,z),(8,.51,2.25),h,ink)
            for q in (-4,0,4):art.box(at(x+q,1.38,z-.46),(.25,.25,3.4),h,cream)
            for q in (z-.48,z+.55):art.box(at(x,1.41,q),(10,.33,.18),h,cream)
    for d in (5480,5920):
        at,h=site(k,d,22)
        art.box(at(0,0,-1.11),(16,5,4.5),h,white)
        art.box(at(0,-2.6,.64),(10,.15,1.96),h,ink)
        art.box(at(0,-3.2,2.63),(13,1.86,.23),h,red)
        art.box(at(0,0,3.4),(18,8,.26),h,wood)
        for x in (-6,-2,2,6):
            art.tube(at(x,-7,.04),.055,.053,2.31,iron,iron,7)
            art.tube(at(x,-7,2.22),1.8,.09,.73,red,white,10)
            art.tube(at(x,-7,.11),.33,.55,.76,teal,cream,9,cap=cream)
    for d in (5670,5704,5740,6220,6255,6290):
        at,h=site(k,d,21)
        for y in (-5,5):beam(art,at(0,y,-.75),at(0,y,2.62),.13,gold)
        for i in range(21):beam(art,at(0,-5+i*.5,1.3),at(0,-5+i*.5,2.41),.019,ink)
        for z in (1.31,1.57,1.84,2.12,2.4):beam(art,at(0,-5,z),at(0,5,z),.023,ink)
        beam(art,at(0,-5,2.41),at(0,5,2.41),.13,cream)
        for i in range(4):
            x=(i-1.5)*3.6
            panel(players,[at(x+u,u*.74+(-1)**i*2,z-.39) for u,z in ((-1,0),(1,0),(1,1.92),(-1,1.92))],i/4,(i+1)/4)
    at,h=site(k,6140,-21)
    for v in (1.6,-1.6):
        for i in range(15):
            art.tube(at(i*3.6-25,v,-.12),.24,.19,3.25,concrete,cream,9)
        art.box(at(0,v,3.1),(53,.23,.21),h,lin(0x247055))
    for x in range(-26,27):art.box(at(x,0,3.31),(.16,4.55,.17),h,lin(0x235540))
    for i in range(10):
        at,h=site(k,6691+i*2.64,14)
        for s in (-1,1):
            beam(art,at(0,s*2,-.39),at(0,s*2,4.7),.102,iron)
            beam(art,at(0,s*2,4.7),at(0,0,5.23),.102,iron)
        beam(art,at(0,0,5.23),at(0,0,2.06),.03,iron)
        for j in range(10):
            def ring(q):return at(0,.17*math.cos(q*math.tau/10),1.89+.17*math.sin(q*math.tau/10))
            beam(art,ring(j),ring(j+1),.041,iron)


    # The beach trail passes below a timber deck, well clear of the rider.
    at,h=site(k,6850)
    art.box(at(0,94,5.54),(29,239,1.02),h,wood)
    # Close the underside of the elevated deck and leave a clear bike tunnel.
    quad([at(x,y,5.53) for x,y in ((-14.5,-25.5),(-14.5,213.5),(14.5,213.5),(14.5,-25.5))],ink)
    for x in range(-14,15,2):
        art.box(at(x,15,5.06),(.27,80,.47),h,wood)
    art.box(at(0,3.59,-.41),(29,.52,5.65),h,wood)
    for v in range(4,22):
        art.box(at(-14.3,v,-.57),(.5,.94,5.96),h,wood if v%3 else ochre)
    for x in (-14.23,14.23):
        beam(art,at(x,-3.6,-.35),at(x,-3.6,5.42),.55,wood)
        art.box(at(x,0,4.01),(.84,7.5,1.2),h,lin(0xE9B756))
        for side in (-1,1):
            for j in range(6):
                y=side*(j*.55+.15)
                quad([at(x-.54,y+t*side,z) for t,z in ((0,4.08),(.26,4.08),(.71,5.13),(.45,5.13))],ink)
    for v in range(-24,213,6):
        for x in (-13,0,13):
            if abs(v)>4:
                beam(art,at(x,v,-5.8),at(x,v,5.81),.57,wood)
                if 12<=v<211:
                    beam(art,at(x,v,-1.29),at(x,v+6,5.46),.32,iron)
            if x:
                beam(art,at(x,v,6.55),at(x,v,7.76),.14,blue)
                for z in (6.83,7.69):beam(art,at(x,v,z),at(x,v+6,z),.13,blue)
        art.box(at(0,v,5.15),(29,.55,.47),h,ink)
        if v%18==0:
            beam(art,at(-13,v,6.52),at(-13,v,10.45),.15,ink)
            beam(art,at(-13,v,10.45),at(-13,v+1,10.69),.12,ink)
            art.tube(at(-13,v+1,10.1),.41,.13,.57,iron,ink,8)
    # West Coaster. Separate rails, ties and two descending turns.
    track=[]
    def turn(cy,ang,top,bottom):
        for j in range(61):
            a=ang+j*math.pi/20
            track.append((9.8*math.cos(a),cy+9.8*math.sin(a),top+(bottom-top)*j/60))
    turn(43,math.pi,19.9,10.4)
    for j in range(1,62):
        t=j/62
        track.append((9.8,43+110*t,10.4+12.5*math.sin(t*math.pi/2)))
    turn(153,0,22.9,9.42)
    for j in range(1,62):
        t=j/62
        track.append((-9.8,153-110*t,9.42+10.48*t+2.8*math.sin(t*math.tau*2)))
    for j,(x,y,z) in enumerate(track):
        p,q,r=track[(j+1)%len(track)]
        for dz in (0,.59):beam(art,at(x,y,z+dz),at(p,q,r+dz),.35,gold)
        beam(art,at(x,y,z),at(p,q,r+.58),.148,gold)
        if j%5==0:
            for s in (-1,1):beam(art,at(x,y+s*1.75,6.52),at(x,y,z),.33,(plum,sea,blue,red)[j//5%4])
    for i,y in enumerate((26,42,54,65,105,118,133,158,177)):
        c=(teal,red,blue,white,sea)[i%5]
        art.box(at(-3,y,6.51),(13,9,3.68),h,c)
        art.tube(at(-3,y,10.18),6,.19,3.22,c,cream,8)
    for i,y in enumerate(range(9,200,3)):
        panel(players,[at(-12,y+s,t) for s,t in ((.96,6.56),(-.96,6.56),(-.96,8.55),(.96,8.55))],i%4/4,(i%4+1)/4)
    # Stucco carousel house with paired windows and three octagonal turrets.
    at,h=site(k,6850,-11)
    peach=lin(0xEBAE77)
    art.box(at(0,0,6.51),(20,19,8.31),h,peach)
    art.tube(at(0,0,14.82),14.3,2,3.3,ink,teal,8)
    art.tube(at(0,0,18.12),2,2,1.3,white,cream,8,cap=blue)
    for s in (-1,1):
        for t in (-1,1):
            if s==1 and t==-1:continue
            art.tube(at(s*10,t*9.5,6.55),2.27,2.27,11.64,peach,white,8,cap=ink)
            art.tube(at(s*10,t*9.5,17.87),2.45,2.43,.43,ink,blue,8,cap=ink)
            for j in range(8):
                def window(a,z):return at(10*s+2.2*math.cos(a),9.5*t+2.2*math.sin(a),z)
                a=(j+.5)*math.pi/4
                quad((window(a-.26,15.06),window(a+.26,15.06),window(a,17.54)),ink)
    for j in range(-3,4):
        def facade(x,y,z):return at(-10.12-y,x,z)
        x=j*2.25
        arch(facade,x,.05,9.68,.92,blue)
        art.box(facade(x,0,6.56),(.16,1.76,3.14),h,ink)
        for u in (-.54,.54):art.box(facade(x+u,0,11.69),(.14,.76,1.92),h,ink)
    # The beach-level aquarium below the carousel. Three sails stretch over the entrance.
    art.box(at(0,-2.6,-.27),(29,18,5.61),h,cream)
    for i in range(6):
        for u in (-.61,.61):
            x=i*2.75-9+u
            def door(x,y,z):return at(-14.56-y,x,z)
            art.box(door(x,0,.16),(.36,1.13,3.48),h,teal if i<3 else ink)
            arch(door,x,.24,3.13,.54,white)
    for j,c in enumerate((blue,red,lin(0x278968))):
        v=4.4-3.16*j
        beam(art,at(-19,v,-.12),at(-19,v,7.91),.17,wood)
        quad((at(-19,v,7.68),at(-14.69,v-3,4.31),at(-14.69,v+.34,4.49)),c)
    art.box(at(-14.67,-6.27,4.38),(.19,8.8,.88),h,red)
    # Broad wet strip, low curved breakwater and textured offshore water.
    for d in range(-80,7040,10):
        for v,w in ((61,74),(74,121),(121,218),(218,444)):
            pts=[k.road.pos(t,y,-1.87-.006*(y-61)) for t,y in ((d,v),(d+10,v),(d+10,w),(d,w))]
            picture(ocean,pts,[((y-61)/100,t/10) for t,y in ((d,v),(d+10,v),(d+10,w),(d,w))])
    for j in range(94):
        a,h=site(k,2540+j*2,72+math.sin(j*.034)*43)
        art.tube(a(0,0,-3.2),2.6,.65,1.45+k.rng.random()*1.43,ink,iron,6,cap=iron)

    for j in range(72):
        a=j*math.tau/72;b=(j+1)*math.tau/72;u=j%18/18;v=u+1/18
        if j//18%2:u,v=1-u,1-v
        def e(t,z):return 3500+8200*math.cos(t),7600*math.sin(t),z
        panel(coast,(e(a,-1790),e(b,-1790),e(b,2370),e(a,2370)),u,v)
    return {'efforts':0}

THEME={'lay':route,'road_builder':road,'land_builder':land,'road_half_width':2.8,'terrain':{'sea':False},'land':{'mid':0xDFCBA8},'sky':[0xDED8CE,0xCADEEA,0xACCBDF,0x85B9D9,0x6AA6CE],'haze':0xCADDE4,'light':[0xFFF5DF,1.86],'fill':[0xE1F0FA,0xC7B794],'sun_altitude':.84,'sun_azimuth':-.70}
