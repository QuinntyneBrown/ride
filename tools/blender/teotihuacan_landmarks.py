"""Architecture of Teotihuacán. Local u goes up the steps, v follows the facade."""
import math
from arenberg import beam
from iten_landmarks import picture
from worldkit import lin


def offset(frame, x, y=0, up=0):
    return lambda u, v, z: frame(x+u, y+v, up+z)


def painted(mesh, corners, uv, colours):
    picture(mesh, corners, uv)
    mesh.colours[-4:] = colours


def scale(rgb, level):
    return tuple(x*level for x in rgb[:3]) + (1,)


def block(mesh, pts, light=1, foot=.67, tile=3.4):
    """Wrap the stone courses around the corners and bake shadow beneath each lip."""
    w = math.dist(pts[0], pts[1])/tile
    h = math.dist(pts[1], pts[2])/tile
    tint = (light, light*.915, light*.78, 1)
    if w < 7 or h < 2 or abs(pts[2][2]-pts[1][2]) < 3:
        painted(mesh, pts, ((0,0),(w,0),(w,h),(0,h)), [scale(tint,foot)]*2 + [tint]*2)
        return
    # A full flank can be over 200 m wide. Break up its repeating stone texture
    # with weathering in bands. Interpolate the geometry at the same projected UVs.
    rows, cols = math.ceil(h*1.5),math.ceil(w*1.3)
    def sample(i,j):
        u,v = i/cols,j/rows
        weights = ((1-u)*(1-v),u*(1-v),u*v,(1-u)*v)
        p = tuple(sum(a*pt[k] for a,pt in zip(weights,pts)) for k in range(3))
        grain = .25*math.sin(p[0]*5+p[1]*2+p[2]*7) + .16*math.sin(p[0]*.4+p[1]*.5)
        wear = .13*math.cos(p[0]*.17+p[1]*.14+p[2]*.19)
        c = scale(tint,(.63+.39*v)*(1+grain+wear))
        return p,(u*w,v*h),c
    row = [sample(i,0) for i in range(cols+1)]
    for j in range(rows):
        nxt = [sample(i,j+1) for i in range(cols+1)]
        for i in range(cols):
            corners = (row[i],row[i+1],nxt[i+1],nxt[i])
            coords,uv,colours = zip(*corners)
            painted(mesh,coords,uv,colours)
        row = nxt


def batter(mesh, pos, depth, width, base, top, slope, light, cap=True):
    def ring(inset, height):
        return [pos(a*(depth-inset), b*(width-inset), height)
                for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]

    low = ring(0, base)
    high = ring(slope, top)
    for i, side in enumerate((.49, .92, 1.08, .95)):
        j = (i+1)%4
        block(mesh, [low[i],low[j],high[j],high[i]], light*side)
    if cap:
        block(mesh, high, light*1.32, 1)


def platforms(mesh, pos, depth, width, count, rise, colour=1, decorated=True):
    """The sloping talud carries an inset vertical tablero with an overhanging cornice."""
    run = rise*.88
    for j in range(count):
        a, b, z = depth-j*run, width-j*run, rise*j
        inset = rise*.43
        light = colour*(1-.06*(j%2))
        batter(mesh,pos,a,b,z if j else -.62,z+.47*rise,inset,light)
        if decorated:
            batter(mesh,pos,a-inset+.08,b-inset+.08,z+.47*rise,z+.56*rise,0,light*1.47)
        batter(mesh,pos,a-inset,b-inset,z+.47*rise,z+.90*rise,0,light*.51,False)
        batter(mesh,pos,a-inset+.18,b-inset+.18,z+.90*rise,z+rise,0,light*1.32)


def stairs(mesh, pos, count, rise, tread, half, rail=.43):
    for j in range(count):
        a, b, z = j*tread, (j+1)*tread, j*rise
        bottom = z if j else -.48
        top = z+rise
        block(mesh, [pos(a,-half,bottom),pos(a,half,bottom),pos(a,half,top),pos(a,-half,top)],
              .64 if j%3 else .52, .35)
        block(mesh, [pos(a,-half,top),pos(a,half,top),pos(b,half,top),pos(b,-half,top)],1.58,1)

    # Stone rails, with a narrow band of exposed pale mortar on their upper edges.
    for side in (-1,1):
        near, far = half*side, (half+rail)*side
        h = rail*.72+.14
        u = count*tread
        z = count*rise
        for v in (near,far):
            block(mesh,[pos(0,v,-.49),pos(u,v,-.49),pos(u,v,z+h),pos(0,v,h)],1.04)
        block(mesh,[pos(u,near,-.49),pos(u,far,-.49),pos(u,far,z+h),pos(u,near,z+h)],.61)
        block(mesh,[pos(0,near,h),pos(u,near,z+h),pos(u,far,z+h),pos(0,far,h)],1.46,1)
        block(mesh,[pos(0,near,-.47),pos(0,far,-.47),pos(0,far,h),pos(0,near,h)],.94)
    block(mesh, [pos(u,-half,-.48), pos(u,half,-.48),pos(u,half,z),pos(u,-half,z)],.56)


