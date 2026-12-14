"""Three circuits of Via dei Fori Imperiali, the Colosseum and the Palatine."""
import bisect
import math
from iten_landmarks import pictured, picture, site
from worldkit import Painted, lin, smooth

LAP=14980.8333333333/3
PROFILE=((0,22),(470,23),(970,25),(1350,24),(1900,29),(2600,37),(3500,30),(4250,24),(LAP,22))
STREETS=((0,0),(140,0),(450,0),(750,0),(955,0),(1050,-4),(1140,-24),(1240,-78),
         (1285,-169),(1280,-340),(1330,-520),(1430,-730),(1490,-880),(1430,-965),
         (1080,-1000),(820,-1020),(580,-970),(330,-1005),(120,-995),(-135,-860),
         (-160,-635),(-149,-395),(-164,-175),(-130,-52))

def spline(i,t):
    a,b,c,d=[STREETS[(i+j)%len(STREETS)] for j in (-1,0,1,2)]
    return tuple(.5*(2*b[n]+(-a[n]+c[n])*t+(2*a[n]-5*b[n]+4*c[n]-d[n])*t*t+
                       (-a[n]+3*b[n]-3*c[n]+d[n])*t**3) for n in (0,1))


RAW=[spline(i,j/40) for i in range(len(STREETS)) for j in range(40)]+[STREETS[0]]
CHAIN=[0.]
for a,b in zip(RAW,RAW[1:]):CHAIN.append(CHAIN[-1]+math.dist(a,b))
SCALE=LAP/CHAIN[-1]


def height(d):
    d%=LAP
    for (a,z),(b,y) in zip(PROFILE,PROFILE[1:]):
        if d<=b:return z+(y-z)*smooth(a,b,d)


def centre(d):
    s=(d%LAP)/SCALE;i=min(len(RAW)-2,bisect.bisect_right(CHAIN,s)-1)
    a,b=RAW[i:i+2];f=(s-CHAIN[i])/(CHAIN[i+1]-CHAIN[i])
    return tuple((a[n]+(b[n]-a[n])*f)*SCALE for n in (0,1))


def heading(d):
    a,b=centre(d-.5),centre(d+.5)
    return math.atan2(b[1]-a[1],b[0]-a[0])


def pos(d,v=0,up=0):
    x,y=centre(d);h=heading(d)
    return x-v*math.sin(h),y+v*math.cos(h),height(d)+up


def route(course,theme,bc):
    stages=bc.stages(course['plan']);length=stages[-1]['to'];rows=[]
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;x,y,z=pos(d);h=heading(d);diff=heading(d+.5)-heading(d-.5)
        rows.append(dict(d=d,x=x,y=y,z=z,h=h,k=math.atan2(math.sin(diff),math.cos(diff)),g=100*(height(d+bc.STEP)-z)/bc.STEP))
    return rows,stages,length,sum((s['to']-s['from'])*s['level'] for s in stages)/length,.04


def road(r,st,length,col,bc):
    street=bc.Builder('Sampietrini','terrain');street.uvs=[];street.colours=[]
    walk=bc.Builder('RomanPavements','terrain');walk.colours=[]
    for i in range(math.ceil(LAP/3)):
        d=i*3;e=min(LAP,d+3)
        width=6.2+1.25*(1-smooth(1130,1300,d))
        for a,b,up,layer in ((-width,width,.12,street),(-width-4.6,-width,.23,walk),(width,width+4.6,.23,walk)):
            dv=((d,a),(e,a),(e,b),(d,b));pts=[pos(t,v,up) for t,v in dv]
            if layer is street:picture(street,pts,[(v/4,t/4) for t,v in dv])
            else:walk.quad(*pts);walk.colours.extend([lin(0xB8AA95)]*4)
    street.build(col);walk.build(col)


def land(r,col,theme,bc):
    mesh=bc.Builder('PalatineEarth','terrain');mesh.colours=[]
    def ground(x,y):
        _,i,dist=r.tree.find((x,y,0));d=r.s[i]['d']%LAP;z=height(d)-.35
        forum=smooth(15,40,abs(y))*(1-smooth(160,230,abs(y)))*smooth(164,290,x)*(1-smooth(875,1005,x))
        hill=smooth(28,110,dist)*math.exp(-((x-1040)/380)**2-((y+543)/290)**2)
        return z-6*forum+25*hill
    for x in range(-450,1860,20):
        for y in range(-1310,370,20):
            vs=[(x+u,y+v) for u,v in ((0,0),(20,0),(20,20),(0,20))]
            mesh.quad(*[(u,v,ground(u,v)-.9) for u,v in vs])
            mesh.colours.extend(lin(0x9D9F65+int(4*math.sin(u/89+v/64))*0x010101) for u,v in vs)
    for i in range(math.ceil(LAP/5)):
        d=i*5;e=min(LAP,d+5)
        for a,b in ((-19,-11),(-11,11),(11,19)):
            vs=[pos(t,v) for t,v in ((d,a),(e,a),(e,b),(d,b))]
            mesh.quad(*[(x,y,ground(x,y)-.12) for x,y,z in vs])
            mesh.colours.extend([lin(0xABA08B)]*4)
    mesh.build(col)
    return None,ground


