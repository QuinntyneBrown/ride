"""The painted Chilean cerros, El Peral funicular, Piano steps and Pacific mirador."""
import math
from arenberg import beam
from iten_landmarks import site,picture,pictured
from worldkit import Painted,lin
PROFILE=[[0, 70], [800.0, 54.32], [1200.0, 50.96], [2000.0, 35.28], [3200.0, 25.2], [3600.0, 17.36], [5100.0, 42.56], [6450.0, 57.68], [8250.0, 67.76], [10375.0, 73.71], [11175.0, 58.03], [11675.0, 67.83], [12675.0, 81.83], [13075.0, 77.35], [14075.0, 91.35], [15425.0, 98.91], [16425.0, 112.91], [17775.0, 120.47], [18200.0, 121.66], [19000.0, 105.98], [21500.0, 140.98], [23300.0, 161.14], [24650.0, 168.7], [25925.0, 168.7], [26725.0, 153.02]]

def elevation(d):
    for (a,z),(b,y) in zip(PROFILE,PROFILE[1:]):
        if d<=b:return z+(y-z)*max(0,(d-a)/(b-a))
    return PROFILE[-1][1]
def heading(d):
    return .28*math.sin(d/111)+1.13*math.tanh(3.8*math.sin((d-310)*math.pi/640))+.12*math.sin(d/79)
def route(course,theme,bc):
    st=bc.stages(course['plan']);length=st[-1]['to'];x=y=0;rows=[]
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;h=heading(d)
        rows.append(dict(d=d,x=x,y=y,z=elevation(d),h=h,k=heading(d+.5)-heading(d-.5),g=100*(elevation(d+.5)-elevation(d-.5))))
        x+=bc.STEP*math.cos(heading(d+bc.STEP/2));y+=bc.STEP*math.sin(heading(d+bc.STEP/2))
    return rows,st,length,sum((s['to']-s['from'])*s['level'] for s in st)/length,1

def road(r,st,length,col,bc):
    m=bc.Builder('CerroCobbles','terrain');m.colours=[];m.uvs=[]
    for i,p in enumerate(r.s[:-1]):
        for a,b,za,zb in ((-2.68,0,.045,.12),(0,2.68,.12,.045)):
            pts=[r.at(i,a,za),r.at(i+1,a,za),r.at(i+1,b,zb),r.at(i,b,zb)]
            picture(m,pts,[(v,0) for v in (a,a,b,b)])
    m.build(col)

def land(r,col,theme,bc):
    m=bc.Builder('CerroPaving','terrain');m.colours=[];m.uvs=[]
    def drop(v):
        if abs(v)<=2.68:return .019
        if abs(v)<10.01:return .06
        return (-.68 if v>0 else .37)*(abs(v)-10)
    for i in range(0,len(r.s)-1,2):
        j=min(i+2,len(r.s)-1)
        for a,b in zip((-58,-24,-11,-6,-2.68,2.68,6,10,20,36),(-24,-11,-6,-2.68,2.68,6,10,20,36,62)):
            pts=[r.at(i,a,drop(a)),r.at(j,a,drop(a)),r.at(j,b,drop(b)),r.at(i,b,drop(b))]
            picture(m,pts,[(abs(v),0) for v in (a,a,b,b)])
    def height(x,y):
        _,i,_=r.tree.find((x,y,0));p=r.s[i];v=-(x-p['x'])*math.sin(p['h'])+(y-p['y'])*math.cos(p['h'])
        return p['z']+drop(v)
    return m.build(col),height

