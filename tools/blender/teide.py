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
        base = 0x987358 if d < 5900 else 0xAD8E73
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
    at, h = site(k, 2792, 6.6)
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


def observatory(k):
    # The three solar buildings have very different profiles. Paint the white
    # cladding in place so the same highlights survive on the lowest tier.
    drum = pictured(k, 'IzanaDrum')
    art = Painted(k, 'IzanaDrum')
    white, silver, side, shade, glass = map(lin, (0xFAFCFF, 0xCEDDE7, 0xA0B3C5, 0x677887, 0x243B51))

    def dome(at, z, radius, crowned=False):
        last = None
        for j in range(10):
            angle = j * math.pi / 18
            r = radius * math.cos(angle)
            ring = [at(r * math.cos(i * math.pi / 12), r * math.sin(i * math.pi / 12),
                       z + radius * math.sin(angle)) for i in range(24)]
            if last:
                for i in range(24):
                    n = (i + 1) % 24
                    light = .45 + .47 * math.cos((i - 10) * math.pi / 12) * math.cos(angle)
                    colour = tuple(a + light * (b - a) for a, b in zip(side, white))
                    if not crowned and i in (10, 13):
                        colour = shade if j < 8 else side
                    art.face((last[i], last[n], ring[n], ring[i]), (colour,) * 4)
            last = ring

    def deck(at, h, z, radius):
        art.tube(at(0, 0, z - .33), radius, radius, .31, shade, side, 24, cap=white)
        for i in range(12):
            a = i * math.pi / 6
            p = at(radius * math.cos(a), radius * math.sin(a), z)
            art.box(p, (.09, .09, .71), h, side)
            art.box(at(radius * math.cos(a), radius * math.sin(a), z + .71),
                    (radius * .54, .09, .1), h + a + math.pi / 2, white)

    # Close the low drums with a ribbed rotating shell. Include the broader
    # GREGOR building with its smaller folding enclosure at the far end.
    for d, v, r, rise in ((13230, -17, 3.9, 4.1), (13251, -28, 4.8, 6.4),
                          (13267, -20, 3.5, 6.8), (13299, -30, 7.8, 16.4)):
        at, h = site(k, d, v)
        base = ground(d, v) - elevation(d)
        z = base + rise
        art.tube(at(0, 0, base - 4), r, r, rise + 4, side, white, 24, cap=white)
        art.tube(at(0, 0, z - .31), r * 1.03, r * 1.03, .29, shade, silver, 24)
        art.box(at(r, -r * .32, base - 2.8), (r * 1.9, r * 1.25, rise * .62 + 2.8), h, silver)
        for i in range(6):
            a = 1.35 + i * .41
            art.box(at(r * math.cos(a), r * math.sin(a), z - 1.95),
                    (.85, .18, .67), h + a + math.pi / 2, glass)
        if r > 7:
            deck(at, h, z, r * 1.04)
            art.tube(at(0, 0, z), 4.7, 4.7, 1.3, side, white, 20)
            dome(at, z + 1.3, 4.7)
        else:
            dome(at, z, r)

    # VTT is the tallest. Its square tower steps up from the laboratory.
    at, h = site(k, 13282, -57)
    floor = ground(13282, -57) - elevation(13282)
    for width, top in ((21, 5.1), (16, 7.8), (10, 28.8)):
        art.box(at(0, 0, floor - 4), (width, width * .96, top + 4), h, silver)
        art.box(at(-width / 2, 0, floor - 4), (.09, width * .94, top + 4), h, white)
    art.box(at(-3, 3, floor), (7, 7.6, 18.7), h, white)
    for i in range(9):
        art.box(at(-5.1, -3.4, floor + 8.85 + i * 2.3), (.11, .82, 1.14), h, glass)
    for y in (-8, -5, -2, 1, 4, 7):
        art.box(at(-10.6, y, floor + 2.1), (.1, 1.08, .91), h, glass)
    for step, width, tint in ((28.65, 11.3, shade), (29.07, 12.2, white), (29.51, 8.2, side)):
        art.box(at(0, 0, floor + step), (width, width, .44), h, tint)
    art.box(at(0, 0, floor + 29.94), (7, 6, 1.84), h, white)
    art.box(at(0, 0, floor + 31), (.27, .27, 3.16), h, shade)
    art.box(at(0, 0, floor + 33.7), (.27, 3.4, .18), h, white)

    # The sealed THEMIS cap rotates at 45 degrees. Its access shaft is set
    # behind the round tower and the gallery projects past the drum.
    at, h = site(k, 13290, -91)
    z = ground(13290, -91) - elevation(13290) + 22.5
    art.tube(at(0, 0, z - 30), 5.2, 5.2, 30, side, white, 24, cap=white)
    art.box(at(1, -5.6, z - 30), (5, 4, 29.2), h, silver)
    for i in range(6):
        art.box(at(-1.57, -6.2, z - 3.3 - i * 2.7), (.15, .92, 1.45), h, glass)
    deck(at, h, z, 6)
    art.tube(at(0, 0, z), 4.5, 4.5, 2, side, white, 24)
    dome(at, z + 2, 4.5, True)
    # Oblique joint between the revolving silver cover and its circular hatch.
    ring = [at(-2.14 + 2.31 * math.cos(i * math.pi / 12), 3.27 * math.sin(i * math.pi / 12),
               z + 4.14 + 2.31 * math.cos(i * math.pi / 12)) for i in range(24)]
    for j in range(24):
        beam(art, ring[j], ring[(j + 1) % 24], .12, shade)


    # The course atlas exporter expects UVs on all location-specific materials.
    drum.uvs = [(0, 0)] * len(drum.verts)


