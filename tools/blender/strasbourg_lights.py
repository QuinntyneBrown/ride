"""Lanterns, painted wood and stone on the Strasbourg course.

Each display contributes vertex colours to the ride's existing Glow batches.
X follows the road, Y points left, heights are relative to the nearest sett.
"""
from math import cos, sin, pi, tau
from random import Random

from arenberg import beam
from iten_landmarks import picture, site
from worldkit import Painted, lin


snow, honey, amber, ivory, blush = map(lin, (
    0xFFFCED, 0xFFD16F, 0xF29730, 0xFFE8AD, 0xFF7265))
wine, red, dark, blue, green = map(lin, (
    0x6B1127, 0xEB1D38, 0x241828, 0x86C9FF, 0x124139))


def panel(art, points, colour):
    # A decoration suspended across the lane is seen from both sides.
    art.face(points, (colour,) * len(points))
    art.face(points[::-1], (colour,) * len(points))


def stroke(art, points, width, colour):
    for a,b in zip(points, points[1:]):
        beam(art, a, b, width, colour)


def globe(art, c, r, colour, depth=1, height=1, sides=8):
    """Low-poly wooden beads, dark under the equator, lit from above."""
    x,y,z = c
    for up, radius, value in ((-.94,.38,.34),(-.5,.87,.63),(.29,.96,1),(.83,.56,1.15),(1,.03,1)):
        edge = [(x+r*radius*depth*cos(tau*i/sides), y+r*radius*sin(tau*i/sides), z+r*height*up)
                for i in range(sides)]
        tint = tuple(min(1,v*value) for v in colour[:3]) + (1,)
        if up == -.94:
            art.face(edge[::-1], (tint,)*sides)
        else:
            for i in range(sides):
                art.face((prev[i-1],prev[i],edge[i],edge[i-1]),(shade,shade,tint,tint))
        prev,shade = edge,tint


def star(art, at, x, y, z, r, colour, tips=5, rim=False):
    ring=[]
    for i in range(2*tips):
        a = pi*i/tips
        length = r*(.39 if i%2 else 1)
        ring.append(at(x,y+length*sin(a),z+length*cos(a)))
    for a,b in zip(ring,ring[1:]+ring[:1]):
        panel(art,[a,b,at(x-r*.18,y,z)],colour)
        if rim:
            beam(art,a,b,r*.075,snow)


def pendant(art, at, x, y, z, r, colour):
    art.tube(at(x,y,z+r),r*.19,r*.21,.13,amber,honey,6)
    for i in range(8):
        a = i*pi/4
        stroke(art,[at(x+r*cos(a)*sin(phi*pi/8), y+r*sin(a)*sin(phi*pi/8),
                       z+r*cos(phi*pi/8)) for phi in range(9)],.04,colour)
    star(art,at,x,y,z,.55*r,ivory,6)


# Single strokes keep the names readable at a distance without a texture atlas.
LETTERS = {
    'A':'004980/2464', 'B':'00097988867505/057584817000', 'C':'891908011080',
    'D':'00096987826000', 'E':'89090080/0545', 'F':'890900/0565',
    'G':'8979191000808444', 'H':'0009/0585/8089', 'I':'0989/4940/0080',
    'K':'0009/890480', 'L':'090080', 'M':'0009458980', 'N':'00098089',
    'O':'0119798881701001','R':'00097988867505/4580', 'S':'890905858000',
    'T':'0989/4940','U':'090110708189','V':'094089'
}


def lettering(art, at, word, y, z, unit, colour):
    for i,letter in enumerate(word):
        if letter == ' ':
            continue
        left = y + unit*((len(word)/2-i)*1.11-.11)
        for path in LETTERS[letter].split('/'):
            pts = [at(-.1,left-.1*unit*int(a),z+.13*unit*int(b))
                   for a,b in zip(path[0::2],path[1::2])]
            stroke(art,pts,.113*unit,colour)


def bear(art, at, s=1, tilt=1, fur=amber, pads=snow):
    def part(x,y,z,r,tint,depth=1,height=1):
        globe(art,at(x*s,y*s,z*s),r*s,tint,depth,height)
    part(0,0,.67,.70,fur,.86,1.01)
    part(-.52,0,.72,.34,pads,.48,1.17)
    for i in (-1,1):
        part(-.23,.62*i,.7,.24,fur,1.32,1.52)
        part(-.39,.54*i,.28,.37,fur,1.21,.87)
        part(-.75,.54*i,.31,.26,pads,.43,.85)
        part(-.03,.23*tilt+i*.51,1.78-.13*i*tilt,.22,fur)
        part(-.20,.23*tilt+i*.51,1.78-.13*i*tilt,.14,pads,.42)
    part(-.08,.21*tilt,1.47,.56,fur,.90,.84)
    for i in (-1,1):
        part(-.53,.22*tilt+.205*i,1.54-.047*i*tilt,.06,dark)
    part(-.55,.17*tilt,1.35,.25,pads,.62,.75)
    part(-.704,.17*tilt,1.38,.092,dark,.7,.72)


