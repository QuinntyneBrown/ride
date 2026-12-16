"""The garden, civic buildings and long view up Whitehall, in course metres."""
from math import cos, sin, pi, tau
from random import Random

from arenberg import beam
from iten_landmarks import site
from worldkit import lin

PORTLAND, SHADE, SILVER, TILE, IRON, GLASS, COPPER, AMBER, BRICK = map(lin, (
    0xD2C4AE, 0x978A81, 0xF9EBD3, 0x394456, 0x172337, 0x364359, 0x476563, 0xFFCE7F, 0x924F3D))
BARK, WOOD, LAWN, LEAVES, SUNLIT = map(lin, (
    0x504039, 0x987552, 0x54703B, 0x1D482E, 0x87AC45))


def frame(x, y, z, yaw):
    """Local frontage along u, building receding with positive v."""
    c, s = cos(yaw), sin(yaw)
    return lambda u, v, h: (x + u*c - v*s, y + u*s + v*c, z + h)


def plane(art, base, scale=1):
    """Mottled, pollarded London plane, with a vaulted space under the crown."""
    x, y, z = base
    rnd = Random(round(x*17 + y*5))
    p = lambda a,b,h: (x+a*scale, y+b*scale, z+h*scale)
    art.tube(p(0,0,-.6), .57*scale, .38*scale, 5.4*scale, BARK, SHADE, 7)
    for i in range(7):
        a = i*2.4
        r = 3.7 + rnd.uniform(-1,1) if i < 5 else rnd.random()
        u, v = r*cos(a), r*sin(a)
        h = (8 if i < 5 else 11) + rnd.uniform(-1.1,1.6)
        elbow = p(u*.53,v*.58,4.8+.4*i)
        beam(art,p(0,0,3.1+.2*i),elbow,.33*scale,BARK)
        beam(art,elbow,p(u,v,h),.21*scale,BARK)
        mid = lin(rnd.choice((0x416237,0x42682B,0x568434,0x2C583A)))
        rim, shoulder = [], []
        for j in range(7):
            b = tau*j/7
            size = rnd.uniform(2.6,4.4)
            dx, dy = size*cos(b), size*sin(b)
            rim.append(p(u+dx,v+dy,h+rnd.uniform(-1,1)))
            shoulder.append(p(u+dx*.65,v+dy*.65,h+size*.69))
        for j in range(7):
            art.face((p(u,v,h-2.6),rim[j],rim[j-1]), (LEAVES,mid,LEAVES))
            art.face((rim[j-1],rim[j],shoulder[j],shoulder[j-1]),(LEAVES,mid,mid,SUNLIT))
            art.face((shoulder[j-1],shoulder[j],p(u,v,h+3.5)),(mid,SUNLIT,SUNLIT))


def dome(art, base, radius):
    x,y,z = base
    for h,lo,hi,rise,colour in (
            (0,1,1,.22,PORTLAND),(.22,.83,.83,.65,TILE),(.87,1,.9,.14,SILVER),
            (1.01,.94,.74,.52,COPPER),(1.53,.74,.32,.28,COPPER),
            (1.81,.3,.3,.55,PORTLAND),(2.36,.39,.01,.58,COPPER)):
        art.tube((x,y,z+h*radius),lo*radius,hi*radius,rise*radius,colour,colour,12)
    for j in range(8):
        a = j*pi/4
        art.tube((x+.88*radius*cos(a),y+.88*radius*sin(a),z+.2*radius),
                 radius*.09,radius*.08,.72*radius,PORTLAND,SILVER,6)


