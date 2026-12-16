"""The Torricelle, Adige and Verona amphitheatre finish."""
import math
from arenberg import beam
from iten_landmarks import site, pictured, picture
from worldkit import Painted, lin

PROFILE=[[0, 86], [700, 110], [2400, 203], [4200, 273], [5100, 251], [6310, 186], [8500, 107], [10000, 66], [11430, 63], [12800, 62], [14400, 67], [16720, 61], [19000, 65], [21850, 60], [24000, 61]]

def elevation(d):
    for (a,z),(b,y) in zip(PROFILE,PROFILE[1:]):
        if d<=b:return z+(y-z)*max(0,(d-a)/(b-a))
    return PROFILE[-1][1]

def heading(d):
    return (.48*math.sin(d/443)+.18*math.sin(d/181))*min(1,max(0,(23760-d)/230),max(0,min(1,(abs(d-11460)-75)/120)))

def route(course,theme,bc):
    stages=bc.stages(course['plan']);length=stages[-1]['to'];rows=[];x=y=0
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;h=heading(d)
        rows.append(dict(d=d,x=x,y=y,z=elevation(d),h=h,k=heading(d+.5)-heading(d-.5),g=100*(elevation(d+.5)-elevation(d-.5))))
        x+=bc.STEP*math.cos(heading(d+.5*bc.STEP));y+=bc.STEP*math.sin(heading(d+.5*bc.STEP))
    return rows,stages,length,sum((s['to']-s['from'])*s['level'] for s in stages)/length,1

def ground(d,v):
    if abs(d-11460)<53:
        return elevation(d)-7.5
    if abs(d-11460)<78:
        return elevation(d)-.22-(78-abs(d-11460))*.29
    hill=max(0,min(1,(9600-d)/1400))
    edge=max(0,abs(v)-6)
    return elevation(d)-.24+hill*edge*(.18 if v>0 else -.28)+hill*min(1,edge/12)*math.sin(d/67+v/18)

def road(r,st,length,col,bc):
    stone=bc.Builder('VeronaMarble','terrain');tarmac=bc.Builder('TorricelleRoad','terrain')
    for m in (stone,tarmac):m.colours=[];m.uvs=[]
    for i in range(len(r.s)-1):
        m=tarmac if r.s[i]['d']<10340 else stone
        w=3.45;pts=[r.at(j,v,.045) for j,v in ((i,-w),(i+1,-w),(i+1,w),(i,w))]
        picture(m,pts,[(x/6,y/6) for x,y,z in pts])
    tarmac.build(col);stone.build(col)

def land(r,col,theme,bc):
    m=bc.Builder('VeronaLand','terrain');m.colours=[];m.uvs=[];last=None
    for i in range(0,len(r.s),3):
        d=r.s[i]['d'];row=[]
        for v in (-180,-85,-40,-15,-5,-3,0,3,5,15,40,85,150):
            n=max(-32,min(v,32));x,y,_=r.at(i,n);y+=v-n;row.append((x,y,ground(d,v)))
        if last:
            for a,b,c,e in zip(last,last[1:],row[1:],row):
                pts=(a,e,c,b);picture(m,pts,[(x/9,y/9) for x,y,z in pts])
        last=row
    return m.build(col),lambda x,y:elevation(r.s[r.tree.find((x,y,0))[1]]['d'])-.24