def scenery(k):
    art=Painted(k);stone=pictured(k,'RomanTravertine');brick=pictured(k,'ImperialBrick')
    relief=pictured(k,'ArchReliefs');trees=pictured(k,'RomanPines');people=pictured(k,'RomanWalkers')
    palazzi=pictured(k,'RomanPalazzi');market=pictured(k,'MarketBays');monument=pictured(k,'MarbleMonument');horse=pictured(k,'BronzeHorse')
    def panel(mesh,pts,s=1,t=1):
        picture(mesh,pts,((0,0),(s,0),(s,t),(0,t)))
    def block(mesh,at,u,v,z,w,d,h,tex=3):
        for a,b in (((-w/2,-d/2),(w/2,-d/2)),((w/2,-d/2),(w/2,d/2)),
                    ((w/2,d/2),(-w/2,d/2)),((-w/2,d/2),(-w/2,-d/2))):
            panel(mesh,[at(u+x,v+y,z+zz) for (x,y),zz in ((a,0),(b,0),(b,h),(a,h))],math.dist(a,b)/tex,h/tex)
        panel(mesh,[at(u+x,v+y,z+h) for x,y in ((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))],w/tex,d/tex)
    # Rome uses the same marble bases, worn brick arches and cast iron along the route.
    crema,shade,cornice,iron=0xFFF2D8,0xBAA993,0xDBCAB1,0x263338
    def stonework(at,yaw,x,y,z,w,d,h,c=crema,foot=.77):
        art.box(at(x,y,z),(w,d,h),yaw,lin(c),foot)
    def taper(at,x,y,z,r0,r1,h,c,cap=False,n=10):
        tint=lin(c)
        art.tube(at(x,y,z),r0,r1,h,tuple(v*.69 for v in tint[:3])+(1,),tint,n,tint if cap else None)
    def column(at,yaw,x,y,z,r,high,c=crema):
        for off,t,d in ((0,r*.52,2.96),(high-r*.7,r*.7,3.15)):
            stonework(at,yaw,x,y,z+off,d*r,d*r,t,c)
        for off,a,b,h in ((.52,1.38,1.28,.29),(.81,1.23,1,.24),(1.05,1,.83,high/r-3.0),
                          (high/r-1.95,.83,1.02,.27),(high/r-1.68,.97,1.36,.83),(high/r-.85,1.33,1.42,.16)):
            taper(at,x,y,z+off*r,a*r,b*r,h*r,c)
    # One half-round intrados, its backing wall and alternating tapered voussoirs.
    def arcade(at,mid,y,spring,r,top,depth,band,face,trim,steps=12):
        for j in range(steps):
            a=math.pi*j/steps;b=math.pi*(j+1)/steps
            def q(t,R=r,v=y):
                return at(mid+R*math.cos(t),v,spring+R*math.sin(t))
            x0=mid+r*math.cos(a);x1=mid+r*math.cos(b)
            panel(face,[q(b),q(a),at(x0,y,top),at(x1,y,top)],.16,.67)
            art.face((q(a),q(b),q(b,r,y+depth),q(a,r,y+depth)),
                     (lin(0xA78068),lin(0xA78068),lin(0x433234),lin(0x433234)))
            front=y-math.copysign(.08,depth)
            art.face((q(a,r,front),q(b,r,front),q(b,r+band,front),q(a,r+band,front)),
                     (lin(trim if j%3 else trim-0x12100C),)*4)
    # Preserve the ellipse under the missing south wall. One azimuth always
    # corresponds to one of the eighty radial divisions, even on the inside.
    def radial(j,depth):
        phase=math.tau*(j+.5)/80
        width=math.pi*2*math.hypot((94-depth)*math.sin(phase),(78-depth)*math.cos(phase))/80
        def point(x,y,z):
            a=phase+x/width*math.tau/80
            return (1190+(94-depth-y)*math.cos(a),76+(78-depth-y)*math.sin(a),24.52+z)
        return point,phase+math.pi/2,width/2
    for j in range(80):
        at,yaw,w=radial(j,0)
        # Two low travertine steps and a broad radial apron.
        for v,a,b in ((-4.9,-3.2,-.33),(-2.65,-.33,-.15),(-.61,-.15,0)):
            panel(stone,[at(x,v,z) for x,z in ((-w,a),(w,a),(w,b),(-w,b))],1.7,.37)
            stop={-4.9:-2.65,-2.65:-.61,-.61:15}[v]
            panel(stone,[at(x,y,b) for x,y in ((-w,v),(w,v),(w,stop),(-w,stop))],2.1,(stop-v)/3.6)
        # The outer screen preserves a high north-facing crescent with brick
        # stabilisation at its ends. The inner ring is lower and more eroded.
        for depth in (0,10.4):
            p,yaw,r=radial(j,depth)
            intact=5<=j<49
            if not intact and not depth:
                for y in (1,6.45):
                    block(stone,p,-r+.56,y,0,1.93,1.72,.68+.027*(j%5))
                continue
            facing=stone if not depth or j%16<6 or 56<=j<62 else brick
            tiers=3 if not depth else 2+(1 if 52<=j<61 or 69<=j<78 else 0)
            radius=2.085 if not depth else 1.87
            for tier in range(tiers):
                bottom=tier*11.75
                spring=bottom+5.1-tier*.35
                cap=bottom+10.33
                if depth:
                    facing=brick if tier>0 and (j*4+3)%9>3 else stone
                    # Traces of transverse brick walls and worn imposts stand
                    # proud of the exposed inner piers on the southern arc.
                    if not intact:
                        block(brick,p,-r,-.26,bottom,.81+(j%4)*.14,.69,(spring-bottom)*.84)
                        stonework(p,yaw,-r,.36,spring-.35,(r-radius)*2+.39,1.58,.35,shade)
                        block(brick,p,-r,-.57,spring,.58,1.17,.62+(j%4)*.74)
                        for n in range(j%3+1):
                            stonework(p,yaw,-r+.37,-.032,spring+1+n*1.16,.27,.18,.32,0x4D3932)
                        for x in (-1,0,1):
                            stonework(p,yaw,1.12*x,.021,cap-.48,.26,.13,.33,0x704942)
                # Each passage has a curved soffit, two reveals, and daylight
                # through the opening. No opaque image spans a recess.
                for side in (-1,1):
                    x=radius*side
                    panel(facing,[p(u,0,z) for u,z in ((x,bottom),(side*r,bottom),(side*r,cap),(x,cap))],.43,2.7)
                    art.face((p(x,0,bottom),p(x,2.85,bottom),p(x,2.85,spring),p(x,0,spring)),
                             (lin(0xB39E89),lin(0x382F2C),lin(0x4B392C),lin(0xB39E89)))
                arcade(p,0,0,spring,radius,cap,2.85,.45,facing,0xDAC39C,10)
                for y0,y1,a,b,c in ((-.28,3,cap,.37,shade),(0,2.85,cap+.37,.62,0xB29477),
                                    (-.45,3.1,cap+.99,.43,crema)):
                    stonework(p,yaw,0,(y0+y1)/2,a,2*r+.09,y1-y0,b,c)
                if not depth:
                    column(p,yaw,-r,-.04,bottom,.466+.016*tier,10.33,0xE9D9C2)
                    stonework(p,yaw,0,-.08,spring+radius-.15,.52,.36,.88,cornice)
                    stonework(p,yaw,-r,.41,spring-.26,2*(r-radius)+.2,1.36,.29,crema)
            if depth:
                # Broken crest, ragged masonry ribs, and a second open walk
                # behind the arches instead of a flat slice of textured wall.
                upper=tiers*11.75
                block(brick,p,-r+.82,1.29,upper,1.71,2.42,1.14+(j*3%5)*.87)
                block(brick,p,-r+1.69,2.95,upper,3.11,2.6,.69+(j*3%5)*.54)
                block(brick,p,-r,6.7,0,1.81,8,upper-.39)
                # Taper the shadowed seating substructure inward. Keep the
                # axial tunnels open under the galleries.
                if j%20 not in (0,19):
                    for a,b,c in ((.15,10.6,0x6D4536),(10.6,17.2,0x80533F),(17.2,20.7,0x905E46)):
                        fade=a*.34
                        art.face((p(-r,12+fade,a),p(r,12+fade,a),p(r,12+b*.34,b),p(-r,12+b*.34,b)),(lin(c),)*4)
                art.face((p(-r,4,0),p(r,4,0),p(r,30,0),p(-r,30,0)),(lin(0x865D47),)*4)
                if j in (52,61,69,78):
                    block(brick,p,-r,1.38,23.5,1.06,2.79,11.75)
            else:
                # Attic with pilasters, alternating rectangular windows and
                # three corbels for the velarium masts over every bay.
                for x,y,w0,h,z in ((0,1,2*r,3.48,35.25),(0,1,2*r,5.16,41.85),
                                   (-r,-.13,.95,11.76,35.25)):
                    block(stone,p,x,y,z,w0,2 if y>0 else .4,h)
                if j%2: block(stone,p,0,1,38.73,2*r,2,3.12)
                else:
                    for sign in (-1,1):block(stone,p,sign*(r+.92)*.5,1,38.73,r-.92,2,3.12)
                for x in (-r*.62,0,r*.62):
                    stonework(p,yaw,x,-.61,44.05,.53,1.34,.74,cornice)
                    stonework(p,yaw,x,-.37,43.53,.51,.89,.52,shade)
                stonework(p,yaw,0,.66,47.01,2*r+.09,3.26,.57,crema)
                stonework(p,yaw,0,.63,47.58,2*r+.11,2.91,.79,cornice)
                if j in (5,48):
                    # Stern's broad buttress at one end and a cascade of
                    # stepped repairs at the other.
                    end=1 if j==48 else -1
                    for i in range(4):
                        block(brick,p,end*(r+.47+i*1.26),1.59,0,1.26,4.15,47-(11 if end<0 else 9.1)*i)
        if not intact:
            for i in range(12):
                x=w*(i/6-1)
                stonework(at,yaw,x,-1.04,0,.051,.051,1.66 if i%4 else 1.81,iron)
            for z in (.21,1.41):
                # Follow the arc on the fence instead of cutting across bays.
                art.face((at(-w,-1.04,z),at(w,-1.04,z),at(w,-1.04,z+.067),at(-w,-1.04,z+.067)),(lin(iron),)*4)

    # The avenue draws toward the valley. Terrace walls, mixed pine
    # heights and lower houses carry the street around the open piazza.
    for i in range(11):
        at,h=site(k,957+i*12,44)
        block(brick,at,0,0,-3.5,11.58,5.4,8.74)
        stonework(at,h,0,-.41,5.24,11.91,5.95,.59,crema)
        if i%3!=1:column(at,h,0,0,5.83,.78,9.72+(i%2)*.71,0xBFAD93)
    for d,x in ((1025,-26),(1128,-34),(1326,59),(1410,54),(1460,75)):
        at,h=site(k,d,x)
        for j in range(5):
            ramp=.62+math.sin(j*5+d)*.14
            taper(at,j*4,0,-2.12,ramp*2.1,ramp*3,10.3+j%3,0x32452B)
            taper(at,j*4,0,8.18+j%3,ramp*3,.071,5.4+.77*(j%2),0x465C39,True)

    # The near flights have individual treads. Raise the podium behind them so
    # the colonnade, flanking porticoes and central bronze are separate silhouettes.
    at,h=site(k,105,-45)
    def slab(x,y,z,w,d,t,c=crema):
        stonework(at,h,x,y,z,w,d,t,c)
    slab(0,-2,-1.3,91,46,1.53,cornice)
    slab(0,-19,6.3,77,3,16.2,0xAB926F)
    for j in range(19):
        slab(0,19.7-j*.57,.23+j*.266,37-.16*j,.64,.279,crema if j%2 else 0xF1E4D1)
    slab(0,-6.5,.2,68,31.9,5.1)
    slab(0,7.7,5.3,60,4.1,.42)
    for side in (-1,1):
        slab(25*side,13,.23,12,8.3,4.55)
        slab(25*side,13,4.78,12.6,8.7,.4)
        for j in range(9):
            slab(side*(17.65-j*.16),19.7-j*1.19,.28+j*.542,1.36,1.23,1.24,cornice)
        # Shallow entrance basins, water and stone scuppers.
        for r,z,a,c in ((4.62,.23,.76,shade),(4.79,.99,.21,crema),(4.51,1.2,.07,0x63ADAE),(1.4,1.27,.86,cornice)):
            taper(at,side*25,18,z,r,r,a,c,True,18)
        for j in range(11):
            slab(side*21,5.8-j*.56,5.3+j*.358,13,.61,.375)
    slab(0,-6.85,5.3,66,13.2,4.27)
    slab(0,-.16,9,68,2.95,.7,cornice)
    slab(0,-15,9.57,68,2.3,13,0x9E8060)
    for i in range(16):
        x=(i-7.5)*3.24
        y=-6.3+.0055*x*x
        column(at,h,x,y,9.57,.78,12.8)
        slab(x,y-1.9,22.37,3.29,6.12,1.9)
        slab(x,y-1.9,24.27,3.29,6.62,.43,cornice)
        slab(x,y+.75,24.7,1.32,1.1,.68)
        taper(at,x,y+.75,25.38,.41,.24,1.03,crema)
    for i in range(-10,11):
        panel(relief,[at(i*2.42+x,1.57,z) for x,z in ((-.94,6.42),(.94,6.42),(.94,8.82),(-.94,8.82))])
        slab(i*2.42,1.55,5.32,.46,.48,3.66,cornice)
    for side in (-1,1):
        x=side*32.8
        slab(x,-6,-1.26,14.7,19,11.86)
        for offset in (-5.8,5.8):
            slab(x+offset,3.65,.14,1.53,1.58,10.48)
            slab(x+offset,3.65,10.13,2.04,1.98,.47,cornice)
        panel(relief,[at(x+d,3.7,z) for d,z in ((-4,2.36),(4,2.36),(4,8.8),(-4,8.8))])
        slab(x,-6,10.6,15.5,19.7,.77,cornice)
        slab(x,-11,11.37,14,7.6,14.08,0x958166)
        for j in range(5):
            column(at,h,x+(j-2)*3.04,2.1,11.37,.81,14.08)
        for j in range(3):
            column(at,h,x+side*6.08,-1.03-j*3,11.37,.81,14.08)
        for z,w,d,t,c in ((25.45,15.4,20,1.44,crema),(26.89,16,20.4,.47,cornice),(27.36,14.6,19,1.33,crema),(28.69,15.66,20,.54,crema)):
            slab(x,-6,z,w,d,t,c)
        # Only the roof sculptures use the authored cutout, never a second false staircase.
        u=.222 if side==-1 else .778
        for v,x0 in ((2.9,x),(-1.6,x+.22)):
            picture(monument,[at(x0+a-side*.8,v,z) for a,z in ((-5.7,29.05),(5.7,29.05),(5.7,34.6),(-5.7,34.6))],
                    ((u-.081,.866),(u+.081,.866),(u+.081,1),(u-.081,1)))
        for z,w,t,c in ((.23,3,.7,shade),(.93,2.58,1.37,crema),(2.3,2.78,.42,cornice)):
            slab(side*33.4,17,z,w,w,t,c)
        taper(at,side*33.4,17,2.72,.23,.13,17.6,iron)
        taper(at,side*33.4,17,20.32,.41,.02,1.02,0xDCB161)
    for z,w,d,t,c in ((5.72,12,5.1,.77,crema),(6.49,10,4.55,4.6,0x887564),(11.09,11,5,.5,cornice)):
        slab(0,6.9,z,w,d,t,c)
    panel(relief,[at(x,9.2,z) for x,z in ((-4.75,6.75),(4.75,6.75),(4.75,10.94),(-4.75,10.94))])
    panel(horse,[at(x,7.45,z) for x,z in ((-5.6,11.51),(5.6,11.51),(5.6,21.77),(-5.6,21.77))])

    # Level the promenade under the performance loop all the way to the
    # stairs. The curb and the loop share exactly the same grade.
    for d in range(45,164):
        corners=[pos(t,-v,.229) for t,v in ((d,11.8),(d+1,11.8),(d+1,26),(d,26))]
        art.face(corners,(lin(0xC2AC92),)*4)
        if d%3==0:
            at,h=site(k,d,-17.9)
            taper(at,0,0,.23,.18,.17,.63,cornice,True,7)
    # Trajan's Market. Eleven rooms follow the retaining curve. Recess the
    # shop texture behind the archways and leave a public terrace above.
    mx,my=542,39
    for j in range(11):
        a=math.pi*(j+.5)/11
        def bay(x,y,z):
            return mx+(45+y)*math.cos(a)-x*math.sin(a),my+(45+y)*math.sin(a)+x*math.cos(a),19.89+z
        yaw=a+math.pi/2
        def lintel(x,y,z,w,d,t,c):
            stonework(bay,yaw,x,y,z,w,d,t,c)
        block(brick,bay,0,8,-3.7,14.8,8.5,20.7)
        for x in (-4.42,4.42):
            block(brick,bay,x,1.4,-3.67,4.27,3.27,10.09)
        for x in (-2.52,2.52):
            lintel(x,-.28,.15,.48,.44,5.75,cornice)
        lintel(0,1.4,5.86,6,4.06,.64,cornice)
        picture(market,[bay(x,.37,z) for x,z in ((-3.9,-.16),(3.9,-.16),(3.9,6.2),(-3.9,6.2))],
                ((.375,0),(.625,0),(.625,.424),(.375,.424)))
        for j0 in (-1,0,1):
            x=j0*4.19
            lintel(x,.53,6.72,2.5,.25,5.64,0x42251A)
            for sign in (-1,1):
                block(brick,bay,x+sign*1.64,1.52,6.51,.98,3.38,6.92)
                lintel(x+sign*1.53,-.26,6.51,.35,.53,5.51,0xBD7E58)
                lintel(x+sign*1.53,-.29,10.58,.53,.57,.29,0xF2C9A5)
            arcade(bay,x,-.17,10.5,1.15,13.45,2.95,.32,brick,0xE4A275,8)
        for z in (6.22,13.41):
            lintel(0,1.61,z,13.11,4.46,.36,0xD3966B)
            lintel(0,1.61,z+.36,13.19,4.78,.18,0xFFCC99)
        for x in (-5,-2.5,0,2.5,5):
            lintel(x,2.89,14.49,1.46,.28,1.88,0x62413B)
        block(brick,bay,0,3.66,17,13.55,1.58,.57)
        if j in (1,2,5,6,7,10):
            block(brick,bay,0,10,17,15,6,3+(j*7)%4)
    # A slight batter and lean distinguish the Torre delle Milizie.
    for n,(base,w,d,height1) in enumerate(((0,14.6,12,34.5),(34.5,11.2,9.6,12.4),(46.9,9.9,8.4,2.4))):
        def tower(x,y,z):return (600+x+z*.019,96+y,16+z)
        block(brick,tower,0,0,base,w,d,height1)
        block(brick,tower,0,0,base+height1,w+.65,d+.52,.37)
        for x in (-.3*w,0,.3*w):
            for z in range(int(base)+3,int(base+height1)-1,6):
                stonework(tower,0,x,-d*.5-.03,z,.62,.21,1.34,0x382B2C)
    # Reconstructed grey and pale shafts of Basilica Ulpia, and the
    # spiral band on the separate column. Do not span the centre view.
    tr,yaw=site(k,488,32)
    stonework(tr,yaw,0,0,-6,6.3,6.3,6.5,cornice)
    column(tr,yaw,0,0,.5,1.72,31.43,0xE9D4AD)
    for z in range(23):
        def edge(j,v):
            angle=j*math.tau/14
            r=1.75-.29*(z+j/14)/23
            return tr(r*math.cos(angle),r*math.sin(angle),2.43+(z+j/14)*1.114+v)
        for j in range(14):
            art.face((edge(j,0),edge(j+1,0),edge(j+1,.22),edge(j,.22)),(lin(0xAA886C),)*4)
    for z,r,q,c in ((31.94,1.47,2.35,crema),(34.29,.89,1.02,cornice),(35.31,.52,2.63,0x496455),(37.94,.33,.58,0x384F48)):
        taper(tr,0,0,z,r,r*.86,q,c,True)
    tr,yaw=site(k,587,31)
    for row,cnt,z,r,t,c in ((0,4,-4.5,.88,13.8,0xACADB0),(1,3,11.3,.68,9.7,crema)):
        for j in range(cnt):
            column(tr,yaw,(j-1.5)*5.75,0,z,r,t,c)
    for z,w,d,t,c in ((9.3,20.35,3.13,.58,shade),(9.88,19.75,2.6,.89,cornice),(10.77,20.38,3.1,.53,crema)):
        stonework(tr,yaw,0,0,z,w,d,t,c)
    for side in (-1,1):
        for d in range(230,953,19):
            if 467<d<617 and side==1:continue
            at,h=site(k,d,side*(31+7*math.sin(d/61)))
            z=k.height_at(*at(0,0)[:2])-height(d)-.6
            tall=k.rng.uniform(1.6,10.7)
            stonework(at,h,0,0,z,2.87,2.87,1.37,cornice)
            if tall>7:column(at,h,0,0,z+1.37,.83,tall,0xD6C2A6)
            else:taper(at,0,0,z+1.37,.88,.77,tall,0xD2B890,True)
            for i in range(3):
                stonework(at,h,5.7+i,(i-1)*3.2,z,k.rng.uniform(2.4,6),2.77,k.rng.uniform(1.94,3.21),shade)
            block(brick,at,0,side*16,z-2.1,7+k.rng.random()*8,2,4+k.rng.random()*5)
            if 442<d<650 and side>0:continue
            block(brick,at,2.1,side*33,z-3.3,16,6.5,k.rng.uniform(8.1,13.84))
    # Coloured stucco, pale limestone and rooflines on the far side of the dig.
    for d in range(274,775,19):
        at,h=site(k,d,145)
        front=k.rng.uniform(20,28)
        high=k.rng.uniform(21,32)
        stonework(at,h,0,0,-5,front,16,high+5,0xC2865B)
        panel(palazzi,[at(x,-8.11,z) for x,z in ((-front/2,0),(front/2,0),(front/2,high),(-front/2,high))])
        art.roof(at(0,0,high),front,16,1.82,h,lin(0x9D5234))

    # A low stone parapet and wrought iron rail on either side of the dig.
    for side in (-1,1):
        for d in range(149,995,6):
            at,h=site(k,d,side*12.38)
            stonework(at,h,0,0,-1.17,6.07,.73,1.82,shade)
            stonework(at,h,0,0,.65,6.07,.86,.13,cornice)
            for j in range(12):
                stonework(at,h,j*.5-3,0,.77,.071,.081,.68,iron)
            for z in (.88,1.38):
                stonework(at,h,0,0,z,6.07,.11,.073,iron)
            if d%18==5:
                stonework(at,h,0,0,.72,.42,.5,.87,cornice)
                stonework(at,h,0,0,1.59,.62,.67,.17,crema)
        for d in range(12,1068,51):
            if (side>0 and 480<d<540) or (side<0 and d<144):continue
            at,h=site(k,d,side*10.94)
            for z,r0,r1,q,c in ((.23,.34,.29,.7,iron),(.93,.26,.18,.41,iron),(1.34,.123,.081,6.59,iron),(7.93,.14,.017,.57,iron)):
                taper(at,0,0,z,r0,r1,q,c,False,7)
            for end in (-1,1):
                stonework(at,h,end*.55,0,7.74,1.15,.085,.106,iron)
                for i in range(7):
                    def curve(j,z):
                        t=j*.22
                        return at(end*(.083+.92*math.sin(t)),0,6.67+1.03*(1-math.cos(t))+z)
                    art.face((curve(i,0),curve(i+1,0),curve(i+1,.14),curve(i,.14)),(lin(iron),)*4)
                for z,r0,r1,t,c in ((7.45,.071,.041,.34,iron),(7.18,.39,.084,.27,iron),(6.99,.25,.31,.19,0xFFE4A3)):
                    taper(at,end*1.12,0,z,r0,r1,t,c,True,7)
        for d in (35,59,138,166,229,303,398,463,560,637,685,796,852,928,989,1028):
            at,h=site(k,d,side*10.55)
            taper(at,0,0,.23,.56,.82,.86,cornice,True)
            taper(at,0,0,1.08,.88,.88,.17,crema,True)
            taper(at,0,0,1.24,.12,.1,.57,0x463628)
            taper(at,0,0,1.69,.27,.93,.6,0x44612C)
            taper(at,0,0,2.29,.93,.74,.77,0x5C7738)
            taper(at,0,0,3.06,.74,.17,.38,0x7A8F44,True)
    # A dark tessellated road framed with pale gutters and basalt walking slabs.
    for d in range(0,1024,4):
        for side in (-1,1):
            for y,z,w,t,c in ((7.48,.103,.31,.158,crema),(7.98,.227,.55,.014,0x917F70),(11.93,.03,.35,.23,crema)):
                corners=[pos(dd,side*yy,z+t) for dd,yy in ((d,y-w*.5),(d+4,y-w*.5),(d+4,y+w*.5),(d,y+w*.5))]
                art.face(corners,(lin(c),)*4)
        if d in (24,196,616):
            for i in range(15):
                at,h=site(k,d,i-7)
                stonework(at,h,0,0,.128,3.69,.56,.012,0xF4EFE3)

    # Warm rendered palazzi, roof terraces and church domes enclose the city beyond the ruins.
    for first,last,side,step,setback in ((-70,240,1,24,29),(273,918,-1,34,85),(1232,1610,1,29,68),(1680,2460,1,39,54),(2750,4550,-1,49,38),(4200,4910,1,41,39)):
        for d in range(first,last,step):
            near,h0=site(k,d,side*(setback+k.rng.uniform(-3,4)))
            w=step*k.rng.uniform(.73,.97);high=k.rng.uniform(12,22);depth=k.rng.uniform(10.5,14)
            art.box(near(0,0,-1.1),(w,depth,high+1.1),h0,lin(k.rng.choice((0xCC9D70,0xC99D77,0xD1AB87))))
            v=-side*(depth/2+.05)
            panel(palazzi,[near(x,v,z) for x,z in ((-w/2,0),(w/2,0),(w/2,high),(-w/2,high))])
            art.roof(near(0,0,high),w+.48,depth+.74,1.9,h0,lin(0xAB755F))
            for end in (-1,1):
                for z in range(2,int(high)-2,4):
                    for y in (-depth*.27,depth*.18):art.box(near(end*(w/2+.05),y,z),(.1,1.1,2.0),h0,lin(0x786C5E))
    for d,side in ((1321,101),(670,-89),(404,84),(454,92),(2350,86),(3490,-97)):
        near,h0=site(k,d,side);rc=lin(0xAC8066);pale=lin(0xD4BD99)
        art.box(near(0,0,0),(19,17,14.5),h0,pale)
        for z,r1,r2,hi in ((14,8.4,8.4,4.5),(18.5,8.4,7.7,3.2),(21.7,7.7,5.4,3.3),(25,5.4,2.2,2.3),(27.3,2.2,1.3,2.1)):
            art.tube(near(0,0,z),r1,r2,hi,rc,rc,18)
        art.tube(near(0,0,29.4),1.3,.15,2.3,pale,pale,10)
    # Arch of Constantine, three through passages and four detached Corinthian columns on each face.
    at,h=site(k,1386,17.5)
    for u,w in ((-11.1,2.7),(-4.9,2.5),(4.9,2.5),(11.1,2.7)):
        block(stone,at,u,0,-.4,w,6.9,14.1)
    for mid,span,spring in ((0,3.68,6.6),(-8,1.94,4.2),(8,1.94,4.2)):
        for j in range(16):
            a=j*math.pi/16;b=(j+1)*math.pi/16
            x,u=mid+span*math.cos(a),mid+span*math.cos(b);z,w=spring+span*math.sin(a),spring+span*math.sin(b)
            for v in (-3.46,3.46):panel(stone,[at(x,v,z),at(u,v,w),at(u,v,14),at(x,v,14)],.40,1.35)
            art.face((at(x,-3.46,z),at(u,-3.46,w),at(u,3.46,w),at(x,3.46,z)),(lin(0xB4A88C),)*4)
    block(stone,at,0,0,13.6,25.4,7.6,3.3)
    for side in (-1,1):
        for u in (-11,-5,5,11):
            block(stone,at,u,side*4.0,-.12,1.6,1.7,2.1)
            art.tube(at(u,side*4,1.95),.48,.40,8.6,lin(0xBFAF91),lin(0xD3C3A6),12)
            block(stone,at,u,side*4,10.55,1.5,1.54,.7)
            panel(relief,[at(u+x,side*3.82,z) for x,z in ((-1.25,14.1),(1.25,14.1),(1.25,16.4),(-1.25,16.4))])
    # Palatine brick remains, broken buttresses and the tree-lined public avenue.
    for d in range(1720,2490,31):
        at,h=site(k,d,-k.rng.uniform(28,51));block(brick,at,0,0,0,22,3.4,k.rng.uniform(3.8,9.2))
        block(brick,at,8,-2.8,0,3,5.8,k.rng.uniform(3.1,6.8))
    def sprite(mesh,at,index,w,h,cols,rows,turn):
        dx=w*math.cos(turn)*.5;dy=w*math.sin(turn)*.5
        u=index%cols/cols;v=1-(index//cols+1)/rows
        picture(mesh,[at(-dx,-dy,0),at(dx,dy,0),at(dx,dy,h),at(-dx,-dy,h)],
                ((u+.003,v+.003),(u+1/cols-.003,v+.003),(u+1/cols-.003,v+1/rows-.003),(u+.003,v+1/rows-.003)))
    # Umbrella pines frame the approach. Keep the centre open along the
    # southern face so the exposed tiers remain visible from the saddle.
    for side in (-1,1):
        for d in range(860 if side<0 else 867,1317 if side<0 else 941,26):
            at,yaw=site(k,d,side*(13.9+1.21*math.cos(d)))
            w=16+3.1*math.sin(d*.221)
            sprite(trees,lambda x,y,z:at(x,y,z-1.26),0 if d%3 else 2,w,19+2*math.cos(d),3,1,1.47)
        for d in range(967,1430,27):
            if side>0:continue
            at,yaw=site(k,d,-34-4*math.cos(d))
            block(brick,at,0,0,-2.8,26.2,7.4,10.4+6.3*math.sin(d))
            for x in (-9,-4,1,7):
                block(brick,at,x,4.06,-2.9,2.3,1.17,8.84+4*math.sin(d+x))
            sprite(trees,lambda x,y,z:at(x,8.3+y,z-1.55),d%3,18,22.3,3,1,1.34)
        for d in range(934 if side<0 else 938,1290,31):
            if abs(d-1169)<6 or (side>0 and 1169<d<1235):continue
            at,yaw=site(k,d,side*(9.85+.58*math.sin(d)))
            sprite(people,lambda x,y,z:at(x,y,z+.224),d%3,3.47,1.98,3,1,1.16+math.sin(d)*.38)
    for d,lane in ((1058,-26),(1102,-34),(1110,-28),(1274,36),(1285,31),(1299,34),(1303,54),(1320,57),(1342,45),(1347,55)):
        at,yaw=site(k,d,lane)
        sprite(trees,lambda x,y,z:at(x,y,z-1.44),d%3,16.4,19.1+d%4,3,1,1.4)
    for d,lane in ((924,-8.7),(953,8.8),(1173,9.56),(1177,10.1),(1184,11.2),(1196,8.8),(1216,9.9)):
        at,yaw=site(k,d,lane)
        sprite(people,lambda x,y,z:at(x,y,z+.224),d%3,3.41,1.92,3,1,1.4 if d<1000 else 2.16)
    # Nasoni, the squat iron drinking fountains on Roman pavements.
    for d,side in ((918,1),(945,-1),(1167,1),(1181,-1)):
        at,yaw=site(k,d,side*8.51)
        for z,r0,r1,h,c in ((.23,.23,.2,.14,iron),(.37,.161,.14,.82,0x435053),(1.19,.17,.164,.08,iron),
                            (1.27,.152,.078,.12,0x435053),(1.39,.074,.041,.064,iron)):
            taper(at,0,0,z,r0,r1,h,c,True,12)
        stonework(at,yaw,-.23,0,.96,.22,.056,.059,0xBA905A)
        taper(at,-.316,0,.9,.028,.027,.092,0xBA905A)
        taper(at,-.316,0,.245,.014,.009,.66,0x97CBD4)
        stonework(at,yaw,-.41,0,.23,.46,.32,.016,iron)
        for i in range(8):stonework(at,yaw,-.578+i*.052,0,.246,.017,.32,.008,0x8C8174)
    for d,side,w in ((44,-49,18),(53,-46,16),(145,-50,21),(155,-51,17),(167,-36,14),
                     (487,78,18),(493,69,15),(502,87,17),(590,62,15),(575,104,17),
                     (596,118,15),(615,51,21),(562,118,24),(622,42,14),(511,111,25)):
        at,h=site(k,d,side)
        sprite(trees,at,0 if d%2 else 2,w,w*1.09,3,1,1.18 if d<370 else 1.49)
    for d,side,turn in ((74,-19.7,.19),(83,-19.4,.63),(112,-20,.32),(131,-18.7,.8),
                        (513,10.3,-.78),(535,10.5,-.3),(542,10.7,-.68),(551,10.9,-.38)):
        at,h=site(k,d,side)
        sprite(people,lambda x,y,z:at(x,y,z+.224),d%2,3.35,1.92,3,1,turn)
    for side in (-1,1):
        for d in range(150,int(LAP),27):
            if 445<d<609 or 830<d<1500:continue
            if (950<d<1500 or 280<d<780 and side==1) and k.rng.random()<.86:continue
            at,h=site(k,d,side*k.rng.uniform(12,18));height0=k.rng.uniform(11,18);width=height0*k.rng.uniform(.71,1.11)
            j=k.rng.randrange(3);angle=k.rng.uniform(.6,1.4)
            for rot in (angle,angle+math.pi/2):sprite(trees,at,j,width,height0,3,1,rot)
        for d in range(25,1590,7):
            if d<170 or 480<d<570 or 850<d<1500 or k.rng.random()<.6:continue
            at,h=site(k,d+k.rng.uniform(-1.5,1.5),side*k.rng.uniform(8.3,12))
            sprite(people,at,k.rng.randrange(3),k.rng.uniform(2.7,4.5),k.rng.uniform(1.69,2.05),3,1,k.rng.uniform(.55,1.5))
    return {'efforts':0}


THEME={'lay':route,'land_builder':land,'road_builder':road,'terrain':{'sea':False},'road_half_width':6.2,
       'land':{'mid':0xB2A582},'sky':[0xFFBF7E,0xFFE0AB,0xA2C8E7,0x4798CC,0x2267AF],
       'haze':0xEFCEAB,'light':[0xFFDBA3,2.35],'fill':[0xD6DDEA,0xA98370],
       'sun_altitude':.34,'sun_azimuth':2.2,'sun_radius':125}
