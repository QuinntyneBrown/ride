"""Tsim Sha Tsui waterfront from the Kowloon railway clock tower."""
import math
from arenberg import beam
from iten_landmarks import pictured,picture,site
from worldkit import Painted,lin

PROFILE=[[0, 5], [1200, 6], [2400, 5], [3380, 6], [5100, 5], [7180, 7], [8200, 6], [9400, 6]]
def elev(d):
    for (a,z),(b,y) in zip(PROFILE,PROFILE[1:]):
        if d<=b:return z+(y-z)*max(0,(d-a)/(b-a))
    return PROFILE[-1][1]
def heading(d):
    return .055*math.sin(d/330)+.085*math.sin(d/810)
def route(course,theme,bc):
    st=bc.stages(course['plan']);length=st[-1]['to'];rows=[];x=y=0
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;h=heading(d);rows.append(dict(d=d,x=x,y=y,z=elev(d),h=h,k=heading(d+.5)-heading(d-.5),g=100*(elev(d+.5)-elev(d-.5))))
        x+=bc.STEP*math.cos(heading(d+bc.STEP/2));y+=bc.STEP*math.sin(heading(d+bc.STEP/2))
    return rows,st,length,sum(s['level']*(s['to']-s['from']) for s in st)/length,1

def road(r,st,length,col,bc):
    m=bc.Builder('KowloonTiles','terrain');m.colours=[];m.uvs=[]
    for i in range(len(r.s)-1):
        for lo,hi in ((-28,-7.2),(-7.2,-3),(-3,1),(1,8.2)):
            corners=((i,lo),(i+1,lo),(i+1,hi),(i,hi))
            pts=[r.at(n,v,.05) for n,v in corners]
            picture(m,pts,[(x/6,y/6) for x,y,z in pts])
            # Twin lamps stand at 15 + 30n m on the land side.
            for j,(n,v) in enumerate(corners):
                along=r.s[n]['d']%30-15
                light=math.exp(-((along/6)**2+((v+5.9)/6.2)**2))
                m.colours[-4+j]=(.26+.74*light,.31+.42*light,.47+.03*light,1)
    m.build(col)

def land(r,col,theme,bc):
    m=bc.Builder('HarbourGround','terrain');m.colours=[];m.uvs=[];last=None
    for i in range(0,len(r.s),3):
        d=r.s[i]['d'];row=[]
        for v in (-200,-32,-14,-7,3,8,10,40,140):
            x,y,z=r.at(i,v);z-=.14+min(7,max(0,v-8)*2.5)
            row.append((x,y,z))
        if last:
            for a,b,c,e in zip(last,last[1:],row[1:],row):
                pts=(a,e,c,b);picture(m,pts,[(x/6,y/6) for x,y,z in pts])
        last=row
    return m.build(col),lambda x,y:elev(r.s[r.tree.find((x,y,0))[1]]['d'])-.15


