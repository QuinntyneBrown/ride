"""Two lakeside laps of Hyde Park, with fixed shore, boats, bridge, trees and lawns."""
import math
from arenberg import beam
from iten_landmarks import pictured,picture
from worldkit import Painted,lin,smooth

LAP=3318.75
RADIUS=109.
STRAIGHT=(LAP-2*math.pi*RADIUS)/2
PROFILE=[[0, 19], [480, 19.6], [920, 20.6], [1220, 21], [1440, 23.2], [1620, 21], [2140, 19.2], [2700, 19.8], [3060, 19.2], [3318.75, 19]]


def elevation(d):
    q=d%LAP
    for (a,z),(b,w) in zip(PROFILE,PROFILE[1:]):
        if q<=b:return z+(w-z)*smooth(a,b,q)


def centre(d):
    q=d%LAP
    if q<STRAIGHT:return q,0,0
    q-=STRAIGHT
    if q<math.pi*RADIUS:
        a=q/RADIUS
        return STRAIGHT+RADIUS*math.sin(a),RADIUS*(math.cos(a)-1),-a
    q-=math.pi*RADIUS
    if q<STRAIGHT:return STRAIGHT-q,-2*RADIUS,-math.pi
    a=math.pi+(q-STRAIGHT)/RADIUS
    return RADIUS*math.sin(a),RADIUS*(math.cos(a)-1),-a


def pos(d,side=0,up=0):
    x,y,h=centre(d)
    return x-side*math.sin(h),y+side*math.cos(h),elevation(d)+up


def route(course,theme,bc):
    st=bc.stages(course['plan']);length=st[-1]['to'];rows=[]
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;x,y,h=centre(d);dh=centre(d+.5)[2]-centre(d-.5)[2]
        rows.append(dict(x=x,y=y,h=h,d=d,z=elevation(d),k=math.atan2(math.sin(dh),math.cos(dh)),g=100*(elevation(d+1)-elevation(d))))
    return rows,st,length,sum((s['to']-s['from'])*s['level'] for s in st)/length,1


WATER = 17.65
BRIDGE_X = 1331.


def shore(d):
    d%=LAP
    bank=18+4*math.sin(d/106)+2.5*math.sin(d/51)
    # Low shingle at the boat launch. The profile widens smoothly into the lawns.
    inlet=smooth(40,68,d)*(1-smooth(108,142,d))
    inlet+=smooth(2083,2105,d)*(1-smooth(2145,2158,d))
    return max(8.87,bank-12*math.exp(-((d-3042)/47)**2))*(1-inlet)+10.62*inlet


def road(r,st,length,col,bc):
    asphalt=bc.Builder('ParkTarmac','terrain')
    asphalt.colours=[];asphalt.uvs=[]
    for i in range(math.ceil(LAP/3)):
        a=i*3;b=min(LAP,a+3)
        corners=((a,-3.65),(b,-3.65),(b,3.65),(a,3.65))
        picture(asphalt,[pos(d,v,.09) for d,v in corners],[(d/4,v/4) for d,v in corners])
    asphalt.build(col)


def land(r,col,theme,bc):
    lawn=bc.Builder('HydeParkLawns','terrain');lawn.colours=[]
    lake=bc.Builder('LongWater','terrain');lake.colours=[];lake.uvs=[]
    def row(d):
        w=shore(d)
        return [(pos(d,v,z-elevation(d)),lin(c)) for v,z,c in (
           (-w-3,WATER-.9,0x685E47),(-w,WATER+.12,0x948B70),(-w+1,WATER+.24,0xB4A789),
           (-w+1.54,elevation(d)-.35,0xAA9A80),(-7,elevation(d)-.14,0xC0AA8B),
           (-5,elevation(d)-.10,0x7A9149),(-3.55,elevation(d),0x6A8146),
           (3.55,elevation(d),0x85994B),(4.3,elevation(d)-.06,0x738B41),
           (14,elevation(d)-.1,0x8F9E52),(55,elevation(d)+.2,0x94A958),
           (115,elevation(d)+2,0x86A15D),(410,elevation(d)+4,0x718B55))]
    last=row(0)
    for i in range(1,math.ceil(LAP/6)+1):
        d=min(LAP,i*6);cur=row(d)
        for j in range(len(cur)-1):
            pts=(last[j],cur[j],cur[j+1],last[j+1]);lawn.quad(*(p for p,c in pts));lawn.colours.extend(c for p,c in pts)
        a,b=last[0][0],cur[0][0];mid=(STRAIGHT/2,-RADIUS,WATER)
        lake.faces.append(tuple(lake.v(t) for t in ((a[0],a[1],WATER),mid,(b[0],b[1],WATER))))
        lake.colours.extend([lin(0xFFFFFF)]*3);lake.uvs.extend([(a[0],a[1]),mid[:2],(b[0],b[1])]);last=cur
    lake.build(col)
    def height(x,y):
        _,idx,_=r.tree.find((x,y,0));return r.s[idx]['z']-.1
    return lawn.build(col),height


