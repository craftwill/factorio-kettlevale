"""Cups, cherries and shoots. Same unit, key and rim light as drinks.py."""
from food import *
from drinks import glassy
from math import sin as S,cos as C,pi as PI,tau as T
for key,a,b in [('jade',(.015,.16,.090),(.08,.40,.13)),('springtip',(.20,.40,.015),(.57,.75,.08)),('wilt',(.020,.011,.004),(.16,.08,.013))]:
    SPEC[key]=lambda g,a=a,b=b:leaf(g,a,b)
SPEC['roast']=lambda g:soft(g,(.134,.041,.012),.32,.1,(.037,.006,.002),16,.83,.25,.95,.8)
SPEC['parchment']=lambda g:soft(g,(.56,.56,.255),.59,.16,(.157,.23,.051),14,.45,.08,.55)
SPEC['cafe']=lambda g:enamel(g,(.017,.038,.041),.19,.52,.26)
SPEC['celadon']=lambda g:enamel(g,(.14,.54,.33),.16,.31,.18)
SPEC['coffee-skin']=lambda g:fruit(g,(.39,.002,.003),(.84,.044,.008),.28,.3)
for key,a,b in [('shot',(.025,.004,.001),(.21,.045,.004)),('crema',(.37,.078,.006),(.82,.38,.058)),('leafliquid',(.109,.132,.006),(.455,.42,.022)),('oolong',(.035,.004,.0007),(.218,.044,.003)),('applebrew',(.224,.03,.002),(.588,.169,.008)),('ruby',(.117,.001,.003),(.51,.008,.021)),('cafe-au-lait',(.51,.237,.063),(.85,.57,.245))]:
    SPEC[key]=lambda g,a=a,b=b:liquid(g,a,b,.058,.227,.16)

def lamina(p,L,a,lift=.2,m='jade',bend=.18,veins=True):
    # Lance-shaped leaf. Small teeth along the outer lip, depressed midrib and a twisted tip.
    x,y,z=p
    def at(u,v,h=0):
        w=L*.198*max(0,S(PI*u**.93))**.83
        q=v*w*(1+.04*C(24*PI*u)*abs(v))+.046*L*S(PI*u*1.5)
        d=L*u
        return x+d*C(a)-q*S(a),y+d*S(a)+q*C(a),z+h+L*(u*lift+bend*S(PI*u)+.017*S(11*u)*v)+w*(.34*abs(v)+.18*v*S(u*5))
    N=29 if veins else 11
    V=[at(i/(N-1),v) for i in range(N) for v in (-1,-.55,0,.55,1)]
    F=[(i,i+5,i+6,i+1) for i in range(len(V)-5) if i%5<4]
    o=mesh(V,F,m,0,150)
    if veins:
        o.modifiers.new('edge','SOLIDIFY').thickness=.011*L
        for i in range(1,7):
            for e in [-1,1]:
                u=i*.113
                tube([at(u+t*.154,t*.92*e,.006*L) for t in [0,.45,.9]],[.007*L,.005*L,.001*L],'grass',5)
    tube([at(i*.09,0,.008*L) for i in range(12)],[.015*L,.01*L,.002*L],'leafy' if m=='jade' else 'grass',6,False)
