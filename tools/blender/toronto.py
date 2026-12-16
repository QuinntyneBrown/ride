"""Queens Quay waterfront, Martin Goodman Trail and its lakeside parks."""
import math
from iten_landmarks import pictured,picture,site
from worldkit import Painted,lin
from arenberg import beam

PROFILE = [[0, 76], [2000.0, 74.574], [2187.5, 74.8528], [2437.5, 74.5746], [2812.5, 74.9072], [3312.5, 74.3507], [3500.0, 74.6295], [3750.0, 74.3512], [6900.0, 77.1453], [7900.0, 76.0323], [8087.5, 76.3111], [8337.5, 76.0328], [11487.5, 78.8269], [11687.5, 78.6043], [11875.0, 78.8831], [13075.0, 77.3075]]

def elevation(d):
    for (a,z),(b,y) in zip(PROFILE,PROFILE[1:]):
        if d<=b:return z+(y-z)*max(0,(d-a)/(b-a))
    return PROFILE[-1][1]

def heading(d):
    # Long gentle changes of bearing follow the finger piers and the edge of each park.
    return .06*math.sin(d/440)+.09*math.sin(d/1130)

def route(course,theme,bc):
    stages=bc.stages(course['plan']);length=stages[-1]['to'];x=y=0;pts=[]
    for i in range(math.ceil((length+bc.LEAD_IN+bc.RUN_OUT)/bc.STEP)+1):
        d=i*bc.STEP-bc.LEAD_IN;h=heading(d)
        pts.append(dict(d=d,x=x,y=y,z=elevation(d),h=h,k=heading(d+.5)-heading(d-.5),g=100*(elevation(d+.5)-elevation(d-.5))))
        x+=bc.STEP*math.cos(heading(d+bc.STEP/2));y+=bc.STEP*math.sin(heading(d+bc.STEP/2))
    return pts,stages,length,sum((s['to']-s['from'])*s['level'] for s in stages)/length,1

def beach(d):
    return max(max(0,1-abs(d-c)/265) for c in (7085,12842))

def shore(d):
    return -12.5-3*math.sin(d/178)-21*beach(d)

def ribbon(r,m,i,left,right,high):
    pts=[]
    for j,edge in ((i,left),(i+1,left),(i+1,right),(i,right)):
        d=r.s[j]['d'];pts.append(r.at(j,edge(d),high))
    picture(m,pts,[(x*.24,y*.24) for x,y,z in pts])

def road(r,st,length,col,bc):
    m=bc.Builder('TrailPaving','terrain');m.colours=[];m.uvs=[]
    for i in range(len(r.s)-1):ribbon(r,m,i,lambda d:-2.8,lambda d:2.8,.006)
    m.build(col)

def land(r,col,theme,bc):
    meshes=[]
    for name in ('QuayGranite','BeachSand','HarbourWater','QuayRoad'):
        m=bc.Builder(name,'terrain');m.colours=[];m.uvs=[];meshes.append(m)
    for i,p in enumerate(r.s[:-1]):
        coast=meshes[1] if beach(p['d'])>.1 else meshes[0]
        ribbon(r,coast,i,shore,lambda d:-2.8,.01)
        ribbon(r,meshes[0],i,lambda d:2.8,lambda d:8,.015)
        ribbon(r,meshes[3],i,lambda d:8,lambda d:29,-.05)
        ribbon(r,meshes[0],i,lambda d:29,lambda d:320,-.08)
        # The camera measures visibility to the centre of the whole tile.
        # A 4.4 km-wide tile can vanish on Low even at the waterline.
        # Stop 1.8 km out, beyond the fog and ahead of the island panorama.
        ribbon(r,meshes[2],i,lambda d:-1800,shore,-1.07)
    for m in meshes:m.build(col)
    return None,lambda x,y:r.s[r.tree.find((x,y,0))[1]]['z']

