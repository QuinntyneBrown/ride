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
        arena=(1-smooth(219,273,abs(x-959)))*(1-smooth(35,62,abs(y+967)))
        return z-6*forum+25*hill-8.6*arena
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
        block(brick,at,0,0,-3.5,11.58,5.4,6.34)
        stonework(at,h,0,-.41,2.84,11.91,5.95,.59,crema)
        if i%3!=1:column(at,h,0,0,3.43,.78,9.72+(i%2)*.71,0xBFAD93)
    for d,x in ((1025,-26),(1128,-34),(1326,59),(1459,58)):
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
            picture(monument,[at(x0+a-side*.8,v,z) for a,z in ((-5.7,29.05),(5.7,29.05),(5.7,33.94),(-5.7,33.94))],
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
        for d in (*range(12,1068,51),*(1342,1406,1442,1478),*(1979,2017,2055,2093,2131,2169,2231,2273,2316,2352,2391)):
            if (side>0 and 480<d<540) or (side<0 and d<144) or (side>0 and d==2231):continue
            at,h=site(k,d,side*(10.94 if d<1150 else 7.12))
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
    for first,last,side,step,setback in ((-70,240,1,24,29),(273,918,-1,34,85),(1232,1610,1,29,68),(1680,2070,1,39,54),(2360,3150,1,44,46),(3160,3550,1,38,77),(3400,4550,-1,49,38),(4305,4910,1,41,39)):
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
    # Arch of Constantine. Rotate the monument partly toward riders coming
    # round the bend. Four piers leave 6.50 and 3.36 m clear openings.
    square,h=site(k,1393,23.6)
    angle=-.651
    yaw=h+angle
    def gate(x,y,z):
        return square(x*math.cos(angle)-y*math.sin(angle),x*math.sin(angle)+y*math.cos(angle),z)
    def bar(x,y,z,w,d,t,c):
        stonework(gate,yaw,x,y,z,w,d,t,c)
    bar(0,0,-2.26,28.1,12.55,2.36,0xCBBCAA)
    for x0,x1 in ((-12.85,-9.68),(-6.32,-3.25),(3.25,6.32),(9.68,12.85)):
        center=.5*(x0+x1)
        block(stone,gate,center,0,.10,x1-x0,7.4,14.16)
        bar(center,0,.12,x1-x0+.17,7.61,.38,cornice)
    for mid,r,spring in ((0,3.25,8.35),(-8,1.68,5.72),(8,1.68,5.72)):
        for side in (-1,1):
            arcade(gate,mid,side*3.7,spring,r,14.26,-side*3.7,.44 if not mid else .53,stone,0xE2D6BE,16)
    for z,w,d,t,c in ((14.26,26.28,7.85,.38,cornice),(14.64,26.04,7.68,.78,shade),
                      (15.42,26.8,8.32,.48,crema),(20.28,26.06,7.88,.33,cornice),(20.61,26.49,8.17,.49,crema)):
        bar(0,0,z,w,d,t,c)
    block(stone,gate,0,0,15.9,25.57,7.4,4.38)
    def roundel(x,y,z,r,c,side):
        for j in range(20):
            def edge(i):
                return gate(x+r*math.cos(i*math.pi/10),y*side,z+r*math.sin(i*math.pi/10))
            art.face((edge(j),edge(j+1),gate(x,y*side,z)),(lin(c),)*3)
    for side in (-1,1):
        # A shallow inscription field with fractured rows between the
        # portrait panels. The narrow red soffits are porphyry.
        bar(0,side*3.71,16.34,8.34,.14,3.5,shade)
        bar(0,side*3.81,16.49,8.05,.12,3.19,0xEADFC7)
        for j in range(9):
            for i in range(9):
                bar((i-4)*.763,side*3.886,16.93+j*.28,.521+.051*((j+2*i)%4),.037,.084,0x948474)
        for sign in (-1,1):
            x=8*sign
            bar(x,3.746*side,9.44,5.42,.119,3.12,0x88453A)
            for end in (-1,1):
                xx=x+end*1.24
                for v,r,c in ((3.844,1.13,0xA99177),(3.88,1.056,crema),(3.907,.927,0xC6B59E)):
                    roundel(xx,v,10.99,r,c,side)
                # The portrait relief has its own circular field.
                roundel(xx-.05,3.942,11.24,.307,0xFAE6C5,side)
                roundel(xx+.08,3.959,10.77,.407,0xDAC39F,side)
                for offset in (.58,-.58):
                    bar(xx+offset,side*3.942,10.69,.159,.083,.63,0xE7D7BC)
                panel(relief,[gate(xx+u,side*3.824,z) for u,z in ((-1.08,16.41),(1.08,16.41),(1.08,19.87),(-1.08,19.87))])
            for z in (8.42,12.92):
                bar(x,3.817*side,z,5.21,.26,.23,crema)
            for i in range(3):
                panel(relief,[gate(x+u+(i-1)*1.645,side*3.78,z) for u,z in ((-.812,8.71),(.812,8.71),(.812,9.39),(-.812,9.39))])
        for x in (-11.26,-4.78,4.78,11.26):
            y=4.91*side
            block(stone,gate,x,y,.10,1.84,2.39,2.38)
            panel(relief,[gate(x+u,6.13*side,z) for u,z in ((-.75,.48),(.75,.48),(.75,2.17),(-.75,2.17))])
            bar(x,y,2.48,2.06,2.48,.35,cornice)
            column(gate,yaw,x,y,2.83,.531,11.43,0xE8C485)
            for z,w,t,c in ((14.26,2.11,.38,cornice),(14.64,1.92,.78,shade),(15.42,2.49,.48,crema)):
                bar(x,y,z,w,2.42,t,c)
            # Four draped, slightly bowed figures on each attic face.
            bar(x,y,15.9,1.52,1.58,.46,crema)
            for z,r0,r1,t,c in ((16.36,.644,.403,1.74,0x927455),(18.1,.37,.616,.91,0xAA957D),
                                 (19.01,.604,.287,.31,shade),(19.32,.309,.362,.456,0xB49D76),
                                 (19.776,.39,.133,.39,shade)):
                taper(gate,x,y+side*(.11 if z>19.31 else 0),z,r0,r1,t,c,True,8)
            for n in range(-2,3):
                taper(gate,x+n*.19,y+.38*side,16.38,.106,.05,1.83,0xAA987A)
            bar(x,y+side*.473,18.21,.948,.258,.29,0xE2CFAD)
    for d in range(1344,1441,2):
        at,h=site(k,d,11.64)
        taper(at,0,0,-.64,.17,.14,1.49,shade,True,9)
        taper(at,0,0,.85,.152,.072,.127,cornice,True,9)
        stonework(at,h,0,0,.58,2.09,.052,.058,iron)

    # Via di San Gregorio. The two-way GRAB path has its own warm surface,
    # paving stripes, small white cycle symbols and planted verge.
    for d in range(1510,2400,3):
        for a,b,z,c in ((10.91,14.22,.202,0xD48559),(14.09,14.22,.226,0xE4D9B7),
                       (10.91,11.04,.226,0xE4D9B7),(14.26,16.94,.198,0x7C823A)):
            art.face(tuple(pos(t,-v,z) for t,v in ((d,b),(d+3,b),(d+3,a),(d,a))),(lin(c),)*4)
        if d%2==0:
            at,h=site(k,d,-12.72)
            stonework(at,h,.82,0,.218,1.58,.095,.023,crema)
    for d in range(1534,2398,25):
        at,h=site(k,d,-11.82)
        for x in (-.62,.62):
            for i in range(11):
                def arc(j,r):
                    t=j*math.tau/11
                    return at(x+math.cos(t)*r,math.sin(t)*r,.227)
                art.face((arc(i,.324),arc(i+1,.324),arc(i+1,.24),arc(i,.24)),(lin(crema),)*4)
        for x,y,w in ((0,.14,1.23),(-.38,.325,.31),(.43,.31,.27)):
            stonework(at,h,x,y,.236,w,.086,.009,crema)
        for x in (-.38,.43):stonework(at,h,x,.179,.236,.082,.32,.009,crema)
    # Worn arches and buttresses of the aqueduct. Lay every section along
    # the road normal so that the path stays clear around the tight curve.
    for j,d in enumerate(range(2044,2273,9)):
        if j in (2,6,7,17,23):continue
        at,h=site(k,d,-18.14)
        def span(x,y,z):
            return pos(d+x,-17.15-y,z)
        spring=6.41
        end=11.87+(j*7%3)*.41
        for x in (-3.77,3.77):
            block(brick,span,x,1.38,-2.28,1.46,2.76,end+2.28)
            stonework(at,h,x,1.04,-.78,1.93,.87,3.41,0xAC6A48)
            stonework(at,h,x,1.09,spring-.42,1.88,.72,.37,shade)
        arcade(span,0,0,spring,3.04,end,2.76,.51,brick,0xCF8151,14)
        for z,w,t,c in ((9.88,9.08,.34,0xCA915D),(10.22,8.99,.19,0xF1BC8D),(11.24,8.95,.12,0xEFB285)):
            stonework(at,h,0,-.41,z,w,3.04,t,c)
        block(brick,at,-.84,-.42,end-.44,7.1,2.91,.71+(j%5)*.24)
        block(brick,at,-2.35,-.36,end+.07,4.04,2.79,.81+(j%3)*.42)
        for i in range(j%5+1):
            taper(at,-3.5+i*.39,1.28,end+.11-i*.37,.42,.68,.83,0x586328,True,7)
    for d in range(1540,2390,5):
        at,h=site(k,d,-14.77)
        stonework(at,h,0,0,.12,5.04,.27,.28,0xE1CFA0)
        for j in range(5):
            taper(at,j-.97,-.6,.03,.19,.41,.33,0x587029)
            taper(at,j-.97,-.6,.36,.41,.086,.24,0x7D9138,True)
            taper(at,j-.91,-.72,.43,.047,.19,.19,0xCD552E if (d+j)%3 else 0xE7A242,True,6)
    # A raised service loop east of the race. Shared parameters with the
    # ride-clock traffic. Its gradient is constant along world north/south.
    def oval(t,r):
        z=929+(34.5+r)*math.sin(t)
        return (1575+(14.5+r)*math.cos(t),-z,32.51+.017*(z-929))
    for j in range(120):
        a=j*math.tau/120;b=(j+1)*math.tau/120
        for lo,hi,c in ((-4.31,-3.86,crema),(-3.86,3.86,0x675D59),(3.86,4.31,cornice)):
            art.face((oval(a,lo),oval(b,lo),oval(b,hi),oval(a,hi)),(lin(c),)*4)
        if j%4==0:
            art.face(tuple((x,y,z+.01) for x,y,z in (oval(a,-.073),oval(b,-.073),oval(b,.073),oval(a,.073))),(lin(crema),)*4)
        for r in (-4.31,4.31):
            x,y,z=oval(a,r);u,v,w=oval(b,r)
            art.face(((x,y,z),(u,v,w),(u,v,w-2.4),(x,y,z-2.4)),(lin(0xA78A67),)*4)
    # Three entrance arches and doubled pilasters above the wide stone
    # staircase of San Gregorio al Celio.
    yaw=3.57
    def church(x,y,z):
        return 1573+x*math.cos(yaw)-y*math.sin(yaw),-995+x*math.sin(yaw)+y*math.cos(yaw),34.1+z
    for j in range(22):
        stonework(church,yaw,0,-17.6+j*.53,-2.2,30.1,.54,2.3+j*.278,cornice)
        stonework(church,yaw,0,-17.84+j*.53,.111+j*.278,29.4,.073,.049,shade)
        for side in (-1,1):stonework(church,yaw,side*14.5,-17.6+j*.53,.08+j*.278,.91,.54,1.13,crema)
    stonework(church,yaw,0,1.33,-1.54,32,15.25,7.53,crema)
    block(stone,church,0,4.48,5.99,26.35,11.12,19.45)
    for x in (-8,0,8):
        stonework(church,yaw,x,-1.11,6.03,4.9,.14,7.47,0x492F25)
        arcade(church,x,-3.8,11.28,2.12,15.4,2.76,.32,stone,crema,10)
        for z,w,h0 in ((18.1,3.04,5.18),(17.7,4.24,.42),(23.28,4.03,.32)):
            stonework(church,yaw,x,-3.18,z,w,1.81,h0,0x423E39 if z==18.1 else crema)
    block(stone,church,0,-2.41,15.4,26.3,2.74,9.94)
    for x in (-12,-4,4,12):
        block(stone,church,x,-2.44,5.99,3.76,2.83,9.41)
        for u in (x-.69,x+.69):
            for z0,t in ((5.99,9.41),(16.12,9.33)):column(church,yaw,u,-3.86,z0,.462,t)
    for z0 in (15.4,25.45):stonework(church,yaw,0,-1.79,z0,27.6,6.55,.72,crema)
    art.face((church(-13.6,-4.8,26.17),church(13.6,-4.8,26.17),church(0,-4.8,31.74)),(lin(crema),)*3)
    art.face((church(-10,-4.9,26.77),church(10,-4.9,26.77),church(0,-4.9,30.84)),(lin(shade),)*3)
    stonework(church,yaw,0,-4.37,30.93,.28,.37,3.62,0x846638)
    stonework(church,yaw,0,-4.37,33.49,2.16,.37,.28,0x846638)
    # Cypress garden and ochre façades behind the service loop. Set
    # these back beyond the outside kerb and leave a glimpse of the hill.
    def regia(x,y,z):return (x,y,33+z)
    for i in range(10):
        xx=1525+i*18
        yy=-1026-12*math.cos(i)
        high=13.36+(i*7)%9
        stonework(regia,0,xx,yy,-2,18.2,12.1,high+2,0xBB8056)
        art.roof(regia(xx,yy,high),18.39,12.36,2.01,0,lin(0x8F5136))
        for j in range(5):
            for z in range(2,int(high)-2,4):
                x=xx-6.9+j*3.41
                stonework(regia,0,x,yy+6.1,z,1.48,.22,2.37,0x594632)
                stonework(regia,0,x,yy+6.22,z-.17,1.97,.46,.23,crema)
    for j in range(8):
        atx=1607+math.sin(j)*2.87
        yy=-997+17.3*j
        high=12.49+(j%4)*3.17
        stonework(regia,0,atx,yy,-4,11.2,17.43,high+4,0xCAA678)
        panel(palazzi,[regia(atx-5.66,yy+y,z) for y,z in ((-8.43,0),(8.43,0),(8.43,high),(-8.43,high))])
        art.roof(regia(atx,yy,high),11.46,17.51,1.89,0,lin(0xAB6354))
    for j in range(7):
        yy=-962+9*j
        taper(regia,1576,yy,-2,.214,.126,4.33,0x512E25)
        for n in range(4):
            taper(regia,1576,yy,1.71+1.44*n,.79-.081*n,1.24-.177*n,1.72,0x405422+n*0x060604,True,10)
        taper(regia,1576,yy,7.54,.64,.066,2.81,0x566536,True,9)
    for j in range(14):
        stonework(regia,0,1524+j*5.32,-1015,-1.96,5.18,3.12,4.62+(j*7)%3,0x546536)
    for j in range(13):
        stonework(regia,0,1599,-996+j*7.81,-3.97,4.53,7.9,6.3+math.sin(j*.68),0x567132)


    # Low railings at each verge keep the side traffic legible through
    # the turn. The iron bars sit on a shallow cut stone footing.
    for d in range(2160,2267,3):
        at,h=site(k,d,10.73)
        stonework(at,h,0,0,-.63,3.12,.32,.94,shade)
        stonework(at,h,0,0,.31,3.12,.41,.09,crema)
        for j in range(7):
            stonework(at,h,-1.5+j*3/7,0,.4,.036,.042,.48,iron)
        for z in (.51,.807):stonework(at,h,0,0,z,3.09,.067,.05,iron)
    # Curbside planters at the junctions.
    for d,v in ((1363,1),(1378,-1),(1394,-1),(1447,-1),(2194,1),(2236,-1),(2279,1)):
        at,h=site(k,d,v*8.29)
        for z,r0,r1,t,c in ((.23,.41,.57,.44,cornice),(.67,.67,.67,.12,crema),
                             (.79,.34,.64,.4,0x4A6635),(1.19,.66,.24,.26,0x537A42)):
            taper(at,0,0,z,r0,r1,t,c,True,9)
        for j in range(12):
            angle=j*2.399963
            r=math.sqrt(j/12)*.54
            taper(at,r*math.cos(angle),r*math.sin(angle),1.29,.029,.123,.24-.11*r,0xC53D24 if j%3 else 0xFED04D,True,6)
    for d in range(1288,1450,3):
        at,h=site(k,d,12.42)
        stonework(at,h,0,0,-.27,3.04,.61,.48,cornice)
        if 1364<=d<1412: continue
        for i in range(2):
            taper(at,i*1.44,0,.17,.53,.77,.64,0x38502B,True)
            taper(at,i*1.44,0,.81,.77,.34,.49,0x5E7334,True)
    # The return leg. Follow the length of the grass hollow of the Circus
    # and the Palatine terraces. The long axis is straight behind the bend.
    def circus(x,y,z):
        return 959+x,-987+y,35+x*.004+z
    for a,b,z0,z1,c in ((-24,-14,-.43,-3.76,0x8B8F47),(-14,-5,-3.76,-3.76,0xCDB180),
                       (-5,52,-3.76,-3.76,0x889844),(52,58,-3.76,-3.76,0xD6B87C),(58,76,-3.76,.36,0xA1A134)):
        art.face((circus(-258,a,z0),circus(253,a,z0),circus(253,b,z1),circus(-258,b,z1)),(lin(c),)*4)
    for j in range(21):
        x=241-j*23.7
        block(brick,circus,x,84,-4.65,23.32,13.6,14.15+j*2%6)
        for n in (-1,0,1):
            arcade(circus,x+7.83*n,72,5.77,2.65,10.29,5.23,.46,brick,0xBC8463,7)
            for side in (-1,1):
                block(brick,circus,x+7.83*n+side*3.27,74.62,-3.8,1.24,5.3,14.09)
        if 3<=j<15:
            block(brick,circus,x,91,8.4,22.41,11.3,13.7-j%4)
            for n in (-1,0,1):
                stonework(circus,0,x+n*7,85.2,13,3.1,.47,4.76,0x5C3C32)
        if j%3==0:
            taper(circus,x,81,10.6,1.85,.19,18.6,0x3B542F,True)
    at,h=site(k,2572,-34.8)
    block(brick,at,0,0,-3.2,9.66,9.44,22.54)
    stonework(at,h,0,0,18.9,10.42,10.21,1.03,cornice)
    for sign in (-1,1):
        for i in range(4):
            for x,y in ((sign*4.48,i*2.09-3.14),(i*2.09-3.14,sign*4.49)):
                block(brick,at,x,y,19.93,.94,1.07,1.16)
        for z in (4.8,11.1,15.64):
            stonework(at,h,4.84*sign,0,z,.12,.84,1.88,0x362F25)
    for d in range(2440,3270,7):
        at,h=site(k,d,-11.07)
        stonework(at,h,0,0,-1.76,7.11,.62,2.42,shade)
        stonework(at,h,0,0,.66,7.22,.79,.15,crema)
        if d%3==0:
            stonework(at,h,0,0,.81,.59,.62,.39,cornice)
            taper(at,0,0,1.2,.25,.17,.26,crema,True)
    for d,v in ((3164,-62),(3235,-57),(3732,-66),(3842,51),(4018,51)):
        at,h=site(k,d,v)
        block(brick,at,0,0,-2.43,12.04,10.21,22.61)
        stonework(at,h,0,0,20.18,12.59,10.47,.67,cornice)
        for i in range(5):
            block(stone,at,-4.88+i*2.41,-4.78,20.85,1.25,1.17,1.66)
        for sign in (-1,1):
            for z in (11.8,16.26):
                for u in (-2.69,0,2.69):
                    stonework(at,h,u,sign*5.12,z,1.61,.19,2.57,0x58341D)
    # Broken banks of the Circus. Individual stair treads and dry-stone
    # walls carry the terrace right through to the temple district.
    for i in range(8):
        stonework(circus,0,0,50+i*2.71,-5.73,503,2.74,2.14+.57*i,0x9F6841 if i%3 else 0xBE8F67)
    for i in range(13):
        xx=225-i*37
        block(brick,circus,xx,66.83,-3.18,6.12,7.1,6+math.sin(i*5)*3.41)
        block(brick,circus,xx+1.68,69.6,-3.28,4.57,5.7,7.76+math.sin(i*5)*3.56)
    for d in range(3281,3416,4):
        at,h=site(k,d,12.48)
        stonework(at,h,0,0,-1.48,4.13,.37,1.81,cornice)
        for j in range(8):
            stonework(at,h,-1.83+j*.5,0,.33,.061,.079,1.07,iron)
        stonework(at,h,0,0,1.21,4.18,.103,.093,iron)
    # Twenty column positions on the podium of the Temple of Hercules Victor. The
    # absent column interrupts the otherwise regular circular rhythm.
    at,h=site(k,3355,29)
    for j in range(6):
        taper(at,0,0,-1.67+j*.39,10.3-j*.38,10.3-j*.38,.39,crema,True,24)
    taper(at,0,0,.67,5.45,5.45,10.8,shade,True,20)
    for i in range(20):
        if i==13:continue
        a=math.tau*i/20
        column(at,h+a,7.24*math.sin(a),7.24*math.cos(a),.67,.463,10.8)
    taper(at,0,0,11.47,8.1,8.1,.57,crema,True,24)
    taper(at,0,0,12.04,8.86,.57,4.56,0xAD6342,True,24)
    # Santa Maria in Cosmedin has seven red-brick stages and a low portico.
    at,h=site(k,3311,-27)
    block(brick,at,0,0,-2.35,7.67,7.68,36.55)
    for j in range(7):
        z=34.2-4.61*j
        stonework(at,h,0,0,z,8.03,8.04,.29,cornice)
        for x in range(-1,2):
            for side in (-1,1):
                stonework(at,h,3.86*side,x*1.87,z-3.44,.18,1.24,2.71,0x3E3128)
                stonework(at,h,x*1.87,3.86*side,z-3.44,1.24,.18,2.71,0x3E3128)
    art.roof(at(0,0,34.49),8.34,8.39,3.31,h,lin(0xB06843))
    block(brick,at,16,0,-1.8,24,19,10.59)
    art.roof(at(16,0,8.79),24.41,19.44,4.31,h,lin(0xC48054))
    for j in range(8):
        column(at,h,5.2+j*3,12.82,-.7,.42,6.22)
    stonework(at,h,15.6,11.42,5.52,25.96,4.91,.67,0xB05839)
    # Curved double arcade of the Theatre of Marcellus. Warm, shuttered
    # apartments take the place of the Colosseum's solid upper storey.
    at,h=site(k,4224,58)
    for j in range(19):
        phase=(j-11)*.183
        def theatre(x,y,z):
            a=phase+x/41
            return at((41-y)*math.sin(a),-(41-y)*math.cos(a),z)
        yaw=h+phase
        block(brick,theatre,0,5.88,-2,7.52,6.7,20)
        for j0 in (0,1):
            bottom=j0*9-1
            arcade(theatre,0,0,bottom+4.67,2.41,bottom+8.39,2.63,.41,stone,0xE3C699,10)
            for sign in (-1,1):
                block(stone,theatre,sign*3.08,1.27,bottom,1.34,2.55,8.39)
            column(theatre,yaw,-3.7,0,bottom,.396,8.39)
            stonework(theatre,yaw,0,1.97,bottom+8.39,7.72,5.37,.61,crema)
        high=26.63+(j%3)*.67
        block(stone,theatre,0,3.96,17,7.52,7.2,high-17)
        for u in (-1.85,1.85):
            for z in (18.53,22.61):
                stonework(theatre,yaw,u,.37,z,1.64,.28,2.57,0x443E36)
                stonework(theatre,yaw,u,.31,z-.26,2.13,.51,.26,crema)
        art.roof(theatre(0,3.96,high),8.1,7.93,1.42,yaw,lin(0xB56F49))

    def sprite(mesh,at,index,w,h,cols,rows,turn):
        dx=w*math.cos(turn)*.5;dy=w*math.sin(turn)*.5
        u=index%cols/cols;v=1-(index//cols+1)/rows
        picture(mesh,[at(-dx,-dy,0),at(dx,dy,0),at(dx,dy,h),at(-dx,-dy,h)],
                ((u+.003,v+.003),(u+1/cols-.003,v+.003),(u+1/cols-.003,v+1/rows-.003),(u+.003,v+1/rows-.003)))
    # Fan out isolated forked crowns beyond the GRAB rail. Some pairs
    # flank each heritage view, while the long western edge stays open.
    for d,lane in ((1325,-21),(1352,-28),(1413,54),(1428,39),(1450,21),(1469,24),
                   (2055,12),(2081,15),(2095,-23),(2112,13),(2134,16),(2157,16),(2178,14.2),
                   (2201,13.2),(2258,-24),(2275,15),(2296,18),(2309,21),
                   (2327,24),(2341,17),(2363,16),(3280,29),(3308,43),(3375,18),(4204,-19),(4264,19)):
        at,h=site(k,d,lane)
        sprite(trees,lambda x,y,z:at(x,y,z-1.4),2 if d%4==0 else 0,14.5+d%4,18.2+d%5,3,1,1.37)
    for d,lane in ((1352,9.48),(1384,9.84),(1392,10.19),(1395,9.91),(1399,10.02),(1404,9.66),
                   (2169,8.6),(2198,-8.7),(2227,8.9),(2244,-8.9),(2268,-8.08),(2309,9.59)):
        at,h=site(k,d,lane)
        sprite(people,lambda x,y,z:at(x,y,z+.224),d%2,3.15,1.95,3,1,.98+.34*(d%3))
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
    for j in range(13):
        atx=1509+j*8.68
        yy=-1009-2*math.sin(j)
        if 1551<atx<1592:continue
        sprite(trees,lambda x,y,z:regia(atx+x,yy+y,z-2.82),j%3,18,21+j%4,3,1,.28)
    for j in range(9):
        xx=1594+2*math.sin(j)
        yy=-1001+10.51*j
        sprite(trees,lambda x,y,z:regia(xx+x,yy+y,z-2.41),j%3,18,21.2+j%7,3,1,.39)
    for d,v in ((1216,22.7),(1233,21.7),(1252,28.5),(1261,30),(1284,43),(1305,51),
                (1338,42.9),(1359,37.2),(1366,48.1),(1448,24.7),(1512,26.6),(1546,32.1),
                (2988,-19),(3026,-37),(3058,-44),(3077,-63),(3149,-51),(3187,-31),(3205,-38)):
        near,h=site(k,d,v)
        sprite(trees,lambda x,y,z:near(x,y,z-1.92),d%3,16.2+d%4,18+d%6,3,1,.95+d%3*.24)
    for i in range(14):
        xx=711+35*i
        sprite(trees,lambda x,y,z:circus(xx-959+x,81+y,z+7.3),i%3,23,23.01+i%4,3,1,.4)
    for d,side in ((3291,38),(3299,33),(3326,56),(3343,65),(3381,23),(3390,27),(3403,54),(3939,23),(4038,41),(4161,22),(4238,-32)):
        at,h=site(k,d,side)
        sprite(trees,lambda x,y,z:at(x,y,z-1.9),d%3,17.6,19.03+d%5,3,1,1.3)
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
            if 445<d<609 or 830<d<1500 or 2030<d<2410 or (2420<d<3180 and side<0) or (3250<d<3390 and side>0) or (4100<d<4260 and side>0):continue
            if (950<d<1500 or 280<d<780 and side==1) and k.rng.random()<.86:continue
            at,h=site(k,d,side*k.rng.uniform(12,18));height0=k.rng.uniform(11,18);width=height0*k.rng.uniform(.71,1.11)
            j=k.rng.randrange(3);angle=k.rng.uniform(.6,1.4)
            for rot in (angle,angle+math.pi/2):sprite(trees,at,j,width,height0,3,1,rot)
        for d in range(25,1590,7):
            if d<170 or 480<d<570 or 850<d<1500 or 2040<d<2420 or k.rng.random()<.6:continue
            at,h=site(k,d+k.rng.uniform(-1.5,1.5),side*k.rng.uniform(8.3,12))
            sprite(people,at,k.rng.randrange(3),k.rng.uniform(2.7,4.5),k.rng.uniform(1.69,2.05),3,1,k.rng.uniform(.55,1.5))
    return {'efforts':0}


THEME={'lay':route,'land_builder':land,'road_builder':road,'terrain':{'sea':False},'road_half_width':6.2,
       'land':{'mid':0xB2A582},'sky':[0xFFBF7E,0xFFE0AB,0xA2C8E7,0x4798CC,0x2267AF],
       'haze':0xEFCEAB,'light':[0xFFDBA3,2.35],'fill':[0xD6DDEA,0xA98370],
       'sun_altitude':.34,'sun_azimuth':2.2,'sun_radius':125}