def cableway(k, art):
    # Match the carrier wire to the two endpoints read by LasCanadas.
    plinth, iron, cable, light = map(lin, (0x8F523B, 0x5D6772, 0x23222B, 0xBAC7CF))
    supports = ((10511, 35, 18.5), (10685, 41, 42.5))
    for d, v, top in supports:
        at, h = site(k, d, v + 3.4)
        base = ground(d, v + 3.4) - elevation(d)
        feet = max(base + 2.8, 2)
        levels = [(feet + (top - feet - 1) * t / 5, 2.45 - .29 * t) for t in range(6)]
        for sx, sy in ((-1, -1), (-1, 1), (1, 1), (1, -1)):
            art.box(at(sx * 2.45, sy * 2.45, base - 4), (1.53, 1.53, feet - base + 4), h, plinth)
            beam(art, at(sx * 2.45, sy * 2.45, feet), at(sx, sy, top - 1), .28, iron)
            for (z, r), (z2, r2) in zip(levels, levels[1:]):
                nx, ny = sy, -sx
                a = at(sx * r, sy * r, z)
                b = at(nx * r, ny * r, z)
                beam(art, a, b, .15, iron)
                beam(art, a, at(nx * r2, ny * r2, z2), .12, light)
                beam(art, b, at(sx * r2, sy * r2, z2), .11, iron)
        art.box(at(0, 0, top - 1), (2.88, 8.31, .53), h, iron)
        for side in (-1, 1):
            beam(art, at(0, 0, top - 3), at(0, side * 3.2, top - 1), .2, iron)
            art.box(at(0, side * 3.4, top - .49), (4, .64, .6), h, cable)
            art.box(at(0, side * 3.4, top + .12), (3, .72, .22), h, light)
    for offset in (-.16, .16, 6.64, 6.96):
        a, b = [k.road.pos(d, v + offset, z) for d, v, z in supports]
        beam(art, a, b, .089, cable)


def roadside(k, art):
    for j, d in enumerate(range(-40, 13560, 9)):
        at, h = site(k, d)
        for v in (-4, -.02, 4):
            end = 4.5 if abs(v) > 1 else .34
            points = [k.road.pos(d + u, v + t, .062)
                      for u, t in ((-4.5, -.068), (end, -.068), (end, .068), (-4.5, .068))]
            art.face(points, (lin(0xECEAE1),) * 4)
        if (j % 5 < 4 and 1800 < d < 2190) or (j % 9 < 4 and 6600 < d < 7200):
            for i in range(4):
                art.box(at(i * 2.23 - 3.3, 5.08, .02), (2.18, .62, .56 + .12 * (i % 2)),
                        h, lin(0x514942))


