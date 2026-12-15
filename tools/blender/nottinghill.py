"""Ladbroke Grove on Carnival Monday: terraces, mas bands and the Westway."""
import math
from bondi import beam
from iten_landmarks import picture,pictured,site
from worldkit import Painted,lin
UV=((0,0),(1,0),(1,1),(0,1))


def route(course,theme,bc):
    stages=bc.stages(course['plan']);length=stages[-1]['to'];mean=sum((s['to']-s['from'])*s['level'] for s in stages)/length
    def height(d):
        d=max(0,min(d,length))
        return 28+sum(max(0,min(d,s['to'])-s['from'])*{'warm-up':.005,'work':.025,'recover':-.005,'steady':.005}.get(s['kind'],0) for s in stages)+.56*math.sin(d/113)
    def heading(d):return math.radians(10)*math.sin(d/150)
    rows=[];x=y=0
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;h=heading(d);z=height(d)
        rows.append(dict(d=d,x=x,y=y,z=z,h=h,k=heading(d+.5)-heading(d-.5),g=100*(height(d+bc.STEP)-z)/bc.STEP))
        x+=bc.STEP*math.cos(heading(d+bc.STEP*.5));y+=bc.STEP*math.sin(heading(d+bc.STEP*.5))
    return rows,stages,length,mean,.05


def road(r,st,length,col,bc):
    b=bc.Builder('GroveTarmac','terrain');b.colours=[];b.uvs=[]
    for i,p in enumerate(r.s[:-1]):
        for a,e,z,c in ((-17,17,.004,0x9B9996),(-8.85,8.85,.055,0xC4B7A9),(-6.82,6.82,.072,0xA6B3C0),):
            b.quad(r.at(i,a,z),r.at(i+1,a,z),r.at(i+1,e,z),r.at(i,e,z));b.colours.extend([lin(c)]*4)
            # Put the seams off the chase axis and stagger the confetti from one slab to the next.
            for lateral,d in ((a,p['d']),(a,r.s[i+1]['d']),(e,r.s[i+1]['d']),(e,p['d'])):
                b.uvs.append((lateral/5.6+.43+.04*math.sin(d/8),d/5.2+.09*lateral))
    edges=bc.Builder('GroveKerb','terrain')
    edges.colours=[]
    for i,p in enumerate(r.s[:-1]):
        for side in (-1,1):
            for v,w,z,c in [(6.62,.1,.085,0xE2BA45),(6.37,.095,.086,0xEABF48),(6.79,.23,.139,0xB8B5B3)]:
                points=[r.at(i,side*v,z),r.at(i+1,side*v,z),r.at(i+1,side*(v+w),z),r.at(i,side*(v+w),z)]
                edges.quad(*points[::side])
                edges.colours.extend([lin(c)]*4)
    edges.build(col)
    b.build(col)


def land(r,col,theme,bc):
    b=bc.Builder('London blocks','terrain');b.colours=[]
    for i in range(0,len(r.s)-4,4):
        b.quad(r.at(i,-500,-.4),r.at(i+4,-500,-.4),r.at(i+4,500,-.4),r.at(i,500,-.4));b.colours.extend([lin(0x8B8980)]*4)
    b.build(col)
    def sample(x,y):
        _,i,_=r.tree.find((x,y,0));return r.s[i]['z']-.35
    return None,sample



# Thin enamel lettering. Coordinates address a 3 x 5 grid on the fascia.
LETTERS = {
    'A':'00 04 24 20,02 22', 'B':'00 04 14 23 12 02,12 21 10 00',
    'C':'24 04 00 20', 'D':'00 04 14 23 21 10 00', 'E':'24 04 00 20,02 12',
    'F':'24 04 00,02 12','G':'24 04 00 20 22 12','H':'00 04,20 24,02 22',
    'I':'04 24,14 10,00 20','J':'24 21 10 01', 'K':'00 04,24 02 20',
    'L':'04 00 20','M':'00 04 12 24 20','N':'00 04 20 24','O':'00 04 24 20 00',
    'P':'00 04 24 22 02', 'R':'00 04 24 22 02,12 20','S':'24 04 02 22 20 00',
    'T':'04 24,14 10', 'U':'04 00 20 24','V':'04 10 24','W':'04 00 12 20 24',
    'Y':'04 12 24,12 10','1':'13 24 20',' ':'',
}