def quay_towers(k,art):
    """Rounded blue balconies and upswept roof fins facing the water."""
    ivory,dark,sky,frame,aqua=map(lin,(0xEEECE5,0x2C5366,0x70A4BB,0xCBD9DD,0x448692))
    for row,distance in enumerate((157,242,331,2637,2718,2814)):
        at,h=site(k,distance,51+row%2*11)
        floors=(14,27,24,12,22,18)[row]
        art.box(at(0,0,-.13),(61,34,9.42),h,ivory)
        for i in range(-14,15):
            for top in (1,5.5):
                art.box(at(i*2,-17.1,top),(1.78,.27,3.18),h,dark if i%4 else aqua)
        art.box(at(0,-18.6,4.46),(61,4.2,.4),h,frame)
        for i in range(-6,7):art.tube(at(i*4.79,-19.74),.24,.23,4.45,dark,ivory,7)
        # Wrap floor bands and mullions around the convex southern bays.
        for u,extra in ((-13,0),(13,4)):
            height=9.3+3.18*(floors+extra)
            def point(a,r,z):return at(u+r*math.cos(a),r*math.sin(a),z)
            for level in range(floors+extra):
                base=9.3+3.18*level
                for j in range(16):
                    a,b=j*math.pi/8,(j+1)*math.pi/8
                    light=j%16 in (9,10,14)
                    for lo,hi,r,tint in ((0,.32,12.9,ivory),(.32,1.48,12.81,sky if light else aqua),(1.48,3.18,12.1,aqua if light else dark)):
                        pts=[point(q,r,base+z) for q,z in ((a,lo),(b,lo),(b,hi),(a,hi))]
                        art.face(pts,(tint,)*4)
            for j in range(8,17):
                a=j*math.pi/8
                beam(art,point(a,12.89,9.32),point(a,12.89,height),.25,frame)
            art.tube(at(u,0,height),12.93,12.93,.78,frame,ivory,16,cap=ivory)
            art.box(at(u,1,height),(13,12,5),h,frame)
            for v in (-8.3,8.3):
                for x in range(-9,10,6):
                    beam(art,at(u+x,v,height),at(u+x,v,height+7+x*.24),.4,ivory)
                beam(art,at(u-12,v,height+4.12),at(u+13,v,height+10.12),.65,ivory)
            art.face([at(u+x,v,height+7+x*.24) for x,v in ((-12,-8.3),(13,-8.3),(13,8.3),(-12,8.3))],(ivory,)*4)


