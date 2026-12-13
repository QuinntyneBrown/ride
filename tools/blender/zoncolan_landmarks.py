"""Roadside masonry and structures for the Ovaro ascent of Monte Zoncolan."""
import math
import random
from arenberg import beam
from iten_landmarks import site
from worldkit import lin

STONE, CAP, SHALE, SOOT, ROCK, MOSS, GRASS = map(lin, (
    0xA29984, 0xDED5BC, 0x716D62, 0x36383A, 0x868376, 0x516137, 0x839458))
WOOD, BARK, IRON, PAINT, PINK, RED = map(lin, (
    0x966443, 0x4B3226, 0x47474C, 0xFFF9E5, 0xFA4A92, 0xB52B3A))


def sheet(art, points, colours, flip=False):
    # Face each strip towards the rider. The assembly welds coincident faces.
    if flip:
        points, colours = points[::-1], colours[::-1]
    art.face(points, colours)


def gallery(k, art, mural, panel, index, start, length):
    """Wrap the road in a barrel, rock and grass, closing both ends against the portal."""
    rng = random.Random(start)
    pos = k.road.pos
    radius, spring, count = 2.92, 2.18, 16
    angles = [i * math.pi / count for i in range(count + 1)]

    def arch(d, a, r):
        return pos(d, r * math.cos(a), spring + r * math.sin(a))

    def cut(d):
        # The valley wall falls quickly, the bank continues up into the slope.
        ridge = 8.8 + rng.uniform(-.4, .9)
        section = [(-14, -.6), (-9, 2.6), (-6, 6.8), (-3, ridge - 1),
                   (0, ridge), (5, ridge + 1.5), (10, ridge + 2.2), (18, 6), (27, -.8)]
        return [pos(d, y, z) for y, z in section]

    last = cut(start)
    for off in range(0, length, 4):
        d, e = start + off, start + min(off+4, length)
        for a, b in zip(angles, angles[1:]):
            grey = SOOT if rng.random() < .7 else lin(0x424445)
            sheet(art, [arch(t, v, radius) for t, v in ((d,a),(e,a),(e,b),(d,b))], [grey]*4)
        for side in (-1,1):
            wall = [pos(t, radius * side, z) for t,z in ((d,-.3),(e,-.3),(e,spring),(d,spring))]
            sheet(art, wall, [SHALE,SHALE,SOOT,SOOT], side < 0)
            if off % 12 == 0 and off+4 <= length:
                panel(mural, [pos(t, side*(radius-.1), z) for t,z in
                              (((d,.42),(e,.42),(e,2.05),(d,2.05)) if side>0 else ((e,.42),(d,.42),(d,2.05),(e,2.05)))],
                      (index/3,0,(index+1)/3,1))
        if off % 8 == 0:
            at, h = site(k, d+1)
            art.box(at(0,0,4.88), (.40,1.25,.14), h, IRON)
            # Lit face points at the cyclist instead of the roof.
            sheet(art, [at(u,v,4.87) for u,v in ((-.15,-.53),(.15,-.53),(.15,.53),(-.15,.53))],
                  [lin(0xFFE5A4)]*4, True)
        end = cut(e)
        for n,(a,b,c,f) in enumerate(zip(last,last[1:],end[1:],end)):
            base = MOSS if 1 < n < 7 else SHALE
            top = rng.choice((MOSS, GRASS, lin(0x758546))) if 1 < n < 7 else ROCK
            sheet(art, [a,b,c,f], [base,top,top,base], True)
        if not off:
            face_start = last
        last = end

    for d, outward, outline in ((start, -1, face_start), (start+length, 1, last)):
        # Close each vertical strip up to the irregular ridge. Across the arch
        # use the same spring and angle samples as the bore to avoid daylight.
        at,h = site(k,d)
        for a,b in zip(angles,angles[1:]):
            pts = [arch(d,t,radius) for t in (a,b)]
            for t in (b,a):
                v = radius * math.cos(t)
                lo,hi = outline[3:5] if v<0 else outline[4:6]
                f = (v+3)/3 if v<0 else v/5
                pts.append(tuple(x+(y-x)*f for x,y in zip(lo,hi)))
            sheet(art, pts, [SHALE, SHALE, MOSS, MOSS], outward>0)
            tint = rng.choice((CAP, STONE, lin(0xCBC2A8)))
            # Recess each separate wedge slightly at both edges.
            face = [arch(d+.42*outward,t,r) for r,t in
                    ((radius-.04,a+.009),(radius+.72,a+.009),(radius+.72,b-.009),(radius-.04,b-.009))]
            sheet(art,face,[STONE,tint,tint,STONE], outward<0)
            for j in (0,1,3):
                x,y = face[j],face[(j+1)%4]
                inner = [tuple(p[i]-(.42*outward*math.cos(h),.42*outward*math.sin(h),0)[i]
                               for i in range(3)) for p in (y,x)]
                sheet(art,[x,y,*inner],[SHALE]*4, outward>0)
        for side,bank,limit in ((-1,outline[3::-1],3),(1,outline[5:],5)):
            left=at(0,radius*side,-.4)
            top=bank[0]
            top=tuple(x+(y-x)*radius/limit for x,y in zip(outline[4],top))
            for p,v in zip(bank, ((3,6,9,14) if side<0 else (5,10,18,27))):
                bottom=at(0,v*side,-.4)
                sheet(art,[left,bottom,p,top],[SHALE,STONE,MOSS,ROCK], side!=outward)
                left,top=bottom,p
            for n in range(6):
                art.box(at(.18*outward,3.29*side,-.26+n*.41),(.78,.78,.40),h,
                        STONE if n%2 else CAP)
            # Step the retaining wall into the grass beside the cut.
            for n in range(6):
                for row in range(7-n):
                    art.box(at(outward*(.76+.17*n),side*(4.18+.95*n),-.31+row*.48),
                            (1.06,.96,.47),h,rng.choice((STONE,SHALE,ROCK)))
