"""The Marvin Braude beach path and Santa Monica's Pacific Park pleasure pier."""
import math

from arenberg import beam
from iten_landmarks import site, pictured, picture
from worldkit import Painted, lin, smooth

PROFILE = ((0,3.7),(500,4.1),(970,3.4),(1450,3.8),(1860,4.2),(2430,3.5),
           (2770,3.2),(3210,2.8),(3790,3.6),(4350,4.4),(5060,5.2),(5750,4.3),
           (6410,3.7),(7190,4.1),(7850,3.4),(8490,3.1),(8800,3.2),(8850,3.2))


def elevation(d):
    for (a,z),(b,w) in zip(PROFILE,PROFILE[1:]):
        if d<=b:
            return z+(w-z)*smooth(a,b,d)
    return PROFILE[-1][1]


def heading(d):
    return .19*math.sin(d/132)+.12*math.sin(d/251)+.34*math.exp(-((d-3220)/85)**2)


def route(course,theme,bc):
    stages=bc.stages(course['plan']); length=stages[-1]['to']
    rows=[];x=y=0
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;z=elevation(d);h=heading(d)
        rows.append(dict(d=d,x=x,y=y,z=z,h=h,k=heading(d+.5)-heading(d-.5),g=100*(elevation(d+1)-z)))
        mid=heading(d+bc.STEP/2);x+=bc.STEP*math.cos(mid);y+=bc.STEP*math.sin(mid)
    return rows,stages,length,sum((s['to']-s['from'])*s['level'] for s in stages)/length,0


