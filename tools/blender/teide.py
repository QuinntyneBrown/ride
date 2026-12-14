"""TF-21 and TF-24 through the Las Cañadas caldera."""
import math
from arenberg import beam
from iten_landmarks import site,pictured,picture
from worldkit import Painted,lin,smooth

PROFILE=[[0, 2010], [1350.0, 2029.575], [2250.0, 2050.455], [2700.0, 2071.335], [4950.0, 2156.16], [6300.0, 2175.735], [8550.0, 2260.56], [9900.0, 2280.135], [12150.0, 2364.96], [13500.0, 2384.535]]

def elevation(d):
    for (a,z),(b,y) in zip(PROFILE,PROFILE[1:]):
        if d<=b:return z+(y-z)*max(0,(d-a)/(b-a))
    return PROFILE[-1][1]

def heading(d):return .31*math.sin(d/421)+.22*math.sin(d/210)+.102*math.sin(d/91)

def route(course,theme,bc):
    stages=bc.stages(course['plan']);length=stages[-1]['to'];rows=[];x=y=0
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;h=heading(d)
        rows.append(dict(d=d,x=x,y=y,z=elevation(d),h=h,k=heading(d+.5)-heading(d-.5),g=100*(elevation(d+.5)-elevation(d-.5))))
        x+=bc.STEP*math.cos(heading(d+.5*bc.STEP));y+=bc.STEP*math.sin(heading(d+.5*bc.STEP))
    return rows,stages,length,sum((s['to']-s['from'])*s['level'] for s in stages)/length,1

def ground(d, v):
    """Keep a level verge and let the north side fall away into the inversion."""
    edge = max(0, abs(v) - 5)
    pines = 1 - smooth(1500, 2180, d)
    drop = smooth(1660, 2400, d) * (1 - smooth(3250, 4110, d))
    rise = .035 + .065 * math.sin(d / 510)
    if v > 0:
        rise = -.55 * drop - .045 * pines
    else:
        rise += .24 * pines
    scale = min(1, edge / 10)
    swells = math.sin(d / 29 + v * .072) * math.cos(d / 45 - v * .055)
    crags = math.sin(d / 9 + v * .34) + .62 * math.cos(d / 5 - v * .11)
    z = elevation(d) - .09 + edge * rise
    z += scale * ((.65 + edge * .056) * swells + (.24 + edge * .012) * crags)
    # Broken caldera rims frame the view. Keep the cone visible between them.
    crest = smooth(60, 195, edge)
    z += crest * (1 - drop) * (19 + 11 * math.sin(d / 74) + 8 * math.sin(d / 33))
    return z


def ground_tint(d, v):
    e = abs(v)
    shade = .92 + .19 * math.cos(d / 11 + v / 8) + .12 * math.cos(d / 3 - v / 6)
    if e < 6:
        base = 0xA7927A
    elif d < 1970:
        base = 0x775542 if math.sin(d / 13 + v / 14) > -.22 else 0x493434
    elif e > 110:
        base = 0x675965
    elif math.sin(.034 * d + v * .065 + math.cos(v * .19)) > .44:
        base = 0x66504A
    else:
        base = 0xA88467 if d < 5900 else 0xB09072
    return tuple(c * shade for c in lin(base)[:3]) + (1,)


def land(r, col, theme, bc):
    mesh = bc.Builder('Malpais', 'terrain')
    mesh.colours = []
    mesh.uvs = []
    last = None
    widths = (0, 4, 5, 6.5, 9, 14, 22, 34, 50, 74, 110, 165, 215, 295, 438)
    for i in range(0, len(r.s), 2):
        d = r.s[i]['d']
        row = []
        for v in tuple(-w for w in reversed(widths[1:])) + widths:
            # Beyond the shoulder, run the mesh parallel to the island axis.
            # Continuing normals around tight bends made distant faces fold over.
            inner = min(120, max(-120, v))
            x, y, _ = r.at(i, inner)
            row.append(((x, y + v - inner, ground(d, v)), ground_tint(d, v)))
        if last:
            for a, b, c, e in zip(last, last[1:], row[1:], row):
                face = (a, e, c, b)
                points = [p for p, tint in face]
                picture(mesh, points, [(x / 8, y / 8) for x, y, z in points])
                mesh.colours[-4:] = [tint for p, tint in face]
        last = row
    return mesh.build(col), lambda x, y: elevation(r.s[r.tree.find((x, y, 0))[1]]['d']) - .09


