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
    # Diffuse blue light reaches the pavement under the concrete deck.
    def shade(distance, raw):
        fade=max(0,min(1,(distance-4379)/3,(4408-distance)/4))
        return tuple(raw[j]*(1-fade*amount) for j,amount in enumerate((.739,.721,.596)))+(1.,)

    strips=[(-17,17,.004,lin(0x9B9996)),(-8.85,8.85,.055,lin(0xC4B7A9)),
            (-6.82,6.82,.072,lin(0xA6B3C0))]
    for i,p in enumerate(r.s[:-1]):
        for a,e,z,c in strips:
            b.quad(r.at(i,a,z),r.at(i+1,a,z),r.at(i+1,e,z),r.at(i,e,z))
            low,high=shade(p['d'],c),shade(r.s[i+1]['d'],c)
            b.colours.extend((low,high,high,low))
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


def onlooker(art, a, x, y, z, i, steward=False, shopping=False):
    skin = lin([0x8C503A,0x75432E,0xCE8A62,0xAC6446,0x592F29][i%5])
    coat = lin(0xD8F439 if steward else [0xF35165,0x32A6C4,0xF6A41C,0x0F9074][i%4])
    denim,black = lin(0x26354D),lin(0x29212B)
    for s in [-1,1]:
        beam(art,a(x+s*.12,y,z+.82),a(x+s*.16,y-.06,z+.05),.145,.16,denim)
        art.tube(a(x+s*.16,y-.09,z),.117,.09,.12,black,black,7,black)
        up = not steward and not shopping and (s==1 or i%3==0)
        arm = .239 if steward else .361+.047*math.cos(i*3+s)
        hand = z+(1.862 if up else 1.134)+.053*math.sin(i*3.5+s)
        elbow_z = z+(1.584 if up else 1.061)
        elbow = a(x+s*arm,y-.11,elbow_z)
        wrist = a(x+s*arm,y-.216 if up else y-.375,hand)
        cuff = a(x+s*(.18+arm)*.5,y-.056,(z+1.342+elbow_z)*.5)
        beam(art,a(x+s*.183,y,z+1.342),cuff,.147,.152,coat)
        beam(art,cuff,elbow,.114,.119,skin)
        art.tube(a(x+s*arm,y-.111,elbow_z-.049),.067,.063,.111,skin,skin,7,skin)
        beam(art,elbow,wrist,.091,.088,skin)
        art.tube((wrist[0],wrist[1],hand-.034),.058,.05,.106,skin,skin,6,skin)
        if up and i%3==2:
            beam(art,wrist,(wrist[0],wrist[1],hand+.182),.085,.039,black)
    art.tube(a(x,y,z+.75),.193,.227,.64,coat,coat,8,coat)
    art.tube(a(x,y-.03,z+1.35),.084,.09,.138,skin,skin,7)
    if steward:
        for rise in [.9,1.13]:
            art.tube(a(x,y,z+rise),.251,.258,.061,lin(0xFAFEDE),lin(0xECEDE3),8)
    art.tube(a(x,y-.04,z+1.407),.086,.134,.095,skin,skin,8)
    art.tube(a(x,y-.04,z+1.502),.134,.139,.145,skin,skin,8,skin)
    art.tube(a(x,y-.181,z+1.491),.031,.024,.059,skin,skin,6,skin)
    art.tube(a(x,y-.04,z+1.614),.147,.128,.087 if steward else .076+i%3*.023,black,black,8,black)
    if not steward and i%3==0:
        art.tube(a(x,y+.053,z+1.698),.079,.091,.097,black,black,7,black)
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



def festoon(art,a,x0,x1,y,z,count=14):
    """A run of small pearl lights, dipped between its anchor points."""
    for j in range(count):
        def lamp(i):
            t=i/count
            return a((1-t)*x0+t*x1,y,z-.924*t*(1-t))
        beam(art,lamp(j),lamp(j+1),.022,.029,lin(0x292332))
        x,y1,level=lamp(j)
        art.tube((x,y1,level-.154),.065,.036,.154,lin(0xFFE562),lin(0xFFFFEB),6,lin(0xFFE597))


