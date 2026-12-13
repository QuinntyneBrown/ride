"""Timber market, strings of bulbs, snowy spruce and the double span at the hotel."""
import math
from arenberg import beam
from iten_landmarks import site
from worldkit import Painted, lin


def market(k):
    solids, lights = Painted(k), Painted(k, "glow-window")
    snow, fir, trim, iron, granite, maple = map(lin, (0xE8F1FF, 0x143139, 0x582D27, 0x263046, 0x766E76, 0xD92B38))
    lantern, panes = lin(0xFFE1AD), lin(0xFF9957)
    walls = [lin(colour) for colour in (0x8C4430, 0x52403B, 0x326168, 0x763536)]

    def cabin(d, v, side, i):
        at, h = site(k, d, v)
        wall = walls[i % len(walls)]
        def block(u, across, z, width, depth, height, colour, lit=False):
            (lights if lit else solids).box(at(u, side * across, z), (width, depth, height), h, colour)
        block(0, 0, .04, 5.95, 4, 3.25, wall)
        block(0, 0, .04, 6.17, 4.4, .28, trim)
        # The far gable is visible on the return lane too.
        for end in (-1, 1):
            block(3*end, 0, 1.03, .05, 1.85, 1.48, panes, True)
            for y in (-.92, -.46, 0, .46, .92):
                block(3.04*end, y, 1.01, .13, .058, 1.54, trim)
            for z in (.99, 1.77, 2.54):
                block(3.04*end, 0, z, .18, 2.1, .09, trim)
            block(3.1*end, 0, 2.59, .25, 2.23, .09, snow)
            block(3.1*end, 0, 1.03, .28, 2.23, .075, snow)
        for i in range(15):
            radius = .35 + .18*math.cos(i*13.1+v)
            solids.tube(at(.43*i-3, -2.19*side,.04),radius*1.55,radius*.69,radius*.71,
                        lin(0x9DA9C8), snow, 7, cap=snow)
        for row in range(18):
            block(0, -2, .08 + row*.18, 5.94, .12, .158, wall)
        for x in (-1.36, 1.36):
            block(x, -2.08, 1.02, 2.27, .08, 1.51, panes, True)
            for j in range(-2, 3):
                block(x+.56*j, -2.15, .95, .062, .12, 1.66, trim)
            for z in (.99, 1.76, 2.52):
                block(x, -2.14, z, 2.38, .14, .065, trim)
            block(x, -2.2, .91, 2.58, .54, .12, trim)
            block(x, -2.4, 1.02, 2.63, .18, .07, snow)
            block(2.1*x, -2, .06, .23, .55, 3.32, trim)
        solids.roof(at(0, 0, 3.28), 4.8, 6.34, 1.9, h+math.pi/2, wall)
        block(1.69, .94, 3.29, .57, .62, 2.53, trim)
        block(1.69, .94, 5.81, .66, .71, .16, snow)
        for sign in (-1, 1):
            a, b = at(0,-2.8*side,5.18), at(sign*3.55,-2.8*side,3.22)
            beam(solids, a, b, .27, trim)
            beam(solids, at(0,-2.82*side,5.29), at(sign*3.55,-2.82*side,3.33), .14, snow)
            for j in range(1, 14):
                block(sign*j*.258, -2.94, 5.04-j*.142, .092,.094,.096,lantern,True)
        solids.roof(at(0, 0, 3.38), 5.14, 6.46, 1.99, h+math.pi/2, snow)

    def lamp(d, v):
        at,h = site(k, d, v)
        for z, a, b, height, colour in ((.041,.18,.12,.54,iron),(.58,.074,.05,2.91,iron),
                                        (3.45,.16,.24,.46,lantern),(3.91,.29,.09,.17,iron),
                                        (4,.26,.056,.16,snow)):
            paint = lights if colour == lantern else solids
            paint.tube(at(0,0,z),a,b,height,colour,colour,7,cap=colour)

    def string(d, v, run):
        at,_ = site(k,d,v)
        prev = at(0,0,3.4)
        for j in range(1,21):
            z = 3.4-.78*math.sin(j*math.pi/20)
            end = at(j*run/20,0,z)
            beam(solids,prev,end,.026,iron)
            lights.box(at(j*run/20,0,z-.12),(.085,.084,.108),0,lantern)
            prev = end

    def spruce(d, v, ht):
        at,_ = site(k,d,v)
        solids.tube(at(0,0,.05),.24,.14,ht*.55,trim,trim,6)
        # Uneven whorls leave dark needles under the loaded branches.
        winding = d * .77
        for j in range(6):
            radius = ht * (.21-.026*j)
            base = ht * (.1+.137*j)
            tip = at(0,0,base+.28*ht)
            points = []
            for n in range(12):
                a = winding + j + n*math.pi/6
                r = radius * (.71 if n%2 else 1+.13*math.cos(7*a))
                z = base + ht * (.038*(n%2)+.021*math.sin(3*a))
                points.append((at(r*math.cos(a),r*math.sin(a),z),
                               at(.88*r*math.cos(a),.88*r*math.sin(a),z+.067*ht)))
            for n, (bottom, shoulder) in enumerate(points):
                b, s = points[n-1]
                solids.face((b,bottom,shoulder,s), (fir,fir,lin(0x365365),fir))
                solids.face((s,shoulder,tip),(lin(0x778EB0),snow,snow))

    def flag(d, v, side):
        at,h = site(k,d,v)
        solids.tube(at(0,0,0),.045,.023,5.2,iron,iron,6)
        for centre, width, colour in ((.21,.42,maple),(.84,.84,snow),(1.47,.42,maple)):
            solids.box(at(0,-side*centre,4.17),(.046,width,.93),h,colour)
        # Mirror one half of the maple leaf. Each side of the cloth has its own face.
        edge = [(0,.38),(.08,.21),(.15,.26),(.12,.04),(.23,.15),(.26,.09),
                (.36,.12),(.32,.01),(.37,-.01),(.19,-.16),(.22,-.22),
                (.018,-.19),(.02,-.36),(0,-.36)]
        outline = edge + [(-y,z) for y,z in edge[-2:0:-1]]
        for sign in (-1,1):
            pts = [at(.035*sign,y-side*.84,4.63+z) for y,z in outline]
            solids.face(pts[::-sign], [maple]*len(pts))

    for centre, start, direction in ((0,0,1),(20,4162,-1)):
        for side in (-1,1):
            cabin(start+direction*2, centre+side*10.5, side, 2)
            for i,d in enumerate((10,18,26,36,44,52,82,90)):
                station=start+d*direction
                cabin(station,centre+side*10.5,side,i)
                spruce(station+direction*4,centre+side*11,8.4+i%3)
                if side != direction:
                    for j in (-2,2):
                        spruce(station+j, centre+side*15, 9+(d+j)%6)
            v = centre+side*6.9
            first = 5 if side==direction else 15
            for j in range(6):
                d=start+direction*(first+j*8)
                lamp(d,v)
                if j<5:string(d,v,8*direction)
                if side==direction and j%3==0:
                    flag(d+1.2*direction,v,side)
    for d in range(120,7670,245):
        for v in (-17,35):
            for j in range(3):spruce(d+5*j,v,6.5+(d+j)%6)

    # Two clear arches, one for each direction.
    at,h=site(k,65,0)
    for v in (-20,-10,10,30,40):
        solids.box(at(0,v,.04),(7,3,7.19),h,granite)
    for v in (0,20):
        def underside(t):return 2.5 + 3.1*math.sqrt(max(0, 1-(t/10)**2))
        for j in range(-10,10):
            for u in (-3,3):
                p=[at(u,v+x,z) for x,z in ((j,underside(j)),(j+1,underside(j+1)),(j+1,7),(j,7))]
                solids.face(p if u>0 else p[::-1],(granite,)*4)
                beam(solids,at(u,v+j,underside(j)),at(u,v+j+1,underside(j+1)),.26,snow)
            solids.face([at(x,v+y,underside(y)) for x,y in ((-3,j),(-3,j+1),(3,j+1),(3,j))],(iron,)*4)
    solids.box(at(0,10,6.98),(6.45,62,.35),h,granite)
    solids.box(at(0,10,7.32),(6.69,62,.19),h,snow)
    for u in (-3,3):
        solids.box(at(u,10,8.65),(.12,62,.17),h,iron)
        for j in range(-21,42):
            solids.box(at(u,j,7.5),(.12,.12,1.2),h,iron)