def front(art, base, yaw, bays, floors, style='stone', spacing=4.2):
    """Break the street wall into bays with real projecting cornices and side returns."""
    p = frame(*base,yaw)
    w = spacing*bays
    h = floors*4.6+1.8
    wall = BRICK if style == 'brick' else PORTLAND
    art.box(p(0,10,-3),(w,20,h+3),yaw,wall)
    for level in (.3,5.1,h-.4):
        art.box(p(0,-.25,level),(w+.3,.88,.48),yaw,SILVER)
    art.roof(p(0,10,h),w,20,4,yaw,TILE)
    for j in range(bays):
        u = spacing*(j-bays/2+.5)
        if j % 3 == 1:
            art.box(p(u,4,h),(1.32,1.7,4.5),yaw,wall)
            art.box(p(u,4,h+4.4),(1.65,2,.4),yaw,SILVER)
        for f in range(floors):
            z = .8 + f*4.6
            light = AMBER if (j*7+f*3+bays)%11 < 3 else GLASS
            a = spacing*.26
            for width,lo,hi,depth,tint in (
                (a+.2,z-.13,z+3.42,-.08,SHADE),(a,z,z+3.16,-.12,light),
                (.068,z,z+3.16,-.18,PORTLAND),(a+.33,z-.15,z+.09,-.25,SILVER)):
                art.face([p(u+du,depth,dz) for du,dz in
                          ((-width,lo),(width,lo),(width,hi),(-width,hi))],(tint,)*4)
            if style == 'court':
                art.face([p(u+du,-.16,z+3.13+dz) for du,dz in
                          ((-a,0),(a,0),(0,1.12))],(light,)*3)
        if style != 'brick':
            art.box(p(u-spacing*.45,-.1,5.4),(.45,.68,h-5.8),yaw,wall)
        if style == 'court':
            art.box(p(u,-.18,h),(.88,.72,.84),yaw,SILVER)
            art.tube(p(u,0,h+.66),.46,.04,1.86,PORTLAND,SILVER,5)
    for sign in (-1,1):
        for level in (.5,5,h-.4):
            art.box(p(sign*w*.5,10,level),(.57,20.5,.5),yaw,SILVER)
        for j in range(5):
            art.box(p(sign*w*.5,j*4+.4,.4),(.45,.6,h-.5),yaw,wall)
            for f in range(floors):
                z = .9+f*4.6
                art.face([p(sign*(w*.5+.05),v+2+4*j,z+dz) for v,dz in
                          ((-1,0),(1,0),(1,3),(-1,3))], (GLASS if (j+f*3)%5 else AMBER,)*4)
    if style in ('stone','brick'):
        return
    if style == 'court':
        art.box(p(0,1,h-5),(10,9,15),yaw,PORTLAND)
        for dx in (-4.8,4.8):
            art.tube(p(dx,-3,h-6),1,.85,18,SHADE,PORTLAND,8)
            art.tube(p(dx,-3,h+12),1.05,.05,6,PORTLAND,SILVER,8)
    columns = 8 if style == 'gallery' else 4
    half = 2.1*columns
    for i in range(columns):
        u = (i-(columns-1)*.5)*4
        art.tube(p(u,-3.4,.3),.74,.54,h-.9,SHADE,SILVER,10)
        art.box(p(u,-3.4,h-1.5),(1.62,1.62,.8),yaw,PORTLAND)
    art.box(p(0,-2,h-1),(2*half,5,1.55),yaw,SILVER)
    peak = p(0,-4.45,h+4.4)
    corners = [p(side*half,-4.45,h+.55) for side in (-1,1)]
    art.face([*corners,peak],(SHADE,SHADE,PORTLAND))
    for c in corners:
        beam(art,c,peak,.53,SILVER)
    for i in range(4):
        art.box(p(0,-3.4,i*.15),(half*2+3-i,6-i*.5,.17),yaw,SILVER)
    if style == 'guards':
        for u in (-5,0,5):
            art.box(p(u,-.05,0),(3.75,.35,4.5),yaw,IRON)
            for j in range(8):
                art.face([p(u,-.24,4.5)]+[p(u+1.87*cos(i*pi/8),-.24,4.5+1.87*sin(i*pi/8))
                         for i in (j,j+1)],(IRON,)*3)
    if style in ('guards','gallery'):
        dome(art,p(0,7,h),6 if style == 'guards' else 10)
    if style in ('war','treasury'):
        for sign in (-1,1):
            u = sign*(w/2-5)
            art.tube(p(u,2,-.4),5.8,5.8,h+1,SHADE,PORTLAND,12)
            for level in (4,6,16,h-2):
                art.tube(p(u,2,level),6.04,6.14,.57,SHADE,SILVER,12,SILVER)
            for j in range(8):
                a = (j-3.5)*pi/6
                for level in (1.1,7,11.5,17,21):
                    pane = p(u+5.7*sin(a), 2-5.7*cos(a),level)
                    art.box(pane,(1.62,.21,2.85),yaw+a,AMBER if (j+level)%4==0 else GLASS)
                a -= pi/12
                art.tube(p(u+5.87*sin(a),2-5.87*cos(a),5),.45,.38,h-5,PORTLAND,SILVER,7)
            dome(art,p(u,2,h+.5),5.9)