def sprig(x,y,z,s=1,red=False,hero=False,seed=8):
    r=random.Random(seed)
    def pos(t):return (x+s*(.183*S(3*t)-.12),y+s*(.54*t-.28),z+t*s)
    tube([pos(t) for t in [0,.32,.65,1]],[.046*s,.026*s,.013*s],'bark' if red else 'grass',7)
    for j in range(6):
        t=.31+j*.119
        X,Y,Z=pos(t)
        a=(j*2.4+seed*.8) if not hero else [.4,2.66,3.1,.05,1.8,1.1][j]
        h=(.1+.32*t if hero else r.uniform(-.16,.32))
        L=s*(.81-.29*t)*(1.15 if hero else .86)
        lamina((X,Y,Z),L,a,h,('leafd' if red else 'springtip') if j%2==0 else 'jade',r.uniform(.08,.25),hero)
        if red and j<5:
            for i in range(3 if hero else 2):
                b=-PI/2+(i-1)*1.23+.24*S(j*5)
                q=r.uniform(.108,.137)*s
                xx,yy=X+q*1.31*C(b),Y+q*1.31*S(b)
                tube([(X,Y,Z),(xx,yy,Z-.026*s)],.019*s,'bark',5)
                blob((xx,yy,Z-.055*s),(q,q*.92,q*1.05),'coffee-skin' if (i+3*j)%9 else 'caramel',.034,2,3 if hero else 2)
                if hero:ring((xx,yy-q*.88,Z-.075*s),.149*q,.048*q,'beet',(0,-1,-.1),10,5)
    if not red:lamina(pos(.95),.37*s,1.2,.94,'springtip',.04,hero)
def bean_(x,y,z,r,a,m='roast'):
    # Pinch along a curved medial cleft, then lay the papery seam inside the cut.
    def cleft(v):
        X,Y,Z=v.T
        return np.c_[X,Y,Z-.30*np.exp(-((Y-.13*np.sin(4*X))/.139)**2)*np.clip(Z,0,1.)]
    blob((x,y,z),(r,.685*r,.487*r),m,.052,2.7,3,(0,0,a),fn=cleft)
    tube([(x+r*(t*C(a)-.09*S(t*4)*S(a)),y+r*(t*S(a)+.09*S(t*4)*C(a)),z+.381*r*math.sqrt(1-t*t)) for t in np.linspace(-.87,.90,13)],[.025*r,.056*r,.021*r],'hole' if m=='roast' else 'bark',5,False)
def beanpile(p,R,m='roast',N=49):
    x,y,z=p
    r=random.Random(321)
    disc(x,y,z,R,m,40,12,.02)
    for i in range(N):
        a=i*2.4
        q=math.sqrt((i+.28)/N)*R*.925
        bean_(x+q*C(a),y+q*S(a),z+.068*R+.33*R*(1-(q/R)**2),R*r.uniform(.14,.21),r.random()*T,m)
@item
def tea_leaf():
    sprig(0,-.13,.03,1.38,False,True)
@item
def coffee_cherry():
    sprig(0,0,.02,1.43,True,True)
@item
def green_coffee():
    vessel(-.11,0,0,[(.51,0),(.78,.16),(.84,.51)],.055,'pale',44)
    for z,R in [(.21,.793),(.41,.825)]:ring((-.11,0,z),R,.017,'oak')
    tube([(.48,.34,.35),(.73,.49,.46),(1.32,.89,.69)],[.13,.103,.146],'pale')
    beanpile((-.11,0,.49),.748,'parchment')
    for i in range(3):bean_(.33+i*.31,-.84+.15*i,.096,.193,i+.6,'parchment')
@item
def roasted_coffee():
    sack((0,.06,0),.965,'jute','bean',1.17)
    beanpile((0,.06,1.082),.659)
    for i in range(6):bean_(-.52+.268*i,-.91+.079*S(5*i),.092,.185,i*.8)
@item
def rolled_tea():
    vessel(0,0,0,[(.81,0),(.918,.34),(.965,.42)],.045,'pale')
    for i in range(8):ring((0,0,.05+i*.05),.83+i*.017,.020,'oak' if i%2 else 'straw',n=50,k=6)
    r=random.Random(61)
    disc(0,0,.4,.86,'wilt')
    for j in range(186):
        a=j*2.4
        q=.79*math.sqrt(j/186)
        x,y,z=C(a)*q,S(a)*q,.425+.36*(1-q*q/.64)+.05*r.random()
        b=r.random()*T
        tube([(x+t*.151*C(b),y+t*.151*S(b)+.036*C(4*t+b),z+.047*S(3*t+a)) for t in [-1,-.51,0,.7,1]],[.008,.044,.022,.036,.005],'wilt' if j%7 else 'leafd',5)
    lamina((.84,-.35,.04),.86,-2.39,.04,'leafd')