def furnishings(k,art):
    """Long ipe benches, cedar mast lights, bike rings and streetcar stop."""
    slats=(0x683D27,0x915335,0x82462B,0x9F6141)
    post,silver,ink,red,blue,ivory=map(lin,(0x965B3F,0xBDCCD1,0x233340,0xDC372C,0x296487,0xF5F0E3))
    for d in (146,167,213,258,308,2621,2662,2697,4889,4982,7094,9872,12874):
        at,h=site(k,d,-4.5)
        art.box(at(.11,.026,.016),(4.37,.98,.013),h,lin(0x87736A))
        for i in range(11):
            a=math.pi*(i-5)/10
            art.box(at(0,.39*math.sin(a),.29+.18*math.cos(a)),(4.31,.082,.068),h,lin(slats[i%4]))
        for i in (-1.64,-.57,.57,1.64):
            for s in (-1,1):
                beam(art,at(i,.22*s,.37),at(i-.14,.32*s,.085),.094,red)
                art.box(at(i-.14,.32*s,.042),(.34,.13,.055),h,red)
            art.box(at(i,0,.24),(.174,.73,.17),h,red)
    for d in (155,158,180,2647,2660,4939,4944,7060,9900,12832):
        at,h=site(k,d,4.92)
        for u in (-.7,.7):
            art.tube(at(u,0),.042,.042,.94,ink,silver,7,cap=silver)
            def pt(i):return at(u+.352*math.cos(i*math.pi/8),-.04,.57+.352*math.sin(i*math.pi/8))
            for j in range(16):beam(art,pt(j),pt(j+1),.049,silver)
    for d in range(126,13210,42):
        at,h=site(k,d,7.46)
        art.tube(at(0,0),.155,.077,9.12,post,post,7)
        art.tube(at(0,0),.192,.163,1.26,ink,silver,7)
        for s in (-1,1):
            beam(art,at(0,0,8.6),at(0,s*1.08,9.29),.078,ink)
            beam(art,at(0,s*1.08,9.29),at(0,s*2.24,9.49),.077,ink)
            art.box(at(0,s*2.53,9.32),(.5,.98,.21),h,ink)
            art.box(at(0,s*2.53,9.27),(.39,.84,.059),h,ivory)
    at,h=site(k,151,-5)
    for side in (-1,1):
        beam(art,at(.05+side*.31,side*1.25,.06),at(.05+side*.31,side*1.25,2.57),.117,post)
    # Raised accessible island. Keep the eastbound rails visible in front of the stop.
    at,h=site(k,2683,10.46)
    art.box(at(0,0,-.087),(36,3.4,.3),h,silver)
    art.box(at(0,1.51,.216),(35.7,.32,.024),h,lin(0xFFBD15))
    art.box(at(0,-1.32,.214),(35.7,.23,.023),h,blue)
    for u in (-15,-11,-7,-3):
        for v in (-.85,.85):
            art.tube(at(u,v,.21),.087,.087,2.72,ink,silver,8)
        art.box(at(u,-.9,2.98),(.094,.087,.55),h,ink)
    for u in (-13,-9,-5):
        art.box(at(u,-.85,.42),(3.78,.036,1.82),h,lin(0x7FABB6))
        art.box(at(u,-.85,1.64),(3.79,.076,.139),h,ivory)
        art.box(at(u,-.52,.67),(3.78,.55,.14),h,ink)
    art.box(at(-9,0,2.89),(13.25,2.57,.124),h,blue)
    art.box(at(-9,0,3.02),(13.39,2.67,.14),h,silver)
    for v in (-.79,.79):
        art.tube(at(-17,v,.21),.13,.118,1.36,lin(0xFFB800),lin(0xFFF161),8,cap=ink)
        art.tube(at(-17,v,1.21),.128,.128,.17,ink,ink,8)


def wave_deck(k,art):
    """Simcoe's two swells share one profile for the planks, nosings and guard cables."""
    wood=list(map(lin,(0xBD723B,0xAB6430,0xD49153,0xC6783C,0xCB8443)))
    pale,dark,white,rail,steel=map(lin,(0xE79F61,0x64361F,0xF2E9D7,0x465F70,0xBBCCD6))
    at,_=site(k,4909)
    def pt(i,row,up=0):
        s=i/240
        crest=math.sin(s*math.tau)**2
        f=row/6
        edge=15.6+2.4*math.sin(math.pi*s)
        # A broad flat accessible strip, then five sloping timber terraces.
        lane=3.22 if row==0 else 6.1+f*(edge-6.1)
        lift=.112+f**1.14*(.17+crest*1.65)
        return at(46.8*s,-lane,lift+up)
    for i in range(240):
        for row in range(6):
            tint=wood[(i*7+row)%len(wood)]
            # Narrow dark plank joints and a pale face at each step.
            def surface(j):return pt(j,row+1,-.17 if row else -.065)
            points=[pt(i,row),surface(i),surface(i+.976),pt(i+.976,row)]
            art.face(points,(tint,)*4)
            art.face([surface(i),pt(i,row+1),pt(i+1,row+1),surface(i+1)],(dark,pale,pale,dark))
        if i%3==0:
            for row in range(2,7):beam(art,pt(i,row),pt(i+3,row),.072,white)
        if i%8==0:
            beam(art,pt(i,6),pt(i,6,1.13),.062,rail)
        if i%4==0:
            for z in (.23,.47,.71,.93,1.13):
                beam(art,pt(i,6,z),pt(i+4,6,z),.078 if z>1 else .025,steel if z>.94 else rail)
        if i%2==0:
            for row in (.12,.21):art.tube(pt(i,row,.009),.036,.036,.028,rail,steel,6,cap=steel)
    beam(art,pt(240,6),pt(240,6,1.13),.062,rail)