def panel(mesh, pos, width, bottom, top, tile):
    """Map a single cell of the 4 × 4 course atlas without sampling its neighbours."""
    u,v = tile%4/4, 1-tile//4/4
    a,b = u+.001, u+.249
    c,d = v-.249, v-.001
    pts = [pos(0,y,z) for y,z in ((width/2,bottom),(-width/2,bottom),(-width/2,top),(width/2,top))]
    picture(mesh,pts,((a,c),(b,c),(b,d),(a,d)))


def guide(art, atlas, pos, tile):
    iron = lin(0x5A3827)
    for v in (-.86,.86):
        art.box(pos(0,v,-.25),(.12,.12,2.69),0,iron)
    art.box(pos(0,0,.86),(.16,2.32,1.5),0,iron)
    panel(atlas,offset(pos,-.09),2.19,.93,2.30,tile)


def citadel(mesh, faces, art, pos):
    platforms(mesh,pos,16,14.3,4,3.14,1.05)
    stairs(mesh,offset(pos,-18.91),52,.242,.24,2.78,.73)
    ochre = lin(0xB39A77)
    shadow = lin(0x5D4537)
    for row in range(3):
        for side in (-1,1):
            # Temple heads are seated in the vertical wall and emerge through feather collars.
            for n in range(3-row):
                v = side*(5.04+n*3.08)
                f = offset(pos,-16+row*2.763+1.36,v,row*3.14+2.03)
                for j in range(12):
                    t = j*math.tau/12
                    beam(art,f(-.06,.6*math.cos(t),.55*math.sin(t)),
                         f(-.22,1.20*math.cos(t),1.11*math.sin(t)),.32,ochre if j%2 else shadow)
                if (n+row)%2 == 0:
                    art.box(f(-.45,0,-.88),(1.37,1.84,1.8),0,ochre)
                    panel(faces,offset(f,-1.15),2,-.93,1.01,15)
                    art.box(f(-1.28,0,.02),(.36,.87,.25),0,lin(0x927865))
                else:
                    art.box(f(-.31,0,-.69),(.86,1.84,1.56),0,lin(0x927763))
                    for level in (-.48,.68):
                        art.box(f(-.76,0,level),(.38,2.06,.27),0,ochre)
                    panel(faces,offset(f,-.967),1.72,-.62,.82,14)


def pyramids(sun, moon, art, pos):
    # The restored Sun has an unusually narrow penultimate course at the high ledge.
    east = lambda u,v,z: pos(8542+v,-151-u,z)
    def slopes(mesh, at, half, tiers):
        base = 0
        for z, run, ledge in tiers:
            batter(mesh, at, half, half, base if base else -.68,z,run,.525 if mesh is moon else .91)
            half -= run+.07
            batter(mesh, at, half, half,z,z+.48,.1,.27)
            half -= ledge
            base = z+.48

    slopes(sun,east,112,[(16,23,4),(33,23,4),(49,21,4),(55,7,3),(65,12,1)])
    platforms(sun,offset(east,-105),15,27,3,4.2,.89)
    # Centre flight narrows after the projecting west platform.
    stairs(sun,offset(east,-123),37,12.6/37,.375,13.7,1.3)
    stairs(sun,offset(east,-100,0,12.6),107,36.88/107,57/107,8.2,1.25)
    batter(sun,offset(east,-35.9),7.13,8.75,25,49.48,0,.71)
    batter(sun,offset(east,-16.4),4.3,6.1,36,65.48,0,.82)
    stairs(sun,offset(east,-42.6,0,49.48),45,16/45,.49,5.6,.94)
    for y in (-65,-32,35,62):
        platforms(sun,offset(east,-127,y),6,11,1,1.74)
        stairs(sun,offset(east,-134.5,y),9,.194,.37,2.8)
    # The rectangular altar faces the central flight across an open forecourt.
    platforms(sun,offset(east,-136),3.9,6.45,1,1.48,1.05)
    stairs(sun,offset(east,-141),8,.185,.31,3.1)
    # A lower, broader front apron and a continuous flight distinguish the Moon.
    # Keep the proportions but enlarge this distant silhouette for the compressed field of view.
    north = lambda u,v,z: pos(22432+1.48*u,1.48*v,1.48*z)
    slopes(moon,north,75,[(10,12,2),(20,12,3),(29,10,3),(37,9,2),(45,8,2)])
    platforms(moon,offset(north,-68),23,35,5,4.24,.82)
    stairs(moon,offset(north,-96),74,21.2/74,.345,11,1.21)
    batter(moon,offset(north,-10),2.9,7,26,45.48,0,.65)
    stairs(moon,offset(north,-51,0,21.2),83,24.28/83,.46,7,.96)
    for x, v, n in ((22124,50,3),(22191,56,4),(22258,63,4),(22318,96,4)):
        for side in (-1,1):
            f = lambda u,y,z: pos(x+y,side*(v+u),z)
            platforms(moon,f,23,27,n,2.92)
            stairs(moon,offset(f,-26.7),n*11,2.92/11,.339,6.2,.87)
    # Quetzalpapálotl's low portico, at the west side of the entrance to the plaza.
    for i in range(7):
        art.box(pos(22109+i*5,40,8.76),(1.38,1.38,4.9),0,lin(0xCEAE82))
    art.box(pos(22124,51,8.71),(35,5,5.22),0,lin(0x6C3520))
    art.box(pos(22124,45,13.66),(36,16,.95),0,lin(0xAC3E2A))
    art.box(pos(22124,45,14.61),(36.7,16.7,.47),0,lin(0xC39562))