def retamar(k, plant):
    rng = k.rng
    # The shrub belt collects in hollows. Keep the youngest lava largely bare
    # and let the broken masses of broom overlap on the older shoulders.
    for d in range(1730, 13570, 8):
        for side in (-1, 1):
            if side < 0 and 4915 < d < 5540:
                continue
            bed = .62 + .35 * math.sin(d / 29 + side * 3)
            if 2310 < d < 3250 and side > 0:
                continue
            if 9750 < d < 11270:
                bed *= .78
            for start, width in ((6.45, 5), (12, 19), (32, 42)):
                if rng.random() > bed:
                    continue
                centre = start + width * rng.random()
                colour = rng.choice((0xBBC3AF, 0x84967D, 0xE3DABA, 0x96A078, 0xB7B5AE, 0xFAD561))
                scale = rng.uniform(.66, 1.76)
                for _ in range(rng.randrange(2, 6)):
                    m = d + rng.uniform(-2.6, 3)
                    v = side * (centre + rng.uniform(-.72, 1.59))
                    z = ground(m, v)
                    x, y, _ = k.road.pos(m, v)
                    h = rng.uniform(.69, 1.21) * scale
                    plant(x, y, z - .14 - h * .14, h * 1.52, h * 1.16, 3, rng.random() * math.pi, colour)
    # A few strong flower silhouettes stand close to the rider. The rest
    # appear in small, uneven groups with gaps between them.
    pairs = [(5322, 6.36), (5325, 7.4), (5333, -5.99), (7944, 6.12), (7954, -7.2),
             (10489, 6.41), (10491, 7.36), (10495, -6.01), (10498, -7.12),
             (10508, 8.35), (10531, -6.81), (13203, -6.25)]
    for m in range(3530, 13110, 73):
        side = 1 if 4900 < m < 5600 else rng.choice((-1, 1))
        pairs.extend((m + j * 1.57, side * rng.uniform(6, 13)) for j in range(rng.randint(1, 3)))
    for m, v in pairs:
        x, y, _ = k.road.pos(m, v)
        height = rng.uniform(2.15, 3.04)
        plant(x, y, ground(m, v) - .15, 1.08, height, 2, m)


def lava_fields(k, flow):
    rng = k.rng

    def clinker(d, v, scale, stretch):
        x, y, _ = k.road.pos(d, v)
        z = ground(d, v)
        last = None
        for size, rise in ((1, -.8), (.92, .12), (.58, .44), (0, .69)):
            ring = []
            for i in range(6):
                a = i * math.pi / 3 + d
                r = size * scale * (1 + .17 * math.cos(a * 2.7))
                ring.append((x + r * math.cos(a) * stretch, y + r * math.sin(a),
                             z + scale * (rise + size * .22 * math.cos(a * 3.5))))
            if last:
                for i in range(6):
                    j = (i + 1) % 6
                    pts = (last[i], last[j], ring[j], ring[i])
                    picture(flow, pts, [(u * .27 + w * .13, h * .16 + w * .21) for u, w, h in pts])
            last = ring

    # Young lava in the foreground of the plain is markedly darker than its
    # pale sediment floor. Break the front into low talus and high split ribs.
    for start, side, offset in ((6900, 1, 26), (8980, -1, 19), (9510, 1, 28),
                                (10330, 1, 27), (10412, -1, 34), (11440, -1, 21)):
        for i in range(62):
            d = start + i * 4
            wave = math.sin(d / 38)
            for j in range(3):
                v = side * (offset + j * 11 + 9 * wave + rng.uniform(-1.4, 1.4))
                r = rng.uniform(2.1, 4.75) + 1.15 * j
                clinker(d, v, r, 1.51)

    for d in range(1730, 13550, 29):
        side = rng.choice((-1, 1))
        if 2310 < d < 3250 and side > 0:
            continue
        offset = rng.uniform(7.4, 21)
        for _ in range(3):
            clinker(d + rng.uniform(-2, 2), side * (offset + rng.uniform(-.57, 1.2)),
                    rng.uniform(.46, 1.73), 1.33)


