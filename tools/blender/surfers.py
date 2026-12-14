"""The Esplanade, Cavill Avenue and the Gold Coast beachfront."""
import math
from arenberg import beam
from iten_landmarks import site,pictured,picture
from worldkit import Painted,lin

PROFILE=[[0, 5], [800.0, 2.0628], [1200.0, 1.6342], [1600.0, 0.5816], [2000.0, 0.569], [2400.0, -0.4836], [3200.0, -0.0928], [3450.0, 0.6793], [4250.0, 1.0701], [4500.0, 1.8422], [5300.0, 2.233], [5550.0, 3.0051], [6350.0, 3.3959], [6600.0, 4.168], [7400.0, 2.0628], [8200.0, 2.4536], [8450.0, 3.2257], [9250.0, 3.6165], [9500.0, 4.3886], [10300.0, 4.7794], [10550.0, 5.5515], [11350.0, 5.9423], [11600.0, 6.7144], [12400.0, 7.1052], [13200.0, 5.0]]

def elevation(d):
    for (a,z),(b,y) in zip(PROFILE,PROFILE[1:]):
        if d<=b:return z+(y-z)*max(0,(d-a)/(b-a))
    return PROFILE[-1][1]

def heading(d):
    inland=.59*max(0,1-abs(d-11980)/380)
    return .065*math.sin(d/613)+.041*math.sin(d/193)+inland

def route(course,theme,bc):
    stages=bc.stages(course['plan']);length=stages[-1]['to'];rows=[];x=y=0
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;h=heading(d)
        rows.append(dict(d=d,x=x,y=y,z=elevation(d),h=h,k=heading(d+.5)-heading(d-.5),g=100*(elevation(d+.5)-elevation(d-.5))))
        x+=bc.STEP*math.cos(heading(d+.5*bc.STEP));y+=bc.STEP*math.sin(heading(d+.5*bc.STEP))
    return rows,stages,length,sum((s['to']-s['from'])*s['level'] for s in stages)/length,1

def road(r,st,length,col,bc):
    asphalt=bc.Builder('EsplanadeRoad','terrain');asphalt.colours=[];asphalt.uvs=[]
    for i,p in enumerate(r.s[:-1]):
        picture(asphalt,[r.at(j,v,.042) for j,v in ((i,-4.2),(i+1,-4.2),(i+1,4.2),(i,4.2))],((0,0),(1,0),(1,1),(0,1)))
    asphalt.build(col)

def land(r,col,theme,bc):
    shore=bc.Builder('GoldWash','terrain');shore.colours=[];shore.uvs=[];sand=bc.Builder('GoldSand','terrain');sand.colours=[];sand.uvs=[];sea=bc.Builder('PacificSwell','terrain');sea.colours=[];sea.uvs=[];last=None
    for i in range(0,len(r.s),3):
        p=r.s[i];row=[]
        for v in (260,33,8,0,-9,-16,-26,-31,-40,-48,-58,-112,-800):
            z=beach_level(v)
            x,y,h=r.at(i,v,z);row.append((x,y,h))
        if last:
            for j,(a,b,c,e) in enumerate(zip(last,last[1:],row[1:],row)):
                pts=(a,e,c,b)
                if j<7:picture(sand,pts,[(x/9,y/9) for x,y,h in pts])
                elif j<10:
                    near,far=((31,40),(40,48),(48,58))[j-7]
                    u0=r.s[max(0,i-3)]['d']/53;u1=p['d']/53
                    v0=(near-31)/27;v1=(far-31)/27
                    picture(shore,pts,((u0,v0),(u1,v0),(u1,v1),(u0,v1)))
                else:
                    near,far=((58,112),(112,800))[j-10]
                    picture(sea,pts,((r.s[max(0,i-3)]['d']/16,near/8),(p['d']/16,near/8),(p['d']/16,far/8),(r.s[max(0,i-3)]['d']/16,far/8)))
        last=row
    sand.build(col);shore.build(col);sea.build(col);return None,lambda x,y:elevation(r.s[r.tree.find((x,y,0))[1]]['d'])-.13

# Sunlit concrete, oxide-red awnings and blue-green curtain wall.
IVORY, ALLOY, SLATE, SHADE, SURF, CORAL, HONEY = map(
    lin, (0xFFF9E9, 0xBACBCD, 0x39464C, 0x103A52, 0x149FB3, 0xFF6039, 0xF7B74A))


