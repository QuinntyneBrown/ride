"""The Panoramic Highway from Muir Woods to East Peak."""
import math
from arenberg import beam
from iten_landmarks import site,pictured,picture
from worldkit import Painted, lin, smooth

PROFILE=[[0, 150], [1700.0, 199.2758], [3200.0, 275.3634], [3325.0, 283.9685], [4825.0, 360.0561], [4950.0, 368.6613], [6450.0, 455.6186], [6575.0, 464.2237], [8475.0, 574.3696], [8600.0, 582.9747], [10006.25, 669.5923], [10131.25, 678.1975], [11537.5, 764.8151], [11662.5, 773.4202], [12149.166666666666, 784.0]]

def elevation(d):
    for (a,z),(b,y) in zip(PROFILE,PROFILE[1:]):
        if d<=b:return z+(y-z)*max(0,(d-a)/(b-a))
    return PROFILE[-1][1]

def heading(d):return .53*math.sin(d/387)+.31*math.sin(d/157)+.12*math.sin(d/73)

def route(course,theme,bc):
    stages=bc.stages(course['plan']);length=stages[-1]['to'];rows=[];x=y=0
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;h=heading(d)
        rows.append(dict(d=d,x=x,y=y,z=elevation(d),h=h,k=heading(d+.5)-heading(d-.5),g=100*(elevation(d+.5)-elevation(d-.5))))
        x+=bc.STEP*math.cos(heading(d+.5*bc.STEP));y+=bc.STEP*math.sin(heading(d+.5*bc.STEP))
    return rows,stages,length,sum((s['to']-s['from'])*s['level'] for s in stages)/length,1

def ground(d, v):
    """A low creek bank opens into spurs above the fog, with no vertical cuts at the vistas."""
    edge = max(0, abs(v) - 4.85)
    upper = smooth(2800, 3900, d)
    undulation = math.sin(d / 43 + v * .052) * math.cos(d / 79 - v * .037)
    if v < 0:
        # Steep cut near the lower road, rounded shoulders above the trees.
        bank = (.69 - .38 * upper + .16 * math.sin(d / 111)) * edge / (1 + edge / 72)
        rise = bank + upper * min(1, edge / 92) * (9 + 23 * math.cos(d / 184 + v / 64))
    else:
        gap = min(abs(d - c) for c in (4770, 6950, 9420))
        exposed = 1 - smooth(110, 390, gap)
        valley = .20 + .16 * math.sin(d / 380)
        rise = -edge * (valley + exposed * (.66 - valley))
        # A grass-covered spur just beyond the near shoulder of the inversion.
        rise += .59 * min(32, edge) * (1 - smooth(0, 62, abs(d - 4776)))
        rise += (1 - upper) * max(0, edge - 39) * (.47 + .23 * math.cos(d / 105))
    # Level the signed pullouts before raising the cut on the uphill side.
    if v < 0:
        distance = min(abs(d - m) for m in (133, 2324, 5400, 8008, 9880))
        rise *= 1 - .96 * (1 - smooth(8, 20, distance)) * (1 - smooth(9, 17, -v))
    return elevation(d) - .105 + rise + min(.9, edge / 14) * undulation * (1 + min(edge, 116) * .054)


def surface(road, d, v):
    # Parallel sections farther out would fold through one another on the tightest bends.
    near = max(-38, min(v, 38))
    x, y, _ = road.pos(d, near)
    return x, y + v - near, ground(d, v)


def road(r,st,length,col,bc):
    m=bc.Builder('PanoramicRoad','terrain');m.colours=[];m.uvs=[]
    for i in range(len(r.s)-1):
        w=3.78
        picture(m,[r.at(j,v,.04) for j,v in ((i,-w),(i+1,-w),(i+1,w),(i,w))],((0,0),(0,1),(1,1),(1,0)))
    m.build(col)

def land(r, col, theme, bc):
    m = bc.Builder('MarinRidge', 'terrain')
    m.colours, m.uvs = [], []
    last, previous = None, 0
    offsets = (-360,-198,-120,-72,-42,-23,-15,-8,-5,-4,0,4,5,8,16,26,38,65,100,166,260,470)
    for i in range(0,len(r.s),2):
        d = r.s[i]['d']
        row = [surface(r,d,v) for v in offsets]
        if last:
            for j in range(len(offsets)-1):
                # Carry real road distance and absolute verge offset to the soil material.
                # Blender's glTF export inverts V.
                u, v = 1-abs(offsets[j]), 1-abs(offsets[j+1])
                picture(m, (last[j],row[j],row[j+1],last[j+1]), ((previous,u),(d,u),(d,v),(previous,v)))
        last, previous = row, d
    return m.build(col), lambda x,y: elevation(r.s[r.tree.find((x,y,0))[1]]['d'])-.105