def market_bay(k,art,d,side,index):
    at,h=site(k,d,side*12.88)
    angle=-.34 if side>0 else .31-math.pi
    a=tilted(at,angle)
    colour=[0xEA3A62,0x199E9F,0xE57326,0x72369E][index%4]
    navy=0x202035
    def box(x,y,z,w,depth,t,c):
        art.box(a(x,y,z),(w,depth,t),h+angle,lin(c))
    box(0,1.22,-.32,5.32,2.26,4.66,navy)
    for x in [-2.29,2.29]:
        box(x,-.77,0,.122,.13,3.088,0xEEEEBC)
        box(x,-.1,0,.404,.422,3.928,colour)
    for j in range(13):
        x=(j-6)*.346
        box(x,.038,.112,.333,.159,3.318,0x313049)
    for j in range(8):
        x=(j-3.5)*.601
        beam(art,a(x,.48,3.272),a(x,-1.41,2.873),.603,.074,lin(0xFFE5AD if j%2 else colour))
        box(x,-1.401,2.671,.6,.062,.207,0xFFCF72 if j%2 else colour)
    box(0,-.212,3.47,5.136,.349,.698,colour)
    enamel(art,a,["VINYL","GROVE","VINTAGE","SHIRTS"][index%4],-.443,3.607,.375,0xFFF4CA)
    # Record sleeves hang on one stall, printed shirts on the next.
    box(0,-.583,2.29,4.14,.083,.079,0xDAD8CD)
    for j in range(6):
        x=(j-2.5)*.653
        c=[0xF49629,0x3BBDC5,0xF44750,0xEBD6C4,0x525BDD][(j+index)%5]
        box(x,-.571,2.165,.029,.046,.127,0xDED8CE)
        if index==0:
            box(x,-.589,1.62,.571,.09,.571,c)
            for r,v,paint in [(.229,-.641,0x1B1827),(.064,-.655,0xFFBB39)]:
                for m in range(12):
                    def point(n):
                        return a(x+r*math.cos(math.tau*n/12),v,1.906+r*math.sin(math.tau*n/12))
                    art.face((a(x,v,1.906),point(m),point(m+1)),(lin(paint),)*3)
        else:
            box(x,-.589,1.549,.41,.136,.652,c)
            box(x,-.597,1.97,.613,.128,.207,c)
            box(x,-.665,1.783,.19,.022,.116,0xFFC254 if j%2 else 0xFAE8B6)
    box(0,-.973,.081,4.204,.681,.774,colour)
    box(0,-.978,.852,4.378,.71,.116,0xF0D3AB)
    for j in range(5):
        for i in range(j%3+2):
            box(.68*(j-2),-.976,.967+.064*i,.5,.45,.064,[navy,0xEB593C,0xEEA93E,0x3E5D85][(i+j)%4])
    festoon(art,a,-2.295,2.295,-1.42,2.672,11)


