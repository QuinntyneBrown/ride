"""Highway 101 southbound past Cannon Beach, Newport and the Boardman sea arches."""
import math
from bondi import beam, words
from worldkit import Painted,lin,smooth
from iten_landmarks import picture,pictured,site

UV=((0,0),(1,0),(1,1),(0,1))
BRIDGE=(9740,10280)


def route(course,theme,bc):
    stages=bc.stages(course['plan']);length=stages[-1]['to'];mean=sum((s['to']-s['from'])*s['level'] for s in stages)/length
    def channel(d):return smooth(9600,9740,d)*(1-smooth(10280,10420,d))
    def height(d):
        d=max(0,min(d,length));work=sum((s['level']-mean)*max(0,min(d,s['to'])-s['from']) for s in stages)
        z=20+5.3*math.sin(d/447)+3*math.sin(d/161)+.0019*work
        return z*(1-channel(d))+(25+3.2*math.sin(math.pi*(d-9740)/540))*channel(d)
    def heading(d):return .26*math.sin(d/143)*math.cos(d/1260)*(1-channel(d))
    rows=[];x=y=0
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;h=heading(d);z=height(d)
        rows.append(dict(d=d,x=x,y=y,z=z,h=h,k=heading(d+.5)-heading(d-.5),g=100*(height(d+bc.STEP)-z)/bc.STEP))
        x+=bc.STEP*math.cos(heading(d+bc.STEP*.5));y+=bc.STEP*math.sin(heading(d+bc.STEP*.5))
    return rows,stages,length,mean,.14


def road(r,st,length,col,bc):
    b=bc.Builder('BywayPavement','terrain');b.colours=[]
    for i,p in enumerate(r.s[:-1]):
        # Leave the existing rider path on asphalt in the southbound lane.
        # The broad ocean-side cycle shoulder has a continuous white edge.
        for a,e,z,c in ((-6.85,6.85,-.017,0x797A70),(-5.92,5.92,0,0x454C50),
                        (1.4,1.53,.013,0xF0BB41),(1.65,1.78,.013,0xF0BB41),
                        (-2.46,-2.31,.014,0xF4EED5),(5.48,5.63,.014,0xF4EED5),
                        (-5.8,-3.06,.007,0x515F66)):
            b.quad(r.at(i,a,z),r.at(i+1,a,z),r.at(i+1,e,z),r.at(i,e,z));b.colours.extend([lin(c)]*4)
    b.build(col)


def beach_width(d):
    return 74+18*math.cos(d/395)+71*math.exp(-((d-3250)/390)**2)


def land(r,col,theme,bc):
    coast=bc.Builder('Coastal bluffs','terrain');coast.colours=[]
    water=bc.Builder('PacificSurf','terrain');water.colours=[];water.uvs=[]
    def point(i,v):
        p=r.s[i];x,y,z=r.at(i,v);f=smooth(17,115,abs(v));return x+(p['x']-x)*f,y+(p['y']+v-y)*f,z
    def ground(i,v):
        x,y,z=point(i,v);d=r.s[i]['d']
        if v<0:
            z+=(.39-z)*smooth(7,32,-v)
            # Dunes screen the road where the historic training profile dips
            # below sea level. The far edge rolls down into the surf.
            z+=12*smooth(1250,1680,d)*(1-smooth(2830,3070,d))*smooth(7,24,-v)*(1-smooth(29,53,-v))
            z-=.35*smooth(33,beach_width(d),-v)
        else:z+=(61+18*math.sin(d/241)+9*math.cos(d/102))*smooth(9,120,v)
        return x,y,z-.13
    for i in range(0,len(r.s)-3,3):
        j=i+3;d=r.s[i]['d'];bridge=9740<=d<10280
        if not bridge:
            for l,e,c in ((None,-32,0xC7B597),(-32,-20,0x8B9080),(-20,-8,0x758641),(-8,7,0x8B8C74),(7,22,0x768367),(22,74,0x547056),(74,180,0x3F644F),(180,640,0x606F62)):
                pts=(ground(i,-beach_width(d) if l is None else l),ground(j,-beach_width(r.s[j]['d']) if l is None else l),ground(j,e),ground(i,e));coast.quad(*pts)
                for x,y,_ in pts:coast.colours.append(lin(c+int(3*math.sin(x*.035+y*.08))*0x010101))
        for side in ((-1,1) if bridge else (-1,)):
            a=0 if bridge else beach_width(d);b=0 if bridge else beach_width(r.s[j]['d'])
            for near,far,c in ((0,19,0xD9FAED),(19,45,0x8FD5CA),(45,110,0x65B2AC),(110,280,0x518FA2),(280,1100,0x386E83)):
                pts=tuple((*point(row,side*offset)[:2],.035) for row,offset in ((i,a+near),(j,b+near),(j,b+far),(i,a+far)))
                if side<0:pts=pts[::-1]
                water.quad(*pts);water.colours.extend([lin(c)]*4);water.uvs.extend([(x/77,y/49) for x,y,z in pts])
    # Close the slopes over the two abutments of the cut. Match the
    # stations used by the coarser land strip, not the survey centreline.
    threshold=lambda d:9740<=d<10280
    for i in range(3,len(r.s)-3,3):
        if threshold(r.s[i]['d'])==threshold(r.s[i-3]['d']):continue
        for lo,hi in ((-32,-20),(-20,-8),(-8,7),(7,22),(22,74),(74,180),(180,640)):
            a,b=ground(i,lo),ground(i,hi)
            pts=(a,b,(*b[:2],-1),(*a[:2],-1))
            if threshold(r.s[i]['d']):pts=pts[::-1]
            coast.quad(*pts)
            coast.colours.extend((lin(0x38645B),lin(0x467365),lin(0x32423D),lin(0x323A3F)))
    coast.build(col);water.build(col)
    def sample(x,y):
        _,i,_=r.tree.find((x,y,0));return r.s[i]['z']-.16
    return None,sample