def schooner(k,art):
    """Dark gaff schooner alongside a timber pontoon, cream sails furled at the booms."""
    at,h=site(k,4958,-36)
    ink,gold,spar,cream,red=map(lin,(0x14202B,0xE9B44E,0x87532C,0xFCF0D7,0xCC2130))
    for side in (-1,1):
        def edge(i,z):
            s=i/24
            return at(43*s-21.5,side*(.21+3.87*math.sin(s*math.pi)**.42),z+1.1*(s*2-1)**4)
        for i in range(24):
            for lo,hi,tint in ((-2.7,.74,ink),(.74,.86,gold),(.86,1.15,ink)):
                pts=[edge(n,z) for n,z in ((i,lo),(i+1,lo),(i+1,hi),(i,hi))]
                art.face(pts if side<0 else pts[::-1],(tint,)*4)
    art.box(at(1,0,.34),(27,4.3,.84),h,spar)
    art.box(at(5,0,1.18),(8,4.2,1.65),h,cream)
    for i in range(6):art.box(at(i*1.2+2,-2.13,1.61),(.92,.13,.91),h,ink)
    for u,top in ((-13,17),(-2,21),(10,19)):
        art.tube(at(u,0,.6),.24,.11,top,spar,ink,8)
        beam(art,at(u-1,0,3.46),at(u+9,0,4),.21,spar)
        beam(art,at(u+.3,0,3.89),at(u+8.81,0,4.34),.52,cream)
        beam(art,at(u,0,top-2),at(u+6,0,top+1),.152,spar)
        for du in (-9,-3,2,8):
            beam(art,at(u,0,top-.4),at(u+du,2.46,.92),.041,ink)
        art.face([at(u,0,top),at(u+2.58,0,top+.35),at(u,0,top+1)],(red,)*3)
    beam(art,at(-18,0,1.74),at(-28,0,3.18),.22,spar)
    beam(art,at(-28,0,3.18),at(-13,0,17),.064,ink)
    art.box(at(0,6,-1.15),(55,2.66,.46),h,spar)
    for u in range(-25,28,5):art.tube(at(u,6,-1.34),.22,.22,1.67,ink,ink,8,cap=cream)