def clock_plaza(k, art, glow, marks):
    sandstone, stone, rust, glass, pale = map(lin, (0xF6C876, 0x894630, 0xBE5128, 0x211A2B, 0xFFEDCB))
    at, h = site(k, 177, -13)
    for z, width, height, tint in (
        (-.3, 8.1, 1.6, stone), (1.3, 7.5, 6, sandstone), (7.3, 7.9, .5, pale),
        (7.8, 7.1, 22.4, rust), (30.2, 7.65, .56, stone),
        (30.76, 8.2, .55, sandstone), (31.31, 7.5, .47, pale),
    ):
        glow.box(at(0, 0, z), (width, width, height), h, tint, .58)
    for x in (-3.22, 3.22):
        for y in (-3.22, 3.22):
            glow.box(at(x, y, 7.8), (.85, .85, 22.4), h, sandstone)
    for side in range(4):
        a, b = (1, 0, -1, 0)[side], (0, 1, 0, -1)[side]
        def front(x, y, z):
            return at(a*x-b*y, a*y+b*x, z)
        def inset(x, y, z, w, height, tint):
            glow.box(front(x, y, z), (w, .15, height), h + side*math.pi/2, tint)
        inset(0, -3.78, 1.25, 2.2, 4.1, glass)
        inset(0, -3.89, 5.35, 3.1, .3, pale)
        for dx in (-1.48, 1.48):
            beam(glow, front(dx, -3.89, 5.7), front(0, -3.89, 6.43), .22, pale)
        for dx in (-1.54, 0, 1.54):
            inset(dx, -3.57, 26.75, .94, 2.1, glass)
        inset(0, -3.62, 26.5, 4.85, .22, pale)
        # Clip the four faces to the bright disc of the dial in the atlas.
        for i in range(24):
            angles = (i*math.pi/12,(i+1)*math.pi/12)
            corners = [(0,0)] + [(math.cos(t),math.sin(t)) for t in angles]
            marks.faces.append(tuple(marks.v(front(x*1.38,-3.65,22.44+z*1.38)) for x,z in corners))
            marks.colours.extend([(1,1,1,1)]*3)
            marks.uvs.extend((.125+.107*x,.5+.428*z) for x,z in corners)
        for j in range(5):
            inset(0,-3.57,8.4+j*2.4,1.10,1.62,stone)
            inset(0,-3.64,8.4+j*2.4,1.28,.11,sandstone)
    for z, r, top, height, tint in (
        (31.75,3.6,3.65,1.85,rust), (33.6,3.97,3.97,.48,pale),
        (34.08,2.62,2.62,5.8,glass), (39.8,3.4,3.85,.61,sandstone),
        (40.41,3.85,3.36,.42,pale), (40.83,3.36,2.96,1.38,sandstone),
        (42.21,2.96,2.0,1.13,pale), (43.34,2.0,.45,.66,pale), (44,.13,.06,7,sandstone),
    ):
        glow.tube(at(0,0,z), r, top, height, tint, tint, 8, cap=tint)
    for j in range(8):
        a = math.pi*j/4
        glow.tube(at(3.12*math.cos(a),3.12*math.sin(a),34),.34,.28,6,sandstone,pale,8)

    # The narrow reflecting pool sits between paired rows of uplighted palms.
    pool, yaw = site(k, 134, -14)
    art.box(pool(0,0,-.16),(67,7.8,.55),yaw,stone)
    glow.box(pool(0,0,.4),(66.4,7.18,.02),yaw,lin(0x236989))
    for j in range(6):
        for side in (-1, 1):
            x = -30 + j*12
            glow.box(pool(x,side*3.35,.43),(2,.2,.04),yaw,pale)
            palm, _ = site(k, 134+x, -14+side*4.6)
            high = 10.8 + .9*math.sin(x+side)
            glow.tube(palm(0,0),.29,.18,high,sandstone,lin(0x422F30),7)
            for i in range(18):
                angle = i*2.4 + j
                c, s = math.cos(angle), math.sin(angle)
                def leaf(r,w,z):
                    return palm(c*r-w*s,s*r+w*c,high+z)
                root, rise = leaf(0,0,0), 1.7-(i%4)*.48
                left, right = leaf(1.73,-.42,rise-.25), leaf(1.73,.42,rise-.25)
                tip = leaf(3.35,0,rise*1.7-1.9)
                ridge = leaf(1.73,0,rise)
                tint = lin((0x406C42,0x5D9051,0x215547)[i%3])
                for pts in ((root,left,ridge),(ridge,left,tip),(root,ridge,right),
                            (right,ridge,tip),(root,right,left),(right,tip,left)):
                    glow.face(pts,(tint,lin(0x172E29),tint))

    # Cultural Centre: a wall that dips through the middle over slanting arcade piers.
    hall, _ = site(k, 163, -33)
    for x in range(-78,78,6):
        for u, v in ((x, x+3),(x+3, x+6)):
            edge = lambda p: hall(p,0,24+.00345*p*p)
            colours = (pale,stone) if u==x else (stone,pale)
            glow.face((hall(v,0,8),hall(u,0,8),edge(u),edge(v)),
                      (*colours,lin(0x945D61),lin(0x945D61)))
            beam(glow, edge(u), edge(v), .21, sandstone)
        beam(art, hall(x,5,-.5),hall(x,0,8),1.1,pale)
        beam(glow, hall(x,5.5,.24), hall(x,2.41,5.45),.11,sandstone)
        beam(art, hall(x,0,8),hall(x+6,0,8),.8,stone)
        glow.face((hall(x+6,-2,-1),hall(x,-2,-1),hall(x,-2,8),hall(x+6,-2,8)),(glass,)*4)