def foliage(mesh, centre, width, height, idx, angle, *, crown=False):
    """Redwood sprites occupy columns zero and two. Clip their root flare over modeled trunks."""
    x, y, z = centre
    # This atlas is painted in unequal columns. Crop inside each silhouette's neighbours.
    left, right = ((.006,.254), (.257,.494), (.507,.769), (.772,.998))[idx]
    foot = .24 if crown else 0
    top = (.70 if idx == 1 else .63) if idx % 2 else 1
    for a in (angle, angle + 1.57):
        dx, dy = width * .5 * math.cos(a), width * .5 * math.sin(a)
        lo, hi = z + (foot * height if idx % 2 == 0 else 0), z + height
        picture(mesh, [(x - dx,y - dy,lo),(x + dx,y + dy,lo),(x + dx,y + dy,hi),(x - dx,y - dy,hi)],
                ((left,foot),(right,foot),(right,top),(left,top)))


def redwood(k, trunks, leaves, art, d, offset, index):
    x, y, z = surface(k.road, d, offset)
    height = k.rng.uniform(29, 44)
    radius = k.rng.uniform(.65, 1.22)
    # The fluted outer shell opens out at the base and extends below the steepest bank.
    for face in range(9):
        def ring(n, size, level):
            a = n * math.tau / 9
            return (x + radius * size * math.cos(a), y + radius * size * math.sin(a), z + level)
        for bottom, top, r1, r2, lo, hi in ((-2.5, 2.3, 1.73, 1, 0, .74), (2.3, height * .63, 1, .58, .74, 3.2)):
            a, b = face / 3, (face + 1) / 3
            picture(trunks, (ring(face, r1, bottom), ring(face+1, r1, bottom),
                             ring(face+1, r2, top), ring(face, r2, top)), ((a,lo),(b,lo),(b,hi),(a,hi)))
    if index % 3 == 1:
        # Small clusters of younger trunks grow from the parent's root crown.
        for sign in (-1, 1):
            art.tube((x+.8*sign, y+.47*sign, z-1.25), .56, .15, 5.9,
                     lin(0x4a2a21), lin(0x663831), 6)
    if index % 4 == 1:
        art.tube((x, y + (.82 if offset < 0 else -.82)*radius, z-1.5),
                 radius*.85, .12, 4.2, lin(0x281d16), lin(0x583227), 6)
    foliage(leaves, (x,y,z), height * .35, height, 2 * (index % 2), index * .59, crown=True)


def fern(art, base, size, angle):
    """Arching fans of sword fern, shaded at the crown and lit at the tips."""
    x, y, z = base
    shade, sun = lin(0x204525), lin(0x91bc42)
    for j in range(8):
        a = angle + j * 2.4
        dx, dy = size * math.cos(a), size * math.sin(a)
        high = .57 + .19 * (j % 3)
        root = (x,y,z-.18)
        l = (x + .53*dx - .125*dy, y + .53*dy + .125*dx, z + size*high)
        r = (x + .49*dx + .125*dy, y + .49*dy - .125*dx, z + size*(high - .12))
        tip = (x + dx, y + dy, z + size*(high - .24))
        art.face((root, r, l), (shade, lin(0x4c8630), sun))
        art.face((l, r, tip), (sun, lin(0x4c8630), lin(0x68902f)))


def crag(art, rng, centre, radius, height, shade, top, twist):
    """Angular rocks and clumps of brush share a broken, asymmetrical silhouette."""
    x, y, z = centre
    ring = []
    for i in range(6):
        a, r = twist + i*math.tau/6, radius*rng.uniform(.77, 1.18)
        ring.append((x+r*math.cos(a), y+r*math.sin(a), z+height*rng.uniform(.23,.65)))
    peak = (x+.21*radius,y-.15*radius,z+height)
    for p, q in zip(ring, ring[1:] + ring[:1]):
        art.face(((x,y,z-height*.82), q, p), (shade,shade,top))
        art.face((p, q, peak), (shade,top,top))