def serpentine_bridge(art, masonry):
    # Five broad elliptic water arches. A narrower foot arch takes each
    # abutment onto dry land, well back from the two cycling paths.
    stone=lin(0xC2B49B);sun=lin(0xE6CDA4);mortar=lin(0x8A7D69);dark=lin(0x5B554A)
    deck=27;mid=-109;length=202.4
    spans=[(-205.1,10.2,5.2)]+[(-181.8+i*36.4,36.4,6.76) for i in range(5)]+[(-12.9,10.2,5.2)]
    art.box((BRIDGE_X,mid,deck-.18),(10.5,length,.52),0,stone)
    for side in (-1,1):
        x=BRIDGE_X+side*5.25
        for arch,(cy,span,rise) in enumerate(spans):
            def pt(a,outer=False):
                radius=span/2-(.65 if outer else 1.96)
                return (x,cy+math.cos(a)*radius,WATER-.55+(rise+(1.24 if outer else 0))*math.sin(a))
            for j in range(23):
                a=math.pi*j/23;b=math.pi*(j+1)/23
                left,right=pt(a),pt(b);top_l,top_r=pt(a,True),pt(b,True)
                shade=sun if (arch*7+j)%4 else stone
                if side<0:art.face((left,right,top_r,top_l),(mortar,stone,shade,shade))
                else:art.face((top_l,top_r,right,left),(shade,shade,stone,mortar))
                spandrel=(top_l,top_r,(x,top_r[1],deck-.1),(x,top_l[1],deck-.1))
                if side>0:spandrel=spandrel[::-1]
                picture(masonry,spandrel,[(p[1]/7.6,p[2]/4.8) for p in spandrel])
                beam(art,left,top_l,.058,mortar)
                if side==1:
                    art.face((left,right,(x-10.5,right[1],right[2]),(x-10.5,left[1],left[2])),(dark,)*4)
            art.box((x,cy,WATER+rise-.67),(.41,1.42,1.63),0,sun)
        for j in range(8):
            y=[-210.2,-200,-163.6,-127.2,-90.8,-54.4,-18,-7.8][j]
            if side==1:
                art.box((BRIDGE_X,y,WATER-1.1),(10.48,3.88,deck-WATER+.9),0,stone)
            art.tube((x+side*.43,y,WATER-.7),1.92,1.72,4.25,mortar,sun,10)
            art.tube((x+side*.43,y,WATER+3.55),1.72,.18,1.15,sun,mortar,10)
            art.box((x,y,deck+.33),(.81,1.2,1.42),0,sun)
            art.box((x,y,deck+1.75),(.98,1.38,.16),0,stone)
            if j in (1,3,5,6):
                art.tube((x,y,deck+1.91),.12,.065,2.5,dark,mortar,6)
                art.tube((x,y,deck+4.41),.22,.34,.64,sun,lin(0xFFFADE),8)
                art.tube((x,y,deck+5.05),.38,.05,.27,dark,mortar,8)
        # Continuous string courses and inset turned balusters.
        for z,w,h,c in [(-.21,.84,.28,mortar),(.07,1.08,.3,sun),(.37,.45,.24,stone),(1.39,.64,.2,sun)]:
            art.box((x,mid,deck+z),(w,length,h),0,c)
        for j in range(247):
            y=mid+(j-123)*.816
            if j%2==0:art.box((x,y,deck-.61),(.76,.44,.43),0,stone)
            art.tube((x,y,deck+.61),.115,.185,.28,stone,sun,6)
            art.tube((x,y,deck+.89),.185,.095,.5,sun,stone,6)
    # Short broken reflections taper down the water away from the cutwaters.
    # Keep the strips above the lake surface and clear of both paths.
    for pier in range(6):
        y=-200+36.4*pier
        for side in (-1,1):
            for j in range(23):
                x=BRIDGE_X+side*(5.65+j*.566)
                wave=y+math.sin(j*1.82+pier*5)*.42
                half=2.02-.054*j+.31*math.cos(j*2.75)
                width=.257-.009*j
                stone_glint=lin((0x66817D,0x586E6B,0x79928E,0x8A948B)[(j+pier)%4])
                water=WATER+.034
                art.face(((x-width,wave-half,water),(x+width,wave-half+.36,water),
                          (x+width,wave+half,water),(x-width,wave+half-.19,water)),(stone_glint,)*4)
    # Masonry returns and coping over both end walls.
    for side in (-1,1):
        y=mid+side*(length/2+1.96)
        lo,hi=WATER,deck-.2
        face=[(BRIDGE_X+side*u,y,z) for u,z in [(-5.23,lo),(-5.23,hi),(5.23,hi),(5.23,lo)]]
        picture(masonry,face,[(p[0]/7.6,p[2]/4.8) for p in face])
        art.box((BRIDGE_X,y-side*1.025,hi),(10.9,2.31,.346),0,sun)
        for j in (-1,1):
            art.box((BRIDGE_X+j*4.92,y,lo),(.93,.43,hi-lo),0,stone)
        art.box((BRIDGE_X,y-side*.22,hi+.346),(10.41,.57,.29),0,mortar)
    # The first pile carries the drying bird. Chains hang low between piles.
    last=None
    for j in range(7):
        x=1295+j*4.1;y=-32-j*2.2
        art.tube((x,y,WATER-.21),.208,.18,2.38,dark,mortar,9,cap=stone)
        if j:
            for i in range(1,9):
                u=i/8
                cur=(x-4.1*(1-u),y+2.2*(1-u),WATER+1.6-2.15*u*(1-u))
                beam(art,last,cur,.035,dark)
                last=cur
        last=(x,y,WATER+1.6)


