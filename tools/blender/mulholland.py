"""Golden-hour ridge ride on Mulholland Drive, with the Valley and the LA basin below."""
import math
from bondi import beam, words
from iten_landmarks import picture,pictured,site
from worldkit import Painted,lin,smooth
UV=((0,0),(1,0),(1,1),(0,1))


def route(course,theme,bc):
    stages=bc.stages(course['plan']);length=stages[-1]['to'];mean=sum((s['to']-s['from'])*s['level'] for s in stages)/length
    def height(d):
        d=max(0,min(length,d));stage=sum((s['level']-mean)*max(0,min(d,s['to'])-s['from']) for s in stages)
        return 291+30*math.sin(d/790)+21*math.sin(d/487)+17*math.sin(d/2440)+stage*.0021
    def heading(d):return -math.radians(35)*math.sin(d/70)*math.cos(d/189+1)
    rows=[];x=y=0
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;h=heading(d);z=height(d)
        rows.append(dict(d=d,x=x,y=y,z=z,h=h,k=heading(d+.5)-heading(d-.5),g=100*(height(d+bc.STEP)-z)/bc.STEP))
        h=heading(d+bc.STEP*.5);x+=bc.STEP*math.cos(h);y+=bc.STEP*math.sin(h)
    return rows,stages,length,mean,.05


def road(r, st, length, col, bc):
    b = bc.Builder('RidgePavement', 'terrain')
    b.colours = []
    # Share vertices across the edges of the markings. Raising narrow bands
    # by millimetres lets compression bury fragments of yellow in the asphalt.
    strips = (
        (-5.6, -4.27, 0xCEA97A), (-4.27, -4.12, 0x504D49),
        (-4.12, -4.025, 0xE9E1CF), (-4.025,-.183,0x504D49),
        (-.183, -.055, 0xFFB72C), (-.055,.055,0x504D49), (.055,.183,0xFFB72C),
        (.183,4.025,0x504D49), (4.025, 4.12, 0xE9E1CF),
        (4.12,4.27,0x504D49), (4.27,5.6,0xCEA97A),
    )
    # Broken shade follows the long axis of the late-afternoon sun.
    def colour(i, side, tone):
        d = r.s[i]['d'] + side*1.3
        shade = .5 + .34*math.sin(d*.24) + .23*math.sin(d*.447)
        amount = 1 - .33 * smooth(.41,.98,shade)
        return tuple(value*amount for value in tone[:3]) + (1,)
    for i,p in enumerate(r.s[:-1]):
        for a,e,c in strips:
            z = 0
            tone = lin(c)
            b.quad(r.at(i,a,z),r.at(i+1,a,z),r.at(i+1,e,z),r.at(i,e,z))
            b.colours.extend((colour(i,a,tone),colour(i+1,a,tone),
                              colour(i+1,e,tone),colour(i,e,tone)))
    b.build(col)
    # Adjacent compressed chunks quantise their shared row independently.
    # Dark subgrade closes the hairline between rows against the bright sky.
    base = bc.Builder('RidgePavement', 'terrain')
    base.colours = []
    for i in range(len(r.s)-1):
        base.quad(r.at(i,-5.44,-.084),r.at(i+1,-5.44,-.084),
                  r.at(i+1,5.44,-.084),r.at(i,5.44,-.084))
        base.colours.extend((lin(0x423932),)*4)
    base.build(col)


# Each turnout opens on only one side. The opposite cut remains visible on the return.
def vista(d, side):
    stops = (2630, 8270, 16420) if side > 0 else (12060,)
    return max(1 - smooth(84, 240, abs(d - at)) for at in stops)


HOUSES = (410, 1480, 2810, 4150, 6090, 9205, 10710, 13040, 14400, 15870)


def shelf(d, offset):
    """Height above the centre line. Leave a compacted verge next to the asphalt."""
    a = abs(offset)
    side = 1 if offset > 0 else -1
    cut = side * (math.sin(d / 94) + .56 * math.sin(d / 51 + .6))
    homes = (1 - smooth(79, 140, abs(d - 5220))) if side < 0 else 0
    if side < 0:
        for home in HOUSES:
            if abs(d-home)<76:
                homes=max(homes,1-smooth(26,76,abs(d-home)))
                break
    opening = max(vista(d, side), homes)
    bank = smooth(-.2, .65, cut) * (1 - opening)
    fall = max(0, a - 6) * (.39 + .075 * math.sin(d / 71))
    rise = 6.8 * smooth(6, 13, a) + 3.2 * smooth(13, 29, a)
    ledge = bank * rise - (1 - bank) * fall
    folds = math.sin(d / 47 + a / 41) + .54 * math.sin(d / 37 - a / 27)
    spur = 1 + 9 * folds + 18 * math.cos(d / 134 + a / 76)
    mass = 7 + 15 * math.sin(d / 122 - a / 87) + 6 * folds
    far = mass * (1 - opening) - 62 * opening
    rim = 15 + 11 * math.cos(d / 94) + 5 * folds
    valley = ledge + (spur - ledge) * smooth(27, 90, a) * (1 - opening)
    valley += (far - valley) * smooth(76, 170, a)
    valley += (rim - valley) * smooth(255, 460, a)
    return valley + smooth(7, 24, a) * folds * 1.8 - .12


