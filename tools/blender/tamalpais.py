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
    z = elevation(d) - .105 + rise + min(.9, edge / 14) * undulation * (1 + min(edge, 116) * .054)
    # Ease into the museum terrace and the foot of the fire lookout.
    pad = 11937 if v > 0 else 11959
    level = smooth(4,8,abs(v)) * (1 - smooth(17,32,abs(v))) * (1 - smooth(24,41,abs(d-pad)))
    return z*(1-level) + (elevation(pad)-.14)*level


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
                pts = (last[j],row[j],row[j+1],last[j+1])
                uv = ((previous,u),(d,u),(d,v),(previous,v))
                picture(m, pts, uv)
                # Independently compressed chunks may round their shared vertices
                # differently. Overlap below the bank at each possible join.
                gap = (d + bc.LEAD_IN) % bc.CHUNK
                if 5 <= abs(offsets[j]) <= 42 and min(gap,bc.CHUNK-gap) < 28:
                    picture(m, [(x,y,z-.24) for x,y,z in pts], uv)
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
    if 11910 < d < 11995:
        return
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


def golden_gate(k, art):
    """Two stepped portals, trussed deck and parallel cables emerging from the fog."""
    at, h = site(k,6950)
    yaw = h + .303
    red, shadow, edge = map(lin, (0xf54b26,0x9d301e,0xff7741))
    concrete = lin(0xa9a6a0)

    def span(u,v,z):
        return at(58 + u*.954 - v*.298, 280 + u*.298 + v*.954, z)

    art.box(span(90,0,-14.5),(290,10,1.5),yaw,shadow)
    for u in (0,180):
        art.box(span(u,0,-54),(12,21,23),yaw,concrete)
        art.box(span(u,0,-31),(10,20,2),yaw,lin(0xe2d9c2))
        for side in (-1,1):
            v = 6.7*side
            for z, top, width in ((-29,-10,5),(-10,20,4.3),(20,46,3.7),(46,49,2.9)):
                art.box(span(u,v,z),(width,width*.89,top-z),yaw,red)
                for rib in (-1,1):
                    art.box(span(u+rib*width*.35,v-width*.44,z),(.46,.68,top-z),yaw,edge)
            art.box(span(u,v,48.9),(3.2,2.8,.72),yaw,shadow)
        for height in (-19,4,19,33,44):
            art.box(span(u,0,height),(3.1,12,2.7),yaw,red)
            art.box(span(u,0,height-.21),(3.2,11.8,.43),yaw,shadow)
            for side in (-1,1):
                beam(art,span(u,side*5,height-2),span(u,side*2,height+.7),.96,red)

    def cable(u):
        if 0 <= u <= 180:
            return -7 + 55*((u-90)/90)**2
        return 48 - .93 * max(-u, u-180)

    for v in (-5.4,5.4):
        beam(art,span(-55,v,-16.7),span(235,v,-16.7),.59,red)
        for u in range(-55,235,5):
            beam(art,span(u,v,cable(u)),span(u+5,v,cable(u+5)),.92,red)
            beam(art,span(u,v,-13),span(u,v,cable(u)),.29,shadow)
            beam(art,span(u,v,-14),span(u+2.5,v,-16.7),.49,red)
            beam(art,span(u+2.5,v,-16.7),span(u+5,v,-14),.49,red)

    # Distant skyline beyond the north portal. Leave air around the spire and rounded crown.
    water = pictured(k,'GateWater')
    picture(water,[at(u,v,-49) for u,v in ((-250,6),(410,6),(410,753),(-250,753))],
            ((0,0),(1,0),(1,1),(0,1)))
    for i in range(17):
        crag(art,k.rng,at(-99+i*16,438,-55),43,24+i%3,lin(0x637780),lin(0x8fa1ac),i*.7)
    for i in range(51):
        u = -79 + i * 4.9
        v = k.rng.uniform(426,517)
        tint = lin(k.rng.choice((0x89a3b1,0xacb6b9,0x899baa,0x718b9c)))
        art.box(at(u,v,-50),(k.rng.uniform(6,14),12,42+k.rng.uniform(2,20)),h,tint)
        if i%4 == 0:
            art.box(at(u,v,-2),(4.7,6,12),h,lin(0xafbbc0))
        for n in range(12):
            art.box(at(u,v-6,-29+n*2.2),(4.2,.26,.52),h,lin(0xd5e0de))
    art.tube(at(49,470,-36),14,1,77,lin(0x7893ad),lin(0xf5ebe1),4)
    art.tube(at(85,476,-34),10,9,69,lin(0x62869b),lin(0xc1d1db),12)
    art.tube(at(85,476,35),9,5,9,lin(0xc1d1db),lin(0xecf1f2),12,cap=lin(0xd3dfdf))
    for i in range(12):
        u = (-68 if i < 6 else 237) + 7*(i%6-3)
        crag(art,k.rng,span(u,3,-46),33,25+i%4*4,lin(0x74808a),lin(0x95a68c),i)