def knightsbridge(art):
    # Pale ribs stand proud of continuous smoked glass balcony bands.
    x,y=1456,-303
    glaze=lin(0x5A747F);stone=lin(0xD6D1C0)
    art.tube((x,y,18),13,12,79,glaze,glaze,16)
    for i in range(24):
        r=13.4-i*.037
        art.tube((x,y,25+i*3.1),r,r,.71,stone,stone,16)
    for i in range(16):
        a=i*math.pi/8
        beam(art,(x+13.5*math.cos(a),y+13.5*math.sin(a),23),
             (x+12.6*math.cos(a),y+12.6*math.sin(a),98),1.01,stone)
    art.tube((x,y,97),12.8,12.8,1.2,stone,stone,16,cap=stone)
    art.tube((x,y,98.2),8,8,3.4,glaze,stone,16,cap=stone)
    art.tube((x,y,101.6),.24,.1,6,glaze,glaze,6)


def along(d,lane):
    """A local frame for the straight banks. Positive v points away from the water."""
    x,y,z=pos(d,lane)
    h=centre(d)[2]
    c,s=math.cos(h),math.sin(h)
    def at(u,v,w):return (x+c*u-s*v,y+s*u+c*v,z+w)
    return at,h


def lamp(art,d,v):
    """Serpentine Road's globe and small crown on a flared octagonal standard."""
    x,y,z=pos(d,v)
    iron,brass,glass=map(lin,(0x20363B,0xBCAA74,0xFFF2CF))
    for base,a,b,height,tint in ((-.24,.206,.206,.42,iron),(.17,.15,.107,.77,iron),
                               (.9,.136,.125,.095,brass),(.98,.096,.05,2.8,iron),
                               (3.73,.081,.123,.155,iron),(3.88,.13,.165,.052,brass),
                               (3.92,.145,.256,.196,glass),(4.116,.256,.218,.17,glass),
                               (4.285,.218,.097,.095,glass),(4.38,.115,.092,.072,iron),
                               (4.452,.036,.059,.121,brass)):
        art.tube((x,y,z+base),a,b,height,tint,tint,8,cap=tint if height<.14 else None)


def jetty(art):
    """Staggered timber planks and a fleet tied across the end of the landing stage."""
    timber,honey,post,iron,white=map(lin,(0x806045,0xAA8459,0x614933,0x29444A,0xF1EADC))
    blue,shade,rim=map(lin,(0x197CE9,0x195DA5,0x47A8ED))
    def deck(x,y,w,b):
        art.box((x,y,WATER-.07),(w,b,.34),0,timber)
        n=round(w/.35)
        for j in range(n):
            art.box((x-w/2+(j+.5)*w/n,y,WATER+.27),(.97*w/n,b+.04,.052),0,
                    honey if j%3 else timber)
    deck(110,-19.5,23,2.4)
    deck(102,-16.15,2.5,4.35)
    for x in (99,103,107,111,115,119,121):
        for y in (-18.33,-20.67):
            if y==-18.33 and 100<x<104:continue
            art.tube((x,y,WATER-.22),.11,.104,1.18,post,timber,8)
            art.tube((x,y,WATER+.96),.119,.11,.123,white,white,8,cap=white)
    # Timber companionway rises from the floating dock to the path.
    for x in (100.92,103.08):
        for y,z in ((-14,.245),(-12,1.28),(-10,1.38)):
            art.tube((x,y,WATER+z),.047,.047,1.12,iron,iron,6)
        for z in (.6,1.08):
            beam(art,(x,-14,WATER+.245+z),(x,-12,WATER+1.28+z),.071,iron)
            beam(art,(x,-12,WATER+1.28+z),(x,-10,WATER+1.38+z),.071,iron)
    for j in range(12):
        art.box((102,-14+(j+.5)*.33,WATER+.248+min(1.08,j*.18)),(2.27,.339,.16),0,honey)
    # Fresh blue mouldings and inset seats, with the bows pointing out to the lake.
    for n in range(9):
        x=100+n*2.49;y=-22.74+math.cos(n)*.22
        for side in (-1,1):
            xx=x+.69*side
            art.box((xx,y,WATER-.115),(.47,3.26,.37),0,shade)
            art.box((xx,y,WATER+.23),(.494,3.39,.166),0,blue)
            art.box((xx,y,WATER+.39),(.506,3.21,.055),0,rim)
            for end in (-1,1):
                art.tube((xx,y+end*1.57,WATER-.03),.186,.253,.42,shade,blue,9,cap=rim)
        art.box((x,y,WATER+.13),(1.48,2.42,.144),0,shade)
        for sign in (-1,1):
            for v in (-.369,.369):
                art.box((x+v,y+.74*sign,WATER+.278),(.635,.612,.161),0,blue)
                art.box((x+v,y+1.04*sign,WATER+.414),(.641,.186,.49),0,blue)
                art.box((x+v,y+1.04*sign,WATER+.89),(.61,.19,.07),0,rim)
        beam(art,(x+.73,y+1.51,WATER+.43),(x+.65,-20.47,WATER+.32),.036,white)


