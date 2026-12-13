"""Fixed landmarks for the Wicklow Gap. Use the same route tangents as the road."""
import math

from arenberg import beam
from iten_landmarks import site
from worldkit import lin


def hollywood(k, art):
    # Four bays, limewash, sash windows and the forge porch of Hollywood Upper.
    centre, h = site(k, 174, 12)
    angle = -.63
    h += angle
    def at(x, y, z):
        return centre(x*math.cos(angle)-y*math.sin(angle),
                      y*math.cos(angle)+x*math.sin(angle), z)

    lime, slate, pot, glass, red = map(lin, (0xF8E9CA, 0x465460, 0xAB5840, 0x203845, 0xB03827))
    art.box(at(0, 0, -1), (13, 5.5, 4.9), h, lime)
    art.roof(at(0, 0, 3.9), 13, 5.5, 2.15, h, slate)
    for x in (-5.6, 1):
        art.box(at(x, 0, 5), (.85, .87, 1.88), h, lime)
        art.box(at(x, 0, 6.84), (.98, .99, .15), h, slate)
        for dx in (-.18, .18):
            art.tube(at(x+dx, 0, 6.98), .13, .12, .38, pot, pot, 7, cap=slate)
    for x in (-5, 1.2, 4.6):
        art.box(at(x, -2.78, 1.52), (1.33, .10, 1.60), h, glass)
        art.box(at(x, -2.86, 1.42), (1.64, .29, .11), h, slate)
        art.box(at(x, -2.86, 2.31), (1.35, .08, .08), h, lime)
        art.box(at(x, -2.86, 1.55), (.07, .08, 1.56), h, lime)
    art.box(at(-2, -3.4, -.5), (2.5, 1.5, 3.54), h, lime)
    art.roof(at(-2, -3.4, 3), 1.5, 2.5, .7, h+math.pi/2, slate)
    art.box(at(-2, -4.2, .64), (1.25, .13, 2.16), h, red)
    for s in (-1, 1):
        art.box(at(-6.53, s*1.4, 1.55), (.1, 1, 1.48), h, glass)
        art.box(at(-6.6, s*1.4, 2.26), (.1, 1.02, .08), h, lime)


def intake(k, art):
    # The access truss ends at a separate cylinder rising out of the water.
    at, h = site(k, 8680, 90)
    wet, stone, iron, rail = map(lin, (0x434946, 0xBCB8AA, 0x344B50, 0xCCD6CB))
    art.tube(at(109, 0, -7), 6.1, 5.7, 11.2, wet, stone, 24, cap=stone)
    for height, radius in ((-4.8, 6.2), (3.6, 6.4), (4.45, 6.4)):
        art.tube(at(109, 0, height), radius, radius, .36, iron, stone, 24, cap=stone)
    art.box(at(109, 0, 4.72), (6, 4.7, 2.54), h, stone)
    art.box(at(109, 0, 7.25), (6.5, 5.3, .33), h, iron)
    art.box(at(109, -2.38, 5.4), (4.7, .15, 1.03), h, iron)
    def lip(angle, height):
        return at(109+6*math.cos(angle), 6*math.sin(angle), height)

    for j in range(24):
        a = j*math.tau/24
        beam(art, lip(a, 4.8), lip(a, 6), .1, rail)
        beam(art, lip(a, 6), lip(a+math.tau/24, 6), .11, rail)
    art.box(at(146, 0, 2.84), (62, 3.85, .33), h, iron)
    for side in (-1, 1):
        for z in (0, 3.3, 4.34):
            art.box(at(146, side*1.82, z), (62, .28, .22), h, rail)
        for i in range(16):
            x, v = 115+i*3.875, side*1.82
            beam(art, at(x, v, .1), at(x, v, 4.34), .21, iron)
            beam(art, at(x, v, i%2*3.12), at(x+3.875, v, (1-i%2)*3.12), .23, rail)
    for x in (135, 156, 176):
        art.box(at(x, 0, -8), (2, 4, 8.18), h, stone)


def glendalough(k, art, base):
    """A stepped round tower, the belfry on the gable and the enclosure."""
    at, h = site(k, 14951, -55)
    dark, slate, schist, trim, moss = map(lin, (0x262528, 0x505253, 0x82786A, 0xCEC2AA, 0x8D8C63))

    def box(x, y, z, dx, dy, dz, tint):
        art.box(at(x, y, z+base), (dx, dy, dz), h, tint)

    def cap_and_openings(x, y, z, radius):
        for i in range(4):
            a = i*math.pi/2
            window = at(x+radius*math.cos(a), y+radius*math.sin(a), base+z-radius)
            art.box(window, (.09, .34*radius, .68*radius), h+a, dark)
        art.tube(at(x, y, base+z), radius+.12, radius+.12, .22, dark, trim, 16)
        art.tube(at(x, y, base+z+.22), radius+.13, .04, 2.16*radius, slate, schist, 16)

    art.tube(at(0, 0, base-.5), 2.82, 2.58, .9, slate, trim, 16)
    for j in range(26):
        radius = 2.42-.012*j
        tint = trim if j in (7, 13, 19, 25) else schist
        art.tube(at(0, 0, base+j), radius, radius-.012, 1, schist, tint, 16)
    cap_and_openings(0, 0, 26, 2.12)
    box(-2.38, 0, 3.5, .14, .87, 1.65, dark)
    def voussoir(a, r):
        return at(-2.47, r*math.cos(a), base+5.1+r*math.sin(a))

    for j in range(10):
        a, b = math.pi*j/10, math.pi*(j+1)/10
        art.face((voussoir(a,.46), voussoir(a,.69), voussoir(b,.69), voussoir(b,.46)), (trim,)*4)
    for j, z in enumerate((8, 12, 16, 20)):
        a = (1, 2, -1, 0)[j]*math.pi/2
        r = 2.42-.012*z
        art.box(at(r*math.cos(a), r*math.sin(a), base+z), (.12, .44, .86), h+a, dark)

    at, h = site(k, 14951, -40)
    # The small round belfry rises from the roof of St Kevin's Church.
    box(-10, 10, -2, 10, 6, 6.5, schist)
    box(-10, 10, 4.42, 10.4, 6.3, .23, trim)
    art.roof(at(-10, 10, base+4.6), 10, 6, 4.8, h, slate)
    art.tube(at(-14, 10, base+5), 1.42, 1.11, 7.6, schist, trim, 14)
    cap_and_openings(-14, 10, 12.6, 1.12)
    box(-15.08, 10, .22, .15, 1.34, 2.65, dark)
    for i in range(9):
        x, y = -11+i*3.2, 3.5+1.3*math.sin(i*2.3)
        box(x, y, -1.1, .39, .84, 2.48, (trim, moss, schist)[i%3])
    box(6, 8, -.85, .52, .55, 4.23, trim)
    box(6, 8, 2.41, .53, 1.92, .4, trim)