def enamel(art, a, text, v, z, height, colour):
    advance = height * .87
    for i, char in enumerate(text):
        x = (i - (len(text) - 1) / 2) * advance
        for stroke in LETTERS[char].split(','):
            points = [a(x + (int(q[0])-1)*height*.26, v, z + int(q[1])*height*.25)
                      for q in stroke.split()]
            for start,end in zip(points,points[1:]):
                beam(art,start,end,height*.155,height*.155,lin(colour))


def tilted(a, angle):
    cs,sn = math.cos(angle), math.sin(angle)
    return lambda u,v,z: a(u*cs-v*sn, u*sn+v*cs, z)


def onlooker(art, a, x, y, z, i, steward=False):
    skin = lin([0x8C503A,0x75432E,0xCE8A62,0xAC6446,0x592F29][i%5])
    coat = lin(0xD8F439 if steward else [0xF35165,0x32A6C4,0xF6A41C,0x0F9074][i%4])
    denim,black = lin(0x26354D),lin(0x29212B)
    for s in [-1,1]:
        beam(art,a(x+s*.12,y,z+.82),a(x+s*.16,y-.06,z+.05),.145,.16,denim)
        art.tube(a(x+s*.16,y-.09,z),.117,.09,.12,black,black,7,black)
        arm = .24 if steward else .344+.047*math.cos(i*3+s)
        hand = z + (1.04 if steward else 1.51+.375*(s==1 or i%3==0)+.092*math.sin(i*3.5+s))
        elbow = a(x+s*arm,y-.11,z+(1.02 if steward else 1.264+.126*math.sin(i)))
        beam(art,a(x+s*.18,y,z+1.32),elbow,.125,.136,skin)
        beam(art,elbow,a(x+s*arm,y-.32,hand),.10,.11,skin)
        art.tube(a(x+s*arm,y-.32,hand-.045),.066,.056,.128,skin,skin,6,skin)
        if not steward and i%3==2 and s==1:
            beam(art,a(x+s*arm,y-.34,hand),a(x+s*arm,y-.35,hand+.202),.099,.04,black)
    art.tube(a(x,y,z+.75),.193,.227,.64,coat,coat,8,coat)
    art.tube(a(x,y-.03,z+1.35),.084,.09,.138,skin,skin,7)
    if steward:
        for rise in [.9,1.13]:
            art.tube(a(x,y,z+rise),.251,.258,.061,lin(0xFAFEDE),lin(0xECEDE3),8)
    art.tube(a(x,y-.04,z+1.409),.11,.144,.269,skin,skin,8,skin)
    art.tube(a(x,y-.04,z+1.614),.147,.161,.087 if steward else .076+i%3*.031,black,black,8,black)
    if steward:
        art.tube(a(x,y-.14,z+1.612),.126,.126,.032,black,black,8,black)
    beam(art,a(x-.121,y-.169,z+1.556),a(x+.121,y-.169,z+1.556),.031,.043,black)