# Facades use the local cedar atlas. The depth, porch, posts and trim carry
# round the side so that the gable is visible well before the storefront.
def beach_town(k,art,village):
    ivory=lin(0xFAEBCF)
    cedar=lin(0x8C5940)
    glass=lin(0x324A4B)
    porch=lin(0xCBC1A9)
    for j,(d,width,tone) in enumerate(((102,15.4,0x3B9897),(136,12.8,0xB4583E),(175,13.2,0x738999),
            (221,11.1,0xCCA755),(6900,10,0x537575),(10325,13,0x7A94A4),
            (11720,11.7,0xA6513B),(11753,15.6,0x507977),(11782,12.3,0x865544))):
        a,h=site(k,d,14.0)
        colour=lin(tone)
        eave=5.7 if j%2==0 else 4.9
        art.box(a(0,0,-1.42),(width,8,1.94),h,cedar)
        art.box(a(0,0,.5),(width,8,eave-.5),h,colour)
        art.roof(a(0,0,eave),width,8,2.88,h,lin(0x4A514B))
        art.box(a(width*.33,.65,eave+.6),(.94,.88,3.6),h,cedar)
        art.box(a(width*.33,.65,eave+4.2),(1.17,1.16,.19),h,ivory)
        for side in (-1,1):
            x=(width/2+.03)*side
            art.face((a(x,-4,eave),a(x,4,eave),a(x,0,eave+2.69)),(colour,)*3)
            for off in (-1,1):
                beam(art,a(x,4.36*off,eave),a(x,0,eave+2.95),.23,.2,ivory)
            art.box(a(x,0,eave+.24),(.16,1.16,1.05),h,ivory)
            art.box(a(x+.09*side,0,eave+.35),(.1,.87,.79),h,glass)
            for v in (-2.68,-.13,2.42):
                art.box(a(x,v,1.52),(.11,1.58,2),h,ivory)
                art.box(a(x+.072*side,v,1.67),(.09,1.36,1.75),h,glass)
                art.box(a(x+.16*side,v,1.6),(.06,.061,1.83),h,porch)
                art.box(a(x+.16*side,v,2.87),(.06,1.46,.072),h,porch)
            for n in range(15):
                art.box(a(x,0,3.63+n*.257),(.062,7.96,.037),h,colour)
        end=width*.5
        if j<3:
            art.box(a(-end-0.21,0,3.88),(.19,7.28,1.58),h,ivory)
            art.box(a(-end-0.33,0,3.96),(.11,7.05,1.41),h,lin(0xC44E32))
            words(art,('KITES & SURF','INN','TIDES')[j],a(-end-.41,0,4.25),
                  (math.sin(h),-math.cos(h),0),(0,0,1),1.11,6.32,0xFFF0CE)
        u=j%2*.5
        picture(village,(a(-end,-4.07,.46),a(end,-4.07,.46),a(end,-4.07,eave+.35),
                         a(-end,-4.07,eave+.35)),((u+.01,.01),(u+.49,.01),(u+.49,.68),(u+.01,.68)))
        art.box(a(0,-4.08,eave),(width+.26,.26,.22),h,ivory)
        art.box(a(0,-5.18,-.75),(width+.72,3.11,1.25),h,cedar)
        art.box(a(0,-5.18,.48),(width+.92,3.27,.14),h,porch)
        for t in range(3):
            art.box(a(0,-6.94-t*.34,-.77),(3,.36,1.26-.184*t),h,porch)
        for i in range(-3,4):
            if not i: continue
            x=width*i/6
            art.box(a(x,-6.26,.58),(.19,.21,3.59),h,ivory)
            art.box(a(x,-6.26,.58),(.34,.34,.78),h,colour)
            beam(art,a(x,-6.26,3.24),a(x-.69*(1 if x>0 else -1),-6.26,3.97),.14,.14,ivory)
        for side in (-1,1):
            art.box(a(side*(width+3)/4,-6.48,1.43),((width-3)/2,.14,.15),h,ivory)
            for i in range(14):
                art.box(a(side*(1.5+(width-3)*i/28),-6.48,.55),(.086,.086,.91),h,ivory)
            for i in range(2):
                x=side*(width*(1.5+i)/6)
                for s in (-1,1):
                    beam(art,a(x,-6.26,3.94),a(x+s*.33,-6.32,2.8),.025,.025,cedar)
                art.tube(a(x,-6.32,2.43),.19,.46,.4,cedar,cedar,9)
                for n in range(13):
                    angle=n*2.4
                    c=lin((0xD4383B,0x487434,0xF55857,0xF5C333)[n%4])
                    art.tube(a(x+.401*math.sin(angle),-6.35+.415*math.cos(angle),2.48+.17*math.sin(n)),
                             .11,.15,.49,c,c,5,c)
        art.box(a(0,-5.33,3.95),(width+.61,3.18,.237),h,lin(0x517475))
        art.box(a(0,-6.88,3.78),(width+.62,.16,.28),h,colour)
        if j in (0,1,5,6):
            art.box(a(0,-6.98,3.65),(7.31,.24,1.34),h,ivory)
            art.box(a(0,-7.13,3.77),(7.06,.11,1.1),h,lin(0x11565C))
            words(art,{0:'KITES & SURF',1:'SEA BREEZE',5:'MARINA',6:'CHOWDER'}[j],
                  a(0,-7.22,3.96),(math.cos(h),math.sin(h),0),(0,0,1),.99,6.62,0xFFF3CF)
    # The ring of the windsock turns on a short yard above the footpath.
    a,h=site(k,94,7.53)
    art.tube(a(0,0,-.51),.116,.069,6.77,cedar,cedar,9,ivory)
    beam(art,a(0,.14,6.13),a(0,-1.51,6.13),.092,.091,ivory)
    beam(art,a(0,0,5.45),a(0,-.66,6.1),.075,.075,ivory)
    beam(art,a(0,-1.41,6.13),a(0,-1.41,5.46),.045,.045,cedar)


