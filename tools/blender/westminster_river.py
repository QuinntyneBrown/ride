"""Westminster's Thames crossings and skyline. All lengths are in metres."""
from math import pi, sin, cos, tau

from arenberg import beam
from iten_landmarks import site
from westminster_streets import (
    AMBER, BRICK, COPPER, GLASS, IRON, PORTLAND, SHADE, SILVER, TILE,
    frame, front, plane)
from worldkit import lin

STONE, BUFF, GOLD, GILT, PINE, JADE, NIGHT, RED = map(lin, (
    0xC49357, 0xFFD38B, 0xE78916, 0xFFE47C, 0x1F574E, 0x4C9881, 0x20253A, 0xD52B30))


def elizabeth(art, panel, clocks):
    # Four square faces. The clock centres are 55 m above the 7 m abutment.
    x, y = 456, 25
    for z,w,h,c in ((6,15,4,STONE),(10,12.3,44,STONE),(54,14,1.7,GOLD),
                    (55.7,13,11,BUFF),(66.7,14.2,2,GOLD),(68.7,11.9,7,NIGHT)):
        art.box((x,y,z),(w,w,h),0,c)
    for a in (0,pi/2,pi,-pi/2):
        p = frame(x,y,0,a)
        def block(u,d,z,w,h,tint,depth=.17):
            art.box(p(u,-d,z),(w,depth,h),a,tint)
        for u in (-5,-3,-1,1,3,5):
            block(u,6.18,13,1.07,39,SHADE)
            for z in range(15,50,6):
                block(u,6.26,z,.68,4.2,GLASS)
                block(u,6.35,z,.11,4.2,GILT)
                block(u,6.35,z+2.4,.75,.12,BUFF)
            block(u,6.62,66,1.12,1.27,SILVER)
            block(u,6.74,66,.2,1.27,RED)
            block(u,6.74,66.56,1.12,.22,RED)
        for u in range(-6,7,2):
            block(u,6.38,11,.34,43,BUFF,.55)
            block(u*.91,6.02,68,.45,8,BUFF,.48)
            block(u*.91,6.3,68,.16,8,GOLD)
        for z in (12,52,55.5,56.5,67.4,68.3,75.5):
            block(0,6.92,z,14.1,.34,GILT,.43)
        for sign in (-1,1):
            for u in (4.4,5.6):
                block(sign*u,6.59,56.9,.8,8.8,GOLD)
                block(sign*u,6.71,57.2,.26,8.1,GILT)
            art.tube(p(sign*6,-6,54),.62,.57,15,STONE,BUFF,8)
            art.tube(p(sign*6,-6,69),.7,.04,7.2,BUFF,GILT,8)
        panel(clocks,[p(u,-6.6,z) for u,z in ((-3.82,58.18),(3.82,58.18),
                                              (3.82,65.82),(-3.82,65.82))])
        # The broad roof has square eaves, a steep pitch and gilded seams.
        art.face([p(u,v,h) for u,v,h in ((-6.6,-6.6,75.7),(6.6,-6.6,75.7),
                                           (2.4,-2.4,89.1),(-2.4,-2.4,89.1))],
                 (NIGHT,TILE,TILE,NIGHT))
        for j in (-2,-1,0,1,2):
            beam(art,p(j*3.3,-6.64,75.67),p(j*1.2,-2.43,89.2),.17,GOLD)
        for j in range(-2,3):
            art.tube(p(2.3*j,-6.15,76),.36,.03,2.6,BUFF,GILT,5)
    for z,lo,hi,h,c in ((89,3.4,3,.83,GOLD),(89.83,2.4,2.35,3.7,AMBER),
                         (93.53,3.1,2.8,.69,GILT),(94.22,2.8,.31,7.1,TILE),
                         (101.32,.39,.06,1.98,GILT)):
        art.tube((x,y,z),lo,hi,h,c,c,8,c)
    for j in range(8):
        a = tau*j/8
        beam(art,(x+2.5*cos(a),y+2.5*sin(a),89.6),
             (x+2.5*cos(a),y+2.5*sin(a),93.7),.26,GOLD)


