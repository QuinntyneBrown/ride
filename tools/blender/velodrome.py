"""London's cable-net arena, built once around the 250 metre measurement line."""
import math
from aguascalientes import THEME as TRACK, banking, point
from arenberg import beam
from iten_landmarks import picture, pictured
from worldkit import Painted, lin

THEME = {
    **TRACK, 'sample_step': 2, 'road_half_width': 3.8, 'haze': 0xB3CDE3,
    'fill': [0xE9F2FF, 0xC3CEE0], 'light': [0xFFF6DF, 1.32],
}
STEEL, INK, RAIL = map(lin, (0xA0B4C6, 0x16263C, 0x445365))
UV = ((0, 0), (1, 0), (1, 1), (0, 1))


def on_board(d, width, lift=0):
    """Distances on the inclined surface, from the centre of the measuring line."""
    return point(d, width * math.cos(banking(d)), lift)


def track(art, boards):
    def stripe(d, e, lo, hi, paint, lift):
        quad = [on_board(t, w, lift) for t, w in ((d, lo), (d, hi), (e, hi), (e, lo))]
        art.face(quad, (paint,) * 4)

    black, red, blue, white = map(lin, (0x181920, 0xC3273B, 0x1855A1, 0xFFFFFB))
    # The 40 mm laths follow the ride, leaving a 20 cm margin up to the black line.
    edge, lip = -.22, -1.05
    for d in range(250):
        # Share edges instead of layering paint on top of the triangulated bank.
        # On the transitions the diagonal of a single wide face clips thin lines.
        for low, high in ((edge, -.02), (.02, .63), (.67, 2.23), (2.27, 6.78)):
            spans = ((d, low), (d, high), (d+1, high), (d+1, low))
            picture(boards, [on_board(t, w) for t, w in spans], [(w, t*45/250) for t, w in spans])
        stripe(d, d+1, lip, edge, lin(0x62B8FC), 0)
        for offset, colour in ((-.02, black), (.63, red), (2.23, blue)):
            stripe(d, d+1, offset, offset+.04, colour, 0)
        if d % 5 == 0:
            stripe(d, d+.04, edge if d % 10 == 0 else -.13, 0, black, .018)

        # A raised dark-blue apron meets the pale band without cutting through
        # the flat infield on the 42-degree banking.
        a, b = [on_board(t, lip) for t in (d, d+1)]
        left, right = [(*point(t, -4.35)[:2], .81) for t in (d, d+1)]
        art.face((left, a, b, right), (lin(0x28476F), lin(0x3C639A), lin(0x3C639A), lin(0x28476F)))
        art.face((left, right, (*right[:2], -.55), (*left[:2], -.55)), (lin(0x335479),)*4)

    # One black finish, centred in a 72 cm white band. The opposite pursuit
    # marker and the two sprint splits are narrow white lines.
    stripe(-.36, .36, edge, 6.78, white, .023)
    stripe(-.02, .02, edge, 6.78, black, .032)
    for d, width in ((50, 7), (125, 4), (150, 4)):
        stripe(d-.02, d+.02, edge, edge+width, white, .025)


def panel(mesh, corners, tile, a=0, b=1):
    """Two columns of four strips. Leave a small gutter for texture filtering."""
    x, y = tile % 2, tile // 2
    u, v = (x + .003 + .994*a)/2, (x + .003 + .994*b)/2
    bottom, top = 1 - (y+.985)/4, 1 - (y+.015)/4
    picture(mesh, corners, ((u, bottom), (v, bottom), (v, top), (u, top)))


def flat(d, across, z):
    return (*point(d, across)[:2], z)


def roof(x, y, down=0):
    # The long edges rise over the straights. Both ends dip to the glazed concourse.
    return x, y, 18.7 + 6.2*(y/46)**2 - 5.8*(x/69)**2 - down