def route_markers(k,art):
    white=lin(0xFFF8DE)
    for d in (102,1390,4366,7702,10950,13322,17502):
        a,h=site(k,d,-5.83)
        art.box(a(0,0,-.3),(.15,.15,3.77),h,lin(0x886E51))
        art.box(a(-.114,0,1.24),(.136,1.64,2.52),h,white)
        art.box(a(-.192,0,1.29),(.061,1.54,2.42),h,lin(0x107252))
        def mark(p,q,w=.035):
            beam(art,a(-.254,*p),a(-.254,*q),w,w,white)
        for v in (-.356,.356):
            def rim(n):
                t=math.tau*n/14
                return (v+.22*math.cos(t),2.97+.22*math.sin(t))
            for n in range(14):
                mark(rim(n),rim(n+1))
        for p,q in (((.356,2.97),(.18,3.24)),((.356,2.97),(0,2.97)),
                     ((0,2.97),(.22,3.35)),((.11,3.35),(.29,3.35)),
                     ((-.356,2.97),(-.17,3.42)),((-.18,3.42),(-.32,3.42)),
                     ((-.239,3.24),(0,2.97)),((-.24,3.24),(.16,3.24))):
            mark(p,q,.043)
        for n in range(22):
            def wave(j):return (-.673+.061*j,2.56+.047*math.sin(j*.832))
            mark(wave(n),wave(n+1),.056)
        for i,line in enumerate(('OREGON','COAST','BIKE ROUTE')):
            words(art,line,a(-.244,0,2.194-i*.337),(math.sin(h),-math.cos(h),0),(0,0,1),
                  .318,1.382,0xFFF8DE)


def foreshore(k,art):
    # Distinct pools, boulders, kelp, logs and stumps along the upper strand.
    at,h=site(k,3252)
    base=-k.road.pos(3252)[2]
    for j in range(31):
        d=3065+12.14*j
        a,yaw=site(k,d,-beach_width(d)+17+10*math.cos(j))
        level=-k.road.pos(d)[2]
        c=lin(0x608889 if j%2 else 0x719C9A)
        def rim(i):
            t=math.tau*i/17
            return a((9+4*math.sin(j))*math.cos(t),6*math.sin(t)*(1+.16*math.cos(5*t)),level+.192)
        for i in range(17):
            art.face((rim(i),rim(i+1),a(0,0,level+.192)),(c,c,lin(0x485F60)))
        for i in range(9):
            x,y=6*math.cos(i+j),5*math.sin(i+j)
            r=.49+.82*(1+math.sin(3*i+j))
            art.tube(a(x,y,level-.24),r,r*.65,.34+.52*r,lin(0x202A28),lin(0x424741),7,lin(0x505648))
            if (j+i)%3:continue
            colour=lin((0xD0631C,0xAB6A34,0x7B4259)[i%3])
            for n in range(5):
                t=math.tau*n/5
                beam(art,a(x,y,level+.126+.52*r),a(x+.37*math.cos(t),y+.37*math.sin(t),level+.13+.52*r),
                     .128,.09,colour)
    for i in range(61):
        d=3082+i*5
        a,h=site(k,d,-48-29*(1+math.sin(i*1.68)))
        w=-k.road.pos(d)[2]+.36
        c=lin((0xD3B792,0xE8D6B4,0x947C64,0xB89172)[i%4])
        x=3+2*math.cos(i*.975)
        y=2*math.sin(i)
        beam(art,a(-x,-y,w),a(x,y,w+.2),.61,.61,c)
        for j in range(i%5):
            beam(art,a(-x*.69,-y*.66,w),a(-x*1.07,1.85*math.cos(j*2.3)-y,w+.94+.57*math.sin(j)),.29,.31,c)


def needles(k,art,texture):
    # North flank, battered south wall and grassy saddle of Haystack Rock.
    a,_=site(k,3276,-202)
    level=-k.road.pos(3276)[2]
    around=42
    rings=((1.0,-2),(.99,5),(.86,12),(.78,25),(.63,43),(.47,52),(.38,62),(.204,68),(.124,70))
    def edge(i,n):
        angle=math.tau*i/around
        scale,height=rings[n]
        f=scale*(1+.075*math.sin(angle*5+n*.39)+.049*math.cos(12*angle)+.036*math.cos(16*angle))
        x=70*f*math.cos(angle)-.12*height
        y=42*f*math.sin(angle)
        z=height+(3.1*math.sin(2*angle)+1.9*math.cos(5*angle))*(1 if n>1 else .25)
        z+=4.5*math.sin(3*angle-1)*math.sin(math.pi*scale)
        return a(x,y,level+z)
    for n in range(len(rings)-1):
        for i in range(around):
            coords=(edge(i,n),edge(i+1,n),edge(i+1,n+1),edge(i,n+1))
            if n>5 or (n>3 and math.sin(i*.94+n*.72)>.77):
                v=lin(0x696A39 if n<6 else 0x869342)
                art.face(coords,(lin(0x424B32),lin(0x566337),v,v))
            else:
                texture(coords)
    for i in range(around):
        art.face((edge(i,8),edge(i+1,8),a(-10,0,level+71.5)),(lin(0x879846),)*3)
    # Vertical fractures, barnacled rock at the splash line and three spurs.
    for j in range(44):
        t=j*2.4
        x=65*math.sin(t)
        y=41*math.cos(t)
        radius=4+5*(1+math.sin(j))
        art.tube(a(x,y,level-2),radius,.36*radius,4+radius*.63,lin(0x171E24),lin(0x403F38),7,lin(0x5B5D4C))


