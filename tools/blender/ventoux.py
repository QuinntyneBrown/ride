"""The D974 from the lower cedar forest to the observatory on Mont Ventoux."""
import math
from arenberg import beam
from iten_landmarks import site, pictured, picture
from worldkit import Painted, lin, smooth

PROFILE=[[0, 1295], [800.0, 1347.977], [1600.0, 1408.202], [2400.0, 1461.18], [3300.0, 1542.522], [4100.0, 1588.252], [5000.0, 1669.595], [5800.0, 1715.324], [7195.0, 1841.406], [8395.0, 1910.0]]

def elevation(d):
    for (a,z),(b,y) in zip(PROFILE,PROFILE[1:]):
        if d<=b:return z+(y-z)*max(0,(d-a)/(b-a))
    return PROFILE[-1][1]

def heading(d):
    return .91*math.tanh(2.8*math.sin((d-3150)/448))+.17*math.sin(d/171)+.13

def route(course,theme,bc):
    stages=bc.stages(course['plan']);length=stages[-1]['to'];rows=[];x=y=0
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;h=heading(d)
        rows.append(dict(d=d,x=x,y=y,z=elevation(d),h=h,k=heading(d+.5)-heading(d-.5),g=100*(elevation(d+.5)-elevation(d-.5))))
        x+=bc.STEP*math.cos(heading(d+.5*bc.STEP));y+=bc.STEP*math.sin(heading(d+.5*bc.STEP))
    return rows,stages,length,sum((s['to']-s['from'])*s['level'] for s in stages)/length,1

def ground(d, v):
    # Blender-positive lateral coordinates point left, to the open valley.
    bank = smooth(1630, 1690, d) * (1 - smooth(1810, 1880, d))
    apron = 27 * max(bank, smooth(7960, 8130, d))
    width = 4.6 + apron + 1.1 * math.sin(d / 43) ** 2
    e = max(0, abs(v) - width)
    ridge = .37 + .055*math.sin(d/170+v/80) + .032*math.sin(d/52)
    fall = -0.57 if v > 0 else ridge
    relief = math.sin(d / 17 + v / 9) + math.sin(d / 37 - v / 6)
    return elevation(d) - .09 + (min(112,e) if v<0 else e) * fall + min(1, e / 14) * (1 + .016 * e) * relief


def road(r,st,length,col,bc):
    m=bc.Builder('D974Tarmac','terrain');m.colours=[];m.uvs=[]
    for i in range(len(r.s)-1):
        pts=[r.at(j,v,.045) for j,v in ((i,-3.1),(i+1,-3.1),(i+1,3.1),(i,3.1))]
        picture(m,pts,[(x/6,y/6) for x,y,z in pts])
    m.build(col)


def land(r,col,theme,bc):
    m=bc.Builder('VentouxLimestone','terrain');m.colours=[];m.uvs=[];last=None
    for i in range(len(r.s)):
        d=r.s[i]['d'];row=[]
        for v in (-200,-86,-40,-22,-13,-8,-5,-3,3,5,8,13,22,40,86,200):
            n=max(-34,min(v,34));x,y,_=r.at(i,n);y+=v-n
            # Bake two weights into the land mesh. Green islands track the
            # sheltered folds well past the continuous forest at the fork.
            grove = math.sin(d/27-v/19)*math.cos(d/13+v/22)
            green = (1-smooth(1510,2140,d+grove*175)) * smooth(3.0,4.2,abs(v))
            wash = .78 + .15*math.sin(.017*d+.024*v) + .133*grove + .06*math.sin(.37*d+.17*v)
            row.append(((x,y,ground(d,v)), (green,1-wash)))
        if last:
            for a,b,c,e in zip(last,last[1:],row[1:],row):
                points,weights=zip(a,e,c,b)
                picture(m,points,weights)
        last=row
    return m.build(col),lambda x,y:elevation(r.s[r.tree.find((x,y,0))[1]]['d'])-.09


