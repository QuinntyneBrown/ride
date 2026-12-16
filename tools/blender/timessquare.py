"""The Broadway bow tie and New Year's Eve viewing pens."""
import math
from worldkit import Painted,lin
from iten_landmarks import pictured,picture,site
from arenberg import beam

PROFILE = [[0, 17], [800.0, 16.371], [1200.0, 16.1846], [1625.0, 16.2584], [2075.0, 16.5526], [2475.0, 16.1741], [2925.0, 16.3243], [3325.0, 15.9459], [3775.0, 16.0961], [4175.0, 15.7176], [4675.0, 16.2845], [5125.0, 16.4347], [5625.0, 17.0016], [6075.0, 17.1518], [6575.0, 17.7187], [6975.0, 17.3402], [7400.0, 17.4141], [7800.0, 17.0356], [8300.0, 17.4425], [8700.0, 17.0]]

def elevation(d):
    for (a,z),(b,y) in zip(PROFILE,PROFILE[1:]):
        if d<=b:return z+(y-z)*max(0,(d-a)/(b-a))
    return PROFILE[-1][1]

def heading(d):
    # Broadway crosses the grid at a shallow angle and straightens toward the ball.
    ease=lambda a,b:min(1,max(0,(d-a)/(b-a)))
    return .14*ease(1750,2060)-.32*ease(2940,3190)+.29*ease(3650,4020)-.11*ease(5480,5910)

def route(course,theme,bc):
    stages=bc.stages(course['plan']);length=stages[-1]['to'];x=y=0;rows=[]
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;h=heading(d)
        rows.append(dict(d=d,x=x,y=y,z=elevation(d),h=h,k=heading(d+.5)-heading(d-.5),g=100*(elevation(d+.5)-elevation(d-.5))))
        x+=bc.STEP*math.cos(heading(d+bc.STEP/2));y+=bc.STEP*math.sin(heading(d+bc.STEP/2))
    return rows,stages,length,sum((s['to']-s['from'])*s['level'] for s in stages)/length,1

def road(r,st,length,col,bc):
    mesh=bc.Builder('BroadwayAsphalt','terrain');mesh.colours=[];mesh.uvs=[]
    for i,p in enumerate(r.s[:-1]):
        d=p['d'];e=r.s[i+1]['d']
        picture(mesh,[r.at(j,v,.052) for j,v in ((i,-9.5),(i+1,-9.5),(i+1,9.5),(i,9.5))],((-9.5,d),(-9.5,e),(9.5,e),(9.5,d)))
    mesh.build(col)

def land(r,col,theme,bc):
    mesh=bc.Builder('BroadwaySidewalk','terrain');mesh.colours=[];mesh.uvs=[]
    for i,p in enumerate(r.s[:-1]):
        for a,b in ((-220,-9.5),(9.5,220)):
            pts=[r.at(j,v,.12) for j,v in ((i,a),(i+1,a),(i+1,b),(i,b))]
            picture(mesh,pts,[(x/4,y/4) for x,y,z in pts])
    return mesh.build(col),lambda x,y:r.s[r.tree.find((x,y,0))[1]]['z']