def porte(k, art):
    at,h = site(k,134)
    rng=Random(140)
    for side in (-1,1):
        y=side*5.56
        k.halo(at(-.75,y,2.78),'bulb')
        k.halo(at(-.91,y,5.16),'glow-door')
        art.box(at(0,y,0),(1.15,1.52,3.34),h,ivory)
        for j in range(7):
            star(art,at,-.60,y+sin(1.1*j)*.36,.35+j*.425,.26 if j%3 else .39,amber)
        bear(art,lambda x,v,z: at(x,y+v,3.29+z),1.45,-side)
    def arch(angle, radius=1):
        return .0,5.56*radius*sin(angle),5.62+3.84*radius*cos(angle)
    for i in range(89):
        a=(i-44)*pi/88
        x,y,z=arch(a)
        if i:
            beam(art,last,at(x,y,z),.47,ivory)
        last=at(x,y,z)
        _,u,v=arch(a,rng.uniform(1.13,1.42))
        beam(art,last,at(0,u,v),.07,snow if i%3 else honey)
        if i%4==0:
            star(art,at,-.12,u,v,.12,snow,7)
    for j in range(-4,5):
        _,y,z=arch(j*.308)
        star(art,at,-.36,y,z+.16,.32 if j%2 else .87,amber,5,True)
        if not j%2:
            k.halo(at(-.53,y,z+.32),'bulb')
    lettering(art,at,'STRASBOURG',0,7.0,.58,snow)
    lettering(art,at,'NOEL',0,6.18,.413,honey)
    for v in (-.12,-.31):
        globe(art,at(-.1,v,6.82),.041,ivory,sides=5)


def curtains(k, art):
    rng=Random(276)
    for j,d in enumerate((151,182,207,235,262,292)):
        at,h=site(k,d)
        beam(art,at(0,-8.1,9.2),at(0,8.1,9.2),.034,dark)
        beam(art,at(0,0,9.2),at(0,0,7.49),.047,honey)
        k.halo(at(-.26,0,6.58),'bulb')
        pendant(art,at,0,0,6.57,.82,snow if j%2 else honey)
        for side in (-1,1):
            k.halo(at(-.28,side*5.6,8.31),'neon-pink')
            for row in range(25):
                t=row/24
                z=9.2-5.56*t
                inner=2.39+4.45*(1-(1-(min(t,.70)/.70)**2)**.5)
                if t>.7:
                    inner=6.84-.6*((t-.7)/.3)**.45
                p=at(0,side*inner,z)
                if row:
                    beam(art,old,p,.09,ivory)
                old=p
                for i in range(round((7.9-inner)*5.5)):
                    y=side*(7.93-i*.18)
                    tint=rng.choice((red,blush,wine,red))
                    panel(art,[at(.08,y-.058,z),at(.08,y,z+.12),at(.08,y+.058,z),at(.08,y,z-.12)],tint)
            for i in range(24):
                y=2.53+i*.23
                stop=9.2-3.88*(1-((6.84-min(y,6.84))/4.45)**2)**.5
                beam(art,at(.12,side*y,9.2),at(.12,side*y,3.6 if y>6.78 else stop),.053,wine)


def carousel_horse(art, at, size=1):
    def p(x,y,z):
        return at(size*x,size*y,size*z)
    # Bent forelegs and outstretched rear legs around the brass pole.
    pale = lin(0xFFEFCC)
    for side in (-1,1):
        y = side*.12
        fore = [(.28,y,.92),(.60,y,.84),(.76,y,.84),(.71+side*.14,y,.50)]
        back = [(-.38,y,.96),(-.46,y,.74),(-.71+side*.06,y,.58),(-.75,y,.32+side*.14)]
        for leg in (fore,back):
            line = [p(*pt) for pt in leg]
            stroke(art,line,.095*size,pale)
            globe(art,line[-1],.07*size,dark,sides=5)
    globe(art,p(0,0,1),.245*size,pale,2.26,.94)
    globe(art,p(-.04,0,1.1),.226*size,red,1,.83)
    globe(art,p(-.07,0,1.22),.143*size,wine,1.46,.51)
    stroke(art,[p(-.42,0,1.09),p(-.75,0,1.13),p(-.83,0,.75),p(-.96,0,.64)],.106*size,honey)
    stroke(art,[p(.23,0,1.15),p(.34,0,1.43),p(.46,0,1.57)],.156*size,amber)
    beam(art,p(.35,0,1.01),p(.50,0,1.51),.21*size,pale)
    globe(art,p(.55,0,1.5),.15*size,pale,1.18)
    beam(art,p(.59,0,1.49),p(.77,0,1.27),.14*size,pale)
    beam(art,p(.51,0,1.5),p(.43,0,1.76),.077*size,pale)
    for side in (-1,1):
        globe(art,p(.61,.143*side,1.53),.028*size,dark,sides=4)