def gardner_lookout(k, art):
    """A rock staircase approaches the stone base and a gallery wraps the glazed cabin."""
    at, h = site(k,11959,-15.3)
    shade, stone, light, frame, glass, iron = map(lin,
        (0x4f4c47,0x9f9582,0xd4cdbd,0xf5e1bc,0x417480,0x333d3f))
    for i in range(51):
        angle = i * 2.4
        radius = 2 + .121*i
        u,v = radius*math.cos(angle), radius*math.sin(angle)
        top = k.rng.uniform(6.5,8.1) - .078*radius**2
        crag(art,k.rng,at(u,v,-.75),3.7,top+1.5,shade,light if i%3 else stone,angle)
    art.box(at(0,0,2),(5.2,5.2,8),h,shade)
    for j in range(9):
        z = 5.35+j*.525
        width = 6.2-j*.08
        for n in range(7):
            offset = width*(n-3)/7 + (.11 if j%2 else -.11)
            for u,v,w,s in ((-width/2,offset,.31,width/7-.032),(offset,width/2,width/7-.032,.31)):
                tint = k.rng.choice((light,stone,stone,lin(0x7f8078)))
                art.box(at(u,v,z),(w,s,.5),h,tint)
    art.box(at(-3.18,0,6.51),(.3,1.44,2.63),h,frame)
    art.box(at(-3.35,0,6.48),(.11,1.12,2.48),h,iron)
    for j in range(20):
        art.box(at(-3.8-j*.41,0,-1),(.46,2.07,7.66-j*.312),h,stone if j%2 else light)
    for sign in (-1,1):
        for n in range(0,20,4):
            art.box(at(-3.8-n*.41,sign*.96,6.3-n*.312),(.09,.09,1.39),h,iron)
        beam(art,at(-3.8,sign*.96,7.66),at(-11.56,sign*.96,1.72),.105,iron)

    art.box(at(0,0,9.99),(8.7,8.7,.39),h,lin(0x75503c))
    art.box(at(0,0,10.38),(6,6,.69),h,frame)
    art.box(at(0,0,11.07),(5.89,5.89,1.9),h,glass)
    for side in (-1,1):
        for n in range(-3,4):
            for u,v in ((n,3*side),(side*3,n)):
                art.box(at(u,v,10.93),(.124,.124,2.04),h,iron)
        for n in range(-4,5):
            for u,v in ((n*1.05,4.2*side),(4.2*side,n*1.05)):
                art.box(at(u,v,10.37),(.085,.085,1.12),h,frame)
        for z in (10.77,11.48):
            beam(art,at(-4.26,4.2*side,z),at(4.26,4.2*side,z),.11,frame)
            beam(art,at(4.2*side,-4.26,z),at(4.2*side,4.26,z),.11,frame)
        for n in (-2,2):
            beam(art,at(-2,n,7.7),at(-4.18,n,10),.22,iron)
            beam(art,at(n,2,7.7),at(n,4.18,10),.22,iron)

    art.box(at(0,0,12.88),(6.17,6.17,.52),h,frame)
    art.box(at(0,0,12.97),(7.56,7.56,.43),h,lin(0xba452c))
    art.face([at(u,v,12.97) for u,v in ((-3.78,-3.78),(-3.78,3.78),(3.78,3.78),(3.78,-3.78))],
             (lin(0x6a3722),)*4)
    corners = [at(u,v,13.4) for u,v in ((-3.8,-3.8),(3.8,-3.8),(3.8,3.8),(-3.8,3.8))]
    for p,q in zip(corners,corners[1:]+corners[:1]):
        art.face((p,q,at(0,0,15.38)), (lin(0xc5462b),lin(0xdb512e),lin(0xec704e)))
        beam(art,p,at(0,0,15.38),.128,lin(0x802c22))
    for u,v,ht in ((0,0,8.6),(-3.66,1.71,9.2),(3.61,-3.6,6.3)):
        art.tube(at(u,v,10.27),.112,.037,ht,iron,iron,7)
    for n in range(3):
        beam(art,at(-3.66,.65,17+n*.7),at(-3.66,2.75,17+n*.7),.07,iron)