def land(r, col, theme, bc):
    b = bc.Builder('Folded ridges', 'terrain')
    b.colours = []
    offsets = (5.36, 6, 8, 12, 19, 28, 44, 66, 98, 141, 202, 272, 354, 458, 650)
    dry, green, mauve = lin(0xD2A365), lin(0x61683C), lin(0x90808C)
    def point(i, side, a):
        p = r.s[i]
        x, y, z = r.at(i, a * side)
        # Across the distant hills run in world space so the road's curves
        # cannot fold the blanket of terrain over itself.
        blend = smooth(22, 96, a)
        x += (p['x'] - x) * blend
        y += (p['y'] + side * a - y) * blend
        dz = shelf(p['d'], side*a)
        t = .43 + .26 * math.sin(y / 21 + x / 15) + .22 * math.sin(y / 6 - x / 11)
        brush = bc.mix(dry, green, t)
        shadow = 1 + .17 * math.sin(y / 17 + x / 31)
        c = tuple(v * shadow for v in brush[:3]) + (1,)
        return (x, y, z + dz), bc.mix(c, mauve, .78 * smooth(55, 320, a))
    for side in (-1, 1):
        previous = None
        # The narrow verge follows every road sample. Further out use the
        # same vertices for shared ridgelines to avoid cracks at section joins.
        for i in range(len(r.s)):
            row = [point(i, side, a) for a in offsets]
            if previous:
                for j in range(len(row) - 1):
                    face = (previous[j], row[j], row[j+1], previous[j+1])
                    if side < 0:
                        face = face[::-1]
                    b.quad(*(v[0] for v in face))
                    b.colours.extend(v[1] for v in face)
            previous = row
    b.build(col)
    def sample(x, y):
        _, i, _ = r.tree.find((x, y, 0))
        p = r.s[i]
        left = (y - p['y']) * math.cos(p['h']) - (x - p['x']) * math.sin(p['h'])
        return p['z'] + shelf(p['d'], left)
    return None, sample


def sandstone(art, at, u, v, z, w, height, phase):
    # Tilted bedding and different depths on the weathered faces.
    tones = (0x87533C, 0xA86B43, 0xD08E56, 0xAD714D, 0xE1AD6F)
    ring = [(-.62,-.54), (-.19,-.88), (.38,-.71), (.57,-.34),
            (.44,.52), (.24,.84), (-.41,.77), (-.57,.23)]
    south = 1 if v > 0 else -1
    for layer, top in enumerate((-.58, .24, .34, .65, .83, 1)):
        scale = 1 - layer * .055 + .04 * math.cos(phase + layer * 2)
        edge = [at(u + w*x*scale + top*.47, v + south*y*scale*height*.55,
                   z + height*(top + .16*x + .11*y + .03*math.sin(phase + j)))
                for j,(x,y) in enumerate(ring)]
        if layer:
            for j in range(8):
                c = lin(tones[layer-1])
                tone = .84 + .23*math.sin(phase*.31 + j)
                shade = tuple(tone*x for x in c[:3]) + (1,)
                dark = tuple(.73*x for x in shade[:3]) + (1,)
                art.face((base[j-1],base[j],edge[j],edge[j-1]), (dark,dark,shade,shade))
        base = edge
    art.face(edge, (lin(0xEDBB7B),)*len(edge))


def yucca(art, p, size, flower):
    x,y,z = p
    for i in range(23):
        theta = i*2.4
        c,s = math.cos(theta)*size,math.sin(theta)*size
        h = size*(.4 + i*.031)
        r = .98 - i*.031
        colour = lin((0x738459,0x98A071,0x829783)[i % 3])
        left = (x + c*.34*r - s*.053, y + s*.34*r + c*.053, z + .45*h)
        right = (x + c*.34*r + s*.053, y + s*.34*r - c*.053, z + .45*h)
        tip = (x + c*r, y + s*r, z + h)
        art.face((p, left, tip, right), (lin(0x3C4732),colour,lin(0xEAD78E),colour))
    if flower:
        art.tube(p,.034,.018,2.7*size,lin(0x8C6732),lin(0xCDAB53),6)
        for i in range(15):
            radius = (.185 - .007*i)*size
            q = (x+radius*.67*math.cos(i*2.4),y+radius*.67*math.sin(i*2.4),z+(1.55+i*.085)*size)
            art.tube(q,radius*.65,.03,.33*size,lin(0xDCAD6A),lin(0xFFF6D2),5,lin(0xFFF6D2))


