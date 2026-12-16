"""Vienna's squares and gardens. All measurements are in the road's local metres."""
import math
from arenberg import beam
from iten_landmarks import picture, site
from worldkit import lin

STONE, IVORY, SHADOW, IRON, BRONZE, COPPER, RED, GOLD, LAWN, LEAF, SLATE = map(lin, (
    0xCBBEA4, 0xFFF1D7, 0x787465, 0x384042, 0x41635A, 0x73A79B, 0xE42132,
    0xFFBE32, 0x82974B, 0x37572B, 0x464349))


def tree(mesh, at, index, height=14):
    a, b = ((0, .22), (.22, .48), (.48, .85), (.85, 1))[index % 4]
    half = height * (.38, .42, .54, .31)[index % 4]
    for axis in (0, 1):
        pts = [at(x if axis else 0, 0 if axis else x, z)
               for x,z in ((-half,-.16),(half,-.16),(half,height),(-half,height))]
        picture(mesh, pts, ((a,0),(b,0),(b,1),(a,1)))


def lawn_path(art, road, start, end, near, far, half, colour, up=0):
    # Ease from the near kerb to the set-back entrance, following the grade.
    def edge(i, sign):
        return road.pos(start + (end-start)*i/10 + sign*half, near+(far-near)*i/10, up)
    for i in range(10):
        art.face((edge(i,-1),edge(i,1),edge(i+1,1),edge(i+1,-1)), (colour,)*4)


def figure(art, at, x, y, z, size, tint):
    def p(u, v, w): return at(x + u*size, y + v*size, z + w*size)
    art.tube(p(0,0,0), .19*size,.1*size,.53*size,tint,tint,7)
    art.tube(p(0,0,.53),.1*size,.16*size,.29*size,tint,tint,7,cap=tint)
    art.tube(p(0,0,.81),.08*size,.07*size,.19*size,tint,tint,7,cap=tint)
    for s in (-1,1):
        beam(art,p(.12*s,0,.75),p(.17*s,-.08,.47+.09*s),.085*size,tint)


def city_square(k, art, trees, d, at, h):
    lawn_path(art,k.road,d-70,d,19,138,53,STONE)
    for side in (-1,1):
        for j in range(8):
            x = side * (6 + 4.8*j)
            for i, tone in enumerate((IVORY, RED)):
                art.box(at(x+(i-.5)*1.08,-.48,12),(1.10,.14,19+(j%4==3)*4),h,tone)
        for i in range(4):
            foot, yaw = site(k,d-57+i*15+side*44,39+i*18)
            for z,w,height in ((-.1,2,.35),(.25,1.44,2.4),(2.65,1.7,.28)):
                art.box(foot(0,0,z),(w,w,height),yaw,IVORY)
            figure(art,foot,0,0,2.93,2.2,IVORY)
    park_frame(k,trees,d,85)


def park_frame(k, trees, d, width):
    for row in range(4):
        for sign in (-1,1):
            for j in range(13):
                at,_ = site(k,d+sign*(width+row*12)-82+j*6,23+j*9+row%2*5)
                tree(trees,at,j+row+sign,13+(j*3+row)%8)


def church_lawn(k, art, trees, d):
    park_frame(k,trees,d,71)
    for side in (-1,1):
        lawn_path(art,k.road,d-80+side*49,d-side*32,19,127,1.8,STONE)
        for i in range(5):
            for delta in (0,1.65):
                at,h = site(k,d-104+i*9+side*(10+i*2)+delta,24+i*7+side*3)
                for x in (-.43,.43):
                    beam(art,at(x,-.44,-.14),at(x,.54,1.1),.067,SHADOW)
                    beam(art,at(x,.57,-.14),at(x,-.48,.47),.067,SHADOW)
                art.box(at(0,-.25,.3),(.84,.54,.11),h,RED)
                art.face([at(x,v,z) for x,v,z in ((-.42,0,.3),(.42,0,.3),
                                                    (.42,.54,1.1),(-.42,.54,1.1))],(RED,)*4)