def carousel(k, art):
    at,h = site(k,1851,-10.54)
    # Twelve cream medallions surround the narrower red and cream gallery.
    for z,r,thick,tint in ((.03,5.57,.27,wine),(.3,5.65,.1,honey),(2.58,3.12,.24,honey),
                           (5.17,5.49,.79,ivory),(5.90,5.55,.12,amber)):
        art.tube(at(0,0,z),r,r,thick,wine,tint,24,cap=tint)
    art.tube(at(0,0,.36),2,2,5.46,dark,wine,24,cap=red)
    for j in range(12):
        a=tau*j/12
        def local(x,y,z):
            return at(x*sin(a)+y*cos(a), -x*cos(a)+y*sin(a), z)
        def pt(angle,r,z):
            return at(r*cos(angle+a), r*sin(angle+a), z)
        k.halo(local(0,5.72,5.65),'bulb')
        k.halo(local(0,3.10,2.73),'glow-door')
        panel(art,[pt(0,5.53,6),pt(tau/12,5.53,6),at(0,0,8.33)],wine if j%2 else ivory)
        beam(art,local(0,5.53,6),at(0,0,8.33),.085,honey)
        for n in range(9):
            globe(art,pt(tau*n/108,5.59,.23),.054,snow,sides=4)
        for x,y,z,rise,tint in ((0,2.06,.39,4.88,ivory),(0,3.04,2.86,2.42,snow),
                                (0,4.42,.4,4.85,honey)):
            art.tube(local(x,y,z),.105,.097,rise,amber,tint,6)
        # Gilt pendants and a little pointed turret between the light chases.
        art.tube(local(0,5.52,5.25),.18,.28,.76,honey,ivory,8)
        art.tube(local(0,5.52,6.01),.35,.015,.57,red,honey,8,cap=honey)
        globe(art,local(0,5.52,6.61),.086,snow)
        for n in range(16):
            u=n*tau/16
            edge = [pt(tau/24+.193*cos(v),5.69,5.6+.405*sin(v)) for v in (u,u+tau/16)]
            panel(art,[*edge,pt(tau/24,5.77,5.6)],wine)
            globe(art,edge[0],.104,snow,sides=5)
        for n in range(9):
            beam(art,pt(n*tau/108,3,2.7),pt(n*tau/108,3,3.65),.047,honey)
        for y,z in ((5.23,5.18),(3.03,3.74)):
            chain=[pt(tau*n/96,y,z-.29*sin(pi*n/8)) for n in range(9)]
            stroke(art,chain,.135,green)
            for n in (2,5,7):
                globe(art,chain[n],.144,red,sides=6)
        carousel_horse(art,lambda x,y,z: local(x,y+4.42,z+.44+.32*(j%2)))
    art.tube(at(0,0,8.21),.31,.12,.52,amber,honey)
    carousel_horse(art,lambda x,y,z: at(.3*x+y,-x+.3*y,z+8.35),.72)


def west_front(k, art):
    # The road bends past an abridged west front. Match the rose and ribs
    # to the existing cut-out, then give them depth as the rider approaches.
    at,h=site(k,2024,31)
    cx,cz,r=-30.22,31.55,5.47
    def spoke(a,radius,x=0):
        return at(cx+x,radius*cos(a),cz+radius*sin(a))
    def arc(radius,x):
        return [spoke(i*tau/64,radius,x) for i in range(65)]
    for i in range(32):
        a=i*tau/32
        for start,end,colour in ((.62,2.02,ivory),(2.02,2.42,lin(0x395697)),
                                 (2.42,3.48,amber),(3.48,5.01,lin(0x384936))):
            panel(art,[spoke(angle,rad) for angle,rad in
                       ((a,start),(a,end),(a+tau/32,end),(a+tau/32,start))],colour)
        beam(art,spoke(a,.5,-.15),spoke(a,r,-.15),.121 if i%2 else .198,dark)
    stroke(art,arc(r,-.21),.37,honey)
    stroke(art,arc(.64,-.23),.25,amber)
    for i in range(16):
        a=i*tau/16
        for direction in (-1,1):
            stroke(art,[spoke(a,1,-.25),spoke(a,4.4,-.25),
                        spoke(a+direction*.06,4.86,-.25),spoke(a+direction*pi/16,r,-.25)],.123,honey)
    for i in range(12):
        art.tube(at(cx,-5.3+i*.963,39.26),.135,.215,1.2,ivory,honey,5,cap=ivory)
    for side in (-1,1):
        for i,z in enumerate((27.3,32.2,27.3)):
            v=side*(1.04+i*.94)
            beam(art,at(-31,v,12.6),at(-31,v,z),.29,lin(0xAC6648))
        for y in (7.28,10.21,13.87,18.98):
            beam(art,at(-30.36,y*side,1),at(-30.36,y*side,41.2),.31,lin(0x87432F))
            beam(art,at(-30.6,y*side,1),at(-30.6,y*side,12.9),.17,honey)
    for v,z in ((10.62,92.1),(0,37),(0,30),(-15,14),(15,14)):
        k.halo(at(-31.5,v,z),'bulb')
    star(art,at,-30.15,10.62,92.12,.91,ivory,7)