def overlook(k, art, plate):
    # Frame the skyline in the tangent of the approach, independent of the
    # tighter bend downstream. Hide the lower margin behind a real spur.
    at, h = site(k, 2630)
    def city(x, y, z):
        return at(.955*x + .297*y, -.297*x + .955*y, z)
    picture(plate, (city(-166,173,-64), city(166,173,-64),
                    city(166,173,20), city(-166,173,20)), UV)
    # Lower canyon with two curving carriageways and cast concrete piers.
    for lane in (-1, 1):
        for i in range(-7,37):
            x = -64 + i*4
            y = 65 + 16*math.sin(i*.212) + lane*3.45
            z = -11 + 1.38*math.sin(i*.14)
            if i > -7:
                beam(art, prev, city(x,y,z),5.2,.98,lin(0x988475))
                beam(art, edge, city(x,y+lane*2.35,z+.71),.18,.51,lin(0xF2DEBA))
                beam(art, line, city(x,y,z+.52),.16,.04,lin(0xF6EDD1))
            if i % 3 == 0:
                art.tube(city(x,y,z-31),.67,.84,30.9,lin(0x694F46),lin(0xAD8F74),7)
            prev = city(x,y,z)
            edge = city(x,y+lane*2.35,z+.71)
            line = city(x,y,z+.52)
    # The two ends meet the flanks of the canyon beyond the visible traffic.
    for side in (-1,1):
        a = lambda u,v,z: city(u,v+69,z-39)
        for i in range(6):
            sandstone(art,a,-6+side*(79+5*i),1.9,0,31,32+3*math.cos(i),i)
    for i in range(28):
        x = -135 + 10*i
        height = 21 + 4*math.cos(i*.6) + 4*math.sin(i*.29)
        a = lambda u,v,z: city(u,v+107,z-51)
        sandstone(art,a,x,2,0,24,height,i*.37)
    # Animal on a ledge close enough to read the muzzle against the basin.
    perch,_ = site(k, 2634, 8.95)
    sandstone(art,perch,-.17,.1,-2.68,4,2.4,2)
    art.tube(perch(0,0,-2),1.85,1.39,2.36,lin(0x744935),lin(0xBD875C),9,lin(0xE2AC72))


def street_blade(k, art):
    # Slim reflective white strokes on a cobalt street blade.
    at,h = site(k, 89, -5.81)
    def local(y,z,x=0):
        return at(-.38*y + .925*x, .925*y + .38*x,z)
    silver,ink = lin(0xD1D1CB),lin(0x225CAB)
    art.tube(at(0,0,-1.2),.072,.057,4.47,lin(0x656671),silver,9,silver)
    art.box(local(0,2.442),(.128,3.76,.761),h+.39,silver)
    art.box(local(0,2.473,-.062),(.038,3.7,.699),h+.39,ink)
    for label,offset,tag,w in (("MULHOLLAND",.233,.468,3.025),("DR",-1.505,.269,.429)):
        anchor = local(offset,2.604 if offset > 0 else 2.764,-.097)
        words(art,label,anchor,(math.sin(h+.39),-math.cos(h+.39),0),
              (0,0,1.32),tag,w,0xFFFBE7)


def sage(art,p,r):
    """Tight grey-green leaves with a dry halo of twig tips."""
    for j in range(5):
        x = p[0] + .47*r*math.cos(j*2.4)
        y = p[1] + .47*r*math.sin(j*2.4)
        z = p[2] - .09*r
        size = r*(.39+.08*math.cos(j*1.95))
        top = r*(.52+.237*math.sin(j*2.37))
        shade = lin(0x343B22)
        c = lin((0x828348,0x8B955E,0x808458,0x9A9857,0x92984C)[j])
        art.tube((x,y,z),size*.72, size,top*.65,shade,c,6)
        art.tube((x,y,z+top*.65),size, size*.31,top*.35,c,lin(0xB9AB6C),6,c)
        for n in range(4):
            angle = n*2.4 + j*2
            a=(x,y,z+top*.49)
            b=(x+size*math.cos(angle),y+size*math.sin(angle),z+top*(1+.3*math.sin(angle)))
            beam(art,a,b,.018,.026,lin(0xDABB6B))