def avenue_of_stars(k, art, glow, facades):
    oak, copper, light, chalk, hedge = map(lin, (0x7F4732,0xB77E49,0xFFDE96,0xC4AC93,0x246350))
    for d in (3168, 3269, 3389, 3478, 3598, 3688):
        at, h = site(k,d,-7.36)
        art.box(at(0,0,0),(8.7,1.83,.52),h,chalk)
        glow.box(at(0,.25,.52),(8.35,1.3,.12),h,oak)
        glow.box(at(0,.93,.39),(8.55,.06,.055),h,light)
        # A narrow base opens into a shell. Slats follow the surface across the ribs.
        def shell(i,j):
            a, t = i/7, j/8
            return at(a*(1.3+6.1*t),-.52+6.25*t*t,.6+(4.63-.95*a*a)*math.sin(t*1.78))
        for i in range(-7,8):
            for j in range(8):
                beam(glow,shell(i,j),shell(i,j+1),.16,light if i%3==0 else copper)
                if i<7 and j>1:
                    beam(glow,shell(i,j+1),shell(i+1,j+1),.11,oak)
    # Terraced shops with dark recesses, brass fascia and planted edges.
    for j,d in enumerate(range(3175,3730,36)):
        at, h = site(k,d,-17)
        for i in range(3+j%3):
            y = 2-i*1.73 + 1.22*math.sin(.71*j+i)
            z = i*4.65
            art.box(at(0,y-6,z-.2),(35.8,12,4.85),h,lin(0x302833))
            picture(facades,[at(x,y+.06,z+t) for x,t in ((-17,0),(17,0),(17,4.3),(-17,4.3))],
                    [(.75,.44),(1,.44),(1,.8),(.75,.8)])
            glow.box(at(0,y+.35,z+4.16),(35.8,1.55,.34),h,oak)
            glow.box(at(0,y+1.14,z+4.35),(35.8,.06,.09),h,light)
            for x in (-13,-4,6,14):
                art.box(at(x,y+.58,z+4.52),(6.3,1.08,1.14+.54*math.sin(x+i)),h,hedge)
                art.box(at(x,y+.21,z),(.41,.63,4.32),h,chalk)