def road(r, st, length, col, bc):
    mesh = bc.Builder('CalderaRoad', 'terrain')
    mesh.colours = []
    mesh.uvs = []
    for i in range(len(r.s) - 1):
        picture(mesh, [r.at(j, v, .04) for j, v in ((i, -4.25), (i + 1, -4.25),
                 (i + 1, 4.25), (i, 4.25))], ((0, 0), (0, 1), (1, 1), (1, 0)))
        density = 1 - smooth(1340, 1920, r.s[i]['d'])
        mesh.colours[-4:] = [(density, density, density, 1)] * 4
    mesh.build(col)


def timber(k, art, start, end, side, width=5.05):
    post, rail = lin(0x67422B), lin(0xB47C48)
    last = None
    for d in range(start, end, 4):
        tip = d in (start, end - 4)
        p = k.road.pos(d, side * width, .04 if tip else .72)
        if not tip:
            art.tube(k.road.pos(d, side * width, -.27), .117, .107, 1, post, rail, 7)
        if last:
            beam(art, last, p, .212, rail)
        last = p


def pine_road(k, art, plant):
    # A recessed face in the pink blocks gives a rhythm to the outside of the bend.
    rose, inset, edge = lin(0xF7C19C), lin(0xB17F68), lin(0x935D4A)
    for start, side in ((56, -1), (319, 1), (894, -1), (1393, 1)):
        for j in range(70):
            at, h = site(k, start + j * 1.9, side * 4.86)
            art.box(at(0, 0, -.255), (1.91, .58, .35), h, edge)
            art.box(at(0, 0, .09), (1.32, .51, .65), h, rose)
            art.box(at(0, 0, .74), (1.29, .48, .046), h, rose)
            art.box(at(0, -side * .257, .196), (1.1, .016, .45), h, inset)

    for start, end, side in ((20, 269, 1), (481, 821, -1), (1491, 1779, -1),
                              (2280, 3072, 1), (4918, 5498, -1), (10407, 10547, -1),
                              (13083, 13239, 1)):
        timber(k, art, start, end, side)

    rng = k.rng
    for d in range(-42, 2310, 7):
        at, h = site(k, d)
        side = rng.choice((-1, 1))
        v = rng.uniform(6.2, 19) * side
        for _ in range(rng.randrange(2, 5)):
            v += rng.random() * side
            x, y, _ = at(rng.uniform(-1.1, 1.1), v)
            z = ground(d, v)
            r = rng.uniform(.23, .87)
            if rng.random() < .25:
                plant(x, y, z - .24, r * 2.25, r * 4.2, 0, d)
            else:
                art.tube((x, y, z - .22), r, r * .49, r * .95, lin(0x33282A), lin(0x514141),
                         6, cap=lin(0x675344))
    for d in range(-42, 2240, 5):
        density = 1 - smooth(1410, 2240, d)
        for side in (-1, 1):
            for near, far, size in ((7, 19, 1), (19, 42, .97), (42, 86, .86), (86, 112, .74)):
                if rng.random() > density or (near == 7 and 138 < d < 184):
                    continue
                m = d + rng.uniform(-3, 3)
                v = side * rng.uniform(near, far)
                x, y, _ = k.road.pos(m, v)
                height = rng.uniform(10, 23) * size
                plant(x, y, ground(m, v) - .58, height * rng.uniform(.39, .59),
                      height, rng.randrange(2), rng.random() * math.pi)