def live_oak(k, art, d, offset, size):
    """Low twisting limbs form a broad canopy above the dry hillside."""
    at, _ = site(k, d, offset)
    foot = shelf(d, offset) - .7
    def point(x,y,z):
        return at(x*size, y*size, foot + z*size)
    bark = lin(0x584835)
    beam(art, point(0,0,0), point(.14,.06,2.65), size*.49, size*.43, bark)
    for i in range(5):
        a = i*2.4 + d
        x, y = math.cos(a), math.sin(a)
        joint = point(x*1.13, y*1.13, 2.42+.29*i)
        beam(art, point(.11,.045,1.92+.12*i), joint, .26*size, .227*size, bark)
        for j in range(3):
            b = a + (j-1)*.6
            r = 2.4 - .32*(j%2) - .21*i
            u, v = math.cos(b)*r, math.sin(b)*r
            h = 3.42 + .325*i + .24*math.sin(i*4+j)
            beam(art, joint,point(u,v,h), .127*size,.104*size,bark)
            for n in range(4):
                q = i*5 + j*13 + n*2.4
                tx = u + .74*math.cos(q)
                ty = v + .74*math.sin(q)
                tz = h - .27 + .263*math.sin(q*.37)
                r0 = size*(.665 + .23*math.cos(q*3))
                leaf = lin((0x556231,0x606C37,0x697433,0x71793C)[(i+n+j)%4])
                crown = lin((0x949242,0xA1A253,0x969754)[(i+j)%3])
                art.tube(point(tx,ty,tz),r0*.54,r0,.64*size,lin(0x333D24),leaf,6)
                art.tube(point(tx,ty,tz+.64),r0,r0*.46,.53*size,leaf,crown,6,crown)


def cuts(k, art):
    street_blade(k, art)
    for d,off,size in ((99,-10.25,1.54),(107,-16.77,1.64),(118,-13.42,1.39),
                       (104,15,1.32),(2667,13,1.35),(2662,-10,1.18)):
        live_oak(k, art, d,off,size)
    for d in range(76, 137, 3):
        off = -5.29
        road = k.road.pos
        beam(art,road(d,off,-.08),road(d,off,.71),.115,.17,lin(0x746357))
        for z in (.54,.69):
            beam(art,road(d,off+.052,z),road(d+3,off+.052,z),.094,.15,lin(0xB7BBC1))
        beam(art,road(d,off+.098,.756),road(d+3,off+.098,.756),.035,.035,lin(0xFFF1CE))
    for i in range(38):
        d=78+i*1.57
        off=6.13 + .47*(1+math.sin(i*1.2))
        sage(art,k.road.pos(d,off,shelf(d,off)-.12),.78+.54*math.cos(i*2.45))
        sage(art,k.road.pos(d,-off,shelf(d,-off)-.025),1.59+.66*math.sin(i))
    for i in range(26):
        d=2621+i*1.46
        x=5.99 + .445*math.sin(i*1.2)
        sage(art,k.road.pos(d,x,shelf(d,x)-.09),.74+.49*math.cos(i*2.45))
        if i%2:sage(art,k.road.pos(d+6,-x,shelf(d+6,-x)-.09),1.19)

    # Scatter gold seed heads through the sage, clustered around the verge.
    for d0, side in ((78,-1), (83,1), (2618,1), (2633,-1)):
        for i in range(60):
            d = d0 + .51*i
            off = side*(5.782 + .379*math.cos(i*2.43))
            at,_ = site(k,d,off)
            z = shelf(d,off) - .055
            for j in range(3):
                l = .18 + .115*math.sin(j*1.13+i*.87)
                base = at(0,0,z)
                end = at(.08*j-.09,.081*j,l+z)
                beam(art,base,end,.018,.023,lin(0x9F8B4C))
                beam(art,end,at(.13*j-.115,.131*j,l+z+.096),.029,.035,lin(0xF6D88D))

    for d in range(-24, 17140, 35):
        if max(vista(d, 1), vista(d,-1)) > .2:
            continue
        side = 1 if math.sin(d / 94) + .56*math.sin(d / 51 + .6) > 0 else -1
        if side < 0 and (d < 100 or 5080 < d < 5320):
            continue
        a,h = site(k,d)
        if shelf(d,side*10) > 1.4:
            sandstone(art,a,0,side*9.5,0,11,5,d)
        left = side*7.2
        yucca(art, k.road.pos(d,left,shelf(d,left)-.07),.8+.22*math.cos(d),d%70>30)
    for i,d in enumerate((84,90,97,105,113,128,144)):
        a,h = site(k,d)
        sandstone(art,a,0,10.15,-.65,9.94,4+2*math.sin(d),d)
        for j in range(3):
            q = d + j*.94
            off = 7.48 + .28*math.cos(q)
            sandstone(art,a,j*1.75-2,off,shelf(d,off)-.59,
                      1.89 + .59*math.sin(q),1.35+.64*math.cos(q),q)
        left = 6.63
        yucca(art,k.road.pos(d+1.7,left,.27),1.14+.27*math.sin(i),i!=1)
    for d in (2623,2638,2641):
        yucca(art,k.road.pos(d,6.58,shelf(d,6.58)-.075),.91,d!=2638)