def chalet(k, lamps):
    """The five hammered pots face the road in front of the open serving hatch."""
    # Turn the hatch 15 degrees toward arriving riders to reveal the pots.
    counter,h=site(k,3582,5.98)
    angle=-pi/12
    def at(x,y,z):
        return counter(x*cos(angle)-y*sin(angle),x*sin(angle)+y*cos(angle),z)
    h+=angle
    oak, pine, copper, copper_lip = map(lin, (0x723C31,0x244B2D,0xA43C19,0xFFBB5C))
    def box(x,y,z,w,d,height,tint):
        lamps.box(at(x,y,z),(w,d,height),h,tint)
    box(0,.05,0,5.8,3.04,1.06,oak)
    box(0,1.42,1,5.8,.28,1.89,dark)
    for side in (-1,1):
        box(2.73*side,.04,1,.31,3,1.79,oak)
        box(2.73*side,-1.51,1,.31,.11,1.79,honey)
        for row in range(4):
            box(2.908*side,.04,.2+row*.25,.08,3,.062,copper_lip)
    box(0,-1.44,1,5.95,.91,.12,dark)
    box(0,-1.86,1.04,5.97,.11,.10,honey)
    for i in range(-2,3):
        x=.91*i
        for z,r0,r1,d,lo,hi in ((1.12,.25,.385,.26,copper,copper_lip),
                                 (1.38,.385,.361,.14,copper_lip,copper),
                                 (1.52,.39,.39,.06,dark,dark)):
            lamps.tube(at(x,-1.53,z),r0,r1,d,lo,hi,16,cap=wine)
        for v in (-.41,.41):
            beam(lamps,at(x+v,-1.53,1.56),at(x+v,-1.53,1.38),.065,dark)
        box(x,-1.54,.16,.81,.13,.72,red if i%2 else green)
        for zz in (.19,.83):
            box(x,-1.64,zz,.84,.07,.042,honey)
        # Star appliqués on checked red and green counter panels.
        star(lamps,lambda _,v,z: at(x+v,-1.7,z),0,0,.52,.254,ivory,7)
    for x in (-2.42,2.42):
        lamps.tube(at(x,-1.67,1.12),.087,.14,.39,red,blush,8,cap=ivory)
    lamps.roof(at(0,-.04,2.82),3.61,5.84,1.2,h+pi/2,wine)
    for side in (-1,1):
        beam(lamps,at(0,-2.26,4.03),at(side*3.25,-2.26,2.79),.19,amber)
        for i in range(13):
            globe(lamps,at(side*.251*i,-2.39,4.02-.095*i),.081,snow,sides=5)
    # A second sign faces the approach at the gable end.
    box(-2.97,-.05,1.56,.14,3.1,1.18,green)
    sign=lambda x,y,z:at(x-3.03,y,z)
    lettering(lamps,sign,'VIN',0,2.15,.363,ivory)
    lettering(lamps,sign,'CHAUD',0,1.72,.293,ivory)
    box(0,-2.14,2.59,6.13,.15,.31,pine)
    for j in range(-15,16):
        x=j*.2
        globe(lamps,at(x,-2.27,2.59),.121,red if j%3==0 else pine,sides=5)
        globe(lamps,at(x,-2.29,2.36),.066,snow,sides=4)
        if j==12:
            k.halo(at(x,-2.42,2.41),'bulb')
    # Ceramic storks nesting on the chimney above the chalet.
    box(-1.74,-.25,3.19,.61,.66,1.12,copper)
    lamps.tube(at(-1.74,-.25,4.31),.43,.62,.22,oak,copper_lip,9)
    for i in (-1,1):
        x=-1.74+i*.21
        globe(lamps,at(x,-.25,4.62),.19,snow,.83,1.27)
        globe(lamps,at(x,-.11,4.63),.151,dark,.91,1.3)
        beam(lamps,at(x,-.32,4.61),at(x,-.34,5.06),.095,ivory)
        globe(lamps,at(x,-.34,5.06),.11,snow,sides=6)
        beam(lamps,at(x,-.41,5.03),at(x+i*.24,-.72,4.97),.061,red)


def broglie(k, art):
    at,h=site(k,3594)
    def cane(segment):
        return snow if segment%4<2 else amber
    for side in (-1,1):
        # Striped uprights turn inwards, suspending a gold bauble in each crook.
        y=side*5.62
        art.box(at(0,y,.04),(1.01,1.01,.36),h,wine)
        for i in range(23):
            art.tube(at(0,y,.34+.29*i),.36,.36,.292,cane(i),cane(i+1),10)
        for j in range(20):
            arc=[at(0,side*(4.41+1.21*cos(i*pi/20)),7+1.21*sin(i*pi/20)) for i in (j,j+1)]
            beam(art,*arc,.67,cane(j))
        beam(art,at(0,side*3.2,7),at(0,side*3.2,6.48),.05,honey)
        pendant(art,at,0,side*3.2,5.91,.57,honey)
        for z in (2.1,6.19):
            k.halo(at(-.41,y,z),'bulb')
        k.halo(at(-.21,side*3.2,5.92),'bulb')
    lettering(art,at,'CHRISTKINDELSMARIK',0,8.54,.482,snow)
    for y in (-2.46,-2.63):
        globe(art,at(-.1,y,9.26),.048,snow,sides=5)
    stroke(art,[at(-.42,i*.52,8.28-.002*i*i) for i in range(-11,12)],.078,honey)
    for d in range(3610,3681,14):
        at,h=site(k,d)
        stroke(art,[at(0,y,5.43+y*y*.037) for y in range(-8,9)],.046,honey)
        for i in range(-2,3):
            y=i*2.65
            globe(art,at(0,y,5.13+y*y*.037),.216,red,1,1.6)
            globe(art,at(-.21,y,5.13+y*y*.037),.097,ivory,sides=5)
            if i%2:
                k.halo(at(-.24,y,5.13+y*y*.037),'neon-amber')