def live_oak(k, art, leaves, d, v, scale):
    """A low divided trunk winds out over the grass, under a spreading evergreen crown."""
    x,y,z = surface(k.road, d, v)
    def p(u, w, h):
        return x+scale*u, y+scale*w, z+scale*h
    bark = lin(0x39291d)
    art.tube(p(0,0,-1.3), .72*scale, .32*scale, 3.7*scale, bark, lin(0x654c36), 8)
    for j in range(7):
        a = j*2.4
        dx, dy = math.cos(a), math.sin(a)
        h = 2.6 + (j % 3) * .85
        arm = p(1.6*dx,1.6*dy,h)
        end = p(3.55*dx,3.55*dy,h+.72)
        beam(art, p(0,0,1.4), arm, scale*.52, bark)
        beam(art, arm, end, scale*.32, bark)
        # Use just the leafy part of the shorter atlas trees.
        foliage(leaves, p(3.9*dx,3.9*dy,h-.46), scale*6.25, scale*(2.87+.36*(j%3)), 1 + 2*(j % 2), a, crown=True)
    foliage(leaves, p(0,0,3.47), scale*8.6, scale*4.2, 3, .71, crown=True)


def brush(k, art, leaves, d, v, size, angle):
    x,y,z = surface(k.road, d, v)
    rust = lin(0x9f4d31)
    for j in range(2):
        a = angle + j*2.8
        dx, dy = math.cos(a)*size, math.sin(a)*size
        elbow = (x+.12*dx, y+.15*dy, z+size*.37)
        end = (x+.52*dx, y+.49*dy, z+size*.63)
        beam(art,(x,y,z-.51),elbow,.14*size,rust)
        beam(art,elbow,end,.10*size,rust)
        foliage(leaves, (end[0],end[1],end[2]-.29*size), 1.82*size, .99*size, 1+j*2, a, crown=True)


def grass(k, art, d, v, size):
    x,y,z = surface(k.road, d, v)
    straw, root = lin(k.rng.choice((0xecc373,0xe8d292,0xc0984d))), lin(0x836331)
    for i in range(6):
        a = i*2.4 + d
        dx, dy = size*math.cos(a), size*math.sin(a)
        base = x+.23*dx, y+.23*dy
        tip = (x+.61*dx, y+.66*dy-.34*size, z+size*(.52 + .26*(i % 3)))
        foot = (base[0]-.14*dy,base[1]+.14*dx,z-.32*size)
        back = (base[0]+.14*dy,base[1]-.14*dx,z-.32*size)
        art.face((foot,back,tip), (root,root,straw))



# Five by seven capitals for the enamel and carved timber signs. One quad per ink run.
LETTERS = {
    "A": (14,17,17,31,17,17,17), "B": (30,17,17,30,17,17,30), "C": (15,16,16,16,16,16,15),
    "D": (30,17,17,17,17,17,30), "E": (31,16,16,30,16,16,31), "F": (31,16,16,30,16,16,16),
    "G": (15,16,16,23,17,17,15), "H": (17,17,17,31,17,17,17), "I": (14,4,4,4,4,4,14),
    "K": (17,18,20,24,20,18,17), "L": (16,16,16,16,16,16,31), "M": (17,27,21,21,17,17,17),
    "N": (17,25,21,21,19,17,17), "O": (14,17,17,17,17,17,14), "P": (30,17,17,30,16,16,16),
    "R": (30,17,17,30,20,18,17), "S": (15,16,16,14,1,1,30), "T": (31,4,4,4,4,4,4),
    "U": (17,17,17,17,17,17,14), "V": (17,17,17,17,10,10,4), "W": (17,17,17,21,21,27,17),
    "Y": (17,17,10,4,4,4,4), "2": (14,17,1,2,4,8,31), " ": (),
}


def lettering(art, at, text, u, v, z, scale, ink):
    for j, letter in enumerate(text):
        for row, bits in enumerate(LETTERS[letter]):
            right = v + scale*(3*len(text)-.5-j*6)
            top = z + scale*(3.5-row)
            for run in f"{bits:05b}".split('0'):
                if run:
                    left = right - scale * len(run)
                    art.face([at(u, x, y) for x,y in
                              ((right,top),(right,top-scale),(left,top-scale),(left,top))], (ink,)*4)
                    right = left
                right -= scale