def hillside_home(k, art, d, offset, yaw, deck, colour, tall):
    """A glazed pavilion cantilevered over the hillside on steel trestles."""
    base, h = site(k,d,offset)
    c,s = math.cos(yaw),math.sin(yaw)
    def at(u,v,z):
        return base(u*c-v*s,v*c+u*s,z+deck)
    def box(u,v,z,l,w,height,tint):
        art.box(at(u,v,z),(l,w,height),h+yaw,lin(tint))
    steel, shade, wood, white = 0x343940, 0x252B30, 0xAA5937, 0xFCE9BB
    for x in (-6.66,0,6.66):
        for y in (-3.95,3.95):
            box(x,y,-16,.62,.62,9.6,0xA89B85)
            box(x,y,-6.46,.41,.36,6.49,steel)
            box(x,y,-.61,.54,.47,.35,shade)
            beam(art,at(x,y,-5.54),at(x,y*.24,-.36),.26,.29,lin(steel))
            if x:
                beam(art,at(x,y,-5.18),at(x*.38,y,-.26),.22,.29,lin(steel))
        box(x,0,-.45,.38,11.96,.32,shade)
    box(0,0,-.22,18.16,12.76,.51,colour)
    box(0,0,.284,18,12.67,.09,0xD0B290)
    # Recess the windows behind a continuous roof. Vary the reflected
    # mountain and sky tones on either side of the glazed corner.
    def pavilion(x,z,length):
        box(x,-.91,z,length,7.7,3.39,shade)
        box(x+.09,-.96,z+3.19,length+2.4,9.8,.17,wood)
        box(x+.09,-.96,z+3.33,length+2.65,10.05,.21,steel)
        box(x+.09,-.96,z+3.52,length+2.78,10.18,.195,colour)
        box(x+.14,-.96,z+3.7,length+2.56,10.02,.094,0xDAB994)
        for j in range(round(length/2)):
            u=x-length/2+1+2*j
            tone=(0x477076,0xA55F3A,0x426571,0x617973,0x37606C,0x395965,0x426268)[j%7]
            box(u,2.968,z+.19,1.91,.04,2.85,tone)
            box(u,3.005,z+2.53,1.92,.04,.51,0xA1AF9C if j%7 != 1 else 0xD78B47)
            box(u-.962,3.03,z,.12,.12,3.2,steel)
            box(u,3.019,z+2.51,1.98,.085,.054,steel)
        for a in (-1,1):
            u=x+a*length*.5
            for j in range(5):
                v=-4+1.54*j
                box(u+.02*a,v,z+.16,.055,1.48,2.95,(0x446273,0x62868C,0x9B633F)[(j+1)%3])
                box(u+.09*a,v-.689,z,.12,.131,3.24,steel)
                box(u+.087*a,v,z+2.52,.05,1.51,.074,steel)
            box(u+.17*a,-.8,z,.39,.6,3.21,white)
            box(u+.04*a,2.94,z,.14,.2,3.23,steel)
        # Cedar louvres shade part of the front room.
        for j in range(12):
            box(x+.24*length+j*.218,3.12,z,.104,.385,3.21,wood)
    pavilion(0,.37,14)
    if tall:
        pavilion(2,4.16,8)
    else:
        box(4.78,-2.74,4.16,2.39,1.24,1.46,0xAF714A)
    # Terrace, handrail and planters.
    for y in (-5.73,6.03):
        for z in (.73,1.09,1.365):
            if y < 0:
                box(0,y,z,17.68,.051,.048,steel)
            else:
                for side in (-1,1):
                    box(side*5.19,y,z,7.29,.051,.048,steel)
        for i in range(-4,5):
            if i or y<0:
                box(i*2.21,y,.352,.09,.09,1.07,steel)
    for side in (-1,1):
        box(side*8.86,.15,1.36,.095,11.78,.088,steel)
        for j in range(5):
            box(side*8.86,-4.76+j*2.4,.352,.076,.076,1.045,steel)
        box(side*6,5,.39,3.33,1.14,.46,wood)
        for j in range(3):
            yucca(art,at(side*6+j-1,5,.79),.54+.08*j,False)
    # Footbridge across the slope to the gravel shoulder.
    end = (-offset-5.06)/c
    step = (end-6.1)/13
    rise = (.37+deck+.059)/13
    for i in range(14):
        box(0,6.1+step*i,.192-i*rise,3.01,step+.018,.202,0xDFB878)
    for j in (-1,1):
        beam(art,at(1.49*j,6.1,1.36),at(1.49*j,end,1.36-13*rise),.086,.086,lin(steel))
        for i in range(0,14,3):
            box(1.49*j,6.1+step*i,.246-i*rise,.104,.104,1.139,steel)


