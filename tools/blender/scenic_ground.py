"""Instanced verge plants and outcrops. X faces the path and Y runs along it."""
from math import cos, pi, sin, tau


def offset(at, angle, length, width=0, rise=0):
    x, y, z = at
    c, s = cos(angle), sin(angle)
    return x + c*length - s*width, y + s*length + c*width, z + rise


def band(p, lower, upper, dark, light):
    for i, tip in enumerate(upper):
        p.face([lower[i-1], lower[i], tip, upper[i-1]], [dark, dark, light, light])


def outcrop(p, kind):
    # The same fissures run through successive strata. Keep their angle, vary the
    # overhang of each layer, and leave small pieces of scree around the foot.
    colours = {
        'basalt': (0x26262D, 0x464657, 0x655F61, 0x807975),
        'granite': (0x46474A, 0x696F76, 0x949A99, 0xBFB9AA),
        'sandstone': (0x622D2C, 0xA7492E, 0xD67843, 0xF7BB76),
        'snowrock': (0x263443, 0x505F74, 0x8496AE, 0xB6C5D6),
        'snowbank': (0x627BA4, 0x9BADD2, 0xDAE6F9, 0xFFFDF8),
    }
    low, side, rim, top = colours[kind]
    layers = [(0, .89, low), (.42, 1, side), (.81, .85, rim), (1, .47, top)]
    if kind == 'sandstone':
        layers = [(0,.95,low),(.32,1,side),(.52,.94,rim),(.56,.96,top),
                  (.59,.87,side),(.76,.91,rim),(.94,.78,side),(1,.68,top)]
    if kind == 'basalt':
        layers = [(0,1,low),(.45,.88,side),(.88,.89,side),(1,.69,rim)]
    if kind == 'snowrock':
        layers += [(1.03,.66,0xA1B6D2),(1.12,.52,0xE9F4FF),(1.15,.25,0xFFFFFF)]
        top = 0xFFFFFF
    if kind == 'snowbank':
        layers = [(0,1,low),(.4,.99,side),(.7,.87,rim),(.93,.59,top),(1,.26,top)]

    for x, y, size, h in ((-.13,-.17,.61,1.07),(.26,.62,.47,.62),(.26,-.89,.43,.5),
                          (-.3,.98,.36,.4),(.5,-.24,.25,.26),(-.35,-1.15,.19,.17),
                          (.44,1.16,.2,.15)):
        h *= .67 if kind == 'snowbank' else p.rng.uniform(.88,1.06)
        n = 7 if kind in ('basalt', 'sandstone', 'snowrock') else 9
        angles = [tau*(i+p.rng.uniform(-.19,.19))/n for i in range(n)]
        widths = [size*p.rng.uniform(.8,1.06) for _ in angles]
        axis = p.rng.uniform(0,tau)
        previous = None
        for level, scale, tint in layers:
            z = -.24 + (h+.24)*level
            ring = [(x+r*scale*cos(a), y+1.13*r*scale*sin(a),
                     z+.13*r*sin(2*a+axis)+.1*size*cos(a-axis))
                    for a,r in zip(angles,widths)]
            if previous:
                band(p, previous, ring, last, tint)
            previous, last = ring, tint
        crown = (x,y,z+.08*size)
        for i, pt in enumerate(ring):
            p.face([ring[i-1],pt,crown],[top,rim if kind=='basalt' else top,top])
            if kind == 'granite' and i%3 == 0:
                # Lichen follows the sloping facet, lifted just clear of the stone.
                patch = [(x+.82*(u-x),y+.82*(v-y),crown[2]+.82*(w-crown[2])+.008)
                         for u,v,w in (ring[i-1],pt)]
                p.face([*patch, (x,y,crown[2]+.008)], [0x8E9956,0xCBD07B,0x75834F])


def blade(p, base, angle, length, width, rise, colours, arch=0):
    """A folded, tapering leaf with a lit central rib."""
    root, edge, tip = colours
    left, mid, right = [offset(base, angle, length*.48, across, rise*.52+arch+lift)
                        for across,lift in ((-width,0),(0,width*.54),(width,0))]
    end = offset(base,angle,length,0,rise)
    p.face([base,left,mid],[root,edge,tip])
    p.face([base,mid,right],[root,tip,edge])
    p.face([left,end,mid],[edge,tip,tip])
    p.face([mid,end,right],[tip,tip,edge])