def dome(art, at, x, v, z, radius, tint=SLATE):
    for i in range(5):
        a, b = i*math.pi/10, (i+1)*math.pi/10
        art.tube(at(x,v,z+radius*math.sin(a)), radius*math.cos(a), max(.01,radius*math.cos(b)),
                 radius*(math.sin(b)-math.sin(a)),tint,tint,12)
    art.tube(at(x,v,z+radius),.16*radius,.14*radius,.32*radius,STONE,IVORY,8,cap=SLATE)
    art.tube(at(x,v,z+1.32*radius),.11*radius,.01,.26*radius,COPPER,BRONZE,7)


def pond(art, at, x, y, r, z=.05):
    art.tube(at(x,y,z-.15),r,r+.1,.48,STONE,IVORY,20,cap=IVORY)
    art.tube(at(x,y,z+.33),r-.2,r-.2,.025,COPPER,COPPER,20,cap=COPPER)


def museums(k, art, palaces, facade, trees):
    origin,h = site(k,1190)
    at = lambda u,v,z: origin(28+u,93+v,z)
    for j in range(6):
        back = lambda u,v,z: at(-100+40*j+u,78+v,z)
        facade(palaces,back,41,18,(.55,.02,.95,.5))
    for j in range(21):
        tree(trees,lambda u,v,z: at(u+10*j-100,v+64+(j%2)*5,z),j,14+j%4)
    art.box(at(0,0,-.55),(104,108,.55),h,STONE)
    for side in (-1,1):
        # Long, richly glazed fronts face each other, short returns face the road.
        front = lambda u,v,z: at(side*(43+v),u,z)
        art.box(at(55*side,0,-.4),(23.6,90,15.5),h,STONE)
        facade(palaces,front,91,32,(0,0,.51,.5),side)
        outside = lambda u,v,z: front(u,23.86+v,z)
        facade(palaces,outside,91,32,(0,0,.51,.5),-side)
        for end in (-1,1):
            wall = lambda u,v,z: at(55*side+u,end*(45.03+v),z)
            facade(palaces,wall,25,17,(.016,.004,.185,.272),end)
        art.tube(front(0,11,14),8,7,9,STONE,IVORY,12,cap=STONE)
        for i in range(12):
            a = i*math.pi/6
            art.tube(front(7.5*math.sin(a),11+7.5*math.cos(a),15),.42,.4,8,STONE,IVORY,6)
        dome(art,front,0,11,23,7.6)
        for corner in (-1,1):
            art.tube(front(corner*9,3,15),1.5,1.5,7,SHADOW,IVORY,8)
            dome(art,front,corner*9,3,22,1.7)
            # A clipped lawn, a circular basin and shaped evergreens per quarter.
            x,y = side*22,corner*26
            art.box(at(x,y,.012),(30,38,.07),h,LAWN)
            pond(art,at,x,y,4.4,.1)
            figure(art,at,x,y,.44,2.4,IVORY)
            for j in range(12):
                a = j*math.pi/6
                px,py = x+12*math.sin(a),y+15*math.cos(a)
                height = (2.1,3.3,1.5)[j%3]
                art.tube(at(px,py,.08),1.7,1.23,height,LEAF,lin(0x508034),9)
                art.tube(at(px,py,.08+height),1.23,.25,.5,LAWN,LAWN,9,cap=LAWN)
    # Green bronze groups on a four-lobed stepped granite base.
    for i in range(4):
        art.tube(at(0,0,i*.23),7-i*.4,7-i*.4,.23,STONE,IVORY,12,cap=IVORY)
    art.box(at(0,0,.9),(5.2,5.2,6.8),h,STONE)
    for z in (1,3.5,7.5):
        art.box(at(0,0,z),(6,6,.45),h,IVORY)
    for x in (-3.3,3.3):
        for y in (-3.3,3.3):
            art.tube(at(x,y,.8),1.65,1.5,2,STONE,IVORY,8,cap=STONE)
            art.box(at(x,y,3.7),(1,2.5,1),h,BRONZE)
            for dx in (-.36,.36):
                for dy in (-.85,.85):
                    beam(art,at(x+dx,y+dy,4),at(x+dx,y+dy*1.3,2.7),.22,BRONZE)
            beam(art,at(x,y,4),at(x,y*1.4,5.5),.67,BRONZE)
            figure(art,at,x,y,4.4,1.7,BRONZE)
    art.box(at(0,1,7.95),(3.6,1.3,3.6),h,BRONZE)
    figure(art,at,0,0,7.95,4.5,BRONZE)
    beam(art,at(-.5,0,10.9),at(-2.1,-.6,11.68),.36,BRONZE)