def scenery(k):
    art=Painted(k)
    glass=pictured(k,'MidtownFacades')
    ads=pictured(k,'BroadwayLED')
    crowds=pictured(k,'WinterCrowds')
    cops=pictured(k,'PlazaOfficers')
    signs=pictured(k,'PlazaSigns')
    lights=pictured(k,'BroadwayLights')
    rails=pictured(k,'BoothGlass')
    grey,steel,night,paint,gold,blue,red=map(lin,(0x484957,0x778899,0x1B2034,0xF9F8F0,0xF9AD26,0x356BB0,0xDF2042))

    # All readable artwork runs from the rider's left to right. Split UVs
    # by distance along a curve so a single poster bends around a corner.
    def panel(m,pts,idx=0,nx=1,ny=1,start=0,end=1):
        u=idx%nx/nx
        v=1-(idx//nx+1)/ny
        a=u+.001+start*(1/nx-.002)
        b=u+.001+end*(1/nx-.002)
        picture(m,pts,((a,v+.001),(b,v+.001),(b,v+1/ny-.001),(a,v+1/ny-.001)))

    def face(m,at,left,right,lo,hi,i=0,nx=1,ny=1,start=0,end=1):
        panel(m,[at(*p,z) for p,z in ((left,lo),(right,lo),(right,hi),(left,hi))],i,nx,ny,start,end)

    def banner(at,left,right,lo,hi,i):
        face(lights,at,left,right,lo,hi,i,2,8)

    def front(m,at,sign,a,b,v,lo,hi,i,nx=1,ny=1):
        face(m,at,(sign*a,v),(sign*b,v),lo,hi,i,nx,ny)

    def cutout(m,at,w,h,i,z=.13):
        face(m,at,(0,w/2),(0,-w/2),z,h+z,i,4)

    def ribbon(at,sign,width,v,lo,hi,idx,segments=12):
        def curve(q):
            return (sign*width*(q-.5),v-sign*(2.3*math.sin(q*math.pi)**2+.72*math.sin(q*math.pi*3)))
        for n in range(segments):
            a=n/segments
            b=(n+1)/segments
            face(lights,at,curve(a),curve(b),lo,hi,idx,2,8,a,b)

    def marquee(at,h,sign,idx):
        # The bright underside of the canopy is visible at bike height.
        art.box(at(0,-sign*2.5,4.12),(16,5,2.1),h,night)
        banner(at,(-8.02,2.5-sign*2.5),(-8.02,-2.5-sign*2.5),4.15,6.2,idx)
        front(lights,at,sign,-8,8,-sign*5.03,4.15,6.2,idx,2,8)
        panel(lights,[at(u,v,4.10) for u,v in ((-8,0),(8,0),(8,-sign*5),(-8,-sign*5))],6,2,8)
        art.box(at(-6,-sign*3.2,6.15),(.64,4,14.8),h,night)
        # Rotate the packed vertical sign back to portrait.
        panel(lights,[at(-6.34,v-sign*3.2,z) for v,z in ((2,20.9),(2,6.2),(-2,6.2),(-2,20.9))],7,2,8)

    for j,d in enumerate(range(-80,8901,22)):
        for sign in (-1,1):
            plaza=max(0,1-abs(d-3395)/230)
            side=sign*(18+plaza*(28 if sign<0 else 9)+k.rng.uniform(0,3))
            at,h=site(k,d,side)
            high=k.rng.uniform(34,87)
            # The side streets open between blocks. Light the returns as well
            # as the avenue, and leave a second row of towers behind the gaps.
            corner=j%5==0
            wide=8 if corner else 10.85
            if j%3==0:
                back,_=site(k,d,side+sign*27)
                height=k.rng.uniform(64,128)
                art.box(back(0,sign*8,.1),(66,16,height),h,night)
                front(lights,back,sign,-33,33,-sign*.08,.2,height,15,2,8)
            art.box(at(0,sign*7,.11),(wide*2,14,high),h,night)
            front(glass,at,sign,-wide,wide,-sign*.065,.15,29,(j+sign)%4,4)
            front(lights,at,sign,-wide,wide,-sign*.07,29,high,15,2,8)
            face(lights,at,(-wide-.08,7+sign*7),(-wide-.08,-7+sign*7),.15,high,15,2,8)
            idx=(3*j+sign+(j//8))%8
            if (j+2*sign)%13==0 or (d==162 and sign==1):
                marquee(at,h,sign,4)
                front(ads,at,sign,-wide,wide,-sign*.28,7,26,idx,4,2)
            elif (j+sign)%8==0 or (d==1768 and sign==1):
                # Separate bands above a recessed studio window.
                ribbon(at,sign,2*wide,-sign*2.1,4.2,6.2,3)
                ribbon(at,sign,2*wide,-sign*2.1,6.2,9.5,15)
                for row in range(5):
                    z=9.6+1.38*row
                    ribbon(at,sign,2*wide,-sign*2.1,z,z+1.26,9+(row%2))
                front(ads,at,sign,-wide,wide,-sign*.3,16.65,36,idx,4,2)
            else:
                base=5+j%3
                top=base+16+(j*7)%9
                front(ads,at,sign,-wide+.17,wide-.17,-sign*.52,base,top,idx,4,2)
                front(lights,at,sign,-wide,wide,-sign*.53,base-1.65,base-.1,3 if j%2 else 10,2,8)
                if corner or j%3==1:
                    face(ads,at,(-wide-.22,6+sign*5.4),(-wide-.22,-6+sign*5.4),base,top,(idx+2)%8,4,2)
                if j%3!=0:
                    front(ads,at,sign,-wide*.91,wide*.91,-sign*.27,top+.56,top+13,(idx+5)%8,4,2)
            # A projected double row avoids single sheets seen edge-on.
            packed=4730<d<5750 or d>7050
            gap=sign<0 and 3350<d<3420
            at,h=site(k,d,sign*7.8)
            if not gap and not (sign==1 and 5200<=d<=5224) and not (sign<0 and 5192<=d<=5252):
                art.box(at(0,0,.76),(21.96,.15,.23),h,blue)
                for u in (-9,-3,3,9):
                    beam(art,at(u,-.38,.08),at(u,.10,.99),.088,steel)
                    beam(art,at(u,.38,.08),at(u,-.10,.99),.088,steel)
                for x in (-6,6):
                    front(signs,at,sign,x-1.5,x+1.5,-sign*.1,.7,1.01,0,3)
                for row in range(3 if packed else 2):
                    for n in range(8 if packed else 6):
                        along=d-10+(2.75 if packed else 3.66)*n+row*1.25
                        offset=sign*(9.18+1.25*row+k.rng.uniform(0,.34))
                        pos,_=site(k,along,offset)
                        def spectator(u,v,z):
                            return pos(-sign*v*.81,u+v*.6,z)
                        cutout(crowds,spectator,k.rng.uniform(2.52,3.22),k.rng.uniform(1.64,2.04),k.rng.randrange(4),.115+row*.115)
                        if packed and row==1 and n%2==1:
                            for side in (-1,1):
                                beam(art,pos(.44*side,0,1.6),pos(side*.86,.08,2.54+k.rng.uniform(-.2,.28)),.144,gold if n%4==1 else lin(0xD674FF))
                if packed:
                    for u in range(-10,11):
                        beam(art,at(u,0,.09),at(u,0,.85),.047,steel)
                    art.box(at(0,0,.21),(21.95,.064,.059),h,steel)
                if j%6==0 or (packed and j%3==0):
                    pos,_=site(k,d+4,sign*6.74)
                    cutout(cops,pos,2.32,1.85,j%2)
            if corner and d not in (5200,3440,8610):
                at,h=site(k,d,sign*7.52)
                art.tube(at(0,0,.08),.15,.085,7.4,steel,steel,9)
                beam(art,at(0,0,6.2),at(0,-sign*4.8,6.2),.12,steel)
                beam(art,at(0,0,7.3),at(0,-sign*4.48,6.2),.066,steel)
                for v in (-sign*4.38,-sign*.4):
                    art.box(at(0,v,4.73),(.44,.59,1.45),h,gold)
                    banner(at,(-.25,v+.25),(-.25,v-.25),4.77,6.14,8)
                if j%20==10 or d==140:
                    v=-sign*1.77
                    banner(at,(-.18,v+1.8),(-.18,v-1.8),3.63,4.55,0 if sign==1 else 1)
                    if d==140:
                        banner(at,(-.18,v+1.53),(-.18,v-1.53),2.99,3.60,2)
        at,h=site(k,d)
        if corner or d==8654:
            for v in range(-6,7):
                art.box(at(4,v,.068),(4,.57,.022),h,paint,1)
            art.box(at(.9,0,.068),(.36,13,.024),h,paint,1)
        else:
            for v in (-3.05,3.05):
                for x in (-5.5,5.5):
                    art.box(at(x,v,.068),(3.7,.15,.022),h,paint,1)

    # Duffy Square widens as Broadway and Seventh Avenue diverge.
    anchor,heading=site(k,3397,-18.8)
    h=heading-.41
    cs,sn=math.cos(.41),math.sin(.41)
    def at(u,v,w=0):
        return anchor(cs*u+sn*v,-sn*u+cs*v,w)
    # The two granite slabs follow Broadway, independently of the booth.
    for d,v in ((3378,-12.4),(3385,-25)):
        slab,yaw=site(k,d,v)
        for j in range(-1,2):
            art.box(slab(j*3.05,0,.13),(3.025,1.6,.46),yaw,steel)
            for i in range(7):
                art.box(slab(3.05*j-.9+i*.29,1.24,.138),(.055,.055,.012),yaw,paint)
    for d in range(3366,3414,3):
        post,_=site(k,d,-10.27)
        art.tube(post(0,0,.13),.14,.14,.88,steel,steel,8)
        art.tube(post(0,0,.91),.146,.146,.048,paint,paint,8)
    for d,v in ((3371,-13),(3385,-13.25),(3383,-19),(3396,-32),(3401,-32),(3406,-31)):
        pos,_=site(k,d,v)
        cutout(crowds,pos,2.8,1.78,d%4)
    # Laminated glass steps taper from 45 feet to 32 feet at the base.
    for s in (-1,1):
        art.box(at(-4,s*5,.13),(.82,.82,1.28),h,grey)
        art.tube(at(-4,s*5,1.4),.13,.072,10.3,steel,steel,10)
        # Both flags fly in the same direction. Wrap the fabric around
        # the folds instead of stretching the stripes over a flat plane.
        def fabric(t,z):
            return at(-4+.24*math.sin(11*t)*t,s*5-3.1*t,z-.42*t+.12*math.sin(t*8))
        for q in range(10):
            u,v=q/10,(q+1)/10
            panel(lights,[fabric(t,z) for t,z in ((u,9.7),(v,9.7),(v,11.5),(u,11.5))],11,2,8,u,v)
        art.box(at(15,s*7.65,.13),(.92,1.66,5.12),h,red)
        panel(lights,[at(14.51,s*7.65+v,z) for v,z in ((.81,5.2),(.81,.18),(-.81,.18),(-.81,5.2))],13,2,8)
        beam(art,at(-.3,s*4.91,1.25),at(16.46,s*6.94,6.2),.10,steel)
        panel(rails,[at(u,s*v,z) for u,v,z in ((-.3,4.91,.17),(16.46,6.94,5.05),(16.46,6.94,6.2),(-.3,4.91,1.25))])
        for i in range(6):
            beam(art,at(3.29*i,s*(4.92+.398*i),.15+.98*i),at(3.29*i,s*(4.92+.398*i),1.28+.98*i),.04,steel)
    for j in range(27):
        z=.14+j*.182
        w=4.88+j*.076
        x=j*.61
        art.box(at(x+.305,0,.132),(.61,2*w,z+.043),h,red)
        banner(at,(x-.017,w),(x-.017,-w),z,z+.17,14)
        panel(lights,[at(u,v,z+.182) for u,v in ((x,w),(x,-w),(x+.61,-w),(x+.61,w))],14,2,8)
        if j%5==3:
            for s in (-1,1):
                def pos(u,v,q):return at(x+.25+u,s*(w-2.12)+v,q)
                cutout(crowds,pos,3.15,1.74,(j+s)%4,z+.17)
    # Bronze figure and granite cross in front of the amphitheatre.
    art.box(at(-4,0,.14),(2,1.85,.4),h,grey)
    art.box(at(-4,0,.54),(1.32,1.42,1.44),h,grey)
    art.box(at(-3.55,0,1.93),(.45,.88,3.35),h,steel)
    art.box(at(-3.55,0,4.01),(.45,2.16,.82),h,steel)
    bronze=lin(0x605344)
    for v in (-.19,.19):
        beam(art,at(-4.4,v,1.98),at(-4.25,v,2.91),.22,bronze)
        beam(art,at(-4.28,v*2,3.82),at(-4.58,v,3.01),.17,bronze)
    art.tube(at(-4.23,0,2.48),.49,.36,1.43,bronze,bronze,9)
    art.tube(at(-4.23,0,3.9),.21,.19,.41,bronze,bronze,8)
    # A short TV stage set clear of the lane. A horizontal truss is
    # built from front and rear chords, with a repeating diagonal web.
    def truss(at,x,width,z):
        for dx in (0,.65):
            for dz in (0,.65):
                beam(art,at(x+dx,-width,z+dz),at(x+dx,width,z+dz),.13,steel)
        for i in range(-width,width):
            beam(art,at(x,i,z+.65*(i%2)),at(x,i+1,z+.65*((i+1)%2)),.095,steel)
        for v in (-width,width):
            for u in (0,.65):
                beam(art,at(x+u,v,.15),at(x+u,v,z+.65),.18,steel)
            for n in range(int(z)):
                beam(art,at(x+.65*(n%2),v,n+.1),at(x+.65*((n+1)%2),v,n+1.1),.09,steel)
    at,h=site(k,5214,13.8)
    art.box(at(0,0,.12),(8,10,1.34),h,night)
    banner(at,(-4.05,5),(-4.05,-5),.24,1.4,9)
    for x in (-4,3):
        truss(at,x,5,6)
        for v in range(-4,5):
            art.box(at(x,v,5.45),(.48,.45,.56),h,night)
            banner(at,(x-.26,v+.22),(x-.26,v-.22),5.5,5.94,6)
    # Open LED rails leave the boulevard visible behind the presenters.
    panel(lights,[at(u,v,1.47) for u,v in ((-4,5),(-4,-5),(4,-5),(4,5))],10,2,8)
    for x in (-4,3):
        for v in (-5,5):
            art.box(at(x+.28,v,1.54),(1.32,1.3,2.42),h,night)
            banner(at,(x-.41,v+.64),(x-.41,v-.64),1.61,3.9,9)
            front(lights,at,-1,-.95,.36,v-.69,1.61,3.9,10,2,8)
    for j in range(3):
        z=1.75+j*.43
        banner(at,(3,5),(3,-5),z,z+.18,9+j%2)
        front(lights,at,-1,-3,4,-5,z,z+.18,10-j%2)
    for v in (-4,4):
        art.box(at(-2,v,1.45),(1,1.1,1.93),h,night)
    for x in (-2,1):
        pos,_=site(k,5214+x,13.8+x)
        cutout(cops,pos,2.15,1.81,2,1.46)
    # Spectators and a low fence between the van and the on-air deck.
    for d,sign in ((5194,-1),(5220,-1),(5235,-1),(5198,1),(5227,1)):
        pos,yaw=site(k,d,8.35*sign)
        art.box(pos(0,0,.81),(8.6,.12,.11),yaw,blue)
        for u in range(-4,5):
            beam(art,pos(u,0,.13),pos(u,0,.81),.06,steel)
        for u in (-3,0,3):
            group,_=site(k,d+u,9.7*sign)
            def facing(u,v,z):
                return group(-sign*v*.79,u+v*.61,z)
            cutout(crowds,facing,3,1.82,(d+u)%4)
    for d in (5207,5224,5241):
        at,h=site(k,d,-11.9)
        art.box(at(0,0,.52),(6.4,2.65,2.42),h,paint)
        banner(at,(-3.27,1.3),(-3.27,-1.3),1.05,1.58,3)
        art.box(at(-3.24,0,1.57),(.13,2.48,1.14),h,night)
        art.box(at(-3.24,0,.68),(.22,2.55,.24),h,grey)
        front(lights,at,-1,-2.84,2.84,1.36,1.29,2.41,3,2,8)
        for s in (-1,1):
            for u in (-2,2):
                art.box(at(u,s*1.19,.12),(.84,.44,.78),h,night)
            art.box(at(-3.29,s*1.08,1.05),(.19,.42,.27),h,paint)
        beam(art,at(1,0,2.91),at(1,0,4),.16,steel)
        # Broadcast dish tilted up from the van roof.
        def rim(a):
            return at(1+.78*math.sin(a),1.3*math.cos(a),4+math.sin(a))
        for n in range(16):
            a=math.tau*n/16
            art.face((at(1,0,3.9),rim(a),rim(a+math.tau/16)),(steel,paint,paint))

    # Two overhead boards and the rooftop clock are driven by the ride clock.
    for d in (1804,7288):
        at,h=site(k,d+.62)
        truss(at,0,9,14.1)
        art.box(at(.38,0,7.41),(1.14,16.12,6.9),h,night)
        banner(at,(-.24,8.6),(-.24,-8.6),6.52,7.55,3)
        for side in (-1,1):
            for z in (7.75,9.85,11.95):
                banner(at,(-.27,side*8.37+.44),(-.27,side*8.37-.44),z,z+1.94,10)
    # The whole wedge sits beyond 8,700 m. The 200 m run-out is sampled
    # like the course, so the animated ball and boards share this origin.
    at,h=site(k,8734)
    for sign in (-1,1):
        for n in range(3):
            a=n*14
            b=a+14
            left,right=(a,sign*(8+.18*a)),(b,sign*(8+.18*b))
            if sign<0:
                left,right=right,left
            face(lights,at,left,right,.08,63,15,2,8)
        art.box(at(0,sign*7.92,.08),(1,.62,63),h,steel)
    art.box(at(19,0,.08),(38,15.6,62.8),h,night)
    art.box(at(9,0,47.3),(24,20,1.04),h,steel)
    banner(at,(-3.08,10),(-3.08,-10),47.4,48.3,10)
    face(rails,at,(-3,10),(-3,-10),48.34,49.78)
    for v in range(-10,11,2):
        art.box(at(-3,v,48.3),(.1,.1,1.48),h,steel)
    for z,top,idx in ((.15,7,3),):
        face(ads,at,(-.25,7.74),(-.25,-7.74),z,top,idx,4,2)
    panel(lights,[at(-.25,v,z) for v,z in ((7.7,47),(7.7,8.5),(-7.7,8.5),(-7.7,47))],5,2,8)
    banner(at,(-.33,8),(-.33,-8),6.72,8.46,3)
    banner(at,(-.36,8),(-.36,-8),50,54.8,9)
    art.box(at(0,0,62),(.65,21,6.45),h,night)
    banner(at,(-.4,10.5),(-.4,-10.5),62,68.45,12)
    art.tube(at(1.2,0,62),1.02,.83,24,steel,steel,10)
    return {'efforts':0}

THEME={'night':True,'lay':route,'road_builder':road,'land_builder':land,'road_half_width':9.5,'terrain':{'sea':False},'land':{'mid':0x363844},'sky':[0x15142B,0x0B0B1B,0x060717,0x050514,0x010212],'haze':0x201E38,'light':[0xCEDFFF,.58],'fill':[0x9D9CBF,0x514052],'sun_altitude':.76,'sun_azimuth':-.94}