def roadside(k,art):
    # Galvanized double flange on stained timber, with amber reflectors.
    steel=lin(0x95A59D)
    silver=lin(0xC9D0C8)
    timber=lin(0x836443)
    for i,d in enumerate(range(-60,19599,9)):
        if 9720<=d<10301:
            continue
        a,h=site(k,d,-6.22)
        b,_=site(k,d+9,-6.22)
        art.box(a(0,0,-.45),(.24,.23,1.37),h,timber)
        beam(art,a(0,.15,.66),b(0,.15,.66),.102,.251,steel)
        if any(abs(d-c)<220 for c in (80,3180,6830,14340,18860)):
            art.box(a(4.5,0,-.44),(.22,.239,1.31),h,timber)
            for z in (.515,.806):
                beam(art,a(0,.203,z),b(0,.203,z),.14,.068,silver)
            if i%3==0:
                art.box(a(-.15,.06,.754),(.069,.16,.136),h,lin(0xE9B52E))


# Keep the two towers related in construction but distinct in proportion,
# profile, colour, lantern and surroundings. All dimensions here are metres.
def beacon(art,at,h,deck,height,roof,brick):
    iron=lin(0x212B30)
    pearl=lin(0xFFFEF7)
    shading=lin(0xB0B9B6)
    glass=lin(0x60878C)
    red=lin(0x9D3B26)
    def ring(z,r0,r1,depth,tint):
        art.tube(at(0,0,deck+z),r0,r1,depth,tint,tint,24,tint)
    def rim(t,r,z):
        return at(r*math.cos(t),r*math.sin(t),deck+z)
    upper=height-.45
    gallery=upper-5.63
    base=3.76 if brick else 3.05
    crown=2.14 if brick else 2.04
    art.tube(at(0,0,deck-.16),base,crown,gallery+.16,shading,pearl,28,pearl)
    ring(0,base+.4,base+.37,.57,shading)
    ring(.57,base+.37,base-.03,.29,pearl)
    for level in (.12,.883,.909):
        r=base+(crown-base)*level
        ring(level*gallery,r+.11,r+.1,.135,pearl)
    for n in range(1,4 if brick else 3):
        z=gallery*(.22+.257*(n-1))
        r=base+(crown-base)*z/gallery
        for angle in (math.pi/2,math.pi):
            for shift,width,tall,colour in ((.024,1.21,2.15,pearl),(.122,.77,1.59,iron),
                                             (.163,.571,1.32,glass)):
                art.box(rim(angle,r+shift,z-tall/2),(.21,width,tall),h+angle,colour)
            art.box(rim(angle,r+.291,z-.046),(.06,.617,.087),h+angle,pearl)
    ring(gallery-.57,crown+.055,2.9,.53,pearl)
    ring(gallery-.067,3.14,3.14,.282,iron if brick else pearl)
    ring(gallery+.11,1.95,1.95,.988,iron)
    ring(gallery+.99,2.086,2.086,.218,iron)
    art.tube(at(0,0,deck+gallery+1.18),1.738,1.738,2.19,
             lin(0xAAB6A7),lin(0x678992),16)
    for i in range(32):
        angle=i*math.tau/32
        next_angle=(i+1)*math.tau/32
        if i%2==0:
            beam(art,rim(angle,crown,gallery-1.59),rim(angle,2.912,gallery-.09),.16,.189,iron)
            beam(art,rim(angle,1.769,gallery+1.19),rim(angle,1.769,gallery+3.47),.124,.116,iron)
        rail=iron if brick else pearl
        beam(art,rim(angle,2.992,gallery+.16),rim(angle,2.992,gallery+1.37),.084,.088,rail)
        for z in (.58,1.38):
            beam(art,rim(angle,2.992,gallery+z),rim(next_angle,2.992,gallery+z),.068,.1,rail)
    ring(gallery+3.24,2.049,2.278,.326,iron)
    ring(gallery+3.56,2.39,.183,2.11,roof)
    ring(gallery+5.67,.165,.087,.43,iron)
    # White annex with dark reveals, central chimney and storm porch.
    for u,v,w,d in ((4.42,-.86,6.77,5.8),(5.296,2.668,3.1,2.24)):
        z=deck-.17
        low=d<3
        top=z+(3.22 if low else 4.26)
        art.box(at(u,v,z),(w,d,top-z),h,pearl)
        art.roof(at(u,v,top),w,d,1.77,h,iron if brick else red)
        if low:
            art.box(at(u,v+d/2+.07,deck),(.98,.15,2.44),h,iron)
            art.box(at(u,v+d/2+.171,deck+.12),(.872,.101,2.28),h,lin(0x7B3627))
        else:
            for offset in (2.83,6.96):
                art.box(at(offset,v+d/2+.056,deck+1.16),(1.1,.14,1.86),h,iron)
                art.box(at(offset,v+d/2+.157,deck+1.28),(.902,.075,1.67),h,glass)
    art.box(at(6.539,-.944,deck+3.4),(.8,.88,3.37),h,shading)
    art.box(at(6.539,-.944,deck+6.67),(1.21,1.15,.179),h,pearl)