def scenery(k):
    art=Painted(k);fronts=pictured(k,'VeronaFacades');crowd=pictured(k,'VeronaTifosi');hills=pictured(k,'TorricelleVista')
    masonry=pictured(k,'ArenaStone');water=pictured(k,'AdigeWater');paving=pictured(k,'ListonPaving');finish=pictured(k,'VeronaSigns')
    rose,brick,cream,wood,iron,green,pink=map(lin,(0xC79783,0xA76B50,0xE0D2AE,0x7D6249,0x555A59,0x516C41,0xCD577B))
    def panel(m,pts,u,v):picture(m,pts,((u,0),(v,0),(v,1),(u,1)))
    def stone_face(pts):
        picture(masonry,pts,[(x*.21+z*.18,y*.21+z*.22) for x,y,z in pts])
    def arch(at,wide,depth,spring,rise,colour,segments=13):
        # Voussoirs retain the open span. Darker undersides give the arcade depth.
        inner=wide/2;outer=inner+.54
        for j in range(segments):
            a=math.pi*j/segments;b=math.pi*(j+1)/segments
            def pt(t,r,v):return at(r*math.cos(t),v,spring+rise*r/inner*math.sin(t))
            c=tuple(ch*(.90+.10*((j*5)%7)/6) for ch in colour[:3])+(1,)
            for v in (-depth/2,depth/2):
                stone_face((pt(a,inner,v),pt(a,outer,v),pt(b,outer,v),pt(b,inner,v)))
            stone_face((pt(a,inner,-depth/2),pt(b,inner,-depth/2),pt(b,inner,depth/2),pt(a,inner,depth/2)))
    # A front-facing bay uses u along the facade, v into the opening.
    chalk, dark, tile, sage, pine, ochre, wine = map(lin, (
        0xF4E1C2, 0x352C31, 0xA24D35, 0x789155, 0x254A37, 0xEDAE51, 0xA83B44))

    def surface(points, colour):
        art.face(points, (colour,) * len(points))

    def vault(frame, width, depth, spring, rise, top, colour, trim, segments=12):
        # Close the spandrels and shade the intrados, leaving the street open.
        for i in range(segments):
            a, b = math.pi*i/segments, math.pi*(i+1)/segments
            def edge(t, y, extra=0):
                return frame((width/2+extra)*math.cos(t), y,
                             spring+(rise+extra)*math.sin(t))
            def cap(t, y):
                return frame((width/2+.32)*math.cos(t), y, top)
            for y in (0, depth):
                rim = [edge(a,y),edge(a,y,.32),edge(b,y,.32),edge(b,y)]
                web = [rim[1],cap(a,y),cap(b,y),rim[2]]
                for pts, c in ((rim,trim if i%2 else chalk), (web,colour)):
                    surface(pts if y == 0 else pts[::-1],c)
            surface([edge(a,0),edge(b,0),edge(b,depth),edge(a,depth)], dark)

    def tooth(at, cx, cy, z, width, depth, height, yaw, colour):
        art.box(at(cx,cy,z),(depth,width,height*.61),yaw,colour)
        for side in (-1,1):
            a,b = cy,cy+side*width/2
            for dx in (-depth/2,depth/2):
                tri = (at(cx+dx,a,z+height*.6),at(cx+dx,b,z+height*.6),at(cx+dx,b,z+height))
                surface(tri if dx*side>0 else tri[::-1],colour)
            surface([at(cx+x,y,z+height*f) for x,y,f in
                     ((-depth/2,a,.6),(depth/2,a,.6),(depth/2,b,1),(-depth/2,b,1))][::side],colour)

    def dial(at, x, y, z, r):
        for radius, offset, colour in ((r,0,chalk),(r*.91,.035,iron),(r*.77,.06,cream)):
            for i in range(24):
                a,b = math.tau*i/24, math.tau*(i+1)/24
                surface((at(x-offset,y,z),at(x-offset,y+radius*math.cos(b),z+radius*math.sin(b)),
                         at(x-offset,y+radius*math.cos(a),z+radius*math.sin(a))),colour)
        for i in range(12):
            t = math.tau*i/12
            beam(art,*[at(x-.09,y+f*r*math.cos(t),z+f*r*math.sin(t)) for f in (.68,.89)],.055*r,dark)
        for u,v in ((.48,.37),(-.27,.65)):
            beam(art,at(x-.12,y,z),at(x-.12,y+u*r,z+v*r),.075*r,dark)

    trees=pictured(k,'VeronaGroves')
    vines=pictured(k,'VeronaVines')
    rock=pictured(k,'VeronaWalls')
    shadows=pictured(k,'VeronaShade')

    def foliage(at,height,width,u,v):
        for t in (.32,1.89):
            a,b=math.cos(t)*width/2,math.sin(t)*width/2
            panel(trees,[at(-a,-b,-.4),at(a,b,-.4),at(a,b,height),at(-a,-b,height)],u,v)

    def cypress(at, height):
        foliage(at,height,height*.53,.56,.999)

    def broadleaf(at,scale):
        foliage(at,scale*6.61,scale*7.31,.005,.55)

    def villa(at,h,idx,w,height):
        art.box(at(0,0,-1.8),(w,7,height+1.8),h,(ochre,rose,cream,brick)[idx])
        art.roof(at(0,0,height),w+.38,7.54,1.58,h,tile)
        for side in (-1,1):
            panel(fronts,[at(x,side*3.54,z) for x,z in
                          ((-w/2,0),(w/2,0),(w/2,height),(-w/2,height))],idx/4,(idx+1)/4)
        art.box(at(2,.55,height+1),(.68,.76,1.54),h,rose)

    def hillside():
        def seated(d, v):
            at,h = site(k,d,v)
            base = ground(d,v)-elevation(d)
            return lambda x,y,z: at(x,y,z+base),h

        for j,d in enumerate(range(-48,9280,12)):
            # Tier the verge rather than floating a single trellis over the slope.
            for side in (-1,1):
                wall = (side>0 or j%13<8) and abs(d-6310)>46
                if wall:
                    v = side*4.53
                    def lip(s,t,z):
                        return k.road.pos(s,v+t,ground(s,v)-elevation(s)+z)
                    top = 1.24 if side>0 else .87
                    picture(rock,[lip(s,0,z) for s,z in ((d,-.42),(d+12,-.42),(d+12,top),(d,top))],
                            [(0,0),(3,0),(3,1),(0,1)])

                    stone_face([lip(s,side*t,top) for s,t in ((d,0),(d+12,0),(d+12,.51),(d,.51))])
                    if side>0 and j%4==0:
                        tree,_=seated(d+2,6.3)
                        cypress(tree,6.63+j%4)
                    if j%4:
                        beam(art,lip(d,0,top),lip(d+12,0,top),.115,cream)
                if j%5 == (1 if side>0 else 3):
                    tree,h = seated(d+3,side*(6+j%4))
                    cypress(tree,7.1+j%5)
                if (j+side)%7==0 or (d<350 or 6100<d<6560) and j%3==0:
                    tree,h = seated(d,side*(9+j%4))
                    broadleaf(tree,.83+(j%5)*.09)

            if j%4!=1:
                tree,_=seated(d-2,17+j%11)
                broadleaf(tree,1.31+j%5*.22)
            if j%5==1:
                # Bake a tapered shadow across the road, projected along the grade.
                dx=3+j%4
                previous = None
                for offset,width,v in ((0,.68,3.4),(dx,1,-.3),(dx*1.2,.08,-3.21)):
                    a=k.road.pos(d+offset-width+3,v,.067)
                    b=k.road.pos(d+offset+width+3,v,.067)
                    if previous:
                        picture(shadows,(*previous,b,a),((0,0),(1,0),(1,1),(0,1)))
                    previous=a,b
            if j%10<7 and not 4100<d<4300:
                for level in range(3):
                    v = 7.1+4.25*level
                    def post(s,w,z):
                        return k.road.pos(s,v+w,ground(s,v)-elevation(s)+z)
                    beam(art,post(d,0,-.95),post(d,0,2.23),.14,wood)
                    beam(art,post(d,-1,1.95),post(d,1,2.32),.11,cream)

                    panel(vines,[post(s,0,z) for s,z in
                                ((d,-.69),(d+12,-.69),(d+12,3.08),(d,3.08))],0,1)
            if j%25==9:
                house,h = seated(d,26)
                villa(house,h,(j//25)%4,14,8.2)
                for dx in (-10,11):
                    tree,_ = seated(d+dx,23)
                    cypress(tree,11)

        at,h = seated(4235,18)
        for z,r0,r1,height,c in ((-5,10,10,7.4,rose),(2.4,10,8.5,1,cream),(3.4,8.5,8.5,5.9,cream),(9.3,8.7,8.7,.35,chalk)):
            art.tube(at(0,0,z),r0,r1,height,c,c,32,cap=c)
        for i in range(16):
            a = math.tau*i/16
            art.box(at(8.49*math.cos(a),8.49*math.sin(a),5.26),(.14,1.03,1.12),h+a,dark)

        # San Leonardo sits below the descent, clear of the rider's view of the river.
        at,h = seated(6388,-50)
        bronze=lin(0x527974)
        for z,r0,r1,height,c in ((-12,16,16,12.5,green),(.5,11.1,11.1,5.8,ochre),
                                   (6.3,11.4,7,1.8,tile),(7.2,7.5,7.5,4.3,ochre),
                                   (11.5,8,8,.47,chalk),(11.97,7.8,2.4,3.1,bronze),
                                   (15.07,2.35,2.35,2.23,cream),(17.3,2.6,.24,1.28,bronze)):
            art.tube(at(0,0,z),r0,r1,height,c,c,24,cap=c)
        for i in range(24):
            t = i*math.tau/24
            def polar(r,z):return at(r*math.cos(t),r*math.sin(t),z)
            art.box(polar(7.53,7.7),(.48,.45,3.82),h+t,cream)
            art.box(polar(11.12,1.2),(.22,1.22,3.9),h+t,pine)
            if i%2==0:
                beam(art,polar(7.85,12),polar(2.41,15.11),.14,cream)
                art.box(polar(2.36,15.4),(.18,.64,1.38),h+t,dark)
                cypress(lambda x,y,z:polar(14,.4+z),7+i%4)
        for j in range(11):
            house,h = seated(6280+19*j,-68-j%3*9)
            grove,_ = seated(6278+19*j,-23-j%5*3)
            broadleaf(grove,.88+j%4*.17)
            if j not in (4,5,6,7):villa(house,h,j%4,17,5.5+j%4)

    hillside()
    for j,d in enumerate(range(10302,23890,18)):
        if 10300<d<23680 and abs(d-11460)>95 and not 21800<d<22055 and not 16685<d<16840:
            for side in (-1,1):
                v=side*(18 if d>21400 else 12.4);at,h=site(k,d,v);idx=(j+side)%4;w=17.8;high=(8.2,10.1,12.3,9.5)[idx]
                art.box(at(0,side*3.1,-.32),(w,6.2,high),h,(rose,cream,brick,cream)[idx])
                art.roof(at(0,side*3.1,high-.32),w,6.4,1.15,h,brick)
                panel(fronts,[at(x,-side*.05,z) for x,z in ((-w/2,0),(w/2,0),(w/2,high),(-w/2,high))],idx/4,(idx+1)/4)
                panel(fronts,[at(-w/2-.04,y,z) for y,z in ((side*6,0),(0,0),(0,high),(side*6,high))],idx/4,(idx+1)/4)
        if 19500<d<23929 and abs(d-21903)>10 and (j%2==0 or d>23745 or 21772<d<21903):
            for side in (-1,1):
                at,h=site(k,d,side*4.7)
                art.box(at(0,0,.08),(11,.09,1.01),h,pink)
                for dx in (-5.4,0,5.4):
                    art.box(at(dx,0,-.15),(.078,.1,1.47),h,iron)
                    art.box(at(dx,0,-.08),(.095,.8,.11),h,iron)
                for shift in (-2.5,2.5):
                    panel(crowd,[at(x+shift,side*.49,z) for x,z in ((-2.5,0),(2.5,0),(2.5,2.23),(-2.5,2.23))],0,1)
    # The river lies below the bridge deck. It continues around the bend to each bank.
    at,h=site(k,11460)
    for v in range(-400,401,8):
        def flow(y,edge):
            x=15*math.sin(y/94)+edge*(46+3*math.sin(y/51));return at(x,y,-6.4)
        pts=(flow(v,-1),flow(v,1),flow(v+8,1),flow(v+8,-1));picture(water,pts,[(x/8,y/8) for x,y,z in pts])
    at,h=site(k,6350,-74)
    for x in range(-150,170,10):
        y=24*math.sin(x/131)
        pts=[at(x+dx,y+v,-26) for dx,v in ((0,-12),(10,-12),(10,12),(0,12))]
        picture(water,pts,[(a/8,b/8) for a,b,z in pts])
    at,h=site(k,11460)
    for j in range(5):
        u=-40.8+j*20.4
        arch(lambda x,y,z:at(u+x,y,z-6.3),18.9,7.2,.9,4.9,brick if j in (1,2) else cream)
        for side in (-1,1):
            art.box(at(u,side*3.44,-.65),(20.45,.62,1.53),h,rose)
            art.box(at(u,side*3.44,.84),(20.45,.76,.16),h,cream)
        art.box(at(u-10.2,0,-6.6),(1.5,7.55,6.05),h,cream)
    def waterfront():
        # The camera faces the city. Keep the stone reveal centred over the road.
        at,h=site(k,11512)
        for side in (-1,1):
            art.box(at(0,side*4.58,-2),(6.4,2.16,6.1),h,cream)
            art.box(at(0,side*4.63,3.72),(6.75,2.43,.37),h,chalk)
            art.box(at(0,side*4.73,4),(6.38,1.87,4.26),h,cream)
            for z in (1,2.3,5.1,6.7):
                art.box(at(-3.24,side*4.75,z),(.14,1.67,.22),h,rose)
        vault(lambda u,v,z:at(v-3.2,-u,z),7.1,6.4,4,3.43,8.28,cream,rose,18)
        art.box(at(0,0,8.22),(6.4,11.3,15.11),h,brick)
        for z in (11,17.3):
            art.box(at(-3.25,0,z),(.2,2.31,3.92),h,cream)
            art.box(at(-3.39,0,z+.19),(.16,1.82,3.47),h,dark)
            art.box(at(-3.51,0,z+.19),(.09,.095,3.47),h,wood)
            for j in (1.1,2.65):
                art.box(at(-3.53,0,z+j),(.1,1.89,.11),h,wood)
        art.box(at(-3.64,0,10.95),(1.15,3.43,.24),h,chalk)
        for j in range(-6,7):
            art.box(at(-4.18,j*.266,11.14),(.08,.065,1.29),h,iron)
        art.box(at(-4.18,0,12.39),(.1,3.35,.12),h,iron)
        art.box(at(0,0,22.97),(6.6,11.5,.55),h,rose)
        for y in (-5,-1.67,1.67,5):
            for x in (-2.58,2.58):
                art.box(at(x,y,23.49),(1.29,1.21,3.79),h,brick)
        art.box(at(0,0,27.23),(7.74,12.83,.41),h,wood)
        art.roof(at(0,0,27.61),12.94,8,1.43,h+math.pi/2,tile)

        # Alternate recessed shutters, narrow balconies and different roof levels.
        for side in (1,-1):
            edge=5.64
            for j,w in enumerate((11,8,14,10,13,12,15,9,11,12,10,11)):
                u=side*(edge+w/2)
                edge+=w
                x=(-2.84,.46,-.9,2.2)[j%4]
                high=(17.1,14.3,16,12.1,15.4,13.6)[j%6]+side*.64
                colour=(ochre,rose,tile,cream,brick,ochre)[(j+(3 if side<0 else 0))%6]
                art.box(at(x+5,u,-5.9),(10,w,high+5.9),h,colour)
                art.roof(at(x+5,u,high),w+.42,10.53,1.41,h+math.pi/2,tile)
                art.box(at(x+3,u+.3*w,high+.7),(.62,.68,1.94),h,rose)
                art.box(at(x+3,u+.3*w,high+2.58),(.83,.86,.2),h,wood)
                art.box(at(x,u,high-.4),(.54,w,.35),h,chalk)
                art.box(at(-.4,u,-7),(7,w+.03,5.78),h,rose)
                art.box(at(-3.7,u,-1.41),(.73,w+.03,.25),h,cream)
                picture(rock,[at(-3.94,u+b,z) for b,z in
                              ((-w/2,-6.6),(w/2,-6.6),(w/2,-1.42),(-w/2,-1.42))],
                        ((0,0),(2,0),(2,1),(0,1)))
                if j%3!=0:
                    broadleaf(lambda a,b,z:at(a-4,u+b,-2+z),.77+j%4*.19)
                if j%3==0:
                    for row in (0,1):
                        panel(vines,[at(-4.04,u+b,z+row*1.02) for b,z in
                                     ((-5,-3.72),(5,-3.72),(5,.24),(-5,.24))],0,1)
                for row in range(4):
                    z=high-(row+1)*high/4+.39
                    for col in (-1,0,1):
                        y=u+col*w*.29
                        art.box(at(x-.06,y,z),(.21,1.55,2.35),h,cream)
                        art.box(at(x-.23,y,z+.18),(.15,1.22,2.04),h,dark)
                        if (col+row+j)%3:
                            for q in (-1,1):
                                art.box(at(x-.23,y+q*.94,z+.18),(.16,.55,2.02),h,pine)
                    if (row+j)%3==1:
                        art.box(at(x-.63,u,z), (1.41,w*.82,.22),h,cream)
                        art.box(at(x-1.23,u,z+.85),(.13,w*.78,.14),h,iron)
                        for col in range(-4,5):
                            art.box(at(x-1.23,u+col*w*.093,z+.22),(.11,.1,.69),h,iron)
                            if j%2==0:
                                art.box(at(x-1.31,u+col*w*.093,z+.31),(.4,.86,.46+.13*(col%3)),h,green)

        for side in (-1,1):
            for d in (11532,11548):
                front,h=site(k,d,side*10.3)
                villa(front,h,2 if side>0 else 0,16,14.83)
        # The cathedral's pale octagonal lantern stands above the right bank.
        at,h=site(k,11585,-77)
        for z,w,up in ((-4,14,39),(35,16,1.48),(36.48,13.5,5.56),(42,14,.87)):
            art.box(at(0,0,z),(w,w,up),h,chalk)
        for x in (-6,6):
            for y in (-6,6):
                art.tube(at(x,y,42.7),.86,.09,4.87,cream,chalk,4)
        for i in range(8):
            a=i*math.pi/4
            art.tube(at(5.5*math.cos(a),5.5*math.sin(a),42.75),.93,.87,10.4,cream,chalk,8)
        art.tube(at(0,0,43),3,3,9.8,dark,iron,8)
        art.tube(at(0,0,53),6.6,6.5,2.6,cream,chalk,8,cap=cream)
        art.tube(at(0,0,55.6),6.53,4.8,1.1,rose,cream,8,cap=chalk)

    waterfront()
    shop_shade,h=site(k,11512)
    art.box(shop_shade(0,0,5.81),(.39,.39,.55),h,iron)
    art.box(shop_shade(0,0,6.36),(.07,.07,1.21),h,iron)
    for side in (-1,1):
        for d in range(11409,11511,3):
            at,h = site(k,d+1.5,side*2.98)
            art.box(at(0,0,-.18),(3.01,.48,.33),h,chalk)
            for layer in range(4):
                art.box(at(0,side*.145,.18+layer*.17),(3.01,.11,.155),h,brick)

    def lamp(d,offset):
        at,h=site(k,d,offset)
        art.tube(at(0,0,-.32),.16,.078,4.55,iron,iron,7)
        art.tube(at(0,0,-.32),.32,.23,1.02,iron,iron,8,cap=iron)
        for q in (-1,0,1):
            u=abs(q)
            beam(art,at(0,0,3.39),at(0,.81*q,4.25-.44*u),.075,iron)
            art.tube(at(0,.81*q,4.23-.44*u),.15,.34,.35,iron,chalk,8,cap=chalk)
            art.tube(at(0,.81*q,4.57-.44*u),.36,.04,.21,iron,dark,8)
    def shopfronts(start, count, side, offset, merchant=False):
        for j in range(count):
            d=start+18*j
            at,h=site(k,d,side*offset)
            tall=13 if merchant else 16+2*((j+side)%3)
            facade=brick if merchant else (ochre,cream,rose,ochre,cream)[(j+2*side)%5]
            art.box(at(0,side*5,-.52),(18.2,5.3,6),h,wood)
            art.box(at(0,side*3.83,5.45),(18.11,7.62,tall-5.45),h,facade)
            art.box(at(0,side*3.83,5.3),(18.33,7.95,.36),h,cream)
            art.roof(at(0,side*3.83,tall),18.74,8.36,1.37,h,tile)
            if merchant:
                for i in range(10):
                    tooth(lambda x,y,z:at(y,x,z),0,-8.1+1.8*i,tall-.25,1.05,1,1.61,h+math.pi/2,brick)
            else:
                art.box(at(0,0,tall-.61),(18.42,.88,.4),h,chalk)
                art.box(at(0,0,9.9),(18.3,1.82,.25),h,chalk)
                art.box(at(0,-side*.85,11.1),(18.18,.12,.1),h,iron)
                for q in range(-14,15):
                    art.box(at(q*.61,-side*.84,10.15),(.065,.065,.95),h,iron)
                    if (q+j)%5<3:
                        art.box(at(q*.61,-side*.75,10.33),(.69,.56,.45),h,green)
            for i in range(4):
                x=i*4.5-6.75
                vault(lambda u,v,z:at(x+side*u,side*v,z),3.84,2.41,3.01,1.91,5.51,
                      facade,brick if merchant else cream,10)
                for q in (-1,1):
                    if q<0 and i:continue
                    art.box(at(x+q*2.25,side*.74,-.42),(.69,1.51,3.55),h,cream)
                    art.box(at(x+q*2.25,side*.74,2.83),(.85,1.71,.26),h,chalk)
                art.box(at(x,side*2.29,-.3),(3.52,.19,3.92),h,dark)
                if merchant:
                    for q in (-1,1):
                        art.box(at(x+.63*q,-side*.04,7.96),(1.16,.18,2.49),h,dark)
                        vault(lambda u,v,z:at(x+.63*q+side*u,side*(v-.24),z),1.1,.21,
                              10.43,.63,11.46,brick,brick,8)
                    art.box(at(x,0,7.88),(3,.66,.21),h,cream)
                else:
                    for z in range(7,tall-1,4):
                        art.box(at(x,0,z),(1.79,.22,2.64),h,cream)
                        art.box(at(x,-side*.16,z+.18),(1.48,.16,2.26),h,dark)
                        for q in (-1,1):
                            art.box(at(x+q*1.07,-side*.15,z+.18),(.54,.23,2.31),h,pine)
                    if j%2:
                        for z in (6.11,12.74):
                            art.box(at(x,0,z),(4.57,.55,.26),h,cream)
                    awning=(pine,chalk,wine,cream)[(j+side)%4]
                    art.box(at(x,-side*.74,2.84),(3.92,2.31,.18),h,awning)
                    art.box(at(x,-side*1.83,2.49),(3.93,.16,.37),h,awning)

    def fountain(d,offset,alps=False):
        at,h=site(k,d,offset)
        r=4.2 if alps else 2.7
        art.tube(at(0,0,-.29),r,r,.5,cream,rose,28,cap=rose)
        art.tube(at(0,0,.2),r*.8,r,.54,rose,cream,28,cap=chalk)
        art.tube(at(0,0,.75),r*.93,r*.93,.07,iron,iron,28,cap=lin(0x538B89))
        if alps:
            for j in range(12):
                t=math.tau*j/12
                art.tube(at(math.cos(t),math.sin(t),.8),.73,.11,.96,chalk,cream,5)
                def jet(a):
                    dr=1.26+2.56*a
                    return at(dr*math.cos(t),dr*math.sin(t),1.5+10*a*(1-a)-.68*a)
                for n in range(9):
                    beam(art,jet(n/9),jet((n+1)/9),.048,chalk)
        else:
            for z,r0,r1,up in ((.82,.66,.38,1.57),(2.39,.48,1.41,.44),(2.83,.49,.27,1.74),
                               (4.57,.3,.17,.36),(4.93,.22,.24,.4),(5.33,.28,.35,.18)):
                art.tube(at(0,0,z),r0,r1,up,chalk,cream,12,cap=cream)
            for q in (-1,1):
                beam(art,at(0,.21*q,4.54),at(-.29,.55*q,4.14),.18,cream)

    def market():
        shopfronts(16701,8,1,22)
        shopfronts(16700,4,-1,11)
        shopfronts(16772,3,-1,11,True)
        shopfronts(16826,1,-1,11)
        fountain(16742,7.48)
        for j in range(9):
            at,h=site(k,16731+j*10,-7.98)
            for q in (-1,1):
                art.tube(at(q*1.27,0,-.21),.43,.61,1.02,brick,rose,9,cap=wood)
                art.tube(at(q*1.27,0,.79),.53,.71,.62,pine,green,8)
                art.tube(at(q*1.27,0,1.41),.71,.23,.42,green,sage,8,cap=sage)
        for d in range(16728,16831,22):lamp(d,-6.67)
        for j in range(23):
            d=16705+4.85*j
            if 16736<d<16750:continue
            for line in range(2+(j%4==1)):
                at,h=site(k,d+.3*line,6.73+4.46*line+.4*math.sin(j))
                h+=.08*math.sin(j*.79)
                art.box(at(0,0,-.29),(3.65,1.91,1.17),h,wood)
                art.box(at(0,0,.84),(3.96,2.16,.12),h,pine)
                for q in range(5):
                    x=q*.72-1.43
                    c=(ochre,wine,sage,lin(0xD36938),brick)[(q+j+line)%5]
                    art.box(at(x,-1,.17),(.66,.08,.62),h,c)
                    art.box(at(x,-.67,.94),(.65,.67,.18),h,cream)
                    art.tube(at(x,-.67,1.12),.32,.21,.21,c,c,7,cap=c)
                art.tube(at(0,0,.95),.073,.055,2.36,wood,wood,6)
                shade=2.45+.18*math.sin(j*1.382)
                art.tube(at(0,0,shade-.17),2.43,2.43,.17,cream,chalk,10)
                art.tube(at(0,0,shade),2.43,.08,.79,chalk,cream,10,cap=cream)
                if line==0 and j%3==1:
                    panel(crowd,[at(x,-1.61,z) for x,z in ((-1.7,0),(1.7,0),(1.7,1.88),(-1.7,1.88))],0,1)

        # The dial faces into the piazza under three arched lights and an octagonal bell room.
        at,h=site(k,16801,26)
        art.box(at(0,0,-.6),(9.3,9.3,39.6),h,brick)
        for j in range(23):art.box(at(0,0,j*1.08+.69),(9.36,9.36,.25),h,cream)
        dial(at,-4.72,0,31.4,3.78)
        dial(lambda x,y,z:at(-y,x,z),-4.72,0,31.4,3.78)
        for z,w,up in ((38.61,10,.57),(45.14,10.2,.72),(45.86,11,.58)):
            art.box(at(0,0,z),(w,w,up),h,cream)
        for j in range(4):
            t=math.pi*j/2
            def face(u,v,z):return at(u*math.cos(t)-v*math.sin(t),u*math.sin(t)+v*math.cos(t),z)
            for q in (-4.13,-1.38,1.38,4.13):
                art.box(face(q,-4.13,39.12),(.8,.8,6.18),h,brick)
            for q in (-2.76,0,2.76):
                vault(lambda u,v,z:face(u+q,v-4.56,z),2.03,.86,42.81,1.15,45.2,brick,brick,8)
        art.tube(at(0,0,46.44),4.68,4.68,2.9,brick,brick,8,cap=cream)
        for j in range(16):
            t=j*math.tau/16
            art.tube(at(4.24*math.cos(t),4.24*math.sin(t),49.34),.33,.33,5.49,chalk,cream,7)
        art.tube(at(0,0,49.38),2,2,4.91,dark,iron,8,cap=iron)
        art.tube(at(0,0,54.8),4.94,4.94,.71,cream,chalk,8)
        art.tube(at(0,0,55.51),5,.24,1.45,tile,brick,8,cap=iron)
        art.tube(at(0,0,56.96),.083,.05,2.91,iron,iron,6)

    market()
    def bra():
        at,h=site(k,21903)
        for v in (0,10):
            vault(lambda u,x,z:at(x-1.73,v-u,z),7.7,3.46,5.48,3.85,10.23,cream,rose,18)
        for v in (-5,5,15):
            art.box(at(0,v,-.31),(3.48,2.32,6.02),h,cream)
            art.box(at(0,v,5.06),(3.79,2.46,.32),h,chalk)
            art.box(at(0,v,5.46),(3.43,1.73,4.82),h,cream)
        art.box(at(0,5,10.21),(3.6,22.2,2.49),h,brick)
        for i in range(9):
            tooth(at,0,-5.4+2.6*i,12.68,1.68,3.55,2.13,h,brick)
        dial(at,-1.88,5,10.08,1.61)
        art.box(at(-1.84,5,6.75),(.31,.82,1.22),h,chalk)
        # The tower and gate meet along the right springing.
        cx,cy=1,-10.43
        art.tube(at(cx,cy,-.45),5.84,5.84,27.82,wood,brick,5,cap=brick)
        art.tube(at(cx,cy,27.37),6.03,6.03,.61,brick,brick,5,cap=brick)
        for i in range(5):
            a=math.tau*i/5-h
            for j in range(16):
                art.box(at(cx+5.81*math.cos(a),cy+5.81*math.sin(a),j*1.67),
                        (.44,1.34,.54),h+a,cream)
            for v in (-2.62,0,2.62):
                b=a+math.pi/5
                art.box(at(cx+4.56*math.cos(b)-v*math.sin(b),cy+4.56*math.sin(b)+v*math.cos(b),27.94),
                        (1.36,1.32,2.5),h+b,brick)
        shopfronts(21818,5,1,15)
        shopfronts(21816,5,-1,9.5)
        shopfronts(21904,8,1,16.3)
        shopfronts(21921,7,-1,25.8)
        fountain(21967,-14,True)
        for side in (-1,1):
            for d in (21855,21876,21897,21928,21954,21980,22006):lamp(d,side*6.91)
            for d in (23818,23844,23870,23896,23922):
                lamp(d,side*9.82)
                at,h=site(k,d,side*18.74)
                broadleaf(at,1.89)
            shopfronts(23728,10,side,27)
            for d in range(23929,23990,12):
                at,h=site(k,d,side*59)
                broadleaf(at,1.94)
        for j in range(23):
            d=21916+j*5.14
            at,h=site(k,d,10)
            art.box(at(0,0,-.17),(.15,.14,2.95),h,iron)
            art.box(at(0,0,2.68),(5.19,4.12,.21),h,pine)
            art.roof(at(0,0,2.88),5.22,4.2,.52,h,pine)
            for x in (-1.33,1.33):
                art.box(at(x,-.4,-.21),(.19,.19,1.09),h,wood)
                art.box(at(x,-.4,.82),(1.4,1.14,.16),h,wine if j%3 else cream)
            d=21916+j*6
            if abs(d-21967)>8:
                tree,h=site(k,d,-12.2-j%3)
                broadleaf(tree,1.72+.18*(j%3))
                art.tube(tree(0,0,-.28),2.31,1.81,1.42,pine,green,10,cap=green)
    bra()
    def arena():
        at,h=site(k,24000)
        def rim(t,rx,ry,z):
            return at(rx*math.cos(t),ry*math.sin(t),z)

        # A surviving four-bay fragment of the outer ring rises above the stands.
        n=72
        for j in range(n):
            m=j*math.tau/n
            t,u=m-math.pi/n,m+math.pi/n
            a,b=rim(t,69,54.5,0),rim(u,69,54.5,0)
            length=math.dist(a[:2],b[:2])
            tx,ty=(b[0]-a[0])/length,(b[1]-a[1])/length
            yaw=math.atan2(ty,tx)
            def bay(x,y,z):
                p=rim(m,69,54.5,z)
                return (p[0]+x*tx-y*ty,p[1]+x*ty+y*tx,p[2])
            end=min(j,n-j,abs(j-36))
            for z,spring,top in ((-.3,3.61,8.29),(8.29,14.1,19.6)):
                if end<2 and z<0:continue
                opening=length-1.17
                art.box(bay(-length/2,1,z),(1.26,2.1,top-z),yaw,rose)
                vault(lambda x,y,e:bay(x,y,e),opening,2.4,spring,opening*.52,top,rose,cream,9)
                art.box(bay(0,2.55,z),(length+.22,.25,top-z),yaw,dark)
                art.box(bay(0,.73,top-.54),(length+.25,2.84,.56),yaw,cream)
            if 62<=j<=65:
                art.box(bay(0,-4.5,18),(length+1,2.76,3),yaw,cream)
                vault(lambda x,y,z:bay(x,y-5.72,z),length-1,2.4,25,2.1,29,cream,rose,12)
                for sign in (-1,1):
                    art.box(bay(sign*length/2,-4.45,20.9),(1.14,2.6,8.5+.3*(j%3)),yaw,cream)
                art.box(bay(0,-4.44,28.65),(length+.95,2.84,.79),yaw,rose)
            if j%6==3:
                art.box(bay(0,1,19.46),(4.21,3.07,2.81),yaw,dark)
                art.box(bay(0,1,22.27),(4.52,3.52,.17),yaw,iron)
            if j%4==1:
                art.box(bay(0,1,19.4),(.14,.14,4.28),yaw,iron)
                for z in (21.4,22,22.6,23.2):
                    art.box(bay(0,1.18,z),(.64,.43,.46),yaw,iron)
                    art.box(bay(0,1.44,z),(.51,.12,.31),yaw,chalk)
            for row in range(44):
                rx=36.5+row*.71
                ry=21.5+row*.71
                z=1.58+row*.41
                if end<=1 and row<17:continue
                a,b=rim(t,rx,ry,z),rim(u,rx,ry,z)
                stone_face((a,b,rim(u,rx+.71,ry+.71,z),rim(t,rx+.71,ry+.71,z)))
                down=z-.41 if row else -.23
                stone_face((a,b,rim(u,rx,ry,down),rim(t,rx,ry,down)))
                if j%6==2:
                    if row%8==1:
                        beam(art,a,rim(t,rx,ry,z+1),.065,iron)
                    beam(art,rim(t,rx,ry,z+1),rim(t,rx+.71,ry+.71,z+1.41),.066,iron)
                elif row%2==1 and (j+row)%13:
                    lo=(j+row//3)%2
                    panel(crowd,[rim(ang,rx+.31,ry+.31,z+dz) for ang,dz in
                                 ((t,0),(u,0),(u,1.81),(t,1.81))],lo,1-lo)

        # The road continues beyond the finish through the opposite arcade.
        for s in (-1,1):
            for x in (36,67):
                vault(lambda u,v,z:at(s*(x+v),-s*u,z),8.68,3.4,3.96,3.66,8.68,rose,cream)
                for q in (-1,1):
                    art.box(at(s*(x+1.78),q*5.43,-.25),(3.61,2.2,8.89),h,cream)
            for q in (-1,1):
                art.box(at(52*s,4.93*q,-.18),(28,1,7.86),h,dark)
            surface([at(x*s,y*s,7.59) for x,y in ((36,5.2),(70,5.2),(70,-5.2),(36,-5.2))],dark)
            for x in (41,49,57,65):
                for q in (-1,1):
                    art.box(at(x*s,4.22*q,-.18),(.91,.5,7.83),h,rose)
                    for z in (.45,3.61):
                        art.box(at(x*s,4.22*q,z),(1.28,.69,.43),h,cream)
                vault(lambda u,v,z:at(s*(x+v),-s*u,z),7.9,.78,4.06,3.06,7.67,wood,rose)
            for q in (-1,1):
                picture(rock,[at(x*s,q*4.41,z) for x,z in ((38,0),(68,0),(68,7.57),(38,7.57))],
                        ((0,0),(4,0),(4,2),(0,2)))
            picture(masonry,[at(x*s,y,.059) for x,y in ((40,-4*s),(69,-4*s),(69,4*s),(40,4*s))],((0,0),(10,0),(10,3),(0,3)))

        # Staging keeps the existing scarves and the player's wheel contact height.
        mat=lin(0xFF79B6)
        for d in range(-40,32,4):
            art.box(at(d+2,0,.047),(4,7.26,.025),h,mat,1)
            for side in (-1,1):
                art.box(at(d+2,side*3.59,.075),(4,.09,.009),h,chalk)
                art.box(at(d+2,side*4.07,-.1),(3.99,.19,.67),h,pink)
                art.box(at(d+2,side*4.07,1.07),(3.99,.22,.08),h,chalk)
                art.box(at(d,side*4.07,-.12),(.11,.32,1.32),h,iron)
                for row in range(3):
                    panel(crowd,[at(x,side*(4.65+row*.86),z+row*.24) for x,z in
                                 ((d,0),(d+4,0),(d+4,2.05),(d,2.05))],row%2,1-row%2)
        art.box(at(0,0,.078),(.34,7.13,.012),h,chalk)
        for side in (-1,1):
            for x in (-24,-8,8,24):
                art.roof(at(x,side*14,3.4),6.9,6.9,1.22,h,iron)
                for dx in (-3,3):
                    for dy in (-3,3):
                        art.box(at(x+dx,side*14+dy,-.25),(.11,.11,3.72),h,iron)
            art.box(at(0,side*4.43,-.12),(1.03,1.15,5.85),h,pink)
            for z in (1.36,2.02,2.68,3.34):
                art.box(at(-.53,side*4.43,z),(.08,1.03,.43),h,chalk)
        vault(lambda u,v,z:at(v-.54,-u,z),7.88,1.03,2.61,1.99,5.91,pink,mat)
        panel(finish,[at(-.59,v,z) for v,z in ((4.65,4.57),(-4.65,4.57),(-4.65,5.87),(4.65,5.87))],.25,1)

    arena()
    for d in range(10320,24150,12):
        if 11388<=d<=11508:continue
        pts=[k.road.pos(a,v,-.035) for a,v in ((d,-26),(d+12,-26),(d+12,26),(d,26))]
        picture(paving,pts,[(x/5,y/5) for x,y,z in pts])
    for j in range(80):
        a=j*math.tau/80;b=(j+1)*math.tau/80;u=j%20/20;v=u+.05
        if j//20%2:u,v=1-u,1-v
        def skyline(t,z):return 10200+19900*math.cos(t),17400*math.sin(t),z
        panel(hills,(skyline(a,-5700),skyline(b,-5700),skyline(b,1800),skyline(a,1800)),u,v)
    return {'efforts':0}

THEME={'lay':route,'road_builder':road,'land_builder':land,'road_half_width':3.45,'terrain':{'sea':False},'land':{'mid':0x9A946F},'sky':[0xFFE9C6,0xCCDEE2,0xA8CDDE,0x72A6C9,0x5888B8],'haze':0xD3D6CC,'light':[0xFFE3BA,1.95],'fill':[0xDBE2EA,0xB7A782],'sun_altitude':.52,'sun_azimuth':-2.38}