LEAF = (0x173F28, 0x40823F, 0x8CB647)
SAGE = (0x293F37, 0x568065, 0xA9BF79)
STRAW = (0x775330, 0xB08C42, 0xEFC875)


def grasses(p, count, height, colours, wind=0):
    for i in range(count):
        root = (p.rng.uniform(-.52,.52),p.rng.uniform(-1.23,1.23),-.2)
        a = p.rng.random()*tau
        x,y,z = root
        tip = offset(root,a,p.rng.uniform(.08,.27),0,.2+height*p.rng.uniform(.4,1))
        tip = tip[0],tip[1]+wind,tip[2]
        knee = (x+tip[0])*.5, (y+tip[1]-wind*.65)*.5, .65*tip[2]
        l, r = [offset(knee,a,0,w) for w in (-.025,.025)]
        p.face([root,l,r],[colours[0],colours[1],colours[0]])
        p.face([l,tip,r],[colours[1],colours[2],colours[1]])


def rosettes(p, succulent):
    for x,y,scale in ((0,.04,1),(.23,-.92,.63),(-.21,.96,.72)):
        for j in range(26):
            t = j/26
            angle = j*2.4
            length = scale*(.71-.53*t)
            if succulent:
                blade(p,(x,y,-.19),angle,length,.108*scale,scale*(.45+t*.77),
                      (0x183737,0x387376,0xA8CA94),.12*scale)
            else:
                # Leaflets fan out from the central stem of the sword fern.
                h = scale*(.46+.65*t)
                blade(p,(x,y,-.18),angle,length,.055*scale,h,LEAF,.18*scale)
                if j%2 == 0:
                    shoulder = offset((x,y,-.18),angle,length*.48,0,h*.52+.18*scale)
                    for sign in (-1,1):
                        for k in range(2):
                            p.face([shoulder, offset(shoulder,angle,length*.27,sign*.144*scale,.06),
                                    offset(shoulder,angle,length*.15,0,h*.1)],
                                   [0x356E35,0xB0D948,0x578F36])
                            shoulder = offset(shoulder,angle,length*.09,0,h*.05)


def bloom(p, at, radius, tint, count, centre, tilt=0, cup=.33):
    # Flower heads lean towards the path but keep depth from both directions.
    ca, sa = cos(tilt), sin(tilt)
    def point(a, r, height):
        u, v, w = radius*r*cos(a), radius*r*sin(a), radius*height
        return at[0]+ca*u+sa*w, at[1]+v, at[2]-sa*u+ca*w

    for j in range(count):
        a, b = j*tau/count, (j+1)*tau/count
        u = (a+b)/2
        left = point(a,.74,cup*.72)
        right = point(b,.74,cup*.72)
        end = point(u,1,cup)
        p.face([at,left,end,right],[tint[0],tint[1],tint[2],tint[1]])
        if centre:
            p.face([point(a,.34,cup*.49),point(b,.34,cup*.49),point(0,0,.26)],
                   [centre,centre,0xC77924 if centre==0x603820 else 0xFFC030])


PETALS = {
    'sunflowers': (0xC94E0D,0xFFA109,0xFFE452),
    'poppies': (0x4E1722,0xE32B21,0xFF6A36),
    'tulips': (0x9F122E,0xEF3558,0xFF9890),
    'hibiscus': (0x9C0938,0xF33757,0xFF9C8A),
}


def flowers(p, kind):
    sunflower = kind == 'sunflowers'
    tulip = kind == 'tulips'
    hibiscus = kind == 'hibiscus'
    amount, radius, petals, height = {
        'meadow': (18,.092,6,.67),
        'sunflowers': (7,.205,13,1.21),
        'poppies': (16,.116,6,.76),
        'tulips': (16,.095,5,.64),
        'hibiscus': (10,.159,5,1.08),
    }[kind]
    grasses(p, 56, .41 if sunflower or hibiscus else .24, LEAF)
    for i in range(amount):
        x = (.33 if i%2 else -.33) + p.rng.uniform(-.09,.09)
        y = 2.33*((i+.5)/amount-.5) + p.rng.uniform(-.075,.075)
        z = height*p.rng.uniform(.72,1)
        a = p.rng.uniform(0,tau)
        foot = offset((x,y,-.2),a,.13)
        top = x,y,z
        p.beam(foot,top,.021 if sunflower else .012,0x546A2F,3)
        for j in range(6 if hibiscus else 4 if sunflower else 2):
            h = .14+.12*j
            length = .26 if hibiscus or sunflower else .17
            leaf = offset((x,y,h*z),a,.13*(1-h)*z/(z+.2))
            blade(p,leaf,a+j*2.4,length,length*.36,z*(.57 if tulip else .17),LEAF,.054)

        tint = PETALS.get(kind)
        if not tint:
            tint = p.rng.choice(((0xF5B62B,0xFFF5CF,0xFFFFFF),(0x414492,0x6D6EEF,0xB5D8FA),
                                 (0xEF7413,0xFFD523,0xFFDF59)))
        if tulip and i%3:
            tint = PETALS['sunflowers'] if i%3==1 else PETALS['poppies']
        centre = None if tulip else 0x603820 if sunflower or kind=='poppies' else 0xFFA213
        tilt = p.rng.uniform(.75,1.35) if sunflower else p.rng.uniform(-.5,.67)
        bloom(p,top,radius,tint,petals,centre,tilt,1.55 if tulip else .23 if sunflower else .45)
        if hibiscus:
            p.beam(top, (x+.076*sin(tilt),y,z+.076*cos(tilt)), .013, 0xFFAD37, 3)