def angels(k, art):
    """Five alternating trumpeters, with the high point of each swag on axis."""
    sky, ice = lin(0x2B69FC), lin(0x90D8FF)
    rng=Random(5320)
    for j,d in enumerate((5332,5348,5366,5385,5405)):
        at,h=site(k,d)
        direction = -1 if j%2==0 else 1
        beam(art,at(0,-8.15,8.71),at(0,8.15,8.71),.032,dark)
        for side in (-1,1):
            sway=[at(.45,side*i*.32,4.55+4.11*((i-17)/17)**2) for i in range(26)]
            stroke(art,sway,.022,dark)
            for x,y,z in sway:
                panel(art,[(x,y-.071,z),(x,y,z+.071),(x,y+.071,z),(x,y,z-.071)],honey)
        def pt(y,z,x=0):
            return at(x,y*direction,z)
        def bright(points,w,tint):
            stroke(art,[pt(y,z) for y,z in points],w,tint)
        # Cobalt robe over a flared gold hem. Boundary points go round the
        # rounded wing and trace the curve down to the hem.
        wing=[(2.97,7.64),(3.27,8.27),(3.51,8.49),(3.88,8.48),
              (4.12,8.18),(4.13,7.63),(3.98,6.74),(3.52,7.04)]
        robe=[(2.74,7.82),(3.12,7.66),(3.53,6.98),(4.8,6.13),
              (5.15,5.92),(4.97,5.53),(4.33,5.12),(3.84,5.07),(3.17,6.58)]
        hem=[(3.01,7.02),(4.19,5.96),(5.13,5.74),(4.92,5.37),(4.5,5.06),
             (4.06,4.84),(3.76,4.76)]
        for depth,outline,centre,tint in ((.18,hem,(4.05,5.61),amber),
                                        (0,robe,(3.79,6.23),sky),(-.11,wing,(3.59,7.79),sky)):
            for a,b in zip(outline,outline[1:]+outline[:1]):
                panel(art,[pt(*a,depth),pt(*b,depth),pt(*centre,depth)],tint)
                # Pin bulbs sparkle against the darker wirework behind them.
                for _ in range(12):
                    u,v=rng.random(),rng.random()
                    y,z=(centre[i]+u*((1-v)*a[i]+v*b[i]-centre[i]) for i in (0,1))
                    panel(art,[pt(y+dy,z+dz,depth-.023) for dy,dz in
                               ((-.043,0),(0,.047),(.043,0),(0,-.047))],ivory if depth>0 else ice)
            stroke(art,[pt(*p,depth-.04) for p in outline],.061,honey if depth>0 else ice)
        globe(art,pt(2.76,8.07),.324,ice)
        bright([(2.3,8.63),(3.12,8.39)],.064,snow)
        bright([(2.9,7.56),(2.28,7.16),(2.01,7.38),(1.94,7.84)],.334,sky)
        bright([(2.84,7.28),(2.26,6.99),(1.88,7.33),(1.80,7.79)],.071,ice)
        globe(art,pt(1.94,7.94),.16,ice,sides=6)
        bright([(2.48,7.98),(1.2,7.91)],.133,honey)
        panel(art,[pt(1.53,7.91),pt(.63,8.27),pt(.63,7.55)],amber)
        bright([(1.45,7.92),(.64,8.26),(.64,7.57),(1.45,7.92)],.076,ivory)
        for i in (-1,0,1):
            bright([(.56,7.91+.13*i),(.18,7.91+.29*i)],.052,ice)
        k.halo(pt(3.47,7.38,-.25),'neon-cyan')
        k.halo(pt(.73,7.95,-.12),'bulb')


def oriels(k, art):
    """Old timber bays project a metre and a half above the shop doors."""
    oak, glass, plaster = map(lin, (0x47212D,0xFFAF47,0xF3B784))
    for d,side in ((5330,1),(5334,-1),(5354,1),(5369,-1)):
        at,h=site(k,d,side*7.05)
        def p(x,y,z):
            return at(x,-side*y,z)
        art.box(p(0,0,2.56),(5.52,2.1,6.88),h,plaster)
        art.roof(p(0,0,9.43),5.81,2.29,1.42,h,dark)
        for z in (2.6,5.86,9.13):
            art.box(p(0,0,z),(5.8,2.47,.255),h,oak)
        for x in (-2.68,-.91,.91,2.68):
            art.box(p(x,1.12,2.6),(.17,.18,6.75),h,oak)
            beam(art,p(x,.97,2.62),p(x,-.98,1.89),.19,oak)
        for z in (2.88,6.15):
            for x in (-1.79,0,1.79):
                for step in (-1,1):
                    beam(art,p(x-.78*step,1.12,z),p(x+.78*step,1.12,z+.86),.141,oak)
                art.box(p(x,1.16,z+.85),(1.53,.15,1.97),h,oak)
                for col in (-1,1):
                    for row in (0,1):
                        art.box(p(x+.33*col,1.26,z+1.04+.827*row),(.573,.11,.74),h,glass)
                k.halo(p(x,1.34,z+1.71),'glow-door')
            for end in (-1,1):
                art.box(p(end*2.8,0,z+.83),(.21,1.68,2),h,oak)
                art.box(p(end*2.93,0,z+1),(.09,1.42,1.64),h,ivory)
                art.box(p(end*2.99,0,z+.91),(.068,.09,1.89),h,oak)
            art.box(p(0,1.39,z),(6.12,1.54,.21),h,oak)
            for i in range(-15,16):
                point=p(i*.198,2.23,z+.073*sin(.5*i))
                globe(art,point,.18,red if not i%3 else green,sides=5)
            for x in (-2.81,-.81,.68,2.7):
                art.box(p(x,1.71,z+.2),(.79,.77,.77),h,honey)
                art.box(p(x,1.71,z+.2),(.27,.82,.84),h,red)
                art.box(p(x,1.71,z+.45),(.845,.85,.22),h,red)
                for u in (-.12,.12):
                    globe(art,p(x+u,1.77,z+1.07),.151,red,sides=5)
            for x in (-1.72,1.71):
                bear(art,lambda u,v,w: p(x+.78*v+.60*u,1.83+.60*v-.78*u,z+.19+w),
                     .76, -1 if x<0 else 1, lin(0xD6945A),ivory)