def houses(k,art):
    for d,off,yaw,level,colour,tall in (
            (5205,-16.26,.19,.64,0xFFF0D2,False),
            (5234,-17,-.12,.44,0xF1D8AD,True),
            (5267,-17,.106,.467,0xCB8767,False)):
        hillside_home(k,art,d,off,yaw,level,colour,tall)
    for i,d in enumerate(HOUSES):
        hillside_home(k,art,d,-16.2,-.15+.27*math.sin(i),.31,
                      (0xFEEACD,0xC38D59,0xBFAC9E)[i%3],i%4==1)
    for d in (5194,5219,5248):
        live_oak(k,art,d,-22.5,1.17)
    for d in (5204, 5237, 5265):
        # A post box at one side of the stairs, recessed from traffic.
        a,h=site(k,d+2,-5.86)
        art.box(a(0,0,-.48),(.16,.16,1.59),h,lin(0x684632))
        art.box(a(0,0,1.079),(.45,.628,.37),h,lin(0x605E59))
        art.box(a(-.224,.051,1.38),(.052,.095,.23),h,lin(0xBA4125))
        art.box(a(-.217,.119,1.603),(.045,.207,.109),h,lin(0xD03E29))
        for i in (-2,-1,0,1,2):
            left = 6.84 + math.cos(i*.74)
            pos=d+i*2.4
            sage(art,k.road.pos(pos,left,shelf(pos,left)-.015),.95+.26*math.sin(d+i))
    for i in range(33):
        d = 5188+2.39*i
        left = -6.57-.43*math.sin(i*.73)
        if min(abs(d-station) for station in (5203,5235,5266)) > 2:
            sage(art,k.road.pos(d,left,shelf(d,left)-.013),1.14+.31*math.cos(i*2.4))
        if i%5==0:
            yucca(art,k.road.pos(d,6.9,shelf(d,6.9)-.09),1.26,i%10==0)
    for i in range(13):
        d=5187+1.18*i
        for side in (-1,1):
            left=side*(5.965+.312*math.cos(i*.33))
            sage(art,k.road.pos(d,left,shelf(d,left)-.024),.93+.57*math.cos(i*1.86))
        if i==4 or i==8:
            yucca(art,k.road.pos(d,-6.87,shelf(d,-6.87)-.073),1.28,False)


