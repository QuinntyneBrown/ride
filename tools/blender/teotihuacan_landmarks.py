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
    rows, cols = math.ceil(h*.8),math.ceil(w*.84)
    def sample(i,j):
        u,v = i/cols,j/rows
        weights = ((1-u)*(1-v),u*(1-v),u*v,(1-u)*v)
        p = tuple(sum(a*pt[k] for a,pt in zip(weights,pts)) for k in range(3))
        grain = .44*((math.sin(p[0]*14+p[1]*2+p[2]*7)*376.37)%1-.5)
        wear = .09*math.cos(p[0]*.17+p[1]*.14+p[2]*.19)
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


def craft_court(art,atlas,pos,cutout,tuft,shade,people):
    """Timber market frames, paper valances and a mix of seated and standing displays."""
    pole = lin(0xAA7443)
    straw = lin(0xFFCF69)
    band = lin(0x573024)
    clay = lin(0xC75A27)
    obsidian = lin(0x182433)
    def finish(f, tile):
        # Faceted canvas folds over the ridge beam.
        for side in (-1,1):
            roof = [f(0,-2.71,3.88),f(side*1.96,-2.71,3.12),f(side*1.96,2.71,3.12),f(0,2.71,3.88)]
            x,y = tile%4/4,1-tile//4/4
            picture(atlas,roof,[(x+u*.25,y-v*.25) for u,v in ((0,0),(1,0),(1,1),(0,1))])
        for v in (-2.59,2.59):
            for side in (-1,1):
                art.box(f(side*1.61,v,-.14),(.15,.15,3.42),0,pole)
            beam(art,f(0,v,3.82),f(0,v,2.98),.12,pole)
            beam(art,f(-1.91,v,3.1),f(1.91,v,3.1),.14,pole)
        beam(art,f(-1.88,-2.71,3.12),f(-1.88,2.71,3.12),.16,pole)
        panel(atlas,offset(f,-1.97),5.42,2.48,3.16,5)

    def sombrero(pt, count):
        x,y,z = pt
        for i in range(count):
            art.tube((x,y,z+.055*i),.34,.36,.045,band,straw,12,straw)
        z += count*.055
        art.tube((x,y,z),.17,.126,.18,band,straw,12,straw)

    for j,(d,lane) in enumerate(((17324,-9),(17352,8),(17379,9),(17399,-9),
                                 (17421,-8),(17442,8),(17461,-8.72),(17470,8.4),
                                 (17479,-8),(17492,9),(17507,-8.4),(17529,-8.4),
                                 (17544,8),(17569,-8.4))):
        f = lambda u,v,z: pos(d+u,lane+v,z)
        finish(f,12+j%2)
        shade(d,lane,3.28,2.94)
        tuft(d+6,lane*1.64,3,1.29)
        tuft(d+2.86,lane,0,.77)
        # The hanging textiles, and a rack of hats on one side.
        for n in range(4):
            x = 1.42+abs(n-1.5)*.06
            v = 1.77-n*1.18
            panel(atlas,offset(f,x,v),1.16,.48,2.98,8+(n+j)%4)
        art.box(f(-.55,0,.89),(1.12,4.1,.085),0,pole)
        for y in (-1.8,1.8):
            art.box(f(-.63,y,0),(.52,.11,.94),0,pole)
        panel(atlas,offset(f,-1.12),4.13,.11,.99,8+j%4)
        for n in range(6):
            pt = f(-.61,n*.67-1.73,.98)
            if n in (0,1,5):
                sombrero(pt,1+(n+j)%6)
            elif n==2:
                for row in range(4):
                    r = .44-.09*row
                    art.box(f(-.61,n*.67-1.73,.98+.115*row),(r,r,.12),0,obsidian)
            else:
                art.tube(pt,.16,.24,.28,band,clay,10)
                art.tube(f(-.61,n*.67-1.73,1.26),.24,.10,.22,clay,straw,10,band)
        if j!=6:
            cutout(people,d-1.58,lane*.77,1.47,1.83,0)
        cutout(people,d-1.26,lane*1.30,1.61,1.24,3)
        cutout(people,d+4,lane*.71,2.41,1.83,2)
        shade(d+4,lane*.71,1.29,.79)
        # Side displays face the riders after they pass each stall.
        facing = 1 if lane>0 else -1
        side = lambda u,v,z: f(v,facing*(u-2.6),z)
        panel(atlas,side,2.71,.34,2.44,8+(j+1)%4)

    # A hanging board behind the seller identifies the court in the broad plaza.
    for v in (-2.53,2.53):
        art.box(pos(17461,-8.72+v,3.18),(.15,.12,1.18),0,pole)
    art.box(pos(17461,-8.72,3.82),(.14,5.16,.88),0,band)
    panel(atlas,lambda u,v,z:pos(17460.92+u,-8.72+v,z),5.02,3.89,4.63,4)