def grove(k, art):
    """A chamfered corner with a shop and overlooking sash bays."""
    ivory, shadow, ink = 0xFFF1D6, 0xAF987D, 0x202838
    jade, sea = 0x084D4D, 0x12776B
    for d,v,width,angle in [(88.6,11.64,5.65,-.66),(94.7,9.94,7.92,0)]:
        base,h = site(k,d,v)
        a = tilted(base,angle)
        def box(x,y,z,w,depth,height,c):
            art.box(a(x,y,z),(w,depth,height),h+angle,lin(c))
        box(0,4,-.38,width,8,13.1,0xE7C497 if angle else 0xF1E4D6)
        for z in (3.45,6.6,9.47,12.43):
            box(0,-.08,z-.13,width+.07,.19,.154,shadow)
            box(0,-.15,z,width+.12,.4,.17,ivory)
        for x in [-width/2+.15,width/2-.15]:
            for j in range(10):
                box(x,-.09,3.65+j*.88,.42,.25,.83,ivory)
            box(x,2.6,12.3,.64,.72,1.45,0xAD6D4A)
            box(x,2.6,13.68,.77,.8,.2,shadow)
        for z in [4.01,7.08,9.93]:
            for x in ([-1.2,1.2] if angle else [-2.34,0,2.34]):
                box(x,-.08,z,1.48,.32,2.13,ivory)
                box(x,-.255,z+.09,1.25,.076,1.93,ink)
                box(x,-.30,z+1.07,1.2,.035,.87,0x577683)
                for level in [z-.068,z+1.01,z+2.09]:
                    box(x,-.358,level,1.66 if level!=z+1.01 else 1.26,.214 if level!=z+1.01 else .053,.098,ivory)
                box(x,-.36,z+.06,.052,.06,1.96,ivory)
        # Deep emerald shop fascia, brass line and alternating awning stripes.
        box(0,-.22,-.25,width,.6,3.69,jade)
        for side in (-1,1):
            box(side*width*.305,-.54,.43,width*.314,.12,1.87,0x153D49)
            for offset in [.132,.288,.476]:
                box(side*width*offset,-.61,.05,.128,.124,2.47,sea)
            for j in range(5):
                box(side*width*(.18+j*.057),-.59,.61,.18,.095,.21+j%3*.087,[0xCC783B,0xEEBC54][j%2])
        box(0,-.54,.06,1.19,.14,2.54,0x12313C)
        box(0,-.637,.33,1.19,.1,.39,sea)
        for j in range(13):
            x=(j-6)*width/13
            beam(art,a(x,-.58,2.73),a(x,-1.44,2.35),width/13+.005,.081,lin(0xF8E8BB if j%2 else sea))
        if angle:
            box(0,-.59,2.718,4.59,.12,.635,ivory)
            enamel(art,a,"LADBROKE GROVE",-.689,2.87,.32,0x1B2532)
        else:
            enamel(art,a,"GROVE",-.62,2.82,.39,0xFFCD55)
        for z in (2.678,3.33):
            box(0,-.65,z,width,.083,.047,0xEAB857)
        # Spectators stand behind the rail. Some lean their hands across it.
        box(0,-.8,3.47,width,1.64,.21,ivory)
        for i in range(18):
            box((i/17-.5)*width,-1.563,3.66,.039,.045,.94,ink)
        for z in [3.78,4.56]:
            box(0,-1.56,z,width,.07,.074,ink)
        for i in range(5):
            if angle and i==1: continue
            onlooker(art,a,(i-2)*.94,-1.093,3.68,i+(0 if angle else 2))
    # Railings and the flight up to the neighbouring raised front door.
    a,h = site(k,102,12.92)
    for j in range(5):
        art.box(a(.65,-.96+.192*j,0),(2.14,1.92-.384*j,.17*(j+1)),h,lin(ivory))
    for u in [-.48,1.78]:
        beam(art,a(u,-1.96,.93),a(u,-.2,1.72),.06,.06,lin(ink))
        for j in range(6):
            art.box(a(u,-1.9+j*.325,.065+j*.136),(.042,.045,.919),h,lin(ink))
    for i,(d,side) in enumerate([(85,1),(89,-1),(100,1),(113,-1),(1047,-1),(1058,1)]):
        at,_=site(k,d,side*6.24)
        onlooker(art,tilted(at,-.62 if side==1 else -2.47),0,0,.079,i,True)