def palace_bank(art, palace, panel):
    # The long east-front plate supplies carved windows. Its Gothic roofline
    # stands clear of the projecting stone terrace, awnings and buttresses.
    art.box((454,157,4),(34,244,22),0,STONE)
    panel(palace,[(433,y,z) for y,z in ((32,6),(282,6),(282,43),(32,43))])
    art.box((415,160,.4),(42,285,5.5),0,SHADE)
    art.box((417,160,5.7),(46,285,.56),0,PORTLAND)
    for y in range(41,285,14):
        art.box((432.8,y,6),(.95,.98,19),0,BUFF)
        art.tube((432.8,y,25),1,.16,10,BUFF,GILT,6)
        art.tube((395,y,6),.22,.1,3.6,IRON,COPPER,7)
        art.tube((395,y,9.6),.26,.43,.69,AMBER,AMBER,8,AMBER)
        if 82<y<220:
            art.box((421,y,6.2),(13,13.5,3.2),0,PORTLAND)
            art.roof((421,y,9.4),13.6,13,1.7,pi/2,PINE)
    # Victoria Tower to the south and the octagonal Central Tower.
    art.box((498,277,6),(27,27,88),0,STONE)
    for h in (27,45,62,78,92):
        art.box((498,277,h),(28.3,28.3,1.2),0,BUFF)
    for n in range(4):
        p = frame(498,277,0,n*pi/2)
        for u in (-9,-4.5,0,4.5,9):
            for z in (34,51,67,82):
                art.box(p(u,-13.52,z),(2.2,.28,8.1),pi*n/2,GLASS)
                art.box(p(u,-13.81,z),(.28,.31,8.4),pi*n/2,BUFF)
        art.tube(p(13,-13,9),1.93,1.78,83,STONE,BUFF,8)
        art.tube(p(13,-13,92),1.78,.19,13.5,BUFF,GILT,8)
    art.tube((498,277,93),.34,.15,25,SILVER,SILVER,6)
    art.box((498,281,111),(.1,8,5),0,RED)
    for z,lo,hi,h,c in ((6,10,9,42,STONE),(48,9,8,12,GLASS),
                         (60,9.5,.4,38,BUFF)):
        art.tube((484,158,z),lo,hi,h,c,c,8)
    for height in (47,59,62):
        art.tube((484,158,height),10,10,.88,BUFF,GILT,8,BUFF)
    for j in range(8):
        a = j*pi/4
        x,y = 484+9*cos(a),158+9*sin(a)
        art.tube((x,y,25),1.19,.86,37,STONE,BUFF,7)
        art.tube((x,y,62),1.15,.04,10,BUFF,GILT,7)
        beam(art,(x,y,60),(484,158,98),.63,STONE)
        for z in range(64,96,4):
            r = 9.5*(98-z)/38
            art.tube((484+r*cos(a),158+r*sin(a),z),.59,.25,1.41,STONE,BUFF,5)

    # Portcullis House. Deep bronze fins, arcaded base and fourteen chimneys.
    art.box((469,-67,5),(86,88,28),0,GLASS)
    art.box((469,-67,33),(78,78,8),0,NIGHT)
    for n in range(4):
        a = pi/2*n
        p = frame(469,-67,0,a)
        for h in (12,17,22,27,32):
            art.box(p(0,-44,h),(89,.96,1.3),a,PORTLAND)
        for j in range(-7,8):
            art.box(p(j*6,-44,6),(.83,1.65,27),a,PINE)
            art.box(p(j*6,-45,12),(.26,.46,20.4),a,BUFF)
            art.box(p(j*5,-39,34),(3.8,.26,4),a,TILE)
        for j in range(4-n%2):
            u = 18*(j-(3-n%2)*.5)
            art.tube(p(u,-31,39),3.25,2.14,11,IRON,COPPER,8,TILE)
            art.tube(p(u,-31,49.8),2.6,2.7,.76,TILE,COPPER,8,NIGHT)
    for y in range(-140,-1430,-45):
        plane(art,(403,y,7),1.32)
    for y in range(-218,-1400,-132):
        front(art,(427,y,7),-pi/2,30,5,'stone' if y%8 else 'brick')
    art.box((538,-464,0),(288,1956,5.81),0,SHADE)
    for y in range(312,601,24):
        plane(art,(411,y,6),1.64)
    front(art,(445,424,6),-pi/2,48,5,'brick')
    art.box((475,-700,0),(168,1540,6.45),0,SHADE)
    art.box((392,-705,6.4),(2,1540,.56),0,PORTLAND)