def landing(k,art):
    """Historic Pier 6 and a smaller blue ticket annex bracket the island boat."""
    ink,blue,silver,red,cream,glass,deck=map(lin,(0x172435,0x155297,0xCDDCE0,0xFF1617,0xFFFBF2,0x395A74,0x997456))
    at,h=site(k,9926,-10.75)
    # Corrugated steel transom and vertical seams across the sliding doors.
    # Reuse the course's existing landmark texture slot for the corrugation.
    steel=pictured(k,'WaveTimber')
    def fascia(pts):
        picture(steel,[at(*p) for p in pts],[(0,0),(1,0),(1,1),(0,1)])
    fascia([(-8.39,-4.5,4.01),(-8.39,4.5,4.01),(-8.39,.027,8.16),(-8.39,-.027,8.16)])
    for v in (-3.97,-1.25,1.25,3.97):
        w=.38 if abs(v)>3 else .116
        fascia([(-8.17,v-w,.19),(-8.17,v+w,.19),(-8.17,v+w,4.14),(-8.17,v-w,4.14)])
    fascia([(-8,4.61,4.01),(8,4.61,4.01),(8,4.61,4.74),(-8,4.61,4.74)])

    art.box(at(0,0,-1.36),(22,17,1.46),h,deck)
    art.box(at(0,0,.11),(16,9,4.72),h,red)
    art.roof(at(0,0,4.79),16,9,3.36,h,red)
    for s in (-1,1):
        for i in range(32):art.box(at(-7.93+.5*i,4.52*s,.17),(.087,.11,4.54),h,lin(0xE31F23))
        beam(art,at(-8.44,0,8.19),at(-8.44,4.96*s,4.77),.26,cream)
        beam(art,at(-8.33,4.92*s,4.74),at(8.33,4.92*s,4.74),.24,cream)
        for u in (-5,0,5):
            art.box(at(u,4.57*s,.19),(3.38,.16,3.8),h,cream)
            for x in (-.71,.71):
                art.box(at(u+x,4.68*s,.22),(1.37,.1,2.74),h,glass)
                art.box(at(u+x,4.68*s,3.17),(1.37,.1,.62),h,ink)
    for v in (-2.51,0,2.51):
        art.box(at(-8.05,v,.17),(.16,2.21,3.86),h,cream)
        art.box(at(-8.19,v,.23),(.16,1.96,2.96),h,glass)
        art.box(at(-8.19,v,3.34),(.16,1.96,.58),h,ink)
        beam(art,at(-8.29,v,.21),at(-8.29,v,3.14),.086,silver)
        beam(art,at(-8.3,v,4.29),at(-8.94,v,4.48),.071,ink)
        art.tube(at(-8.91,v,4.23),.25,.08,.23,ink,ink,7)
    at,h=site(k,9880,-23)
    art.box(at(0,1.5,-1.32),(8,22.1,1.53),h,deck)
    art.box(at(0,-.5,.23),(4.45,7.8,2.67),h,silver)
    for v in (-3,-.5,2):
        for side in (-1,1):
            art.box(at(2.25*side,v,.96),(.16,2.12,1.28),h,glass)
            art.box(at(2.44*side,v,.92),(.45,2.27,.14),h,blue)
        art.tube(at(3.19,v,.21),.082,.078,3.1,ink,blue,8)
    for x in (-1.06,1.06):
        art.box(at(x,3.42,1.1),(1.86,.14,1.34),h,glass)
        art.box(at(x,3.59,1.02),(2.0,.42,.13),h,blue)
        art.tube(at(x*2.96,4.66,.21),.077,.073,2.98,ink,blue,8)
    art.box(at(0,0,3.03),(7.4,11.4,.41),h,blue)
    art.box(at(0,0,3.44),(7.46,11.5,.126),h,silver)
    for v in (-7,-1,7):
        for x in (-3.86,3.86):
            art.tube(at(x,v,-1.35),.32,.32,2.14,ink,ink,9,cap=cream)
            for i in range(3):art.tube(at(x,v,-.62+i*.27),.53,.54,.19,ink,ink,10,cap=ink)