def sound_system(k, art):
    """Angle the stacks out from the corner. The lower boxes are folded scoops."""
    base,h=site(k,2138.25,7.68)
    angle=-1.04
    a=tilted(base,angle)
    timber,amber,ink,black=0xAC6D47,0xFFA623,0x252432,0x110F1A
    sea,leaf,silver=0x008A74,0x38B974,0xC4CBD0

    def box(x,y,z,w,d,t,c):
        art.box(a(x,y,z),(w,d,t),h+angle,lin(c))

    def ring(x,y,z,r0,r1,depth,paint,segments=18):
        # The cabinet faces the approaching rider. Each cone recedes from the rim.
        lo,hi=lin(paint[0]),lin(paint[1])
        def point(j,v,r):
            alpha=j*math.tau/segments
            return a(x+math.cos(alpha)*r,v,z+math.sin(alpha)*r)
        for j in range(segments):
            art.face((point(j,y,r0),point(j+1,y,r0),point(j+1,y+depth,r1),point(j,y+depth,r1)),(lo,lo,hi,hi))

    def horn(x,z,w,t):
        corners=((-1,-1),(1,-1),(1,1),(-1,1))
        for j,(s,r) in enumerate(corners):
            u,v=corners[(j+1)%4]
            pale,dark=lin(0x87634C if j%2 else 0x624136),lin(0x160F19)
            art.face((a(x+s*w,-.927,z+r*t),a(x+u*w,-.927,z+v*t),
                      a(x+u*w*.29,-.691,z+v*t*.37),a(x+s*w*.29,-.691,z+r*t*.37)),
                     (pale,pale,dark,dark))

    for side in (-1,1):
        for n in [0,1]:
            x=side*(1.99+1.38*n)
            for u in (-.48,.48):
                box(x+u,-.09,-.075,.146,1.28,.32,ink)
            # Bands alternate between marine green, exposed birch edges and gold.
            for z,t,c in [(.216,1.65,sea),(1.88,1.38,leaf),(3.292,.82,amber)]:
                box(x,0,z,1.36,1.35,t,c)
                box(x,-.68,z+.045,1.29,.038,t-.091,black)
                for s in [-1,1]:
                    box(x+.642*s,-.786,z+.012,.085,.274,t-.03,c)
                    box(x+.632*s,-.929,z+.012,.038,.026,t-.03,timber)
                for rise in [z,z+t-.066]:
                    box(x,-.77,rise,1.342,.33,.061,c)
                    for s in (-1,1):
                        box(x+.618*s,-.94,rise,.093,.024,.078,silver)
            horn(x,.805,.581,.456)
            for rise in [.43,1.20,1.34]:
                box(x,-.896,rise,1.17,.129,.052,timber)
            box(x,-.77,1.461,1.16,.19,.213,ink)
            for rise,scale in [(2.57,.57),(1.57,.13)]:
                y=-.939
                for outer,inner,depth,paint in [(1,.93,.003,(amber,amber)),(.93,.804,-.033,(ink,0x474857)),
                    (.804,.675,.024,(0x454657,black)),(.675,.294,.16,(0x47505A,0x161722)),
                    (.294,.024,-.111,(ink,0x777482))]:
                    ring(x,y,rise,scale*outer,scale*inner,depth*scale,paint)
                    y+=depth*scale
            for j in (-1,1):
                horn(x+j*.292,3.71,.263,.29)
            for j in (-1,1):
                box(x+j*.721,-.023,2.56,.041,.25,.113,black)
            for rise in (.62,1.51,2.16):
                box(x+side*.713,.02,rise,.043,.391,.067,black)
            if n==0:
                box(x,-.118,4.102,1.37,.88,.492,ink)
                for u in (-.44,0,.44):
                    ring(x+u,-.718,4.351,.19,.058,.124,(amber,ink),12)
            # Ratchet strap runs down the outer edge of each cabinet.
            box(x+side*.541,-.974,.209,.037,.048,3.9,0xF15D3F)
    box(0,.159,-.084,2.61,2.61,1.25,ink)
    box(0,-.84,1.158,2.523,.545,.979,sea)
    box(0,-.83,2.116,2.517,.639,.091,black)
    for z,c in [(1.243,amber),(1.341,0xE5364D),(1.431,leaf),(2.031,amber)]:
        box(0,-1.144,z,2.54,.04,.059,c)
    enamel(art,a,"GROVE",-1.162,1.543,.36,0xFFF7CB)
    for u in [-1.218,1.218]:
        for v in [-.99,1.25]:
            box(u,v,1.14,.078,.078,2.88,silver)
    for j in range(11):
        x=(j-5)*.271
        c=0xEDB52D if j%2 else sea
        beam(art,a(x,-1.37,3.953),a(x,.181,4.464),.272,.067,lin(c))
        beam(art,a(x,.181,4.464),a(x,1.64,3.907),.272,.067,lin(c))
        box(x,-1.359,3.802,.269,.066,.154,c)
    for i,(d,v) in enumerate([(2131.4,6.45),(2133.4,6.61),(2134.7,5.96),(2132.9,5.49),(2132.31,5.95)]):
        at,_=site(k,d,v)
        onlooker(art,tilted(at,1.96+i*.09),0,0,.081,i)