def metalwork(k,art,d,side):
    """Thin face strips cut a row of three-lobed openings in each panel."""
    p,_ = site(k,d,side)
    for z in (.26,1.2):
        beam(art,p(0,0,z),k.road.pos(d+4,side,z),.145,JADE)
    for u in (.5,1.5,2.5,3.5):
        def leaf(i,s):
            a = tau*i/15+pi/2
            r = (.347-.099*sin(3*a))*s
            return p(u+r*cos(a),0,.74+r*sin(a))
        for j in range(15):
            art.face((leaf(j,1),leaf(j+1,1),leaf(j+1,.8),leaf(j,.8)),(JADE,PINE,PINE,JADE))
        beam(art,p(u-.5,0,.2),p(u-.5,0,1.2),.069,PINE)


def lanterns(art,p,bridge):
    h = 4.7 if bridge else 5.7
    colour = PINE if bridge else IRON
    art.tube(p(0,0,.12),.14,.081,h,colour,colour,8)
    if bridge:
        art.tube(p(0,0,.18),.35,.23,1.7,PINE,JADE,8)
        for z,r in ((.32,.37),(1.83,.29),(3.6,.23),(4.16,.19)):
            art.tube(p(0,0,z),r,r,.14,GOLD,GILT,8)
        for sign in (-1,1):
            beam(art,p(0,0,3.44),p(0,sign*.9,h),.108,PINE)
            beam(art,p(0,0,4.48),p(0,sign*.9,h),.083,JADE)
            beam(art,p(0,0,3.97),p(0,sign*.9,h),.052,GOLD)
    for arm in ((-.9,0,.9) if bridge else (0,)):
        z = h + (.22 if not arm else 0)
        for lo,hi,rise,col in ((.18,.21,.15,colour),(.21,.34,.64,AMBER),(.38,.38,.09,colour),
                               (.36,.13,.25,colour),(.12,.025,.2,GILT)):
            art.tube(p(0,arm,z),lo,hi,rise,col,col,8,col)
            z+=rise
        if bridge:
            for sign in (-1,1):
                beam(art,p(0,arm+sign*.2,z-1.2),p(0,arm+sign*.34,z-.54),.058,PINE)


def river_bus(art,x,y):
    for side in (-1,1):
        art.box((x+3*side,y,1),(2.48,37,1.37),0,TILE)
        art.box((x+4*side,y,2.4),(.23,36,.66),0,SILVER)
    art.box((x,y,2.21),(9.1,37,.56),0,SILVER)
    art.box((x,y,2.7),(8.4,29,2.83),0,GLASS)
    art.box((x,y,5.5),(9.1,29.5,.5),0,SILVER)
    art.box((x,y-9,6),(5,5,1.65),0,GLASS)
    art.box((x,y-9,7.62),(5.6,5.9,.35),0,SILVER)
    for i in range(-6,7):
        art.box((x,y+2.1*i,3.1),(8.43,1.75,1.91),0,AMBER if i%3 else SHADE)