def park_beaches(k,art,trees,card,furniture):
    """HTO's ribbed steel and Sugar Beach's scalloped shells over paired slatted chairs."""
    steel,post,white,timber,sand=map(lin,(0x72898F,0xB7C4C5,0xFFF9EF,0x78482D,0xBEA382))
    def parasol(d,lane,pink,near):
        at,h=site(k,d,-lane)
        radius=1.66 if pink else 1.37
        shade,fold,edge=map(lin,(0xFF7AB8,0xFF97CA,0xFD6AA3) if pink else (0xFFCB05,0xFFE436,0xEBA910))
        segments=24 if near else 8
        art.tube(at(0,0,.019),.114,.082,.156,steel,steel,8)
        art.tube(at(0,0,.12),.062,.041,2.56,steel,post,8)
        def point(i,t):
            a=i*math.tau/segments
            scallop=.074*math.sin(4*a)**2 if pink else 0
            return at(radius*t*math.cos(a),radius*t*math.sin(a),2.94-.53*t*t-t**3*scallop)
        for j in range(segments):
            for t,u in ((.015,.58),(.58,1)):
                pts=[point(j,t),point(j,u),point(j+1,u),point(j+1,t)]
                # Two tonal rows in the beach material. Fade along each
                # rib without letting a backlit shade turn muddy at low detail.
                band=(.74 if pink else .24)+(.084 if j%3 else 0)
                picture(furniture,pts,[(t,band),(u,band),(u,band+.07),(t,band+.07)])
                underside=[(x,y,z-.092) for x,y,z in pts[::-1]]
                picture(furniture,underside,[(t,band),(u,band),(u,band+.053),(t,band+.053)])
            a,b=point(j,1),point(j+1,1)
            picture(furniture,(a,(a[0],a[1],a[2]-.092),(b[0],b[1],b[2]-.092),b),[(.72,band),(.96,band),(.96,band+.08),(.72,band+.08)])
            if near and not pink and j%3==0:
                x,y,z=point(j,.67)
                beam(art,at(0,0,1.97),(x,y,z-.1),.046,edge)
                beam(art,(x,y,z-.1),point(j,1),.044,edge)
            def shadow(i):
                a=i*math.tau/segments
                return at(.8+radius*math.cos(a),-.58+radius*math.sin(a),.025)
            art.face((at(.8,-.58,.025),shadow(j),shadow(j+1)),(sand,)*3)
        if not near:return
        art.tube(at(0,0,2.89),.113,.091,.112,edge,shade,8,cap=shade)
        # Generous arms, angled back and sloped seat. White three-slat chairs
        # at Sugar Beach and darker five-slat timber chairs at HTO.
        for side in (-1,1):
            n=3 if pink else 5
            tint=white if pink else timber
            a=side*.36+.27
            def chair(x,y,z):
                return at(side*.72+x*math.cos(a)-y*math.sin(a),-.24+x*math.sin(a)+y*math.cos(a),z)
            for s in (-1,1):
                beam(art,chair(s*.314,-.29,.032),chair(s*.314,-.29,.642),.071,tint)
                beam(art,chair(s*.314,-.37,.455),chair(s*.314,.53,.058),.084,tint)
                beam(art,chair(s*.359,-.336,.63),chair(s*.359,.369,.63),.138,tint)
            beam(art,chair(-.36,.33,.628),chair(.36,.33,.628),.069,tint)
            for j in range(n):
                x=-.31+(j+.5)*.62/n
                art.box(chair(x,.022,.344),(.554/n,.64,.055),h+a,tint)
                # A solid slat keeps its edge in the quantised GLB.
                beam(art,chair(x,.231,.345),chair(x,.526,1.24-.22*abs(x)),.545/n,tint)
    def meadow(d,lane):
        at,_=site(k,d,-lane)
        for i in range(16):
            def green(j,t):return at(9*t*math.cos(j*math.pi/8),4.7*t*math.sin(j*math.pi/8),.062+1.62*(1-t*t))
            for t,u in ((.006,.36),(.36,.75),(.75,1)):
                pts=[green(i,t),green(i,u),green(i+1,u),green(i+1,t)]
                art.face(pts,tuple(lin(c) for c in (0x91BA41,0x58822A,0x598C34,0x7FAD38)))
        card(trees,lambda u,v,z:at(u,v,z+1.62),11,10,3)
    for d,lane in ((7015,11),(7086,10),(7118,19),(12853,10),(12874,21)):meadow(d,lane)
    for c,pink in ((7050,False),(12810,True)):
        parasol(c-1.61,6.18,pink,True)
        parasol(c+3.74,12.96 if pink else 9.21,pink,True)
        parasol(c+.48,17.84 if pink else 13.66,pink,True)
        for row,lane in enumerate((8.3,14.6,21.4,26.6)):
            for j in range(9):
                d=c+3.3+row*2.47+j*6.4
                if (pink and row==0 and j in (0,1,3,4)) or (row==1 and j==0):continue
                if row==0 and 26<d-c<51:continue
                if not pink and row==0 and j==0:continue
                parasol(d,lane+math.sin(d*.519),pink,d<c+38 and row<3)
        for j in range(-3,10):
            at,h=site(k,c+j*6,shore(c+j*6)+.34)
            art.tube(at(0,0,.01),.053,.045,1.14,steel,post,7)
            for z in (.38,.78,1.13):beam(art,at(0,0,z),at(6,0,z),.046,steel)
    # Brushed HTO letters and orange crossbar.
    at,h=site(k,7058,-5.84)
    stone=lin(0xA1ACAC)
    art.box(at(0,0,.02),(.86,4.04,.184),h,white)
    for v in (1.74,.81,-.069):art.box(at(0,v,.178),(.374,.255,1.58),h,stone)
    art.box(at(0,1.27,.84),(.38,.96,.255),h,stone)
    art.box(at(0,-.069,1.55),(.393,1.274,.235),h,lin(0xFF6518))
    def letter(i):return at(0,-1.24+.62*math.cos(i*math.pi/10),.968+.655*math.sin(i*math.pi/10))
    for j in range(20):beam(art,letter(j),letter(j+1),.243,stone)
    # Glacier boulder painted in thirteen alternating stripes over its uneven crown.
    at,h=site(k,12836,-7.82)
    for i in range(13):
        tint=lin(0xF22937 if i%2==0 else 0xFFF9ED)
        def stone_pt(j,t):
            x=-3.25+j*.5
            edge=math.sqrt(1-.078*x*x)
            return at(x,2.88*t*edge,.057+edge*(1.18-.97*t*t)+.072*math.sin(4*x))
        for m in range(10):
            a,b=-1+m*.2,-.8+m*.2
            art.face([stone_pt(u,v) for u,v in ((i,a),(i+1,a),(i+1,b),(i,b))],(tint,)*4)
        for s in (-1,1):
            a,b=stone_pt(i,s),stone_pt(i+1,s)
            art.face((a,b,(b[0],b[1],b[2]-.45),(a[0],a[1],a[2]-.45)),(tint,)*4)
    # Flush grey plaza and white maple-leaf fountain.
    at,h=site(k,12818,-7.38)
    art.box(at(0,0,.01),(8.31,7.82,.07),h,lin(0xADABA6))
    leaf=[(0,3.29),(.64,2.13),(1.19,2.45),(.83,.56),(1.91,1.42),(2.18,.94),(3.35,1.15),(3.03,.085),(3.53,-.14),(1.68,-1.7),(1.98,-2.21),(.125,-1.81),(0,-1.8)]
    for s in (-1,1):
        for a,b in zip(leaf,leaf[1:]):
            pts=[at(0,0,.092),at(s*a[0],a[1],.092),at(s*b[0],b[1],.092)]
            art.face(pts[::-1] if s>0 else pts,(white,)*3)
    art.box(at(0,-2.3,.09),(.246,1.6,.025),h,white)