def pediment(art, at, x, y, z, w, rise):
    for inset,tint in ((0,IVORY),(.14,STONE)):
        art.face([at(x+u,y-inset,z+v) for u,v in (
            (-w/2+inset*6,inset),(w/2-inset*6,inset),(0,rise-inset*4))],(tint,)*3)
    for sign in (-1,1):
        beam(art,at(x+sign*w/2,y-.1,z),at(x,y-.1,z+rise),.36,IVORY)


def parliament(k, art, palaces, facade):
    at,h = site(k,2070,38)
    art.box(at(0,6,-.25),(124,49,.28),h,STONE)
    art.box(at(0,9,.08),(112,14,16.7),h,STONE)
    art.box(at(0,1.91,.09),(39,.1,16),h,SHADOW)
    for x in range(-15,16,5):
        art.box(at(x,1.8,5),(2.8,.15,9.7),h,IRON)
        art.box(at(x,1.67,14.7),(3.3,.4,.41),h,IVORY)
    # Curved, gently rising ramps frame the recessed ground-level entrance.
    for side in (-1,1):
        wing = lambda u,v,z: at(side*(38+u),1.72+v,z)
        facade(palaces,wing,36,17,(.012,.01,.182,.272),side)
        for level in (2,13.9):
            art.box(at(38*side,1.8,level),(37,1,.57),h,IVORY)
        for j in range(12):
            t=j/11
            x = side*(18+29*(1-t))
            y = -6-8*math.cos(t*math.pi/2)
            z = .35+3.55*t
            art.box(at(x,y,.03),(3.05,6.6,z),h,STONE)
            art.box(at(x,y-3.1,z),(3.05,.52,.37),h,IVORY)
            if j%3 == 1:
                art.box(at(x,y-3,z+.3),(1.35,1.35,.75),h,IVORY)
                figure(art,at,x,y-3,z+1,2.1,STONE)
    art.box(at(0,-3,.1),(38,13,3.8),h,STONE)
    for x in range(-15,16,5):
        art.box(at(x,-9.6,.12),(3,.15,3.5),h,IRON)
    for j in range(5):
        art.box(at(0,-10+j*.45,3.85+j*.15),(38-j*.42,4,.17),h,IVORY)
    for x in (-16,-12,-7,-3,3,7,12,16):
        art.tube(at(x,-8,4.52),.94,.7,11.4,IVORY,IVORY,12)
        for z in (4.52,15.64):
            art.tube(at(x,-8,z),1.14,1.24,.54,STONE,IVORY,10,cap=IVORY)
    art.box(at(0,-4.4,16),(39,11,1.3),h,IVORY)
    art.face([at(x,y,15.98) for x,y in ((-19.5,-9.9),(-19.5,1.1),(19.5,1.1),(19.5,-9.9))],(SHADOW,)*4)
    for x in (-19.5,19.5):
        art.face([at(x,-10,17.3),at(x,5.5,17.3),at(0,5.5,22.3),at(0,-10,22.3)],(COPPER,)*4)
    for j in range(-15,16):
        art.box(at(j*1.21,-10,16.25),(.7,.36,.52),h,IVORY)
    pediment(art,at,0,-10,17.3,39,5)
    for j in range(-7,8):
        figure(art,at,j*2,-10.32,17.4,2.45-abs(j)*.27,IVORY)
    beam(art,at(0,-8,21),at(0,-8,27),.11,IRON)
    for i,tone in enumerate((RED,IVORY,RED)):
        art.box(at(-1.69,-8,25.3+.52*i),(3.4,.18,.53),h,tone)

    # The pool stays centred on the ten instanced jets in ViennaRing.
    at,h = site(k,2053,17.2)
    centre = at
    at = lambda u,v,z: centre(.6*u+.8*v,-.8*u+.6*v,z)
    pond(art,at,0,0,3.95,.37)
    art.tube(at(0,0,.66),1.58,.92,6.05,STONE,IVORY,12)
    for z in (1,3.6,6.56):
        art.tube(at(0,0,z),1.34,1.49,.37,STONE,IVORY,12,cap=STONE)
    for side in (-1,1):
        for v in (-1,1):
            beam(art,at(side*1.2,v*1.53,1.05),at(side*2.44,v*.72,1.68),.8,IVORY)
            art.tube(at(side*2.47,v*.72,1.83),.3,.29,.5,STONE,IVORY,7,cap=IVORY)
        figure(art,at,side*1.01,0,3.8,2.06,IVORY)
    figure(art,at,0,0,6.93,5.5,IVORY)
    art.tube(at(0,0,10),.71,.98,1.42,GOLD,GOLD,10,cap=GOLD)
    art.tube(at(0,0,11.86),.69,.57,.75,GOLD,GOLD,10,cap=GOLD)
    art.box(at(0,0,12.59),(.3,1.28,.65),h-.93,GOLD)
    beam(art,at(-.65,0,10.9),at(-2.24,-.53,10.63),.42,IVORY)
    beam(art,at(-1.76,-.5,10.73),at(-2.68,-.5,10.73),.21,GOLD)
    figure(art,at,-2.24,-.53,10.75,1.32,GOLD)