def timberwork(art):
    """Black framing on cream plaster, red-brick base and a deep bargeboard."""
    at,h=along(117,-12.9)
    black,slate,cream,brick,red,grey=map(lin,(0x342F2D,0x5C5150,0xF4ECD7,0x96543B,0xC57854,0x90A3A2))
    for side in (-1,1):
        u=side*12.13
        art.box(at(u,0,-1.74),(.28,8.15,2.64),h,brick)
        a,b,c=at(u+side*.1,-4,3.32),at(u+side*.1,4,3.32),at(u+side*.1,0,6.91)
        art.face((a,b,c) if side>0 else (c,b,a),(cream,)*3)
        for v in range(-4,5):
            top=6.73-.816*abs(v)
            art.box(at(u+side*.17,v,-.86),(.144,.126,top+.86),h,black)
        for z in (.86,3.49,4.75):
            art.box(at(u+side*.212,0,z),(.148,(8.25 if z<4 else 5.26),.179),h,black)
        for v in (-1,1):
            beam(art,at(u+side*.235,v*4.79,3.19),at(u+side*.235,0,7.08),.298,black)
            beam(art,at(u+side*.21,v*2.37,4.65),at(u+side*.21,v*1.14,3.51),.163,black)
        for j in range(8):
            for q in (-1,1):
                c=j-3.5
                beam(art,at(u+side*.15,c-.28,.06+.205*q),at(u+side*.15,c+.28,.06-.205*q),.11,red)
        for i in range(4):
            art.box(at(u+side*.239,0,5.18+i*.166),(.085,.74,.088),h,grey)
        edge=side*4.078
        art.box(at(0,edge,-1.72),(24.11,.15,2.54),h,brick)
        for z in (.84,3.4):
            art.box(at(0,edge,z),(24.35,.211,.185),h,black)
        for j in range(-12,13):
            art.box(at(j,edge,-1.1),(.147,.191,1.92 if j%3 else 4.58),h,black)
        art.box(at(0,side*4.72,3.15),(25.68,.17,.23),h,black)
        for j in range(5):
            v=side*(j+.42)*.94
            art.box(at(0,v,7.02-abs(v)*.78),(25.27,.102,.082),h,slate)
    art.box(at(0,0,6.85),(25.71,.24,.258),h,slate)


def deckchair(art,d,lane,h):
    x,y,z=pos(d,lane)
    wood,teak,green,white,shadow=map(lin,(0x825238,0xAD7B53,0x217656,0xFFF9E9,0x526831))
    ca,sa=math.cos(h),math.sin(h)
    def at(u,v,w):return (x+u*ca-v*sa,y+u*sa+v*ca,z+w)
    for side in (-1,1):
        u=.395*side
        beam(art,at(u,-.58,-.147),at(u,.37,1.234),.06,wood)
        beam(art,at(u,.64,-.145),at(u,-.41,.542),.057,teak)
        beam(art,at(u,.59,-.069),at(u,.035,.773),.047,wood)
        art.tube(at(u,-.128,.453),.049,.049,.061,white,white,6,cap=white)
    for v,w in ((-.54,-.074),(.588,-.079),(-.41,.525),(.35,1.193)):
        beam(art,at(-.41,v,w),at(.41,v,w),.061,teak)
    # Canvas drops from the rail to a low seat and returns over the front bar.
    seat=[(-.45,.367),(-.423,.578),(-.118,.39),(.19,.611),(.346,1.23)]
    for i in range(9):
        a=-.36+i*.08;b=a+.08;c=green if i%2==0 else white
        for (v,w),(s,t) in zip(seat,seat[1:]):
            art.face((at(a,v,w),at(b,v,w),at(b,s,t),at(a,s,t)),(c,)*4)
            art.face((at(a,s,t-.014),at(b,s,t-.014),at(b,v,w-.014),at(a,v,w-.014)),(c,)*4)
    art.box(at(.21,.24,-.102),(.933,1.302,.044),h,shadow)


def lawn(art,rng):
    # Paths run parallel to the cycling surface, between the race and the seats.
    for start,end in ((462,762),(1980,2280)):
        for d in range(start,end,5):
            for a,b,tint in ((4.72,4.88,0xAB956C),(4.88,8.35,0xCBB48B),(8.35,8.51,0xAD956C)):
                pts=[pos(d+dx,v,-.024) for dx,v in ((0,a),(5,a),(5,b),(0,b))]
                art.face(pts,(lin(tint),)*4)
    for d in (476,507,527,561,592,606,617,634,639,650,665,689,710,721,742,1992,2012,2070,2110,2150,2172):
        h=centre(d)[2]+rng.uniform(-.44,.41)
        for i in range(rng.randint(2,4)):
            deckchair(art,d+i*1.46,rng.uniform(9.25,10.48),h+rng.uniform(-.11,.19))
        if d%2:
            for i in range(rng.randint(2,4)):
                deckchair(art,d+.4+i*1.57,rng.uniform(14.6,15.3),h+.35)