def scenery(k):
    art=Painted(k);facades=pictured(k,'QuayCondos');trees=pictured(k,'MapleTrees')
    people=pictured(k,'TrailVisitors');sky=pictured(k,'IslandHorizon')
    trail=pictured(k,'TrailMarkings');furniture=pictured(k,'BeachFurniture')
    gray,steel,glass,wood,white,rail,iron,red,buff=map(lin,(0xB9B9B1,0x8A9094,0x7098A7,0x9F8468,0xECE9DC,0x858684,0x51636B,0xB35A49,0xC2AB8C))
    quay_towers(k,art)
    furnishings(k,art)
    wave_deck(k,art)
    schooner(k,art)
    landing(k,art)
    lake,lawn=map(lin,(0x009CF9,0x80DD08))
    def panel(m,pts,idx=0,cols=1):
        u=idx/cols;v=(idx+1)/cols;picture(m,pts,((u+.002,0),(v-.002,0),(v-.002,1),(u+.002,1)))
    def card(m,at,w,h,i):
        panel(m,[at(0,v,z) for v,z in ((-w/2,0),(w/2,0),(w/2,h),(-w/2,h))],i,4)
    park_beaches(k,art,trees,card,furniture)
    for j,d in enumerate(range(-72,13280,12)):
        at,h=site(k,d)
        for v in (-2.94,2.94):art.box(at(0,v,.01),(11.98,.27,.16),h,gray)
        # Blue nearest the water. Follow the route samples so stripes meet on bends.
        for v,tint in ((-.134,lake),(.134,lawn)):
            points=[k.road.pos(d+x,v+y,.019) for x,y in ((-6,-.089),(6,-.089),(6,.089),(-6,.089))]
            art.face(points,(tint,)*4)
        if j%2==0:art.box(at(0,0,.021),(2.4,.056,.005),h,white)
        if j%23==11:
            for side in (-1,1):
                for x in range(5):
                    art.box(at(-2.8+x*1.4,side*2.47,.018),(.8,.49,.008),h,lake)

        for v in (13.1,14.54,17.1,18.54):
            a,b=k.road.pos(d-6,v,.018),k.road.pos(d+6,v,.018)
            beam(art,a,b,.081,iron)
            beam(art,k.road.pos(d-6,v,.057),k.road.pos(d+6,v,.057),.036,gray)
        if j%3==0:
            art.tube(at(0,21,.0),.17,.11,6.6,steel,steel,8)
            beam(art,at(0,21,6.63),at(0,12.34,6.3),.055,iron)
            for v in (13.82,17.82):beam(art,at(-18,v,6.18),at(18,v,6.18),.026,iron)
        if j%4==2:
            panel(trail,[at(x+3.16,v,.027) for x,v in ((-1.4,-1.6),(1.4,-1.6),(1.4,-.6),(-1.4,-.6))])
        if j%4==0 and not (86<d<380 or 2579<d<2868):
            ht=k.rng.uniform(19,69);w=k.rng.uniform(26,42)
            at,h=site(k,d,42+k.rng.uniform(0,14));art.box(at(0,9,-.07),(w,18,ht),h,gray)
            for v in (-.09,18.1):
                panel(facades,[at(x,v,z) for x,z in ((-w/2,0),(w/2,0),(w/2,ht),(-w/2,ht))],j//4%4,4)
            for x in (-w/2-.06,w/2+.06):
                panel(facades,[at(x,v,z) for v,z in ((0,0),(18,0),(18,ht),(0,ht))],j//4%4,4)
        if not (2616<d<2682 or d==156 or 4890<d<4934 or 9861<d<9918 or 7030<d<7066 or 12790<d<12832):
            at,h=site(k,d+2,5.9)
            art.box(at(0,0,.019),(2.1,1.86,.084),h,lin(0x9E9079))
            # The two middle trees overlap their atlas boundaries. Keep their
            # broken fringe clear of the foreground and the CN Tower.
            variant=0 if j%3 else 3
            card(trees,at,k.rng.uniform(6.2,8.55),k.rng.uniform(7.4,10.5),variant)
        if j%3==1 and beach(d)<.08 and not(4760<d<5090 or 9812<d<10017 or 2571<d<2746 or 131<d<168):
            at,h=site(k,d-2,-7.5)
            art.box(at(0,0,.016),(2.16,2.16,.101),h,lin(0x948875))
            card(trees,at,9.56,10.38,0)
        if j%5==0 and d!=168 and not 9840<d<9940 and not 12806<d<12831:
            at,h=site(k,d+6,-5.1);card(people,at,(1.32,2.23,3.42,2.32)[j//5%4],1.8,j//5%4)
        if beach(d)<.06 and not (4906<d<4968 or 9870<d<9940):
            at,h=site(k,d,shore(d)+.28)
            for u in (-5.9,0):art.tube(at(u,0,-.03),.068,.058,1.05,iron,steel,7)
            for z in (.49,.96):beam(art,at(-6,0,z),at(6,0,z),.038,steel)
    for j,d in enumerate((197,229,12841)):
        at,h=site(k,d,4.5 if j%2 else -4.9)
        card(people,at,1.68,1.71,1)
    for j in range(80):
        a=j*math.tau/80;b=(j+1)*math.tau/80;u=(j%20)/20;v=u+1/20
        if j//20%2:u,v=1-u,1-v
        def e(t,z):return 6300+16100*math.cos(t),13000*math.sin(t),z+76
        picture(sky,(e(a,-1788),e(b,-1788),e(b,10900),e(a,10900)),((u,0),(v,0),(v,1),(u,1)))
        # Extend the blue crown above the steepest upward camera pitch.
        picture(sky,(e(a,10900),e(b,10900),e(b,26500),e(a,26500)),((u,1),(v,1),(v,1),(u,1)))
    return {'efforts':0}
THEME={'lay':route,'road_builder':road,'land_builder':land,'road_half_width':2.8,'terrain':{'sea':False},'land':{'mid':0xABAC9C},'sky':[0xB6D3E3,0xACD0E8,0x81B9E1,0x5695CA,0x427EB7],'haze':0xBED5DF,'light':[0xFFF3DB,1.53],'fill':[0xBDD8EC,0x918D75],'sun_altitude':.86,'sun_azimuth':-.83}