def spikes(p, kind):
    # Compact flower whorls open at the base first, with pale buds at the tip.
    height, spread, count, palette = {
        'lavender': (.82, .049, 22, (0x4C3681,0x7951C8,0xC098F7)),
        'heather': (.66, .067, 22, (0x833264,0xCA5591,0xFFBCD4)),
        'lupins': (1.18, .094, 14, (0x31288D,0x6948DA,0xC0B0FF)),
    }[kind]
    grasses(p, 53, height*.49, SAGE if kind=='lavender' else LEAF)
    for i in range(count):
        x = p.rng.uniform(-.47,.47)
        y = 2.45*((i+.5)/count-.5)
        a = i*2.4
        h = height*p.rng.uniform(.76,1)
        foot = x,y,-.19
        stem = offset((x,y,h*.61),a,.09)
        p.beam(foot,stem,.011,0x516534,3)
        for j in range(2):
            blade(p,foot,a+j*pi,.28,.036,.19+h*.58,SAGE,.112)
        low, middle, tip = palette
        if kind=='lupins' and i%4==0:
            low, middle, tip = 0xC23384,0xED81C6,0xFFDACC
        for j in range(4 if kind=='lupins' else 2):
            r = spread*(1-j*.16)
            rise = h*(.119 if kind=='lupins' else .216)
            base = offset(stem,a,j*.032,0,j*rise*.87)
            end = offset(base,a,.033,0,rise)
            for q in range(4):
                petal = offset(base,a+q*pi/2,r,0,rise*.26)
                p.face([base,petal,end],[low,middle,tip])
                p.face([base,end,offset(base,a+(q+.39)*pi/2,r,0,rise*.29)],
                       [low,tip,middle])


def hydrangea(p):
    palette = [(0x3A598F,0x5994E7,0xBACFFD),(0x6A518A,0xB07FDD,0xF4C8FF),
               (0x3F689C,0x7BBBBE,0xE6F8FD)]
    for i in range(8):
        x,y = .28*(-1)**i, i*.315-1.1
        h = p.rng.uniform(.65,1.03)
        p.beam((x,y,-.2),(x,y,h),.027,0x34502E,4)
        for j in range(6):
            blade(p,(x,y,h*(.06+j*.101)),j*2.4+i,.37,.133,.15,LEAF,.054)
        tint = palette[i%3]
        p.ellipsoid((x,y,h),(.23,.25,.183),tint[1],6,3)
        for j in range(5):
            top = offset((x,y,h),j*2.4+i,.19,0,.088)
            bloom(p,top,.105,tint,4,None,.52,.44)