def scenery(k):
    art=Painted(k);homes=pictured(k,'GroveTerraces');spectators=pictured(k,'CarnivalPavements');mas=pictured(k,'LondonMas');trees=pictured(k,'PlaneTrees');flags=pictured(k,'CaribbeanFlags');amps=pictured(k,'BassBins')
    grove(k,art)
    sound_system(k,art)
    cream=lin(0xDDD4C0);stone=lin(0xA29B8D);steel=lin(0x9A9C93);dark=lin(0x353731);black=lin(0x282A28)
    def strip(mesh,vertices,i,count):
        u=i/count;picture(mesh,vertices,((u+.001,0),(u+1/count-.001,0),(u+1/count-.001,1),(u+.001,1)))
    for side in (-1,1):
        for n,d in enumerate(range(-70,6070,8)):
            if (side==1 and 87<=d<=99) or 4373<d<4430 or abs((d%580)-420)<13 and not 2090<d<2200:continue
            a,h=site(k,d,side*16.5);height=10.8+(n//7%3)*.65;face=-side*3.57
            art.box(a(0,0,-.52),(8.05,7.1,height+.53),h,lin((0xE0DCCC,0xDABDA7,0xD9C6BF,0xC5C4B1)[n//4%4]))
            strip(homes,(a(-4.01,face,-.06),a(4.01,face,-.06),a(4.01,face,height),a(-4.01,face,height)),int(n//4%3==1),2)
            art.box(a(0,face,height-.26),(8.14,.51,.33),h,cream)
            art.box(a(0,face-side*.60,3.4),(3.7,1.36,.25),h,cream)
            for u in (-1.8,-.9,0,.9,1.8):art.box(a(u,face-side*1.25,3.6),(.045,.055,.83),h,dark)
            art.box(a(0,face-side*1.25,4.41),(3.7,.062,.065),h,dark)
            if n%5==0 and not (side==1 and d==82):
                y=face-side*1.29
                strip(flags,(a(-1.28,y,3.5),a(1.28,y,3.5),a(1.28,y,4.43),a(-1.28,y,4.43)),n//5%3,3)
            if n%4==0 and not (side==1 and (76<=d<=110 or 1031<=d<=1050 or 2125<=d<=2149)):
                p,_=site(k,d+3,side*11.8);w=k.rng.uniform(3.4,5.05);ht=k.rng.uniform(9.3,13.8)
                for angle in (.66,2.08):
                    x=w*math.cos(angle);y=w*math.sin(angle)
                    picture(trees,(p(-x,-y,0),p(x,y,0),p(x,y,ht),p(-x,-y,ht)),UV)
        for d in range(-55,6050,4):
            if (side==1 and 2132<d<2145) or (abs((d%580)-420)<12 and not 2090<d<2200):continue
            a,h=site(k,d,side*7.26);e,_=site(k,d+4,side*7.26)
            for z in (.25,1.12):beam(art,a(0,0,z),e(0,0,z),.048,.065,steel)
            for j in range(5):art.box(a(j*.78,0,.13),(.045,.053,.97),h,steel)
            strip(spectators,(a(-2.06,side*.6,.09),a(2.06,side*.6,.09),a(2.06,side*.6,2.08),a(-2.06,side*.6,2.08)),k.rng.randrange(4),4)
    # Streetside flags hang across the band, with the lowest point over the middle lanes.
    for n,d in enumerate((91,101,122,1047,1056,1069,1086,2160,3143,5634)):
        a,h=site(k,d)
        for side in (-1,1):
            art.box(a(0,side*9.48,0),(.095,.095,7.87),h,steel)
        for j in range(12):
            v=(j-6)*1.58;z=6.1+.018*v*v
            beam(art,a(0,v,z),a(0,v+1.58,6.1+.018*(v+1.58)**2),.025,.025,dark)
            p=6.1+.018*(v+1.58)**2
            strip(flags,(a(0,v+.12,z-.78),a(0,v+1.48,p-.78),a(0,v+1.48,p),a(0,v+.12,z)),(j+n)%3,3)
    for n,(d,off) in enumerate(((1057,-4.26),(1067,4.32),(1078,-4.08),(1092,4.04),(2148,-4.4),(2172,-4.1),(3125,4.5),(3160,4.1))):
        a,h=site(k,d,off);j=n%3
        strip(mas,(a(-.03,1.24,.08),a(-.03,-1.24,.08),a(-.03,-1.24,3.07),a(-.03,1.24,3.07)),j,3)
    for d,side in ((155,-1),(3170,1),(5570,1)):
        a,h=site(k,d,side*6.3)
        for n in range(3):
            for j in range(3 if n==1 else 2):
                u=n*1.2-1.2
                art.box(a(u,0,.12+j*1.36),(1.21,1.18,1.38),h,black)
                y=-side*.61
                picture(amps,(a(u-.59,y,.16+j*1.36),a(u+.59,y,.16+j*1.36),a(u+.59,y,1.44+j*1.36),a(u-.59,y,1.44+j*1.36)),UV)
                stripFront=(a(u-.614,side*.56,.16+j*1.36),a(u-.614,-side*.56,.16+j*1.36),a(u-.614,-side*.56,1.44+j*1.36),a(u-.614,side*.56,1.44+j*1.36))
                picture(amps,stripFront,UV)
    a,h=site(k,4402)
    art.box(a(0,0,6.08),(22,103,1.57),h,lin(0x928D84))
    soffit=(a(-11,-51.5,6.075),a(-11,51.5,6.075),a(11,51.5,6.075),a(11,-51.5,6.075))
    art.face(soffit,(lin(0x66665D),)*4);art.face(soffit[::-1],(lin(0x66665D),)*4)
    for u in (-10.1,10.1):art.box(a(u,0,7.64),(.51,104,1.02),h,lin(0xB9B4A6))
    for v in (-18,-9.8,10.2,18):
        for u in (-7.6,7.6):art.box(a(u,v,-.4),(1.85,1.04,6.52),h,stone)
        art.box(a(0,v,5.63),(20,2.16,.76),h,stone)
    for u in range(-9,11,3):art.box(a(u,0,5.9),(.62,99,.45),h,lin(0x77776D))
    for d,side in ((5650,-1),(5626,1),(5680,1)):
        a,h=site(k,d,side*9.1)
        for x in (-2.4,2.4):
            for y in (-1.5,1.5):art.box(a(x,y,0),(.09,.09,2.55),h,steel)
        art.roof(a(0,0,2.58),5,3.3,.85,h,lin(0x3A6881))
        art.box(a(0,-side*1.12,.84),(4.48,.95,.13),h,cream)
        a,h=site(k,d+4,side*6.4);art.tube(a(0,0,.32),.58,.59,.74,dark,dark,12,dark)
        for n in range(8):
            x=-.36+(n%4)*.23;y=-.16+n//4*.32
            art.box(a(x,y,1.095),(.18,.18,.08),h+.2*n,lin(0x975530 if n%3 else 0x764024))
        for u in (-.32,0,.32):art.box(a(u,0,1.07),(.036,.92,.036),h,steel)
    return {'efforts':0}

THEME={'lay':route,'land_builder':land,'road_builder':road,'terrain':{'sea':False},'road_half_width':6.82,'land':{'mid':0xA1A090},'sky':[0xFFE7C9,0xCCE2EB,0x8AD1F1,0x68ACDA,0x3F84C5],'haze':0xD1DDE5,'light':[0xFFF3D4,2.86],'fill':[0xF5F8FF,0xDAD1BD],'sun_radius':11,'sun_altitude':.62,'sun_azimuth':-2.26}