def gravity_car(k, art):
    """No. 22 replica with five oak seats, flanged iron wheels, bell and two pennants."""
    at,h = site(k,11937,10.65)
    iron, steel, gold, cream = map(lin,(0x29282b,0xaeb1a7,0xffbc48,0xffedb0))
    red, oak, timber = map(lin,(0xd32a29,0xc48c56,0x6c4131))

    # A short section of standard-gauge track on a level terrace.
    art.box(at(2,0,-1.9),(29,4.8,2.21),h,lin(0x807767))
    for n in range(-17,24):
        art.box(at(n*.68,0,.31),(.232,2.54,.16),h,timber)
    for side in (-1,1):
        v = side*.756
        art.box(at(2,v,.47),(28,.1,.146),h,iron)
        art.box(at(2,v,.616),(28,.12,.042),h,steel)
        for u in (-5.57,-2.43):
            def rim(i, radius):
                a = math.tau*i/12
                return at(u + radius*math.cos(a), v+side*.096, .953 + radius*math.sin(a))
            for i in range(12):
                art.face((rim(i,.302),rim(i+1,.302),rim(i+1,.248),rim(i,.248)),(steel,)*4)
                art.face((rim(i,.248),rim(i+1,.248),rim(i,0)),(iron,)*3)
            beam(art,at(u,0,.953),at(u,v+side*.17,.953),.119,iron)
        art.box(at(-4,v,1.07),(5.14,.19,.29),h,timber)
        art.box(at(-4,side*1.13,1.31),(5.14,.12,.46),h,red)
        beam(art,at(-6.54,1.16*side,1.76),at(-1.46,1.16*side,1.76),.052,gold)
        for n in range(5):
            u = -5.94 + n*.98
            art.box(at(u,side*.83,1.34),(.19,.085,.51),h,iron)
            art.box(at(u+.27,side*.9,1.62),(.058,.082,.64),h,iron)
        beam(art,at(-6.46,side,.99),at(-6.46,side*1.34,3.38),.04,iron)
        pennant = lin(0x345d7d) if side > 0 else red
        flag = (at(-6.46,side*1.32,3.39),at(-6.46,side*1.27,3),at(-6.39,side*2.04,3.04))
        art.face(flag[::(-side)], (pennant,cream,pennant))
    art.box(at(-4,0,1.31),(5,2.22,.11),h,oak)
    for n in range(5):
        u = -5.94 + n*.98
        art.box(at(u,0,1.81),(.51,2.14,.08),h,oak)
        art.box(at(u+.232,0,2.02),(.073,2.14,.27),h,oak)
        art.box(at(u+.207,0,2.31),(.1,2.15,.049),h,cream)
    art.box(at(-6.56,0,1.17),(.13,2.3,.88),h,red)
    for z in (1.21,1.98):
        art.box(at(-6.64,0,z),(.045,2.27,.033),h,gold)
    lettering(art,at,"22",-6.68,0,1.61,.074,cream)
    art.tube(at(-6.51,0,2.03),.16,.079,.22,gold,cream,8,cap=gold)

    # Dark sliding doors open on either side of the track.
    pine, trim, navy = map(lin,(0x684738,0xd9cbad,0x22455b))
    art.box(at(15,0,-.14),(9.74,8.36,4.93),h,lin(0x34281e))
    for side in (-1,1):
        art.box(at(9,side*3.92,-.14),(4,.52,4.95),h,pine)
        for n in range(28):
            art.box(at(7+n*.45,side*4.18,-.14),(.104,.11,4.95),h,timber)
        art.box(at(7,side*3.12,.04),(.31,2.38,4.6),h,pine)
        for v in (1.92,4.31):
            art.box(at(6.77,side*v,.13),(.14,.15,4.52),h,trim)
            beam(art,at(6.76,side*v,.3),at(6.76,side*(6.23-v),4.47),.1,trim)
        beam(art,at(6.61,side*4.53,4.93),at(6.61,0,7.08),.19,trim)
        beam(art,at(6.67,side*2.65,4.47),at(6.12,side*2.65,4.47),.083,iron)
        art.tube(at(6.16,side*2.65,4.15),.23,.064,.32,lin(0x1c5546),iron,8)
        art.tube(at(6.16,side*2.65,4),.083,.13,.15,gold,cream,8)
    art.roof(at(13.4,0,4.82),12.8,8.44,2.22,h,lin(0x565049))
    art.box(at(12.9,0,4.59),(12.7,8.68,.28),h,trim)
    art.box(at(6.51,0,4.88),(.15,4.61,1.06),h,navy)
    lettering(art,at,"GRAVITY",6.405,0,5.4,.095,cream)