def yaquina_head(k,art,texture):
    # The basalt shelf is cut back on the road side to leave the tide pools
    # visible below the path. The upper ring closes against the picket fence.
    a,h=site(k,6898,-69)
    level=-k.road.pos(6898)[2]
    top=level+26
    def section(i,n):
        x,y,z=((59,37,-2),(55,34,6),(51,29,18),(41,23,23),(32,17,26))[n]
        t=math.tau*i/56
        r=1+.078*math.sin(5*t)+.036*math.cos(11*t)
        dz=(2*math.sin(7*t+n)+.62*math.cos(13*t)) if 0<n<4 else 0
        return a(x*r*math.cos(t),y*r*math.sin(t),level+z+dz)
    for i in range(56):
        for n in range(4):
            quad=(section(i,n),section(i+1,n),section(i+1,n+1),section(i,n+1))
            if n<3:
                texture(quad)
            else:
                art.face(quad,(lin(0x705835),lin(0x636134),lin(0x9FAD57),lin(0x789849)))
        art.face((section(i,4),section(i+1,4),a(0,0,top)),(lin(0x839940),)*3)
    beacon(art,a,h,top,28.36,lin(0x24292A),True)
    fence=lin(0xFFF8DD)
    for i in range(92):
        x=-12+i*.37
        near=abs(x-6.02)<1.11
        if near:continue
        art.box(a(x,6.44,top-.085),(.187,.136,1.18),h,fence)
        art.tube(a(x,6.44,top+1.09),.11,.01,.142,fence,fence,4,fence)
    for x,right in ((-12,4.83),(7.21,21.64)):
        for z in (.32,.82):beam(art,a(x,6.38,top+z),a(right,6.38,top+z),.132,.123,fence)
    art.box(a(3,8.72,top+.027),(43,2.34,.046),h,lin(0xD6C393))
    art.box(a(6,5.66,top+.036),(1.73,4.08,.058),h,lin(0xCFC2A6))
    for j in range(135):
        c=lin((0xF4E7B0,0xF6C632,0x8476BA,0xFFF0C9)[j%4])
        v=10.65+.89*math.sin(4.84*j)
        art.tube(a(-12+j*.225,v,top-.12),.158,.25,.369+.21*math.sin(j),c,c,5,c)
    # Fin-like sea stacks and lichen-stained basalt joints below the bluff.
    for j in range(42):
        t=j*.15
        x=(56+5*math.sin(j))*math.cos(t)
        y=31*math.sin(t)
        w=2.1+1.94*(1+math.cos(2*j))
        art.tube(a(x,y,level-1),w,w*.59,3+w*.92,
                 lin(0x171D21),lin(0x4A4841),7,lin(0x6F693F))
    for x,y,r,ht in ((-38,-8,8,13),(-51,-21,6,8),(-63,-42,8,21),(-56,-38,7,14)):
        def crest(i,s,u):
            angle=i*math.tau/13
            w=s*r*(1+.19*math.sin(angle*5+ht)+.13*math.sin(8*angle))
            return a(x+w*math.cos(angle)+s*3,y+w*math.sin(angle),level-1.2+ht*u)
        for i in range(13):
            for v,z,t,p in ((1.25,0,1,.42),(1,.42,.627,.88),(.627,.88,.365,1)):
                texture((crest(i,v,z),crest(i+1,v,z),crest(i+1,t,p),crest(i,t,p)))
            art.face((crest(i,.365,1),crest(i+1,.365,1),a(x,y,level-1.2+ht)),(lin(0xD6D0B7),)*3)
        for i in range(9):
            t=i*2.4
            art.tube(a(x+r*.39*math.cos(t),y+r*.37*math.sin(t),level-1.2+ht),
                     .176,.124,.41,lin(0xFFF3DA),lin(0x1E232A),5)
    for j in range(138):
        d=6766+j*.636
        o=7.91+.81*math.sin(j*1.72)
        e,_=site(k,d,o)
        c=lin((0xBDA54B,0x7C8647,0xAEB268,0x898D47)[j%4])
        high=.217+.281*(1+math.sin(j*.689))
        art.tube(e(0,0,-.49),.654,.15,high+.347,lin(0x3F5532),c,6,c)
        for t in range(5):
            x=math.sin(t*3.13+j)*.378
            y=.19*math.cos(t*2.33)
            beam(art,e(x,y,-.2),e(x+.147,y+.141,high),.033,.051,c)
            if j%3==0:
                shade=lin((0xF4B922,0xF6F1D6,0xB69ACF)[j%5%3])
                art.tube(e(x+.147,y+.141,high),.046,.118,.093,shade,shade,6,shade)
    # Matching rock heights and offsets are used by the seal at 6,830 m.
    a,h=site(k,6821,-96)
    level=-k.road.pos(6821)[2]
    art.tube(a(0,0,level-1),9.3,7.92,6.87,lin(0x181C25),lin(0x40413B),9,lin(0x5C6044))
    for i in range(45):
        t=i*2.4
        x,y=(7+i*.19)*math.sin(t),(7+i*.11)*math.cos(t)
        art.tube(a(x,y,level-.59),2.73,1.28,1.97+1.74*(1+math.sin(i)),
                 lin(0x1C232B),lin(0x33352F),7,lin(0x5F5638))