def bronze(art,p,yaw):
    for z,w,h,col in ((0,4,.35,SHADE),(.35,3,.26,PORTLAND),(.61,2.45,2.18,SHADE),
                       (2.79,2.75,.23,PORTLAND)):
        art.box(p(0,0,z),(w,w,h),yaw,col)
    for s in (-1,1):
        beam(art,p(s*.3,.07*s,3),p(s*.17,0,4.4),.27,IRON)
        beam(art,p(s*.36,0,5.3),p(s*.56,.3,4.4),.19,IRON)
    art.tube(p(0,0,3.6),.53,.39,1.95,IRON,COPPER,8)
    art.tube(p(0,.06,5.54),.24,.23,.54,COPPER,IRON,8,IRON)


def garden(art):
    # A raised L-shaped promenade and a lawn open towards Parliament and the Abbey.
    art.box((866,18,6),(196,356,4.8),0,LAWN)
    for x,y,along,width in ((969,17,358,16),(866,-168,220,17)):
        yaw = pi/2 if x==969 else 0
        art.box((x,y,7),(along,width,4.3),yaw,PORTLAND)
        for i in range(0,along-8,12):
            p = frame(x,y,11.28,yaw)
            art.box(p(i-along/2+5,0,0),(.5,width,.05),yaw,SHADE)
    for i in range(13):
        y = 187-28*i
        plane(art,(979,y,11),1.18+.12*sin(i))
        art.box((978,y,10.8),(6,18,1),0,PORTLAND)
        art.box((978,y,11.8),(5.6,17.6,.66),0,LEAVES)
        if i%3==0:
            bronze(art,frame(977,y-12,11.3,-pi/2),-pi/2)
        for z in (11.82,12.32):
            art.box((974.6,y,z),(.65,4,.21),0,WOOD)
        for dy in (-1.6,1.6):
            art.box((974.6,y+dy,11.3),(.54,.13,1.1),0,IRON)
    for x in range(803,962,26):
        plane(art,(x,-173,11.1),1.2)
    art.box((1025,134,8),(16,135,3.4),0,LAWN)
    for y in (91,142,184):
        plane(art,(1024,y,11.4),1.35)
    bronze(art,frame(1023,164,11.4,pi/2),pi/2)
    front(art,(1041,132,11),-pi/2,23,4,'court')
    front(art,(1033,-42,11),-pi/2,32,5,'stone')
    front(art,(913,-237,11),pi,33,5,'treasury',5.5)
    front(art,(1062,-231,11),pi,23,5,'brick')
    front(art,(1016,279,9),0,21,4,'brick')
    front(art,(1118,150,10),-pi/2,31,4)
    front(art,(641,180,8),pi/2,42,4)
    for x in (769,798,814):
        plane(art,(x,202,10),1.16)
    for y in range(-154,66,35):
        plane(art,(1018,y,11),1.1)
    # The Abbey's 68 m twin west towers and projecting north transept.
    art.box((868,311,5),(161,32,33),0,PORTLAND)
    art.roof((868,311,38),161,32,9,0,TILE)
    front(art,(867,274,10),0,7,6,'court')
    for y in (301,321):
        art.box((941,y,5),(18,18,62),0,PORTLAND)
        for z in (26,43,64):
            art.box((941,y,z),(19,19,1),0,SILVER)
        for x in (932,950):
            for v in (y-9,y+9):
                art.tube((x,v,7),1.7,1.4,61,SHADE,PORTLAND,8)
                art.tube((x,v,68),1.7,.06,10,PORTLAND,SILVER,8)
        for x in (937,941,945):
            art.box((x,y-9,48),(2.3,.2,13),0,GLASS)
    for x in range(760,962,23):
        plane(art,(x,264,8),1.23)