def crossings(art):
    # Westminster Pier and the two pale, leaning fans flanking Hungerford.
    art.box((372,-111,1),(13,131,1.49),0,TILE)
    art.box((372,-111,2.42),(13,131,.41),0,PORTLAND)
    for y in (-46,-157):
        for dx in (-1,1):
            beam(art,(372,y+dx,2.8),(393,y+dx,6.8),.46,SILVER)
    river_bus(art,359,-97)
    art.box((189,-1050,10),(423,20,4.7),0,TILE)
    for side in (-1,1):
        y=-1050+side*13
        art.box((189,y,10),(423,5,1.23),0,SILVER)
        for x in range(23,409,58):
            art.box((x,y,1),(6,7,9),0,BRICK)
            tip = (x,y+side*6,38)
            beam(art,(x,y,10),tip,.9,SILVER)
            for d in (-27,-20,-13,-6,6,13,20,27):
                beam(art,tip,(x+d,y,11),.14,SILVER)
    # Waterloo Bridge's five shallow spans.
    for i in range(5):
        x = 1+78*i
        if i:
            art.box((x,-1480,1),(5,30,7),0,SHADE)
        for side in (-1,1):
            y = -1480+side*12.5
            for j in range(14):
                def pt(n,top):
                    return (x+78*n/14,y,9 if top else 3.6+4.1*sin(pi*n/14))
                art.face((pt(j,0),pt(j+1,0),pt(j+1,1),pt(j,1)),(SHADE,SHADE,SILVER,SILVER))


def south_bank(k,art,county,panel):
    # The quay steps in below the observation wheel. The rest is full width.
    for lo,hi,edge in ((-1850,-861,1),(-861,-568,-95),(-568,517,1)):
        art.box(((edge-270)/2,(lo+hi)/2,-.6),(270+edge,hi-lo,6.34),0,SHADE)
        art.box((edge,(lo+hi)/2,5.54),(2.4,hi-lo,.59),0,PORTLAND)
    # National Theatre fly towers on two axes, then the raised Festival Hall.
    for x,y,yaw,accent in ((-84,-1600,0,BRICK),(-132,-1546,pi/4,GLASS)):
        art.box((x,y,6),(50,52,36),yaw,accent)
        for h in (10,15,20):
            art.box((x,y,h),(66,74,1.5),yaw,SHADE)
        art.box((x,y,38),(46,45,14),yaw,SHADE)
    for y in range(-1580,-1502,23):
        plane(art,(-12,y,7),1.4)
    art.box((-274,-1002,6),(74,121,27),0,GLASS)
    art.box((-274,-1002,19),(86,127,16),0,PORTLAND)
    art.box((-274,-1002,31),(87,118,2.1),0,GLASS)
    for y in range(-1056,-945,12):
        art.tube((-234,y,7),1,.9,13,SHADE,SILVER,8)
    for h in range(5):
        art.box((-230,-1002,6+h*.46),(30-h*3,96,.48),0,PORTLAND)
    for y in range(-1200,-945,21):
        plane(art,(-201,y,7),1.2)
    # Jubilee Gardens at the foot of the Eye, with curved granite paths.
    art.box((-133,-706,5.31),(73,303,.72),0,lin(0x5A8539))
    for j in range(64):
        y = -857+j*4.5
        def walk(t,v):
            return (-133+19*sin(t*.05)+v,t,6.14)
        art.face((walk(y,-3),walk(y,3),walk(y+4.5,3),walk(y+4.5,-3)),(PORTLAND,)*4)
        for side in (-1,1):
            beam(art,walk(y,3*side),walk(y+4.5,3*side),.52,SILVER)
    for x,y in ((-164,-829),(-116,-740),(-147,-610),(-122,-586),(-164,-645),
                (-210,-898),(-198,-857),(-202,-812),(-207,-689),(-192,-639)):
        plane(art,(x,y,6),1.1)
    for i in range(6):
        x,y = -156,-927+43*i
        art.box((x,y,5.71),(26,38,.81),0,lin(0x4B7035))
        for j in (-7,8):
            art.box((x+j,y,6.52),(4.4,27,.39),0,PORTLAND)
            art.box((x+j,y,6.91),(4.2,26.8,.28),0,lin(0x7C3245))
    for y in range(-920,-698,18):
        art.box((-161,y,7.06),(2.4,5,.75),0,lin(0x4E6432))
    # The wheel and capsules are dynamic. The deck and A-frame are fixed.
    art.box((-91,-687,1),(25,65,5.64),0,PORTLAND)
    for y in (-720,-654):
        beam(art,(-109,y,6),(-79,-687,67),1.98,SILVER)
        beam(art,(-169,y,6),(-89,-687,62),.24,SILVER)
    for y in range(-716,-651,8):
        art.tube((-91,y,7),4.4,.04,3.7,SILVER,SILVER,8)
    # Ten slim bays per row suggest the Shell Centre's tower at street scale.
    art.box((-250,-726,6),(36,46,105),0,PORTLAND)
    for h in range(10,109,4):
        art.box((-250,-726,h),(36.1,46.1,2.36),0,GLASS)
    for x in range(-268,-229,4):
        art.box((x,-726,7),(.76,46.5,104),0,SILVER)
    for y in range(-748,-702,4):
        art.box((-250,y,7),(36.5,.71,104),0,SILVER)
    front(art,(-291,-1310,7),pi/2,29,6,'stone')
    front(art,(-218,-905,7),pi/2,15,5,'stone')
    front(art,(-224,-597,7),pi/2,32,7,'stone')
    # The diagonally approaching road crosses x=-80 close to y=-447.
    # Start the facade after the bend so the columns stay on the promenade.
    # The centre of County Hall bows away from the promenade.
    art.box((-107,-282,5),(34,233,24),0,PORTLAND)
    for j in range(32):
        def col(n,z):
            return (-68-14*max(0,1-((n-16)/6)**2),-400+236*n/32,z)
        panel(county,[col(j,6),col(j+1,6),col(j+1,44),col(j,44)],(j/32,.5,(j+1)/32,1))
        if 10<=j<=22:
            x,y,_ = col(j,6)
            art.tube((x+.14,y,9),.68,.58,14,SHADE,PORTLAND,8)
    for y in range(-380,-94,36):
        plane(art,(-8,y,7),1.1)
    for x in range(-164,-26,24):
        plane(art,(x,-63,7))
    for y in range(-228,331,120):
        front(art,(-249,y,8),pi/2,26,4,'brick' if y>27 else 'stone')
    for x,y in ((-158,60),(-100,87),(-108,201),(-150,226),(-180,249),(-143,148)):
        plane(art,(x,y,8),1.4)
    # Albert Embankment follows the last bend. The roadway needs masonry
    # beneath it here, not a third bridge crossing the middle of the river.
    for d in range(5998,6490,4):
        a,b = (k.road.pos(t,12.25,-.22) for t in (d,d+4))
        art.face((a,b,(b[0],b[1],0),(a[0],a[1],0)),(SHADE,SHADE,IRON,IRON))
        for h in (0,.66):
            beam(art,k.road.pos(d,11.34,h),k.road.pos(d+4,11.34,h),.66,PORTLAND)
    for d in range(6050,6410,24):
        plane(art,k.road.pos(d,-24),1.14)
    river_bus(art,168,242)