def aubette(k, art):
    # Pink sandstone arcade with two storeys of lights under round dormers.
    at,h=site(k,7264,-26)
    pink, stone, buff, roof=map(lin,(0x9F5A4F,0xBD775B,0xFCBF83,0x30283B))
    art.box(at(0,0,-.22),(125,9,13),h,pink)
    art.roof(at(0,0,12.78),125,9,5.3,h,roof)
    for z in (.23,5.63,9.69,12.67):
        art.box(at(0,4.56,z),(125,.64,.27),h,buff)
    for j in range(-12,13):
        x=j*5
        art.box(at(x,4.55,0),(3.94,.3,3.35),h,dark)
        crown=[at(x+2*cos(pi*i/12),4.71,3.35+1.83*sin(pi*i/12)) for i in range(13)]
        panel(art,crown,dark)
        stroke(art,[at(x+2,4.74,.13)]+crown+[at(x-2,4.74,.13)],.21,buff)
        art.box(at(x+2.5,4.59,0),(.44,.53,12.63),h,stone)
        for a in (-1.04,1.04):
            art.box(at(x+a,4.75,.3),(1.67,.1,2.84),h,honey if j%3 else amber)
        for z,n in ((6.14,3),(10.24,2)):
            art.box(at(x,4.69,z),(2.45,.28,n+.07),h,dark)
            for row in range(n):
                for dx in (-.54,.54):
                    art.box(at(x+dx,4.862,z+row+.13),(.96,.08,.77),h,
                            (ivory if n==3 else honey) if (x+n)%3==0 else lin(0x574359))
            art.box(at(x,4.68,z-.14),(2.83,.91,.2),h,buff)
        art.box(at(x,3.68,12.72),(1.45,.86,1.37),h,pink)
        globe(art,at(x,3.77,14.2),.86,stone)
        globe(art,at(x,4.49,14.2),.54,ivory,height=1.12)
        for z in (1.06,2.35):
            art.box(at(x,4.87,z),(3.97,.12,.13),h,dark)
        if not j%3:
            k.halo(at(x,5,3.85),'glow-door')
    panel(art,[at(x,4.92,z) for x,z in ((-8,13.1),(8,13.1),(0,16.1))],pink)
    stroke(art,[at(x,5,z) for x,z in ((-8,13.1),(0,16.1),(8,13.1))],.32,buff)
    globe(art,at(0,4.98,14.32),.86,honey)


def sapin(k,art):
    at,h=site(k,7276,-10.3)
    star(art,at,-.4,0,26.65,1.94,honey,8,rim=True)
    k.halo(at(-.86,0,26.64),'bulb')
    # Swags hang low between ornaments. Vary the pitch as the boughs taper.
    for j in range(8):
        z=4.85+2.73*j
        count=16-j
        def point(n):
            a=tau*(n+.42*j)/count
            height=z-.82*sin(pi*n)**2
            radius=8.17*(1-height/27)
            return at(radius*cos(a),radius*sin(a),height)
        stroke(art,[point(i/6) for i in range(count*6+1)],.104,honey)
        for i in range(count):
            scale=.67-.031*j
            pivot=point(i)
            if (i+j)%4:
                globe(art,pivot,scale,red if i%3 else amber)
                globe(art,(pivot[0]-.8*scale,pivot[1],pivot[2]+.57*scale),scale*.2,ivory,sides=5)
            else:
                # Painted wooden hearts, with two lobes above a tapered point.
                x,y,u=pivot
                for side in (-1,1):
                    globe(art,(x,y+side*scale*.54,u),.62*scale,red)
                art.tube((x,y,u-1.6*scale),.035,scale*.99,scale*1.56,wine,red,7,cap=red)
            if not (j+i)%7:
                k.halo(point(i+.5),'bulb')
    # Lantern village. The inner row sits on a higher white bank.
    for row in (1,0):
        radius=5.6 if row else 7.55
        count=14 if row else 19
        level=.7+1.24*row
        art.tube(at(0,0,.02),radius+1.52,radius+.94,level,lin(0x8F839D),snow,36,cap=ivory)
        for i in range(count):
            a=tau*(i+row*.5)/count
            x,y=cos(a)*radius,sin(a)*radius
            def p(u,v,z):
                return at(x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),level+z)
            ht=1.62 if i%3 else 2.05
            art.box(p(0,0,.02),(1.39,1.92,ht),h+a,snow)
            art.roof(p(0,0,ht),1.1,1.53,.86,h+a,honey)
            for v in (-.62,0,.62):
                for z in (.22,.92):
                    art.box(p(.714,v,z),(.065,.33,.54),h+a,amber)
            if i in (6,11) and not row:
                art.box(p(.36,.32,ht),(1.02,1.12,2),h+a,ivory)
                art.box(p(.89,.32,ht+.48),(.12,.42,.96),h+a,amber)
                art.tube(p(.36,.32,ht+2),.96,.03,2.4,snow,honey,4)
                k.halo(p(.36,.32,ht+4.4),'bulb')


