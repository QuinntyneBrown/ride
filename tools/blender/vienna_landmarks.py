"""Vienna's squares and gardens. All measurements are in the road's local metres."""
import math
from arenberg import beam
from iten_landmarks import picture, site
from worldkit import lin

STONE, IVORY, SHADOW, IRON, BRONZE, COPPER, RED, GOLD, LAWN, LEAF, SLATE = map(lin, (
    0xCBBEA4, 0xFFF1D7, 0x787465, 0x384042, 0x41635A, 0x73A79B, 0xE42132,
    0xFFBE32, 0x82974B, 0x37572B, 0x464349))


def tree(mesh, at, index, height=14):
    a, b = ((0, .22), (.22, .48), (.48, .85), (.85, 1))[index % 4]
    half = height * (.38, .42, .54, .31)[index % 4]
    for axis in (0, 1):
        pts = [at(x if axis else 0, 0 if axis else x, z)
               for x,z in ((-half,-.16),(half,-.16),(half,height),(-half,height))]
        picture(mesh, pts, ((a,0),(b,0),(b,1),(a,1)))


def lawn_path(art, road, start, end, near, far, half, colour, up=0):
    # Ease from the near kerb to the set-back entrance, following the grade.
    def edge(i, sign):
        return road.pos(start + (end-start)*i/10 + sign*half, near+(far-near)*i/10, up)
    for i in range(10):
        art.face((edge(i,-1),edge(i,1),edge(i+1,1),edge(i+1,-1)), (colour,)*4)


def figure(art, at, x, y, z, size, tint):
    def p(u, v, w): return at(x + u*size, y + v*size, z + w*size)
    art.tube(p(0,0,0), .19*size,.1*size,.53*size,tint,tint,7)
    art.tube(p(0,0,.53),.1*size,.16*size,.29*size,tint,tint,7,cap=tint)
    art.tube(p(0,0,.81),.08*size,.07*size,.19*size,tint,tint,7,cap=tint)
    for s in (-1,1):
        beam(art,p(.12*s,0,.75),p(.17*s,-.08,.47+.09*s),.085*size,tint)


def city_square(k, art, trees, d, at, h):
    lawn_path(art,k.road,d-70,d,19,138,53,STONE)
    for side in (-1,1):
        for j in range(8):
            x = side * (5.6 + 3.94*j)
            for i, tone in enumerate((IVORY, RED)):
                art.box(at(x+(i-.5)*.96,-.48,10),(.98,.14,17+(j%4==3)*4),h,tone)
        for i in range(4):
            foot, yaw = site(k,d-57+i*15+side*44,39+i*18)
            for z,w,height in ((-.1,2,.35),(.25,1.44,2.4),(2.65,1.7,.28)):
                art.box(foot(0,0,z),(w,w,height),yaw,IVORY)
            figure(art,foot,0,0,2.93,2.2,IVORY)
    park_frame(k,trees,d,85)


def park_frame(k, trees, d, width):
    for row in range(4):
        for sign in (-1,1):
            for j in range(13):
                at,_ = site(k,d+sign*(width+row*12)-82+j*6,23+j*9+row%2*5)
                tree(trees,at,j+row+sign,13+(j*3+row)%8)


def church_lawn(k, art, trees, d):
    park_frame(k,trees,d,71)
    for side in (-1,1):
        lawn_path(art,k.road,d-80+side*49,d-side*32,19,127,1.8,STONE)
        for i in range(5):
            for delta in (0,1.65):
                at,h = site(k,d-104+i*9+side*(10+i*2)+delta,24+i*7+side*3)
                for x in (-.43,.43):
                    beam(art,at(x,-.44,-.14),at(x,.54,1.1),.067,SHADOW)
                    beam(art,at(x,.57,-.14),at(x,-.48,.47),.067,SHADOW)
                art.box(at(0,-.25,.3),(.84,.54,.11),h,RED)
                art.face([at(x,v,z) for x,v,z in ((-.42,0,.3),(.42,0,.3),
                                                    (.42,.54,1.1),(-.42,.54,1.1))],(RED,)*4)