def q1(k, art):
    """Curved white ribbons, inset SkyPoint gallery and hollow steel crown."""
    at, h = site(k, 2480, 49)
    # A separate stepped wing and the dark northern slot break up the oval.
    def rim(i, z, radius=1):
        a = i * math.tau / 24
        return at(16 * math.cos(a) * radius, 20 * math.sin(a) * radius, z)

    for i in range(24):
        pane = lin((0x34C3DE, 0x67E2E9, 0x58D6DB, 0x2892BB)[i // 4 % 4])
        if i in (11, 12, 17):
            pane = SHADE
        for lo, hi, tint in ((0, 95, pane), (95, 100, SHADE), (100, 103, pane)):
            art.face((rim(i, lo), rim(i+1, lo), rim(i+1, hi), rim(i, hi)),
                     (SHADE if lo == 0 else tint, tint, tint, tint))
        for z in range(3, 104, 3):
            if 95 < z < 99:
                continue
            enamel(k, (rim(i, z-.68, 1.008), rim(i+1, z-.68, 1.008),
                       rim(i+1, z, 1.008), rim(i, z, 1.008)), 3)
        beam(art, rim(i, 0), rim(i, 104), .82 if i % 3 == 0 else .23, IVORY)
        beam(art, rim(i, 103), rim(i+1, 103), .71, IVORY)

    art.box(at(2, -17, 0), (19, 10, 78), h, SURF)
    for z in range(3, 79, 3):
        art.box(at(2, -17, z), (19.3, 10.3, .59), h, IVORY)
    for i in range(25):
        tip = 114 + 10 * math.sin(i * math.tau / 24)
        beam(art, rim(i, 103), rim(i, tip), .62, IVORY)
        if i:
            beam(art, rim(i-1, last), rim(i, tip), .65, IVORY)
        last = tip
    art.tube(at(0, 20, 89), .87, .48, 43, ALLOY, IVORY, 10)
    art.tube(at(0, 20, 132), .65, .08, 13, HONEY, IVORY, 8)


def jewel(k, art):
    """The three dark crystal silhouettes stand beyond the shop verandas."""
    for d, v, height in ((255, 42, 61), (287, 57, 86), (317, 34, 70)):
        at, _ = site(k, d, v)
        ring = [(-11, -6), (-4, -12), (9, -10), (13, 1), (4, 13), (-12, 8)]
        for i, (x, y) in enumerate(ring):
            a, b = ring[(i+1) % len(ring)]
            foot = at(x, y)
            tip = at(.83*x, .83*y, height + y*.54)
            side = at(.83*a, .83*b, height + b*.54)
            art.face((foot, at(a, b), side), (SHADE, SHADE, SURF))
            art.face((foot, side, tip), (SHADE, lin(0x357795), lin(0x265274)))
            for end in (tip, side):
                beam(art, foot, end, .43, IVORY)


# UVs above the patrol placard select enamel paint chips in GoldCoast.
# The same double-sided material draws both sides of each thin panel.
def enamel(k, points, chip):
    picture(k.B['PatrolNotice'], points, ((chip, .5),)*4)


def arcade(k, art, d, front, i):
    """A deep, two-storey active frontage under the residential towers."""
    at, h = site(k, d, front)
    tint = (CORAL, SURF, HONEY, lin(0x68BD93))[i % 4]
    art.box(at(0, 4, -.15), (31.9, 8, 7.6), h, SHADE)
    def panel(x, y, z, width, height, colour):
        art.face([at(x + a, y, z + b) for a, b in
                  ((-width/2, 0), (width/2, 0), (width/2, height), (-width/2, height))],
                 (colour,)*4)

    for x in range(-16, 17, 4):
        panel(x, -.1, .07, .23, 7.4, ALLOY)
    for x in (-12, -4, 4, 12):
        panel(x, -.045, 4, 7.77, 2.76, lin(0x256378))
        art.box(at(x, -.97, 3.12), (7.87, 2.2, .26), h, tint)
        panel(x, -2.13, 3, 7.83, .24, tint)
        panel(x, -.18, .2, 1.18, 2.54, lin(0x234C5A))
        panel(x, -.26, 2.42, 2.25, .32, IVORY)
        panel(x, -.32, 2.43, 1.48, .21, tint)
        # A lit transom breaks up the recessed window bays.
        enamel(k, [at(x+a, -.37, b) for a, b in
                   ((-2.94, 2.77), (2.94, 2.77), (2.94, 2.87), (-2.94, 2.87))], 3)
    for z in (3.38, 7.39):
        art.box(at(0, -.39, z), (32, 2.93, .34), h, IVORY)
        art.face([at(x, y, z) for x, y in
                  ((-16, -1.85), (-16, .1), (16, .1), (16, -1.85))], (IVORY,)*4)
    for x in (-15.5, 0, 15.5):
        art.box(at(x, -1.68, .12), (.26, .29, 3.26), h, IVORY)
    for x in (-15.9, 15.9):
        for z in (1, 4):
            art.box(at(x, 4, z), (.27, 7.8, 2.1), h, lin(0x326C80))


def lamp(k, at, h, art, v, tint):
    """Bent necks carry double-sided striped festival banners."""
    art.tube(at(0, v, .07), .115, .078, 6.45, SLATE, ALLOY, 6)
    for a, b in (((0, 6.5), (-.22, 7.07)), ((-.22, 7.07), (-.9, 7.45)),
                 ((-.9, 7.45), (-2.31, 7.67))):
        beam(art, at(0, v+a[0], a[1]), at(0, v+b[0], b[1]), .116, IVORY)
    art.box(at(0, v-2.35, 7.55), (.46, .8, .18), h, SLATE)
    art.box(at(0, v-2.35, 7.54), (.38, .71, .05), h, IVORY)
    for z in (3.18, 6.27):
        art.box(at(0, v+.64, z), (.08, 1.31, .07), h, ALLOY)
    enamel(k, [at(0, v+y, z) for y, z in ((.16,3.22),(1.28,3.22),(1.28,6.26),(.16,6.26))], tint)
    for z, colour in ((3.42, HONEY), (3.67, IVORY), (5.82, HONEY)):
        art.box(at(0, v+.72, z), (.064, 1.13, .14), h, colour)


def wheel(at, art, x, v, z, radius, side):
    def ring(i, inset, r):
        a = i * math.tau / 8
        return at(x + r*math.sin(a), v + inset*side, z + r*math.cos(a))
    for i in range(8):
        for lo, hi, depth, tint in ((radius, radius, -.22, lin(0x22262A)),
                                    (radius, .55*radius, .01, lin(0x182530)),
                                    (.55*radius, 0, .05, ALLOY)):
            a = ring(i, 0 if hi else .01, lo)
            b = ring(i+1, 0 if hi else .01, lo)
            c = ring(i+1, depth, hi)
            if hi:
                art.face((a, b, c, ring(i, depth, hi)), (tint,)*4)
            else:
                art.face((a, b, c), (tint,)*3)


def parked(k, art, d, tint):
    at, h = site(k, d, 5.83)
    art.box(at(0, 0, .4), (4.42, 1.76, .58), h, tint)
    art.box(at(0, 0, .29), (4.53, 1.81, .17), h, SLATE)
    art.box(at(-.13, 0, 1.53), (1.97, 1.48, .08), h, tint)
    for s in (-1, 1):
        art.face([at(x, s*y, z) for x, y, z in
                  ((-1.83,.83,.98), (1.41,.83,.98), (.86,.73,1.53), (-1.11,.73,1.53))],
                 (SHADE, SHADE, lin(0x4F7888), SHADE))
        inner, outer = (-1.11, -1.83) if s == -1 else (.86, 1.41)
        art.face([at(x, y, z) for x, y, z in
                  ((outer,-.83,.98), (outer,.83,.98), (inner,.73,1.53), (inner,-.73,1.53))],
                 (SHADE, SHADE, lin(0x5E8391), lin(0x436884)))
        for x, xx in ((-1.83, -1.11), (1.41, .86), (.14, .14)):
            beam(art, at(x, .83*s, .98), at(xx, .73*s, 1.55), .06, tint)
        art.box(at(1.29, .96*s, .99), (.25, .21, .12), h, tint)
        art.box(at(-2.23, .63*s, .69), (.08, .44, .225), h, lin(0xF32E1C))
        art.box(at(2.23, .58*s, .75), (.08, .48, .15), h, IVORY)
        for x in (-1.41, 1.41):
            wheel(at, art, x, .93*s, .44, .34, s)
    art.box(at(-2.24, 0, .54), (.08, .52, .17), h, IVORY)


def lounger(at, h, art):
    """Steam-bent timber slats following a shallow S-shaped frame."""
    for x in (-.84, .84):
        art.box(at(x, -8.75, .13), (.19, 1.14, .36), h, SLATE)
    for j in range(10):
        z = .46 + .031*(j-4)**2
        art.box(at(0, -9.46+j*.154, z), (2.17, .126, .13), h,
                lin((0xD08241, 0xAD6635)[j % 2]))
    for x in (-.81, .81):
        for lo, hi in ((0, 3), (3, 6), (6, 9)):
            beam(art, at(x, -9.46+lo*.154, .44+.031*(lo-4)**2),
                 at(x, -9.46+hi*.154, .44+.031*(hi-4)**2), .106, SLATE)


def frontage(k, art, green):
    # The four cut-outs occupy unequal columns. Each trunk needs one base,
    # and the pandanus silhouettes overlap just above the bottom margin.
    trees = ((.001, .228, 6.9, 10), (.235, .433, 6.5, 9.1),
             (.446, .715, 4.1, 3.7), (.751, .998, 4.8, 4.4))
    for i, d in enumerate(range(-36, 13270, 32)):
        transit = 12630 < d < 13110
        square = 6505 < d < 6755
        q1_view = 2210 < d < 2480
        if (i % 2 or d < 280 or q1_view or transit) and not 4350 < d < 4490 and not 9010 < d < 9095:
            arcade(k, art, d, 23 if transit else 12.5+(i%3)*2, i)
        at, h = site(k, d)
        if not transit and not square and not 4350 < d < 4490 and not 9010 < d < 9095 and (not q1_view or d > 2350) and (i % 2 or d < 280):
            lamp(k, at, h, art, 7.28, (2, 4, 5)[(i+1) % 3])
        if not transit and not square and not 4350 < d < 4490 and not 9010 < d < 9095 and i % 2 and not 2200 < d < 2260:
            parked(k, art, d+7, (lin(0xBBD1D8), lin(0xDB452D), IVORY, lin(0x218699))[i//2 % 4])
        for v, index, spot in ((-11.25, i%2, d), (-14, 2+i%2, d+4), (9.2, 1-i%2, d+11)):
            if (v < 0 and any(abs(spot-c) < 25 for c in (4425, 6636, 9057))) or (
                    v > 0 and (transit or q1_view or 4350 < d < 4490 or 6590 < d < 6670 or 9010 < d < 9095)):
                continue
            a, _ = site(k, spot, v)
            u0, u1, width, height = trees[index]
            phi = .85 if v < 0 else -.85
            dx, dy = width*.5*math.cos(phi), width*.5*math.sin(phi)
            z0 = -.13 if v < 0 else .14
            picture(green, [a(x, y, z) for x, y, z in
                            ((-dx,-dy,z0), (dx,dy,z0), (dx,dy,height), (-dx,-dy,height))],
                    ((u0,0), (u1,0), (u1,1), (u0,1)))
        if not any(abs(d-c) < 36 for c in (4425, 6636, 9057)):
            if i % 2 or d < 300:
                lounger(at, h, art)
            for x in (-5, 0, 5):
                art.box(at(x, -9.83, .13), (.09, .11, .94), h, ALLOY)
            for z in (.63, 1.02):
                art.box(at(0, -9.83, z), (10, .088, .087), h, IVORY)

    for i, d in enumerate(range(-20, 13250, 15)):
        at, h = site(k, d)
        # Parking pockets lie entirely outside the 8.4 m ride surface.
        art.box(at(0, -7.1, -.14), (15.04, 5.82, .29), h, lin(0xD5C5B0))
        art.box(at(0, -4.49, .151), (15.03, .24, .016), h, SLATE)
        art.box(at(0, 5.71, -.14), (15.04, 3.04, .23), h, lin(0x727D80))
        art.box(at(0, 12.53, -.15), (15.05, 10.72, .29), h, lin(0xD3CBC0))
        if not 6505 < d < 6755:
            art.box(at(0, 0, .065), (4.25, .13, .016), h, IVORY)
        for side in (-1, 1):
            art.face([k.road.pos(d+x, side*3.92+y, .067) for x, y in
                      ((-7.5, -.055), (7.5, -.055), (7.5, .055), (-7.5, .055))],
                     (IVORY,)*4)
        if not any(abs(d-c) < 26 for c in (4425, 6636, 9057)):
            for x in (-4, 4):
                art.box(at(x, -4.97, .15), (.44, .45, .57), h, SLATE)
                art.box(at(x, -4.97, .5), (.49, .49, .088), h, IVORY)
        if 12630 < d < 13110:
            tracks(at, h, art, i)


def promenade(k, art):
    """Lookouts, raised banks and tufts of beach spinifex on the ocean edge."""
    grass, lime, straw, wood = map(lin, (0x507345, 0x7AA445, 0xCCD472, 0xB27349))
    for i, d in enumerate(range(-28, 13240, 32)):
        if any(abs(d-c) < 30 for c in (4425, 6636, 9057)):
            continue
        at, h = site(k, d)
        for v, y, z, tint in ((-10, -11, .35, grass), (-11, -14, .38, lime),
                             (-14, -16, -.13, grass)):
            near = .14 if v == -10 else .35 if v == -11 else .38
            art.face((at(-9, y, z), at(9, y, z), at(9, v, near), at(-9, v, near)),
                     (grass, grass, tint, tint))
        for n in range(14 if i % 3 == 0 or d < 310 else 5):
            x = (n*4.34) % 17 - 8
            for b in range(7):
                offset = b/3-1
                a = at(x, -10.86, .15)
                tip = at(x+offset*.71, -11.15, 1.15 - abs(offset)*.46)
                art.face((a, at(x+.22, -10.86, .15), tip),
                         (grass, grass, straw if b%2 else lime))
        if i % 5 != 1:
            continue
        a, _ = site(k, d+15)
        art.box(a(0, -12, -.15), (5, 4.22, .32), h, wood)
        for x in (-2.39, 2.39):
            for y in (-10.2, -13.8):
                art.box(a(x, y, .16), (.16, .16, 3.15), h, SLATE)
            art.box(a(x, -12, 3.2), (.18, 4.47, .18), h, ALLOY)
        for z in (.57, 1.06):
            art.box(a(0, -13.8, z), (4.86, .067, .071), h, IVORY)
        for n in range(13):
            art.box(a((n-6)*.417, -12, 3.37), (.24, 4.33, .13), h, wood)

    # Paired arrows mark the two traffic directions on the approach.
    for d in (112, 151, 2222, 2255, 4300, 6430, 9190, 12600):
        at, h = site(k, d)
        for side in (-1, 1):
            y = side*1.91
            art.box(at(-.65*side, y, .068), (2.86, .22, .014), h, IVORY)
            art.face((at(.76*side, y-.57*side, .081), at(2.23*side, y, .081),
                      at(.76*side, y+.57*side, .081)), (IVORY,)*3)


def beach_level(v):
    """Rise relative to the road. The high-water line begins at 31 metres."""
    return max(-3.86, min(-.13, (v + 16)*.114 - .13))


def patrol_point(k, art, notice):
    """The number faces the street. The deck and flag masts are separate."""
    for d, v, z in ((4450, -25, 3.53), (9043.5, -11.6, 4.58), (9065, -11.6, 4.58)):
        at, _ = site(k, d, v)
        base = beach_level(v) - .17
        art.tube(at(0, 0, base), .077, .054, z-base, ALLOY, IVORY, 8)
    at, h = site(k, 9057, -11.8)
    for x in (-1.92, 1.92):
        for v in (-1.54, 1.54):
            art.box(at(x,v,-.33), (.174,.174,2.49), h, ALLOY)
        for s in (-1,1):
            beam(art, at(x,-1.54*s,-.19), at(x,1.54*s,2.03), .096, ALLOY)
    for s in (-1, 1):
        beam(art, at(-1.92*s,1.54,-.1), at(1.92*s,1.54,2.04), .11, ALLOY)
    art.box(at(0,0,2.03), (6.05,4.9,.26), h, SLATE)
    art.box(at(0,0,2.29), (4.73,3.81,1.39), h, HONEY)
    art.box(at(0,0,3.68), (4.65,3.73,1.31), h, SHADE)

    def wall(at, x, y, z, width, height, chip):
        enamel(k, [at(x+u, y, z+w) for u,w in
                   ((0,0), (width,0), (width,height), (0,height))], chip)

    # Bright enamel panels and dark block numerals, legible across the road.
    for side in (-1, 1):
        wall(at, -2.38, 1.93*side, 2.29, 4.76, 1.4, 9)
        enamel(k, [at(side*2.39,v,z) for v,z in
                   ((-1.93,2.29),(1.93,2.29),(1.93,3.69),(-1.93,3.69))], 9)
        for ix in range(-12,13):
            art.box(at(ix*.192, side*1.88, 3.69), (.068 if ix%6 == 0 else .021,.081,1.33),
                    h, IVORY if ix%6 == 0 else ALLOY)
        for v in (-1.89, 0, 1.89):
            art.box(at(side*2.34, v, 3.67), (.12,.11,1.38), h, IVORY)
        for z in (3.7, 4.14, 4.57, 4.97):
            art.box(at(0, side*1.9, z), (4.72,.06,.037), h, ALLOY)
        for z in (2.73, 3.23):
            art.box(at(side*3,0,z), (.064,4.81,.071), h, ALLOY)
        for v in (-2.39,-.8,.8,2.39):
            art.box(at(side*3,v,2.29), (.061,.061,.98), h, ALLOY)
    for z in (2.44,2.91,3.37):
        wall(at, .16,1.978,z,.7,.162,8)
    wall(at, .16,1.978,2.44,.16,1.09,8)
    wall(at, -.82,1.978,2.44,.16,1.09,8)
    wall(at, -.29,1.978,2.91,.16,.62,8)
    wall(at, -.97,1.978,2.91,.84,.16,8)
    for s in (-1, 1):
        wall(at, 1.76*s-.38,1.977,3.06,.82,.092,8)
    art.box(at(0,0,4.98), (5.72,4.68,.163), h, SLATE)
    art.roof(at(0,0,5.13), 5.89,4.87,1.03,h,HONEY)
    wall(at, -2.86,2.37,5.04,5.72,.17,9)
    art.tube(at(0,0,6.05), .05,.028,1.41, ALLOY,IVORY,6)

    for i in range(10):
        art.box(at(3.17+i*.32, 0, 1.97-.218*i), (.34,1.14,.14), h, ALLOY)
    for side in (-1,1):
        for j in (0,4,9):
            art.box(at(3.14+.32*j,side*.55,1.97-.218*j), (.06,.06,1.04), h, ALLOY)
        beam(art, at(3.14,.55*side,3.01), at(6.1,.55*side,1.01), .077, ALLOY)

    sign, h = site(k, 9045.55, -7.45)
    for x in (-.55,.55):
        art.box(sign(x,0,.15), (.105,.096,2.31), h, ALLOY)
    picture(notice, [sign(x,.09,z) for x,z in ((.97,1),(-.97,1),(-.97,2.42),(.97,2.42))],
            ((0,0),(1,0),(1,1),(0,1)))

    # A red rescue buggy, open roll cage and yellow board on its roof rack.
    at, h = site(k, 9049, -10.4)
    art.box(at(0,0,.41), (4.04,1.85,.31), h, SLATE)
    art.box(at(-.05,0,.69), (3.94,1.79,.55), h, CORAL)
    for side in (-1,1):
        for x in (-1.43,1.43):
            wheel(at, art, x, 1.005*side, .37, .49, side)
        enamel(k, [at(x,.915*side,z) for x,z in
                   ((-1.97,.69),(1.92,.69),(1.92,1.22),(-1.97,1.22))], 10)
        enamel(k, [at(x,.94*side,z) for x,z in
                   ((-.87,1.05),(1.91,1.05),(1.91,1.21),(-.87,1.21))], 9)
        for x in (-.84,.37,1.32):
            beam(art, at(x,.86*side,1.22), at(.79*x,.77*side,2.24), .12, SLATE)
        art.box(at(.48,.51*side,1.22), (.31,.62,.63), h, SLATE)
        art.box(at(-1.94,.62*side,.88), (.24,.37,.24), h, IVORY)
        art.box(at(.25,.69*side,2.35), (2.17,.09,.16), h, ALLOY)
    art.box(at(.24,0,2.17), (2.43,1.95,.19), h, HONEY)
    for x in (-1.43, 1.43):
        for y in (-1, 1):
            beam(art, at(x-.55,y,.85), at(x+.55,y,.85), .123, SLATE)
    for x in (-.67, .46):
        wall(at,x,.936,.731,.98,.185,9)
    for x, sense in ((-1.86,-1), (2.42,1)):
        for j in range(6):
            def tip(n):
                angle = math.pi*(n/6-.5)
                return at(x+sense*.41*math.cos(angle), .48*math.sin(angle),2.702)
            art.face((at(x,0,2.702),tip(j),tip(j+1))[::sense],(HONEY,)*3)
    for s in (-1,1):
        wall(at, -1.86, .48*s, 2.52, 4.28, .19, 9)
        wall(at, -1.24, .51*s, 2.52, .34, .19, 10)
        wall(at, 1.37, .51*s, 2.52, .34, .19, 10)
    art.box(at(.28,0,2.52), (4.26,.93,.18), h, HONEY)
    art.tube(at(-.65,0,2.72), .104,.098,.13, CORAL,CORAL,8,CORAL)


def tracks(at, h, art, i):
    art.box(at(0,9.25,.14), (15.05,7.67,.065), h, lin(0xBCAFA0))
    for v in (7.31,11.36):
        for offset in (-.718,.718):
            art.box(at(0,v+offset,.204), (15,.17,.017), h, SLATE)
            art.box(at(0,v+offset,.221), (15,.07,.022), h, ALLOY)
        beam(art, at(-7.5,v,5.87), at(7.5,v,5.87), .033, SLATE)
    if i%2:
        art.tube(at(0,9.33,.21), .136,.086,6.48, ALLOY,SLATE,8)
        for s in (-1,1):
            beam(art, at(0,9.33,6.19), at(0,9.33+s*2.42,6.19), .083, SLATE)
            beam(art, at(0,9.33+s*2.04,6.19), at(0,9.33+s*2.04,5.87), .062, SLATE)


def station(k, art):
    at, h = site(k, 12890, 15.71)
    art.box(at(0,0,.11), (45,5.19,.51), h, ALLOY)
    for i in range(15):
        a = -22.5 + i*3
        enamel(k, [at(x,y,.65) for x,y in ((a,-2.44),(a+2.94,-2.44),
                                          (a+2.94,-2.13),(a,-2.13))], 9)
    # Twin ramps, railings and ticket validators.
    for side in (-1,1):
        ramp = [(22.5,.62),(30,.15)]
        art.face([at(x*side,y,z) for y,row in ((-2.6,ramp),(2.6,ramp[::-1]))
                  for x,z in row][::side], (ALLOY,)*4)
        for v in (-2.56,2.56):
            for n in range(13):
                art.box(at((22.5+n*.625)*side, v, .62-.47*n/12), (.055,.055,1.02), h, ALLOY)
            for z in (.55,1.04):
                beam(art,at(22.5*side,v,.62+z),at(30*side,v,.15+z),.064,IVORY)
        for x in (19.5,21):
            art.box(at(side*x, .34, .62), (.23,.35,.94), h, SLATE)
            art.box(at(side*x, .34, 1.56), (.31,.4,.41), h, lin(0xC25294))
            art.box(at(side*x, .12, 1.67), (.22,.05,.15), h, SHADE)
    for n in range(10):
        x = -18 + n*4
        art.box(at(x,1.47,.62), (.26,.28,3.41), h, SLATE)
        art.box(at(x,1.45,3.42), (4,.24,.63), h, SLATE)
        art.box(at(x,1.25,3.68), (2,.11,.122), h, IVORY)
        # Each shallow fold rises towards the street. The fascia and lit
        # underside remain visible as the tram crosses the platform.
        z = 5.01
        for s in (-1,1):
            enamel(k, [at(x+u*s,y,w) for u,y,w in
                       ((0,-2.66,z-.45),(2,-2.66,z),(2,2.48,4.27),(0,2.48,3.89))], 7)
            enamel(k, [at(x+u*s,-2.66,w) for u,w in
                       ((0,z-.45),(2,z),(2,z+.18),(0,z-.27))], 7)
            beam(art,at(x,-2.66,z-.27),at(x+2*s,-2.66,z+.18),.091,SLATE)
        beam(art, at(x,1.47,4.07), at(x,-2.6,z-.45), .15, SLATE)
        art.box(at(x,-1.94,.61), (.13,.16,4.03), h, SLATE)
        beam(art,at(x,-1.94,3.61),at(x+1.8,-1.94,4.74),.104,SLATE)
        art.box(at(x,-1.98,3.54), (3.96,.31,.35), h, SLATE)
        art.box(at(x,-2.16,3.63), (1.96,.08,.11), h, IVORY)
        art.box(at(x,.42,3.58), (.2,.2,.27), h, IVORY)
        if n in (1,4,8):
            art.box(at(x,.7,.61), (2.16,1.31,2.8), h, SLATE)
            enamel(k, [at(x+u,0,w) for u,w in
                       ((-.99,.71),(.99,.71),(.99,3.29),(-.99,3.29))], 5)
            art.box(at(x, -.08,1.56), (1.69,.18,1.19), h, SHADE)
            art.box(at(x, -.21,1.94), (1,.14,.62), h, SURF)
        else:
            art.box(at(x,.57,1.04), (2.72,.84,.12), h, ALLOY)
            art.box(at(x,.96,1.13), (2.72,.11,.46), h, SLATE)
            for offset in (-1,1):
                art.box(at(x+offset,.57,.61), (.19,.64,.46), h, SLATE)


def surf_class(k, art):
    at, h = site(k, 4420)
    # Soft boards with a rounded nose and tail, a white stringer and rail.
    for n in range(6):
        x = -3.2 + 1.01*n
        def point(a, b):
            return at(x + a, -16.25 - b*.31, -.15 + b)
        for j in range(10):
            def width(t):
                return .38 * math.sqrt(max(0, 1 - (.2*t-1)**4))
            a, b = j*.256, (j+1)*.256
            r, s = width(j), width(j+1)
            enamel(k, [point(u, v) for u, v in ((-r, a), (r, a), (s, b), (-s, b))],
                   6 if n != 4 else 4)
            for side in (-1, 1):
                beam(art, point(r*side, a), point(s*side, b), .054, IVORY)
        beam(art, point(0, .07), point(0, 2.51), .054, IVORY)
    art.box(at(-.65, -16.74, 1.19), (6.88, .11, .13), h, HONEY)
    for x in (-3.89, 2.58):
        art.box(at(x, -16.74, -.25), (.13, .16, 1.68), h, SLATE)
    for n in range(8):
        x = 7.4 + 1.46*n
        for j in range(6):
            def edge(t, s):
                v = -16.1 - .52*t
                w = .41*math.sqrt(max(0, 1-(t/3-1)**4))
                return at(x + s*w + .15*t, v, beach_level(v) + .084)
            enamel(k, [edge(t, s) for t, s in
                       ((j,-1), (j,1), (j+1,1), (j+1,-1))], 6 if n % 3 else 4)

    for n in range(17):
        x = (n * 7.635) % 27 - 8
        v = -22.4 - 6.3 * math.sin(n)**2
        z = beach_level(v)
        for s in (-.04, .04):
            beam(art, at(x, v+s, z), at(x, v+s, z+.17), .031, CORAL)
        art.tube(at(x, v, z+.14), .088, .17, .18, ALLOY, IVORY, 7, IVORY)
        art.tube(at(x+.13, v, z+.27), .084, .071, .16, IVORY, IVORY, 6, IVORY)
        art.box(at(x+.24, v, z+.34), (.107, .05, .046), h, HONEY)
        art.face([at(x+a, v+b, z+.32) for a, b in ((-.35,0),(.08,-.12),(.08,.12))],
                 (SLATE, ALLOY, ALLOY))


def beach_access(k, art, d):
    at, _ = site(k, d)
    # Blue access mat continues to the edge of the dry sand.
    def ramp(x, v):
        return at(x, v, max(beach_level(v) + .05, .21 + (v+16)*.173))

    for start, end in ((-16, -22), (-22, -31)):
        enamel(k, (ramp(-1.54, start), ramp(1.54, start),
                   ramp(1.54, end), ramp(-1.54, end)), 6)
    for side in (-1, 1):
        for v in range(-16, -23, -2):
            base = ramp(1.68 * side, v)
            beam(art, base, (*base[:2], base[2]+1), .085, ALLOY)
        a, b = ramp(1.68*side, -16), ramp(1.68*side, -22)
        for z in (.52, 1):
            beam(art, (*a[:2], a[2]+z), (*b[:2], b[2]+z), .074, IVORY)


def picnic(k, art, d):
    at, h = site(k, d, -7.74)
    for x in (-.84, .84):
        for direction in (-1, 1):
            beam(art, at(x, direction*.76, .21), at(x, -direction*.32, 1.02), .133, IVORY)
        art.box(at(x, 0, .54), (.15, 2.17, .14), h, IVORY)
    for y in (-.92, .92):
        art.box(at(0, y, .66), (2.28, .39, .1), h, IVORY)
    for i in range(-2, 3):
        art.box(at(0, i*.197, 1.02), (2.28, .183, .085), h, IVORY)
    art.tube(at(0, 0, 1.08), .054, .04, 2.23, ALLOY, IVORY, 8)
    for i in range(20):
        def rim(j, z):
            phi = j * math.pi / 10
            return at(1.76*math.cos(phi), 1.76*math.sin(phi), z)
        tint = IVORY if i%2 else lin(0x20BE76)
        art.face((at(0,0,3.28), rim(i,2.62), rim(i+1,2.62)), (tint,)*3)
        art.face((rim(i,2.62), rim(i+1,2.62), rim(i+1,2.41), rim(i,2.41)), (tint,)*4)


def cavill(k, art, lettering):
    plaza, h = site(k, 6635)
    art.box(plaza(0, -10.12, -.23), (54, 11.69, .43), h, lin(0xDCD0C2))
    for j in range(-85, 85):
        def paint(i, v):
            x = i*.3
            return plaza(x, v + .62*math.sin(x*.69), .225)
        for y, width, tint in ((-5.97, .82, 6), (-6.92, .95, 5), (-7.23, .31, 4),
                               (-10.34, .52, 6), (-10.96, .62, 5)):
            enamel(k, (paint(j, y), paint(j+1, y), paint(j+1, y+width), paint(j, y+width)), tint)
    for s in (-1, 1):
        for n in (11, 16, 21):
            picnic(k, art, 6635+n*s)
    beach_access(k, art, 6636)

    # The steel frames converge above tapered stone plinths. The curve of
    # the lettering follows the rails, leaving daylight between the letters.
    base, _ = site(k, 6635, -13.7)
    def at(x, y, z):
        return base(-.968*x+.251*y, -.251*x-.968*y, z)
    for s in (-1, 1):
        for y in (-.93, .93):
            points = [at(s*x, y, z) for x, z in
                      ((5.75,.2), (10.75,.2), (10.75,.82), (5.75,1.69))]
            art.face(points if s*y < 0 else points[::-1], (SLATE,)*4)
        for x, u, z, w in ((5.75,10.75,1.69,.82), (5.75,5.75,1.69,.2), (10.75,10.75,.82,.2)):
            points = (at(s*x,-.93,z), at(s*x,.93,z), at(s*u,.93,w), at(s*u,-.93,w))
            reverse = (s == 1) != (u == x == 5.75)
            art.face(points[::-1] if reverse else points, (SLATE, SLATE, ALLOY, SLATE))
        for y in (-.22, .22):
            beam(art, at(s*7.48,y,1.17), at(s*9.11,y,8.14), .189, ALLOY)
            for j in range(14):
                def fin(t):
                    return at(s*(6.39+2.72*t**2.86), y, 1.43+6.71*t)
                beam(art, fin(j/14), fin((j+1)/14), .171, ALLOY)
        for j in range(8):
            def brace(t):
                return at(s*(7.95+1.27*math.sin(t*1.58)), 0, 1.01+1.94*math.cos(t*1.58))
            beam(art, brace(j/8), brace((j+1)/8), .089, ALLOY)
    def top(x):
        return 6.81 - 1.27*(x/9.61)**2
    for i in range(32):
        a = -9.61 + i*19.22/32
        b = a + 19.22/32
        for rise, width in ((-.13,.062), (0,.125), (1.04,.125), (1.17,.062)):
            for y in (-.15,.15):
                beam(art, at(a,y,top(a)+rise), at(b,y,top(b)+rise), width, ALLOY)
        if i%2 == 0:
            for rise in (0, 1.04):
                beam(art, at(a,-.23,top(a)+rise), at(a,.23,top(a)+rise), .11, SLATE)
        a, b = -7.59+i*15.18/32, -7.59+(i+1)*15.18/32
        picture(lettering, (at(a,-.237,top(a)-.04), at(b,-.237,top(b)-.04),
                            at(b,-.237,top(b)+1.07), at(a,-.237,top(a)+1.07)),
                ((i/32,.273), ((i+1)/32,.273), ((i+1)/32,.73), (i/32,.73)))
    art.tube(at(0,0,7.89), .117, .015, 1.75, ALLOY, IVORY, 8)


def scenery(k):
    art=Painted(k);sides=pictured(k,'GoldBalconies');green=pictured(k,'ForeshorePalms');rim=pictured(k,'PacificRim');arch=pictured(k,'CavillArch');patrol=pictured(k,'PatrolNotice')
    cream, glass = IVORY, lin(0x91B9C5)
    def tower(d,v,w,dep,ht,i):
        at,h=site(k,d,v);art.box(at(0,0,.04),(w,dep,ht),h,glass);u=i/4
        for z0 in range(0,math.ceil(ht),16):
            z1=min(ht,z0+16)
            for side in (-1,1):
                for pts in ([at(x,side*(dep/2+.036),z) for x,z in ((-w/2,z0),(w/2,z0),(w/2,z1),(-w/2,z1))],[at(side*(w/2+.036),y,z) for y,z in ((-dep/2,z0),(dep/2,z0),(dep/2,z1),(-dep/2,z1))]):
                    picture(sides,pts,((u,0),(u+.249,0),(u+.249,1),(u,1)))
        art.box(at(0,0,ht),(w+.49,dep+.49,.54),h,cream)
    for j,d in enumerate(range(-60,13270,43)):
        if 4360<d<4490 or 2175<d<2515 or 238<d<340:continue
        w=18+(j*5)%9;dep=15+j%5;ht=24+(j*23)%52
        tower(d,(32 if 12630 < d < 13110 else 18)+dep/2,w,dep,ht,j%4)
        if j%2==0:tower(d+17,65,20,18,55+j*11%71,(j+1)%4)
    jewel(k, art)
    q1(k, art)
    promenade(k, art)
    frontage(k, art, green)
    surf_class(k, art)
    cavill(k, art, arch)
    patrol_point(k, art, patrol)
    station(k, art)
    for j in range(64):
        a=math.tau*j/64;b=math.tau*(j+1)/64;u=j%16/16;v=u+1/16
        if j//16%2:u,v=1-u,1-v
        def edge(t,z):return 6500+11200*math.cos(t),9300*math.sin(t),z
        for z0,z1,t0,t1 in ((-2980,6520,0,1),(6520,21700,.999,1)):picture(rim,(edge(a,z0),edge(b,z0),edge(b,z1),edge(a,z1)),((u,t0),(v,t0),(v,t1),(u,t1)))
    return {'efforts':0}

THEME={'lay':route,'road_builder':road,'land_builder':land,'road_half_width':4.2,'terrain':{'sea':False},'land':{'mid':0xC1BA94},'sky':[0xDBD9CB,0xB8D4DE,0x8DBFDA,0x75B0D3,0x5C9CC8],'haze':0xBED1D1,'light':[0xFFE0B0,1.45],'fill':[0xCBDEE5,0xBDAA88],'sun_altitude':.46,'sun_azimuth':-.94}