def caldera(k, stone):
    # The Guajara wall has a sloping apron, a pale seam, then a vertical,
    # broken basalt lip. One uneven crest sits behind the lodge and the plain.
    for start, count in ((7530, 92), (9910, 129), (12160, 95)):
        last = None
        for i in range(count):
            d = start + i * 11
            ramp = min(1, i / 8, (count - i - 1) / 9)
            top = 86 + 16 * math.sin(d / 73) + 10 * math.cos(d / 34) + 6 * math.sin(d / 15)
            cap = .91 if math.cos(d / 8) < .26 else 1.02
            row = []
            for offset, level in ((88, -.25), (141, .34), (171, .57), (176, .61),
                                  (186, .7), (189, .94 * cap), (202, cap), (262, 0)):
                x, y, z = k.road.pos(d, -92)
                row.append((x, y + 92 - offset - 6 * math.sin(d / 11), z + top * level * ramp - 8))
            if last:
                for j, tint in enumerate((0x8B705B, 0x957965, 0xCDA47B, 0x836859,
                                          0x493A3A, 0x826354, 0x624F4B)):
                    base = lin(tint)
                    shade = .77 + .22 * math.cos(i * 4.76 + j * .42)
                    c = tuple(v * shade for v in base[:3]) + (1,)
                    tuff(stone, (last[j], row[j], row[j + 1], last[j + 1]), (c,) * 4)
            last = row


def scenery(k):
    art = Painted(k)
    plants = pictured(k, 'CanaryPlants')
    flowers = pictured(k, 'Tajinaste')
    stone = pictured(k, 'RoqueTuff')

    def plant(x, y, z, width, height, idx, angle, colour=0xFFFFFF):
        u = idx * .25
        mesh = plants if idx < 2 else flowers
        tint = lin(colour)
        foot = tuple(c * .31 for c in tint[:3]) + (1,)
        for a in (angle, angle + math.pi / 2):
            dx, dy = width * .5 * math.cos(a), width * .5 * math.sin(a)
            picture(mesh, [(x - dx, y - dy, z), (x + dx, y + dy, z),
                           (x + dx, y + dy, z + height), (x - dx, y - dy, z + height)],
                    ((u + .002, 0), (u + .248, 0), (u + .248, 1), (u + .002, 1)))
            if idx >= 2:
                mesh.colours[-4:] = (foot, foot, tint, tint)

    roadside(k, art)
    pine_road(k, art, plant)
    cloud_bank(k, art, pictured(k, 'TradeHorizon'), pictured(k, 'CloudSea'))
    la_tarta(k, stone)
    roques_de_garcia(k, stone)
    canadas_lodge(k, art, stone)
    caldera(k, stone)
    retamar(k, plant)
    lava_fields(k, pictured(k, 'FrozenLava'))
    cableway(k, art)
    observatory(k)
    rim = pictured(k, 'PicoTeide')
    # The cone is fixed beyond the route, so the changing foreground travels against one summit.
    # Lower the far edges of the summit into the surrounding caldera.
    for u, v in zip((0, .18, .86), (.18, .86, 1)):
        pts = [(20500, -6600 + t * 12800, z - (1370 if t in (0, 1) else 0))
               for t, z in ((u, 1850), (v, 1850), (v, 5520), (u, 5520))]
        picture(rim, pts, ((u, 0), (v, 0), (v, 1), (u, 1)))
    return {'efforts':0}

THEME={'lay':route,'road_builder':road,'land_builder':land,'road_half_width':4.25,'terrain':{'sea':False},'land':{'mid':0x90806C},'sky':[0x7DCBF7,0x219AF2,0x0663CF,0x124EB1,0x203F96],'haze':0x82C1E0,'light':[0xFFF1CE,1.64],'fill':[0xBFD9EA,0x947C69],'sun_altitude':.93,'sun_azimuth':-.82}