def cloud_bank(k, art, tide, cloud):
    # The air over the road and the distant island share a horizon. Cross-fade
    # only the cloud tops into the sky, with parallax from the lower shelf.
    at, _ = site(k, 2790, 628)
    picture(tide, [at(u, 0, z) for u, z in ((-1460, -250), (2200, -250),
            (2200, 199), (-1460, 199))], ((0, 0), (1, 0), (1, 1), (0, 1)))
    for j, d in enumerate(range(1850, 3980, 112)):
        at, _ = site(k, d, 199 + j % 3 * 28)
        picture(cloud, [at(u, v, -42 + q) for u, v, q in ((-159, -122, 0), (159, -122, 0),
                (159, 315, -14), (-159, 315, -14))], ((0, 0), (1, 0), (1, 1), (0, 1)))
    # Corten park marker, reading from the pine approach. All strokes are
    # modelled on the slab and remain in the shared land mesh.
    at, h = site(k, 2799, 5.82)
    rust, paint = lin(0x87412C), lin(0xFFF8E0)
    art.box(at(0, 0, -.52), (.29, 1.5, 3.82), h, rust)
    for index, glyph in enumerate("TEIDE"):
        y = .478 - .239 * index
        bars = [(.0, .15, .19, .038), (.0, -.15, .19, .038)]
        if glyph == "T":
            bars.pop()
        if glyph == "E":
            bars.append((0, 0, .16, .033))
        if glyph == "D":
            bars.append((-.09, 0, .033, .255))
        bars.append((0 if glyph in "TI" else .083, 0, .036, .314))
        for off, up, width, height in bars:
            art.box(at(-.155, y + off, 2.29 + up - height / 2), (.026, width, height), h, paint)
    for z, w in ((2, 1.05), (1.76, 1.19), (1.37, .78)):
        art.box(at(-.155, 0, z), (.024, w, .039), h, paint)


def tuff(mesh, points, colours):
    picture(mesh, points, [(x * .21 + y * .29, z * .34 + y * .12) for x, y, z in points])
    mesh.colours[-4:] = colours


def la_tarta(k, stone):
    # The pale fall deposit runs obliquely through the roadcut. Its neighbours
    # have different thicknesses, with a broken cap and little recessed lips.
    layers = ((-10, 0x7D5D43), (-5.7, 0xC29874), (-5.2, 0x65422E),
              (-4.8, 0x3F3337), (-3.8, 0x564443), (-3.55, 0x282327),
              (-2.2, 0x655352), (-2.0, 0x362627), (-1.5, 0xBF7643),
              (-1.26, 0x69362C), (-1.03, 0xFAD496), (.76, 0xFFF0C6),
              (1.04, 0xE6A25C), (1.65, 0x743627), (1.9, 0x221A20),
              (2.6, 0x533635), (2.92, 0x2A2228), (3.4, 0xCD8546),
              (3.96, 0x8B5537), (5.8, 0xA86843), (7.6, 0x6E4536))
    previous = None
    for d in range(4920, 5541, 2):
        span = smooth(4920, 4960, d) * (1 - smooth(5490, 5540, d))
        middle = 4.82 - 5.1 * math.sin((d - 5321) / 55) + .17 * math.cos(d / 8)
        edge = 6.6 + .84 * math.sin(d / 14) + .16 * math.cos(d / 4)
        row = []
        for n, (offset, colour) in enumerate(layers):
            thickness = .93 + .14 * math.cos(d / 19 + n * .08)
            z = middle + offset * thickness + .12 * math.sin(d * .87 + n * .46)
            if n == len(layers) - 1:
                z += 1.1 * math.cos(d / 5) + .28 * math.sin(d * 3)
            z = -1.7 + (max(-1, z) + 1.7) * span
            y = edge + .54 * z + .12 * math.sin(n * 1.65 + d / 6)
            row.append(k.road.pos(d, -y, z))
        row.append(k.road.pos(d, -edge - 18, -.6))
        if previous:
            for i, (_, colour) in enumerate(layers):
                pts = (previous[i], row[i], row[i + 1], previous[i + 1])
                base = lin(colour)
                dust = tuple(c * .75 for c in base[:3]) + (1,)
                tuff(stone, pts, (dust, dust, base, base))
        previous = row


