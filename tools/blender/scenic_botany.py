"""Low-poly trees for the roadside collection. All crowns are three-dimensional.

Lengths are metres. Each tree grows out of the ground at the origin, with a
buried collar to accommodate a tilted verge. Build once and instance on the map.
"""
from math import cos, sin, tau


# Successive shoots spiral up the trunk so there is no preferred viewing angle.
SPIRAL = 2.39996


def _offset(start, angle, along, across, height):
    x, y, z = start
    return (x+along*cos(angle)-across*sin(angle),
            y+along*sin(angle)+across*cos(angle), z+height)


def _trunk(p, joints, dark, bark, sides=9):
    """A tapering, fluted stem. Each joint sets the centre and radius of a ring."""
    last = None
    for x, y, z, radius in joints:
        ring = [_offset((x,y,z), tau*i/sides, radius*(.88 if i%2 else 1), 0, 0)
                for i in range(sides)]
        if last:
            for i, v in enumerate(ring):
                c = bark if i%3 else dark
                p.face([last[i-1], last[i], v, ring[i-1]], [dark, c, bark, c])
        last = ring


def _spray(p, centre, radius, height, palette, sides=7):
    """A tuft with a ragged fringe, shadowed heart and sunlit tips."""
    shade, leaf, sun = palette
    x, y, z = centre
    top = (x+.11*radius, y, z+height)
    base = (x, y, z-.86*height)
    ring = []
    for i in range(sides):
        a = i*tau/sides
        r = radius*p.rng.uniform(.71, 1.08)
        ring.append(_offset(centre, a, r, 0, height*p.rng.uniform(-.57, .34)))
    for i, v in enumerate(ring):
        col = leaf if i%2 else shade
        p.face([base, v, ring[i-1]], [shade, col, shade])
        p.face([top, ring[i-1], v], [sun, leaf, col])


def _conifer(p, redwood=False):
    height = 12.75 if redwood else 9.1
    skirt = 4.6 if redwood else 1.14
    width = .52 if redwood else .25
    bark = 0xAD5731 if redwood else 0x825334
    green = (0x0B2925, 0x22543D, 0x568440) if redwood else (0x0B2928, 0x246252, 0x689654)
    _trunk(p, [(0,0,-.21,1.54*width), (0,0,.8,width), (.04,.05,skirt+.5,width*.83),
               (.01,0,height-.31,.034)], 0x39251F, bark, 14)
    # Long, interleaved boughs and secondary sprays leave glimpses of the stem.
    for j in range(47):
        t = j/47
        a = j*SPIRAL
        r = (1.85-1.57*t)*p.rng.uniform(.76, 1.16)
        if redwood:
            r *= .74 + .48*sin(t*3.14)
        base = (0, 0, skirt+t*(height-skirt-.58))
        left = _offset(base, a, r*.4, .33*r, .04)
        right = _offset(base, a, r*.4, -.33*r, .04)
        high = _offset(base, a, r*.29, 0, .6)
        point = _offset(base, a, r, 0, -.22)
        for side in (left, right):
            p.face([base, high, side], list(green))
            p.face([side, high, point], [green[0], green[2], green[1]])
            p.face([base, side, point], [green[0], green[0], green[1]])
        for s in (-1, 1):
            c = _offset(base, a, .68*r, .18*s*r, p.rng.uniform(-.17,.2))
            _spray(p, c, .35*r, .24+.13*r, green, 6)
    _spray(p, (0,0,height-.53), .34, .53, green)


def _cypress(p):
    green = (0x122C21, 0x2B5030, 0x719341)
    _trunk(p, [(0,0,-.2,.23), (0,0,3,.13), (0,0,8.43,.026)], 0x372C23, 0x705440)
    for j in range(64):
        t = j/64
        width = .52+.38*sin(1.8+t*2.58)
        pos = _offset((0,0,1.2+t*6.85), j*SPIRAL, width*.55, 0, 0)
        _spray(p, pos, .18+width*.55, p.rng.uniform(.56, 1.25), green, 8)
    _spray(p, (0,0,8.12), .26, 1.11, green)