def handle(p,r,h,m='china',w=.064):
    x,y,z=p
    tube([(x+r*f,y,z+h*t) for f,t in [(.91,.81),(1.31,.91),(1.57,.78),(1.52,.53),(1.29,.32),(.87,.19)]],[w*1.31,w,w,w,.86*w,1.22*w],m,14)
def cup(m,liq,R=.71,H=1.02,foot=.69,dish=None,ear=True):
    z=.081 if dish else 0
    if dish:plateware((0,0,0),1.035,dish)
    vessel(0,0,z,[(R*foot,0),(R*foot,.065),(R*.83,.23*H),(R*.985,.68*H),(R,H-.05),(R*1.01,H)],.058,m)
    ring((0,0,z+H-.006),R-.013,.023,'brass' if m!='celadon' else 'china')
    ring((0,0,z+.058),R*foot,.018,'gold')
    if ear:handle((0,0,z),R,H,m)
    top=z+H-.102
    disc(0,0,top,R-.061,liq,64,13,.006)
    ring((0,0,top),R-.074,.017,liq,n=56,k=6)
    return top
def crown(z,R,drizzle=False):
    # Raised ridges of piped cream wind inwards. Finer caramel thread lies on the ridges.
    P=[];rs=[]
    for t in np.linspace(0,1,145):
        a=6.5*PI*t
        q=R*(.728-.645*t)
        P.append((C(a)*q,S(a)*q,z+R*(.052+.713*t+.27*t**14)))
        rs.append(R*(.257-.151*t-.103*t**13))
    tube(P,rs,'creamf',14,False)
    for i in range(6):
        a=i*T/6
        points=[(x+r*.91*C(a)*C(t*T*3.25),y+r*.91*C(a)*S(t*T*3.25),h+r*.92*S(a)) for (x,y,h),r,t in zip(P,rs,np.linspace(0,1,len(P)))]
        tube(points,[.217*r for r in rs],'creamf',7,False)
    if drizzle:
        for i in range(3):
            tube([(R*u,R*(i-1)*.344+.06*S(u*3+i),z+R*(.89-.59*math.hypot(u,(i-1)*.344))) for u in np.linspace(-.77,.77,26)],.033,'caramel',8,False)
def petals(x,y,z,s):
    for i in range(6):
        a=T*i/6
        blob((x+s*.43*C(a),y+s*.43*S(a),z+.08*s),(.54*s,.24*s,.078*s),'petal',.086,2.1,3,(0,-.19,a))
    ring((x,y,z+.141*s),.155*s,.105*s,'butter',n=26,k=9)
    blobs([(x+.086*s*C(i),y+.082*s*S(i),z+.239*s,.059*s,.062*s,.072*s) for i in range(7)],'gold',2)
def pot(p,s,m):
    x,y,z=p
    with Grp(*p) as g:
        lathe([(0,0),(.38,0),(.45,.04),(.43,.09),(.62,.21),(.714,.52),(.67,.76),(.498,.96),(.39,1.014),(0,1.014)],m,p,56,wob=.008)
        for h,r in [(.062,.445),(.305,.656),(.328,.667),(.918,.538),(1.04,.441)]:ring((x,y,z+h),r,.014,'gold')
        handle(p,.70,1.1,m,.084)
        tube([(x-.518,y,z+.37),(x-.808,y,z+.51),(x-.96,y,z+.90),(x-1.16,y,z+.96)],[.18,.143,.073,.096],m,16)
        ring((x-1.16,y,z+.96),.087,.019,'gold',(-1,0,.54))
        cyl(x-1.16,y,z+.96,.073,.009,'hole',22,axis=(-1,0,.54))
        lathe([(0,1.01),(.44,1.01),(.464,1.061),(.341,1.157),(.143,1.19),(0,1.19)],m,p,44)
        lathe([(0,1.14),(.053,1.16),(.068,1.24),(.126,1.29),(.092,1.34),(0,1.35)],'brass',p,24)
        for i in range(18):
            a=i*T/18
            tube([(x+C(a+.048*S(t*4))*q,y+S(a+.048*S(t*4))*q,z+t) for t,q in [(.35,.675),(.52,.714),(.75,.67),(.875,.57)]],[.011,.027,.022,.004],'eblue' if m=='china' else 'gold',7)
    g.set(sc=s)