def bay(k,art):
    # The roadway follows the unmodified workout profile. Each rib crosses the
    # deck from below at the portal, then carries a line of slender suspenders.
    road=k.road
    zinc=lin(0x47796F)
    edge=lin(0x7FAF94)
    dark=lin(0x274F4A)
    concrete=lin(0xC4BFA7)
    ivory=lin(0xE5DFBF)
    shadow=lin(0x848677)
    mid=10000
    def pier(d,side,great):
        x=6.92*side
        a,h=site(k,d,x)
        bed=-road.pos(d)[2]
        art.box(a(0,0,bed-.57),(7.6,6.21,2.76),h,shadow)
        art.box(a(0,0,bed+2),(4.18,4.63,-bed-3.4),h,concrete)
        art.box(a(0,0,-3.47),(5.21,5.11,1.81),h,shadow)
        height=12.62 if great else 6.55
        art.box(a(0,0,-1.68),(2.72,2.416,3.87),h,concrete)
        for off in (-.67,0,.67):
            cap=height-.74*abs(off)
            art.box(a(off,0,1.77),(.607,1.72,cap-1.77),h,concrete)
            art.box(a(off,-side*.87,2.78),(.357,.087,cap-3.17),h,shadow)
            art.box(a(off,-side*.92,2.814),(.197,.061,cap-3.29),h,ivory)
            art.box(a(off,0,cap-.23),(.58,1.92,.37),h,ivory)
        for z in (2.18,height-.93):
            art.box(a(0,0,z),(2.42,2.06,.209),h,ivory)
        art.box(a(0,0,height),(.7,.98,.59),h,concrete)
        art.box(a(0,0,height+.45),(.41,.62,1.04),h,ivory)
        if great:
            art.box(a(0,0,height+1.49),(.64,.936,.17),h,zinc)
            art.tube(a(0,0,height+1.62),.219,.053,2.62,dark,edge,8)
    for side in (-1,1):
        for d in (9792,9904,10096,10208):
            pier(d,side,d in (9904,10096))
        for d in range(9740,10280,6):
            a,h=site(k,d,6.19*side)
            b,_=site(k,d+6,6.19*side)
            beam(art,a(0,0,-1.98),b(0,0,-1.98),.66,2.1,zinc)
            beam(art,a(0,0,-.12),b(0,0,-.12),.68,.44,concrete)
            beam(art,a(0,0,1.04),b(0,0,1.04),.185,.149,edge)
            for dx in (0,1.5,3,4.5):
                art.box(a(dx,0,0),(.141,.172,1.09),h,zinc)
            for z in (.47,.728):
                beam(art,a(0,0,z),b(0,0,z),.084,.081,zinc)
        # The two shallower steel deck arches sit entirely below the rail.
        for d in (9792,10096):
            def under(n):return -19+16.8*math.sin(n*math.pi/14)
            for j in range(14):
                a,h=site(k,d+8*j,side*6.84)
                b,_=site(k,d+8*(j+1),side*6.84)
                beam(art,a(0,0,under(j)),b(0,0,under(j+1)),.82,1.2,zinc)
                beam(art,a(0,0,under(j)),a(0,0,-.63),.34,.37,dark)
        def rib(d):
            # 192 m through span. Crown close enough to see both lattice and sky.
            return 13.7-34.1*((d-mid)/96)**2
        for d in range(9904,10096,6):
            a,h=site(k,d,side*6.928)
            b,_=site(k,d+6,side*6.928)
            z,w=rib(d),rib(d+6)
            width=.558+.218*abs(d+3-mid)/96
            for lift,col in ((0,edge),(-1.91,zinc)):
                beam(art,a(0,0,z+lift),b(0,0,w+lift),width,.398,col)
                beam(art,a(0,0,z+lift-.187),b(0,0,w+lift-.187),width+.214,.128,dark)
            beam(art,a(0,0,z),b(0,0,w-1.91),.226,.228,zinc)
            beam(art,a(0,0,z-1.91),b(0,0,w),.239,.232,dark)
            if z>1.98:
                art.box(a(0,-side*.426,z-1.91),(.864,.17,.579),h,zinc)
                for xx in (-.258,0,.258):
                    for zz in (-1.776,-2.039):
                        art.box(a(xx,-side*.562,zz+z),(.088,.124,.096),h,edge)
                beam(art,a(0,0,z-1.92),a(0,0,-.61),.166,.185,dark)
                art.box(a(0,-side*.26,z-2.31),(.527,.396,.63),h,edge)
            if z<0:
                beam(art,a(0,0,z),a(0,0,-.25),.403,.34,zinc)
            if min(z,w)>6.4 and side==1:
                beam(art,a(0,0,z),a(0,-13.856,z),.37,.48,edge)
                beam(art,a(0,0,z),b(0,-13.856,w),.232,.242,zinc)
                beam(art,b(0,0,w),a(0,-13.856,z),.227,.233,dark)
                for lat in (0,-13.856):
                    beam(art,a(0,lat,z-2.84),a(0,lat-2.35 if lat==0 else lat+2.35,z),.32,.32,edge)
            if 6<z<7.1:
                beam(art,a(0,0,z),a(0,-side*6.928,z),.46,.502,zinc)
        # Era-appropriate lanterns on the lower spans.
        for d in (9768,9823,9864,9917,9941,10047,10083,10136,10177,10246):
            a,h=site(k,d,5.85*side)
            art.tube(a(0,0,.22),.146,.071,4.83,dark,zinc,7)
            art.tube(a(0,0,5.02),.22,.28,.276,dark,edge,7)
            art.tube(a(0,0,5.29),.227,.154,.69,ivory,lin(0xFFF6DF),8)
            art.tube(a(0,0,5.94),.257,.017,.295,dark,dark,8)

    # Inlet, wharves and marina close the old cut through the landward coast.
    a,h=site(k,10000)
    level=-road.pos(10000)[2]
    def pt(x,y,z):return a(x,y,level+z)
    for row in range(3):
        shore=173+103*row
        def edge_pt(j,up):
            x=j*24
            y=shore+44*math.sin(.612*j+.84*row)
            z=(14+6*math.cos(j*.532)+5*math.sin(1.18*j)+24*row) if up else -2.8
            return pt(x,y if up else y-44,z)
        for j in range(-16,16):
            c=lin((0x426B55,0x66867B,0x829894)[row])
            art.face((edge_pt(j,0),edge_pt(j+1,0),edge_pt(j+1,1),edge_pt(j,1)),
                     (lin(0x2F5653),lin(0x42675A),c,c))
    for side in (-1,1):
        for j in range(11):
            y=46+j*15.1
            post=side*164
            art.box(pt(post,y,1.14),(49,12.59,1.34),h,shadow)
            for i in range(5):
                art.tube(pt(post-24*side,y-6+i*3,-1),.46,.39,4.29,dark,shadow,6,ivory)
            walls=lin((0x883521,0x5E8B80,0xC6B189,0xB6D3DB)[j%4])
            art.box(pt(post,y,2.47),(31,12,7.5),h,walls)
            art.roof(pt(post,y,9.94),31,12,2.79,h,lin(0x8C4534))
            for i in (-3.944,0,3.944):
                art.box(pt(post-15.63*side,y+i,4.94),(.21,1.84,2.24),h,ivory)
        for j in range(27):
            y=-17-j*6.19
            x=side*(215+12*math.sin(.31*j))
            art.tube(pt(x,y,-1.5),9.8,8.8,5+.63*math.sin(j),shadow,concrete,9,dark)
        for j in range(13):
            y=78+j*5.135
            x=side*(73+16*math.cos(j*3.315))
            length=8+3*math.cos(j*.412)
            beam(art,pt(x,y,.74),pt(x+length*side,y,.74),2.9,1.62,ivory)
            art.box(pt(x+length*side*.37,y,1.39),(4.55,2.24,1.36),h,ivory)
            art.box(pt(x+length*side*.37,y,1.97),(4.6,2.27,.556),h,dark)
            art.tube(pt(x+length*side*.56,y,2.64),.123,.074,length*1.76,ivory,ivory,7)
            beam(art,pt(x,y,1.856),pt(x+length*side*.56,y,2.64+length*1.69),.061,.06,shadow)
            if j%4==3:
                art.face((pt(x+.59,y,2.75),pt(x+length*side*.56,y,3.2),pt(x+length*side*.56,y,2.64+length*1.56)),(ivory,)*3)
        for j in range(4):
            art.box(pt(side*(91+j*7),73+j*17,1.54),(67,3.5,.48),h,dark)
            for i in (-1,1):
                art.tube(pt(side*(91+j*7)+27*i,73+j*17,-1.5),.35,.23,5.94,concrete,dark,9,ivory)