def bus_lane(k,art):
    # Two rows 1.6 m tall, separated by 1 m. Align each stroke to the local
    # road grade so the paint stays below the tyres on the crown of the bridge.
    glyph = {'B':(6,5,6,5,6), 'U':(5,5,5,5,7), 'S':(7,4,7,1,7),
             'L':(4,4,4,4,7), 'A':(2,5,7,5,5), 'N':(5,7,7,7,5), 'E':(7,4,7,4,7)}
    for d in (48,145,238,320,562,1241,1880,2130,2386,2654,3260,3430,4142,4346,5131,6126):
        for word,at in (('BUS',d+2.6),('LANE',d)):
            for i,ch in enumerate(word):
                u = 5.7+(len(word)*.5-.5-i)*.64
                for j,mask in enumerate(glyph[ch]):
                    for col in range(3):
                        if not mask&(4>>col):
                            continue
                        x,y = at-.32*j,u+.16*(1-col)
                        art.face([k.road.pos(x+du,y+dv,.123) for du,dv in
                                  ((0,0),(.32,0),(.32,.16),(0,.16))],(SILVER,)*4)
    for d in range(10,409,4):
        for side in (7.92,-9.9):
            p,_ = site(k,d,side)
            art.tube(p(0,0,.18),.102,.102,.91,IRON,PINE,7,IRON)
            art.tube(p(0,0,.88),.104,.104,.09,SILVER,SILVER,7)
