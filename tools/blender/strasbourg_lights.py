"""Lanterns, painted wood and stone on the Strasbourg course.

Each display contributes vertex colours to the ride's existing Glow batches.
X follows the road, Y points left, heights are relative to the nearest sett.
"""
from math import cos, sin, pi, tau
from random import Random

from arenberg import beam
from iten_landmarks import site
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


def displays(k):
    # Painted colours share the existing unlit, distance-chunked Glow material.
    k.B['market-lights'] = type(k.B['terrain'])('Christmas','glint')
    lamps=Painted(k,'market-lights')
    porte(k,lamps)
    curtains(k,lamps)
    carousel(k,lamps)
    west_front(k,lamps)