def saguaro(p):
    # Shaded ribs wrap around the trunk and continue around each elbow.
    def limb(nodes):
        last = None
        for x, y, z, r, pitch in nodes:
            ring = []
            for i in range(12):
                a = i*tau/12
                radius = r*(1 if i%2 else .85)
                ring.append((x+radius*cos(a), y+radius*sin(a)*cos(pitch),
                             z-radius*sin(a)*sin(pitch)))
            if last:
                for i,pt in enumerate(ring):
                    side, sun = 0x33664B, 0x8BAE54
                    if i%2:
                        side,sun = sun,side
                    p.face([last[i-1],last[i],pt,ring[i-1]],[side,sun,sun,side])
            last = ring
        p.face(ring, [0x9CBB58]*len(ring))

    limb([(-.13,0,-.26,.24,0),(-.13,0,1.25,.205,0),(-.13,0,2.42,.183,0),
          (-.13,0,2.56,.142,0),(-.13,0,2.63,.052,0)])
    for sign, height in ((-1,1.13),(1,.68)):
        limb([(-.13,sign*.09,height,.134,sign*pi/2),(-.13,sign*.43,height+.046,.142,sign*1.1),
              (-.13,sign*.59,height+.23,.14,sign*.27),(-.13,sign*.62,height+.88,.13,0),
              (-.13,sign*.62,height+.98,.102,0),(-.13,sign*.62,height+1.02,.03,0)])
    for x,y,r in ((.35,-.51,.23),(-.21,1,.32),(.34,.81,.16)):
        p.ellipsoid((x,y,.16),(r,r,.15+r),0x729246,8,5)
        bloom(p,(x,y,.295+r),.093,PETALS['hibiscus'],6,None,.23,.88)
    grasses(p,40,.26,STRAW)


def dry_grass(p, coastal):
    colours = (0x586438,0x95AB57,0xE6D08C) if coastal else STRAW
    for y in (-.83,.01,.81):
        root = p.rng.uniform(-.16,.16),y,-.21
        for j in range(36):
            angle = p.rng.random()*tau
            height = p.rng.uniform(.47,1.04)
            length = p.rng.uniform(.15,.43)
            end = offset(root,angle,length,0,height)
            tip = end[0]+.13,end[1]+.26,end[2]
            middle = offset(root,angle,length*.38,0,height*.74)
            left,right = [offset(middle,angle,.035,w) for w in (-.029,.029)]
            p.face([root,left,right],[colours[0],colours[1],colours[0]])
            p.face([left,tip,right],[colours[1],colours[2],colours[1]])
            if j%3 == 0:
                blade(p,tip,.95,.12,.027,.109,(0x916331,0xD19744,0xFFDB81))
    if coastal:
        p.beam((.57,.95,-.12),(.28,-.91,.21),.113,0xA18D6D,7)
        p.beam((.33,-.59,.132),(.6,-1.25,.36),.057,0xBFAA82,6)
        for x,y,r in ((.31,-.91,.16),(-.41,.22,.24),(-.36,.57,.11)):
            p.ellipsoid((x,y,-.024),(r,r*1.2,r*.67),0xB4AA94,7,3)


def vines(p):
    bark = 0x623F27
    for y in (-1.22,1.22):
        p.box((0,y,-.23),(.092,.1,1.61),0x795638)
    for z in (.65,1.14):
        p.beam((0,-1.28,z),(0,1.28,z),.014,0x50494A,4)
    for i in range(3):
        y = -.84+i*.84
        p.beam((0,y-.13,-.23),(.09,y,.65),.066,bark,5)
        p.beam((.09,y,.65),(.04,y-.29,1.17),.029,bark,4)
        p.beam((.09,y,.65),(.08,y+.39,1.19),.037,bark,4)
        for j in range(20):
            s = 1 if j%2 else -1
            root = .06,y+s*(.02+j*.014),.68+j*.021
            blade(p,root,2.4*j,.268,.14,p.rng.uniform(-.06,.22),
                  (0x274920,0x669634,0xAAC645),.09)
        for j in range(2):
            x = .23*(-1)**j
            v = y+j*.27-.15
            p.beam((.045,v,.86),(x,v,.79),.015,0x455C2E,3)
            for u,h,r in ((-.051,.74,.087),(.057,.74,.089),(0,.622,.089)):
                p.ellipsoid((x,v+u,h),(r,r,.104),0x51334D if j else 0x3C2750,5,3)


def build(kit):
    for kind in ('basalt','granite','sandstone','snowrock','snowbank'):
        kit.model(kind,lambda p, name=kind: outcrop(p,name))
    for kind in ('meadow','poppies','sunflowers','hibiscus','tulips'):
        kit.model(kind,lambda p, name=kind: flowers(p,name))
    for kind in ('heather','lupins','lavender'):
        kit.model(kind,lambda p, name=kind: spikes(p,name))
    kit.model('hydrangea',hydrangea)
    kit.model('vines',vines)
    kit.model('agave',lambda p: rosettes(p,True))
    kit.model('fern',lambda p: rosettes(p,False))
    kit.model('cactus',saguaro)
    kit.model('tussock',lambda p: dry_grass(p,False))
    kit.model('dunes',lambda p: dry_grass(p,True))