def lee(k, art, slope, letters):
    """Perspective on Mount Lee from the Griffith side of the ridge."""
    at, h = site(k,8272)
    theta=.69
    c,s=math.cos(theta),math.sin(theta)
    def city(x,y,z):
        return at((143+y)*c + x*s, (143+y)*s - x*c,z)
    def ground(x,y):
        crown = 28 - .0024*x*x + 1.31*math.sin(x*.143)
        shoulder = 2.94*math.cos(.22*x+.068*y) + 1.87*math.sin(.31*x-.16*y)
        bank = smooth(-18,-58,y)
        return crown + (shoulder-2.9)*bank - (abs(y-26)*.444 + max(0,-y-12)*.436)
    def pt(x,y,dz=0):
        return city(x,y,ground(x,y)+dz)
    # A darker folded spur behind the centre. The old hill art wraps around
    # the foot of the peak and yields to three-dimensional crags at the top.
    for i in range(29):
        x = -108+i*7.45
        a = lambda u,v,z: city(u,v+32,z-62)
        sandstone(art,a,x,1.4,0,23,56+6*math.cos(i*.57),i)
    soil = lin(0xB28756)
    brush = lin(0x47472B)
    for i in range(47):
        x = -115 + 5*i
        row=[]
        for j in range(21):
            y = -89 + 7.3*j + max(0,x-30)*.95*(1-smooth(0,19,j))
            f = .56 + .22*math.cos(x*.36+y*.062) + .20*math.sin(y*.27+x*.095)
            rgb = tuple(a*f+b*(1-f) for a,b in zip(soil,brush))
            row.append((pt(x,y),rgb))
        if i:
            for j in range(1,len(row)):
                face = (prev[j-1],row[j-1],row[j],prev[j])
                art.face([q[0] for q in face],[q[1] for q in face])
        prev = row
    # Break up the ridge with the local scrub texture on the near face.
    # Map only the lower reaches. The summit masts are separate geometry.
    for i in range(18):
        x=-81+i*9
        t=i/18
        prev=None
        for j in range(11):
            y=-77+7*j
            edge=[(pt(x+dx,y+max(0,x+dx-30)*.89,1.72),(.15+t*.7+dx/9*.7/18,.064+j*.062))
                  for dx in (0,9)]
            if prev:
                quad=(prev[0],prev[1],edge[1],edge[0])
                picture(slope,tuple(q[0] for q in quad),tuple(q[1] for q in quad))
            prev=edge
    # The wide service track follows the contour below the supports.
    for i in range(57):
        x = -58 + 2*i
        point=pt(x,-14+3*math.cos(x*.107)-x*.036,2.47)
        if i:
            beam(art,prev,point,1.71,.32,lin(0xFAC889))
        prev=point
    for i in range(45):
        x=-66+25*math.cos(i*2.4)+i*.46
        y=-29-29*(.5+.5*math.cos(i*.178))
        sage(art,pt(x,y,1.39),2.45+.95*math.sin(i*1.44))
    for n in range(52):
        x = -72+2.38*n
        y = -21+4.1*math.cos(n*2.44)
        sage(art,pt(x,y,1.52),2.16+1.13*math.cos(n*.75))
    # Nine individually spaced and inclined white panels on steel frames.
    for i,(x,width) in enumerate(zip((-38,-28.5,-20,-11.8,-3.55,6.52,17.5,27.13,37.1),
                                     (8.73,9.22,7.75,7.76,9.07,11.57,9.1,9.28,9.6))):
        y = -1.82 + 1.58*math.sin(i*1.11)
        z = ground(x,y)+.243
        def letter(dx,dz,depth=.39):
            return city(x+dx,y+depth+dx*.043*math.sin(i)+dz*.033,z+dz+.027*dx)
        for dx in (-.19*width,.19*width):
            beam(art,letter(dx,-2),letter(dx,10),.245,.23,lin(0x4A4840))
            beam(art,letter(dx,8.4),pt(x+dx,y+4.55,-.6),.216,.214,lin(0x98806B))
        u=width/2
        picture(letters,(letter(-u,-.73,0),letter(u,-.73,0),letter(u,12.36,0),letter(-u,12.36,0)),
                ((i/9,.124),((i+1)/9,.124),((i+1)/9,.874),(i/9,.874)))
    # A small transmitter building, open steel lattice and two guy wires.
    z=ground(24,26)
    art.box(city(24,26,z-2.1),(8,5.2,5.1),h+theta,lin(0xB7ADA4))
    for n,(x,size) in enumerate(((23,1),(34,.57),(15,.47))):
        def mast(dx,hh):
            return city(x+size*dx,26,z+hh*size)
        for j in range(8):
            r=1.86-j*.165
            for side in (-1,1):
                a=mast(side*r,j*2.59)
                b=mast(side*(r-.165),(j+1)*2.59)
                item=lin(0xC0B89F if j%2 else 0xA46338)
                beam(art,a,b,.29,.309,item)
                beam(art,a,mast(-side*(r-.165),(j+1)*2.59),.123,.14,lin(0x595552))
            beam(art,mast(r,j*2.59),mast(-r,j*2.59),.24,.25,lin(0x736F6A))
        beam(art,mast(0,17), mast(0,26),.34,.35,lin(0x7D797C))
        if not n:
            for width in (-14,17):
                beam(art,mast(0,16),pt(x+width,24,-.3),.117,.12,lin(0xA6A59F))
    # A quail pauses on a sun-warmed boulder above the fence.
    ledge,_=site(k,8275,6.947)
    sandstone(art,ledge,0,.28,-1.9,2.94,2.31,1.3)
    art.tube(ledge(0,0,-1),1.58,.97,1.96,lin(0x7B513A),lin(0xB3784E),8,lin(0xDEAD7B))
    for i in range(20):
        d=8260+2.13*i
        off=5.78+.29*math.cos(i)
        sage(art,k.road.pos(d,off,shelf(d,off)-.018),1.13+.46*math.sin(i*.94))
        sage(art,k.road.pos(d+7,-off,shelf(d+7,-off)-.025),1.06+.43*math.cos(i))
        if i%4==0:
            yucca(art,k.road.pos(d,-6.26,shelf(d,-6.26)-.11),.9,True)