def street_lamps(k, art, lap):
    for i,d in enumerate(range(0,lap,52)):
        for v in (-6.7,6.7):
            beam(art,k.road.pos(d,v,6.13),k.road.pos(min(d+52,lap),v,6.13),.027,IRON)
        at,h = site(k,d)
        for s in (-1,1):
            beam(art,at(0,s*9.3,.12),at(0,s*9.3,8.8),.095,IRON)
            beam(art,at(0,s*9.3,6.52),at(0,s*6.7,6.13),.047,IRON)
        beam(art,at(0,-9.3,8.6),at(0,9.3,8.6),.03,IRON)
        art.tube(at(0,0,8.01),.3,.39,.28,IVORY,IVORY,7,cap=IVORY)
        art.tube(at(0,0,8.29),.46,.08,.34,IRON,IRON,7)
    # White plaques and circular red-rimmed tram stop signs.
    for d in (158,245,873,1141,1286,2003,2108,2505,3085,3788,4666,4776):
        at,h = site(k,d,-9.72)
        beam(art,at(0,0,.12),at(0,0,3.51),.095,IRON)
        art.box(at(0,0,3.5),(.1,1.14,.3),h,IVORY)
        for x,rad,tone in ((0,.57,RED),(-.024,.48,IVORY),(-.048,.2,RED)):
            for j in range(16):
                art.face([at(x,0,2.93)]+[at(x,rad*math.cos(a),2.93+rad*math.sin(a))
                         for a in ((j+1)*math.pi/8,j*math.pi/8)],(tone,)*3)
        post,_ = site(k,d+4,-14)
        for z,r1,r2,rise,tone in ((.12,.84,.77,.36,IRON),(.48,.75,.75,2.12,IVORY),
                                   (.79,.76,.76,1.38,(RED,COPPER,BRONZE)[d%3]),
                                   (2.6,.77,.91,.27,IRON),(2.87,.91,.14,.45,COPPER)):
            art.tube(post(0,0,z),r1,r2,rise,tone,tone,10,cap=tone)