def scenery(k):
    art=Painted(k);homes=pictured(k,'CerroHouses');murals=pictured(k,'CerroMurals');folks=pictured(k,'CerroNeighbours');rim=pictured(k,'PuertoPacifico')
    wood,iron,stone,white,black,yellow,teal,oxide,blue,water=map(lin,(0x77583e,0x46494a,0xa89987,0xe8dbbf,0x353637,0xe7a53c,0x45979a,0xa95342,0x537e96,0x608eaa))
    colours=[lin(c) for c in (0xc74b5e,0xf07843,0xebbd47,0x64ad7a,0x3b9cba,0x596eb1,0xa86aa4)]
    def panel(mesh,pts,idx=0,count=1):
        a=idx/count;b=(idx+1)/count;picture(mesh,pts,((a+.001,0),(b-.001,0),(b-.001,1),(a+.001,1)))
    def house(at,h,u,v,idx,w,high,base):
        side=1 if v>0 else -1
        panel(homes,[at(u+dx,v,base+z) for dx,z in ((-w/2,0),(w/2,0),(w/2,high),(-w/2,high))],idx,4)
        depth=4.8;art.box(at(u,v+side*(depth/2+.18),base),(.95*w,depth,high*.837),h,(yellow,teal,oxide,blue)[idx])
        art.roof(at(u,v+side*2.67,base+high*.837),w*.99,depth+.28,1.2,h,iron)
        for sign in (-1,1):
            end=u+sign*(w*.48)
            for a in (1.18,3.48):
                for z in (.8,high*.43):
                    for offset,half,height,foot,tint in ((.045,.525,1.37,0,white),(.065,.415,1.17,.09,blue)):
                        pts=[at(end+sign*offset,v+side*a+dv,base+z+foot+dz) for dv,dz in ((-half,0),(half,0),(half,height),(-half,height))]
                        art.face(pts[::sign],(tint,)*4)

    chalk,slate,glass,sage,brick,ink,cream,gold,fern=map(lin,(
        0xfff9ea,0x37424d,0x364b56,0x72a39b,0xcb4840,0x18202b,0xffe4b1,0xffbe39,0x49734a))
    def sheet(points,colour):
        art.face(points,(colour,)*len(points))
        # Give the return face a skin so it survives duplicate-face removal.
        art.face([(x,y,z-.003) for x,y,z in reversed(points)],(colour,)*len(points))

    def offset(at,x,y,z=0,turn=0):
        c,s=math.cos(turn),math.sin(turn)
        return lambda u,v,w=0:at(x+u*c-v*s,y+u*s+v*c,z+w)

    def rail(at,x,y,z,length,h,colour=slate,spacing=1.65):
        n=math.ceil(length/spacing)
        for j in range(n+1):
            art.box(at(x+j*length/n,y,z),(.078,.078,1.13),h,colour)
        for a in (.17,.84,1.1):
            beam(art,at(x,y,z+a),at(x+length,y,z+a),.064,colour)

    def shrub(at,x,y,z,r):
        for i,c in enumerate((fern,lin(0x76873a),lin(0x385e46))):
            u=x+r*.46*math.cos(i*2.1)
            v=y+r*.46*math.sin(i*2.1)
            art.tube(at(u,v,z),r*.42,r*.72,r*.73,c,c,6)
            art.tube(at(u,v,z+.73*r),r*.72,.04,r*(1.07-.19*i),c,c,6,c)

    def lantern(at,x,y,z):
        art.tube(at(x,y,z),.108,.074,3.64,slate,ink,9)
        art.tube(at(x,y,z),.192,.154,.68,slate,iron,9)
        art.tube(at(x,y,z+3.46),.18,.27,.57,cream,chalk,7)
        art.tube(at(x,y,z+4.03),.389,.048,.24,iron,slate,7)
        for i in range(4):
            a=math.pi*i/2
            beam(art,at(x+.18*math.cos(a),y+.18*math.sin(a),z+3.46),
                     at(x+.27*math.cos(a),y+.27*math.sin(a),z+4.03),.031,ink)
        art.tube(at(x,y,z+4.18),.069,.019,.27,iron,slate,6)
    def pot(at,x,y,z):
        art.tube(at(x,y,z),.23,.32,.54,oxide,brick,9,wood)
        art.tube(at(x,y,z+.46),.33,.34,.09,oxide,oxide,9)
        shrub(at,x,y,z+.48,.47)
        for j in range(7):
            a=math.tau*j/7
            art.tube(at(x+.37*math.cos(a),y+.37*math.sin(a),1+z+.11*math.sin(j*3)),.075,.13,.15,
                     colours[0],colours[0],6,colours[j%3])

    def cafe(at,h,x,y,z,shade):
        # Café terrace with wooden chairs, enamel cups and a folded valance.
        art.tube(at(x,y,z),.075,.075,2.85,wood,wood,8)
        art.tube(at(x,y,z+.79),.65,.65,.09,wood,white,12,white)
        for s in (-1,1):
            art.tube(at(x+.22*s,y+.23,z+.88),.082,.104,.14,chalk,chalk,7,wood)
            for dy in (-.22,.22):
                for dx in (-.22,.22):
                    art.box(at(x+s*.91+dx,y+dy,z),(.067,.067,.49),h,wood)
            art.box(at(x+s*.91,y-.02,z+.46),(.51,.58,.08),h,wood)
            art.box(at(x+s*1.16,y-.02,z+.55),(.07,.51,.47),h,wood)
        art.tube(at(x,y,z+2.21),1.66,1.65,.19,shade,shade,10)
        for j in range(10):
            def edge(i):
                a=math.tau*i/10
                return at(x+1.66*math.cos(a),y+1.66*math.sin(a),z+2.4)
            sheet((edge(j),edge(j+1),at(x,y,z+2.93)),shade if j%2==0 else white)

    def board(at,h,x,y,z):
        art.box(at(x,y,z),(.14,.92,1.45),h,yellow)
        art.box(at(x-.08,y,z+.16),(.035,.81,1.22),h,ink)
        for j in range(7):
            art.box(at(x-.103,y,z+.32+.152*j),(.02,.38+(j%3)*.12,.027 if j<6 else .07),h,
                    white if j<6 else gold)

    def frontage(at,h,x,y,z,w,height,colour,levels=2):
        # Narrow bay windows on the return walls, facing the incoming rider.
        art.box(at(x+3,y,z-1),(6,w,height+1),h,colour)
        for j in range(levels):
            base=z+.64+j*height/levels
            n=max(2,round(w/2.45))
            for i in range(n):
                v=y+w*((i+.5)/n-.5)
                art.box(at(x-.075,v,base),(.16,1.32,2.15),h,cream)
                art.box(at(x-.167,v,base+.13),(.08,1.08,1.89),h,glass)
                art.box(at(x-.215,v,base+.14),(.04,.062,1.89),h,chalk)
                art.box(at(x-.208,v,base+1.55),(.06,1.15,.055),h,chalk)
                art.box(at(x-.137,v,base-.09),(.32,1.52,.14),h,white)
            art.box(at(x-.115,y,z+(j+1)*height/levels-.17),(.27,w+.18,.19),h,white)
        art.roof(at(x+3,y,z+height),6,w,1.2,h,slate)

    def line(p,q,sag,thickness):
        points=[]
        for i in range(5):
            t=i/4
            points.append(tuple(a*(1-t)+b*t-(4*t*(1-t)*sag if j==2 else 0)
                                for j,(a,b) in enumerate(zip(p,q))))
        for a,b in zip(points,points[1:]):
            beam(art,a,b,thickness,ink)

    def flags(at,x,width,z,small=False):
        count=16 if small else 13
        def point(t,drop=0):
            return at(x+.26*math.sin(t*4)+drop*.2,width*(2*t-1),z-2.8*t*(1-t)-drop)
        for j in range(count):
            sheet((point(j/count),point((j+1)/count),point((j+1)/count,.032),point(j/count,.032)),ink)
            a,b=(j+.08)/count,(j+.86)/count
            colours2=(gold,lin(0x254787),brick,white)
            if small:
                sheet((point(a),point(b),point((a+b)/2,.48)),colours2[j%4])
            else:
                def flag(l,r,top,bottom,c):
                    sheet((point(l,top),point(r,top),point(r,bottom),point(l,bottom)),c)
                m=(a+b)/2
                for l,r,i in ((a,m,j),(m,b,j+1)):
                    flag(l,r,0,.36,colours2[i%4])
                    flag(l,r,.36,.72,colours2[(i+(1 if j%3 else 3))%4])

    def corner(at,h,x,v,tint):
        # A narrow lookout on the end of a row, like the proas between two slopes.
        art.box(at(x,v,-.48),(4.04,4.62,12.34),h,tint)
        for j in range(3):
            z=3.61*j
            art.box(at(x-2.17,v,z+3.16),(.61,4.98,.27),h,cream)
            for s in (-1,1):
                art.box(at(x-2.04,v+s*1.83,z),(.27,.24,3.19),h,white)
                art.box(at(x-2.11,v+s*.77,z+.54),(.26,1.19,2.31),h,slate)
                art.box(at(x-2.25,v+s*.77,z+1.89),(.09,1.19,.083),h,white)
        for j in range(12):
            art.box(at(x-2.71,v+j*.367-2.03,7.16),(.063,.065,1.13),h,white)
        for z in (7.1,8.22):
            art.box(at(x-2.43,v,z),(.72,4.47,.146),h,white)
        art.roof(at(x,v,11.85),5.03,4.75,1.26,h,iron)
        art.tube(at(x+.12,v,12),2.09,.88,2.3,tint,tint,8)
        art.tube(at(x+.12,v,14.29),1.21,.02,2.1,sage,slate,8)

    # Consecutive kerb sections use the actual road tangents at both ends.
    r=k.road
    for i in range(len(r.s)-1):
        for side in (-1,1):
            pts=[r.at(j,v*side,z) for j,v,z in ((i,2.68,.055),(i+1,2.68,.055),(i+1,2.68,.145),(i,2.68,.145))]
            art.face(pts[::side],(stone,)*4)
            pts=[r.at(j,v*side,.145) for j,v in ((i,2.68),(i+1,2.68),(i+1,2.95),(i,2.95))]
            art.face(pts[::side],(stone,)*4)

    for j,d in enumerate(range(-72,26904,20)):
        at,h=site(k,d)
        special=any(abs(d-v)<span for v,span in ((156,41),(5192,41),(10376,65),(14836,48),(20160,62),(26438,91)))
        for side in (-1,1):
            if special and side>0:continue
            if side<0 and (abs(d-156)<41 or abs(d-26420)<45):continue
            if side>0 and j%5==0:
                rail(at,-8.33,6.27,-.04,16.64,h,slate,1.32)
                for x in (-5.62,6.13):shrub(at,x,7.32,-.11,1.43)
                continue
            v=side*(5.75+j%3*.55)
            house(at,h,0,v,(j+(2 if side<0 else 0))%4,15+j%4,8.4+(j*7)%4,-.36)
            if not special and (j+side)%16==0:
                corner(at,h,-6.25,v+side*2.55,(white,oxide,teal)[j%3])
            if not special and (j+side)%39==0:
                for dx in (-4,3.6):
                    pot(at,dx,side*4.78,-.08)
                rail(at,-4.4,v-side*.75,3.24,8.8,h,slate,.59)
                art.box(at(0,v-side*.41,3.04),(9.37,1.12,.21),h,cream)
            if j%5==2 and not special:
                panel(murals,[at(x,v-side*.12,z) for x,z in ((-7,.04),(-1,.04),(-1,3.2),(-7,3.2))],
                      j//5%3,3)
            if j%2==0 and not special:
                v=side*(18+j%4*3)
                base=k.height_at(*at(0,v)[:2])-at(0,0)[2]
                art.box(at(-2,v,base-3),(17,10,12+j%7),h,(teal,oxide,blue,yellow)[(j//2+side)%4])
                art.roof(at(-2,v,base+9+j%7),17,10,1.8,h,iron)
        if j%2:continue
        # Cross-street drops terminate on the houses, never in an open square.
        if abs(d-26410)<26:continue
        for n in range(3):
            def cable(distance):
                return r.pos(distance,-4.05+.32*n,7.1+.11*n)
            step=80 if abs(d+40-26410)<26 else 40
            if d+step<=26900:
                line(cable(d),cable(d+step),.89-.13*n,.038)
            if not special and j%5:
                line(cable(d),at(n*3-4,6.22,5.15+.36*n),.35,.04)
        art.tube(at(0,-3.97,-.3),.145,.103,7.95,wood,wood,7)
        art.box(at(0,-3.81,7),(.16,1.27,.14),h,wood)
        for n in range(3):
            art.tube(at(0,-4.05+n*.32,7.05),.062,.07,.13+n*.11,white,stone,6)

    # Papudo and Gálvez. The raised kerbs keep tables off the cobbles.
    at,h=site(k,140)
    for n in range(5):
        x=n*13-10
        for side in (1,-1):
            house(at,h,x,side*6.34,(n+side+1)%4,13.45,10+n%3,-.54)
            if n in (1,2,3):
                v=side*6.17
                art.box(at(x,v,.03),(.16,.18,7),h,iron)
                art.box(at(x,v,3.82),(11.25,1.65,.17),h,cream)
                rail(at,x-5.5,v-side*.77,3.97,11,h,slate,.52)
                for dx in (-4.2,0,4.2):
                    pot(at,x+dx,v-side*.36,3.99)
            if n==2:
                panel(murals,[at(u,side*6.08,z) for u,z in ((x-5.85,.05),(x-.28,.05),(x-.28,3.66),(x-5.85,3.66))],1 if side>0 else 0,3)
            if n==1 or n==3:
                sheet([at(u,v,z) for u,v,z in ((x-4,side*6.21,3.74),(x+4,side*6.21,3.74),
                       (x+4,side*4.7,3.06),(x-4,side*4.7,3.06))],oxide if side>0 else slate)
                art.box(at(x,side*4.7,2.79),(8,.11,.29),h,oxide if side>0 else slate)
                board(at,h,x+4.35*side,side*3.72,-.01)
                pot(at,x-3.87*side,side*3.82,-.04)
                cafe(at,h,x+side*.75,side*4.77,0,brick if side>0 else slate)
    for x,v,idx in ((8,4.55,1),(11,-4.51,3),(24,4.82,0)):
        panel(folks,[at(x,v+a,z) for a,z in ((1.48,0),(-1.48,0),(-1.48,1.89),(1.48,1.89))],idx,4)
    for x in (5.18,19.18,31.67):
        lantern(at,x,3.31,-.21)
        lantern(at,x+3,-3.7,-.22)
    # The small green gelatería projecting from a painted shop front.
    wine=lin(0x972c3c)
    art.box(at(10.4,-6,.03),(4.4,.47,3.78),h,lin(0x338659))
    art.box(at(10.4,-5.71,.32),(3.34,.12,2.35),h,slate)
    art.box(at(10.4,-5.27,2.65),(4.82,1.31,.27),h,wine)
    for x in (9.67,10.74,11.81):
        art.tube(at(x,-4.84,0),.087,.07,.68,slate,slate,7)
        art.tube(at(x,-4.84,.68),.26,.26,.11,brick,brick,10,brick)
    beam(art,at(8.56,-6,3.38),at(8.56,-3.97,3.38),.068,iron)
    art.tube(at(8.56,-4.57,1.78),.018,.33,.8,yellow,gold,10)
    for i,c in enumerate((brick,cream,lin(0xf4868f))):
        art.tube(at(8.56,-4.57,2.58+.21*i),.39-.074*i,.39-.097*i,.23,c,c,9,c)
    for x in (3,16,29):
        flags(at,x,6.25,6.6,x==29)
    for x in (10,22):
        line(at(x,6.32,6),at(x-3,-6.32,5.7),.72,.035)

    def disc(at,x,y,z,r,colour):
        for i in range(20):
            def edge(a): return at(x,y+r*math.cos(a*math.pi/10),z+r*math.sin(a*math.pi/10))
            art.face((at(x,y,z),edge(i+1),edge(i)),(colour,)*3)

    def clock(at,x,y,z,r,face,hands):
        disc(at,x,y,z,r*1.13,hands)
        disc(at,x-.022,y,z,r,face)
        def mark(a,k):return at(x-.06,y+k*r*math.sin(a),z+k*r*math.cos(a))
        for i in range(12):
            a=i*math.pi/6
            beam(art,mark(a,.73),mark(a,.93),r*.054,hands)
        for a,l in ((1.2,.69),(-.92,.55)):
            beam(art,mark(a,0),mark(a,l),.08*r,hands)

    def lancet(at,x,y,z,w,height):
        for j,c in enumerate((chalk,slate)):
            v=w*(.5-.105*j)
            bottom=z+.11*j
            top=z+height-.12*j
            sheet([at(x-j*.025,y+a,b) for a,b in ((v,bottom),(-v,bottom),(-v,top-v),(v,top-v))],c)
            sheet((at(x-j*.025,y+v,top-v),at(x-j*.025,y-v,top-v),at(x-j*.025,y,top)),c)
        beam(art,at(x-.051,y,z+.15),at(x-.051,y,z+height-.16),.056,wood)

    def church(at,h):
        # Abtao. Keep the belfry above the far end of the wall so the keyboard reads in silhouette.
        body=lin(0x9fadb6)
        art.box(at(12.6,3.7,-.15),(8,12.5,7.1),h,body)
        art.roof(at(12.6,3.7,6.95),12.6,8,3,h+math.pi/2,sage)
        for i in range(5):
            lancet(at,8.55,-1.25+2.38*i,1.16,1.54,4.92)
            art.box(at(8.46,-2.38+2.38*i,0),(.42,.26,7.08),h,white)
        y=-4.39
        art.box(at(9,y,-.1),(4.5,4.35,11.22),h,body)
        for side in (-1,1):
            art.box(at(6.7,y+side*1.9,0),(.48,.47,11.1),h,chalk)
        for z in (.18,3.46,8,10.96):
            art.box(at(9,y,z),(4.95,4.76,.28),h,cream)
        for i in range(-1,2):
            lancet(at,6.7,y+i*1.08,8.47,.98,2.21)
        lancet(at,6.66,y,.06,2.41,3.31)
        clock(at,6.62,y,6.25,1.04,slate,chalk)
        for i in range(4):
            def tip(n):
                return at(9+2.24*(1 if n%4 in (1,2) else -1),y+2.22*(1 if n%4>=2 else -1),11.24)
            sheet((tip(i),tip(i+1),at(9,y,18.25)),slate)
        art.tube(at(9,y,18.17),.18,.01,1.16,slate,iron,6)
        beam(art,at(9,y-.38,18.95),at(9,y+.38,18.95),.087,iron)

    def stair(station,piano):
        lane,yaw=site(k,station,6.8 if piano else 7.22)
        # Face the approach obliquely. X climbs the steps, positive Y is the left parapet.
        turn=.58
        at,h=offset(lane,0,0,.1,turn),yaw+turn
        n=28 if piano else 25
        half=1.58 if piano else 2.46
        run,rise=.366,.204
        end,top=n*run,n*rise
        art.box(at(end+7,2,-10),(14.1,19,10+top),h,stone)
        art.box(at(end+18,2,-15),(9,25,15+top),h,stone)
        for j in range(n):
            x=j*run
            z=(j+1)*rise
            art.box(at(x+run/2,0,-.46),(run,half*2,z+.46),h,stone)
            c=chalk if piano else colours[(4-j)%7]
            art.box(at(x+run/2,0,z-rise),(run+.018,half*2,rise),h,c,1)
            if piano:
                # One continuous keyboard. Each black note spans the right part of a single step.
                panel(murals,[at(x-.012,v,z+dz) for v,dz in ((half,-.17),(-half,-.17),(-half,0),(half,0))],3,3)
                if j%7 not in (0,4):
                    art.box(at(x+.072,-half*.54,z-.104),(.206,half*.915,.116),h,ink)
                art.box(at(x-.011,0,z-.187),(.015,half*2,.02),h,slate)
            else:
                art.box(at(x+run/2,0,z-.018),(run,half*2,.026),h,stone)
        if piano:
            for side in (-1,1):
                v=side*(half+.135)
                for j in range(n):
                    art.box(at((j+.5)*run,v,-.3),(run,.27,(j+1)*rise+.98),h,white)
                beam(art,at(0,v,.77),at(end,v,top+.77),.28,chalk)
                art.tube(at(0,v,0),.2,.17,1.02,stone,stone,8,white)
            # Terraced masonry, projecting ironwork and the upper garden.
            art.box(at(6,6.87,-6),(8.53,10,10.4),h,stone)
            panel(murals,[at(1.714,v,z) for v,z in ((11.86,-1),(1.88,-1),(1.88,4.4),(11.86,4.4))],1,3)
            frontage(at,h,5.5,6.2,4.38,8.8,7.28,yellow)
            rail(offset(at,1.76,2.05,4.4,math.pi/2),0,0,0,9.53,h+math.pi/2,ink,.41)
            for j in range(5):shrub(at,2.88,2.62+j*1.8,4.32,.78)
            art.box(at(7.07,-4.37,-5),(7,5,top+5),h,stone)
            rail(offset(at,3.58,-6.8,top,math.pi/2),0,0,0,4.87,h+math.pi/2,slate,.28)
            for j,c in enumerate((sage,iron,white,blue)):
                y=-2.42
                z=1.15+j*1.16
                def rimpoint(i):return at(3.48,y+.48*math.cos(i*math.pi/8),z+.48*math.sin(i*math.pi/8))
                for i in range(16):
                    beam(art,rimpoint(i),rimpoint(i+1),.067,c)
                    if i%4==0:beam(art,rimpoint(i),at(3.48,y,z),.057,c)
            church(offset(at,end,0,top),h)
            for j in range(5):shrub(at,4.3,-3.22-.75*j,top,.54)
            rail(offset(at,end+3,1,top,math.pi/2),0,0,0,10,h+math.pi/2,slate,.37)
        else:
            for side in (-1,1):
                x=4.8 if side<0 else .52
                w=5.64 if side<0 else 8.98
                v=side*(half+w*.5+.06)
                frontage(at,h,x,v,0,w,10.4 if side<0 else 12.6,lin(0xe29c78) if side<0 else gold,3)
                panel(murals,[at(x-.31,v+dv,z) for dv,z in ((w*.5,0),(-w*.5,0),(-w*.5,4.8),(w*.5,4.8))],
                      0 if side>0 else 2,3)
                a=side*(half+.02)
                panel(murals,[at(u,a,z) for u,z in ((x,.1),(x+5.86,3.4),(x+5.86,6.3),(x,3))],side+1,3)
                pot(at,x-.93,side*(half+1.07),.05)
                frontage(at,h,end+2,v,top,w,9.5,(teal if side>0 else oxide))
            flags(at,5.25,half+.15,8.58,True)
            flags(at,end+2.4,half+.18,11.8,True)
            frontage(at,h,end+5.87,0,top,5.7,8.32,lin(0xffbc55))
            cafe(lane,yaw,-1.1,-1.99,0,brick)
            board(lane,yaw,-3.4,-3.14,0)
            pot(lane,.65,-2.78,.04)
            for x,v,idx in ((-2.58,3.61,0),(-.16,-1.8,1)):
                panel(folks,[lane(x,v+a,z) for a,z in ((1.56,0),(-1.56,0),(-1.56,2),(1.56,2))],idx,4)
        v=-half+.14 if piano else 0
        for j in range(0,n+1,4):
            beam(art,at(j*run,v,j*rise),at(j*run,v,j*rise+.96),.071,slate)
        for up in ((.93,) if piano else (.34,.97)):
            beam(art,at(0,v,up),at(end,v,top+up),.08,slate)
        lantern(lane,-6.59,2.7,.012)
        # Stitch the edges into neighbouring blocks below and above the landings.
        frontage(lane,yaw,16,3.5,-.25,10.35,9.6,teal if piano else yellow)
        frontage(lane,yaw,24,6,-.32,14.4,12.1,oxide,3)
        frontage(lane,yaw,35,9,-1.2,21,11.3,blue,3)
        for i in range(6):
            x=-5.6-i*5.6
            y=8.8 if i%2 else 11.2
            house(lane,yaw,x,y,i%4,5.2,9.1+i%3,-5.76)
            for dv in (1,5):
                frontage(lane,yaw,x+3.71,y+dv*2.74,-4.88,12,11.4+i%3,(brick,teal,blue,yellow)[i%4],3)
        panel(murals,[lane(x,6.7,z) for x,z in ((-15,-.2),(-5.4,-.2),(-5.4,4.8),(-15,4.8))],0 if piano else 1,3)
        art.box(lane(-10.2,7.19,-3),(9.72,.89,7.89),yaw,oxide)
        for i in range(4):
            pot(lane,11+i*2.3,-1.49,.05)
        if piano:
            for i in range(6):shrub(lane,5+i*1.27,-.54,.02,1+(i%3)*.29)
            cafe(lane,yaw,-3.8,-.62,.01,teal)
            pot(lane,-1.57,-1.02,0)
        for x in (-9,13):
            art.tube(lane(x,.8 if x<0 else -2.79,0),.12,.11,8.48,wood,stone,8)
        for j in range(4):
            z=7.4+j*.26
            line(lane(-9,.8,z),lane(13,-2.79,z),.76+j*.073,.045)
            line(lane(13,-2.79,z),lane(15+j*.6,-13,6.37+j*.26),.57,.038)
    stair(5192,True)
    stair(14832,False)

    # El Peral. Compress the vertical span so the station remains in the chase view.
    at,h=site(k,10360,14.4)
    grade=.91
    def track(u,v,z=0):return at(u,v,grade*u+z)
    # Sloping planted shoulder, stone retaining wall and anchored cross ties.
    art.box(at(1.5,6.6,-16),(3.32,24.9,16.09),h,stone)
    for v in (6,9,12,15,18):
        shrub(at,-.35,v,-.3,.96+.35*math.sin(v))
    moss=lin(0x736c53)
    for i in range(11):
        u=2*i
        for lo,hi in ((-5.8,-3.34),(-3.34,3.34),(3.34,19)):
            sheet([track(x,v,-.52) for x,v in ((u,lo),(u+2,lo),(u+2,hi),(u,hi))],
                  moss if lo!=-3.34 else iron)
        for v in (-5.8,19):
            sheet((at(u,v,-9),at(u+2,v,-9),track(u+2,v,-.52),track(u,v,-.52)),stone)
        for j in range(5):
            shrub(at,u+.78*math.sin(i+j),5+j*3.02,.91*u-.62,.79+1.55*math.sin(j*5+i*2)**2)
        shrub(at,u,-5.39,.91*u-.66,.91+.48*math.sin(i))
        if i>1:
            for j in range(1,i):
                shrub(at,u,-6.11-.18*math.cos(i+j),j*1.45-.52,1.15+.62*math.sin(3*i+2*j))
    frontage(at,h,11.68,-6.88,0,3.19,5.66,cream)
    art.box(at(11.28,-6.88,.02),(.41,1.92,3.15),h,wood)
    art.box(at(11.23,-6.88,3.46),(.29,2.81,.66),h,brick)
    lantern(at,7,-8.21,.09)
    for center in (-1.55,1.55):
        for dy in (-.83,.83,0):
            v=center+dy
            beam(art,track(0,v,.27),track(21,v,.27),.14,iron if dy else oxide)
            beam(art,track(0,v,.37),track(21,v,.37),.079,white if dy else yellow)
        for i in range(49):
            u=i*.43
            beam(art,track(u,center-1.49,.08),track(u,center+1.49,.08),.22,stone)
            beam(art,track(u,center-.17,.39),track(u,center+.17,.39),.06,oxide)
    for j in range(91):
        x=j*.23
        art.box(track(x,-3.92,.07),(.245,1.22,.24),h,iron)
        if j%5==0:
            beam(art,track(x,-4.49,.27),track(x,-4.49,1.38),.055,slate)
    for z in (.68,1.36):beam(art,track(0,-4.49,z),track(21,-4.49,z),.08,white)
    for v in (-3.23,3.23):
        art.box(at(21.6,v,16.4),(5.5,.38,7.78),h,slate)
        for u in (18.92,21,23.64):
            art.box(at(u,v,15),(.27,.51,9.4),h,wood)
            beam(art,at(u,v,24.3),at(u,0,25.51),.21,cream)
    art.box(at(24.25,0,16),(.35,6.84,8.12),h,wood)
    art.box(at(21.6,0,23.78),(5.8,7.1,.97),h,slate)
    art.roof(at(21.6,0,24.76),6.2,7.33,.93,h,stone)
    art.box(at(18.69,0,23.66),(.17,6.32,.27),h,cream)
    # The banded annex, the promenade and the staggered roofs of Baburizza.
    art.box(at(24,-6.31,-6),(7.25,5.29,20),h,stone)
    for j in range(14):
        art.box(at(23.86,-6.32,14+.32*j),(7.72,5.29,.32),h,white if j%2 else oxide)
    art.box(at(23.86,-6.32,18.52),(8,5.73,.24),h,iron)
    art.box(at(28.95,11.84,-12),(14.22,17,32.42),h,stone)
    art.box(at(27.77,11.84,18.31),(14.52,17.92,2.44),h,chalk)
    rail(offset(at,20.55,3.11,20.78,math.pi/2),0,0,0,17.4,h+math.pi/2,chalk,.4)
    for x,y,w,z in ((23,6.95,6.8,6.13),(24.52,14.56,8.17,7.89)):
        frontage(at,h,x,y,20.76,w,z,chalk)
        for sign in (-1,1):
            beam(art,at(x-.17,y+sign*w*.49,20.7),at(x-.17,y+sign*w*.49,20.7+z),.105,sage)
            beam(art,at(x-.36,y+sign*w*.54,20.72+z),at(x-.36,y,22+z),.19,slate)
        for j in range(int(w/.36)):
            art.box(at(x-.031,y-w*.5+j*.36+.19,20.78+.36*(j%2)),(.085,.36,.36),h,oxide)
    art.tube(at(25.4,12.5,25),1.65,1.5,7.13,cream,chalk,10,chalk)
    art.tube(at(25.4,12.5,32.13),1.98,.09,4.54,slate,sage,10)
    art.tube(at(25.4,12.5,36.66),.105,.018,.96,slate,slate,6)
    for j in range(4):
        frontage(at,h,2+6.21*j,22.72,2+j*3.35,8,9.8,(teal,yellow,blue,oxide)[j],3)
    frontage(at,h,32,4.5,-5,13,18.94,white,5)
    for x in (-6,9,16):
        for side in (-1,1):
            pot(at,x,-9.22+side*.7,.04)

    # Plaza Sotomayor. The bus uses a level tangent of its own as the road bends away.
    at,h=site(k,20156)
    art.box(at(6,16.31,-12),(53,25,12.13),h,stone)
    art.box(at(0,6.6,.137),(38,4.18,.033),h,lin(0x7d7771))
    for x in (-18,0,18):
        art.tube(at(x,9.69,.13),.153,.114,6.47,slate,iron,8)
        beam(art,at(x,9.69,6.48),at(x,5.5,5.82),.061,iron)
        beam(art,at(x,9.69,5.78),at(x,5.49,5.78),.095,slate)
        for v in (6.18,7.02):
            art.tube(at(x,v,5.6),.065,.065,.21,iron,white,6)
    for v in (6.18,7.02):
        beam(art,at(-18,v,5.6),at(18,v,5.6),.042,iron)
    for x in range(-16,19,3):
        art.tube(at(x,4.11,.13),.097,.09,.68,slate,iron,7,iron)
        art.tube(at(x,4.11,.64),.105,.105,.06,white,cream,7)
    # Projecting central pavilion, paired pilasters and five-bay wings.
    civic=lin(0xa7bfdd)
    t=offset(at,35,15,.15,.17)
    yaw=h+.17
    def roundhead(x,y,z,w,rise):
        for i,c in enumerate((white,slate)):
            span=w-i*.18
            art.box(t(x-i*.09,y,z),(.1,span*2,rise),yaw,c)
            disc(t,x-i*.09-.055,y,z+rise,span,c)
    art.box(t(6,0,-20),(9,44,30.13),yaw,civic)
    for s in (-1,1):
        for i in range(5):
            v=s*(9.71+i*2.52)
            roundhead(1.39,v,1,.865,2.27)
            art.box(t(1.38,v,5.72),(.28,1.92,3.56),yaw,white)
            art.box(t(1.21,v,5.84),(.14,1.47,3.28),yaw,glass)
            art.box(t(1.13,v,5.84),(.048,.077,3.28),yaw,stone)
            roundhead(1.46,v,10.26,.68,1.23)
        art.roof(t(6,s*15.3,10.17),13,8.35,3.22,yaw+math.pi/2,slate)
        for z in (0,4.74,5.15,9.93):art.box(t(1.41,s*15.2,z),(.71,13.41,.32),yaw,white)
    art.box(t(4.78,0,-19),(9.65,17.52,30),yaw,civic)
    art.roof(t(4.62,0,11),17.65,9.43,4.47,yaw+math.pi/2,slate)
    for z in (4.94,10.37,10.84):
        art.box(t(-.15,0,z),(.67,17.81,.29),yaw,white)
    for j in range(-1,2):
        roundhead(-.2,j*2.63,0,1.05,3.66)
        art.box(t(-.13,j*2.63,5.71),(.4,1.76,3.84),yaw,glass)
        art.box(t(-.34,j*2.63,5.71),(.1,.078,3.84),yaw,white)
    for i in range(4):
        art.tube(t(-.35,i*2.63-3.945,5.25),.195,.18,5.15,white,chalk,9)
    art.box(t(-.72,0,5.12),(1.55,8.25,.24),yaw,white)
    rail(offset(t,-1.44,-4.11,5.33,math.pi/2),0,0,0,8.22,yaw+math.pi/2,chalk,.29)
    for s in (-1,1):
        v=7.24*s
        art.box(t(-.25,v,.06),(1.38,3.55,11.55),yaw,civic)
        roundhead(-1,v,0,1.01,3.6)
        disc(t,-1,v,10.69,1.17,white)
        disc(t,-1.05,v,10.69,.88,slate)
        art.box(t(-1,v,5.8),(.14,1.78,3.58),yaw,glass)
        art.tube(t(.71,v,11.57),2.22,.08,3.78,slate,blue,4)
        for y in (2.81,4.89):
            disc(t,.76,s*y,12.36,.69,white)
            disc(t,.71,s*y,12.36,.49,ink)
    art.box(t(.53,0,10.66),(3.22,3.26,3.52),yaw,civic)
    clock(t,-1.09,0,12.42,1.15,slate,cream)
    art.tube(t(.53,0,14.18),1.8,1.13,2.68,slate,blue,8)
    art.tube(t(.53,0,16.86),1.48,1.48,.38,white,cream,10,cream)
    for i in range(8):
        art.tube(t(.53+math.cos(i*.7854),math.sin(i*.7854),17.24),.117,.109,2.29,white,chalk,7)
    art.tube(t(.53,0,19.53),1.38,.028,3.42,slate,iron,8)
    hotel=offset(at,1,14,.11,math.pi/2)
    for i in range(24):
        art.box(hotel(5.1,0,-1+i*.62),(8.81,20,.62),h+math.pi/2,lin(0xd48980) if i%2 else white)
    frontage(hotel,h+math.pi/2,0,0,0,20,13.87,lin(0xdb9084),4)
    for j in range(22):
        art.box(hotel(-.013,0,.45+.62*j),(.047,20,.087),h+math.pi/2,white)
    for i in (-1,1):
        frontage(hotel,h+math.pi/2,1,i*16,.09,11.7,12.1,cream,3)
    for x in (-8,8,21):
        art.tube(at(x,12,.13),.117,.081,5.11,ink,iron,8)
        for dx in (-.55,.55):
            beam(art,at(x,12,4),at(x+dx,12,4.47),.091,iron)
            art.tube(at(x+dx,12,4.47),.18,.31,.66,white,chalk,6)
            art.tube(at(x+dx,12,5.13),.35,.048,.22,iron,ink,6)
        pot(at,x,10.53,.17)
    for x,v,idx in ((-6,10,0),(5,11,3),(19,6,1)):
        panel(folks,[at(x,v+a,z+.15) for a,z in ((1.5,0),(-1.5,0),(-1.5,2),(1.5,2))],idx,4)

    # Gervasoni. Set the quay well below the rail, and leave a gap for the launches.
    at,h=site(k,26412)
    enamel=lin(0x236ba9)
    trim=lin(0x185348)
    for x in range(-24,66,6):
        base=elevation(26412+x)-elevation(26412)
        art.box(at(x,6,base-.37),(6.02,4.6,.41),h,stone)
        art.box(at(x,8.14,base-.32),(6.04,.3,.56),h,white)
        art.box(at(x-3,8.14,base),(.34,.38,1.44),h,white)
        rail(at,x-3,8.14,base+.19,6,h,trim,.28)
        for i in range(11):
            a=x-2.68+.54*i
            for j in range(8):
                def loop(q):
                    return at(a+.173*math.cos(q*.7854),8.14,base+.91+.173*math.sin(q*.7854))
                beam(art,loop(j),loop(j+1),.031,trim)
        if x%18==0:
            pot(at,x+1,7.37,base+.04)
    for x in (-21,-4,13,35,57):
        lantern(at,x,7.44,elevation(26412+x)-elevation(26412))
    for x in (-15,-11,1,9,16,25,26,29,40):
        base=elevation(26412+x)-elevation(26412)
        shrub(at,x,8.89,base-.89,1.14)
        for i in range(17):
            a=math.pi*2*i/17
            u=x+math.cos(a)*.74
            v=8.88+math.sin(a)*.53
            z=base+.56+.38*math.sin(i*4.36)
            beam(art,at(u,v,base-.11),at(u,v,z),.035,fern)
            art.tube(at(u,v,z),.043,.104,.095,yellow,gold,6,gold)
    for x in (-8,18,36):
        base=elevation(26412+x)-elevation(26412)
        for u in (-1.17,1.17):
            art.box(at(x+u,6.38,base),(.12,.66,.53),h,trim)
            art.box(at(x+u,6.08,base+.42),(.12,.11,.68),h,trim)
        for i in range(4):
            art.box(at(x,6.09+i*.16,base+.51),(2.84,.146,.07),h,wood)
            art.box(at(x,6.04,base+.62+.146*i),(2.84,.058,.121),h,wood)
    for x,v,idx in ((-1,6.75,3),(23,5.95,1),(40,5.59,0)):
        z=elevation(x+26412)-elevation(26412)
        panel(folks,[at(x+u,v-u*.6,z+dz) for u,dz in ((-1.39,0),(1.39,0),(1.39,1.85),(-1.39,1.85))],idx,4)
    # A line of low parapeted roofs and the lantern of the Turri clock.
    for j in range(15):
        x=-51+j*9.44
        z=-3.9-1.04*(j%5)
        art.box(at(x,26,-19),(9.32,9,z+19),h,(cream,white,stone)[j%3])
        art.box(at(x,26,z),(9.61,9.3,.22),h,slate if j%2 else sage)
        art.box(at(x-1.6,25,z+.2),(2.08,3,.82),h,white)
    def turri(t,yaw):
        art.box(t(0,0,-13),(5.54,6.02,13),yaw,lin(0xcfad76))
        for i in range(-4,1):
            art.box(t(0,0,i*2.5),(5.92,6.3,.27),yaw,cream)
            if i:
                art.box(t(-2.81,0,i*2.5+.42),(.11,1.44,1.83),yaw,slate)
        art.box(t(0,0,0),(4.36,4.36,4.74),yaw,lin(0xeaca92))
        art.box(t(0,0,4.7),(4.94,4.94,.39),yaw,cream)
        for s in (-1,1):
            for q in (-1,1):
                art.tube(t(s*2.09,q*2.09,.22),.29,.24,4.57,white,cream,8)
        for i in range(4):
            clock(offset(t,0,0,0,math.pi*i/2),-2.21,0,2.53,1.29,chalk,slate)
        art.tube(t(0,0,5),3.09,.57,2.86,lin(0xc08d39),cream,8)
        art.tube(t(0,0,7.85),.63,.25,1.44,slate,iron,10)
    turri(offset(at,-1.5,28,-1.92,.37),h+.37)
    # Waves and the breakwater meet the atmospheric panorama behind the cranes.
    picture(rim,[at(x,y,-16) for x,y in ((-112,33),(136,33),(136,230),(-112,230))],
            ((2,0),(3,0),(3,1),(2,1)))
    art.box(at(59,53,-17),(97,25,3),h,stone)
    art.box(at(59,65.5,-15),(97,.38,.72),h,iron)
    for x in range(12,107,4):
        art.box(at(x,65.7,-14.48),(2.03,.46,.48),h,gold)
    def stacks(x,y,n):
        cargo=(teal,brick,cream,oxide,white,enamel,lin(0xf27d34))
        for i in range(n):
            z=-13.96+1.16*i
            art.box(at(x,y,z),(4.4,1.97,1.103),h,cargo[round(x+y+i*2)%7])
            for s in (-1,1):
                art.box(at(x+s*2.09,y-1,z),(.041,.07,1.08),h,stone)
    for row in range(3):
        for j in range(19):
            stacks(15+j*4.66,43+row*2.18,1+(j*3+row)%4)
    def crane(x,raised):
        for s in (-1,1):
            def pt(y,z):return at(x+3.81*s,y,z-14)
            for y in (52,64):
                art.box(pt(y,0),(1.17,3.71,.96),h,gold)
                beam(art,pt(y,.82),pt(y,21),1.08,enamel)
                if s == 1:
                    beam(art,pt(y,6.2),at(x-3.81,y,-7.8),.67,enamel)
            beam(art,pt(52,6.2),pt(64,20),.62,enamel)
            beam(art,pt(52,5.8),pt(64,5.8),.88,enamel)
            beam(art,pt(52,20),pt(64,32),.65,enamel)
            beam(art,pt(64,20),pt(64,32),.75,enamel)
            beam(art,pt(39,19.85),pt(65,19.85),1.06,enamel)
            beam(art,pt(40,20),pt(64,32),.29,enamel)
            def boom(i,t=0):return pt(64+i*(.82 if raised else 2.9),20+t+i*(2.74 if raised else .1))
            for i in range(10):
                c=white if i%2 else brick
                for a,b in ((0,0),(1.33,1.33),(0,1.33),(1.33,0)):
                    beam(art,boom(i,a),boom(i+1,b),.154,c)
            for i in (5,9):beam(art,pt(64,32),boom(i,1.32),.186,enamel)
        art.box(at(x,64,17.86),(8.14,.87,.81),h,enamel)
        art.box(at(x,45,6.3),(8.52,6.2,3.36),h,enamel)
        art.box(at(x,41.85,7.32),(6.12,.17,1.03),h,white)
        if not raised:
            for dx in (-1.7,1.7):
                beam(art,at(x+dx,75,6.3),at(x+dx,75,-4),.105,iron)
            art.box(at(x,75,-4.22),(5.25,2.6,.51),h,brick)
    for x in (19,41,64,88):
        crane(x,x==88)
    def vessel(t,yaw,length,width,colour):
        # Taper the bow into a point, carrying a narrow bright gunwale around it.
        for side in (-1,1):
            v=width*.5*side
            def hull(u,y,z):return t(u*length,y*v,z*width)
            sheet([hull(*p) for p in ((-.5,.87,0),(.32,.87,0),(.32,1,.31),(-.5,1,.31))],colour)
            sheet([hull(*p) for p in ((.32,.87,0),(.46,0,0),(.5,0,.34),(.32,1,.31))],colour)
            sheet([hull(*p) for p in ((.32,1,.31),(.5,0,.34),(.32,0,.31))],white)
            beam(art,hull(-.5,1,.31),hull(.32,1,.31),width*.023,white)
            beam(art,hull(.32,1,.31),hull(.5,0,.34),width*.023,white)
        art.box(t(-.09*length,0,0),(.82*length,width*.9,.31*width),yaw,colour)
    vessel(offset(at,51,77,-16),h,79,14,slate)
    for row in range(5):
        for j in range(11):
            for m in range(2+(j+row)%3):
                art.box(at(27+j*4.76,72+2.42*row,-11.6+m*1.32),(4.57,2.14,1.27),h,
                        (brick,white,yellow,teal,oxide,enamel)[(j+3*row+m)%6])
    art.box(at(20,77,-11.7),(6,11,9.33),h,white)
    art.box(at(20,77,-2.47),(7.1,12.76,1.36),h,slate)
    art.box(at(20,77,-1.11),(7.51,13.26,.34),h,white)
    art.tube(at(20,77,-.8),.195,.074,3.2,iron,slate,6)
    for i in range(5):
        a=.4+i*.67
        t=offset(at,-12+i*5.02,48+7*(i%2),-16,a)
        vessel(t,h+a,9.47,3.2,enamel if i%2 else brick)
        art.box(t(-2,0,1),(2.33,2.66,1.72),h+a,white)
        art.box(t(-2,0,1.98),(2.41,2.72,.57),h+a,glass)
        art.box(t(-2,0,2.72),(2.86,3.09,.17),h+a,enamel)
        for j in range(4):
            art.box(t(j*.67,0,1.14),(.39,2.32,.51),h+a,brick)
        for s in (-1,1):
            for j in range(5):art.tube(t(j*1.48-3,s*1.58,.37),.21,.23,.67,ink,ink,7,ink)
        art.tube(t(-2,0,2.84),.047,.04,1.6,slate,iron,5)
        for z,c in ((3.56,brick),(3.96,chalk)):
            art.box(t(-2.67,0,z),(1.34,.038,.4),h+a,c)
        art.box(t(-2.21,0,3.95),(.43,.06,.42),h+a,enamel)
    for j in range(72):
        a=j*math.tau/72;b=(j+1)*math.tau/72;u=j%18/18;v=u+1/18
        if j//18%2:u,v=1-u,1-v
        def sky(t,z):return 6200+19000*math.cos(t),18000*math.sin(t),z+180
        picture(rim,(sky(a,-3200),sky(b,-3200),sky(b,26200),sky(a,26200)),((u,0),(v,0),(v,2.6),(u,2.6)))
    return {'efforts':0}
THEME={'lay':route,'road_builder':road,'land_builder':land,'road_half_width':2.68,'terrain':{'sea':False},'land':{'mid':0xa89b8b},'sky':[0xf2d4c0,0xd1dae3,0xb3cbdc,0x96b6ce,0x749cb8],'haze':0xdacbc3,'light':[0xffe4bd,1.55],'fill':[0xd9e4ee,0xa28370],'sun_altitude':.65,'sun_azimuth':-.83}