def scenery(k):
    art=Painted(k);flora=pictured(k,'CanyonPlants');basin=pictured(k,'LosAngelesBasin');valley=pictured(k,'ValleyGrid');letters=pictured(k,'MountLeeLetters');mount=pictured(k,'MountLeeSlope');signs=pictured(k,'MulhollandSigns')
    steel=lin(0xADB3AF);timber=lin(0x896C51);earth=lin(0xB8976A);dark=lin(0x42484A)
    cuts(k, art)
    overlook(k, art, basin)
    houses(k, art)
    lee(k, art, mount, letters)
    def plant(d,off,n,r,high):
        a,h=site(k,d,off);foot=shelf(d,off)-.22
        for angle in (.25,1.78):
            dx=r*math.cos(angle);dy=r*math.sin(angle);u=n/3
            picture(flora,(a(-dx,-dy,foot),a(dx,dy,foot),a(dx,dy,foot+high),a(-dx,-dy,foot+high)),((u+.002,0),(u+1/3-.002,0),(u+1/3-.002,1),(u+.002,1)))
    for d in range(-46,17212,11):
        for side in (-1,1):
            residence = side==-1 and any(abs(d-n)<18 for n in HOUSES)
            if not(residence or (side==-1 and (77 < d < 97 or 5150 < d < 5300)) or (side==1 and (2570<d<2780 or 8120<d<8450 or 16300<d<16630)) or (side==-1 and 11950<d<12270)):
                for j in range(2):plant(d+k.rng.uniform(-4,4),side*k.rng.uniform(7+8*j,13+17*j),2,k.rng.uniform(1.1,2.8),k.rng.uniform(.75,2.65))
                if d%55==-46%55:plant(d,side*k.rng.uniform(9,17),k.rng.choice((0,1)),k.rng.uniform(2.7,4.5),k.rng.uniform(8,14))
        def pole(x):
            return not (5130<x<5320 or 12006<x<12150 or any(abs(x-n)<14 for n in HOUSES))
        if d%44==-46%44 and pole(d):
            a,h=site(k,d,-6.8);e,_=site(k,d+44,-6.8)
            art.tube(a(0,0,-1.6),.21,.13,8.85,timber,timber,9,timber);art.box(a(0,0,6.95),(.16,2.36,.18),h,timber)
            for off in ((-.91,0,.91) if pole(d+44) else ()):
                end=e(0,off,7.18);start=a(0,off,7.18);mid=tuple((v+w)*.5 for v,w in zip(start,end));sag=(mid[0],mid[1],mid[2]-.65)
                beam(art,start,sag,.031,.031,dark);beam(art,sag,end,.031,.031,dark)
        if any(abs(d-n)<130 for n in (8310,12100,16460)) or 2645<d<2702:
            a,h=site(k,d,5.9);e,_=site(k,d+11,5.9)
            art.box(a(0,0,-.19),(.17,.23,1.12),h,steel);beam(art,a(0,0,.73),e(0,0,.73),.17,.23,steel)
    for d,n in ((112,0),(2662,1),(5225,0),(8304,1),(12088,2),(16452,3)):
        a,h=site(k,d,-5.45);art.box(a(0,0,-.05),(.13,.13,1.83),h,steel)
        u=n%2*.5;v=(1-n//2)*.5
        picture(signs,(a(-.12,.62,1.36),a(-.12,-.62,1.36),a(-.12,-.62,2.57),a(-.12,.62,2.57)),((u,v),(u+.5,v),(u+.5,v+.5),(u,v+.5)))
    for d,side,plate in ((12087,-1,valley),(16455,1,basin)):
        a,h=site(k,d+100,side*172)
        picture(plate,(a(-126,side*51,-74),a(126,-side*51,-74),a(126,-side*51,13),a(-126,side*51,13)),UV)
        a,h=site(k,d+6,side*10.2);art.box(a(0,0,-2.6),(25,9.4,2.67),h,earth)
        for u in range(-12,13,3):art.box(a(u,side*4.42,.01),(.15,.15,1.15),h,steel)
        beam(art,a(-12,side*4.42,1.08),a(12,side*4.42,1.08),.105,.105,steel)
        art.tube(a(1,side*3.47,.06),.15,.12,1.43,dark,dark,10,dark);beam(art,a(1,side*3.09,1.48),a(1,side*3.84,1.64),.22,.24,steel)
    return {'efforts':0}


THEME={'lay':route,'land_builder':land,'road_builder':road,'terrain':{'sea':False},'road_half_width':4.27,'land':{'mid':0xAB956B},'sky':[0xF2B27E,0xF2CA97,0xB2CED2,0x88B8DC,0x519EC9],'haze':0xF0B17E,'light':[0xFFDB9B,2.04],'fill':[0xD7DFE5,0xAF9272],'sun_radius':12,'sun_altitude':.26,'sun_azimuth':.62}