def bench(art,d,lane):
    """Scrolled iron ends and wooden slats facing the water."""
    at,h=along(d,lane)
    rail,slat,glint=map(lin,(0x24473D,0x25563F,0x588461))
    for j in range(5):
        art.box(at(0,-.212+j*.107,.327),(2.14,.093,.056),h,slat)
    for j in range(4):
        art.box(at(0,.232+j*.024,.452+j*.116),(2.14,.066,.09),h,slat if j<3 else glint)
    for u in (-.91,.91):
        beam(art,at(u,-.238,-.135),at(u,.237,.362),.069,rail)
        beam(art,at(u,.221,-.119),at(u,-.19,.352),.069,rail)
        beam(art,at(u,.211,.196),at(u,.342,.869),.077,rail)
        beam(art,at(u,-.204,.55),at(u,.283,.57),.054,rail)
        last=at(u,-.203,.55)
        for i in range(1,9):
            angle=math.tau*i/8
            point=at(u,-.203-.077*math.sin(angle),.46+.09*math.cos(angle))
            beam(art,last,point,.032,glint)
            last=point


def plane(art,leaves,d,lane,height,r):
    """Forked, flecked boughs with uneven lower crowns at the lawn openings."""
    at,_=along(d,lane)
    bark,lichen,cream=map(lin,(0x837D62,0xA7A183,0xC8BA93))
    art.tube(at(0,0,-.24),.514,.323,height*.39,bark,lichen,8)
    for i in range(12):
        z=r.uniform(.5,3.45)
        angle=r.random()*math.tau
        x,y=.391*math.cos(angle),.391*math.sin(angle)
        art.tube(at(x,y,z),.076,.093,r.uniform(.138,.488),lichen,cream,5)
    for i in range(5):
        angle=math.tau*i/5
        u,v=math.cos(angle),math.sin(angle)
        x,y=u*height*.19,v*height*.19
        z=height*r.uniform(.52,.75)
        beam(art,at(0,0,height*.226),at(x,y,z),.29,bark)
    # Match the distant trees using the crown portion of the plane atlas.
    for i in range(3):
        a=i*math.pi/3+.12
        dx,dy=.52*height*math.cos(a),.52*height*math.sin(a)
        u=.5 if i%2 else 0
        points=(at(-dx,-dy,height*.306),at(dx,dy,height*.306),
                at(dx,dy,height),at(-dx,-dy,height))
        picture(leaves,points,[(u+.002,.306),(u+.498,.306),(u+.498,.997),(u+.002,.997)])


def park_details(art,leaves):
    import random
    r=random.Random(2206)
    for d,lane in ((51,9.5),(130,6.3),(496,8.81),(543,9.81),(584,9.6),(646,9.46),
                   (678,9.2),(702,9.44),(728,9.12),(750,9.6),(2180,10.9),(2241,9.23)):
        bench(art,d,lane)
    for d,lane in ((49,14.2),(94,16.9),(142,17.4),(477,17),(527,15),(553,15.4),
                   (601,17),(612,15),(641,16),(661,16.3),(684,13.65),(707,17),(745,17.2),
                   (2013,14.8),(2088,13),(2156,15.6),(2207,17.5)):
        plane(art,leaves,d,lane,r.uniform(9.9,12.61),r)
    # Warm seed pods and windblown leaves gather just beyond the path.
    colours=list(map(lin,(0xAE7748,0xC09652,0x907749,0xA6A24E)))
    for start,end in ((40,165),(458,756),(2020,2244)):
        for _ in range(390):
            d=r.uniform(start,end);v=r.choice((r.uniform(3.65,4.25),r.uniform(8.7,11.9)))
            local,h=along(d,v)
            a=r.uniform(.043,.139)
            z=-.047 if v>6 else -.01
            art.face((local(-a,-.327*a,z),local(.2*a,-.604*a,z+.011),local(a,a*.55,z),local(-a*.35,.442*a,z)),(r.choice(colours),)*4)


def harbour_detail(art):
    """A life ring on the jetty and gulls along the roof ridge."""
    dark,red,white,gold=map(lin,(0x37484B,0xF45E25,0xF6F1E4,0xEDB951))
    x=98.97
    art.box((x,-18.6,WATER+.31),(.16,.16,2.101),0,dark)
    def at(angle):return (x+.459*math.cos(angle),-18.448,WATER+1.889+.459*math.sin(angle))
    for j in range(16):
        beam(art,at(j*math.pi/8),at((j+1)*math.pi/8),.147,white if j%4==0 else red)
    for x in (106.9,107.57,111.99,118.12,121.94,127.13):
        z=elevation(117)+7.1
        art.tube((x,-12.9,z),.096,.166,.164,dark,white,7)
        art.tube((x,-12.9,z+.164),.163,.081,.165,white,white,7,cap=white)
        art.tube((x-.106,-12.9,z+.239),.088,.074,.157,white,white,7,cap=white)
        art.box((x-.222,-12.9,z+.29),(.095,.042,.03),0,gold)
        beam(art,(x-.021,-12.79,z+.211),(x+.277,-12.85,z+.198),.074,dark)