def westway(k, art):
    """Road viaduct. Leave the long reveal beneath the deck visible over the market."""
    a,h=site(k,4389)
    ash,slate,ink=0xA39D99,0x5B5C62,0x333442
    def box(x,y,z,w,depth,t,c):
        art.box(a(x,y,z),(w,depth,t),h,lin(c))
    box(0,0,6.556,21.8,102,1.12,ash)
    art.face((a(-10.9,-51,6.551),a(-10.9,51,6.551),a(10.9,51,6.551),a(10.9,-51,6.551)),(lin(ink),)*4)
    for x in range(-9,10,2):
        beam(art,a(x,-49,6.312),a(x,49,6.312),.64,.651,lin(0x585360))
    for x in [-10.74,10.74]:
        box(x,0,6.496,.533,102,.18,0x625B5A)
        box(x,0,7.576,.536,102,.63,0xCDC6BD)
        box(x,0,7.453,.683,102,.109,0xD7BA99)
        for v in range(-50,51,4):
            box(x,v,8.145,.073,.088,.649,slate)
            box(x,v,6.709,.551,.054,.732,0x675D5E)
        for level in [8.484,8.747]:
            box(x,0,level,.07,102,.057,slate)
    for v in [-20,-9.479,9.479,20]:
        beam(art,a(-10.09,v,5.878),a(10.09,v,5.878),1.866,.874,lin(0x777373))
        for u in (-7.5,7.5):
            # Piers widen into the headstock rather than ending at the soffit.
            box(u,v,-.409,1.416,1.337,4.311,ash)
            corners=[(-1,-1),(1,-1),(1,1),(-1,1)]
            for j,(s,r) in enumerate(corners):
                t,q=corners[(j+1)%4]
                art.face((a(u+s*.708,v+r*.669,3.899),a(u+t*.708,v+q*.669,3.899),
                          a(u+t*2.286,v+q*.87,5.507),a(u+s*2.286,v+r*.87,5.507)),
                         (lin(ash),lin(ash),lin(slate),lin(slate)))
            for z,c in [(0,0x0D806E),(.517,0xE43661),(.828,0xE5AA38)]:
                box(u,v,z+.05,1.468,1.393,.506 if z==0 else .309,c)
            if abs(v)>10: continue
            for j in range(4):
                z=1.332+j*.623
                c=lin([0x228F93,0xEF3857,0x282E55,0xF89738][j])
                beam(art,a(u-.737,v-.648,z),a(u-.737,v,z+.403),.055,.247,c)
                beam(art,a(u-.737,v,z+.403),a(u-.737,v+.648,z),.055,.247,c)
    # Span the entrance with lights. Avoid signs or rolling stock from the station bridge.
    across=lambda x,y,z:a(y,-x,z)
    for u in [-8.15,3.44,8.15]:
        festoon(art,across,-9.495,9.495,u,5.259,34)
    for side in [-1,1]:
        for j,d in enumerate((4377,4386,4392,4401)):
            market_bay(k,art,d,side,(j+(side==1)*3)%4)
        for d in (4386,4391,4397):
            anchor,_=site(k,d,side*9.73)
            onlooker(art,tilted(anchor,-.54 if side==1 else .25-math.pi),0,0,.101,d%8,shopping=True)
        # Independent fascia panels angled towards the approaching riders.
        pos,angle=site(k,4379.8,side*9.49)
        yaw=-1.246 if side==1 else 1.241-math.pi
        front=tilted(pos,yaw)
        art.box(front(0,0,3.217),(4.819,.144,.998),angle+yaw,lin(0x143D52))
        art.box(front(0,-.044,3.226),(4.841,.141,.075),angle+yaw,lin(0xE04B55))
        enamel(art,front,"WESTWAY" if side==1 else "MARKET",-.159,3.483,.488,0xFDECC8)
        for x in [-2.123,2.123]:
            art.box(front(x,.033,-.057),(.069,.075,3.344),angle+yaw,lin(ink))