# First limb, crotch-to-crown rise, branch reach, leaf cluster radius and depth,
# bark colour and the three foliage colours. The profile controls the habit of
# the branches as well as the silhouette of the canopy.
BROADLEAVES = {
    'aspen': (2.56, 5.8, .73, .67, .94, 0xEFE2C0, (0x46622F, 0x8DA63F, 0xE7D350)),
    'birch': (2.06, 5.6, 1.12, .76, .89, 0xF6F1D9, (0x275637, 0x699B47, 0xBCD45F)),
    'cherry': (1.37, 3.22, 1.36, .83, .56, 0x663C33, (0xA04061, 0xEE8EB2, 0xFFE2DB)),
    'maple': (1.85, 4.84, 1.1, .93, 1.03, 0x865745, (0x8A211B, 0xDB4620, 0xFFAA26)),
    'oak': (1.26, 4.0, 1.12, .97, .91, 0x70503B, (0x243E24, 0x487233, 0x99B43E)),
    'olive': (1.02, 3.63, 1.19, .79, .59, 0x857363, (0x394C39, 0x798456, 0xB7BC85)),
    'jacaranda': (2.38, 3.28, 1.27, .84, .59, 0x825543, (0x563784, 0x9167CA, 0xE6BBFF)),
    'eucalyptus': (3.07, 5.54, 1.42, .77, .67, 0xE5D3B6, (0x28483D, 0x53806D, 0x9FB590)),
    'acacia': (1.82, 3.14, 1.3, .91, .43, 0x7F4832, (0x4D5623, 0x82912B, 0xC9C94E)),
    'willow': (1.46, 3.7, 1.24, .81, .71, 0x76523C, (0x435C26, 0x769637, 0xB5C94F)),
}


def _cluster(p, centre, radius, height, palette):
    """Stagger two scalloped rings to round out a broadleaf cluster."""
    shade, leaf, sun = palette
    x, y, z = centre
    top = (x+.1*radius, y, z+height)
    base = (x, y, z-.85*height)
    lower, upper = [], []
    for i in range(5):
        a = i*tau/5
        lower.append(_offset(centre, a, radius*p.rng.uniform(.74,1.07), 0,
                             height*p.rng.uniform(-.62,-.19)))
        upper.append(_offset(centre, a+tau/10, radius*p.rng.uniform(.68,1.02), 0,
                             height*p.rng.uniform(.25,.72)))
    for i in range(5):
        col = sun if i%2 else leaf
        p.face([base, lower[i], lower[i-1]], [shade, shade, leaf])
        p.face([lower[i-1], lower[i], upper[i-1]], [shade, leaf, col])
        p.face([lower[i], upper[i], upper[i-1]], [shade, col, leaf])
        p.face([upper[i-1], upper[i], top], [leaf, col, sun])


def _broadleaf(p, species):
    start, rise, reach, size, depth, bark, green = BROADLEAVES[species]
    pale = species in ('aspen', 'birch', 'eucalyptus')
    width = .14 if pale else .31 if species in ('oak', 'olive') else .21
    bend = .26 if species in ('olive', 'acacia', 'eucalyptus') else .1
    dark = 0x867666 if pale else 0x382820
    joints = [(0,0,-.21,1.54*width), (bend,0,.71*start,width),
              (-bend*.35,.05,start+.48,width*.82), (0,0,start+rise*.86,.052)]
    _trunk(p, joints, dark, bark)
    if pale:
        for j in range(17):
            # Place the scars on the flutes of the lower trunk.
            i = j*4 % 9
            t = .19+.78*j/17
            radius = width*(1.54-.54*t)*(.88 if i%2 else 1)
            eye = (bend*t, 0, -.21+(.71*start+.21)*t)
            a = i*tau/9
            p.face([_offset(eye,a,radius+.005,y,z) for y,z in
                    ((-.058,0),(0,-.046),(.06,.012),(0,.018))], [0x443934]*4)

    for j in range(12):
        a = j*SPIRAL+p.rng.uniform(-.27,.27)
        t = j/12
        if species == 'acacia':
            # Fine stems split under one almost level, umbrella-shaped crown.
            level = .89+.14*t
            radius = reach*(1-.73*t*t)
        elif species in ('cherry', 'willow', 'jacaranda'):
            # A spreading arch of flowers, or the high vault of a willow.
            level = (.66 if species == 'willow' else .48)+(.57 if species != 'willow' else .39)*t
            radius = reach*(1-.87*t*t)
        elif species in ('oak', 'olive'):
            level = .32+.75*t
            radius = reach*(.56+.49*sin(.57+3*t))
        elif species == 'eucalyptus':
            level = .31+.73*t
            radius = reach*(.92-.48*t+.14*sin(8*t))
        else:
            level = .26+.78*t
            radius = reach*(1.04-.79*t**3)*p.rng.uniform(.81, 1)
        z = start+rise*t*.78
        low, high = joints[1:3] if z < joints[2][2] else joints[2:]
        w = (z-low[2])/(high[2]-low[2])
        base = tuple(v+(u-v)*w for v,u in zip(low[:3], high[:3]))
        tip = _offset((0,0,start+rise*level), a, radius, 0, 0)
        elbow = _offset(base, a, radius*.65, .2*sin(j), (tip[2]-base[2])*.42)
        p.beam(base, elbow, width*.48, bark, 5)
        p.beam(elbow, tip, width*.26, bark, 5)
        _cluster(p, tip, size, depth, green)
        for n in range(4):
            angle = a+n*tau/4
            end = _offset(tip, angle, size*.69, 0, depth*p.rng.uniform(-.5,.56))
            _cluster(p, end, size*.57, depth*.63, green)
        if species in ('willow', 'birch', 'eucalyptus'):
            # Fine cascades of leaves catch the light at the ends of the branches.
            length = {'willow': 2.42, 'birch': .95, 'eucalyptus': .77}[species]
            for n in range(5):
                angle = a+.65*(n-2)
                pos = _offset(tip, angle, .56, 0, 0)
                drop = length*p.rng.uniform(.53, 1.1)
                end = _offset(pos, angle, .27, 0, -min(drop, pos[2]-.29))
                for side in (-1, 1):
                    knee = _offset(pos, angle, .26, side*.144, -drop*.43)
                    p.face([pos, knee, end], [green[0], green[1], green[2]])