def terraces(art, fans, lights, glass):
    for d in range(250):
        e = d + 1
        outer = lambda t, h: on_board(t, 6.78, h)
        u = (d % 10) / 10
        panel(lights, [outer(t, z) for t, z in ((e, 0), (d, 0), (d, .9), (e, .9))],
              (d//10) % 4, .9-u, 1-u)
        picture(glass, [outer(t, z) for t, z in ((d, .9), (e, .9), (e, 1.4), (d, 1.4))], UV)
        beam(art, outer(d, 1.4), outer(e, 1.4), .05, RAIL)
        if d % 3 == 0:
            beam(art, outer(d, .9), outer(d, 1.4), .044, STEEL)
        # A dark ledge between the rail and the continuous lower tier.
        art.face((outer(d, 0), outer(e, 0), flat(e, 8, outer(e, 0)[2]),
                  flat(d, 8, outer(d, 0)[2])), (INK,)*4)

        # The window ribbon separates the two decks. At the bend apex it sits under the roof.
        panel(lights, [flat(t, 18, z) for t, z in ((e, 8.65), (d, 8.65), (d, 11.85), (e, 11.85))],
              6, .9-u, 1-u)
        if d % 4 == 0:
            beam(art, flat(d, 17.9, 8.6), flat(d, 17.9, 11.9), .22, RAIL)
        wall = [flat(t, 23, 11.75) for t in (d, e)]
        art.face((*wall[::-1], roof(*wall[0][:2], -1), roof(*wall[1][:2], -1)),
                 (RAIL, RAIL, INK, INK))
        art.face((flat(d, 15, 11.7), flat(e, 15, 11.7), *wall[::-1]), (INK,)*4)
        panel(lights, [flat(t, 15, z) for t, z in ((e, 11.35), (d, 11.35), (d, 12), (e, 12))],
              (d//10+2) % 4, .9-u, 1-u)

    # One block every 1/32 lap with a stair aisle on the right. A single two-row
    # spectator card follows each riser pair, including the changing rake at the turns.
    for block in range(32):
        for upper in (False, True):
            slot = min(block % 16, 15 - block % 16)
            rows = max(0, min(12, 24 - 4*slot)) if upper else 8
            for row in range(rows):
                def seat(t, r=row, push=0, rise=0):
                    if upper:
                        return flat(t, 15.2+.73*r+push, 12+.50*r+rise)
                    base = on_board(t, 6.78)[2]
                    return flat(t, 7.25+.89*r+push, base+(8.9-base)*(r+1)/8+rise)

                for part in range(8):
                    d = (8*block + part)*250/256
                    e = d + 250/256
                    aisle = part == 7
                    tone = STEEL if aisle else RAIL
                    art.face((seat(e), seat(d), seat(d, row-1, .02), seat(e, row-1, .02)), (tone,)*4)
                    if aisle:
                        beam(art, seat(d, rise=.05), seat(e, rise=.05), .054, lin(0xFFCF69))
                        if row % 2 == 0:
                            beam(art, seat(d), seat(d, rise=.96), .049, STEEL)
                        beam(art, seat(d, rise=.96), seat(d, row-1, rise=.96), .053, STEEL)
                    if aisle or row % 2:
                        continue
                    # Offset neighbouring rows so the same spectators never form columns.
                    index = (part + 2*block + 3*(row//2)) % 7
                    left, right = index/7, (index+1)/7
                    picture(fans, [seat(t, push=.14, rise=h) for t, h in
                                   ((e, -.19), (d, -.19), (d, 1.75), (e, 1.75))],
                            ((left, 0), (right, 0), (right, 1), (left, 1)))


def ceiling(art, lights):
    soffit = [lin(c) for c in (0xA79887, 0xAC9B85, 0xB4A693, 0xAC9F8D)]
    # Eight 100 m strips run parallel to the straights. The cable grid narrows at the lights.
    centres = (-31.5, -22.5, -13.5, -4.5, 4.5, 13.5, 22.5, 31.5)
    edges = [-49, -45.5, -42, -38.5, -35, -32.5]
    for y in centres:
        edges.extend((y+1, y+4.5, y+8))
    edges.extend((43, 46.5, 50))
    for x in range(-75, 75, 5):
        for y, far in zip(edges, edges[1:]):
            corners = (roof(x, y), roof(x+5, y), roof(x+5, far), roof(x, far))
            if far-y == 2 and -50 <= x < 50:
                panel(lights, corners, 7)
            else:
                art.face(corners[::-1], (soffit[int(y+53) % 4],)*4)
            beam(art, roof(x, y, .12), roof(x+5, y, .12), .10, INK)
    for i in range(-20, 21):
        x = i*3.5
        for y, far in zip(edges, edges[1:]):
            beam(art, roof(x, y, .16), roof(x, far, .16), .068, RAIL)
        for y in (-36, -27, -18, -9, 9, 18, 27, 36):
            if abs(x) > 50 or abs(x) > 34 and abs(y) > 29:
                continue
            z = roof(x, y, .75)[2]
            beam(art, (x, y, z), roof(x, y), .086, RAIL)
            art.box((x, y, z), (1.2, .7, .33), 0, INK)
            # Painted boxes have no underside. The lit face is an independent luminous quad.
            panel(lights, [(x+dx, y+dy, z-.012) for dx, dy in
                            ((-.53, -.27), (.53, -.27), (.53, .27), (-.53, .27))], 7, .06, .2)
            if i % 4 == 0 and abs(y) == 18:
                for j in range(3):
                    art.box((x, y, z-.86-.35*j), (.65, .55, .32), 0, INK)
                beam(art, (x, y, z), (x, y, z-.62), .095, RAIL)
        for y in (-27, -18, -9, 9, 18, 27):
            beam(art, roof(x, y, .38), roof(x+3.5, y, .38), .16, RAIL)

    # Close the service recess above the top rows on both straights.
    for side in (-1, 1):
        for i in range(-10, 11):
            x, y = i*3.5, side*44
            beam(art, (x, y, 17.8), roof(x, y), .16, RAIL)

    # Official timing positions. The live screens sit on the inner face.
    for x in (-44, 44):
        for y in (-21, 21):
            angle = math.atan2(-x, y)
            dx, dy = math.cos(angle), math.sin(angle)
            art.box((x+.2*x/49, y+.2*y/49, 8.32), (5.99, .32, 3.36), angle, INK)
            for sign in (-1, 1):
                u, v = x+sign*2.2*dx, y+sign*2.2*dy
                beam(art, (u, v, 11.63), roof(u, v), .105, RAIL)

    # Pennants hang beneath the lighting rail, clear of both timing sightlines.
    colours = ((0x1B438F, 0xFFFFF4, 0xDF384D), (0x101824, 0xCC2649, 0xFFC71A),
               (0x1F9B64, 0xF4F4E8, 0xDA234A), (0x1B438F, 0xFFF2AC, 0xDF384D))
    for side in (-1, 1):
        y = side * 27
        for i in range(-7, 8):
            x = i*3.5
            z = roof(x, y, 1.52)[2]
            # Brass clips hang the pennants from the lighting rail.
            beam(art, roof(x, y, .38), (x, y, z), .046, STEEL)
            for k, c in enumerate(colours[i % len(colours)]):
                a = x-1.23+.82*k
                art.face(((a, y, z), (a+.82, y, z), (a+.82, y, z-1.59), (a, y, z-1.59)),
                         (lin(c),)*4)


def hanging_bike(art, x, y, paint):
    """Cross the shared rack, with each saddle balanced on the 1.7 m steel rail."""
    # A carbon rear disc and an open front race wheel, both with rounded ground clearance.
    for hub in (-.31, .69):
        for step in range(16):
            a, b = (i*math.tau/16 for i in (step, step+1))
            def rim(theta, r):
                return x, y+hub+r*math.sin(theta), .65+r*math.cos(theta)
            inner = .013 if hub < 0 else .26
            face = (rim(a, .34), rim(b, .34), rim(b, inner), rim(a, inner))
            art.face(face, (INK, INK, RAIL, RAIL))
            art.face(face[::-1], (RAIL, RAIL, INK, INK))
            if step%4 == 0:
                beam(art, rim(a, .30), rim(a, 0), .025, STEEL)
    a, b = (x, y-.31, .65), (x, y+.69, .65)
    top, stem, crank = (x, y+.02, 1.21), (x, y+.56, 1.09), (x, y+.15, .59)
    for u, v in ((a, top), (a, crank), (top, stem), (stem, b), (stem, crank), (top, crank)):
        beam(art, u, v, .051, paint)
    art.box((x, y, 1.21), (.12, .28, .05), 0, INK)
    art.box((x, y+.61, 1.1), (.41, .06, .07), 0, INK)


def infield(art, crew, lights, glass):
    deck = -.5
    art.box((0, 0, -1.3), (151, 99, .79), 0, lin(0x91ABC9))
    for d in range(250):
        e = d+1
        if d % 125 in range(10, 14):
            continue
        rail = lambda at, h: flat(at, -4.35, h)
        picture(glass, [rail(t, z) for t, z in ((d, .81), (e, .81), (e, 1.87), (d, 1.87))], UV)
        beam(art, rail(d, 1.87), rail(e, 1.87), .067, STEEL)
        beam(art, rail(d, .88), rail(e, .88), .09, INK)
        if d % 2 == 0:
            beam(art, rail(d, .82), rail(d, 1.88), .038, STEEL)

    def staff(x, y, item, face=1, base=deck):
        w = .57 * face
        picture(crew, [(x+u, y, base+h) for u, h in
                       ((-w, 0), (w, 0), (w, 1.88), (-w, 1.88))],
                [(a/4, b) for a, b in ((item, 0), (item+1, 0), (item+1, 1), (item, 1))])

    # A short warm-up oval on the sunken floor, inside the two banks of team pens.
    for i in range(80):
        def oval(step, width):
            a = math.tau * step / 80
            return (27+width)*math.cos(a), (5.3+width)*math.sin(a), deck+.01
        art.face((oval(i, 0), oval(i, 1.7), oval(i+1, 1.7), oval(i+1, 0)), (lin(0x236E99),)*4)
        beam(art, oval(i, 1.7), oval(i+1, 1.7), .085, STEEL)

    for side in (-1, 1):
        # Paired stair openings in the inner glass.
        x = -12*side
        for n in range(7):
            art.box((x, side*(17.5-n*.29), deck), (3.95, .3, 1.31-n*.18), 0, STEEL)
        for dx in (-1.95, 1.95):
            beam(art, (x+dx, side*17.65, 1.87), (x+dx, side*15.56, .68), .073, STEEL)

        # Pen fronts face each straight. Leave space for the animated trainer at x=-29.
        for j in range(7):
            x, y = (j-3)*8.1, side*11.7
            paint = lin(0xD83B57 if j%2 == 0 else 0x21609A)
            art.box((x, y, deck), (7.95, 6.6, .05), 0, lin(0x51779D))
            art.box((x+3.94, y, deck), (.10, 6.65, 1.04), 0, paint)
            art.box((x+3.94, y, .54), (.12, 6.65, .055), 0, STEEL)
            art.box((x, y+side*3.2, deck), (7.94, .10, 1), 0, paint)
            panel(lights, [(x-u*side, y+side*3.26, deck+z) for u, z in
                           ((-3.95, .02), (3.95, .02), (3.95, 1), (-3.95, 1))], 4+j%2)
            # Hanging bikes, steel A-frames, tool cases, coaches and waiting riders.
            a = x + 1.7
            beam(art, (a-1.5, y, 1.2), (a+1.5, y, 1.2), .055, STEEL)
            for dx in (-1.5, 1.5):
                for dy in (-.75, .75):
                    beam(art, (a+dx, y+dy, deck+.05), (a+dx, y, 1.2), .055, STEEL)
            for dx in (-.93, 0, .93):
                hanging_bike(art, a+dx, y, paint if dx else STEEL)
            staff(x-1.6, y+side*1.2, (j+side)%4, side)
            staff(x+.6, y-side*1.85, (j+1)%4, -side)
            staff(x-2.85, y+side*2.22, (j+2)%4, side)
            art.box((x-2.95, y, deck), (1.1, .72, .84), 0, RAIL)
            art.box((x-2.95, y, .33), (1.12, .74, .06), 0, STEEL)
            art.box((x-2.75, y, .4), (.43, .46, .29), 0, paint)

    # Race officials on the home-straight rostrum, clear of moving riders.
    art.box((-1.1, -16.8, deck), (3.45, 1.6, 1.31), 0, RAIL)
    staff(-1.15, -16.88, 1, -1, .81)
    staff(-2.42, -16.54, 2, 1, .81)
    staff(-30.6, 13.4, 1)
    art.box((-29.1, 13.8, deck), (2.57, 1.22, .06), 0, lin(0x108FB1))


def scenery(k):
    art = Painted(k)
    glass, lights = pictured(k, 'LeeGlass'), pictured(k, 'LeeBanners')
    track(art, pictured(k, 'LeePine'))
    terraces(art, pictured(k, 'LeeStands'), lights, glass)
    ceiling(art, lights)
    infield(art, pictured(k, 'LeeTeam'), lights, glass)
    return {'efforts': 0}