def traverses(k, art, reflectors):
    coal, ochre, timber, sun = map(lin,(0x22252B,0xFFD02B,0x594232,0x9C8564))
    # One line of snow poles on the drop side, with a round rail on the long bends.
    for d in range(1895, 8160, 17):
        p,h = site(k,d,4.35)
        for i in range(9):
            shade=coal if i%2==0 else ochre
            # Crossed reflector strips use the same unlit colour pass as the mast.
            lo, hi = -.15+i*.4, .25+i*.4
            for dx,dy in ((.076,0),(0,.076)):
                picture(reflectors,(p(dx,dy,lo),p(-dx,-dy,lo),p(-dx,-dy,hi),p(dx,dy,hi)),[(0,0)]*4)
                reflectors.colours[-4:] = [shade]*4
    for start,end in ((119,268),(896,1030),(2190,2702),(3200,3432),
                      (3850,4226),(5170,5618),(5890,6238),(7510,7702)):
        for d in range(start,end,4):
            p,h=site(k,d,3.84)
            art.box(p(0,0,-.22),(.18,.20,1.03),h,timber)
            for height,width,col in ((.28,.10,timber),(.71,.16,sun)):
                beam(art,p(0,0,height),k.road.pos(d+4,3.84,height),width,col)
    # Small fractures over the textured scree, concentrated on the toe of the cut.
    rng = k.rng
    chips = [lin(c) for c in (0xC7B9A1,0xDBD1BF,0xB6B1A6,0xE5DCC4)]
    for d in range(30, 8240, 3):
        if 1640 < d < 1860 or 6835 < d < 6880:
            continue
        v=(-1 if rng.random()<.77 else 1)*rng.uniform(3.35,7.9)
        x,y,_=k.road.pos(d,v)
        z=ground(d,v)-.045
        size=rng.uniform(.09,.38)
        hi = rng.choice(chips)
        dark = lin(0x897E70)
        p=(x+.3*size,y,z+size*rng.uniform(.46,1.2))
        base=[(x+size*a,y+size*b,z-.08) for a,b in ((-.87,-.4),(.73,-.64),(.9,.42),(-.61,.49))]
        for a,b in zip(base,base[1:]+base[:1]):
            art.face((a,b,p),(dark,hi,hi))
    # Dressed, overlapping courses with a narrow coping at the wind shelter.
    for start,end,side in ((4953,4997,-1),(7624,7668,1)):
        for j in range(4):
            d = start - .5 * (j%2)
            while d<end:
                w = rng.uniform(.54,1.09)
                at,h=site(k,d,side*4.4)
                art.box(at(w*.5,0,j*.22-.145),(w-.008,.62 if j==3 else .55,.24),h,rng.choice(chips))
                d+=w

def print_face(m, points, x, y, w, h):
    """Bounds in the roadSigns atlas, inset one texel to avoid texture bleed."""
    u, v = (x+1)/1536, (x+w-1)/1536
    a, b = 1-(y+h-1)/1024, 1-(y+1)/1024
    picture(m, points, ((u,a),(v,a),(v,b),(u,b)))