def _frond(p, base, angle, length, rise, arch, width, palette, broad=False):
    """Pairs of leaflets fold away from a curved, sunlit midrib."""
    shade, green, sun = palette
    steps = 9 if broad else 11

    def rib(t):
        return _offset(base, angle, length*t, 0, rise*t+4*t*(1-t)*arch)

    for j in range(steps):
        t = j/steps
        r0, r1 = rib(t), rib(t+1/steps)
        for side in (-1,1):
            fan = width*sin((t+.04)*3.05)**.72
            if broad:
                # Broad waxy leaves tear from the margins towards the midrib.
                gap = p.rng.choice((0,0,0,.035))
                prev = _offset(rib(t+.032+gap), angle, 0, side*fan, -.38*fan)
                fan = width*sin((t+.133)*3.05)**.72
                end = _offset(rib(t+.143), angle, 0, side*fan, -.38*fan)
            else:
                advance = p.rng.uniform(.09, .14)*(1-t*.48)
                prev = _offset(rib(t+advance), angle, 0, side*fan, -.51*fan)
                end = _offset(rib(t+advance+.045), angle, 0, side*.94*fan, -.56*fan)
            p.face([r0, prev, r1], [sun, shade, green])
            p.face([r1, prev, end], [green, shade, green])


def _palm(p):
    crown = (.18,.03,6.68)
    # The hooked stem carries raised, pale rings of old leaf scars.
    rings = [(0,0,-.21,.35)]
    for i in range(16):
        t = i/15
        x = .18*t+.47*sin(t*3.14)
        r = .23-.087*t
        rings.extend([(x,.03*t,t*6.67,r), (x,.03*t,t*6.67+.065,r+.036)])
    _trunk(p, rings, 0x583522, 0xCA9E6B, 8)
    for i in range(23):
        t = i/22
        a = i*SPIRAL
        green = (0x164432,0x428438,0xA9C642) if i >= 4 else (0x614322,0x96853A,0xCCA85A)
        reach = (.97+1.16*sin(t*3.14))*p.rng.uniform(.9,1.04)
        _frond(p, crown, a, reach, -2.02+3.89*t, .79, .37, green)


def _jungle(p):
    # A clump of banana plants with young, upright leaves and a spreading skirt.
    green = [(0x0A3C2D,0x168052,0x6DC143), (0x134E2E,0x4D9F35,0xBDD852)]
    for j, height in enumerate((5.86, 3.78, 2.92)):
        a = j*SPIRAL
        x, y, z = _offset((0,0,0), a, (.25,.75,.92)[j], 0, height)
        _trunk(p, [(0,0,-.21,.26), (x*.72,y*.72,z*.66,.15), (x,y,z,.092)],
               0x374126, 0x9D973D, 8)
        for i in range(12):
            t = i/11
            length = (1.94-.29*j)*(.58+.42*sin(t*3.14))
            _frond(p, (x,y,z), a+i*SPIRAL, length, -1.64+3.61*t, .69,
                   .47, green[int(t>.61)], broad=True)


def build(kit):
    kit.model('fir', _conifer)
    kit.model('redwood', lambda p: _conifer(p, redwood=True))
    kit.model('palm', _palm)
    kit.model('jungle', _jungle)
    kit.model('cypress', _cypress)
    for species in BROADLEAVES:
        kit.model(species, lambda p, name=species: _broadleaf(p, name))