def lido(art,cafe,signs,tile,portrait):
    """Slate pavilion, white colonnade and clock cupola above the bathing enclosure."""
    at,h=along(2165,-13.2)
    white,stone,red,slate,green,brass,iron=map(lin,(0xFFF7DF,0xCBBEA5,0x9B543F,0x485457,0x498474,0xDEC06D,0x24353A))
    art.box(at(0,0,-1.6),(29,7,5.74),h,red)
    art.roof(at(0,0,4.12),32.1,11.24,2.6,h,slate)
    art.box(at(0,0,6.68),(32.77,.236,.16),h,stone)
    for side in (-1,1):
        for i in range(-3,4):
            x,y,z=at(4.11*i,side*3.55,.13)
            portrait(cafe,x,y,z,3.59,4.01,h,tile(0,1,1))
        x,y,z=at(side*14.54,0,.133)
        portrait(cafe,x,y,z,3.67,6.56,h+math.pi/2,tile(0,1,1))
        x,y,z=at(side*14.65,0,2.15)
        portrait(signs,x,y,z,.882,4.86,h+math.pi/2,tile(1,1,2))
    art.box(at(0,0,-2.035),(32.14,11.53,2.153),h,stone)
    def pillar(u,v):
        art.box(at(u,v,.116),(.719,.719,.25),h,white)
        art.tube(at(u,v,.36),.28,.226,3.36,white,white,10)
        art.tube(at(u,v,3.59),.238,.378,.223,stone,white,10)
        art.box(at(u,v,3.78),(.741,.741,.149),h,white)
    for side in (-1,1):
        for i in range(-5,6):
            pillar(i*3.09,5.16*side)
            if i%2:
                u,v=i*3.09+.615,side*5.23
                beam(art,at(u,v,3.63),at(u,v,2.71),.024,iron)
                art.tube(at(u,v,2.49),.125,.234,.281,red,iron,8)
                art.tube(at(u,v,2.65),.313,.227,.226,green,lin(0xC13951),9,cap=lin(0xF27965))
        art.box(at(0,5.54*side,3.87),(32.53,.57,.275),h,white)
        art.box(at(16.13*side,0,3.87),(.44,11.54,.275),h,white)
        for v in (-1.73,1.73):pillar(side*15.45,v)
    # Four clock faces on a raised timber drum beneath the copper cap.
    art.box(at(0,0,5.86),(3.21,3.21,3.32),h,white)
    for z in (6.86,9.12):
        art.box(at(0,0,z),(3.5,3.5,.215),h,stone)
    for side in (-1,1):
        for turn in (False,True):
            def clock(x,z,out=0):
                v=side*(1.641+out)
                return at(v,x,z+8.115) if turn else at(x,v,z+8.115)
            for i in range(20):
                a=i*math.tau/20;b=(i+1)*math.tau/20
                p=clock(.857*math.cos(a),.857*math.sin(a))
                q=clock(.857*math.cos(b),.857*math.sin(b))
                beam(art,p,q,.083,iron)
            for i in range(12):
                a=math.pi*i/6
                beam(art,clock(.59*math.cos(a),.59*math.sin(a)),clock(.743*math.cos(a),.743*math.sin(a)),.062,iron)
            beam(art,clock(0,0,.04),clock(.53,.327,.04),.085,iron)
            beam(art,clock(0,0,.039),clock(.391,-.229,.039),.102,iron)
    for z,r,s,w in ((9.31,2.37,1.35,.82),(10.13,1.35,1.246,1.184),(11.31,1.566,.79,.715),(12.025,.79,.087,.882)):
        art.tube(at(0,0,z),r,s,w,lin(0x2C594E),green,8,cap=green)
    for side in (-1,1):
        for v in (-.83,.83):
            art.tube(at(.83*side,v,10.129),.087,.088,1.18,white,white,7)
    art.tube(at(0,0,12.83),.059,.046,1.25,brass,brass,6)
    beam(art,at(0,-.819,13.64),at(0,.815,13.64),.091,brass)
    art.box(at(0,-.731,13.43),(.061,.483,.443),h,brass)
    # Café tables with wide open parasols near the entrance.
    for u,v in ((-18.4,3.18),(-18.52,-1.57),(18.6,3.15),(18.33,-1.21)):
        art.tube(at(u,v,-.56),.067,.054,3.046,iron,brass,7)
        art.tube(at(u,v,2.29),1.86,.214,.611,white,white,10,cap=white)
        art.tube(at(u,v,2.086),1.861,1.86,.21,stone,white,10)
        art.tube(at(u,v,.647),.882,.882,.092,red,stone,10,cap=white)
        for sign in (-1,1):
            art.box(at(u,v+sign*1.067,.381),(1.665,.389,.078),h,red)
            for dx in (-.67,.67):
                art.box(at(u+dx,v+sign*1.067,-.385),(.065,.094,.78),h,iron)