def markers(k, art):
    cream, walnut, pine, edge = map(lin, (0xffedc5, 0x66371e, 0x00795a, 0xe6f5ee))
    at, h = site(k, 133, -6.72)
    # A redwood cross section sits on a short dry masonry wall.
    for j in range(4):
        for i in range(6):
            stone = lin(k.rng.choice((0x75716a,0x968d7a,0x565453,0x817263)))
            art.box(at(0,(i-2.5)*.66+(.12 if j%2 else -.12),-.38+j*.37),
                    (k.rng.uniform(.82,1.06),.65,.363), h, stone)
    for u, radius, tint in ((-.12,1.44,0x442416),(-.17,1.32,0xa26439),
                            (-.20,1.24,0x774224),(-.23,1.17,0x63331b)):
        def rim(i):
            a = i * math.tau/20
            return at(u, radius*1.12*math.cos(a), 1.87+radius*math.sin(a))
        for i in range(20):
            art.face((at(u,0,1.87),rim(i+1),rim(i)), (lin(tint),)*3)
    lettering(art, at, "MUIR", -.28, 0, 2.43, .059, cream)
    lettering(art, at, "WOODS", -.28, 0, 1.89, .068, cream)
    for v in (-.83,0,.83):
        art.box(at(.1,v,.32),(.23,.19,2.4),h,walnut)
    for d, text, sub, shade in ((2324,"MT TAM","STINSON",pine), (5400,"MT HOME","INN",lin(0x18589c)),
                                (8008,"PANTOLL","RANGER",walnut), (9880,"EAST","RIDGECREST",walnut)):
        at,h = site(k,d,-6.76)
        for v in (-1.12,1.12):
            art.box(at(.19,v,-1),(.18,.2,4.42),h,lin(0x66513e))
        art.box(at(0,0,1.26),(.17,3.6,2.18),h,shade)
        art.box(at(-.102,0,1.33),(.034,3.46,2.04),h,edge)
        art.box(at(-.145,0,1.38),(.044,3.36,1.94),h,shade)
        lettering(art,at,text,-.21,-.2,2.74,.062,edge)
        lettering(art,at,sub,-.21,-.2,1.94,.045,edge)
        art.box(at(-.2,1.35,1.98),(.04,.13,.64),h,edge)
        art.face((at(-.24,1.63,2.55),at(-.24,1.07,2.55),at(-.24,1.35,2.99)), (edge,)*3)


def guard(k, art, d, index):
    """Short timber barriers at pullouts and a steel W rail around the wooded bends."""
    steel = 1770 < d < 3440
    if not (d < 315 or 2150 < d < 2500 or
            (math.cos(d/125) > .45 and min(abs(d-c) for c in (4770,6950,9420)) > 125)):
        return
    at,h = site(k,d)
    colour = lin(0x6a5141)
    art.box(at(0,4.49,-.63),(.21,.19,1.55),h,colour)
    rails = ((.58,.125,0x5f686e),(.70,.13,0x838787),(.82,.10,0xc6c5bc)) if steel else (
             (.38,.115,0x6f4e36),(.79,.178,0x886345))
    for up, width, tint in rails:
        beam(art, k.road.pos(d-4.03,4.36,up), k.road.pos(d+4.03,4.36,up), width, lin(tint))
    if steel and index % 4 == 0:
        art.box(at(0,4.49,.82),(.112,.118,.54),h,lin(0xf9f4e4))
        art.box(at(-.063,4.49,1.03),(.028,.10,.26),h,lin(0xffa21d))