def jerk_pan(k,art):
    at,h=site(k,5613.8,5.09)
    angle=-1.07
    a=tilted(at,angle)
    ink,rust,chrome=0x211F2B,0x5B3634,0xD5D3C5
    def box(x,y,z,w,d,t,c):
        art.box(a(x,y,z),(w,d,t),h+angle,lin(c))
    # The drum is cut along its axis. Pivot the rear rim of the lid up past vertical.
    def panel(cover,theta,x,radius):
        y=radius*math.cos(theta)
        z=radius*math.sin(theta)
        if not cover:
            return a(x,y,1.021-z)
        turn=-1.839
        return a(x,.442+(y-.442)*math.cos(turn)-z*math.sin(turn),
                 1.021+(y-.442)*math.sin(turn)+z*math.cos(turn))
    for cover in (False,True):
        for j in range(16):
            q=math.pi*j/16
            r=q+math.pi/16
            colour=lin([ink,0x34333B,0x28272D,rust][(j//4)%4])
            # Give both shells some thickness so their inner faces survive welding.
            for layer,radius in enumerate([.442,.423]):
                rim=(panel(cover,q,-.81,radius),panel(cover,r,-.81,radius),
                     panel(cover,r,.81,radius),panel(cover,q,.81,radius))
                art.face(rim if cover!=layer else rim[::-1],(colour,)*4)
            for s in [-1,1]:
                centre=a(.81*s,.56,1.45) if cover else a(.81*s,0,1.021)
                face=(centre,panel(cover,q,.81*s,.442),panel(cover,r,.81*s,.442))
                art.face(face if cover==(s==1) else face[::-1],(lin(ink),)*3)
                beam(art,panel(cover,q,.816*s,.441),panel(cover,r,.816*s,.441),
                     .031,.035,lin(0xB5B3A9 if j%3 else 0x685957))
    box(0,-.429,1.025,1.724,.071,.043,chrome)
    box(0,-.316,.759,1.724,.071,.043,ink)
    box(0,.671,1.866,1.699,.047,.041,chrome)
    for x in [-.638,.638]:
        for s in [-1,1]:
            beam(art,a(x,s*.339,.074),a(x,s*.19,.69),.067,.069,lin(ink))
        box(x,0,.209,.083,.727,.063,ink)
    box(0,0,.201,1.505,.58,.054,ink)
    for z,c in [(.816,0x248556),(.875,0xFFCB31),(.929,0xDC3140)]:
        box(0,-.419,z,1.532,.049,.048,c)
    for s in [-1,1]:
        box(.196*s,.731,1.875,.041,.064,.119,chrome)
    box(0,.727,1.978,.497,.067,.071,ink)
    for j in range(19):
        box(.085*(j-9),0,1.029,.018,.886,.023,chrome if j%3==0 else ink)
    for j in range(8):
        x=(j%4-1.5)*.373
        y=-(j//4)*.349+.166
        colour=lin([0xB3481D,0xDD6220,0x843321][j%3])
        art.tube(a(x,y,1.049),.129,.108,.073,lin(0x502326),colour,7,colour)
        beam(art,a(x+.064,y,1.089),a(x+.161,y+.094,1.093),.108,.066,colour)
        box(x+.163,y+.096,1.073,.053,.034,.035,0xF3C893)
        for n in [-1,0,1]:
            beam(art,a(x-.08,y+n*.046,1.126),a(x+.065,y+.031+n*.046,1.126),.015,.01,lin(0x672416))


def kitchen(k,art,d,side,juice):
    at,h=site(k,d,side*9.62)
    angle=-.654 if side==1 else .612-math.pi
    a=tilted(at,angle)
    ink,chrome,cream=0x302735,0xE0E2D7,0xFFF2B9
    primary=0x103E65 if juice else (0x0C7955 if side==1 else 0x872654)
    edge=0xF2AD29 if juice else 0xC22F3F
    def box(x,y,z,w,depth,t,c):
        art.box(a(x,y,z),(w,depth,t),h+angle,lin(c))
    def bottle(x,y,z,c):
        art.tube(a(x,y,z),.053,.059,.235,lin(c),lin(c),9,lin(c))
        art.tube(a(x,y,z+.232),.057,.025,.066,lin(c),lin(c),9,lin(c))
        art.tube(a(x,y,z+.299),.028,.028,.061,lin(cream),lin(cream),8,lin(cream))
        art.tube(a(x,y,z+.079),.061,.061,.087,lin(cream),lin(cream),8)
    for s in [-1,1]:
        for v in [-1,1]:
            box(2.422*s,v*1.414,0,.083,.083,2.895,ink)
    box(0,1.447,-.201,4.936,.077,3.01,primary)
    for i in range(15):
        colour=primary if i%2==0 else 0xFFE291
        for v in [-1,1]:
            beam(art,a(.344*(i-7),v*1.673,2.851),a(.344*(i-7),0,3.717),.346,.086,lin(colour))
        box(.344*(i-7),-1.642,2.653,.344,.063,.212,colour)
    box(0,-1.695,2.348,3.142,.098,.681,primary)
    box(0,-1.747,2.329,3.184,.083,.091,edge)
    label=("JUICE" if juice else "JERK") if side==1 else ("FRUIT" if juice else "ROTI")
    enamel(art,a,label,-1.781,2.512,.379,cream)
    box(0,-.855,.055,4.477,.774,.917,edge)
    box(0,-.876,.94,4.622,.866,.128,chrome)
    for s in [-1,1]:
        box(0,-1.259,.429+s*.11,4.43,.063,.083,primary if s<0 else cream)
    for j in range(8):
        bottle(-1.976+.177*j,-1.13,1.068,[0xD54527,0xEDAB1E,0x659443,0x82C5D7][j%4])
    for j in range(4):
        if juice:
            x=.598*j-.057
            for n in range(6):
                colour=lin([0xF5941E,0x8BBD28,0xE6533B,0xF9C52D][j])
                art.tube(a(x+.167*(n%3),-.913-.17*(n//3),1.065),.068,.107,.171,colour,colour,7,colour)
        else:
            x=.615*j-.037
            box(x,-.99,1.062,.586,.494,.117,0xAFB0A9)
            box(x,-.99,1.178,.529,.445,.043,[0xB98442,0x71322E,0x884021,0xDC942A][j])
            for u in [-1,1]:
                box(x+.26*u,-.99,1.215,.037,.489,.067,0xF8F7F3)
    # Hang bunches from the canopy crossbar.
    if juice:
        for u in [-1.886,1.886]:
            box(u,-1.461,2.17,.043,.049,.593,ink)
            for j in range(7):
                p=u+(j%3-1)*.151
                z=2.25-j//3*.133
                beam(art,a(u,-1.454,z+.06),a(p,-1.493,z-.132),.072,.084,lin(0xF8B928))
                beam(art,a(p,-1.491,z-.13),a(p+.082,-1.546,z-.185),.072,.059,lin(0xFFDA43))
    onlooker(art,a,.606,-.182,.106,3 if juice else 0,shopping=True)
    festoon(art,a,-2.385,2.385,-1.567,2.639,15)


def food_stalls(k,art):
    jerk_pan(k,art)
    kitchen(k,art,5617,1,False)
    kitchen(k,art,5625,1,True)
    kitchen(k,art,5619,-1,True)
    kitchen(k,art,5628,-1,False)
    for i,(d,v) in enumerate([(5615.7,-6.14),(5614.3,-5.99),(5622,6.633),(5619,5.93),(5621,5.756),(5625,-6.144)]):
        at,_=site(k,d,v)
        onlooker(art,tilted(at,.17 if v<0 else 2.74),0,0,.082,i+2,shopping=True)


def scenery(k):
    art=Painted(k);homes=pictured(k,'GroveTerraces');spectators=pictured(k,'CarnivalPavements');mas=pictured(k,'LondonMas');trees=pictured(k,'PlaneTrees');flags=pictured(k,'CaribbeanFlags');amps=pictured(k,'BassBins')
    grove(k,art)
    sound_system(k,art)
    cream=lin(0xDDD4C0);steel=lin(0x9A9C93);dark=lin(0x353731);black=lin(0x282A28)
    def strip(mesh,vertices,i,count):
        u=i/count;picture(mesh,vertices,((u+.001,0),(u+1/count-.001,0),(u+1/count-.001,1),(u+.001,1)))
    for side in (-1,1):
        for n,d in enumerate(range(-70,6070,8)):
            if (side==1 and 87<=d<=99) or 4370<d<4410 or (abs((d%580)-420)<13 and not (2090<d<2200 or 5600<d<5670)):continue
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
            if n%4==0 and not (4360<d<4417 or 5603<d<5638) and not (side==1 and (76<=d<=110 or 1031<=d<=1050 or 2125<=d<=2149)):
                p,_=site(k,d+3,side*11.8);w=k.rng.uniform(3.4,5.05);ht=k.rng.uniform(9.3,13.8)
                for angle in (.66,2.08):
                    x=w*math.cos(angle);y=w*math.sin(angle)
                    picture(trees,(p(-x,-y,0),p(x,y,0),p(x,y,ht),p(-x,-y,ht)),UV)
        for d in range(-55,6050,4):
            if 4373<d<4406 or 5609<d<5634 or (side==1 and 2132<d<2145) or (abs((d%580)-420)<12 and not (2090<d<2200 or 5600<d<5670)):continue
            a,h=site(k,d,side*7.26);e,_=site(k,d+4,side*7.26)
            for z in (.25,1.12):beam(art,a(0,0,z),e(0,0,z),.048,.065,steel)
            for j in range(5):art.box(a(j*.78,0,.13),(.045,.053,.97),h,steel)
            strip(spectators,(a(-2.06,side*.6,.09),a(2.06,side*.6,.09),a(2.06,side*.6,2.08),a(-2.06,side*.6,2.08)),k.rng.randrange(4),4)
    # Streetside flags hang across the band, with the lowest point over the middle lanes.
    for n,d in enumerate((91,101,122,1047,1056,1069,1086,2151,2160,3109,3143,4414,5634)):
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
    westway(k,art)
    food_stalls(k,art)
    return {'efforts':0}

THEME={'lay':route,'land_builder':land,'road_builder':road,'terrain':{'sea':False},'road_half_width':6.82,'land':{'mid':0xA1A090},'sky':[0xFFE7C9,0xCCE2EB,0x8AD1F1,0x68ACDA,0x3F84C5],'haze':0xD1DDE5,'light':[0xFFF3D4,2.86],'fill':[0xF5F8FF,0xDAD1BD],'sun_radius':11,'sun_altitude':.62,'sun_azimuth':-2.26}