def scenery(k):
    trunks = pictured(k, 'RedwoodBark')
    woods = pictured(k, 'MuirRedwoods')
    bay = pictured(k, 'BayHorizon')
    inlet = pictured(k, 'MarinInversion')
    sea = pictured(k, 'StinsonShore')
    fog = pictured(k, 'Inversion')
    sign = pictured(k, 'MarinSigns')
    art = Painted(k)
    yellow, cream = lin(0xd6ae43), lin(0xc9c4ad)

    markers(k, art)
    for j,d in enumerate(range(-40,12200,8)):
        for v in (-3.47,-.10,.10,3.47):
            pts=[k.road.pos(d+u,v+side,.066) for u,side in ((-4,-.055),(4,-.055),(4,.055),(-4,.055))]
            art.face(pts, ((yellow if abs(v)<1 else cream),)*4)
        guard(k, art, d, j)
        if 11910 < d < 11995:
            continue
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
                    x,y,z = surface(k.road,d+1.6,side*k.rng.uniform(7.7,11.2))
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

    # Slope planting leaves sight lines open to the two East Peak exhibits.
    for d,v in ((11925,19.6),(11935,20.8),(11957,-32),(11988,-21)):
        live_oak(k,art,woods,d,v,.84)
    for d,v in ((11924,8.1),(11925,10),(11925,13),(11936,14),(11937,7.6),
                (11929,-7.2),(11942,-13),(11944,-15),(11954,-6.8),(11960,-7.2),
                (11964,-6.7),(11970,-9),(11975,-11)):
        brush(k,art,woods,d,v,k.rng.uniform(.37,.56) if v>0 else k.rng.uniform(.76,1.31),d)
    golden_gate(k,art)
    gardner_lookout(k,art)
    gravity_car(k,art)

    at,h = site(k,11984,-6.45)
    for v in (-1,1):
        art.box(at(0,v,-.40),(.18,.18,2.75),h,lin(0x807059))
    picture(sign,[at(-.12,v,z) for v,z in ((-1.14,1.26),(1.14,1.26),(1.14,2.4),(-1.14,2.4))],
            ((1,0),(0,0),(0,1),(1,1)))

    for i in range(96):
        a=math.tau*i/96;b=math.tau*(i+1)/96;u=i%16/16;v=u+1/16
        if i//16%2:u,v=1-u,1-v
        def e(t,z):return 5400+13800*math.cos(t),12500*math.sin(t),z
        picture(bay,(e(a,-5700),e(b,-5700),e(b,3200),e(a,3200)),((u,-1.25),(v,-1.25),(v,1),(u,1)))
    at,h=site(k,4830,310)
    picture(inlet,[at(u,0,z) for u,z in ((-365,-125),(365,-125),(365,82),(-365,82))],((0,0),(1,0),(1,1),(0,1)))
    at,h=site(k,9460,425)
    picture(sea,[at(u,0,z) for u,z in ((-410,-172),(410,-172),(410,74),(-410,74))],((0,0),(1,0),(1,1),(0,1)))
    # Soft banks spill between spurs, angled up towards the sun instead of lying flat.
    for j,d in enumerate(range(3770,8040,68)):
        at, _ = site(k,d,150+j%4*23)
        base = -39 + 5*math.sin(j*.76) - 13*(1-smooth(60,290,abs(d-6950)))
        profile = ((-154,-44,-26),(154,-44,-26),(154,56,32),(-154,56,32))
        picture(fog,[at(u,v,base+q) for u,v,q in profile],((0,0),(1,0),(1,1),(0,1)))
    return {'efforts':0}

THEME={'lay':route,'road_builder':road,'land_builder':land,'road_half_width':3.78,'terrain':{'sea':False},'land':{'mid':0x8E815D},'sky':[0xB8CCD8,0xA9C7DD,0x87AED2,0x699BCC,0x5289C1],'haze':0xC5D4DE,'light':[0xFFEBCA,1.42],'fill':[0xC9DBE3,0x8C826B],'sun_altitude':.79,'sun_azimuth':-.76}