def opera(k, art, oper, facade):
    at,h = site(k,186,-34)
    art.box(at(0,0,-.46),(117,30,.52),h,STONE)
    facade(oper,at,64,30)
    art.box(at(0,-13,.08),(62,25.8,16),h,STONE)
    art.roof(at(0,-14,16),49,20,7,h,COPPER)
    for side in (-1,1):
        for j in range(4):
            wall = lambda x,v,z: at(side*31.07,x-3.3-j*6.45,z)
            facade(oper,wall,6.54,18,(.018,.03,.139,.60),side)
        art.box(at(side*31,-13,15.85),(.62,26,.52),h,IVORY)
        art.box(at(side*30,-13,16),(2.36,26,1.57),h,COPPER)
        fountain = lambda u,v,z: at(side*25+u,v+8,z)
        pond(art,fountain,0,0,3.34,.3)
        for z,r,rise in ((.61,1.84,1.4),(2.01,.94,2.5)):
            art.tube(fountain(0,0,z),.58,.38,rise,STONE,IVORY,10)
            art.tube(fountain(0,0,z+rise-.25),.54,r,.32,STONE,IVORY,16,cap=COPPER)
            for i in range(8):
                a = i*math.pi/4
                u,v = r*math.cos(a),r*math.sin(a)
                beam(art,fountain(u,v,z+rise),fountain(u*1.32,v*1.32,z),.044,COPPER)
        for j in range(3):
            a = j*math.tau/3
            figure(art,fountain,.57*math.cos(a),.57*math.sin(a),2.1,2.13,IVORY)
        figure(art,fountain,0,0,4.56,1.94,IVORY)


def clock(art, at):
    # The clock sits in a sloping flowerbed, facing back along the approach.
    def flowerbed(u,v,offset=0):
        return at(.77*u+.34*v,-.64*u+.4*v,2.05+v*.37+offset)
    def pt(r, angle, offset=0):
        return flowerbed(r*math.sin(angle),r*math.cos(angle),offset)
    for j in range(48):
        a,b = j*math.pi/24,(j+1)*math.pi/24
        petal = RED if (j+2)//4%2 else IVORY
        for inner,outer,tone in ((.01,3.84,petal),(3.84,4.94,LEAF),
                                 (4.94,5.28,RED),(5.28,5.46,IVORY)):
            art.face([pt(inner,b),pt(outer,b),pt(outer,a),pt(inner,a)],(tone,)*4)
        p,q = pt(5.46,a),pt(5.46,b)
        art.face([p,q,(q[0],q[1],q[2]-4.3),(p[0],p[1],p[2]-4.3)],(LEAF,)*4)
    # Small patches of flowers interrupt the radial planting pattern.
    for i in range(128):
        angle = (i%12)*math.pi/6 + .19*math.cos(17*i)
        r = 1 + 2.59*((i*7)%17)/16
        tint = (lin(0xAD1826),lin(0xEEB5A4),lin(0xDB4758),GOLD)[i%4]
        art.tube(pt(r,angle,.04),.17,.12,.12,LEAF,tint,5,cap=tint)
    # Lay upright figures in the dark ring. Cardinal hours stay readable
    # even at a low chase angle.
    digits = ('abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg')
    segments = ((0,2,1,2),(1,2,1,1),(1,1,1,0),(1,0,0,0),(0,0,0,1),(0,1,0,2),(0,1,1,1))
    for hour in range(1,13):
        angle = hour*math.pi/6
        u,v = 4.4*math.sin(angle),4.4*math.cos(angle)
        for i,num in enumerate(str(hour)):
            left = u-.21+.56*(i-(len(str(hour))-1)/2)
            for seg in digits[int(num)]:
                x,y,a,b = segments[ord(seg)-97]
                beam(art,flowerbed(left+x*.41,v+(y-1)*.43,.08),
                     flowerbed(left+a*.41,v+(b-1)*.43,.08),.126,IVORY)
    for angle,length in ((-1.06,3.05),(.7,4.16)):
        beam(art,pt(0,0,.21),pt(length,angle,.21),.53,IRON)
        beam(art,pt(0,0,.36),pt(length,angle,.36),.38,GOLD)
    art.tube(pt(0,0,.38),.32,.29,.21,BRONZE,GOLD,12,cap=GOLD)