def scenery(k):
    art=Painted(k);trees=pictured(k,'SitkaSpruce');village=pictured(k,'ShingleTown');signs=pictured(k,'BywaySigns');basalt=pictured(k,'CoastBasalt')
    steel=lin(0x719184);metal=lin(0xA9A9A0);concrete=lin(0xABA89B);dark=lin(0x454943);white=lin(0xE1DED2);red=lin(0x935144)
    def textured_face(pts):
        uv=tuple(((p[0]+.53*p[1])/49,p[2]/59) for p in pts);picture(basalt,pts,uv)
    def stack(d,offset,rx,ry,high,seed):
        at,h=site(k,d,offset);base=-k.road.pos(d)[2];n=19
        def profile(j,scale,z):
            t=j*math.tau/n
            f=1+.09*math.sin(3*t+seed)+.075*math.cos(7*t+.27*seed)
            return at(rx*(scale*f*math.cos(t)+.16*z),ry*scale*f*math.sin(t),base+z*high*(1+.069*math.cos(t*3+seed)))
        tiers=((1,-.015),(.88,.21),(.70,.49),(.49,.76),(.22,.94),(.032,1.0))
        for j in range(n):
            for (aa,z),(bb,w) in zip(tiers,tiers[1:]):
                pts=(profile(j,aa,z),profile(j+1,aa,z),profile(j+1,bb,w),profile(j,bb,w))
                textured_face(pts)
            pts=(profile(j,.032,1),profile(j+1,.032,1),at(rx*.16,0,base+high*1.035));art.face(pts,(lin(0x727A62),)*3)
    needles(k,art,textured_face)
    for j,(d,off,rx,ry,h) in enumerate(((3368,-180,12,13,34),(3401,-188,15,12,27),(3420,-224,10,7,15),(14418,-125,22,14,22),(18980,-158,20,16,30),(19050,-206,29,20,37))):stack(d,off,rx,ry,h,j+2)
    a,h=site(k,18927,-124);base=-k.road.pos(18927)[2]
    sections=[(-30,.0,18),(-21,0,23),(-12,.0,25),(-8,7,25),(0,13,23),(7,13.5,22),(14,9,19),(17,0,16),(24,0,11)]
    for (x,lo,hi),(xx,low,high) in zip(sections,sections[1:]):
        for side in (-1,1):
            pts=(a(x,side*6,base+lo),a(xx,side*6,base+low),a(xx,side*6,base+high),a(x,side*6,base+hi))
            textured_face(pts if side<0 else pts[::-1])
        for (l,r,c) in ((hi,high,0x71806A),(lo,low,0x645F57)):
            pts=(a(x,-6,base+l),a(xx,-6,base+r),a(xx,6,base+r),a(x,6,base+l));art.face(pts,(lin(c),)*4)
    for n,d in enumerate(range(-60,19605,9)):
        if 9720<d<10305:continue
        for side in (1,-1):
            if side>0 and (6750<d<6881 or 72<d<250 or abs(d-6900)<16 or abs(d-10325)<15 or abs(d-11750)<58):continue
            if side<0 and (n%3 or d<144 or any(abs(d-v)<150 for v in (3180,6830,14340,18860))):continue
            for lane in ([9.4,23] if side>0 else [9.3]):
                off=side*(lane+k.rng.uniform(0,4));a,h=site(k,d,off);tree=n%2;u=tree*.5;high=k.rng.uniform(12.2,26.3)
                for angle in (.26,1.51):
                    dx=.28*high*math.cos(angle);dy=.28*high*math.sin(angle)
                    picture(trees,(a(-dx,-dy,-.54),a(dx,dy,-.54),a(dx,dy,high),a(-dx,-dy,high)),((u+.001,0),(u+.499,0),(u+.499,1),(u+.001,1)))
    # Dark stands up the hill and broken timber behind each porch.
    for row in range(3):
        for n in range(57):
            d=10+6.47*n+1.7*row
            off=24.8+9*row+2*math.sin(n*1.41)
            a,h=site(k,d,off)
            length=17+2.4*row+5.5*math.cos(n*1.92)
            r=length*(.17+.02*math.sin(n))
            base=-2.5+1.55*row
            art.tube(a(0,0,base-5),.32,.15,length*.76+5,lin(0x483729),lin(0x6A5840),6)
            for j in range(4):
                v=base+length*(.185+j*.138)
                rad=r*(1-.17*j)
                art.tube(a(0,0,v),rad,.08,length*.367,lin(0x122E28),
                         lin(0x325744 if j<2 else 0x447360),7)
    for n in range(57):
        a,h=site(k,52+n*1.54,8.88+2.6*math.sin(n*2.38)**2)
        if 94<=52+n*1.54<111:continue
        art.tube(a(0,0,-.62),1.6,.4,1.496+.432*math.sin(n),lin(0x2B3D27),lin(0x678339),7,lin(0x688C35))
        for j in range(5):
            x=.5*math.cos(j*2)
            v=-1.28+.25*math.sin(j)
            if v+8.88<7:continue
            height=.42+.22*math.sin(n+j)
            art.tube(a(x,v,-.21),.038,.027,height+.24,lin(0x2F561A),lin(0x73992F),4)
            c=lin((0xD5625C,0xF6BB38,0xF9EDB4)[n%3])
            art.tube(a(x,v,height),.101,.159,.18,c,c,5,c)
    beach_town(k,art,village)
    route_markers(k,art)
    roadside(k,art)
    foreshore(k,art)
    for j,d in enumerate((139,3215,6861,9912,14371,18894)):
        a,h=site(k,d,-5.77);art.box(a(0,0,0),(.16,.14,3.18),h,concrete)
        u=(j%3)/3;v=(1-j//3)*.5
        picture(signs,(a(-.1,1.23,1.47),a(-.1,-1.23,1.47),a(-.1,-1.23,3.14),a(-.1,1.23,3.14)),((u,v),(u+1/3,v),(u+1/3,v+.5),(u,v+.5)))
    yaquina_head(k,art,textured_face)
    bay(k,art)
    for d,off,scale in ((14404,-70,.93),):
        a,h=site(k,d,off);z=-k.road.pos(d)[2]
        bench=42 if d==14404 else 18
        # A sloping, wooded promontory under the station, from the surf to the lantern terrace.
        for t in range(22):
            def pt(n,r,top):
                angle=n*math.tau/22;return a(math.cos(angle)*54*r,math.sin(angle)*25*r,z+top)
            pts=(pt(t,1.35,-.1),pt(t+1,1.35,-.1),pt(t+1,.72,bench*.80),pt(t,.72,bench*.80));textured_face(pts)
            pts=(pt(t,.72,bench*.80),pt(t+1,.72,bench*.80),pt(t+1,.42,bench),pt(t,.42,bench));art.face(pts,(lin(0x708161),)*4)
            pts=(pt(t,.42,bench),pt(t+1,.42,bench),a(0,0,z+bench));art.face(pts,(lin(0x879177),)*3)
        b=z+bench;w=scale
        for j in range(16):
            angle=j*math.tau/16
            if math.cos(angle)<-.12 and math.sin(angle)>.0:continue
            u=math.cos(angle)*26;v=math.sin(angle)*11;high=3.2+2.8*(1+math.cos(7*angle))
            picture(trees,(a(u-2.3,v,b-1.8),a(u+2.3,v,b-1.8),a(u+2.3,v,b+high),a(u-2.3,v,b+high)),((0,0),(.497,0),(.497,1),(0,1)))
        art.tube(a(0,0,b),3.1*w,1.83*w,16.3*w,white,white,18)
        for sub,r,c in ((16.2,2.2,concrete),(16.7,2.55,dark),(18.9,1.99,dark)):
            art.tube(a(0,0,b+sub*w),r*w,r*w,.43*w,c,c,18,c)
        art.tube(a(0,0,b+17*w),1.56*w,1.56*w,1.9*w,lin(0x87A5AA),lin(0xCDCFAB),14)
        art.tube(a(0,0,b+19.3*w),2.14*w,.14*w,1.53*w,red,red,16)
        for j in range(12):
            t=j*math.tau/12;art.box(a(1.62*w*math.cos(t),1.62*w*math.sin(t),b+17*w),(.11,.11,2*w),h,dark)
        for j in (1,2):
            art.box(a(8*j,3,b-.2),(6.4,5.23,3.39),h,white);art.roof(a(8*j,3,b+3.1),6.74,5.64,2.1,h,red)
    return {'efforts':0}

THEME={'lay':route,'land_builder':land,'road_builder':road,'terrain':{'sea':False},'road_half_width':5.92,'land':{'mid':0x74846B},'sky':[0xF9D1A7,0xF3EAD9,0xA4CADA,0x669DBC,0x3977AA],'haze':0xB7D3D9,'light':[0xFFE9CA,2.05],'fill':[0xC8E3F8,0xBDC7B7],'sun_radius':9,'sun_altitude':.43,'sun_azimuth':.72}