def whitehall(art):
    # Wrap the corners with real returns. The Parliament-facing side of
    # Bridge Street becomes a tree-lined walk on the approach to the Abbey.
    front(art,(624,-28,7),pi,32,5)
    front(art,(626,35,7),0,30,4)
    for x in (563,602,646,690):
        plane(art,(x,19,7),1.25)
        plane(art,(x,-18,7),1.08)
    for x,y in ((706,42),(709,72),(704,127),(706,176),(708,206),(749,218)):
        plane(art,(x,y,8),1.17)
    front(art,(671,325,8),0,34,3,'court')
    art.box((711,362,4),(196,167,3.7),0,LAWN)
    for x in range(655,757,24):
        plane(art,(x,278,8),1.35)
    # Approach to Waterloo Bridge and the first turn onto the South Bank.
    front(art,(586,-1513,10),pi,33,5)
    front(art,(565,-1445,10),0,25,4,'brick')
    front(art,(-146,-1459,8),-.81,20,5)
    for x in range(437,640,31):
        plane(art,(x,-1455,10),1.21)
    for y in range(-1343,-1266,29):
        plane(art,(-50,y,7),1.19)
    garden(art)
    # View north, with Horse Guards recessed and a pair of Baroque corner towers opposite.
    for x,y,bays,floors,style in (
            (824,-303,17,5,'treasury'),(819,-417,32,5,'stone'),(822,-575,36,5,'stone'),
            (830,-711,16,4,'stone'),(842,-809,17,4,'guards'),(826,-892,15,3,'stone'),
            (820,-987,26,4,'brick'),(823,-1120,31,5,'stone'),(821,-1246,22,4,'brick'),
            (769,-342,39,5,'stone'),(766,-561,42,5,'stone'),(767,-710,16,4,'stone'),
            (772,-779,7,3,'portico'),(769,-869,23,5,'war'),(768,-987,26,5,'brick'),
            (772,-1124,31,4,'stone'),(773,-1220,11,5,'brick')):
        front(art,(x,y,10),-pi/2 if x>795 else pi/2,bays,floors,style)
    for i in range(33):
        y = -293-27*i
        if not -856<y<-797:
            plane(art,(813,y,10.4),1.07+.23*sin(i))
        if i%3==1 and not -938<y<-740:
            plane(art,(775,y,10.5),.97)
    for x,y in ((812,-803),(811,-818),(778,-812),(778,-853),(804,-1285)):
        plane(art,(x,y,10.2),1.26)
    front(art,(874,-839,10),-pi/2,43,4,'stone')
    front(art,(730,-786,10),pi/2,41,4,'stone')
    for y in range(-852,-764,3):
        if abs(y+809)>5:
            art.box((816,y,10),(.15,.15,3.3),0,IRON)
            art.box((816,y+1.5,12.7),(.14,3,.13),0,IRON)
    # The road bends around the square before reaching the monument.
    art.box((825,-1342,6),(130,117,6),0,PORTLAND)
    front(art,(812,-1415,12),pi,32,4,'gallery',5.3)
    for z,r0,r1,h,tint in ((12,8,7,2,SHADE),(14,5,5,7,PORTLAND),(21,6,6,1,SHADE),
                             (22,2.4,1.85,32,PORTLAND),(54,2,3,2,COPPER),(56,2.9,2.9,1,SILVER)):
        art.tube((795,-1337,z),r0,r1,h,tint,tint,12,tint)
    bronze(art,frame(795,-1337,57,0),0)



def furniture(k,art):
    red = lin(0xD92029)
    for d in (543,1347,1714,1720,1843,1846,1849,1852,2404,2407,2609,4054,5180):
        p,yaw = site(k,d,9.1)
        art.box(p(0,0,.18),(.89,.89,2.22),yaw,red)
        art.box(p(0,0,2.39),(.95,.95,.09),yaw,red)
        art.tube(p(0,0,2.48),.45,.27,.14,red,red,8,red)
        for a in (yaw,yaw+pi/2,yaw-pi/2):
            panel = frame(*p(0,0,.18),a)
            art.box(panel(0,-.454,.26),(.72,.015,1.54),a,GLASS)
            for row in range(1,8):
                art.box(panel(0,-.47,.26+row*.19),(.74,.023,.028),a,red)
            for x in (-.21,.21):
                art.box(panel(x,-.472,.26),(.035,.02,1.54),a,red)
            art.box(panel(0,-.46,1.89),(.74,.026,.19),a,SILVER)
            art.box(panel(0,-.46,2.12),(.18,.036,.08),a,AMBER)
    for d in (571,1314,1806,2052,2422,2552,2977,4168,4380,4750,5440):
        p,yaw = site(k,d,9.6)
        for x in (-1.95,-.65,.65,1.95):
            art.box(p(x,.52,.18),(.07,.07,2.26),yaw,IRON)
        art.box(p(0,.52,1.41),(4,.08,.095),yaw,red)
        art.box(p(0,.2,.62),(3.3,.45,.13),yaw,red)
        art.box(p(0,0,2.41),(4.3,1.5,.17),yaw,IRON)
        art.box(p(0,0,2.56),(4.4,1.6,.12),yaw,red)
        art.box(p(-1.95,.04,.19),(.08,.97,2.17),yaw,GLASS)
        art.box(p(-2,.04,.46),(.03,.83,1.66),yaw,PORTLAND)
        art.box(p(3,-1.35,.18),(.07,.07,3.03),yaw,IRON)
        art.box(p(3,-1.35,2.3),(.055,.74,.92),yaw,SILVER)
        art.box(p(2.96,-1.35,2.94),(.032,.48,.315),yaw,red)
        art.box(p(2.95,-1.35,2.81),(.04,.65,.075),yaw,IRON)