def tower(k,lamps,towers,d,v):
    at,h=site(k,d,v)
    roof,edge,ochre,purple=map(lin,(0x201D35,0x493244,0xB86832,0xB58CFF))
    # A long stone island extends forward of the square brick shaft.
    lamps.box(at(-2,0,-2.9),(22,9.35,3.77),h,ochre)
    lamps.box(at(-2,0,.73),(22.38,9.62,.29),h,honey)
    lamps.box(at(0,0,1),(8.7,8.7,17.45),h,ochre)
    lamps.box(at(0,0,18.34),(9.17,9.17,.51),h,edge)
    lamps.box(at(0,0,18.78),(9.67,9.67,.18),h,honey)
    for side in range(4):
        a=side*pi/2
        def p(x,y,z):
            return at(x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),z)
        picture(towers,[p(-4.37,y,z) for y,z in ((-4.35,1),(4.35,1),(4.35,18.32),(-4.35,18.32))],
                ((.001,0),(.499,0),(.499,1),(.001,1)))
        # Warm light fades up the stone, then four lavender slits under the eaves.
        for x,half,bottom,top in ((-13.04,4.66,-2.73,.72),(-4.39,4.34,1.03,3.89)):
            if side and x < -10:
                continue
            pts=[p(x,y,z) for y,z in ((-half,bottom),(-half,top),(half,top),(half,bottom))]
            lamps.face(pts,(honey,ochre,ochre,honey))
        for z,width in ((1.16,.38),(3.73,.18)):
            lamps.box(p(-4.42,0,z),(.31,8.9,width),h+a,edge)
        for y in (-3,-1,1,3):
            lamps.box(p(-4.4,y,14.77),(.14,.94,2.24),h+a,roof)
            lamps.box(p(-4.5,y,14.98),(.12,.48,1.82),h+a,purple)
            lamps.box(p(-4.54,y,14.69),(.43,1,.21),h+a,edge)
        panel(lamps,[p(-4.99,-4.99,18.95),p(-4.99,4.99,18.95),
                     p(-1.2,1.2,24.93),p(-1.2,-1.2,24.93)],roof if side%2 else lin(0x362B43))
        lamps.box(p(-3.54,1.35,20.18),(1.66,1.43,1.69),h+a,edge)
        lamps.box(p(-4.41,1.35,20.33),(.15,.78,1.18),h+a,honey)
        lamps.roof(p(-3.54,1.35,21.87),1.66,1.4,.86,h+a,roof)
    lamps.box(at(0,0,24.92),(2.51,2.51,.28),h,edge)
    for y in (-3,0,3):
        k.halo(at(-13.29,y,-1.25),'glow-door')
    k.halo(at(-4.9,0,15.7),'neon-violet')


def bridge(k,lamps):
    at,h=site(k,9935)
    sandstone,cope,violet,grape=map(lin,(0x9F6450,0xD98451,0xC18BFF,0x7130E0))
    lamps.box(at(0,36,1.64),(7.45,62,.36),h,sandstone)
    for end in (-1,1):
        lamps.box(at(3.67*end,36,1.91),(.38,62,.71),h,cope)
        lamps.box(at(3.67*end,36,2.59),(.48,62,.16),h,honey)
    lamps.box(at(0,34,-2.83),(8.12,2.51,4.69),h,sandstone)
    # One arch at each end and two between the towers. Model both reveals
    # so the violet light remains under the spans as the rider passes.
    for left,right in ((5,10.9),(19.2,32.89),(35.11,48.8),(57,67)):
        cy=(left+right)/2
        radius=(right-left)/2
        def arch(x,i,r=0):
            angle=i*pi/18
            return at(x,cy+(radius+r)*cos(angle),-2.31+(3.44+r)*sin(angle))
        for i in range(18):
            panel(lamps,[arch(-3.77,i),arch(-3.77,i+1),arch(3.77,i+1),arch(3.77,i)],grape)
            for x in (-3.77,3.77):
                def edge(n):return at(x,cy+radius*cos(n*pi/18),1.9)
                panel(lamps,[edge(i),edge(i+1),arch(x,i+1),arch(x,i)],sandstone)
                u=x*1.013
                panel(lamps,[arch(u,i),arch(u,i+1),arch(u,i+1,.37),arch(u,i,.37)],
                      violet if i%3 else lin(0x9567EF))
                beam(lamps,arch(u,i,.41),arch(u,i+1,.41),.105,honey)
        for y in (-.5,0,.5):
            k.halo(at(-3.97,cy+radius*y,.3),'neon-violet')


