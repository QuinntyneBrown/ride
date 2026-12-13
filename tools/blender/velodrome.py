"""London's cable-net arena, built once around the 250 metre measurement line."""
import math
from aguascalientes import THEME as TRACK, banking, point, track_bike
from arenberg import beam
from iten_landmarks import picture, pictured
from worldkit import Painted, lin

THEME={**TRACK,'sample_step':2,'road_half_width':3.8,'haze':0xD2CCC2,
       'fill':[0xF4F1EA,0xCABCA4],'light':[0xFFF7EC,1.32]}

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


def scenery(k):
    art=Painted(k);boards=pictured(k,'LeePine');stands=pictured(k,'LeeStands')
    glass=pictured(k,'LeeGlass');staff=pictured(k,'LeeTeam');banners=pictured(k,'LeeBanners')
    cream,coal,cedar,rail,silver,blue=map(lin,(0xECE2C5,0x31353A,0x977455,0x414A51,0xA4A9AA,0x9CBBD2))
    def quad(mesh,pts,uv):
        picture(mesh,pts,uv)
    track(art, boards)
    def level(d,v,z):
        x,y,_=point(d,v);return x,y,z
    for d in range(250):
        base=[on_board(t,6.78,z) for t,z in ((d,0),(d+1,0),(d+1,.85),(d,.85))]
        idx=(d//8)%4;u=(idx+1-d%8/8)/4;v=u-1/32
        quad(banners,base,((u,0),(v,0),(v,1),(u,1)))
        quad(glass,[on_board(t,6.78,z) for t,z in ((d,.85),(d+1,.85),(d+1,1.4),(d,1.4))],((0,0),(1,0),(1,1),(0,1)))
        if d%3==0:
            beam(art,on_board(d,6.78,.85),on_board(d,6.78,1.4),.05,silver)
        beam(art,on_board(d,6.78,1.4),on_board(d+1,6.78,1.4),.05,rail)
        for r in range(12):
            inner=9+r*.85
            def seat(t,v,up=0):
                return level(t,v,point(t,8)[2]+.58+r*.53+up)
            a,b=seat(d,inner),seat(d+1,inner)
            art.face((a,b,seat(d+1,inner+.85),seat(d,inner+.85)),(coal,)*4)
            art.face((a,seat(d,inner,-.51),seat(d+1,inner,-.51),b),(rail,)*4)
            if r%2==0 and d%5==0 and d%25!=0:
                # The terrace follows the banking. A wide atlas spans adjacent seats.
                e=d+5;idx=(d//5+r)%3;u=idx/3;v=u+1/3
                quad(stands,[seat(t,inner,z) for t,z in ((d,0),(e,0),(e,1.6),(d,1.6))],((u,0),(v,0),(v,1),(u,1)))
    art.box((0,0,-1.3),(151,99,.79),0,blue)
    # Timber soffit and suspension cables form the saddle visible from either straight.
    def roof(x,y):
        return x,y,16.9+6.5*(x/75)**2-2.8*(y/48)**2
    for x in range(-75,75,3):
        for y in range(-48,48,6):
            a,b,c,e=roof(x,y),roof(x+3,y),roof(x+3,y+6),roof(x,y+6)
            col=lin((0xB49A77,0xAD916F,0xAB906F,0xB39876)[(x//3)%4])
            art.face((a,e,c,b),(col,)*4)
    for x in range(-72,73,8):
        for y in range(-48,48,8):
            a=roof(x,y);b=roof(x,y+8)
            beam(art,(a[0],a[1],a[2]-.19),(b[0],b[1],b[2]-.19),.11,silver)
    for y in range(-44,45,8):
        for x in range(-75,75,10):
            a=roof(x,y);b=roof(x+10,y);beam(art,(x,y,a[2]-.32),(x+10,y,b[2]-.32),.10,rail)
            if y in (-28,28,-12,12):
                art.box((x,y,a[2]-.75),(2.4,.65,.35),0,rail)
                art.box((x,y,a[2]-.83),(2.25,.6,.1),0,lin(0xFFFAE2))
    for side in (-1,1):
        for x in range(-74,75,4):
            z=roof(x,48*side)[2]
            art.box((x,48*side,-1),(4,.6,z+1),0,cedar)
            art.box((x,47.63*side,z-3.5),(3.84,.10,2.4),0,lin(0xBDCED3))
        art.box((side*75,0,-.9),(.7,96,24),0,cedar)
        for j,x in enumerate((-20,-7,6,19)):
            y=side*10;art.box((x,y,-.5),(10,4.3,.06),0,lin(0x6F94AD))
            art.box((x,y+side*2,-.44),(10,.13,1),0,cream)
            art.box((x+5,y,-.44),(.12,4,1),0,rail)
            for n in (0,1):track_bike(art,x+n*1.9,y-.4,-.43,lin(0xC74942 if j%2 else 0x3E637E))
            w=1.35;z=-.43;u=(j%4)/4
            quad(staff,[(x-2+dx,y+.4,z+h) for dx,h in ((-w/2,0),(w/2,0),(w/2,2.05),(-w/2,2.05))],((u,0),(u+.25,0),(u+.25,1),(u,1)))
        art.box((side*39+.18*side,-side*18,5),(0.38,13.4,4.82),0,coal)
        for dy in (-5,5):beam(art,(side*39,-side*18+dy,9.8),(side*39,-side*18+dy,roof(side*39,-side*18+dy)[2]),.11,rail)
    return {'efforts':0}