def kursalon(art, at, h):
    for x in (0,-16,16):
        height = 14 if x==0 else 9
        art.box(at(x,4,-.3),(16,10,height),h,IVORY)
        art.box(at(x,4,height-.36),(16.7,10.8,.48),h,STONE)
        art.box(at(x,-1.09,height-1.15),(16.1,.5,.3),h,IVORY)
        art.box(at(x,-1.13,height-7.05),(16.1,.5,.45),h,STONE)
        for j in range(-2,3):
            u = x+j*2.93
            base = height-6.6
            art.box(at(u,-1.05,base),(1.98,.25,3.55),h,SLATE)
            for i in range(8):
                points = [(u,-1.18,base+3.54)]
                for a in (i*math.pi/8,(i+1)*math.pi/8):
                    points.append((u+math.cos(a),-1.18,base+3.54+math.sin(a)))
                art.face([at(*p) for p in points],(SLATE,)*3)
            art.box(at(u,-1.2,base),(.09,.15,4.5),h,STONE)
            art.box(at(u,-1.2,base+3.34),(2,.15,.1),h,STONE)
            art.tube(at(u-1.47,-1.36,base-.12),.23,.21,5.43,STONE,IVORY,7)
            if x==0:
                art.box(at(u,-1.02,.1),(1.67,.16,4.26),h,IRON)
                figure(art,at,u,-1,14,1.48,IVORY)
        for edge in (-1,1):
            art.box(at(x+edge*7.4,-1.32,0),(.61,.6,height-.32),h,IVORY)
        if x:
            for offset in (-5,5):
                dome(art,at,x+offset,3,9,2.37,COPPER)
        else:
            art.roof(at(0,4,14.1),15,8,2.2,h,SLATE)


def stadtpark(k, art, trees):
    # Leave a break in the railings at the path to the lawn.
    for j,d in enumerate(range(4410,5010,6)):
        at,h = site(k,d,15.7)
        if not 4710 < d < 4758:
            beam(art,at(0,0,.12),at(0,0,1.45),.08,IRON)
            for z in (.39,1.21): beam(art,at(0,0,z),k.road.pos(d+6,15.7,z),.053,IRON)
            for x in range(1,6): beam(art,at(x,0,.14),at(x,0,1.31),.042,IRON)
            if j%3==0:
                seat,h=site(k,d,18.8)
                for x in (-.96,.96): art.box(seat(x,0,.12),(.12,.44,.34),h,IRON)
                art.box(seat(0,0,.44),(2.5,.65,.13),h,BRONZE)
                art.box(seat(0,.27,.54),(2.5,.13,.59),h,BRONZE)
        for i in range(3):
            if i<2 and 4704<d<4794: continue
            grove,_ = site(k,d+3*i,(24,43,88)[i]+(j%4)*1.1)
            tree(trees,grove,j+i,13+(j*3+i)%7)
    lawn_path(art,k.road,4732,4753,19,76,27,LAWN)
    at,h = site(k,4752,55)
    kursalon(art,at,h)
    at,h = site(k,4733,30)
    clock(art,at)
    for s in (-1,1):
        for j in range(6):
            post = at(s*7.8+j*2.1,j*2.8,.01)
            art.tube(post,1.46,1.02,2.9,LEAF,lin(0x63802C),10,cap=LEAF)


def background(k, palaces, facade, trees):
    # Close the skyline behind the open squares. Each block sits behind the
    # accessible promenade and receives a separate lower street-tree line.
    for d, offset, count in ((180,-89,8),(880,-89,5),(2070,91,7),(2370,-74,5),
                              (2584,172,7),(3130,164,7),(4740,111,12)):
        at,_ = site(k,d,offset)
        side = 1 if offset>0 else -1
        for j in range(count):
            x = 39*(j-(count-1)/2)
            wall = lambda u,v,z: at(u+x,v+(j%2)*4,z-.5)
            facade(palaces,wall,39.2,17+(j*3)%5,(.551,.013,.941,.5),side)
            for i in range(3):
                tree(trees,lambda u,v,z: wall(u-12+11*i,v-side*(15+2*i),z),i+j,13+(j+i)%5)
        for edge in (-1,1):
            for i in range(5):
                tree(trees,lambda u,v,z:at(u+edge*(54+i*6),v-side*(27+i*4),z),i,15+i%3)