def outcrop(k, stone, d, v, radius, length, height, profile, palette, seed):
    at, _ = site(k, d, v)
    base = ground(d, v) - elevation(d)
    previous = None
    sides = 16
    for layer, (level, width) in enumerate(profile):
        ring = []
        for i in range(sides):
            a = i * math.tau / sides + seed
            r = width * (1 + .16 * math.cos(3 * a) + .09 * math.cos(5 * a + layer))
            x = r * length * math.cos(a) + level * 1.7
            y = r * radius * math.sin(a) - radius * .26 * level
            z = base + level * height + .44 * math.sin(4 * a + layer) + y * .19
            ring.append(at(x, y, z))
        if previous:
            for i in range(sides):
                j = (i + 1) % sides
                shade = .73 - .25 * math.sin(i * math.tau / sides + seed + .26)
                base_tint = lin(palette[(layer - 1) % len(palette)])
                tint = tuple(c * shade for c in base_tint[:3]) + (1,)
                tuff(stone, (previous[i], previous[j], ring[j], ring[i]), (tint,) * 4)
        previous = ring


def roques_de_garcia(k, stone):
    spur = ((-.8, 1.12), (.19, .81), (.37, .61), (.53, .52), (.62, .53), (.82, .32), (1, 0))
    # Cinchado grows from a wide low spur. Only this tower has the narrow neck.
    faces = (0x795247, 0xBC8864, 0x895C47, 0xAC7653)
    for i, (d, v, width, length, height) in enumerate((
            (7994, 30, 21, 44, 8), (7970, 38, 21, 29, 9), (8050, 53, 35, 58, 14),
            (8028, 47, 11, 15, 24), (8045, 61, 16, 10, 20), (7988, 56, 12, 8, 17),
            (7982, 21, 5, 7, 8), (7965, 14, 6, 11, 6), (8013, 19, 6, 7, 7))):
        outcrop(k, stone, d, v, width, length, height, spur, faces, i * 1.32)
    neck = ((-.35, 1.44), (.19, 1.11), (.27, .78), (.36, .51), (.41, .64), (.45, .58),
            (.51, .76), (.55, .72), (.61, .81), (.67, 1), (.76, .92), (.82, .95),
            (.86, .87), (.89, .95), (.98, .89), (1, .67), (1.02, 0))
    bands = (0x835445, 0xBE775B, 0x7D3F33, 0x623A31, 0x452932, 0x87503B, 0x52382F,
             0xA6613F, 0x715043, 0x654938, 0x82533C, 0x965F39, 0x634431, 0xDB9A61,
             0xA76945, 0xB77B4B)
    outcrop(k, stone, 7994, 26, 6.4, 6.1, 30, neck, bands, .24)