@item
def green_tea():
    z=cup('celadon','leafliquid',.846,.81,.52,None,False)
    lamina((-.31,-.19,z+.008),.57,.33,.035,'jade',.022)
    lamina((-.84,-.27,.04),1.08,-.49,.07,'springtip')
    lamina((-.82,-.27,.06),.72,-1.11,.057,'jade')
@item
def black_tea():
    glassy((0,0,.12),1,[(0,0),(.49,0),(.59,1.38),(.555,1.38),(.457,.06),(0,.06)],[(0,.08),(.454,.08),(.539,1.19),(0,1.19)],'oolong')
    lathe([(0,0),(.68,0),(.693,.055),(.562,.16),(.546,.33)],'brass')
    handle((0,0,.14),.554,.933,'brass')
    for i in range(18):
        a=T*i/18
        tube([(.533*C(a),.533*S(a),.29),(.563*C(a+.14),.563*S(a+.14),.58),(.574*C(a),.574*S(a),.902)],.035,'copperp',7)
    for z,r in [(.28,.548),(.845,.576),(.93,.58)]:ring((0,0,z),r,.032,'gold')
    ring((0,0,1.497),.572,.015,'brass')
    bake.foam((0,0,1.31),.54,.016,11,.16,n=86)
@item
def apple_tea():
    z=cup('ered','applebrew',.711,.85,.73,'ecream')
    for j in range(2):
        with Grp(0,0,0) as g:
            for R,h,m in [(.457,.082,'apple'),(.421,.091,'sliceraw')]:
                lathe([(0,0),(R,0),(R,h),(0,h)],m,n=45,arc=(0,PI))
            for a in [.89,2.03]:blob((.192*C(a),.192*S(a),.102),(.063,.028,.016),'bean',.028,2,3,(0,0,a))
        g.set((-.27,-.76,.16+.115*j),(.53,.18,j*.41-.13))
    lamina((-.5,-.84,.19),.66,2.13,.31,'leaf')
@item
def milk_tea():
    lathe([(0,0),(.41,0),(.46,.082),(.63,.24),(.69,.55),(.59,.97),(.472,1.144),(.544,1.34),(.498,1.34),(.426,1.138)],'eblue',n=56)
    handle((0,0,.29),.617,1.025,'eblue',.087)
    for z,r in [(.08,.463),(.31,.642),(.344,.656),(1.14,.479),(1.34,.53)]:ring((0,0,z),r,.019,'china')
    disc(0,0,1.265,.487,'cafe-au-lait')
    bake.foam((0,0,1.27),.474,.041,8,.59,n=172,dairy=True)
    for i in range(14):
        a=i*T/14
        tube([(.66*C(a),.66*S(a),.38),(.696*C(a+.13),.696*S(a+.13),.56),(.62*C(a),.62*S(a),.86)],[.008,.043,.004],'china',6)
@item
def cherry_tea():
    glassy((0,0,.06),1,[(0,0),(.412,0),(.68,.32),(.773,.88),(.739,.88),(.625,.307),(.406,.05),(0,.05)],[(0,.06),(.394,.06),(.624,.329),(.70,.768),(0,.768)],'ruby')
    ring((0,0,.94),.759,.023,'gold')
    handle((0,0,.12),.719,.807,'gold',.048)
    cher((-.448,-.69,0),.284,True)
    cher((-.037,-.824,0),.258,True)
    lamina((-.22,-.66,.46),.70,2.89,.21,'jade')