def scenery(k):
    trunks = pictured(k, 'RedwoodBark')
    woods = pictured(k, 'MuirRedwoods')
    bay = pictured(k, 'BayHorizon')
    inlet = pictured(k, 'MarinInversion')
    sea = pictured(k, 'StinsonShore')
    fog = pictured(k, 'Inversion')
    tower = pictured(k, 'GardnerLookout')
    sign = pictured(k, 'MarinSigns')
    art = Painted(k)
    yellow, cream = lin(0xd6ae43), lin(0xc9c4ad)
    wood, rock, roof, glass, red, iron = map(lin,(0x807059,0x8B8980,0x626959,0x6D8B94,0xCA583B,0x5A625C))

    markers(k, art)
    for j,d in enumerate(range(-40,12200,8)):
        for v in (-3.47,-.10,.10,3.47):
            pts=[k.road.pos(d+u,v+side,.066) for u,side in ((-4,-.055),(4,-.055),(4,.055),(-4,.055))]
            art.face(pts, ((yellow if abs(v)<1 else cream),)*4)
        guard(k, art, d, j)
        for side in (-1, 1):
            if d < 3415:
                protected = side < 0 and min(abs(d-133),abs(d-2324)) < 14
                v = side * k.rng.uniform(11 if protected else 7.5, 19)
                redwood(k, trunks, woods, art, d + k.rng.uniform(-3,3), v, j)
                for row in range(2):
                    dist = d + row*4
                    offset = side*k.rng.uniform(20+row*12, 32+row*13)
                    x,y,z = surface(k.road, dist, offset)
                    height = k.rng.uniform(22,43)
                    foliage(woods, (x,y,z-2.4), height*.47, height, 2*((j+row)%2), dist*.14)
                if not protected:
                    # Low tanoak and sorrel close gaps along the bank.
                    x,y,z = surface(k.road,d+1.6,side*k.rng.uniform(6.4,10.7))
                    foliage(woods,(x,y,z-.86),6.1,2.2+(j%3)*.44,3,j*.67,crown=True)
                if j % 3 == 0:
                    # Broadleaved neighbours close the gaps between the giant trunks.
                    foliage(woods,surface(k.road,d,side*k.rng.uniform(12.6,19)),16,15,3,j*.7)
                if j % 7 == 0 and not protected:
                    start, end = surface(k.road,d,side*7.1), surface(k.road,d+5,side*9.3)
                    beam(art, start, end, .78, lin(0x654332))
                count = 6 if min(abs(d-120),abs(d-2310)) < 95 else 2
                for i in range(count):
                    if protected:
                        continue
                    pt = surface(k.road,d+k.rng.uniform(-4,4),side*k.rng.uniform(5.1,9.6))
                    fern(art,pt,k.rng.uniform(.72,1.41),j*.53+i)
                continue

            if j % 4 == 0 and (side < 0 or min(abs(d-c) for c in (4770,6950,9420)) > 98):
                v = side*k.rng.uniform(16,34)
                x,y,z = surface(k.road,d,v)
                foliage(woods,(x,y,z-1.5),13,12,1+2*((j//4)%2),j*.31)
            if j % 2 == 0 and (side < 0 or min(abs(d-c) for c in (4770,6950,9420)) > 28):
                v = side*k.rng.uniform(6.8,17)
                brush(k,art,woods,d,v,k.rng.uniform(.78,1.91),j*.14)
            if j % 5 == 1 and abs(d-4770) > 22:
                pt = surface(k.road,d,side*k.rng.uniform(6.8,11))
                stone = lin(k.rng.choice((0x8d8d77,0x9a9e89,0x929786)))
                crag(art,k.rng,pt,1.36,1.05,lin(0x505852),stone,j*.31)
                crag(art,k.rng,(pt[0]+1.1,pt[1]-.18,pt[2]-.12),.78,.62,lin(0x6c7563),stone,j)
            for i in range(2):
                grass(k,art,d+i*3,side*k.rng.uniform(4.58,7.8),k.rng.uniform(.35,.74))
    # A rolling saddle above the marine layer. Keep the nearest crest bare around the oak.
    live_oak(k,art,woods,4776,31,1.27)
    for d in range(3590,11600,133):
        live_oak(k,art,woods,d,-k.rng.uniform(20,37),k.rng.uniform(.76,1.13))
    for d in range(3690,11200,19):
        for side in (-1,1):
            v = side*k.rng.uniform(44,130)
            x,y,z = surface(k.road,d,v)
            height = k.rng.uniform(11,24)
            foliage(woods, (x,y,z-5.3), height*.82, height, 2*(d%2), d*.23)

    # Both main towers and the suspension cable cross a distant arm of the bay.
    at,h=site(k,7075,350);zw=elevation(6950)-32
    def bridge(u,v,z):
        x,y,_=at(u,v);return x,y,zw+z
    art.box(bridge(0,0,12),(360,7,2.2),h,red)
    for u in (-80,80):
        for v in (-4.8,4.8):art.box(bridge(u,v,0),(3.4,2.3,69),h,red)
        for ht in (19,39,59,65):
            beam(art,bridge(u,-4.8,ht),bridge(u,4.8,ht),1.05,red)
    def cable(u):
        if abs(u)<=80:return 27+39*(u/80)**2
        return 66-(abs(u)-80)*.45
    for u in range(-170,170,5):
        for v in (-4.8,4.8):
            beam(art,bridge(u,v,cable(u)),bridge(u+5,v,cable(u+5)),.48,red)
            if u%10==0:beam(art,bridge(u,v,14),bridge(u,v,cable(u)),.21,red)
    # East Peak's glass lookout, deck and radio mast rise above the summit outcrop.
    at,h=site(k,11999,-11);base=ground(11999,-11)-elevation(11999)
    for i in range(22):
        a=i*2.4;r=2+i%5
        art.tube(at(r*math.cos(a),r*math.sin(a),base-.7),2.6,1.9,2+i%3,rock,rock,7,cap=rock)
    art.box(at(0,0,base+2),(7.7,6.7,4.3),h,cream);art.box(at(0,0,base+6.3),(9.6,8.5,.37),h,wood)
    art.box(at(0,0,base+6.67),(6.6,5.75,2.55),h,glass);art.roof(at(0,0,base+9.22),7.4,6.6,1.6,h,roof)
    for side in (-1,1):
        for u in range(-3,4):art.box(at(u,side*2.9,base+6.7),(.105,.11,2.55),h,cream)
        for u in range(-4,5,2):art.box(at(u,side*4.13,base+6.67),(.10,.10,1.02),h,iron)
        beam(art,at(-4.65,side*4.13,base+7.66),at(4.65,side*4.13,base+7.66),.057,iron)
    art.tube(at(-3.7,1.9,base+6.7),.077,.045,10,iron,iron,7)
    picture(tower,[at(-5.1,v,base+z) for v,z in ((-7.2,-2),(7.2,-2),(7.2,12.3),(-7.2,12.3))],((0,0),(1,0),(1,1),(0,1)))
    for d in (11945,):
        at,h=site(k,d,5.9)
        for v in (-1,1):art.box(at(0,v,-.40),(.18,.18,2.75),h,wood)
        if d==11945:picture(sign,[at(0,v,z) for v,z in ((-1.14,1.26),(1.14,1.26),(1.14,2.4),(-1.14,2.4))],((1,0),(0,0),(0,1),(1,1)))
    for i in range(96):
        a=math.tau*i/96;b=math.tau*(i+1)/96;u=i%16/16;v=u+1/16
        if i//16%2:u,v=1-u,1-v
        def e(t,z):return 5400+13800*math.cos(t),12500*math.sin(t),z
        picture(bay,(e(a,-5700),e(b,-5700),e(b,3200),e(a,3200)),((u,-1.25),(v,-1.25),(v,1),(u,1)))
    at,h=site(k,4830,310)
    picture(inlet,[at(u,0,z) for u,z in ((-365,-125),(365,-125),(365,82),(-365,82))],((0,0),(1,0),(1,1),(0,1)))
    at,h=site(k,9460,425)
    picture(sea,[at(u,0,z) for u,z in ((-370,-172),(370,-172),(370,74),(-370,74))],((0,0),(1,0),(1,1),(0,1)))
    # Soft banks spill between spurs, angled up towards the sun instead of lying flat.
    for j,d in enumerate(range(3770,8040,68)):
        at, _ = site(k,d,150+j%4*23)
        base = -39 + 5*math.sin(j*.76)
        profile = ((-154,-44,-26),(154,-44,-26),(154,56,32),(-154,56,32))
        picture(fog,[at(u,v,base+q) for u,v,q in profile],((0,0),(1,0),(1,1),(0,1)))
    return {'efforts':0}

THEME={'lay':route,'road_builder':road,'land_builder':land,'road_half_width':3.78,'terrain':{'sea':False},'land':{'mid':0x8E815D},'sky':[0xB8CCD8,0xA9C7DD,0x87AED2,0x699BCC,0x5289C1],'haze':0xC5D4DE,'light':[0xFFEBCA,1.42],'fill':[0xC9DBE3,0x8C826B],'sun_altitude':.79,'sun_azimuth':-.76}