def canadas_lodge(k, art, stone):
    # Low hotel wings stand behind the smaller, taller gable at Las Nieves.
    cream, ochre, roof, ash, dark = map(lin, (0xF6C889, 0xFFCA77, 0x62433C, 0x70625B, 0x302731))
    for d, v, w in ((8027, -39, 36), (8052, -38, 22)):
        at, h = site(k, d, v)
        art.box(at(0, 0, -4), (w, 13, 11), h, cream)
        art.roof(at(0, 0, 7), w, 13, 2.8, h, roof)
        for x in range(-w // 2 + 2, w // 2, 4):
            for z in (1.3, 4.6):
                art.box(at(x, 6.53, z), (1.58, .11, 1.77), h, dark)
        for j in range(-4, 5, 2):
            art.box(at(-w / 2, j, 1.65), (.18, 1.69, 3.86), h, dark)
    at, h = site(k, 7994, -14.3)
    plaster = lin(0xFFCB7A)
    tuff(stone, [at(-7.023, y, z) for y, z in ((-5, -2), (5, -2), (5, 7.31), (-5, 7.31))],
         (plaster,) * 4)
    tuff(stone, [at(-7.069, y, z) for y, z in ((-5, 7.24), (5, 7.24), (0, 9.72), (0, 9.72))],
         (plaster,) * 4)
    art.box(at(0, 0, -2.8), (14, 10, 10.1), h, ochre)
    art.roof(at(0, 0, 7.3), 14, 10, 2.45, h, roof)
    for side in (-1, 1):
        art.box(at(-7.1, side * 4.83, -.8), (.38, .47, 8.1), h, ash)
        art.box(at(-7.2, side * .8, 9.3), (.7, .42, 2.7), h, ash)
        art.box(at(-8.07, side * 1.95, 0), (2.25, .48, 4), h, ash)
    art.box(at(-7.2, 0, 12), (.8, 2.25, .24), h, ash)
    art.roof(at(-7.2, 0, 12.24), 1, 2.24, .71, h, roof)
    art.tube(at(-7.21, 0, 10.6), .5, .2, .77, dark, roof, 10)
    art.box(at(-7.1, 0, .2), (.34, 3.77, 3.9), h, dark)
    art.roof(at(-8.1, 0, 4.07), 2.5, 4.4, .9, h, roof)
    for j in range(12):
        a, b = j * math.pi / 6, (j + 1) * math.pi / 6
        art.face([at(-7.12, y, z) for y, z in ((0, 6.76), (.73 * math.sin(a), 6.76 + .73 * math.cos(a)),
                                                (.73 * math.sin(b), 6.76 + .73 * math.cos(b)))], (dark,) * 3)
    for j in range(-4, 6, 3):
        art.box(at(j, 5.06, 2.29), (1.38, .14, 2.61), h, dark)


def scenery(k):
    tide=pictured(k,'TradeHorizon');drum=pictured(k,'IzanaDrum');flow=pictured(k,'FrozenLava');art=Painted(k);plants=pictured(k,'CanaryPlants');rim=pictured(k,'PicoTeide');flowers=pictured(k,'Tajinaste');cloud=pictured(k,'CloudSea');roques=pictured(k,'RoqueTuff')
    basalt,rust,pumice,ochre,white,steel,black,cream,green=map(lin,(0x514942,0xA65943,0xC5AE8B,0xA08160,0xECEAE1,0x7D8083,0x33363B,0xC5BAA1,0x7B775B))
    def plant(x,y,z,w,h,idx,a):
        u=idx*.25
        for t in (a,a+1.52):
            dx=w*.5*math.cos(t);dy=w*.5*math.sin(t)
            picture(plants if idx<2 else flowers,[(x-dx,y-dy,z),(x+dx,y+dy,z),(x+dx,y+dy,z+h),(x-dx,y-dy,z+h)],((u+.002,0),(u+.248,0),(u+.248,1),(u+.002,1)))
    pine_road(k, art, plant)
    cloud_bank(k, art, tide, cloud)
    for j,d in enumerate(range(-40,13560,9)):
        at,h=site(k,d)
        for v in (-4,-.02,4):
            end=4.5 if abs(v)>1 else .34
            pts=[k.road.pos(d+u,v+t,.062) for u,t in ((-4.5,-.068),(end,-.068),(end,.068),(-4.5,.068))]
            art.face(pts,(white,)*4)
        if (j%5<4 and 1800<d<2190 or j%9<4 and 6600<d<7200):
            for n in range(4):
                art.box(at(n*2.23-3.3,5.08,.02),(2.18,.62,.56+.12*(n%2)),h,basalt)
        for side in (-1,1):
            v=side*k.rng.uniform(7.2,36);x,y,_=at(0,v);z=ground(d,v)
            if d >= 1700 and j%2==0:
                ht=k.rng.uniform(.74,1.7);plant(x,y,z,ht*1.45,ht,3,j*.51)
            if j%4==0 and d>3400:
                v=side*k.rng.uniform(5.6,11);x,y,_=at(0,v);ht=k.rng.uniform(1.6,2.9);plant(x,y,ground(d,v),ht*.45,ht,2,j*.48)
        if d>6000 and j%2==0:
            v=k.rng.choice((-1,1))*k.rng.uniform(12,65);x,y,_=at(0,v);z=ground(d,v)
            for n in range(3):
                r=k.rng.uniform(1.2,3.5);cx=x+n*1.8;cy=y+math.sin(n*j)*1.4;last=None
                for size,rise in ((.78,-.55),(1,.06),(.73,.43),(.29,.74),(.01,.87)):
                    ring=[]
                    for q in range(8):
                        a=q*math.pi/4+j;scale=size*r*(1+.15*math.cos(q*3+j))
                        ring.append((cx+scale*math.cos(a)*1.45,cy+scale*math.sin(a),z+r*(rise+.15*math.sin(q*2+j))))
                    if last:
                        for q in range(8):
                            m=(q+1)%8;pts=(last[q],last[m],ring[m],ring[q]);picture(flow,pts,[(a*.37+b*.11,c*.31+b*.16) for a,b,c in pts])
                    last=ring
    la_tarta(k, roques)
    roques_de_garcia(k, roques)
    canadas_lodge(k, art, roques)
    # Izaña telescopes have cylindrical bases with individual shutters following each white dome.
    for j,(d,v,r) in enumerate(((13244,-20,6.1),(13272,-37,5.1),(13210,-43,4.4),(13324,-58,4.8))):
        at,h=site(k,d,v);base=ground(d,v)-elevation(d);art.tube(at(0,0,base),r,r,r*1.45,cream,white,20,cap=steel)
        last=None
        for l in range(8):
            a=l*math.pi/14;ring=[at(r*math.cos(a)*math.cos(n*math.tau/20),r*math.cos(a)*math.sin(n*math.tau/20),base+r*(1.45+math.sin(a))) for n in range(20)]
            if last:
                for n in range(20):
                    c=steel if n==11 else white;art.face((last[n],last[(n+1)%20],ring[(n+1)%20],ring[n]),(c,)*4)
            last=ring
    at,h=site(k,13244,-20);base=ground(13244,-20)-elevation(13244)
    picture(drum,[at(-6.3,v,base+z) for v,z in ((-11,-.1),(11,-.1),(11,16),(-11,16))],((0,0),(1,0),(1,1),(0,1)))
    at,h=site(k,13335,-29);base=ground(13335,-29)-elevation(13335)
    art.box(at(0,0,base),(5.5,5.5,21),h,white);art.tube(at(0,0,base+21),3.7,3.1,3.1,white,white,14,cap=white)
    a,_=site(k,10531,24);b,_=site(k,10890,93)
    for at,ht in ((a,14),(b,32)):
        for v in (-2,2):art.tube(at(0,v,0),.53,.31,ht,steel,steel,8)
        art.box(at(0,0,ht),(2.3,6.6,.65),0,steel)
    beam(art,a(0,0,14.4),b(0,0,32.4),.16,black)
    # The cone is fixed beyond the route, so the changing foreground travels against one summit.
    # Lower the far edges of the summit into the surrounding caldera.
    for u, v in zip((0, .18, .86), (.18, .86, 1)):
        pts = [(20500, -6600 + t * 12800, z - (1370 if t in (0, 1) else 0))
               for t, z in ((u, 1850), (v, 1850), (v, 5520), (u, 5520))]
        picture(rim, pts, ((u, 0), (v, 0), (v, 1), (u, 1)))
    return {'efforts':0}

THEME={'lay':route,'road_builder':road,'land_builder':land,'road_half_width':4.25,'terrain':{'sea':False},'land':{'mid':0x90806C},'sky':[0x7DCBF7,0x219AF2,0x0663CF,0x124EB1,0x203F96],'haze':0x82C1E0,'light':[0xFFF1CE,1.64],'fill':[0xBFD9EA,0x947C69],'sun_altitude':.93,'sun_azimuth':-.82}
