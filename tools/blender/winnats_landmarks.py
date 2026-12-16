"""Winnats landmarks. Offsets are measured left of the ride centre line in metres."""
import math
from arenberg import beam
from iten_landmarks import picture, site
from worldkit import lin

CHALK = lin(0xE3DBBF)
WOOD = lin(0x8B6849)
IRON = lin(0x52565A)
GLASS = lin(0x28323A)
SLATE = lin(0x60616B)


class Castleton:
    def __init__(self, k, art, cliffs, ground, sun):
        self.k = k
        self.rng = k.rng
        self.art = art
        self.cliffs = cliffs
        self.ground = ground
        self.sun = sun

    def on_bank(self, d, v, z=0):
        return self.k.road.pos(d, v, self.ground(d, v) + z)

    def tree(self, d, v, height):
        # Ash and sycamore. Fork the trunk below a cluster of shaded leaf masses.
        at, _ = site(self.k, d, v)
        base = self.ground(d, v)
        bark = lin(0x5B5240)
        lo, mid, hi = map(lin, self.rng.choice((
            (0x263626, 0x4C6838, 0x879948), (0x283721, 0x60733E, 0x98A756),
            (0x272F25, 0x425E3A, 0x749055))))
        beam(self.art, at(0, 0, base-1), at(.2, 0, base+.63*height), height*.044, bark)
        for j in range(6):
            angle = j*2.4
            reach = height*(.23 if j < 5 else .04)
            x, y = reach*math.cos(angle), reach*math.sin(angle)
            z = base + height*(self.rng.uniform(.53, .72) if j < 5 else .81)
            beam(self.art, at(.1, 0, base+.26*height), at(x, y, z), height*.025, bark)
            radius = height*self.rng.uniform(.21, .32)
            bottom = at(x, y, z-radius*.54)
            top = at(x, y, z+radius*.99)
            shoulder = []
            rim = []
            for i in range(7):
                a = i*math.tau/7
                r = radius*self.rng.uniform(.77, 1.11)
                rim.append(at(x+r*math.cos(a), y+r*math.sin(a), z+self.rng.uniform(-.2,.2)*r))
                shoulder.append(at(x+.71*r*math.cos(a), y+.71*r*math.sin(a), z+self.rng.uniform(.41,.83)*r))
            for i in range(7):
                self.art.face((bottom, rim[i], rim[i-1]), (lo, mid, mid))
                light = hi if i%3 else mid
                self.art.face((rim[i-1],rim[i],shoulder[i],shoulder[i-1]), (lo,mid,light,mid))
                self.art.face((top, shoulder[i-1], shoulder[i]), (hi, mid, light))

    def hedge(self, d, v):
        at,_ = site(self.k,d,v)
        base = self.ground(d,v)
        h = self.rng.uniform(1.1,1.96)
        shade = lin(0x263B21)
        top = lin(self.rng.choice((0x6F8A3B,0x849546,0x586B37)))
        centre = at(0,0,base+h)
        rim, foot = [],[]
        for i in range(7):
            angle = math.tau*i/7
            x,y = 1.76*math.cos(angle),.91*math.sin(angle)
            rim.append(at(x,y,base+h*self.rng.uniform(.43,.87)))
            foot.append(at(.72*x,.8*y,base-.38))
        for i in range(7):
            self.art.face((foot[i-1],foot[i],rim[i],rim[i-1]), (shade,shade,top,shade))
            self.art.face((rim[i-1],rim[i],centre), (shade,top,top))

    def cottage(self, d, v, style):
        at, h = site(self.k, d, v)
        base = self.ground(d, v)
        def box(x, y, z, a, b, c, colour):
            self.art.box(at(x, y, base+z), (a, b, c), h, colour)
        n = 2 + style % 3
        width = n*2.6 + 2.4
        eaves = (4.9, 5.4, 5.1, 4.7)[style%4]
        wall = lin((0xC6BCA3, 0xDFD5BB, 0xB3AA99, 0xECE7D9)[style%4])
        trim = lin((0x3F6054, 0x653B33, 0x414C56)[style%3])
        box(0, 0, -1.4, width, 6.8, eaves+1.4, wall)
        self.art.roof(at(0, 0, base+eaves), width, 6.8, 2.6, h, SLATE)
        # Separate the pale stone of the exposed gable from its blue slate roof.
        x = -width*.5-.36
        self.art.face([at(x, y, base+eaves+z) for y,z in ((-3.4,-.03), (0,2.46), (3.4,-.03))], (wall,)*3)
        for x in (-width*.5+.68, width*.5-.68):
            box(x, 0, eaves+1.6, .75, 1.1, 1.79, wall)
            box(x, 0, eaves+3.37, .94, 1.22, .19, IRON)
            for y in (-.26, .26):
                box(x, y, eaves+3.55, .26, .26, .48, lin(0xA25337))
        # Two casements separated by a mullion, with projecting sills.
        for i in range(n+1):
            x = 2.56*(i-n/2)
            for z in (.82, eaves-1.76):
                if i == 1 and z < 1:
                    box(x, 3.43, 0, 1.13, .15, 2.14, trim)
                    box(x, 3.53, 1.31, .67, .08, .51, GLASS)
                    box(x, 3.7, -.23, 1.45, .6, .31, IRON)
                    continue
                box(x, 3.42, z, 1.37, .15, 1.4, CHALK)
                box(x, 3.5, z+.08, 1.22, .03, 1.23, GLASS)
                box(x, 3.54, z, .08, .06, 1.36, CHALK)
                box(x, 3.54, z+.76, 1.31, .06, .07, CHALK)
                box(x, 3.53, z-.08, 1.59, .31, .13, CHALK)
        box(0, 3.57, eaves-.14, width+.19, .2, .19, IRON)
        box(width*.5-.31, 3.55, -.4, .12, .14, eaves+.4, IRON)

    def village(self):
        for j, d in enumerate((42, 61, 77, 111, 128, 159, 172, 185, 218, 257, 270, 302, 343, 398, 449, 480)):
            self.cottage(d, (-12, -14, -12, -17)[j%4], j)
        for d,v,h in ((35,8,9), (99,-8,8), (196,-8,10), (211,-21,13), (236,-10,9),
                      (268,11,9), (325,-10,12), (351,24,7), (430,29,9), (461,-9,12)):
            self.tree(d,v,h)
        # Peveril Castle. The keep sits above a curtain wall descending the spur.
        at, yaw = site(self.k, 375, 66)
        base = self.ground(375, 66)
        stone, edge = lin(0xBDB19B), lin(0xD7CBAF)
        self.art.box(at(0,0,base-6), (12,12,18), yaw, stone)
        for side in (-1,1):
            for end in (-1,1):
                self.art.box(at(side*5.58,end*5.58,base-6), (1.56,1.55,18.6), yaw, edge)
            for z in (3.7, 8.7):
                self.art.box(at(-6.04,side*2.4,base+z), (.18,.83,1.8), yaw, GLASS)
                self.art.box(at(side*2.4,-6.04,base+z), (.83,.18,1.8), yaw, GLASS)
        for d in range(318, 430, 4):
            v = 59 + 6*math.sin((d-342)/24)
            self.art.box(self.on_bank(d,v,-4), (4.6,1.3,self.rng.uniform(5.9,7.1)),
                         site(self.k,d)[1], stone)

    def field_gate(self, d, v, width=4):
        at,h = site(self.k,d,v)
        z = self.ground(d,v)
        for x in (-width/2,width/2):
            self.art.box(at(x,0,z-.6), (.24,.24,2.04), h, WOOD)
        for i in range(5):
            beam(self.art, at(-width/2,0,z+.24+i*.23), at(width/2,0,z+.24+i*.23), .07, CHALK)
        beam(self.art, at(-width/2,0,z+.26), at(width/2,0,z+1.16), .09, CHALK)

    def place_board(self):
        # Raised lettering on the approach side of the timber board.
        at,h = site(self.k,4830,4.7)
        for v in (-1.2,1.2):
            self.art.box(at(0,v,-.5), (.19,.19,2.48), h, WOOD)
        self.art.box(at(-.16,0,1.06), (.2,3.05,.82), h, lin(0x603E2B))
        glyphs = {'W':(17,17,17,17,21,21,10), 'I':(14,4,4,4,4,4,14),
                  'N':(17,25,25,21,19,19,17), 'A':(14,17,17,31,17,17,17),
                  'T':(31,4,4,4,4,4,4), 'S':(15,16,16,14,1,1,30), 'P':(30,17,17,30,16,16,16)}
        for i,char in enumerate('WINNATS PASS'):
            for j,row in enumerate(glyphs.get(char,())):
                for n in range(5):
                    if row & (16 >> n):
                        y = 1.42 - .04*(i*6+n)
                        z = 1.68 - .06*j
                        self.art.face([at(-.28,y-u,z-v) for u,v in ((0,0),(0,.061),(.041,.061),(.041,0))],
                                      (CHALK,)*4)

    def pass_entrances(self):
        # Pale, low visitor building at Speedwell, its narrow gable facing the approach.
        at,h = site(self.k,4835,-10)
        wall = lin(0xF6F1E3)
        self.art.box(at(0,0,-1.65), (12,7,5.15), h, wall)
        self.art.roof(at(0,0,3.5),12,7,2.72,h,SLATE)
        self.art.face([at(-6.38,y,z) for y,z in ((-3.5,3.46),(0,6.04),(3.5,3.46))], (wall,)*3)
        for v in (-2.22,0,2.22):
            self.art.box(at(-6.45,v,.74), (.1,1.68,1.62), h, GLASS)
            self.art.box(at(-6.54,v,.7), (.22,1.87,.14), h, CHALK)
            self.art.box(at(-6.54,v,.7), (.13,.08,1.66), h, CHALK)
        # Gable vent and stone architrave.
        self.art.box(at(-6.45,0,3.79),(.13,.85,.91),h,GLASS)
        self.art.box(at(-6.54,0,3.71),(.24,1.05,.13),h,CHALK)
        self.art.box(at(-6.54,0,3.81),(.17,.07,.87),h,CHALK)
        self.art.box(at(-6.46,0,2.55), (.21,7.42,.31), h, lin(0x26504B))
        self.art.box(at(-2.33,3.52,-.2), (1.23,.24,2.64), h, lin(0x26504B))
        for x in (1,3.8):
            self.art.box(at(x,3.55,.77), (1.97,.17,1.6), h, GLASS)
            self.art.box(at(x,3.69,.73), (2.12,.32,.11), h, CHALK)
        self.place_board()
        # The yard and low fence tie the pale gable to the lane.
        gravel = lin(0x978F80)
        self.art.face([at(x,y,z) for x,y,z in ((-11,7.2,-.26),(-10,-5,-.25),(-3,-5,.05),(-2,7.2,.06))],
                      (gravel,)*4)
        for x in (-10,-8,-6.4):
            self.art.box(at(x,6.6,-.7),(.18,.18,1.53),h,WOOD)
        for z in (.25,.65):
            beam(self.art,at(-10,6.6,z-.12),at(-6.4,6.6,z),.11,WOOD)
        self.tree(4845,11,9)
        self.tree(4819,-19,10)
        for d in (4853,7878):
            at,h = site(self.k,d)
            self.art.box(at(0,0,.061), (3.7,5.54,.027), h, GLASS)
            for n in range(19):
                self.art.box(self.k.road.pos(d-1.72+n*.19,0,.10), (.086,5.36,.064), h, IRON)
            for side in (-1,1):
                for x in (-1.9,1.9):
                    self.art.box(at(x,side*3.3,-.5), (.22,.22,1.97), h, WOOD)
                    for z in (.53,.87,1.21):
                        beam(self.art,at(x,side*3.3,z),at(1.7*x,side*5.6,z),.13,WOOD)
                for z in (.55,1.05):
                    beam(self.art,at(-1.9,side*3.3,z),at(1.9,side*3.3,z),.085,IRON)
                self.field_gate(d,side*5.6,6.45)
        self.cottage(7912,-16,2)
        self.tree(7928,-14,8)
        self.tree(7862,16,11)

    def buttress(self, d, v, span, rise):
        """A rib of the reef. The cliff toe folds down the grassy bank.
        Inset the joints, projecting the next bed over the top of the last.
        """
        side = 1 if v > 0 else -1
        rng = self.rng
        sheer = rng.uniform(-.26,.27)
        sun = self.sun(d,v)
        columns = []
        dip = rng.uniform(-.23,.23)
        lip = lin(0xB5AE95 if side > 0 else 0x9A9788)
        moss = lin(0x73804B if side > 0 else 0x58623F)
        # Irregular joints taper the ends of the outcrop into the turf.
        for i in range(10):
            t = (i + (rng.uniform(-.32,.32) if 0<i<9 else 0))/9
            u = (t-.5)*span
            strength = math.sin(math.pi*t)**.58
            station = d+u
            off = v + side*(sheer*u - strength*3 + rng.uniform(-1.6,1.6))
            height = rise*strength*rng.uniform(.81,1.12)
            column = []
            fault = rng.uniform(-.19,.15)
            for scale, retreat in ((-.58,0),(.33,.13),(.36,.09),(.52,.23),(.56,.21),
                                   (.87,.26),(.94,.29),(1,.53),(-.41,.89)):
                # A ledge parallel to the dip, split vertically at each joint.
                along = station+scale*sheer*height
                across = off+side*retreat*height
                z = self.ground(station,off) + height*(scale+fault) + dip*u*strength
                column.append(self.k.road.pos(along,across,z-1))
            columns.append(column)
        for i,(a,b) in enumerate(zip(columns,columns[1:])):
            light = (.56+.44*sun)*rng.uniform(.55,1.12)
            for j in range(len(a)-1):
                pts = (a[j],b[j],b[j+1],a[j+1])
                if j in (1,3,5,6,7):
                    top = moss if j >= 6 or rng.random()<.24 else lip
                    lower = lin(0x625F53) if j<6 else lip
                    self.art.face(pts,(lower,lower,top,top))
                else:
                    u = i*span/72
                    picture(self.cliffs,pts,((u,0),(u+span/72,0),(u+span/72,rise/21),(u,rise/21)))
                    self.cliffs.colours[-4:] = [(s*light,s*light,min(1,s*light*1.12),1)
                                                for s in (.47,.42,.85,1.0)]


    def wildflowers(self, d, v):
        # Tufts of wiry grass and a few violet-blue Jacob's ladder flowers.
        stems = lin(0x38492D)
        seed = lin(0xABB160)
        petal = lin(0x998FD4)
        for i in range(13):
            dist, lane = d+self.rng.uniform(-.84,.84), v+self.rng.uniform(-.26,.26)
            at,_ = site(self.k,dist,lane)
            z = self.ground(dist,lane)
            h = self.rng.uniform(.36,.72)
            for j in (-1,0,1):
                tip = at(.041*j,.12*j,z+h*(1-.33*abs(j)))
                self.art.face((at(-.042,0,z-.06),at(.042,0,z-.06),tip),(stems,stems,seed))
                self.art.face((at(0,.035,z-.06),at(0,-.035,z-.06),tip),(stems,stems,seed))
            if i%3:
                for j in range(3):
                    y = .042*math.sin(i+j*4)
                    top = z+h-.045*j
                    self.art.face([at(.046*u,y-.084*w,top+.063*t)
                                   for u,w,t in ((1,0,-1),(0,1,0),(-1,0,1),(0,-1,0))],
                                  (lin(0x524277),petal,lin(0xC3BFE7),petal))

    def scree(self, d, side, reach):
        # A loose fan of angular limestone splinters, thinning towards the verge.
        for i in range(39):
            t = self.rng.random()
            v = side*(4.6+reach*t)
            dist = d+self.rng.uniform(-1,1)*(12-7*t)
            at,_ = site(self.k, dist, v)
            size = (.18+1.18*t)*self.rng.uniform(.49,1.45)
            z = self.ground(dist,v)
            colour = lin(self.rng.choice((0xA6A191,0xC0B9A0,0x948E7B,0xCCC8B2)))
            foot = lin(0x555346)
            rim = [at(x*size,y*size,z-size*.63) for x,y in ((-1,.22),(-.5,-.71),(.76,-.63),(.9,.56),(-.15,.83))]
            tip = at(.3*size,side*size*.36,z+size*self.rng.uniform(.38,1.05))
            for j in range(5):
                self.art.face((rim[j-1],rim[j],tip), (foot,colour if j%2 else foot,colour))

    def limestone(self):
        for side in (-1,1):
            # Leave some amphitheatres completely grassed between groups of reefs.
            d = 4925
            while d < 7790:
                v = self.rng.uniform(18,36)
                self.buttress(d, v*side, self.rng.uniform(32,74), self.rng.uniform(10,25))
                self.buttress(d+20, side*(v+24), self.rng.uniform(53,103), self.rng.uniform(16,38))
                self.scree(d, side, v-8)
                d += self.rng.uniform(82,164)
        for d,v,span,rise in ((5015,13,43,18), (5070,-16,51,22), (6413,19,39,23),
                              (6444,14,32,12), (6482,-24,56,31), (7092,-15,43,22),
                              (7120,18,54,17), (7167,-26,67,29), (7480,26,52,19)):
            self.buttress(d,v,span,rise)
            self.scree(d,1 if v>0 else -1,abs(v)-8)
        for d,v in ((6379,-3.31), (6386,-3.8), (6397,3.48), (6409,3.57), (6423,-3.41),
                    (7057,3.8), (7062,-3.47), (7067,3.37), (7075,-3.45), (7087,3.61),
                    (12982,-3.91), (12988,-4.3), (9861,4.1), (9865,4.2)):
            self.wildflowers(d,v)
        self.tree(5428,-11,8)
        self.tree(5982,-9,7)
        # Birch and hazel stay scattered along the valley floor.
        for d,v in ((4951,13), (5256,-19), (6398,10), (6445,-11), (6990,9), (7098,-9), (7310,-12)):
            for i in range(4):
                self.hedge(d+i*1.17,v+.54*math.sin(i))
        # The two yellow grit boxes are waypoints on the way to the steepest bend.
        for d in (5850,7074):
            at,h = site(self.k,d,3.7)
            z = self.ground(d,3.7)
            self.art.box(at(0,0,z-.22),(1.18,.79,.88),h,lin(0xFDC039),foot=.96)
            self.art.box(at(0,0,z+.62),(1.32,.87,.14),h,lin(0xF1BB43))
            self.art.box(at(0,-.44,z+.51),(.27,.09,.18),h,IRON)

    def great_ridge(self):
        """A scalloped head scarp. Thin mudstone beds weather back below the
        harder sandstone ledges. The whole ridge is continuous around the bend.
        """
        prev = None
        sections = ((78,-.33), (103,.19), (140,.43), (153,.53), (156,.61), (164,.64),
                    (166,.69), (173,.74), (175,.8), (184,.85), (186,.91), (192,.94),
                    (196,.97), (202,1), (263,.88), (310,.5), (391,-.5))
        for j in range(123):
            d = 9620+j*6
            crest = math.exp(-((d-10070)/(214 if d<10070 else 154))**2)
            height = 11+95*crest+3*math.sin(d*.04)
            gully = abs(math.sin(d*.042)*math.cos(d*.013))**2
            row = []
            for i,(offset,rise) in enumerate(sections):
                relief = 28*gully + 7*math.sin(d/21+i*.4)
                lip = self.rng.uniform(-3.3,3.3) if 2<i<13 else 0
                v = offset + relief + lip
                z = rise*height + lip + (1-gully)*5*math.sin(d/12+i/7)
                row.append(self.k.road.pos(d,v,z))
            if prev:
                for i in range(len(row)-1):
                    pts = (prev[i],row[i],row[i+1],prev[i+1])
                    if i in (0,1,12,13,14,15):
                        shades = (0x6E8247,0x98A354,0x97A65B)
                    elif i in (4,8,10) and gully<.49 and math.cos(d*.08+i*.5) > -.43:
                        shades = (0x9E8068,0xCFB18B,0xB6956D)
                    else:
                        shades = (0x655448,0x96816B,0x796250)
                    shadow = lin(shades[0])
                    light = lin(shades[1 if gully<.62 else 2])
                    self.art.face(pts,(shadow,shadow,light,light))
            prev = row
        self.field_gate(9872,5.8)
        self.wall([(9860+i*2,5.8) for i in range(6)],.58)
        at,h = site(self.k,9867,5.7)
        self.art.box(at(0,0,-.46),(.19,.2,2.82),h,WOOD)
        self.art.box(at(0,.42,1.98),(.14,1.38,.29),h,lin(0xB7986A))
        self.art.face([at(-.08,1.1,1.95), at(-.08,1.1,2.31), at(-.08,1.43,2.13)], (CHALK,)*3)
        for i in range(5):
            self.art.box(at(3.4+i*.09,1.5+i*.55,-.22),(.89,.73,.25+i*.06),h,WOOD)

    def wall(self, points, height):
        """A battered drystone wall, narrower above, with rough upright coping."""
        cross = []
        for d,v in points:
            crown = height+self.rng.uniform(-.075,.075)
            section = [self.on_bank(d,v+y,z) for y,z in
                       ((-.39,-.62),(-.26,crown),(.26,crown),(.39,-.62))]
            if cross:
                for i in range(3):
                    pts = (cross[i],section[i],section[i+1],cross[i+1])
                    if i==1:
                        self.art.face(pts, (lin(0xA6A08A),)*4)
                    else:
                        picture(self.cliffs, pts, ((0,0),(1,0),(1,.5),(0,.5)))
                for t in (.16,.5,.84):
                    a = last_d + t*(d-last_d)
                    b = last_v + t*(v-last_v)
                    yaw = site(self.k,a)[1] + math.atan2(v-last_v,d-last_d)
                    span = math.hypot(d-last_d,v-last_v)
                    self.art.box(self.on_bank(a,b,height-.16),
                                 (span*.29,.55,self.rng.uniform(.24,.43)),yaw,
                                 lin(self.rng.choice((0xA7A090,0x938D79,0xB3AA99))))
            cross = section
            last_d,last_v = d,v

    def pastures(self):
        for start,end in ((32,526),(4450,4822),(7890,8170),(12400,13130)):
            for side in (-1,1):
                if side<0 and start>12000:
                    continue
                self.wall([(d,side*(4.8+.24*math.sin(d/31))) for d in range(start,end,3)],.79)
        # Staggered boundaries climb obliquely away from the road. The longest
        # narrow fields are at the Hope end of the ride.
        for d in (660,903,1056,1266,1473,1732,2250,2556,3170,3660,4010,4320,
                  8260,8580,9120,10950,11300,11730,12110,12420,12630,12860,12997,13034,13133,13280):
            side = -1 if d>12000 or d%3 else 1
            self.wall([(d+2.1*i,side*(6+3.4*i)) for i in range(29)],.9)
            self.tree(d+7,side*13,self.rng.uniform(6,10))
            self.tree(d+41,side*36,self.rng.uniform(8,13))
        for d in (800,1650,2330,3220,4090,8570,10770,11840,13085):
            self.cottage(d,-39,d//10)
            self.tree(d-17,-27,13)
            self.tree(d+9,-35,11)
        # Mixed-height hedges fill the gaps between isolated field entrances.
        for start,end,side in ((62,108,-1), (143,166,-1), (193,236,-1), (275,346,1),
                               (667,756,1), (1082,1131,-1), (1612,1754,-1), (1915,2067,1),
                               (2640,2776,-1), (3100,3417,1), (3880,4062,-1), (4570,4621,-1),
                               (4730,4770,1), (7903,7930,-1), (8440,8610,1), (9060,9089,-1),
                               (10730,10836,1), (11862,12003,-1), (12760,12844,1), (12980,12992,-1)):
            d = start
            while d < end:
                v = side*(6.5+.4*math.cos(d/9))
                if self.rng.random()<.11:
                    self.tree(d,v*1.92,self.rng.uniform(6,10))
                self.hedge(d,v)
                d += self.rng.uniform(1.8,3.1)
        self.field_gate(12995,-5.5)
        self.tree(12991,-14,7)
        self.wall([(12997+i*3, -5.5) for i in range(26)],.7)
        self.wall([(12957+i*3, -5.5) for i in range(13)],.7)
        self.wall([(9874+i*3, 5.8) for i in range(33)],.66)