def road(r,st,length,col,bc):
    b=bc.Builder('PathMarkings','terrain');b.colours=[]
    paving=bc.Builder('BraudeConcrete','terrain');paving.colours=[];paving.uvs=[]
    for i in range(len(r.s)-1):
        d=r.s[i]['d']
        def band(a,v,z,tint):
            b.quad(r.at(i,a,z),r.at(i+1,a,z),r.at(i+1,v,z),r.at(i,v,z));b.colours.extend([lin(tint)]*4)
        pts=((i,-2.38),(i+1,-2.38),(i+1,2.38),(i,2.38))
        picture(paving,[r.at(n,v,.08) for n,v in pts],[(r.s[n]['d']/3.2,v/3.2) for n,v in pts])
        if int(d//4)%2==0 and not any(abs(d+2-x)<4 for x in (91,658,1908,3176,5010,8456,8762)):band(-.09,.09,.107,0xFFBC28)
        if i%3==0:
            p=[r.at(i,v,.086) for v in (-2.38,2.38)]
            b.quad(p[0],(p[0][0]+.035,*p[0][1:]),(p[1][0]+.035,*p[1][1:]),p[1]);b.colours.extend([lin(0x97958A)]*4)
    paving.build(col);b.build(col)


def shore(d):
    return 41+11*math.sin(d/277)-18*math.exp(-((d-3260)/145)**2)


def land(r,col,theme,bc):
    b=bc.Builder('BeachAndBluff','terrain');b.colours=[]
    def ground(d,v):
        if v>0:
            w=shore(d)
            return elevation(d)-.14-(elevation(d)-.38)*smooth(3,w,v)-1.8*smooth(w,w+26,v)
        return elevation(d)-.14+12.5*smooth(59,110,-v)
    def height(x,y):
        _,i,_=r.tree.find((x,y,0));s=r.s[i];v=(y-s['y'])*math.cos(s['h'])-(x-s['x'])*math.sin(s['h'])
        return ground(s['d'],v)
    sand=bc.Builder('BeachSand','terrain');sand.colours=[];sand.uvs=[]
    previous=None
    for i in range(0,len(r.s),2):
        d=r.s[i]['d'];w=shore(d);row=[]
        for v,c in ((-420,0xA49D83),(-105,0xA99977),(-83,0xB59774),(-60,0xD3B891),(-42,0xD7BC91),(-12,0xE3C99E),(-3,0xDDC399),(3,0xE0C395),(w*.69,0xE6C899),(w*.86,0xD1A674),(w,0x799699),(w+12,0xA19D90),(w+55,0x8F9F9B)):
            x,y,_=r.at(i,v);row.append(((x,y,ground(d,v)),lin(c)))
        if previous:
            for j in range(len(row)-1):
                corners=(previous[j],row[j],row[j+1],previous[j+1])
                if 4<=j<=10:
                    picture(sand,[p for p,c in corners],[(p[0]/5,p[1]/5) for p,c in corners]);sand.colours[-4:]=[c for p,c in corners]
                else:
                    b.quad(*(p for p,c in corners));b.colours.extend(c for p,c in corners)
        previous=row
    sand.build(col);return b.build(col),height


def promenade(k,art):
    """Follow both curves with a second concrete ribbon and a sand verge."""
    chalk,slate,cream,rose,orange=map(lin,(0xFFF5D8,0x918978,0xE2CEAA,0xCCAD8D,0xF97130))
    p=k.road.pos
    for d in range(-64,8928,8):
        pts=[p(d+u,v,z) for u,v,z in ((0,3.26,-.024),(8,3.26,-.024),(8,6.29,-.032),(0,6.29,-.032))]
        art.face(pts,(cream,cream,rose,rose))
        art.face([p(d+u,v,z) for u,v,z in ((0,3.26,-.024),(0,6.29,-.032),(.045,6.29,-.031),(.045,3.26,-.023))],(slate,)*4)
    for x in (91,658,1908,3176,5010,8456,8762):
        # Allow the last centre dash to stop before the crossing.
        for j in range(8):
            y=2.04-.584*j
            art.face([p(x+u,y+v,.124) for u,v in ((-1.48,-.17),(1.48,-.17),(1.48,.17),(-1.48,.17))],(chalk,)*4)
        for side in (-1,1):
            # Tapered safety posts on either side, outside the riding width.
            for dx in (-2.08,2.08):
                a,b=x+dx,side*2.855
                art.tube(p(a,b,-.164),.118,.081,.86,orange,orange,8,cap=chalk)
                art.tube(p(a,b,.442),.101,.096,.126,chalk,chalk,8)
            at,_=site(k,x-side*6,side*1.094)
            # Arrows and two wheel outlines orient riders at the crossing.
            for i in [-.414,.414]:
                for j in range(10):
                    def pt(u):
                        a=u*math.tau/10
                        return at(i+.273*math.sin(a),.18*math.cos(a),.12)
                    beam(art,pt(j),pt(j+1),.041,chalk)
            for a,b in [((.414,0),(.079,.209)),((.079,.209),(-.414,0)),((-.414,0),(-.114,-.124)),
                        ((-.114,-.124),(.079,.209)),((-.114,-.124),(.19,-.215))]:
                beam(art,at(*a,.121),at(*b,.121),.044,chalk)
            for v in (-.254,.254):
                beam(art,at(side*.986,v,.122),at(side*1.386,0,.122),.079,chalk)
            beam(art,at(side*.81,0,.122),at(side*1.32,0,.122),.092,chalk)
        # The concrete separators take their angled tops from the bluffs.
        for i in range(-7,8):
            if i==0 or x==1908 and i<0:continue
            at,h=site(k,x+i*4,2.883)
            corners=[(-.59,-.196),(.59,-.196),(.59,.196),(-.59,.196)]
            lo=[at(u,v,-.20) for u,v in corners]
            hi=[at(u*.819+.12,v*.69,.405+.21*u) for u,v in corners]
            for j in range(4):art.face((lo[j-1],lo[j],hi[j],hi[j-1]),(slate,slate,cream,cream))
            art.face(hi,(chalk,)*4)


def tower(k,art,huts,d,n):
    """Hut on an open X-braced frame, with the seaward glass raked out."""
    at,h=site(k,d,13.3)
    navy,blue,aqua,trim,white,timber,red,yellow=map(lin,(
        0x20394A,0x5EADCB,0x8FE4E8,0xC4EBE8,0xF5F4DF,0x69594A,0xEF3625,0xFBC03D))
    for side in (-1,1):
        for sign in (-1,1):
            art.box(at(side*2,sign*1.41,-3.9),(.203,.204,5.85),h,blue)
            beam(art,at(2*side,-1.41*sign,-.33),at(2*side,1.41*sign,1.869),.144,navy)
            beam(art,at(-2*sign,1.41*side,-.33),at(2*sign,1.41*side,1.878),.15,blue)
        art.box(at(0,1.425*side,1.679),(5.86,.234,.226),h,timber)
    art.box(at(0,0,1.887),(5.84,4.55,.26),h,blue)
    art.box(at(.124,.077,3.15),(3.67,2.782,1.54),h,navy)
    art.box(at(.124,.077,2.147),(3.67,2.804,1.049),h,aqua)
    # Smooth corners of the roof overhang leave a narrow dark fascia.
    art.box(at(.12,.153,4.661),(4.94,4.37,.143),h,navy)
    art.box(at(.12,.15,4.784),(5.18,4.55,.137),h,trim)
    for sign in (-1,1):
        for j in range(3):
            a=-1.711+j*1.225
            art.face([at(u,sign*v+.077,z) for u,v,z in ((a,1.403,3.196),(a+1.225,1.403,3.196),
                           (a+1.225,1.652,4.67),(a,1.652,4.67))],(navy,navy,blue,navy))
        for u in (-1.711,-.486,.739,1.964):
            beam(art,at(u,sign*1.414+.077,3.16),at(u,sign*1.659+.077,4.69),.103,white)
        for j in range(3):
            a=-1.326+j*.936
            art.face([at(.125+1.841*sign,v,z) for v,z in
                      ((a,3.19),(a+.936,3.19),(a+.936+.164*(j-0.5),4.68),(a+.164*(j-1.5),4.68))],(navy,navy,blue,navy))
        for j in range(4):
            beam(art,at(.125+1.86*sign,-1.314+j*.932,3.18),at(.125+1.86*sign,-1.543+j*1.091,4.69),.094,white)
        for u in (-2.831,-1.459,0,1.459,2.831):
            art.box(at(u,sign*2.186,2.13),(.097,.11,.97),h,aqua)
        for z in (2.5,3.03):
            art.box(at(0,sign*2.186,z),(5.79,.115,.114),h,trim)
            if sign==1:continue
            art.box(at(2.832,0,z),(.108,4.24,.107),h,trim)
            for y,w in ((-1.76,.851),(1.15,2.035)):
                art.box(at(-2.831,y,z),(.101,w,.107),h,trim)
    # Numbered station plate on the landward rail, hand-painted block digits.
    art.box(at(-1.487,-2.251,2.266),(1.442,.086,.896),h,trim)
    strokes=[(-.189,.3,.189,.3),(.179,.3,.179,-.3),(-.186,.3,-.186,-.3),(-.19,-.3,.19,-.3),(-.184,0,.19,0)]
    for centre,digit in ((-1.823,1),(-1.155,7 if d==1882 or n%2 else 8)):
        for j in ({1:[1],7:[0,1],8:[0,1,2,3,4]}[digit]):
            u,v,a,b=strokes[j]
            beam(art,at(centre+u,-2.32,2.718+v),at(centre+a,-2.32,2.718+b),.094,navy)
    # Clad just the rear door in the game's painted board material.
    picture(huts,[at(u,-1.337,z) for u,z in ((-.85,2.18),(.955,2.18),(.955,3.14),(-.85,3.14))],
            ((0,0),(.99,0),(.99,.36),(0,.36)))
    for v in (-1.346,.13):
        for z,w,c in ((0,.167,blue),(.529,.113,trim),(.974,.139,trim)):
            beam(art,at(-2.832,v,2.047+z),at(-10.39,v,-.561+z),w,c)
        for i in range(6):
            f=i/5
            art.box(at(-2.84-7.55*f,v,1.972-2.608*f),(.121,.127,1.095),h,aqua)
    for v in (-1.342,.13):
        for u in (-9.997,-7.051,-4.778):
            art.box(at(u,v,-3.85),(.114,.119,5.806+(u+2.831)*.345),h,navy)
    for i in range(30):
        f=(i+.5)/30
        art.box(at(-2.831-7.56*f,-.612,1.992-2.608*f),(.249,1.404,.173),h,blue if i%4 else aqua)
    # Sun-yellow rescue board, hung outboard of the ramp.
    def board(u,v):
        return at(-6.25+u,-1.491,.99+u*.345+v)
    for j in range(14):
        angle=math.tau*j/14;end=angle+math.tau/14
        art.face([board(0,0),board(1.69*math.cos(angle),.275*math.sin(angle)),
                  board(1.69*math.cos(end),.275*math.sin(end))],(yellow,)*3)
    beam(art,board(-.939,0),board(.956,0),.103,red)
    # Keep the long plank and post shadows close to the irregular sand.
    def footprint(u,v):
        x,y,_=at(u,v)
        return x,y,k.height_at(x,y)+.083
    shadow=lin(0xA97853)
    if shore(d)>28:
        art.face([footprint(u,v) for u,v in ((-2.94,1.27),(2.92,1.27),(.28,-5.71),(-4.96,-5.71))],(shadow,)*4)
        art.face([footprint(u,v) for u,v in ((-10.29,.018),(-4.31,-.384),(-5.57,-3.832),(-10.43,-1.42))],(shadow,)*4)
    # The animated flag uses this exact station and mast height.
    art.tube(at(-1.55,-1.265,4.918),.035,.026,2.217,white,white,7,cap=yellow)


def patrol(k,art):
    at,h=site(k,1895,12.81)
    red,white,glass,dark,trim,orange=map(lin,(0xE5352B,0xFFEFD2,0x29475F,0x273237,0xACBABF,0xFBB82F))
    def sand(u,v):
        x,y,_=at(u,v)
        return (x,y,k.height_at(x,y)+.089)
    art.face([sand(u,v) for u,v in ((-3.23,-2.65),(2.83,-2.65),(3.15,1.15),(-2.82,1.22))],(lin(0x95694D),)*4)
    for sign in (-1,1):
        for i in range(7):
            x=1.97+i*3.07
            v=sign+.015*i*i
            art.face([sand(x+u,v+b) for u,b in ((0,-.16),(3.07,.026),(3.07,.34),(0,.16))],(lin(0xC09871),)*4)
    # A pickup on the sand beyond station 17.
    base=k.height_at(*at(0,0)[:2])-at(0,0)[2]
    def box(u,v,z,l,w,b,c):art.box(at(u,v,base+z),(l,w,b),h,c)
    box(0,0,.513,5.9,2.182,.754,red)
    box(-.306,0,1.204,2.811,1.994,.921,glass)
    box(-.306,0,2.102,2.864,2.04,.134,red)
    box(-.306,0,2.24,.234,1.962,.131,orange)
    box(2.004,0,1.265,1.635,1.85,.19,dark)
    box(-2.98,0,.55,.19,2.218,.23,trim)
    box(-2.984,0,.84,.094,1.46,.336,dark)
    for sign in (-1,1):
        for u in (-1.677,-.42,1.042):box(u,sign,1.251,.114,.127,.91,red)
        box(0,sign*1.096,.928,5.847,.036,.192,white)
        box(-2.993,sign*.892,.913,.112,.376,.222,white)
        for u in (-1.887,1.829):
            for j in range(14):
                def tire(r,v):
                    a=j*math.tau/14
                    return at(u+r*math.cos(a),sign*v,base+.483+r*math.sin(a))
                def end(r,v):
                    a=(j+1)*math.tau/14
                    return at(u+r*math.cos(a),sign*v,base+.483+r*math.sin(a))
                art.face((tire(.484,.991),tire(.484,1.234),end(.484,1.234),end(.484,.991)),(dark,)*4)
                art.face((tire(.484,1.234),end(.484,1.234),end(.231,1.234),tire(.231,1.234)),(dark,)*4)
                art.face((tire(.231,1.234),end(.231,1.234),tire(0,1.234)),(trim,)*3)


def restore(k,art,x,left):
    """Short drift-fence runs stop before the path crosses the sand."""
    sand,moss,sage,timber,shade=map(lin,(0xF2D2A0,0x737443,0x859463,0xA17A50,0x886449))
    def ground(d,v):
        p=k.road.pos(d,v)
        return p[0],p[1],k.height_at(*p[:2])
    for i in range(-4,5):
        d=x+2.23*i
        at,h=site(k,d,left+.76*math.sin(d))
        base=k.height_at(*at(0,0)[:2])-at(0,0)[2]
        def tuft(u,v,z):return at(u,v,z+base)
        top=tuft(.16,0,.32+.168*math.sin(d*3))
        for j in range(8):
            a=math.tau*j/8;b=a+math.tau/8
            art.face((tuft(1.98*math.cos(a),1.08*math.sin(a),-.45),tuft(1.98*math.cos(b),1.08*math.sin(b),-.45),top),(shade,sand,sand))
            c=j*.569;dy=.39*math.sin(d)+.22*math.sin(a)
            tip=tuft(.56*math.cos(c),dy,.57+.218*math.sin(a))
            for m in range(4):
                t=math.tau*m/4
                art.face((tuft(.37*math.cos(c),dy,.208),tuft(.63*math.cos(c)+.29*math.sin(t),dy+.26*math.cos(t),.31),tip),(moss,moss,sage))
            if (i+j)%3==0:
                art.tube(tip,.022,.068,.069,moss,moss,4,cap=lin(0xF18CC8 if i%3 else 0xFFC32C))
    v=left-1.62
    for i in range(79):
        d=x-9.4+i*.24
        p=ground(d,v)
        art.box((p[0],p[1],p[2]-.18),(.137,.065,1.08+.091*math.sin(d*3)),heading(d),timber)
        if i%6==0 and i<78:
            for dz in (.246,.727):
                p2=ground(d+1.44,v)
                beam(art,(*p[:2],p[2]+dz),(*p2[:2],p2[2]+dz),.035,shade)


def beach_club(k,art,d,v,colour):
    """Striped rental canopies shade pairs of adjustable sunbeds."""
    chalk=lin(0xFFF7DA);frame=lin(0x7E6952);stripe=lin(colour)
    for i in range(4):
        x=d+4.8*i
        p,h=site(k,x,v+.95*math.sin(i))
        base=k.height_at(*p(0,0)[:2])-p(0,0)[2]
        def at(u,y,z):return p(u,y,z+base)
        art.tube(at(0,0,-.35),.039,.042,2.56,frame,frame,6)
        art.tube(at(0,0,2.17),.113,.088,.24,chalk,chalk,6,cap=stripe)
        for j in range(14):
            a=j*math.tau/14;b=(j+1)*math.tau/14
            def rim(angle,z):return at(1.72*math.cos(angle),1.72*math.sin(angle),z)
            colour=chalk if j%2 else stripe
            art.face((at(0,0,2.285),rim(a,1.72),rim(b,1.72)),(colour,)*3)
            art.face((rim(a,1.72),rim(b,1.72),rim(b,1.557),rim(a,1.557)),(colour,)*4)
        for sign in (-1,1):
            u=sign*1.13
            for y in (-.61,.43):
                art.box(at(u,y,-.349),(.727,.067,.715),h,chalk)
            art.box(at(u,.183,.335),(.752,1.69,.082),h,chalk)
            for a in (-.362,.362):
                beam(art,at(u+a,-.656,.397),at(u+a,-.901,.974),.057,chalk)
            for j in range(6):
                a=u-.36+j*.12
                art.face((at(a,-.655,.4),at(a+.12,-.655,.4),at(a+.12,-.903,.975),at(a,-.903,.975)),(stripe if j%2 else chalk,)*4)
            art.box(at(u,.279,.421),(.632,1.239,.02),h,stripe)
            art.box(at(u,.642,.444),(.635,.071,.014),h,chalk)


def veranda(k,art,d,base,sections):
    """Low oceanfront hotel with a wraparound porch and a shingled roof."""
    white,warm,shadow,teal,slate,tarp=map(lin,(0xFFF7DD,0xEED8B3,0xB1A995,0x33596B,0x667783,0x527F74))
    at,h=site(k,d,base)
    width=3.37*sections+.56
    length=width/2
    art.box(at(0,0,-.28),(width,10,10.51),h,warm)
    art.box(at(0,0,10.19),(width+.43,10.49,.23),h,white)
    art.roof(at(0,0,10.4),width,10,2.17,h,slate)
    art.box(at(-length*.729,-2.455,9.1),(1.23,1.64,4.46),h,warm)
    art.box(at(-length*.729,-2.455,13.56),(1.47,1.89,.255),h,white)
    for level in range(3):
        z=level*3.24
        art.box(at(0,4.93,z+.028),(width+3.721,3.93,.211),h,white)
        for side in (-1,1):
            art.box(at(side*(length+.901),-1.207,z+.028),(1.848,8.027,.211),h,white)
            art.box(at(side*(length+1.656),.892,z+1.189),(.107,12.051,.12),h,white)
            for i in range(5):
                y=-4.74+i*2.72
                art.box(at(side*(length+1.656),y,z-.169),(.18,.19,3.445),h,white)
                art.box(at(side*(length+.019),y+1,z+.765),(.07,1.485,1.615),h,teal)
                art.box(at(side*(length+.092),y+1,z+2.426),(.263,1.891,.167),h,white)
        for i in range(sections):
            x=(i-.5*(sections-1))*3.37
            art.box(at(x,5.033,z+.334),(2.094,.12,2.345),h,teal)
            art.box(at(x,5.097,z+.349),(.077,.154,2.41),h,white)
            art.box(at(x,5.089,z+2.132),(2.078,.134,.092),h,white)
            art.box(at(x,5.156,z+2.724),(2.33,.553,.143),h,white)
            if not level:
                for j in range(6):
                    color=white if j%2 else tarp
                    a=x-1.607+j*.531
                    art.face((at(a,5.15,2.8),at(a+.531,5.15,2.8),
                              at(a+.531,7.021,2.421),at(a,7.021,2.421)),(color,)*4)
                continue
            for j in range(6):
                art.box(at(x-1.4+j*.56,6.756,z+.239),(.066,.062,.988),h,white)
        if level:
            art.box(at(0,6.756,z+1.193),(width+3.648,.151,.124),h,white)
        for i in range(sections+1):
            art.box(at((i-sections*.5)*3.37,6.756,z-.163),(.203,.205,3.37),h,white)
    for i in range(3):
        x=(i-1)*width*.285
        art.box(at(x,3.898,10.4),(2.906,2.139,1.85),h,warm)
        art.box(at(x,5.006,10.652),(1.715,.088,1.314),h,teal)
        art.roof(at(x,3.888,12.249),2.93,2.219,.962,h+math.pi/2,slate)
    art.box(at(0,6.461,9.722),(width+3.712,1.693,.192),h,white)
    # The terrace wall returns inland beside the neighbouring porch.
    for z,thick,colour in ((-.211,.823,shadow),(.612,.113,white)):
        art.box(at(0,8.91,z),(width+4.537,.45,thick),h,colour)


def breakers(k,ocean):
    """Give just the breaking waves enough sections for short, moving crests."""
    previous=None
    for d in range(-72,9066,8):
        row=[]
        # In metres, from the wet margin out to the calmer water.
        for v in (-1,0,1.1,2.2,3.3,4.4,5.5,6.6,7.7,8.8,10,11.4,12.8,14.2,15.6,17,18.5,20,23,28,37,49):
            x,y,_=k.road.pos(d,shore(d)+v)
            row.append(((x,y,.35),(d,v)))
        row.append(((x,2600,.35),(d,2600-y+49)))
        if previous:
            for j in range(1,len(row)):
                quad=(previous[j-1],row[j-1],row[j],previous[j])
                picture(ocean,[pt for pt,uv in quad],[uv for pt,uv in quad])
        previous=row


def footbridge(k,art):
    """Pedestrian helix and the stair landing above the Pacific Coast Highway."""
    stone,concrete,steel,deck,asphalt,chalk,gold=map(lin,(0x92725A,0xC3BAA6,0x5A6469,0xE6DAC0,0x5D6062,0xEEE6D2,0xF4BC62))
    p=k.road.pos
    for d in range(4720,5439,16):
        for near,far,z,c in ((-30,-53,.085,asphalt),(-30.8,-31,.136,chalk),
                             (-52,-52.2,.136,chalk),(-41.23,-41.452,.139,gold),(-41.806,-42,.139,gold),
                             (-36.136,-36.336,.14,chalk),(-47.31,-47.51,.14,chalk)):
            l=4.2 if near==-36.136 or near==-47.31 else 16
            art.face([p(d+x,y,z) for x,y in ((0,far),(l,far),(l,near),(0,near))],(c,)*4)
        at,h=site(k,d,-29.7)
        if d%32==0:
            art.box(at(0,0,-.21),(.129,.103,1.105),h,steel)
            beam(art,at(0,0,.68),p(d+32,-29.7,.68),.18,concrete)
    at,h=site(k,5085,-19.58)
    def section(a,b):
        x,y,z,tx,ty=a;u,v,w,sx,sy=b
        def a0(r,t):return at(x+r*tx,y+r*ty,z+t)
        def a1(r,t):return at(u+r*sx,v+r*sy,w+t)
        art.face((a0(-1.56,0),a1(-1.56,0),a1(1.56,0),a0(1.56,0)),(deck,)*4)
        art.face((a0(-1.56,-.59),a0(1.56,-.59),a1(1.56,-.59),a1(-1.56,-.59)),(stone,)*4)
        for side in (-1.56,1.56):
            art.face((a0(side,0),a1(side,0),a1(side,-.59),a0(side,-.59)),(deck,deck,concrete,concrete))
            for t,width in ((.09,.23),(.666,.04),(1.123,.082)):
                beam(art,a0(side,t),a1(side,t),width,concrete if t<.1 else steel)
            beam(art,a0(side,0),a0(side,1.122),.076,steel)
            for j in [1,2,3,4]:
                def between(d):
                    return tuple(a+(b-a)*j/5 for a,b in zip(a0(side,d),a1(side,d)))
                beam(art,between(.149),between(1.107),.027,steel)
    def leg(x,y,z,a):
        if z<1:return
        art.box(at(x,y,-.89),(.513,1.771,z+.36),a,concrete)
        art.box(at(x,y,z-1.023),(.69,2.874,.475),a,deck)
    last=None
    for i in range(49):
        a=-math.tau*i/48;cs,sn=math.cos(a),math.sin(a);z=6.847*i/48
        current=(6.881*cs,6.881*sn,z,cs,sn)
        if last:section(last,current)
        if i%6==0 and i<48:leg(current[0],current[1],z,h+a-math.pi/2)
        last=current
    for i in range(1,25):
        y=-1.824*i
        current=(6.881,y,6.847+.69*math.sin(i*math.pi/24),1,0)
        section(last,current)
        if i in (5,20,24):leg(6.881,y,current[2],h-math.pi/2)
        last=current
    # A short stair against the bluff joins the overlook.
    for i in range(35):
        art.box(at(6.881+.378*i,-45.39,6.383+i*.181),(.384,3.053,.61),h,deck)
        for y in (-46.85,-43.95):
            if i%4==0:art.box(at(6.881+.378*i,y,6.947+i*.181),(.109,.109,1.132),h,steel)
    for y in (-46.85,-43.95):
        beam(art,at(6.88,y,8.061),at(19.78,y,14.238),.105,steel)
    art.box(at(19.931,-59.6,12.899),(3.031,31.73,.48),h,concrete)
    for v in (-45,-51,-57,-62):
        leg(19.941,v,13.474,h-math.pi/2)


def palisades(k,art):
    sand,clay,stone,grass,rail,trunk,pine=map(lin,(0xEAC495,0xC78153,0xAC7657,0x7D9955,0x7E5237,0x79513A,0x406248))
    p=k.road.pos;last=None
    for i in range(289):
        d=4636+i*3.2
        j=2.41*math.sin(i*.91)+1.6*math.cos(i*2.43)
        v=-56.7+j;h=12.84+.36*math.sin(i*.337)
        row=[p(d,v,-.63),p(d,v-4.7+j*.5,2.85+.54*j),p(d,v-9.2-j*.61,9+j*.62),
             p(d,v-16.5,h),p(d,-89,h),p(d,-116,12.44)]
        if last:
            for a,t in enumerate((stone,clay,sand,grass,grass)):
                c=t if i%5 else (clay if a<3 else grass)
                art.face((last[a],last[a+1],row[a+1],row[a]),(c,t,t,c))
        last=row
        art.box(p(d,-76,12.076),(.14,.148,2.158),heading(d),rail)
        for y in (13.464,14.17):beam(art,p(d,-76,y),p(d+3.2,-76,y),.125,rail)
        if i%3!=1:continue
        at,_=site(k,d,-78.92-j)
        tall=12+6*math.sin(i)+2*j
        top=at(j*.74,0,tall+12.71)
        beam(art,at(0,0,11.832),top,.354,trunk)
        for n in range(12):
            a=n*2.4;r=2.23+.81*math.sin(n*5)
            def leaf(l,v,z):
                return top[0]+l*math.cos(a)-v*math.sin(a),top[1]+l*math.sin(a)+v*math.cos(a),top[2]+z
            art.face((top,leaf(r*.5,.551,.335),leaf(r,0,-.34-n*.14),leaf(r*.5,-.551,.414)),(pine,grass,pine,grass))
        if i%4==1:
            art.tube(at(4.212,-7,11.6),.691,.37,7.31,trunk,trunk,7)
            for v in (2,5,9):
                art.tube(at(v,-7,16.69),.54,3.63,2.566,pine,pine,7)
                art.tube(at(v,-7,19.256),3.63,.12,1.63,pine,grass,7,cap=grass)


def date_palms(k,art):
    """Broad crowns and a broken centre line of old petioles."""
    bark,gold,dark,lit,leaf=map(lin,(0x87664A,0xB69464,0x46522D,0xB7BF6A,0x778C4A))
    for d,v,h,slope in ((84,-7.26,10.7,-.64),(99,-9.97,9.1,-1.28),(157,-6.44,12.11,.85),
                       (1879,-9.13,10.85,.48),(1901,-7.9,9.24,-1.7),(3191,-8.41,11,-1.5),
                       (3218,-7.38,10.3,.57),(3245,-9.35,8.01,-.86),(3261,-9.54,12,.92),
                       (5067,-9.52,8.66,.93),(5081,-8.91,12.1,-1.24),(5107,-8.31,10.31,-.74),
                       (5128,-13.2,13.2,1.57),(8504,-7.05,12.4,-1.24),(8531,-13.6,10,.74),
                       (8809,-12.3,9.83,1.05)):
        at,_=site(k,d,v)
        for i in range(16):
            r=i/16;q=(i+1)/16
            beam(art,at(slope*r*r,0,h*r-.214),at(slope*q*q,0,h*q),.498-.167*r,bark if i%3 else gold)
            art.tube(at(slope*q*q,0,h*q-.211),.316-.082*q,.205-.064*q,.165,gold,bark,7)
        art.tube(at(slope,0,h-.926),.603,.747,1.148,bark,dark,8)
        def tip(a,r,w,z):
            return at(slope+r*math.cos(a)-w*math.sin(a),r*math.sin(a)+w*math.cos(a),z+h)
        for j in range(23):
            a=j*2.4+j*.044
            bend=1.06-.053*j; length=3.07+.573*math.cos(j)
            def frond(t,w):
                return tip(a,t*length,w,2.064*math.sin(t*2.63)*bend+t*t*(1.7-j*.18))
            for i in range(6):
                t=i/6;w=.35*math.sin(t*2.05)+.11
                for sign in (-1,1):
                    art.face((frond(t,0),frond(t+.165,0),frond(t+.305,w*sign),frond(t+.17,w*.866*sign)),
                             (dark,leaf,lit if sign>0 else leaf,leaf))
        # Trunk and crown shade fall away from the seaward light.
        def on_sand(u,v):
            x,y,_=at(u,v)
            return x,y,k.height_at(x,y)+.034
        shade=lin(0xB69473)
        art.face([on_sand(u,y) for u,y in ((-.252,0),(.25,0),(-3.83,-8.83),(-4.325,-8.83))],(shade,)*4)
        for j in range(9):
            a=j*math.tau/9
            art.face((on_sand(-4.05,-8.85),on_sand(-4+2.3*math.cos(a),-9+2.3*math.sin(a)),
                      on_sand(-4+3.81*math.cos(a+.36),-9.21+3.63*math.sin(a+.36))),(shade,)*3)


def malibu(pier):
    """From the bay, the mountain foothills narrow into blue headlands."""
    for depth in (0,1):
        previous=None
        for i in range(105):
            x=9410+depth*229+44*math.cos(i*.133)+12*math.sin(i*.391)
            y=-420+27*i
            lift=(1-smooth(1080,2400,y))*(1-.246*depth)
            z=7+lift*(89+depth*51+25*math.sin(i*.426)+13*math.sin(i*.91)+9*math.cos(i*2.271))
            row=((x,y,-3),(x+14,y,z*.417),(x+18,y,z))
            if previous:
                base=lin(0xCFC3AF if depth==0 else 0xB9B7B7)
                ridge=lin(0xA29FAC if depth==0 else 0xCEC4C6)
                side=lin(0xC2B1AB if i%4 else 0xA9A2AB)
                pier.face((row[0],previous[0],previous[1],row[1]),(base,base,side,side))
                pier.face((row[1],previous[1],previous[2],row[2]),(side,side,ridge,ridge))
            previous=row
            if depth or i%5==0 or y>1500:continue
            for j in range(4):
                pier.box((x-5-j*3,y+j*6,-1.1),(8,6,5.679+(i+j)%4*1.85),0,lin(0xE5D8C6))


def pier_arch(k,pier,at,h,deck):
    """Bend the painted lettering with the bow. The bottom rail follows the same arc."""
    gold,light,navy,blue,white=map(lin,(0xFFC448,0xFFE290,0x163C78,0x2F5B8B,0xFFF9DE))
    panel=pictured(k,'HarborSign')
    def arch(t,z,x=-10.79):
        return at(x,8.82*t,deck+5.289+2.826*(1-t*t)+z*5.854)
    for i in range(32):
        a=i/16-1;b=(i+1)/16-1
        picture(panel,[arch(t,z) for t,z in ((-a,0),(-b,0),(-b,1),(-a,1))],
                [(i/32,0),((i+1)/32,0),((i+1)/32,1),(i/32,1)])
        top=.937-.172*smooth(.219,.628,abs(a))
        pier.face([arch(t,z,-10.523) for t,z in ((b,0),(a,0),(a,top),(b,top))],(navy,blue,blue,navy))
        beam(pier,arch(a,.021,-10.896),arch(b,.021,-10.896),.096,light)
        if abs(a)>.564:beam(pier,arch(a,.813,-10.936),arch(b,.813,-10.936),.083,white)
        if i%2:continue
        pier.tube(arch(a,.056,-10.977),.083,.082,.112,white,white,6,cap=gold)
    for sign in [-1,1]:
        v=sign*8.91
        pier.box(at(-10.159,v,deck+.7),(.953,1.267,9.061),h,navy)
        for y in (-.361,0,.361):
            pier.box(at(-10.709,v+y,deck+1.62),(.148,.218,7.971),h,gold)
        for z in (1.061,8.986):
            for j in range(3):
                pier.box(at(-10.362,v,deck+z+.354*j),(1.241,2.386-.19*j,.286),h,gold)
        for j in range(3):
            z=deck+4.66+.411*j
            pier.box(at(-10.454,v+sign*.573,z),(.766,2.429+j*.418,.273),h,gold)
        for i in range(5):
            def star(r):
                a=r*math.tau/5+.31
                return arch(.754*sign+.036*math.cos(a),.647+.049*math.sin(a),-10.911)
            beam(pier,star(i),star(i+2),.048,white)
    # A small projecting tablet, as on the familiar cafes sign.
    pier.box(at(-10.683,0,deck+6.947),(.409,4.562,1.27),h,blue)
    for z in (6.967,8.16):pier.box(at(-10.921,0,deck+z),(.069,4.619,.079),h,gold)
    letters=('111100100100111','010101111101101','111100110100100','111100110100111','111100111001111')
    for j,letter in enumerate(letters):
        for i,bit in enumerate(letter):
            if bit=='1':pier.box(at(-10.927,1.866-j*.835-.195*(i%3),deck+7.871-.174*(i//3)),(.073,.202,.178),h,white)


def hippodrome(pier,at,h,deck):
    """The surviving peach stucco carousel hall and three octagonal corners."""
    cream,peach,brick,sea,blue,gold=map(lin,(0xFFF1D1,0xEDA373,0x944F3A,0x59AFC7,0x265378,0xF1AA52))
    def bay(origin,angle,z,w,height):
        x,y=origin
        def point(u,v,t):
            return at(x+u*math.cos(angle)-v*math.sin(angle),y+u*math.sin(angle)+v*math.cos(angle),deck+z+t)
        pier.box(point(0,0,0),(w,.123,height),h+angle,blue)
        for i in (-1,1):
            pier.box(point(i*w*.224,.071,.134),(w*.384,.106,height-.122),h+angle,sea)
        pier.box(point(0,.116,-.069),(w+.394,.301,.18),h+angle,cream)
        for i in range(8):
            def arc(j):
                a=j*math.pi/8
                return point(math.cos(a)*w*.5,.138,height+math.sin(a)*w*.465)
            pier.face((point(0,.122,height),arc(i),arc(i+1)),(blue,sea,blue))
            beam(pier,arc(i),arc(i+1),.139,cream)
        beam(pier,point(0,.195,0),point(0,.195,height+w*.446),.081,blue)
    pier.box(at(-.23,-27,deck+.74),(19.42,24,9.284),h,peach)
    for z,thick,c in ((.77,.641,brick),(5.66,.316,cream),(9.65,.526,cream),(10.176,.36,brick)):
        pier.box(at(-.23,-27,deck+z),(19.971,24.519,thick),h,c)
    pier.box(at(-.23,-27,deck+10.53),(9.33,12,.92),h,cream)
    pier.roof(at(-.23,-27,deck+11.45),9.829,12.513,2.263,h,brick)
    for n in range(6):
        y=-19.86-n*2.847
        for z,r in ((1.571,2.846),(6.417,1.563)):bay((-9.963,y),math.pi*.5,z,1.787,r)
    for n in range(5):
        x=-6.14+n*2.915
        for z,r in ((1.636,2.855),(6.441,1.571)):bay((x,-14.951),0,z,1.871,r)
    for x,y in ((-8.795,-15.827),(-8.795,-37.878),(8.542,-15.827)):
        radius=2.748
        for z,r,t,c in ((.76,radius,12.844,peach),(.841,2.843,.829,brick),
                        (5.75,2.882,.312,cream),(10.04,2.875,.31,cream),(13.493,3,.394,cream),
                        (13.882,2.849,.314,brick)):
            pier.tube(at(x,y,deck+z),r,r,t,c,c,8,cap=c)
        for n in range(8):
            alpha=h+math.pi*(n+.5)/4
            centre=(x+2.58*math.cos(alpha-h),y+2.58*math.sin(alpha-h))
            for z,t in ((1.817,2.479),(6.495,2.188),(10.651,1.55)):
                bay(centre,alpha-h-math.pi/2,z,1.253,t)
        pier.tube(at(x,y,deck+14.193),2.816,.292,1.087,brick,gold,8,cap=gold)


def midway(pier,at,h,deck):
    white,navy,steel,light=map(lin,(0xFFEAC8,0x244B6B,0x6C8592,0xFFF7B6))
    colours=list(map(lin,(0xF25132,0xF9842D,0xFBC834,0x61B98C,0x3AA7D1,0x994485)))
    for v in range(11,197,11):
        for u in (-9.25,9.25):
            pier.tube(at(u,v,deck+.71),.124,.083,4.397,navy,steel,7)
            beam(pier,at(u,v,deck+5.11),at(u,v+.58,deck+5.465),.105,navy)
            beam(pier,at(u,v+.58,deck+5.465),at(u,v+1.135,deck+5.131),.112,navy)
            pier.tube(at(u,v+1.135,deck+4.744),.286,.204,.441,light,light,8,cap=navy)
            pier.tube(at(u,v+1.135,deck+4.911),.411,.089,.338,navy,steel,8)
    for i,v in enumerate((18,25,33,45,52,102,119,141,163)):
        u=-6.66
        pier.box(at(u,v,deck+.76),(2.82,2.21,1.325),h,colours[i%6])
        pier.box(at(u,v,deck+2.083),(2.941,2.33,.238),h,white)
        pier.tube(at(u,v,deck+2.32),.072,.062,1.957,navy,white,7)
        def rim(j,z):
            a=j*math.tau/12
            return at(u+2.161*math.cos(a),v+2.161*math.sin(a),deck+z)
        for j in range(12):
            c=colours[j%6]
            pier.face((rim(j,3.618),rim(j+1,3.618),at(u,v,deck+4.411)),(c,c,white))
            pier.face((rim(j,3.618),rim(j,3.26),rim(j+1,3.26),rim(j+1,3.618)),(c,)*4)


def timber(k,pier,at,h,deck):
    pale,wood,base,steel,white,black,yellow=map(lin,(0xBB926A,0x775240,0x3D3435,0x23698A,0xFFF4D4,0x302A29,0xFFC636))
    pier.box(at(0,93,deck),(22,270,.7),h,pale)
    # Underside and timber fascia remain visible from the bike lane.
    pier.face([at(u,v,deck+.01) for u,v in ((-11,-42),(-11,228),(11,228),(11,-42))],(base,)*4)
    for u in (-10.74,10.74):
        pier.box(at(u,94,deck-.346),(.452,270,.384),h,wood)
    for v in range(-41,226,6):
        pier.box(at(0,v,deck-.617),(22,.74,.62),h,base)
        for u in (-10.74,10.74):
            pier.box(at(u,v,deck+.7),(.129,.131,1.313),h,steel)
            for z,c in ((1.991,white),(1.445,steel),(1.077,steel)):
                beam(pier,at(u,v,deck+z),at(u,v+6,deck+z),.097,c)
            for i in range(1,10):
                y=v+i*.6
                pier.box(at(u,y,deck+.771),(.054,.061,1.184),h,steel)
        if -3<=v<=5:continue
        for u in (-9.624,-3.289,3.289,9.624):
            pier.tube(at(u,v,-6),.517,.353,deck+5.597,base,wood,9)
            pier.tube(at(u,v,deck-1.073),.414,.421,.46,base,wood,9)
            pier.tube(at(u,v,-3.5),.499,.471,.967,base,base,9)
            if v<-7 or v>8 and v<222:
                beam(pier,at(u,v+6,deck-.624),at(u,v,-1.982),.271,wood)
                beam(pier,at(u,v,deck-.62),at(u,v+6,-1.951),.21,base)
    # A pair of deeper beams span the clear passage.
    for u in (-9.665,-3.289,3.289,9.665):
        pier.box(at(u,3,deck-1.145),(.832,18.118,.561),h,wood)
    for v in range(-41,228):
        pier.box(at(0,v,deck+.70),(21.8,.044,.035),h,wood)
    pier.box(at(-10.957,0,deck-.81),(.174,14,.812),h,black)
    for i in range(12):
        v=-6.877+i*1.138
        pier.face([at(-11.143,v+a,deck+z) for a,z in ((.465,-.044),(.942,-.044),(.478,-.823),(0,-.823))],(yellow,)*4)
    # A cool shadow extends over both ribbons and feathers onto the sand.
    for start,end,z in ((-2.363,2.363,.154),(3.259,6.28,.044),(-4.93,-2.39,-.061),(6.347,9.261,-.124)):
        for i in range(-16,9,4):
            points=[k.road.pos(8830+i+a,b,z) for a,b in ((0,start),(4,start),(4,end),(0,end))]
            pier.face(points,(lin(0x887D7A if start==-2.363 else 0x9D8977),)*4)


def coasters(pier,at,h,deck):
    white,wood,base,yellow,red,teal,glass=map(lin,(0xFFF4DC,0x785843,0x3C3133,0xFFC42D,0xE34A31,0x428D91,0x39618B))
    pier.box(at(-47,95,deck),(82,105,.67),h,wood)
    for u in range(-86,-10,9):
        for v in range(44,147,8):
            pier.tube(at(u,v,-5.4),.542,.403,deck+5.4,base,wood,8)
            if u==-86 or v==44:
                beam(pier,at(u,v,-2.451),at(u,v+8,deck),.28,wood)
                beam(pier,at(u,v+8,-2.451),at(u,v,deck),.283,base)
    # A broad white A-frame carries the axle. Panels sit on the station roof.
    centre=at(-77,88,deck+22.8);radius=17.15
    for u in (-81,-73):
        for v in (74,102):
            beam(pier,at(u,v,deck+.675),centre,.811,white)
        beam(pier,at(u,74,deck+1.264),at(u,102,deck+1.264),.47,red)
    pier.box(at(-77,61,deck+.675),(14,18,4.22),h,teal)
    pier.box(at(-77,61,deck+4.891),(14.661,18.61,.38),h,white)
    for u in (-82.25,-78.75,-75.25,-71.75):
        for v in (54.45,58.8,63.15,67.5):
            pier.box(at(u,v,deck+5.245),(3.336,4.117,.177),h,glass)
    for u,v,w in ((-45,81,9),(-42,111,13),(-55,98,8),(-31,104,6)):
        pier.box(at(u,v,deck+.68),(w,w,4.14),h,teal)
        pier.tube(at(u,v,deck+4.81),w*.82,.391,4.51,white,red,10,cap=red)
        pier.tube(at(u,v,deck+9.241),.091,.09,1.823,white,white,6)
        pier.face((at(u,v,deck+11),at(u,v,deck+10.02),at(u-1.994,v,deck+10.52)),(red,)*3)
    # Bright pennants hang in shallow arcs between the loading stations.
    for v in (43.44,146.23):
        for u in range(-83,-12,14):
            pier.tube(at(u,v,deck+.666),.091,.081,7.229,white,white,6)
            for j in range(7):
                def line(m):
                    return at(u+2*m,v,deck+7.838-.941*math.sin(math.pi*m/7))
                beam(pier,line(j),line(j+1),.049,white)
                color=(red,white,teal,yellow)[(j+u)%4]
                pier.face((line(j+.857),line(j),at(u+j*2+.892,v-.112,deck+5.877-.981*math.sin((j+.42)*math.pi/7))),(color,)*3)
    # Rail pairs use the same crossfall as the running gear of the train.
    def path(a):
        return -43+21*math.sin(a),95+47*math.cos(a),deck+10.2+5.271*math.sin(2*a)+1.24*math.sin(3*a)
    track=[];last=None
    for i in range(241):
        t=i*math.tau/240
        x,y,z=path(t)
        track.append(at(x,y,z))
        u,v=-47*math.sin(t),21*math.cos(t)
        bank=.275+.164*math.cos(t*2)
        scale=math.cos(bank)/math.hypot(u,v)
        ends=[at(x+r*u*scale,y+r*v*scale,z+r*math.sin(bank)) for r in (-.69,.69)]
        if last:
            for a,b in zip(last,ends):beam(pier,a,b,.212,yellow)
        last=ends
        if i%2==0 and i<240:beam(pier,*ends,.167,red)
        if i%8==0 and i<240:
            for sign in (-1,1):
                beam(pier,at(x+sign*1.879*u*scale,y+sign*1.879*v*scale,deck+.669),ends[0 if sign<0 else 1],.255,teal)
    return centre,radius,track


def workout_sand(k,art):
    """Original Muscle Beach sits on the sand just south of the pier."""
    blue,grey,ivory,base,gold=map(lin,(0x38638A,0x6D8390,0xFFF8D7,0x353C4C,0xF5BE41))
    # Parallel bars near the trail, high swinging rings beyond them.
    for d,v in ((8524,11.37),(8530,11.37),(8536,11.37)):
        at,h=site(k,d,v)
        for side in (-.417,.417):
            for u in (-1.51,1.51):
                art.tube(at(u,side,-1.44),.081,.072,2.574,blue,blue,8)
            beam(art,at(-1.761,side,1.123),at(1.761,side,1.123),.093,ivory)
    for d in (8548,8557,8566):
        at,h=site(k,d,16)
        for u in (-4.367,4.367):
            for sign in (-1,1):
                beam(art,at(u,sign*2.43,-1.439),at(u,0,5.712),.211,grey)
                beam(art,at(u,sign*.383,4.76),at(u-sign*.756,0,5.741),.139,blue)
        beam(art,at(-4.873,0,5.711),at(4.873,0,5.711),.244,blue)
        for u in (-2.81,-.918,.918,2.81):
            beam(art,at(u,0,5.693),at(u,0,1.867),.051,base)
            for j in range(12):
                def ring(i):
                    a=i*math.tau/12
                    return at(u+.24*math.cos(a),0,1.691+.232*math.sin(a))
                beam(art,ring(j),ring(j+1),.056,gold)
    for x in (8610,8655,8747):
        at,h=site(k,x,9)
        for u in [-6,-1,4]:
            art.tube(at(u,0,-.93),.082,.069,5.726,grey,ivory,8)
            def flutter(a):
                return at(u+.36+1.092*math.sin(a*.619),.72*math.sin(a*.61),4.746-a*.743)
            for j in range(4):
                art.face((flutter(j),flutter(j+1),at(u+.032,0,4.767-(j+1)*.74),at(u+.032,0,4.767-j*.74)),
                         ((blue,ivory,gold)[(u+6)%3],)*4)


def beach_open(d):
    return any(a<=d<=b for a,b in ((-4,170),(1812,1940),(3140,3320),(4960,5220),(8380,8910)))


def scenery(k):
    art=Painted(k);pier=Painted(k,'peaks');ocean=pictured(k,'PacificWater')
    palms=[pictured(k,name) for name in ('FanPalm','LeaningPalm','PairedPalms')]
    flats=pictured(k,'BeachApartments');huts=pictured(k,'TowerBoards')
    wood=lin(0x715340);white=lin(0xE7DDD1)
    def panel(mesh,pts):
        picture(mesh,pts,((0,0),(1,0),(1,1),(0,1)))
    for d in range(-32,8960,19):
        for side in (-1,1):
            if side>0 and k.rng.random()<.87:continue
            v=side*k.rng.uniform(11,31);at,_=site(k,d,v);z=k.height_at(*at(0,0)[:2])-at(0,0)[2]
            tall=k.rng.uniform(9,19);j=k.rng.randrange(3);wide=tall*(.37 if j<2 else .62)
            if (v>0 and beach_open(d)) or 5060<d<5141 or 4700<d<5396 and v<-22:continue
            panel(palms[j],[at(.32*u,u,z+h) for u,h in ((-wide/2,0),(wide/2,0),(wide/2,tall),(-wide/2,tall))])
            # Follow the terrain. A level shadow cast from the upper bluff can float above the sand.
            if v<0:
                art.face([at(u,vv,z+.023) for u,vv in ((-.21,-.17),(1,-6),(3,-12),(1.7,-12),(-.23,-1))],(lin(0xB69D7D),)*5)
    # Fan palms have tapering ringed trunks and overlapping pleated leaf blades.
    for d in range(-10,8910,27):
        v=-k.rng.uniform(5.5,22) if d%4 else k.rng.uniform(8,15)
        if (v>0 and beach_open(d)) or 5060<d<5141 or 4700<d<5396 and v<-22:continue
        at,_=site(k,d,v);tall=k.rng.uniform(10,17);lean=k.rng.uniform(-1.4,1.4)
        for j in range(4):
            a=j/4;b=(j+1)/4
            beam(art,at(lean*a*a,0,tall*a-.18),at(lean*b*b,0,tall*b),.31-.09*a,lin(0x92785B))
        crown=at(lean,0,tall)
        for j in range(17):
            a=j*2.4;span=k.rng.uniform(1.7,3.5);cs=math.cos(a);sn=math.sin(a)
            def leaf(rad,side,lift):
                return (crown[0]+cs*rad-sn*side,crown[1]+sn*rad+cs*side,crown[2]+lift)
            shade=lin((0x748657,0x66774C,0x8A9258,0x71874D)[j%4]);light=lin(0x9CA367)
            mid=leaf(span*.64,0,.55);tip=leaf(span,0,-.9+j%4*.23)
            for side in (-1,1):
                edge=leaf(span*.68,side*.46,.18)
                art.face((crown,edge,mid),(shade,shade,light));art.face((mid,edge,tip),(light,shade,shade))
    previous=None
    # Keep the inland ridge in land chunks so the pier group retains
    # centimetre precision when the GLB exporter packs its coordinates.
    for i in range(110):
        x=-500+i*105;y=-1150-95*math.sin(i*.28)
        z=142+75*math.sin(i*.24)+37*math.sin(i*.66)+18*math.cos(i*1.45)
        row=((x,y,-5),(x,y,z),(x+27,y-52,z+17))
        if previous:
            art.face((row[0],previous[0],previous[1],row[1]),(lin(0xCBC2B4),lin(0xCBC2B4),lin(0x8088A0),lin(0xA19AAF)))
            art.face((row[1],previous[1],previous[2],row[2]),(lin(0xA19AAF),)*4)
        previous=row
    for d in range(-20,8910,5):
        at,_=site(k,d);v=k.rng.choice((-1,1))*k.rng.uniform(2.22,2.6)
        tone=lin(k.rng.choice((0xD9C6A1,0xD2BD9A,0xE3CCAA)))
        art.face((at(-1.6,v,.149),at(.5,v-.19,.149),at(1.7,v,.149),at(.6,v+.15,.149)),(tone,)*4)
    for d in range(22,8950,68):
        if 4680<d<5450:continue
        at,h=site(k,d,-k.rng.uniform(38,68));w=k.rng.uniform(10,24);t=k.rng.uniform(4,13)
        art.box(at(0,0,0),(w,10,t),h,lin(k.rng.choice((0xD1B594,0xDBB9A2,0xE2CCB6,0xB7B7AE))))
        art.box(at(0,0,t),(w+1,11,.42),h,white)
        panel(flats,[at(u,5.20,z) for u,z in ((-w/2,.10),(w/2,.10),(w/2,t),(-w/2,t))])
        panel(flats,[at(-w/2-.04,v,z) for v,z in ((5,.10),(-5,.10),(-5,t),(5,t))])
        for j in range(int(w//3)):
            for z in range(2,int(t),3):
                art.box(at(-w/2+2+3*j,5.1,z),(1.6,.12,1.4),h,lin(0x7E9498))
    promenade(k,art)
    for d,v,n in ((121,-26,8),(159,-24,6),(316,-31,11),(1790,-28,7),(1917,-29,9),
                  (2780,-25,7),(3524,-34,8),(6867,-30,7),(8190,-26,9),(8576,-24,8)):
        veranda(k,art,d,v,n)
    for i,d in enumerate((132,630,1210,1882,2500,3376,4120,5104,6200,7430,8360)):
        tower(k,art,huts,d,i)
    patrol(k,art)
    for d,v in ((84,10.62),(1906,16.81),(168,14),(1518,12),(1845,9.77),(3062,12),(3193,9.29),
                (3305,9.87),(5021,13),(6690,11),(7812,10),(8432,10)):
        restore(k,art,d,v)
    for d,v,c in ((102,20,0x218A83),(1940,23,0x5BA9C9),(2680,17,0xDA6546),(3650,21,0x188979),
                  (5094,26,0x4384BE),(6935,15,0x1C9897),(8003,21,0xD85F41),(8505,20,0x2179BF)):
        beach_club(k,art,d,v,c)
    date_palms(k,art)
    malibu(pier)
    breakers(k,ocean)
    palisades(k,art)
    footbridge(k,art)
    # Umbrellas and towels sit back from the riding line, with shadows on the sand.
    for d in range(32,8810,67):
        if beach_open(d):continue
        v=k.rng.uniform(8,24);q,_=site(k,d,v);base=k.height_at(*q(0,0)[:2])-q(0,0)[2]
        art.tube(q(0,0,base),.036,.032,1.92,wood,wood,6)
        shade=lin(k.rng.choice((0xD85748,0xD9AB36,0x238D82,0x4286BB)))
        for j in range(10):
            a=j*math.tau/10;b=(j+1)*math.tau/10;c=shade if j%2 else white
            vs=(q(0,0,base+2.13),q(1.42*math.cos(a),1.42*math.sin(a),base+1.56),q(1.42*math.cos(b),1.42*math.sin(b),base+1.56))
            art.face(vs,(c,)*3)
        art.box(q(1.3,-1.1,base+.037),(1.7,.78,.045),.3,shade)
    at,h=site(k,8830);deck=6.7
    timber(k,pier,at,h,deck)
    # Set the arch back from the front rail so it stays below the sky margin.
    pier_arch(k,pier,lambda u,v,z:at(u+5.872,v,z),h,deck)
    workout_sand(k,art)
    hippodrome(pier,at,h,deck)
    midway(pier,at,h,deck)
    centre,radius,track=coasters(pier,at,h,deck)
    pier.box(at(-13,-3.95,-.24),(.17,.17,3.27),h,wood)
    panel(pictured(k,'TrailShield'),[at(-13.14,v,z) for v,z in ((-3.044,1.167),(-4.856,1.167),(-4.856,3.869),(-3.044,3.869))])
    def three(p):return [round(p[0],3),round(p[2],3),round(-p[1],3)]
    return {'efforts':0,'pacificPark':{'wheelCentre':three(centre),'wheelRadius':radius,'track':[three(p) for p in track]}}


THEME={'lay':route,'road_builder':road,'land_builder':land,'terrain':{'sea':True},
       'road_half_width':2.38,'land':{'mid':0xDBC099},'haze':0xFFE2B5,'sky':[0xFFD293,0x76CFE0,0x3CAED9,0x1F85C8,0x2051AA],
       'light':[0xFFEDC7,1.85],'fill':[0xD9F2FF,0xDBC6A4],'sun_altitude':.18,'sun_azimuth':1.08,
       'palette':{'asphalt':0xC9BEB6,'paint':0xEEE5D8,'yellow':0xDAB249}}