def swim_platform(art):
    green,white,wood=map(lin,(0x226D56,0xFAF8DD,0x91623F))
    at,h=along(2143.32,-10.66)
    z=WATER-elevation(2143.32)
    art.box(at(0,0,z-.08),(4.5,2.29,.34),h,wood)
    for j in range(18):
        art.box(at((j-8.5)*.25,0,z+.25),(.237,2.293,.073),h,lin(0xAD7D58))
    for j in range(6):
        art.box(at(0,1.29+.315*j,z+.241+j*.178),(3.63,.326,.167),h,wood)
    for u in (-.65,.65):
        pts=[(-1.675,-.69),(-1.675,.988),(-1.49,1.245),(-1.18,1.34),(.03,1.34),(.261,1.116),(.261,.289)]
        for (a,b),(c,d) in zip(pts,pts[1:]):
            beam(art,at(u,a,z+b),at(u,c,z+d),.086,green)
    for i in range(4):
        beam(art,at(-.65,-1.675,z+.121-i*.283),at(.65,-1.675,z+.121-i*.283),.122,white)
    for d in (2106,2145):
        for i in range(10):
            x,y,_=pos(d,-10.5-i)
            art.tube((x,y,WATER-.086),.179,.16,.229,green,white,8,cap=white)
        x,y,_=pos(d,-19.6)
        art.tube((x,y,WATER-.066),.433,.322,.646,lin(0xED601A),lin(0xFFC82D),10,cap=white)
    for j in range(37):
        x,y,_=pos(2107+j,-19.501)
        c=lin(0xE4642C) if (j//3)%2 else white
        art.tube((x,y,WATER-.071),.214,.185,.243,c,c,9,cap=c)


def reeds(art):
    """Short planting beds leave the swimming enclosure and waterfowl visible."""
    import random
    r=random.Random(6404)
    for d0,n in ((133,29),(194,19),(2084,18),(2199,18),(3000,16),(3022,16),(3056,25),(3082,13)):
        for i in range(n):
            d=d0+i
            x,y,_=pos(d,-shore(d)-.834-r.random()*1.24)
            art.tube((x,y,WATER-.139),1.074,.996,.243,lin(0x444323),lin(0x5D6931),7,cap=lin(0x66763A))
            for m in range(13):
                u,v=r.uniform(-.79,.79),r.uniform(-.74,.74)
                h=r.uniform(.474,1.48)
                color=lin(r.choice((0xB8BB57,0x819D37,0x827632,0x9D9B45)))
                A=(x+u-.098,y+v-.065,WATER+.068)
                B=(x+u+.095,y+v+.074,WATER+.068)
                tip=(x+u+r.uniform(-.35,.196),y+v+r.uniform(-.148,.149),WATER+h)
                art.face([A,B,tip],(lin(0x5A652D),lin(0x616D2F),color))
                art.face([tip,(B[0],B[1]-.04,B[2]),(A[0],A[1]-.03,A[2])],(color,color,color))
                if m==7:art.tube(tip,.083,.018,.304,lin(0x9B427D),lin(0xDD74A4),5)
    # A heron stands on a short timber pile beside the flock.
    at,h=along(3054,-10.47)
    z=WATER-elevation(3054)
    grey,black,white,gold=map(lin,(0x889499,0x2D353B,0xF2F0DA,0xDF9C35))
    art.tube(at(0,0,z-.037),.196,.177,.724,black,grey,9,cap=black)
    for side in (-1,1):beam(art,at(0,side*.075,z+.674),at(.021,side*.075,z+1.21),.037,gold)
    art.tube(at(0,0,z+1.11),.137,.184,.314,grey,grey,8,cap=grey)
    beam(art,at(.159,0,z+1.298),at(-.397,0,z+1.05),.14,black)
    beam(art,at(.081,0,z+1.3),at(.189,0,z+1.64),.098,white)
    beam(art,at(.189,0,z+1.64),at(.149,0,z+1.873),.092,white)
    beam(art,at(.098,0,z+1.881),at(.272,0,z+1.877),.122,white)
    beam(art,at(.247,0,z+1.898),at(.545,0,z+1.856),.047,gold)
    beam(art,at(.212,0,z+1.923),at(-.036,0,z+1.877),.047,black)


def scenery(k):
    rng=k.rng;art=Painted(k);sky=Painted(k,'peaks')
    leaves=pictured(k,'LondonPlanes');walls=pictured(k,'ParkPavilion');people=pictured(k,'ParkVisitors')
    masonry=pictured(k,'BridgeAshlar');cafe=pictured(k,'LidoCafe');signs=pictured(k,'ParkSigns')
    cream=lin(0xE2D6B8);dark=lin(0x3D453B)
    def portrait(mesh,x,y,z,h,w,angle,uv):
        dx=math.cos(angle)*w/2;dy=math.sin(angle)*w/2
        picture(mesh,((x-dx,y-dy,z),(x+dx,y+dy,z),(x+dx,y+dy,z+h),(x-dx,y-dy,z+h)),uv)
    def tile(index,cols,rows):
        u=(index%cols)/cols;v=1-(index//cols+1)/rows
        return ((u+.003,v+.003),(u+1/cols-.003,v+.003),(u+1/cols-.003,v+1/rows-.003),(u+.003,v+1/rows-.003))
    def open_bank(d):
        return 74<d<109 or 2100<d<2150 or 3012<d<3056
    for d in range(0,int(LAP),13):
        for row in (0,1,2):
            if row==0 and (d%187<51 or 460<d<750 or 1150<d<1450 or 1975<d<2288 or d<140):continue
            off=(rng.uniform(19,28) if row==0 else rng.uniform(32,60) if row==1 else rng.uniform(89,170))
            x,y,z=pos(d,off);h=rng.uniform(11.7,24.5);angle=rng.uniform(0,math.pi)
            for a in (angle,angle+math.pi/2):portrait(leaves,x,y,z-.38,h,h*rng.uniform(.9,1.15),a,tile((d//13+row)%2,2,1))
        if d%39==0 and not (581<d<656 or 45<d<130 or 1210<d<1400 or 2090<d<2190 or 2960<d<3100):
            lamp(art,d,-4.86)
        if d%78==13 and not (625<d<659) and (480<d<742 or 1990<d<2285):
            lamp(art,d,8.96)
        # The low kerb at the jetty, swimming steps and bird beach opens the
        # foreground without interrupting the rail along the rest of the bank.
        if open_bank(d):
            for i in range(4):
                a=d+3.25*i
                beam(art,pos(a,-4.18,-.024),pos(a+3.25,-4.18,-.024),.126,cream)
        else:
            v=-4.65
            end=min(LAP,d+13)
            for post in (d,(d+end)/2):
                art.tube(pos(post,v,-.29),.048,.048,1.04,dark,dark,6,cap=dark)
            if open_bank(end):
                art.tube(pos(end,v,-.29),.068,.068,1.07,dark,dark,7,cap=dark)
            for t in (.31,.67):beam(art,pos(d,v,t),pos(end,v,t),.05,dark)
        if d%39==0 and not (2990<d<3090 or 1210<d<1470 or 55<d<140 or 2070<d<2200):
            x,y,z=pos(d,-8);a=centre(d)[2]+.65
            portrait(people,x,y,z-.16,1.7 if d%3 else 1.85,2.65,a,tile((d//39)%6,3,2))
    # Dappled light under the plane avenues, leaving open sky at the bridge and lawns.
    shade=pictured(k,'PlaneShade')
    for d in range(12,int(LAP),17):
        if d%187<37 or 1100<d<1470 or 2100<d<2160:continue
        x,y,z=pos(d,rng.uniform(-1.5,2.0),.14)
        angle=centre(d)[2];half=rng.uniform(2.0,4.0)
        pts=[pos(d+u,v,.135) for u,v in ((-half,-3.52),(half,-3.52),(half,3.52),(-half,3.52))]
        picture(shade,pts,tile(0,1,1))
    lawn(art,rng)
    jetty(art)
    timberwork(art)
    park_details(art,leaves)
    harbour_detail(art)
    at,h=along(117,-12.9)
    art.box(at(0,0,-.5),(24,8,3.8),h,cream)
    art.roof(at(0,0,3.3),25,9,3.62,h,dark)
    for sign in (-1,1):
        for j in range(4):
            portrait(walls,*at((j-1.5)*6,sign*4.025,-.15),3.43,6,h,tile(0,1,1))
        portrait(walls,*at(sign*12.055,0,-.12),3.4,8,h+math.pi/2,tile(0,1,1))
        portrait(signs,*at(sign*12.485,0,1.7),.82,4.5,h+math.pi/2,tile(0,1,2))
    lido(art,cafe,signs,tile,portrait)
    swim_platform(art)
    reeds(art)
    serpentine_bridge(art,masonry)
    knightsbridge(sky)
    for idx,(x,y,w,depth,h) in enumerate(((282,-570,42,22,42),(360,-580,18,16,49),(466,-609,29,19,39),(712,-638,23,19,55))):
        sky.box((x,y,18),(w,depth,h),0,lin(0x9DA4A0))
        for floor in range(3,int(h)-1,3):
            sky.box((x,y+depth*.5+.04,18+floor),(w*.92,.08,1.1),0,lin(0x717D80))
        sky.box((x,y,18+h),(w*.73,depth*.8,3),0,lin(0x87918E))
    return {'efforts':0}

THEME={'lay':route,'land_builder':land,'road_builder':road,'terrain':{'sea':False},'road_half_width':3.65,
       'land':{'mid':0x91A166},'haze':0xB8C7C8,'sky':[0xFAE3C8,0xBCD9E6,0x92BDDB,0x7EB0D2,0x5395B6],
       'light':[0xFFEABC,1.73],'fill':[0xD6E6F0,0xBCA981],'sun_altitude':.65,'sun_azimuth':1.05}