def hong_kong_island(k, windows):
    """One shore shared by the Central approach and the closing side view."""
    k.B['LandmarkLights'] = type(k.B['terrain'])('LandmarkLights','terrain')
    city = Painted(k,'LandmarkLights')
    ice, white, ink, amber, rose, aqua = map(lin,(0xADE4FD,0xFFF9E5,0x121932,0xFFD372,0xFF143B,0x61EEDE))

    def floor(at, x, y, z, w, depth, height, tint=0xB3BEE0, index=0):
        corners = [(x+a*w/2,y+b*depth/2) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
        for i in range(4):
            a,b = corners[i], corners[(i+1)%4]
            u = index*.25
            v = u + min(.24,w/270)
            picture(windows, (at(*a,z),at(*b,z),at(*b,z+height),at(*a,z+height)),
                    [(u,0),(v,0),(v,min(1,height/264)),(u,min(1,height/264))])
            windows.colours[-4:] = [lin(tint)]*4
        city.face([at(*c,z+height) for c in corners], (ink,)*4)

    # The route stretches the central waterfront over several kilometres.
    # Keep a few closer silhouettes before the landmark cluster comes into view.
    for i, (d,high,width) in enumerate(((860,179,70),(1480,217,66),(1970,302,59),
            (2200,165,53),(3010,233,71),(4070,174,54),(4860,263,64),(5790,192,63),(6260,246,70))):
        at,h = site(k,d,1090+83*(i%3))
        tint = (ice, rose, aqua, amber)[i%4]
        floor(at,0,0,-7,width,64,high,(0x6882AB,0x738EAF,0x8CA3CB)[i%3],i%4)
        for z in range(33,high-14,37):
            city.box(at(0,0,z),(width+2,66,2.5),h,tint)
        for sign in (-1,1):
            beam(city,at(sign*width*.48,-33,0),at(sign*width*.48,-33,high-7),1.54,tint)
        city.box(at(0,0,high-7),(width+1,66,4),h,tint)
        if i in (2,6):
            for j in range(3):
                w = width-12*j
                city.box(at(0,0,high-3+j*6),(w,w,4),h,tint)
            city.roof(at(0,0,high+12),width-24,width-24,21,h,ink)
            beam(city,at(0,0,high+26),at(0,0,high+53),1.54,tint)

    # Two overlapping rows of offices branch out from the landmark roofs.
    shore, h = site(k,9180,1570)
    for i in range(-28,30):
        x = i*86
        rear = 143 + 60*math.sin(i*1.6) + 46*math.cos(i*.63)
        floor(shore,x+36,181,-7,82,65,rear,(0x566083,0xAF9BA4,0x7C92AF)[i%3],i%4)
        height = 76 + 87 * (.5+.5*math.cos(i*2.35)) + 32*math.sin(i*1.1)
        floor(shore,x,abs(i%4)*43,-7,64,60,height,(0x8FA3CA,0xF5AA8F,0xC493C8,0xAEDFDA)[i%4],i%4)
        if i%3:
            city.box(shore(x,-30,height-17),(47,4,6),h,(rose,ice,amber,aqua)[i%4])
    city.box(shore(80,-249,-10),(4250,130,15),h,ink)
    for i in range(-99,108):
        city.box(shore(i*20,-318,1),(13,3,4),h,amber if i%3 else white)
        if i%4==1:
            height = 31+16*math.sin(i*1.16)
            floor(shore,i*20,-228,4,69,54,height,0xECB383,i%4)
            city.box(shore(i*20,-257,height+3),(69,3,3.3),h,(aqua,rose,ice,amber)[(i//4)%4])

    # Wan Chai. Amber ribs end at four bands of the Lightime clock.
    at,h = site(k,8000,1320)
    floor(at,0,0,0,62,58,292,0xC49A5B,2)
    for x in (-28,-22,-16,16,22,28):
        beam(city,at(x,-30,31),at(x,-30,292),2.1,amber)
    for z in (78,153,228,292):
        city.box(at(0,0,z),(64,60,4),h,amber)
    city.roof(at(0,0,296),64,60,33,h,lin(0xDFC177))
    for i,c in enumerate((rose,rose,ice,ice)):
        city.box(at(0,0,330+i*5),(8,8,3.8),h,c)
    beam(city,at(0,0,320),at(0,0,371),2,white)

    # Convention Centre: an overlapping pair of wings ahead of the tall tower.
    for dx, dy, height in ((-86,-113,36),(83,-115,41),(0,-143,59)):
        last = None
        for j in range(17):
            angle = j*math.pi/16
            x,z = dx-76*math.cos(angle),16+height*math.sin(angle)
            edge = at(x,dy,z)
            if last:
                beam(city,last,edge,4,white)
                city.face((last,at(px,dy,-3),at(x,dy,-3),edge),(amber,ink,ink,amber))
                city.face((last,edge,at(x,dy+84,z-7),at(px,dy+84,pz-7)),(ice,ice,ink,ink))
            beam(city,at(x,dy-1,0),edge,1.5,ink)
            last,px,pz = edge,x,z
    for z in (1,10):
        city.box(at(0,-147,z),(306,4,3),h,ice)

    # Tamar's sky bridge and blue gateway frame the lower light fan.
    at,h = site(k,8500,1200)
    for x in (-56,56):
        floor(at,x,0,-4,55,38,130,0x79ADC9,1)
        beam(city,at(x,-20,0),at(x,-20,126),3,ice)
    floor(at,0,0,126,168,38,28,0x90D3FF,2)
    city.box(at(0,-20,151),(168,5,3),h,ice)

    # Bank of China Tower. The two upper slopes step back into the twin masts.
    at,h = site(k,8900,1370)
    floor(at,0,0,-3,62,53,227,0x424D76)
    floor(at,12,0,224,38,48,46,0x51678A)
    for j in range(3):
        z = j*74
        for sign in (-1,1):
            beam(city,at(sign*31,-28,z),at(-sign*31,-28,z+74),3.1,white)
            beam(city,at(sign*31,-28,z),at(sign*31,-28,z+74),3,white)
    base,tip,corner = at(-31,-28,222),at(31,-28,315),at(31,-28,222)
    city.face((base,corner,tip),(ink,ink,ink))
    for a,b in ((base,tip),(corner,tip),(corner,at(-6,-28,260))):
        beam(city,a,b,3,white)
    for x in (15,31):
        beam(city,at(x,-25,281),at(x,-25,367),1.52,ice)

    # 42 scarlet cabins, an illuminated rim and blue A-frame on the near quay.
    at,h = site(k,9110,1130)
    def cabin(i):
        a = i*math.tau/42
        return at(30*math.cos(a),0,32+30*math.sin(a))
    hub = at(0,0,32)
    for sign in (-1,1):
        beam(city,at(sign*17,1,0),hub,3.5,ice)
    for i in range(42):
        beam(city,cabin(i),cabin(i+1),3.86,rose)
        if i%2==0:
            beam(city,hub,cabin(i),1.66,rose)
        city.box(cabin(i),(3.6,4,2.8),h,lin(0xFF754C))
    city.box(at(0,-2.5,28),(8,4,8),h,rose)
    city.box(at(0,0,-6),(128,56,8),h,ink)

    # Two IFC steps back into a crown of bright porcelain blades.
    at,h = site(k,9400,1320)
    for i,(z,high,w) in enumerate(((0,175,85),(175,117,79),(292,72,71),(364,27,63))):
        floor(at,0,0,z,w,w,high,0xCFDAE8,i)
        city.box(at(0,0,z+high-7),(w+1,w+1,4),h,ice)
        for sign in (-1,1):
            for x in (-w*.45, 0, w*.45):
                beam(city,at(x,sign*w*.51,z),at(x,sign*w*.51,z+high),1.45,ice)
    for side in range(4):
        a,b = (1,0,-1,0)[side],(0,1,0,-1)[side]
        for x in range(-28,29,7):
            def fin(depth,z):
                return at(a*x+b*depth,b*x-a*depth,z)
            beam(city,fin(32,372),fin(28,399),3.8,white)
            beam(city,fin(28,399),fin(18,414-abs(x)*.24),3.8,white)


def scenery(k):
    k.B['PromenadeLights'] = type(k.B['terrain'])('PromenadeLights','neon-amber')
    glow = Painted(k,'PromenadeLights')
    art=Painted(k);sea=pictured(k,'VictoriaWater');facades=pictured(k,'KowloonFronts');people=pictured(k,'HarbourVisitors')
    marks=pictured(k,'StarPlaques');back=pictured(k,'VictoriaPeak');windows=pictured(k,'CentralWindows')
    bronze,cream,brick,grey,iron,lamp,green=map(lin,(0x867251,0xDBBE88,0xAB7451,0x797679,0x696E77,0xFFE4A3,0x42655F))
    def panel(m,pts,u,v):picture(m,pts,((u,0),(v,0),(v,1),(u,1)))
    for j,d in enumerate(range(-45,9470,5)):
        avenue = 2950 < d < 4100
        edge = 8.05 - (.62 + .54*math.cos(d*.12) if avenue else 0)
        at,h=site(k,d,edge)
        beam(art,at(0,0,-.12),at(0,0,1.23),.068,iron)
        next_edge = 8.05 - (.62 + .54*math.cos((d+5)*.12) if 2950 < d+5 < 4100 else 0)
        for z in (.28,.62,1.21):
            beam(art,at(0,0,z),k.road.pos(d+5,next_edge,z),.065 if z>1 else .033,cream if z>1 else iron)
        if avenue:
            beam(glow,at(0,0,1.16),k.road.pos(d+5,next_edge,1.16),.18,lin(0xAD6834))
            beam(glow,at(0,0,1.04),k.road.pos(d+5,next_edge,1.04),.043,lin(0xFFE7BE))
            if j%2==0:
                pts=[at(x,y,z) for x,y,z in ((-.38,-.36,.97),(.38,-.36,.97),(.38,.12,1.32),(-.38,.12,1.32))]
                panel(marks,pts,.50,.75)
        if j%6==0:
            at,h=site(k,d,-5.9)
            art.tube(at(0,0,-.15),.13,.065,5.3,iron,grey,9)
            for v in (-.73,.73):
                beam(art,at(0,0,4.48),at(0,v,5.42),.079,iron)
                glow.tube(at(0,v,5.33),.29,.20,.26,lamp,lamp,9,cap=lamp)
        if j%6==1 and not (1710<d<1763 or 3400<d<3420):
            v=(5.28 if not avenue or j%4 else -4.8);at,h=site(k,d,v)
            idx=(j//6)%4;w=3.4
            panel(people,[at(0,y,z) for y,z in ((w/2,0),(-w/2,0),(-w/2,1.96),(w/2,1.96))],idx/4,(idx+1)/4)
        if j%8==0 and (255<d<510 or 2600<d<3140 or d>3730):
            at,h=site(k,d,-17);idx=(j//8)%4;high=(10,16,12,21)[idx]
            art.box(at(0,-4.8,-.4),(36,9.6,high),h,grey)
            panel(facades,[at(x,.08,z) for x,z in ((-18,0),(18,0),(18,high),(-18,high))],idx/4,(idx+1)/4)
            if j%24==0:
                at,h=site(k,d,-6.3)
                art.box(at(0,0,.42),(2.8,.78,.21),h,bronze)
                art.box(at(0,-.33,.57),(2.8,.17,.57),h,bronze)
    clock_plaza(k, art, glow, marks)
    avenue_of_stars(k, art, glow, facades)
    # Two-storey ferry pier and the lit covered boarding galleries.
    at,h=site(k,1684,20)
    dark, mint, oak = map(lin, (0x212834,0x83AA91,0x5A3A2D))
    art.box(at(0,-1.5,-.67),(53,20.2,1.02),h,grey)
    for z in (.33,3.4,6.3):
        glow.box(at(0,-1.5,z),(53.6,20.7,.32),h,mint if z==.33 else cream)
    for x in range(-24,25,4):
        for side in (-1,1):
            y = -1.5 + side*9.55
            art.tube(at(x,y,-4.15),.39,.39,4.8,dark,oak,8)
            art.box(at(x,y,.55),(.36,.36,5.8),h,green)
            if x<24:
                for dx in (0,4):
                    beam(glow,at(x+dx,y,3.62),at(x+2,y,6.15),.19,cream)
                for z in (1.58,4.58):
                    art.box(at(x+2,y,z),(3.8,.09,.12),h,green)
                    glow.box(at(x+2,y,z+1.31),(2.63,.36,.085),h,lamp)
    for j in range(11):
        y = -11.16 + j*1.93
        art.tube(at(26.76,y,-4.09),.44,.44,4.95,dark,oak,9,cap=oak)
        if j%2==0:
            art.box(at(26.24,y,.4),(.36,.36,5.92),h,green)
            for z in (1.48,4.29):
                if j < 10:
                    beam(art, at(26.25,y,z),at(26.25,y+3.86,z),.105,green)
                glow.box(at(26.18,y,z+1.3),(.22,1.21,.14),h,lamp)
    art.roof(at(0,-1.5,6.62),54,21,1.13,h,green)
    # Bronze footwork, bent knees, extended lead arm and open trailing hand on a stone block.
    at,h=site(k,3413,6.6);art.box(at(0,0,-.13),(3.65,2.45,1.02),h,grey)
    def limb(a,b,r):beam(art,at(*a),at(*b),r,bronze)
    hip=(0,0,1.88);chest=(-.14,.10,2.58)
    limb(hip,chest,.31)
    for knee,foot in (((-.52,.14,1.53),(-.77,.28,.91)),((.44,-.20,1.46),(.84,-.26,.92))):
        limb(hip,knee,.195);limb(knee,foot,.143);art.box(at(foot[0]-.07,foot[1],.88),(.38,.18,.11),h,bronze)
    for shoulder,elbow,hand in (((-.18,-.13,2.53),(-.52,-.22,2.43),(-.86,-.34,2.58)),((-.08,.30,2.52),(.14,.47,2.34),(.24,.35,2.69))):
        limb(shoulder,elbow,.12);limb(elbow,hand,.10)
        art.tube(at(*hand),.086,.067,.12,bronze,bronze,7,cap=bronze)
    art.tube(at(-.22,.07,2.65),.155,.135,.29,bronze,bronze,10,cap=bronze)
    hong_kong_island(k, windows)
    for d in range(-90,9510,20):
        pts=[k.road.pos(x,v,-3.26) for x,v in ((d,8.2),(d+20,8.2),(d+20,1350),(d,1350))]
        picture(sea,pts,[(x/18,y/18) for x,y,z in pts])
    for j in range(64):
        a=j*math.tau/64;b=(j+1)*math.tau/64;u=j%16/16;v=u+1/16
        if j//16%2:u,v=1-u,1-v
        def rim(t,z):return 4300+11000*math.cos(t),8400*math.sin(t),z
        panel(back,(rim(a,-1450),rim(b,-1450),rim(b,3050),rim(a,3050)),u,v)
        # Continue the last row of the night sky above the laser fans.
        picture(back,(rim(a,3050),rim(b,3050),rim(b,18000),rim(a,18000)),((u,1),(v,1),(v,1),(u,1)))
    return {'efforts':0}

THEME={'lay':route,'road_builder':road,'land_builder':land,'road_half_width':3.5,'terrain':{'sea':False},'land':{'mid':0x363745},'sky':[0x646071,0x3D4059,0x292F48,0x1A2339,0x101A2D],'haze':0x4F4B60,'light':[0xD7DCF0,1.14],'fill':[0xA2A8CB,0x897B84],'sun_altitude':.52,'sun_azimuth':-.90,'night':True}