@item
def blossom_tea():
    pot((0,.04,0),1.,'china')
    petals(.383,-.7,.24,.37);petals(.723,-.483,.17,.265)
    lamina((.44,-.62,.08),.92,-2.77,.10,'jade')
@item
def espresso():
    z=cup('cafe','shot',.636,.813,.682,'china')
    for a in np.linspace(0,T,26,endpoint=False):
        q=.483+.029*S(4*a)
        blob((C(a)*q,S(a)*q,z+.003),(.074,.13,.019),'crema',.12,2,2,(0,0,a))
    tube([(q*C(q*11),q*S(q*11),z+.021) for q in np.linspace(.495,.08,37)],[.05,.028,.004],'crema',7,False)
    for i in range(3):bean_(-.53+i*.27,-.742-.081*S(i*2),.21,.165,i+.3)
@item
def milk_coffee():
    lathe([(0,0),(.452,0),(.585,1.58),(.535,1.58),(.413,.13),(0,.13)],'clear')
    for h,t,r,k,m in [(.135,.725,.411,.463,'milk'),(.725,1.04,.463,.487,'cafe-au-lait'),(1.04,1.38,.487,.516,'shot'),(1.38,1.51,.516,.528,'creamf')]:
        lathe([(0,h),(r,h),(k,t),(0,t)],m,n=58)
    ring((0,0,1.584),.571,.021,'clear')
    bake.foam((0,0,1.508),.528,.147,4,n=375,dairy=True)
    bake.scatter((0,0,1.638),.248,.244,'roast',84,.022)
@item
def mocha():
    z=cup('jugd','chocm',.767,.94,.63)
    crown(z,.685)
    for j in range(8):
        a=T*j/8
        tube([(.40*C(a)+.11*C(b),.40*S(a)+.064*S(b),z+.431+.105*S(b)) for b in np.linspace(.23,5.64,13)],.031,'choc',7,False)
    choco((-.49,-.78,0),.32,0)
@item
def caramel_coffee():
    z=cup('copper','cafe-au-lait',.66,1.19,.916)
    bake.foam((0,0,z),.60,.166,31,n=450,dairy=True)
    for i in range(-2,3):
        v=i*.157
        tube([(u,v+.05*S(6*u+i),z+.158-.31*(v*v+u*u)) for u in np.linspace(-.388,.388,24)],.033,'caramel',8,False)
    for i in range(3):boxes([(-.53+i*.27,-.716,.014,.26,.23,.192,i*.135)],'caramel',.044)
@item
def vanilla_coffee():
    z=cup('china','cafe-au-lait',.686,.985,.62,'eblue')
    crown(z,.618)
    for i in range(2):tube([(-.768,-.62,.195),(.28,-.873+i*.119,.215),(.714,-.576+i*.093,.224),(.829,-.584+i*.094,.289)],[.028,.052,.035,.011],'vanilla')
    petals(-.566,-.663,.264,.31)
@item
def spirit_coffee():
    lathe([(0,0),(.50,0),(.54,.055),(.152,.152),(.083,.41),(.179,.47),(.468,.609),(.546,1.502),(.504,1.502),(.422,.632),(0,.56)],'clear',n=48)
    lathe([(0,.592),(.422,.635),(.479,1.264),(0,1.264)],'shot')
    lathe([(0,1.26),(.479,1.26),(.502,1.473),(0,1.473)],'creamf')
    bake.foam((0,0,1.477),.501,.065,2,n=271,dairy=True)
    ring((0,0,1.506),.527,.023,'gold')
    handle((0,0,.58),.539,.891,'brass',.046)
    lathe([(.51,.003),(.522,.027),(.435,.069),(.145,.137),(.08,.41),(.184,.47)],'brass',n=48)
    ring((0,0,.267),.129,.03,'gold')
    ring((0,0,.053),.508,.018,'gold')
    tube([(-.20,.056,1.48),(-.425,.29,1.972)],.029,'brass')
    for i in range(3):bean_(-.061+i*.081,-.092+i*.091,1.553,.079,i*1.536)