def board(m, points, index):
    print_face(m, points, index%2*768, 768+index//2*80, 768, 80)


def milestones(k, art, signs):
    white, yellow, iron = map(lin,(0xF5EDDC,0xFFD133,0x463D32))
    for i,km in enumerate((8,7,6,5,4,3,2,1,.5)):
        at,h = site(k,8395-km*1000,-3.74)
        art.box(at(0,0,-.13),(.58,.94,.21),h,iron)
        art.box(at(0,0,.08),(.43,.78,1.04),h,white)
        art.box(at(0,0,1.12),(.43,.78,.24),h,yellow)
        art.box(at(0,0,1.36),(.42,.61,.08),h,yellow)
        print_face(signs, [at(-.26,v,z) for v,z in ((.39,.09),(-.39,.09),(-.39,1.36),(.39,1.36))],
                   i*160,512,160,256)
    at,h=site(k,7646,4.4)
    board(signs,[at(x,-.34,z) for x,z in ((-2,.15),(2,.15),(2,.67),(-2,.67))],3)
    for x in (-2.1,2.1):
        art.tube(at(x,.28,-.18),.05,.05,2.8,iron,lin(0xE34728),6)


def terrace(k,art,signs):
    cream, stone, wood, glass, steel, red = map(lin,(0xFFF1CD,0xA39F95,0x8D5C39,0x243443,0x383B3E,0xB32C20))
    at,h = site(k,1750,-15)
    # A level terrace with a supporting skirt and a sloping paved pull-off.
    for d in range(1711,1795,4):
        outside=lambda x:min(31,4+max(0,min(x-1710,1796-x))*.86)
        a,b,c,e=[k.road.pos(n,-v,.021) for n,v in ((d,3),(d,outside(d)),(d+4,outside(d+4)),(d+4,3))]
        art.face((a,b,c,e),(stone,)*4)
    art.box(at(0,-1.5,-2.2),(27,17.8,3.07),h,stone)
    art.box(at(0,-1.5,.87),(27.12,18,.12),h,cream)
    for j in range(9):
        art.box(at(-16.45+.35*j,2,-2),(.36,8,1.05+j*.22),h,cream)
    for v in (-8.9,-4,0.2,4.82):
        art.box(at(-13.4,v,.99),(.19,.21,3.33),h,wood)
    for v in (-7,-5,-3):
        art.tube(at(-14.5,v,-1.41),.33,.65,1.24,wood,wood,11,cap=wood)
        art.tube(at(-14.5,v,-.17),.7,.46,.64,lin(0x315926),lin(0x829753),8,cap=lin(0x52723B))
    for j in range(9):
        art.box(at(-12+3*j,7,.99),(2.8,.52,.6),h,wood)
        art.box(at(-12+3*j,7,1.59),(2.77,.6,.24),h,lin(0x426037))
        for n in (-1,-.43,.3,1):
            art.tube(at(-12+3*j+n,7,1.77),.17,.25,.2,red,red,7,cap=red)
    art.box(at(0,-4.8,.97),(26,9.6,6.35),h,cream)
    art.roof(at(0,-4.8,7.28),26.85,10.5,2.77,h,steel)
    for x in (-10,0,8):
        art.box(at(x,-5.6,8.7),(.84,.97,1.69),h,stone)
        art.box(at(x,-5.6,10.35),(1.16,1.23,.18),h,steel)
    for x in range(-11,12,3):
        art.box(at(x,0,1),(2.48,.2,2.75),h,glass)
        art.box(at(x,0,5),(1.32,.22,1.53),h,glass)
        art.box(at(x,.13,5.06),(.11,.15,1.57),h,cream)
        art.box(at(x,.11,4.91),(1.67,.48,.11),h,stone)
        art.box(at(x,4.35,.98),(.16,.17,2.95),h,wood)
        for shift in (-.96,.96):
            art.box(at(x+shift,.08,5),(.45,.22,1.55),h,wood)
    for v in (-8,-5,-2):
        for z in (2.0,5.0):
            art.box(at(-13,v,z),(.22,1.42,1.55),h,glass)
            art.box(at(-13.15,v,z-.06),(.37,1.76,.16),h,cream)
    for j in range(30):
        x=-13.05+.9*j
        art.box(at(x,2.35,3.91),(.9,5.03,.19),h,red if j%2 else cream)
    art.box(at(0,4.9,3.35),(27,.27,.86),h,wood)
    board(signs,[at(x,5.09,z) for x,z in ((13.5,3.35),(-2.8,3.35),(-2.8,4.21),(13.5,4.21))],0)
    board(signs,[at(x,5.09,z) for x,z in ((-2.8,3.35),(-13.5,3.35),(-13.5,4.21),(-2.8,4.21))],1)
    board(signs,[at(-13.56,v,z) for v,z in ((4.98,3.32),(-9.6,3.32),(-9.6,4.34),(4.98,4.34))],0)
    for x in range(-12,12,3):
        for v in (2,5.7):
            for q in (-.72,.72):
                art.box(at(x+q,v,1),(.22,1.51,.77),h,wood)
                art.box(at(x,v+q,1.36),(2.22,.37,.13),h,wood)
            art.box(at(x,v,1.76),(2.4,.91,.14),h,wood)
    # White road arrows face Bédoin. The yellow hiking pointers are shorter.
    at,h=site(k,1737,-4.7)
    art.box(at(0,0,-.16),(.12,.13,3.04),h,steel)
    for y,idx in ((2.31,4),(1.72,5)):
        art.box(at(0,0,y),(.11,2.93,.52),h,steel)
        board(signs,[at(-.12,v,z) for v,z in ((1.41,y+.03),(-1.41,y+.03),(-1.41,y+.49),(1.41,y+.49))],idx)
    art.box(at(0,0,2.87),(.13,.93,.32),h,lin(0xFDC728))


def spring(k, art, signs):
    # Fontaine de la Grave. The low end walls deflect the loose scree.
    at,h=site(k,3336,-6.46)
    pale,stone,shale=map(lin,(0xD2C4A9,0xAA9984,0x564F48))
    for i in range(7):
        for j in range(10):
            art.box(at(-4.55+j*.95+(i%2)*.35,-.55,-.35+.32*i),
                    (.93,.84,.31),h,stone if (3*i+j)%4 else pale)
    for side in (-1,1):
        for i in range(3):
            art.box(at(4.45*side,.43,-.39+.31*i),(.7,1.68,.3),h,stone)
    art.box(at(-1,.16,-.4),(3.92,.62,2.86),h,pale)
    art.box(at(-1,.18,2.41),(4.24,.89,.22),h,stone)
    board(signs, [at(x,.55,z) for x,z in ((.89,1.8),(-2.89,1.8),(-2.89,2.32),(.89,2.32))],2)
    art.box(at(-1,1,-.23),(4.03,1.29,.77),h,pale)
    art.box(at(-1,1,.55),(3.71,1.04,.03),h,lin(0x435D5D))
    for x in (-2,0):
        beam(art,at(x,.42,1.31),at(x,1.03,1.28),.101,shale)


def memorial(k,art,signs):
    # Ascending on the right, in three pieces per tread as in the restoration.
    frame,heading=site(k,6839,-4.48)
    h=heading+.51
    co,si=math.cos(.51),math.sin(.51)
    def at(x,y,z):
        return frame(x*co-y*si,x*si+y*co,z)
    grey,pale,stone=map(lin,(0xBDBDBA,0xE3DFD1,0xA2998F))
    for i in range(13):
        for j in (-1,0,1):
            art.box(at(j*1.22,-.5*i,-1.22),(1.20,.524,1.33+i*.209),h,grey if (i+j)%3 else pale)
    art.box(at(0,-7.18,-.2),(4,2.05,3.05),h,grey)
    art.box(at(0,-7.25,2.85),(3.62,1.55,.51),h,pale)
    art.box(at(0,-7.36,3.36),(1.56,.64,2.56),h,stone)
    print_face(signs,[at(x,-6.93,z) for x,z in ((1.54,3.04),(-1.54,3.04),(-1.54,6.5),(1.54,6.5))],
               387,0,541,512)
    for i in range(23):
        x=k.rng.uniform(-1.67,1.67)
        j=i%4
        y,z=((-6.67,3.36),(-6.25,2.85),(-5.03,2.20),(-5.52,2.41))[j]
        accent=lin((0xAB251D,0xF3CA22,0x2587C9,0x439762,0x222222)[i%5])
        col=accent if i%2 else pale
        if i%6:
            art.tube(at(x,y,z),.067,.074,.26,grey,col,7)
            art.tube(at(x,y,z+.26),.074,.045,.053,col,col,7)
            art.tube(at(x,y,z+.313),.048,.048,.04,accent,accent,7,cap=accent)
        else:
            art.tube(at(x,y,z),.132,.076,.12,accent,accent,8,cap=accent)
            art.box(at(x,y+.11,z),(.20,.184,.018),h,accent)


def summit(k, art, mast, signs, vista):
    """The fixed pair of masts share the unlit, vertex-coloured material."""
    lime, stone, deck, ivory, slate, glass, red, white = map(lin, (
        0xFFF5E2,0xB0A796,0x797365,0xE4DDD0,0x282A31,0x31424D,0xDB281D,0xFFFEF9))

    def tint(c, light):
        return tuple(v*light for v in c[:3]) + (1,)

    def wall(a, b, c, d, paint):
        picture(mast,(a,b,c,d),[(0,0)]*4)
        foot=tint(paint,.76)
        mast.colours[-4:] = [foot,foot,paint,paint]

    def block(x,y,z,w,l,height,paint):
        p=[at(x+i*w/2,y+j*l/2,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        q=[(a,b,c+height) for a,b,c in p]
        for i,shade in enumerate((.61,.52,.88,1)):
            j=(i+1)%4
            wall(p[i],p[j],q[j],q[i],tint(paint,shade))
        wall(*q,paint)

    def cone(z,r0,r1,height,paint):
        for i in range(16):
            a=i*math.tau/16
            b=(i+1)*math.tau/16
            def point(t,r,up):
                return at(math.cos(t)*r,math.sin(t)*r,z+up)
            wall(point(a,r0,0),point(b,r0,0),point(b,r1,height),point(a,r1,height),
                 tint(paint,.84-.16*math.cos(a)))
    # Retain the outcrop when the route-streamed ground below the observatory
    # is out of range. Broken spurs descend from limestone to blue-green scrub.
    at,h = site(k,8325)
    rock, pine, haze=map(lin,(0xD7CBB8,0x466060,0x466789))
    def blend(a,b,f):
        return tuple(x+(y-x)*f for x,y in zip(a,b))

    last=None
    for j in range(29):
        radius=2+1.69*j*j
        line=[]
        for i in range(115):
            a=math.tau*i/114
            ribs=math.sin(8*a+.0013*radius)+.51*math.sin(17*a+.0032*radius)
            fissure=math.cos(36*a+.005*radius)+.56*math.sin(53*a-.012*radius)
            cut=.085*math.sin(3*a)+.057*ribs+.021*fissure
            height=-4-radius*(.36+cut)-max(0,radius-600)*.65-max(0,radius-960)*2.6
            x=radius*math.cos(a)*(1.08+.19*math.sin(4*a))
            y=radius*math.sin(a)
            colour=blend(rock,pine,smooth(180,550,radius+158*ribs+74*fissure))
            colour=tint(colour,.83+.11*ribs+.14*fissure)
            mist=tint(haze,.96+.19*ribs+.21*fissure)
            line.append((at(x,y,height),blend(colour,mist,smooth(320,930,radius))))
        if last:
            for i in range(len(line)-1):
                p,c=zip(line[i],line[i+1],last[i+1],last[i])
                picture(mast,p,[(0,0)]*4)
                mast.colours[-4:]=c
        last=line

    # The far switchback can expose the downhill edge of the road mesh.
    # Continue the scree into shadow below that edge, all the way to the valley.
    last=None
    for i,row in enumerate(k.s):
        x,y,_=k.road.at(i,34)
        edge=ground(row['d'],200)
        top=(x,y+166,edge+.01)
        base=(x,y+186,edge-980)
        # Continue the valley photograph over the steepest part of the drop.
        u=.53+.37*math.sin((row['d']-5200)/1520)
        if last:
            v=last[2]
            picture(vista,(last[0],top,base,last[1]),((v,.655),(u,.655),(u,.24),(v,.24)))
        last=top,base,u

    # The plaza rises on retaining courses, with the approach up the steps.
    at,h = site(k,8325,18.5)
    block(0,0,-2,47,23,4.9,stone)
    block(0,0,2.9,47.3,23.3,.16,lime)
    for i in range(20):
        block(-32.45+.46*i,-1,-2.1,.5,10,.62+.225*i,ivory if i%2 else lime)
    for v in (-6.1,4.1):
        for i in range(11):
            block(-32.45+.92*i,v,-1.45+.445*i,.117,.117,1.16,slate)
        beam(art,at(-32.45,v,-.35),at(-23.25,v,4.09),.102,slate)
    for j in range(6):
        for i in range(24):
            block(-23.3,-11.1+i*.96,-1.42+j*.7,.67,.93,.66,stone if (2*i+3*j)%11 else ivory)
    # Stagger the joints in the long wall facing the road.
    for row in range(10):
        for col in range(26):
            x=-22.7+col*1.8+.27*(row%2)
            pigment=tint(stone,.82+.036*((5*row+7*col)%10))
            block(x,-11.55,-1.55+row*.45,1.78,.32,.425,pigment)
    for v in (-11.2,11.2):
        for i in range(53):
            block(-23+i*.88,v,3.06,.084,.084,1,slate)
        block(0,v,4.02,46.2,.14,.084,slate)
    # A square concrete shaft with lower slit windows, paired recesses and
    # a narrow band of glazing under the railed deck, below the 69 m tip.
    block(5.8,0,3,28.8,16,5.65,lime)
    block(5.8,0,8.63,29,16.4,.37,ivory)
    for i in range(11):
        block(-7+i*2.53,-8,4.6,1.75,.24,2.82,glass)
    for i in range(5):
        block(-8.62,-5.6+i*2.8,4.35,.16,1.77,3.2,glass)
    block(0,0,8.91,13.6,13.6,28.45,white)
    for s in (-1,1):
        for lane in (-4.8,-2.4,0,2.4,4.8):
            for z in (10.2,13.3,16.4,19.5):
                block(6.86*s,lane,z,.24,.76,2.24,glass)
                block(lane,6.86*s,z,.76,.24,2.24,glass)
            for z in (23.4,30.2):
                block(6.83*s,lane,z,.12,1.94,5.97,ivory)
                block(lane,6.83*s,z,1.94,.12,5.97,ivory)
                block(6.93*s,lane,z+.82,.12,.55,3.9,stone)
                block(lane,6.93*s,z+.82,.55,.12,3.9,stone)
        for i in range(8):
            x=-6.21+1.78*i
            block(x,s*6.09,37.38,.23,.38,2.61,lime)
            block(s*6.09,x,37.38,.38,.23,2.61,lime)
            block(x,s*6.09,41.91,.085,.085,1.05,slate)
            block(s*6.09,x,41.91,.085,.085,1.05,slate)
        block(0,s*6.09,42.93,12.5,.094,.1,slate)
        block(s*6.09,0,42.93,.094,12.5,.1,slate)
    block(0,0,37.32,11.93,11.93,2.75,glass)
    block(0,0,40,13,13,2,lime)
    cone(42,2.35,2.15,3.9,slate)
    cone(45.9,3.1,3.1,6.5,red)
    cone(52.4,3.1,3.1,3.2,white)
    cone(55.6,3.1,1.18,1.55,white)
    for j in range(3):
        cone(57.15+j*3.95,1.13-.14*j,.99-.14*j,3.95,white if j==1 else red)
    # The smaller brown tower has a glazed, overhanging upper storey and
    # several instruments on the roof. It stands across the pass from TDF.
    at,h=site(k,8311,-19.5)
    oak,board,honey=map(lin,(0x493F39,0x70655D,0xA6A18A))
    block(0,0,-.85,15,13,1.73,stone)
    block(0,0,.85,6,6,11.1,oak)
    for i in range(18):
        block(0,0,1+.6*i,6.15,6.15,.094,board)
    block(0,0,11.9,8.75,8.75,2.1,board)
    block(0,0,14,8.24,8.24,3,honey)
    block(0,0,17,8.76,8.76,.48,oak)
    for s in (-1,1):
        for z in (4.2,8):
            block(3.11*s,.7,z,.16,1.24,1.46,ivory)
            block(3.2*s,.7,z+.1,.16,1.05,1.23,glass)
        for i in range(7):
            lane=-4+i*1.334
            block(s*4.18,lane,14,.25,.153,3,slate)
            block(lane,s*4.18,14,.153,.25,3,slate)
            block(s*4.19,lane,17.45,.092,.092,1,slate)
            block(lane,s*4.19,17.45,.092,.092,1,slate)
        block(0,s*4.19,18.4,8.5,.086,.11,slate)
        block(s*4.19,0,18.4,.086,8.5,.11,slate)
    for x,v,height in ((0,-2,4.7),(-3,3,3.1),(2,0,6.9),(-2,-2,3.3),(2.4,2,2.5)):
        block(x,v,17.45,.17,.17,height,slate)
        if height<4:
            art.tube(at(x,v,18.73),.59,.57,1.1,ivory,white,10,cap=white)
        else:
            block(x,v,16.84+height,1.65,.1,.1,slate)
    # A low sheltered public belvedere behind the finish spectators.
    for d in range(8232,8294,2):
        at,h=site(k,d,-8.45)
        art.box(at(0,0,-.31),(2.06,.65,.96),h,stone)
        art.box(at(0,0,.65),(2.03,.79,.17),h,ivory)
        art.box(at(0,0,.82),(.09,.084,.66),h,slate)
        beam(art,at(0,0,1.45),k.road.pos(d+2,-8.45,1.45),.085,slate)
    at,h=site(k,8260,-4.85)
    art.tube(at(0,0,-.13),.26,.23,.16,deck,deck,10,cap=deck)
    print_face(signs,[at(0,v,z) for v,z in ((1.93,0),(-1.93,0),(-1.93,3.42),(1.93,3.42))],942,0,594,512)


def scenery(k):
    art=Painted(k);trees=pictured(k,'VentouxCedars')
    signs=pictured(k,'VentouxMarkers');chalk=pictured(k,'VentouxChalk');fans=pictured(k,'VentouxFans')
    vista=pictured(k,'Vaucluse');mast=pictured(k,'VentouxStation')
    white=lin(0xECE9DB)
    def panel(m,pts,u,v):picture(m,pts,((u,0),(v,0),(v,1),(u,1)))
    def card(m,at,w,h,u,v):
        panel(m,[at(0,y,z) for y,z in ((w/2,0),(-w/2,0),(-w/2,h),(w/2,h))],u,v)
    traverses(k,art,mast)
    for j,d in enumerate(range(-48,8480,8)):
        for side in (-1,1):
            # Dashed edge lines, with wider gaps where the Sault road joins.
            if side>0 or not 1710<d<1802:
                v=side*2.73
                for shift in (-3,1):
                    pts=[k.road.pos(d+shift+x,v+off,.071) for x,off in ((0,-.076),(2.6,-.076),(2.6,.076),(0,.076))]
                    art.face(pts,(white,)*4)
            if d < 2400 and not (1650<d<1870 and side<0):
                for row in range(5):
                    dist=d+k.rng.uniform(-3.8,3.8)
                    offset=side*(6.9+row*6.1+k.rng.uniform(-1.8,1.8))
                    base=ground(dist,offset)-elevation(dist)-1.04
                    height=k.rng.uniform(7.2,15.9)*(1-.78*smooth(1510,2270,dist))
                    if k.rng.random()<smooth(1690,2360,dist):continue
                    at,h=site(k,dist,offset)
                    idx=k.rng.randrange(4)
                    tree=lambda x,y,z:at(x,y,z+base)
                    card(trees,tree,height*.72,height,idx/4,(idx+1)/4)
                    if row<2:
                        card(trees,lambda x,y,z:tree(y,x,z),height*.69,height*.96,idx/4,(idx+1)/4)
            elif d>2390 and d<6440 and k.rng.random()<.66-.000145*(d-2390):
                v=side*k.rng.uniform(7.7,26)
                at,h=site(k,d,v)
                base=ground(d,v)-elevation(d)-.63
                size=k.rng.uniform(1.1,3.6)
                card(trees,lambda x,y,z:at(x,y,z+base),size*1.24,size,0,.25)
        if d>2400 and j%7==0:
            idx=(j//7)%4;lane=k.rng.uniform(-1.0,1.0)
            pts=[k.road.pos(d+x,lane+v,.09) for x,v in ((-1.85,1.30),(-1.85,-1.30),(1.85,-1.30),(1.85,1.30))]
            panel(chalk,pts,idx/4,(idx+1)/4)
        if j%7==0 and (d<470 or 6890<d<7130 or d>7950):
            at,h=site(k,d,-4.35 if j%2 else 4.45);idx=j%4
            card(fans,at,3.65,1.96,idx/4,(idx+1)/4)
    milestones(k,art,signs)
    terrace(k,art,signs)
    spring(k,art,signs)
    memorial(k,art,signs)
    summit(k,art,mast,signs,vista)
    for j in range(80):
        a=j*math.tau/80;b=(j+1)*math.tau/80;u=j%20/20;v=u+.05
        if j//20%2:u,v=1-u,1-v
        def e(t,z):return 3100+8200*math.cos(t),7800*math.sin(t),z
        # Carry the sky above the steepest climbing view. Keep its horizon level.
        picture(vista,(e(a,-2900),e(b,-2900),e(b,3640),e(a,3640)),((u,0),(v,0),(v,.86),(u,.86)))
        picture(vista,(e(a,3640),e(b,3640),e(b,11200),e(a,11200)),((u,.86),(v,.86),(v,1),(u,1)))
    return {'efforts':0}

THEME={'lay':route,'road_builder':road,'land_builder':land,'road_half_width':3.1,'terrain':{'sea':False},'land':{'mid':0xD4D0C2},'sky':[0xCED7DA,0xAEC6D8,0x80ABCE,0x558BBF,0x376EA6],'haze':0xC8D0CE,'light':[0xFFF1D4,1.48],'fill':[0xCDDEEC,0xB1AA91],'sun_altitude':.87,'sun_azimuth':-.85}