def canal(k,lamps,towers,water,fronts,wall):
    iron,slate,brown,stone=map(lin,(0x211F33,0x252134,0x743E37,0x8D6A61))
    for d in range(9506,10146,8):
        # Keep the ripple phase continuous across the bends. glTF flips V.
        section=((d,5),(d+8,5),(d+8,67),(d,67))
        picture(water,[k.road.pos(s,v,-2.24) for s,v in section],
                [(s-9935,1-v) for s,v in section])
        at,h=site(k,d+4)
        lamps.box(at(0,5.61,-3),(8.23,1.22,3.19),h,stone)
        lamps.box(at(0,5.61,.18),(8.36,1.32,.17),h,lin(0xBB977D))
        for z in (.76,1.18):
            beam(lamps,at(-4.1,5.6,z),at(4.1,5.6,z),.081,iron)
        for u in (-4,0):
            lamps.box(at(u,5.6,.34),(.13,.13,.94),h,iron)
        if d%24==2:
            # Curved iron crooks carry the illuminated stars of Quai des Bateliers.
            lamps.tube(at(0,5.62,.28),.102,.066,4.39,iron,iron,8)
            stroke(lamps,[at(0,5.03+.59*cos(i*pi/12),4.66+.59*sin(i*pi/12))
                          for i in range(13)],.104,iron)
            beam(lamps,at(0,4.44,4.66),at(0,4.44,4.17),.035,iron)
            star(lamps,at,0,4.44,3.91,.72,honey,8,rim=True)
            k.halo(at(-.18,4.44,3.91),'bulb')
    for j,d in enumerate(range(9512,10150,11)):
        at,h=site(k,d,71.7)
        height=8+j*3%5
        lamps.box(at(0,0,-3),(13,13,3.4),h,stone)
        lamps.box(at(0,0,.4),(10.81,8,height),h,brown)
        wall(fronts,at,-4.05,10.81,.4,.41+height,j%4,4)
        if j%3:
            lamps.roof(at(0,0,height+.4),8,10.81,4,h+pi/2,slate)
            panel(lamps,[at(-5.64,-4.39,height+.4),at(5.64,-4.39,height+.4),at(0,-4.39,height+4.4)],ivory)
            for u in (-1,1):
                for x,z in ((0,4),(2.8,2),(5.4,.2)):
                    beam(lamps,at(x*u,-4.47,height+z+.45),at(0,-4.47,height+.4),.28,brown)
        else:
            lamps.roof(at(0,0,height+.4),10.81,8,4,h,slate)
            lamps.tube(at(0,-6,.4),.12,.087,3.71,iron,iron,6)
            k.halo(at(0,-6,4.13),'bulb')
            globe(lamps,at(0,-6,4.13),.32,ivory)
    for d,v in ((9935,15),(9935,53),(10054,40)):
        tower(k,lamps,towers,d,v)
    bridge(k,lamps)


def chandelier(k,art,at):
    """Tiered crystal drops alternate with the flatter strings of stars."""
    stroke(art,[at(0,-8,8.24),at(0,0,7.46),at(0,8,8.24)],.054,amber)
    for radius,z in ((.67,7.32),(1.52,6.54),(.89,5.72)):
        def drop(i):
            return at(radius*cos(i*pi/6),radius*sin(i*pi/6),z)
        stroke(art,[drop(i) for i in range(13)],.085,honey)
        for i in range(12):
            x,y,height=drop(i)
            art.tube((x,y,height-.49),.019,.104,.47,
                     honey if i%2 else blue,snow,4)
    for i in range(4):
        c,s=cos(i*pi/2),sin(i*pi/2)
        stroke(art,[at(0,0,7.46),at(1.52*c,1.52*s,6.54),
                    at(.89*c,.89*s,5.72),at(0,0,5.06)],.059,honey)
    star(art,at,0,0,5.12,.49,snow,8)
    k.halo(at(0,0,5.29),'bulb')


def rime(art,at):
    stroke(art,[at(0,y,6.48+.024*y*y) for y in range(-8,9)],.056,honey)
    for i in range(-3,4):
        y=2.2*i
        z=6.48+.024*y*y
        drop=.73 if i%2 else 1.45
        beam(art,at(0,y,z),at(0,y,z-drop),.035,snow)
        star(art,at,0,y,z-drop,.67 if i%2 else .44,blue if i%2 else ivory,6)


def displays(k):
    # Painted colours share the existing unlit, distance-chunked Glow material.
    k.B['market-lights'] = type(k.B['terrain'])('Christmas','glint')
    lamps=Painted(k,'market-lights')
    porte(k,lamps)
    curtains(k,lamps)
    carousel(k,lamps)
    west_front(k,lamps)
    chalet(k,lamps)
    broglie(k,lamps)
    angels(k,lamps)
    oriels(k,lamps)
    aubette(k,lamps)
    sapin(k,lamps)
    return lamps
