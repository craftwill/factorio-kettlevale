
"""The machines of the cellar: kettle, tub, press, barrel cellar, still, vineyard and riddling rack. Loaded by machines.py."""
from machines import *
from machines import machine as machine_
from drinks import bottle,bunch,vleaf,jug,glassy
# Soft reflections on cellar glass keep the chalk marks readable as a row turns.
SPEC['rackglass']=lambda g:gloss(g,(.006,.028,.012),.20,(.020,.075,.030),.24,0,3.)
SPEC['tintw']=lambda g:liquid(g,(.62,.62,.62),(.90,.90,.90),.08,.45,.10)
SPEC['tintf']=lambda g:soft(g,(.86,.86,.86),.6,.35,(.42,.42,.42),18,.5,.1,.25,.85)
SPEC['stave']=lambda g:wood(g,(.40,.215,.090),.62,.45)
SPEC['stavel']=lambda g:wood(g,(.52,.31,.145),.62,.45)
SPEC['turf']=lambda g:soil(g,(.115,.150,.034))
SPEC['grassd']=lambda g:leaf(g,(.085,.165,.028),(.19,.27,.060))
SPEC['staved']=lambda g:wood(g,(.24,.120,.052),.70,.55)
SPEC['wetwood']=lambda g:wood(g,(.105,.052,.026),.34,.35)
SPEC['waterd']=lambda g:liquid(g,(.012,.060,.066),(.060,.190,.195),.05,0,.12)
def tubof(x,y,z,R,H,n=22,m='stave',hoop='copperp',taper=.93,th=.08,hoops=(.16,.50,.86)):
    """an open tub of single staves, none the same width, height or shade; wider at the top, wet below the hoops"""
    r=random.Random(n*7+int(R*100)); W=[r.uniform(.78,1.22) for _ in range(n)]; A=np.r_[0,np.cumsum(W)]/sum(W)*TAU
    for i in range(n):
        a0,a1=A[i]+.012,A[i+1]-.012; V=[]; dr=r.uniform(-.014,.014); dh=r.uniform(-.022,.022)
        for zz,q in((0,R*taper+dr),(H*.5,R*(taper+1)/2+dr+.012),(H+dh,R+dr)):
            for a in(a0,(a0+a1)/2,a1): V+=[(x+C(a)*q,y+S(a)*q,z+zz),(x+C(a)*(q-th),y+S(a)*(q-th),z+zz)]
        FF=[(0,1,3,2),(2,3,5,4),(12,14,15,13),(14,16,17,15)]
        for k_ in(0,6): FF+=[(k_+0,k_+2,k_+8,k_+6),(k_+2,k_+4,k_+10,k_+8),(k_+1,k_+7,k_+9,k_+3),(k_+3,k_+9,k_+11,k_+5),(k_+0,k_+6,k_+7,k_+1),(k_+4,k_+5,k_+11,k_+10)]
        mesh(V,FF,r.choice((m,m,m,'stavel','staved')),.012,30,rest=[(v[0]+i*3.,v[1],v[2]) for v in V])
    disc(x,y,z+.06,R*taper-.03,m,36,3)
    for f in hoops: ring((x,y,z+H*f),R*(taper+(1-taper)*f)+.006,.028,hoop,n=64,k=6,sq=1.7)
def barrel(x,y,z,R,L,seed=1,tap=False,bung=True):
    """a full barrel lying on its side, its head towards the watcher. z is the middle"""
    n=18; r=random.Random(seed); o=r.random(); pr=[(f,R*(.80+.20*(1-(2*f-1)**2))) for f in np.linspace(0,1,7)]
    for i in range(n):
        a0,a1=(i+o+.015)*TAU/n,(i+o+.985)*TAU/n; V=[]
        for f,q in pr:
            for a in(a0,a1): V+=[(x+C(a)*q,y+f*L,z+S(a)*q),(x+C(a)*(q-.045),y+f*L,z+S(a)*(q-.045))]
        k=len(pr); F=[]
        for j in range(k-1): b=4*j; F+=[(b,b+2,b+6,b+4),(b+1,b+5,b+7,b+3),(b,b+4,b+5,b+1),(b+2,b+3,b+7,b+6)]
        mesh(V,F+[(0,1,3,2),(4*k-4,4*k-2,4*k-1,4*k-3)],'stave' if r.random()<.7 else 'stavel',.005,30,rest=[(v[1],v[0]+i*2.,v[2]) for v in V])
    w=2*R*.76/6
    for i in range(6):                                                                       # the head: six boards, cut round
        u0,u1=-R*.76+w*i+.004,-R*.76+w*(i+1)-.004; q=R*.765; V=[]
        for u in(u0,(u0+u1)/2,u1): h=math.sqrt(max(0,q*q-u*u)); V+=[(x+u,y+.045,z-h),(x+u,y+.045,z+h)]
        mesh(V,[(0,2,3,1),(2,4,5,3)],'stavel',0,180,rest=[(v[2],v[0]+i*2.,0) for v in V])
    for f in(.02,.17,.31,.69,.83,.98): q=R*(.80+.20*(1-(2*f-1)**2))+.006; ring((x,y+f*L,z),q,.018,'iron',(0,1,0),44,6,1.8)
    if tap:
        # The brass collar, hanging drop and bowl all use this outlet.
        ty,top=y-.31,z-.02
        lip=top-.10
        cyl(x,y+.055,top,.075,.065,'brass',20,axis=(0,-1,0),bev=.007)
        tube([(x,y+.02,top),(x,ty+.09,top),(x,ty+.023,top-.014),
              (x,ty,lip+.034)], [.038,.035,.033,.029],'brass',16)
        lathe([(.019,0),(.04,0),(.04,.03),(.029,.048),(.019,.048),(.019,0)],
              'brass',(x,ty,lip),20,bev=.003)
        boxes([(x,y-.09,top+.02,.026,.032,.10),(x,y-.09,top+.12,.145,.036,.03)],'brass',.006)
        return x,ty,lip

def cellar_bowl(x,y,lip):
    """Grow from the nozzle, then fall through the cider and raise a small wave."""
    level=.18
    lathe([(0,0),(.15,0),(.19,.20),(.17,.20),(.14,.03),(0,.03)],'copperp',(x,y,.06),32)
    surface=disc(x,y,level,.159,'cidr',32,16)
    coords=np.array([v.co[:] for v in surface.data.vertices],dtype='f')
    r=np.hypot(coords[:,0]-x,coords[:,1]-y)
    length=.078
    with Grp(x,y,lip) as bead:
        lathe([(0,-length),(.018,-.072),(.030,-.055),(.029,-.04),
               (.019,-.023),(.011,-.009),(.009,0),(0,.007)],'cidr',(x,y,lip),24,ang=75)
    def animate(t):
        # Two equal pours per six-second turn. At the seam the tap is dry
        # and the surface has been at rest for over a second.
        time=(t*6)%3
        release=14/15
        fall=4/15
        size=smooth((time-.12)/(release-.12))
        flight=max(0.,(time-release)/fall)
        travel=lip-level-length
        # Resistance slows the bead once it touches the cider.
        distance=travel*min(flight,1.)**2 + .13*max(0.,flight-1.)
        # Keep the full drop under the surface before resetting its size.
        if distance>lip-level+.012:
            size=0.
        bead.set((0,0,-min(distance,lip-level+.018)),sc=max(.0001,size))
        age=time-release-fall
        wave=coords.copy()
        if 0<age<.60:
            front=.28*age
            envelope=smooth(age/.075)*(1-smooth(age/.60))*(1-(r/.159)**4)
            wave[:,2]+=.024*envelope*(np.exp(-((r-front)/.024)**2)-
                                       .65*np.exp(-((r-front+.037)/.032)**2))
        surface.data.vertices.foreach_set('co',wave.ravel())
        surface.data.update()
    return animate
def door(e,AR,AZ,YF):
    """half of the arch's door: the hinge side is low, the other edge high, as it was cut from the round"""
    for k in range(5):
        d0,d1=.165*k+.004,.165*(k+1)-.004; top=lambda d:AZ-.04+math.sqrt(max(0,AR*AR-(AR-d)**2))*.98; x=AR+.24; q=[(x+d0,.07),(x+d1,.07)]+[(x+d,top(d)) for d in np.linspace(d1,d0,5)]; q=[(e*a,b) for a,b in q]; plate([q if e>0 else q[::-1]],.06,'green',Matrix.Translation((0,YF-.24,0))@Matrix.Rotation(PI/2,4,'X'),.006)
def hatch(p,ax):
    """a round brass lid that lies on the curve of the pot, with a strap, a handle and six bolts"""
    M=frame(p,ax); at_=lambda x,y,z:tuple(M@Vector((x,y,z))); lathe([(0,-.06),(.235,-.06),(.235,.025),(.205,.035),(.200,.055),(.12,.085),(0,.095)],'brass',p,36,ax); bolts([at_(C(a)*.216,S(a)*.216,.028) for a in np.arange(8)*TAU/8+.2],'copperp',.017,ax); tube([at_(-.10,0,.07),at_(-.085,0,.15),at_(0,0,.17),at_(.085,0,.15),at_(.10,0,.07)],[.020,.018,.020,.018,.020],'iron',8)
def jugs(L):
    for x,y,s,a in L: jug((x,y,.055),s,a)
# ================================================================= the brewing kettle: a copper under half a dome
@machine_(4,5,.62)
def brew_kettle():
    flags(2.85,2.75,n=6); cy=.12; brickring(1.06,.06,.56,3,'brick',.20,0,cy,.27,lambda a,f:abs((a-1.5*PI+PI)%TAU-PI)<.26 and f<.8); lathe([(0,.10),(.92,.10),(.92,.30),(0,.30)],'fire',(0,cy,0),48); boxes([(0,cy-1.12,.08,.54,.10,.38)],'iron',.012); boxes([((i-2)*.095,cy-1.18,.12,.045,.03,.28) for i in range(5)],'ember',.004); lathe([(1.0,.60),(1.20,.60),(1.20,.68),(1.0,.68)],'granite',(0,cy,0),56)
    vessel(0,cy,.66,[(.90,0),(1.08,.12),(1.14,.42),(1.13,.60)],.045,'copper',72); ring((0,cy,1.26),1.125,.040,'copperp',n=72,k=8); bolts(around(26,1.146,0,cy,1.14),'copperp',.024); disc(0,cy,1.10,1.06,'wortl',64,10,.03); r=random.Random(4); blobs([(C(a)*q,cy+S(a)*q,1.115,k,k,k*.5) for a,q,k in((r.random()*TAU,r.uniform(.90,1.03),r.uniform(.012,.035)) for _ in range(170))],'foam',2)
    # the back half of the dome, open to the front, with its chimney
    dm=[(1.14,1.28),(1.06,1.56),(.84,1.82),(.52,2.00),(.26,2.08),(.24,2.10)]; V=[]; n=34
    for rr,z in dm:
        for i in range(n+1): a=PI*i/n; V.append((C(a)*rr,cy+S(a)*rr,z))
    o=mesh(V,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(len(dm)-1) for i in range(n)],'copper',0,60); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=.04
    tube([(1.14,cy,1.28),(1.06,cy,1.56),(.84,cy,1.82),(.52,cy,2.00),(.26,cy,2.08)],.030,'copperp',8); tube([(-1.14,cy,1.28),(-1.06,cy,1.56),(-.84,cy,1.82),(-.52,cy,2.00),(-.26,cy,2.08)],.030,'copperp',8); bolts([(C(a)*1.115,cy+S(a)*1.115,1.42) for a in np.linspace(.12,PI-.12,17)],'copperp',.022)
    lathe([(0,0),(.27,0),(.27,.05),(.20,.09),(.17,.34),(.21,.36),(.21,.40),(.13,.40),(.13,.2),(0,.2)],'copperp',(0,cy+.16,2.06),32); lathe([(0,0),(.27,.0),(.03,.13),(0,.14)],'copperp',(0,cy+.16,2.56),24); [boxes([(C(a)*.16,cy+.16+S(a)*.16,2.42,.02,.02,.16)],'copperp',.003) for a in(.6,2.2,3.7,5.3)]
    G_=Grp(0,cy,1.1); G_.__enter__(); cyl(0,cy,1.04,.045,1.0,'steel',14); [boxes([(e*.52,cy,1.07,.98,.05,.13,0,.35*e)],'pale',.012) for e in(-1,1)]; [boxes([(e*.98,cy,1.04,.07,.20,.22)],'pale',.012) for e in(-1,1)]; lathe([(0,0),(.10,0),(.10,.10),(0,.12)],'brass',(0,cy,1.12),18); G_.__exit__(); boxes([(0,cy,2.02,.62,.16,.10)],'iron',.015)
    BB=[]
    for i in range(12): a=r.random()*TAU; q=r.uniform(.25,.90); x,y=C(a)*q,cy+S(a)*q; g=Grp(x,y,1.11); g.__enter__(); blob((x,y,1.11),(.10,.10,.07),'wortl',.02,1,3); g.__exit__(); BB.append((g,r.random(),r.uniform(.6,1.2)))
    gauge((-.62,cy-.98,.90),.13,(-.45,-1,.55)); tube([(.70,cy-.86,.80),(.80,cy-1.10,.80),(.82,cy-1.16,.66)],[.05,.045,.05],'brass',12); boxes([(.77,cy-1.02,.84,.03,.03,.10),(.77,cy-1.02,.93,.16,.03,.03)],'brass',.006)
    # Raised seams and rivets follow the actual curve of the copper hood.
    for a in (.52,1.25,1.97,2.62):
        tube([(C(a)*q,cy+S(a)*q,z) for q,z in dm],.017,'copperp',8,False)
        bolts([(C(a)*q,cy+S(a)*q,z) for q,z in dm[1:-1]],'brass',.022,(C(a),S(a),.6))
    with rigid(-1.05):
        sack((-1.10,-1.16,.05),.30,'jute','kern'); g=Grp(1.12,-1.14,.05); g.__enter__(); lathe([(0,0),(.20,0),(.25,.30),(.225,.30),(.19,.04),(0,.04)],'pale',(1.12,-1.14,.05),20); [ring((1.12,-1.14,.05+z),q,.014,'copperp',n=26,k=6) for z,q in((.07,.215),(.24,.243))]; bake.pile((1.12,-1.14,.328),.22,.21,.078,'husk',135,.041); g.__exit__()
        grain=random.Random(15)
        for x,y,z,m in ((-1.10,-1.16,.425,'kern'),(1.12,-1.14,.385,'husk')):
            blobs([(x+q*C(a),y+q*S(a),z-2*q*q,.030,.016,.014,0,0,a*7) for a,q in ((grain.random()*TAU,grain.random()**.5*.17) for _ in range(90))],m,2)
    logs((((1.10,.82,.13),(1.18,1.40,.13),.45),((1.28,.80,.12),(1.34,1.36,.12),.42),((1.19,.84,.27),(1.26,1.35,.27),.42)),.2)
    def at(t):
        G_.set(r=(0,0,t*TAU/2))
        for g,o,s in BB: u=(t*2+o)%1; k=smooth(u/.8) if u<.86 else .02; g.set(sc=max(.02,s*k))
    return at
SPEC['young-brew']=lambda g:liquid(g,(.12,.12,.12),(.48,.48,.48),.083,.24,.18)
# ================================================================= the fermenting tub: a cap of foam that breathes
@machine_(4,4.4,.40)
def fermenting_tub():
    flags(2.80,2.72,n=5,seed=8); boxes([(e*.70,.08,.05,.18,2.2,.14) for e in(-1,1)],'oak',.02); cy=.10; tubof(0,cy,.18,1.24,.98,26); r=random.Random(12); K.tinting=True; disc(0,cy,1.00,1.15,'young-brew',96,24,.011,2.6); K.tinting=False
    FO=[]; K.tinting=True
    bake.foam((0,cy,1.008),1.128,.038,40,.37,tint=True,n=480)
    for i in range(15):
        a=i*2.4
        q=.98*math.sqrt((i+.3)/15)
        x,y=C(a)*q*.91,cy+S(a)*q*.91
        k=r.uniform(.188,.367)*(1.09-.42*q)
        with Grp(x,y,1.) as g:
            bake.foam((x,y,1.),k,.058+r.uniform(-.013,.012),i+81,tint=True,n=108)
        FO.append((g,r.random()))
    K.tinting=False; BU=[]
    for i in range(9): a=r.random()*TAU; q=r.uniform(.1,.95); x,y=C(a)*q,cy+S(a)*q; g=Grp(x,y,1.026); g.__enter__(); blob((x,y,1.054),(.075,.075,.065),'clear',0,1,3); g.__exit__(); BU.append((g,r.random(),r.uniform(.7,1.3)))
    # a board across the rim with the starter jar, a paddle in the foam
    boxes([(.42,cy+.02,1.15,.32,2.60,.07,.02)],'stavel',.012); boxes([(.42,cy+.02+e*1.14,1.12,.36,.08,.07) for e in(-1,1)],'oak',.01); jar((.42,-.10,1.22),.21,'starter',False,.75); lathe([(0,0),(.12,0),(.16,.10),(.145,.10),(.11,.02),(0,.02)],'ecream',(.42,.48,1.22),22); bake.scooped((.42,.48,1.302),rnd().uniform(.176,.179))
    bolts([(.42+e*.10,cy+.02+f*1.14,1.22) for e in (-1,1) for f in (-1,1)],'iron',.019)
    # A paddle rests against a fork set into the far rim.
    tube([(-.30,cy-.10,.72),(-.95,cy+.80,1.20),(-1.30,cy+1.285,1.46)],[.045,.035,.045],'pale',10)
    for e in (-1,1):
        tube([(-.93,cy+.78,1.12),(-.95+.045*e,cy+.80+.032*e,1.20),(-.95+.052*e,cy+.80+.038*e,1.25)],.015,'iron',8)
    # Tap flange follows the staves. The slate hangs on two hooks from the top hoop.
    lathe([(0,0),(.095,0),(.095,.08),(.050,.10),(.050,.21),(0,.21)],'brass',(-.54,cy-1.00,.45),20,(-.48,-1,0))
    tube([(-.62,cy-1.17,.45),(-.69,cy-1.32,.45),(-.70,cy-1.35,.34)],[.035,.032,.036],'brass',10)
    boxes([(-.66,cy-1.24,.47,.028,.028,.12),(-.66,cy-1.24,.585,.16,.028,.03)],'brass',.005)
    a=.43
    def tag(x,y,z):
        return (.526+C(a)*x-S(a)*y,cy-1.148+S(a)*x+C(a)*y,z)
    boxes([(*tag(0,0,.46),.46,.04,.32,a)],'dark',.01)
    boxes([(*tag(0,-.025,.48),.40,.016,.28,a)],'iron',.004)
    boxes([(*tag(-.105+.055*i,-.036,.54),.014,.009,.15,a) for i in range(4)],'linen',.001)
    for x in (-.16,.16):
        tube([tag(x,-.04,.746),tag(x,-.04,.85),tag(x,.01,1.056),tag(x,.064,1.016)],.012,'iron',6)
        bolts([tag(x,-.04,.74)],'brass',.018,(S(a),-C(a),0))
    with rigid(-1.12):
        jugs(((1.16,-1.14,.30,.4),(.84,-1.24,.24,2.2)))
        for i in range(3): ring((-1.16,-1.12,.09+.045*i),.17,.022,'rope',n=26,k=6)
    def at(t):
        for g,o in FO: u=.5-.5*C((t+o)*TAU); g.set((0,0,.009*u),sc=(1+.06*u,1+.06*u,.86+.26*u))
        for g,o,s in BU: u=(t*2+o)%1; k=smooth(u/.85) if u<.92 else .02; g.set((0,0,.04*u),sc=max(.02,s*k))
    return at
# ================================================================= the fruit press: basket, screw and wheel
@machine_(4,5.2,.85)
def fruit_press():
    flags(2.8,2.72,n=5,seed=4); cy=.10; lathe([(0,.05),(1.02,.05),(1.10,.10),(1.10,.26),(0,.26)],'granite',(0,cy,0),56)
    lathe([(1.10,.25),(1.10,.34),(1.02,.38),(.92,.38),(.90,.25)],'granite',(0,cy,0),56,arc=(-PI/2+.10,1.5*PI-.10))
    cyl(0,cy,.26,.76,.15,'staved',48)
    K.tinting=True; disc(0,cy,.31,.91,'tintw',56,6,.02); K.tinting=False
    boxes([(0,cy-1.14,.16,.34,.40,.10)]+[(e*.135,cy-1.18,.23,.075,.32,.11) for e in (-1,1)],'granite',.016); K.tinting=True; boxes([(0,cy-1.10,.275,.20,.44,.035)],'tintw',.004); ST=Grp(0,cy-1.33,.27); ST.__enter__(); tube([(0,cy-1.30,.285),(0,cy-1.35,.25),(0,cy-1.36,.14)],[.06,.045,.04],'tintw',10); ST.__exit__(); K.tinting=False; g=Grp(0,cy-1.38,0); g.__enter__(); lathe([(0,0),(.20,0),(.24,.14),(.22,.14),(.18,.03),(0,.03)],'copperp',(0,cy-1.38,.05),28); K.tinting=True; disc(0,cy-1.38,.15,.20,'tintw',26,4,.01); K.tinting=False; g.__exit__()
    boxes([(C(a)*.74,cy+S(a)*.74,.40,.052,.145,.86,a) for a in np.arange(26)*TAU/26],'stave',.012); [ring((0,cy,z),.785,.026,'iron',n=60,k=6,sq=1.7) for z in(.52,.84,1.16)]; bolts([(C(a)*.80,cy+S(a)*.80,z) for a in(-2.0,-1.1) for z in(.52,.84,1.16)],'brass',.022,(0,-1,0))
    r=random.Random(3); K.tinting=True; FR=Grp(0,cy,.42); FR.__enter__(); lathe([(0,.0),(.685,.0),(.685,.62),(0,.62)],'tint',(0,cy,.42),36); blobs([(C(a)*q,cy+S(a)*q,1.04+r.uniform(-.02,.05),.115,.115,.105,0,0,r.random()*6) for a,q in((r.random()*TAU,.62*r.random()**.5) for _ in range(62))],'tint',3,.03); FR.__exit__()
    DR=[]
    for i in range(12): a=-PI/2+(-1.25+2.5*i/11)+.04; x,y=C(a)*.785,cy+S(a)*.785; tube([(x,y,.96-.1*r.random()),(x*1.005,y-.004,.7),(x,y,.40)],[.010,.020,.016],'tintw',6); g=Grp(x,y,.9); g.__enter__(); blob((x,y-.012,.90),(.030,.026,.045),'tintw',0,1,2); g.__exit__(); DR.append((g,r.random()))
    K.tinting=False
    boxes([(e*1.12,cy+.02,.05,.17,.20,2.05) for e in(-1,1)],'oak',.02); boxes([(e*1.12,cy+.02,.05,.24,.62,.14) for e in(-1,1)],'oak',.02); boxes([(e*1.12,cy+.02+q*.26,.17,.11,.10,.50,0,-q*.42) for e in(-1,1) for q in(-1,1)],'oak',.012); boxes([(0,cy+.02,1.98,2.56,.28,.24)],'oak',.025); boxes([(e*1.12,cy+.02,1.94,.21,.31,.05) for e in(-1,1)]+[(e*1.12,cy+.02,2.20,.21,.31,.05) for e in(-1,1)],'iron',.01); lathe([(0,0),(.17,0),(.17,.30),(0,.30)],'brass',(0,cy+.02,1.95),28); bolts([(e*q,cy-.125,2.10) for e in(-1,1) for q in(1.06,1.18)],'brass',.030,(0,-1,0))
    # The side pulley rides on a bearing through the upright. The twin-start
    # screw advances .15 tile per turn. The platen slides without rotating.
    cyl(1.09,cy+.02,1.62,.048,.355,'iron',16,axis=(1,0,0))
    cyl(1.19,cy+.02,1.62,.094,.080,'brass',20,axis=(1,0,0))
    W=Grp(0,cy,1.3); W.__enter__(); cyl(0,cy,1.26,.070,1.72,'iron',18); [tube([(.073*C(a+b),cy+.073*S(a+b),1.34+.15*a/TAU) for a in np.linspace(0,TAU*10,201)],.016,'steel',6,False) for b in (0,PI)]; ring((0,cy,2.86),.60,.040,'iron',n=60,k=8); [tube([(C(a)*.09,cy+S(a)*.09,2.88),(C(a)*.34,cy+S(a)*.34,2.84),(C(a)*.59,cy+S(a)*.59,2.86)],[.036,.026,.032],'iron',8) for a in np.arange(5)*TAU/5]; lathe([(0,0),(.13,0),(.13,.10),(.06,.16),(0,.17)],'brass',(0,cy,2.82),22); lathe([(0,0),(.035,.0),(.05,.07),(.045,.18),(0,.20)],'oak',(.59,cy,2.88),14); W.__exit__()
    PL=Grp(0,cy,1.2); PL.__enter__(); lathe([(0,0),(.665,0),(.665,.07),(0,.07)],'oak',(0,cy,1.12),44); boxes([(0,cy+y,1.188,2*math.sqrt(.66**2-y*y),.013,.006) for y in (-.45,-.15,.15,.45)],'staved',.002); bolts([(e*.45,cy,1.29) for e in (-1,1)]+[(0,cy+e*.45,1.29) for e in (-1,1)],'iron',.022); boxes([(0,cy,1.19,1.16,.16,.10),(0,cy,1.19,.16,1.10,.10)],'oak',.014); lathe([(0,0),(.15,0),(.13,.12),(0,.12)],'iron',(0,cy,1.26),24); PL.__exit__(); P_=pulley(1.36,cy+.02,1.62,.27)
    with rigid(-1.0):
        crateof(-1.10,-1.18,.05,.48,None,.32,'pale',.1); K.tinting=True; blobs([(-1.10+x,-1.18+y,.36+z,.092,.092,.085) for x,y,z in((-.12,.10,0),(.08,.12,.02),(.14,-.06,0),(-.05,-.08,.03),(-.15,-.12,0),(.02,.02,.10))],'tint',3,.03); K.tinting=False; [boxes([(1.08,-1.18,.05+.12*i,.42,.36,.10,.1+.2*i)],'pomc',.03) for i in range(2)]
    def at(t):
        d=smooth(t/.62)-smooth((t-.74)/.24); z=-.30*d; W.set((0,0,z),(0,0,-d*TAU*2)); PL.set((0,0,z)); FR.set(sc=(1,1,1-.455*d)); P_.set(r=(d*TAU*2,0,0)); fl=max(0,min(1,(smooth(t/.62)-smooth((t-.60)/.3))*1.6)); ST.set(sc=(.55+.45*fl,.7+.3*fl,1))
        for g,o in DR: drip(g,(t*2+o)%1,2.5,.66,.34,.3+.7*fl)
    return at
B['fruit-press']['c']=(.62,.10,.05); B['fruit-press']['t']=.30
B['fermenting-tub']['c']=(.80,.68,.46)
# ================================================================= the barrel cellar: a vault in a green mound
@machine_(6,6.8,.62)
def barrel_cellar():
    YF=-.78; W,H=2.28,2.02; r=random.Random(6); AR,AZ=1.28,.62; arch=lambda x:AZ+math.sqrt(max(0,AR*AR-x*x)) if abs(x)<AR else 0.
    # the mound: turf over a vault, with grass that leans every way
    def shoulder(y):
        v=(y-YF-.15)/3.12
        return 2.60*math.sqrt(max(.02,1-(v*.985)**2.3))
    def hill(x,y):
        u=x/2.62; v=(y-YF-.15)/3.15; q=u*u*(.80+.35*v)+max(0,v)**2*1.02; h=2.20*max(0,1-q)**.60*(1-.10*v)+.10*noise.noise(Vector((x*1.1,y*1.1,2)))+.05*noise.noise(Vector((x*3.2,y*3.2,5)))
        return h*smooth((shoulder(y)-abs(x))/.26)*smooth((YF+3.27-y)/.22)
    nx,ny=60,46; V=[]
    for j in range(ny):
        for i in range(nx): v=j/(ny-1); y=YF+.15+3.12*v; lim=shoulder(y); x=-lim+2*lim*i/(nx-1); V.append((x,y,max(-.02,hill(x,y))))
    mesh(V,[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)],'turf',0,180); pick=[]
    while len(pick)<7600:
        x,y=r.uniform(-2.6,2.6),r.uniform(YF+.22,YF+3.25); h=hill(x,y)
        if h>.04: pick.append((x,y,h-.04))
    sh=lambda p:hill(p[0]+.12,p[1])-hill(p[0]-.12,p[1])                                       # the side in the light carries fresh grass, the other side darker
    lit=[p for p in pick if sh(p)>-.02]; dk=[p for p in pick if sh(p)<=-.02]; blades(lit[::2],.16,.026,'grass',1.0,4,3); blades(lit[1::2],.13,.028,'leafy',1.2,9,3); blades(dk,.16,.028,'grassd',1.0,5,3); fl=[p for p in lit if p[2]>.7][:34]
    for i,(x,y,z) in enumerate(fl):
        with rigid(y):
            A=bot.Garden(i+12)
            A.stem((x,y,z),.153+.035*C(i),.062 if i%3 else .081,'porcelain' if i%4 else 'cornflower')
            A.draw()
    for x,y,k,m in((-1.95,.75,.34,'leafd'),(-1.55,1.35,.26,'leaf'),(1.98,.35,.30,'leaf'),(1.62,1.55,.36,'leafd'),(-2.18,.10,.22,'leaf')): h=max(0,hill(x,y)); crown((x,y,h+k*.45),(k,k*.92,k*.72),260,m,.095,int(x*30)+80,.8,.4)
    for i,(x,y,k) in enumerate(((-.95,.95,.13),(-.72,1.10,.09),(.35,1.75,.12),(1.25,.62,.10))):
        prd.stone((x,y,hill(x,y)+.02),(k,k*.85,k*.6),i+15)
    # Close the turf cut where it runs just past the fieldstone wings.
    edge=[(x,y,z) for x,y,z in V[:nx]]
    for e in (-1,1):
        rim=[p for p in edge if e*p[0] > W-.15]
        lip=[p for x,y,z in rim for p in ((x,y,z),(x,y-.025,.01))]
        mesh(lip,[(k,k+1,k+3,k+2) for k in range(0,len(lip)-2,2)],'turf',0,65)
        prd.stone((e*(W+.09),YF+.09,.11),(.18,.15,.15),73+e)
        prd.stone((e*(W+.025),YF+.10,.33),(.115,.13,.20),18+e)
    # the front of fieldstone, stepped at the top
    n=17; cs=2*W/n
    for j in range(9):
        z=.05+j*.245; off=(j%2)*.5
        for i in range(-1,n+1):
            x=-W+cs*(i+.5+off); h=H-.32*max(0,abs(x)-1.0)-.05*abs(x)
            if abs(x)>W or z>h: continue
            if abs(x)<AR+.12 and z+.12<arch(min(abs(x),AR-.001))+.10: continue
            boxes([(x,YF+r.uniform(-.03,.02),z,cs-.022+r.uniform(-.02,.01),.30,.228,0,0,r.uniform(-.03,.03))],'stone' if r.random()<.75 else 'moss',.035)
    # Recessed pointing behind the stone blocks leaves the arch open.
    mortar=[(x,YF+.03,.05,.08,.18,H-.32*max(0,abs(x)-1.0)-.05*abs(x)) for e in (-1,1) for x in np.linspace(e*(AR+.08),e*(W-.06),14)]
    for x in np.linspace(-AR,AR,41):
        z=AZ+math.sqrt(max(0,(AR+.045)**2-x*x))
        mortar.append((x,YF+.03,z,.075,.18,H+.04-z))
    boxes(mortar,'mortar',.005)
    for a in np.linspace(.0,PI,15): boxes([(C(a)*(AR+.13),YF-.06,AZ+S(a)*(AR+.13)-.1425,.245,.40,.285,0,0,-a)],'granite',.03)
    boxes([(e*(AR+.13),YF-.06,.05+.2*k,.25,.40,.185) for e in(-1,1) for k in range(3)],'granite',.03); boxes([(0,YF-.10,AZ+AR+.02,.26,.44,.30)],'marble',.03); [boxes([(sx*(abs(x)),YF-.02,H-.32*max(0,abs(x)-1.0)-.05*abs(x)+.09,.36,.42,.10,0,0,sx*(.32 if abs(x)>1. else .05))],'granite',.03) for sx in(-1,1) for x in(.18,.55,.92,1.28,1.64,2.0)]
    # inside: dark vault, two rows of barrels on oak cradles, lantern light
    boxes([(0,YF+1.30,.02,2*AR+.1,.06,1.45)],'soot',.0); [boxes([(e*(AR+.06),YF+.70,.02,.06,1.1,1.0)],'soot',.0) for e in(-1,1)]; flags(2.75,1.7,n=5,seed=3,h=.05); disc(0,YF+.75,.045,1.2,'soil',28,3)
    with rigid(YF+.06):
        boxes([(0,YF+y,.04,2.44,.12,.16) for y in(.22,.88)],'oak',.02)
        for i,x in enumerate((-.80,0,.80)):
            outlet=barrel(x,YF+.06,.55,.385,.98,i+1,i==1)
            if outlet: pour=cellar_bowl(*outlet)
        for i,x in enumerate((-.40,.40)): barrel(x,YF+.14,1.205,.385,.98,i+7)
        boxes([(x+e*.20,YF+.18,.17,.13,.13,.15,0,0,e*.5) for x in(-.80,0,.80) for e in(-1,1)],'oak',.01)
    with rigid(YF-.30):
        LA=Grp(0,YF-.30,1.86); LA.__enter__(); tube([(0,YF-.30,1.86),(0,YF-.30,1.66)],.010,'iron',5,False); lathe([(0,0),(.09,0),(.09,.03),(0,.03)],'iron',(0,YF-.30,1.36),16); lathe([(0,0),(.055,.01),(.07,.09),(.045,.17),(0,.18)],'lampg',(0,YF-.30,1.40),14); lathe([(0,.10),(.10,.0),(.10,-.02),(0,-.02)],'iron',(0,YF-.30,1.60),16); [tube([(C(a)*.082,YF-.30+S(a)*.082,1.38),(C(a)*.082,YF-.30+S(a)*.082,1.60)],.008,'iron',4,False) for a in(.8,2.4,3.9,5.5)]; LA.__exit__()
    boxes([(0,YF-.24,1.86,.05,.34,.05)],'iron',.01)
    # iron-bound doors, folded back against the wall
    for e in(-1,1):
        g=Grp(e*(AR+.24),YF-.22,0); g.__enter__(); door(e,AR,AZ,YF); boxes([(e*(AR+.64),YF-.305,z,.78,.025,.07) for z in(.24,.66)],'iron',.006); bolts([(e*(AR+.33+.155*k),YF-.32,z+.035) for k in range(5) for z in(.24,.66)],'iron',.020,(0,-1,0)); g.__exit__()
    # the yard in front
    n0=len(K.objs); flags(4.5,1.55,n=8,seed=9,h=.06)
    for o in K.objs[n0:]: o.location.y+=-1.52
    with rigid(-1.72):
        B2=Grp(-1.62,-1.72,0); B2.__enter__(); tubof(-1.62,-1.72,.06,.34,.70,14,taper=.98,hoops=(.12,.40,.62,.90)); disc(-1.62,-1.72,.70,.30,'stavel',26,3); glassy((-1.71,-1.78,.695),.30,[(0,0),(.32,0),(.35,.06),(.42,.80),(.385,.80),(.32,.10),(0,.09)],[(0,.11),(.36,.12),(.40,.62),(0,.62)],'cidr'); glassy((-1.49,-1.64,.695),.30,[(0,0),(.32,0),(.35,.06),(.42,.80),(.385,.80),(.32,.10),(0,.09)],[(0,.11),(.36,.12),(.40,.60),(0,.60)],'cidr'); B2.__exit__()
    with rigid(-1.72):
        jugs(((1.26,-1.78,.36,.5),(1.72,-1.55,.40,2.4),(1.72,-2.00,.30,.2)))
    with rigid(1.05):
        # A masonry shaft passes through the sloping turf to support the cowl.
        cyl(.95,1.05,1.12,.215,.78,'brick',24)
        for z in (1.65,1.86,2.07):
            ring((.95,1.05,z),.215,.012,'mortar',n=24,k=6)
        lathe([(0,0),(.22,0),(.22,.42),(.27,.44),(.27,.50),(.15,.50),(.15,.3),(0,.3)],'brick',(.95,1.05,1.86),20); lathe([(0,0),(.22,.0),(.03,.16),(0,.17)],'copperp',(.95,1.05,2.46),20); [boxes([(.95+C(a)*.15,1.05+S(a)*.15,2.34,.025,.025,.14)],'iron',.003) for a in(.6,2.2,3.7,5.3)]
    def at(t):
        LA.set(r=(.05*C(t*TAU),.13*S(t*TAU),0))
        pour(t)
    return at
# ================================================================= the copper still
@machine_(5,6,.85)
def pot_still():
    flags(3.8,3.7,n=6,seed=5); px,py=-.80,.35; door=lambda a:abs((a-1.5*PI+PI)%TAU-PI)
    lathe([(.70,.05),(.845,.05),(.845,.66),(.70,.66)],'mortar',(px,py,0),60,arc=(-PI/2+.30,1.5*PI-.30)); brickring(.90,.06,.60,5,'brick',.17,px,py,.215,lambda a,f:door(a)<.36 and f<.80); brickring(.90,.66,.055,1,'fbrick',.24,px,py,.30)
    [boxes([(px+C(b)*.36,py-.955,.24+S(b)*.30,.10,.20,.16,0,0,PI/2-b)],'fbrick',.014) for b in np.linspace(.12,PI-.12,8)]; boxes([(px,py-1.10,.03,.66,.24,.05)],'soot',.012); blobs([(px+(i-4)*.06+.02*S(i*3.),py-1.09+.05*C(i*5.),.095,.036,.030,.020) for i in range(9)],'soot',2); lathe([(0,.10),(.76,.10),(.76,.34),(0,.34)],'fire',(px,py,0),44); boxes([(px,py-.95,.08,.52,.10,.40)],'iron',.012); boxes([(px+(i-2)*.09,py-1.01,.12,.045,.03,.30) for i in range(5)],'ember',.004)
    lathe([(0,.0),(.74,0),(.90,.10),(.96,.36),(.90,.60),(.70,.80),(.46,.92),(.34,1.04),(.30,1.16),(.40,1.30),(.46,1.46),(.40,1.62),(.26,1.74),(.20,1.84),(0,1.84)],'copper',(px,py,.66),64); [ring((px,py,z),q,.026,'copperp',n=60,k=8) for z,q in((1.02,.968),(1.58,.475),(1.80,.315),(2.42,.265))]; bolts(around(22,.955,px,py,1.10),'copperp',.024); bolts(around(12,.49,px,py,1.62),'brass',.024)
    PR=[(.90,.10),(.96,.36),(.90,.60),(.70,.80),(.46,.92)]     # the pot is riveted from eight worked plates: lapped seams run down it
    PZ=np.linspace(.12,.905,15); PQ=np.interp(PZ,[p[1] for p in PR],[p[0] for p in PR])
    for k_ in range(8):
        a=k_*TAU/8+.21; V=[]
        for z_,q_ in zip(PZ,PQ):
            for da,up in((-.052,.0),(-.046,.024),(.046,.024),(.052,.0)): b_=a+da*.9/max(q_,.35); V.append((px+C(b_)*(q_+up),py+S(b_)*(q_+up),.66+z_+up*.7))
        mesh(V,[(j*4+i,j*4+i+1,j*4+i+5,j*4+i+4) for j in range(len(PZ)-1) for i in range(3)],'copperp',0,40); nz=[(PZ[i],PQ[i]) for i in range(1,14)]; bolts([(px+C(a)*(q_+.020),py+S(a)*(q_+.020),.66+z_+.016) for z_,q_ in nz],'copper',.019,(C(a)*.6,S(a)*.6,.62))
    for a,z_,q_ in((4.05,.66,.855),(5.62,.52,.94)):       # two repairs somebody made long ago
        M=frame((px+C(a)*q_,py+S(a)*q_,.66+z_),(C(a),S(a),.95 if z_>.6 else .45)); at_=lambda u,v,w:tuple(M@Vector((u,v,w))); plate([[(-.12,-.085),(.11,-.10),(.13,.08),(-.10,.10)]],.018,'copperp',M,.006); bolts([at_(u,v,.016) for u,v in((-.09,-.06),(.085,-.07),(.10,.055),(-.075,.07),(0,-.07),(.01,.075))],'brass',.012,tuple(M.to_3x3()@Vector((0,0,1))))
    hatch((px-.29,py-.70,1.435),(-.27,-.65,.71)); gauge((px+.44,py-.74,1.22),.14,(.45,-1,.55))
    tx,ty=1.05,.62; tube([(px,py,2.46),(px+.02,py+.02,2.80),(px+.30,py+.06,3.04),(px+.80,py+.12,3.02),(tx-.42,ty-.12,2.62),(tx-.06,ty-.02,1.98),(tx,ty,1.36)],[.215,.19,.165,.145,.125,.11,.10],'copperp',20); [ring(p,q,.024,'brass',ax,28,8) for p,q,ax in(((px+.30,py+.06,3.04),.172,(1,.1,.18)),((tx-.42,ty-.12,2.62),.135,(.55,.12,-.8)))]
    ring((px,py,2.40),.235,.040,'brass',n=40,k=8,sq=.7); ring((px,py,2.47),.225,.034,'copperp',n=40,k=8,sq=.7); bolts(around(10,.250,px,py,2.42),'iron',.018)
    tubof(tx,ty,.06,.80,1.36,20,hoops=(.12,.40,.68,.93),hoop='iron'); lathe([(.700,.0),(.728,.0),(.728,.20),(.700,.20)],'wetwood',(tx,ty,1.20),60); disc(tx,ty,1.27,.71,'waterd',44,10,.05)
    for h_ in(.12,.40,.68,.93): q_=.80*(.93+.07*h_)+.035; b_=-1.9+h_*.5; boxes([(tx+C(b_+e*.05)*q_,ty+S(b_+e*.05)*q_,.06+1.36*h_-.035,.05,.05,.085,b_) for e in(-1,1)],'iron',.008); tube([(tx+C(b_-.13)*q_,ty+S(b_-.13)*q_,.07+1.36*h_),(tx+C(b_+.13)*q_,ty+S(b_+.13)*q_,.07+1.36*h_)],.014,'steel',8)
    # cold water in below, warm water out above: a brass pipe with a tap wheel
    lathe([(0,0),(.115,0),(.115,.035),(.06,.05),(.06,.12),(0,.12)],'iron',(tx+.76,ty-.86,.06),20); bolts(around(5,.090,tx+.76,ty-.86,.095),'steel',.012); tube([(tx+.76,ty-.86,.10),(tx+.76,ty-.84,.30),(tx+.78,ty-.62,.46),(tx+.79,ty-.42,.62),(tx+.80,ty-.30,1.20),(tx+.80,ty-.26,1.50),(tx+.58,ty-.20,1.46),(tx+.50,ty-.18,1.32)],.042,'copperp',14,); [ring(p,.058,.018,'brass',ax,20,8) for p,ax in(((tx+.79,ty-.42,.62),(0,.1,1)),((tx+.80,ty-.32,1.05),(0,.05,1)))]; lathe([(0,-.09),(.075,-.09),(.085,0),(.075,.09),(0,.09)],'brass',(tx+.80,ty-.34,.78),18); tube([(tx+.80,ty-.39,.78),(tx+.80,ty-.55,.80)],.02,'steel',8,False); ring((tx+.80,ty-.56,.80),.095,.017,'ered',(0,1,-.1),28,8); boxes([(tx+.80,ty-.56,.795,.18,.014,.014),(tx+.80,ty-.56,.71,.014,.014,.18)],'ered',.004); [ring((tx,ty,1.285-.05*i),.50-.07*i,.040,'copperp',n=52,k=8) for i in range(3)]
    # the worm comes out below and runs into the glass safe
    tube([(tx-.42,ty-.68,.62),(tx-.46,ty-.98,.64),(tx-.46,ty-1.24,.72),(tx-.46,ty-1.40,1.06),(tx-.46,ty-1.52,1.10),(tx-.46,ty-1.60,1.02)],[.05,.045,.042,.042,.040,.036],'copperp',12); sx,sy=tx-.46,-1.02; boxes([(sx,sy,.05,1.06,.56,.12)],'oak',.02); boxes([(sx+a*.48,sy+b*.24,.17,.05,.05,.98) for a in(-1,1) for b in(-1,1)],'brass',.008); boxes([(sx,sy,.17,1.02,.54,.05),(sx,sy-.255,1.13,1.04,.06,.07),(sx,sy+.255,1.13,1.04,.06,.07),(sx-.49,sy,1.13,.06,.56,.07),(sx+.49,sy,1.13,.06,.56,.07),(sx,sy,1.13,.06,.50,.05)],'brass',.012); boxes([(sx,sy,1.15,.96,.48,.015)],'clear',.0); boxes([(sx,sy-.25,.22,.92,.012,.91)],'clear',.0); lathe([(0,0),(.07,0),(.02,.09),(0,.10)],'brass',(sx,sy,1.18),16); boxes([(sx+.36,sy-.275,.62,.10,.03,.12)],'brass',.008)
    lathe([(0,0),(.17,0),(.20,.05),(.22,.38),(.20,.38),(.18,.06),(0,.04)],'clear',(sx-.18,sy,.22),30); disc(sx-.18,sy,.46,.19,'spir',28,4,.01); lathe([(0,0),(.17,0),(.195,.22),(0,.22)],'spir',(sx-.18,sy,.24),28); SP=Grp(sx-.18,sy,1.0); SP.__enter__(); tube([(sx-.18,sy,1.00),(sx-.18,sy-.005,.75),(sx-.18,sy,.47)],[.024,.015,.020],'spir',8); SP.__exit__()
    if getattr(K,'idle',False): SP.hide(True)
    tube([(sx,sy+.04,1.02),(sx-.10,sy+.02,1.05),(sx-.18,sy,1.00)],.030,'brass',10); lathe([(0,0),(.10,0),(.10,.32),(.03,.40),(.03,.52),(0,.52)],'spir',(sx+.22,sy,.22),20)
    lathe([(.13,0),(.17,0),(.17,1.60),(.21,1.62),(.21,1.72),(.17,1.74),(.12,1.74)],'soot',(px+.30,1.62,.05),26); [ring((px+.30,1.62,z_),.178,.020,'iron',n=28,k=8) for z_ in(.55,1.15)]; tube([(px+.28,py+.75,.36),(px+.30,1.40,.40),(px+.30,1.60,.52)],.13,'soot',16)     # the flue behind it
    with rigid(-1.55):
        blobs([(px+1.02+.16*C(i*2.4),-1.62+.09*S(i*2.4)*1.4,.10+.05*(i%3),.055,.045,.040,i,i*2,0) for i in range(11)],'soot',1,.25)
    P_=pulley(px-.98,py+.55,1.40,.28); boxes([(px-.86,py+.55,.05,.14,.16,1.42)],'wiron',.02); tube([(px-1.05,py+.55,1.40),(px-.72,py+.55,1.40)],.035,'steel',8)
    cyl(px-.925,py+.55,1.40,.062,.15,'brass',20,axis=(1,0,0))
    # The swan neck feeds the submerged copper coil through a bent union.
    tube([(tx,ty,1.40),(tx+.02,ty,1.33),(tx+.12,ty-.08,1.31),(tx+.16,ty-.30,1.30),(tx+.29,ty-.405,1.285),(tx+.385,ty-.32,1.285)],[.080,.062,.045,.042,.042,.040],'copperp',12)
    ring((tx,ty,1.39),.095,.017,'brass',n=24,k=6)
    with rigid(-1.55):
        [bottle((x,-1.55+.1*(i%2),.05),.32,'ggreen') for i,x in enumerate((-1.60,-1.38,-1.14))]
    logs((((-1.75,-.85,.13),(-1.35,-1.10,.13),.45),((-1.62,-.70,.12),(-1.22,-.95,.12),.42),((-1.66,-.80,.28),(-1.30,-1.0,.28),.42)),.2)
    with rigid(-1.45):
        lathe([(0,0),(.18,0),(.23,.28),(.21,.28),(.17,.03),(0,.03)],'copperp',(-.36,-1.42,.05),24); disc(-.36,-1.42,.26,.20,'wortl',22,3)
    def at(t):
        P_.set(r=(t*TAU,0,0)); SP.set(sc=(.85+.15*S(t*TAU*2),.85+.15*S(t*TAU*2),1))
    return at
# ================================================================= the vineyard
@machine_(6,6.2,.40)
def vineyard():
    r=random.Random(5); yard(2.62,2.50,0,-.02); P=[(r.uniform(-2.05,2.05),r.uniform(-2.04,2.04),.012) for _ in range(900)]; ROW=(1.67,.60,-.47,-1.54); blades([p for p in P if min(abs(p[1]-y) for y in ROW)>.28 and abs(p[0])>.24],.15,.028,'grass',.9,3,3); boxes([(r.uniform(-.03,.03),-2.0+.40*i,.017,.42+r.uniform(-.05,.04),.38,.05,r.uniform(-.06,.06)) for i in range(11)],'stone',.03); VI=[]
    for j,y in enumerate(ROW):
        # Each trellis, its wires, fruit and drippers share one row anchor.
        with rigid(y):
            for e in(-1,1):
                x0,x1=e*.36,e*2.13; boxes([(x,y,0,.09,.09,1.30) for x in(x0,(x0+x1)/2,x1)],'oak',.012)
                for z in (.62,.94,1.24):
                    tube([(x0,y-.044,z),(x1,y-.044,z)],.012,'steel',6,False)
                    bolts([(x,y-.055,z) for x in (x0,(x0+x1)/2,x1)],'iron',.022,(0,-1,0))
                tube([(x0,y-.05,.24),(x1,y-.05,.24)],.024,'copperp',8,False)
                for k,f in enumerate((.26,.76)):
                    x=x0+(x1-x0)*f; s=j*20+k*7+(e>0)*3; tube([(x,y,0),(x+.05,y+.02,.22),(x-.05,y,.44),(x+.02,y,.64)],[.075,.055,.06,.05],'bark',10); [tube([(x,y,.62),(x+d*.22,y-.02,.70),(x+d*.44,y,.66)],[.042,.030,.018],'bark',8) for d in(-1,1)]; g=Grp(x,y,.62); g.__enter__(); q=random.Random(s+90)
                    for d in range(4): u=x-.36+.24*d; tube([(u,y,.66),(u+.03,y+.02,.98),(u+q.uniform(-.08,.08),y,1.34)],[.016,.012,.007],'grass',5)
                    for i in range(50): a=q.uniform(-.48,.48); h=q.uniform(.70,1.42); w=.20*math.sqrt(max(.05,1-((h-1.04)/.5)**2)); b=q.choice((-1,-1,1)); vleaf((x+a,y+b*w*q.uniform(.4,1.),h),q.uniform(.17,.26),(q.uniform(-1,1),-.4+q.uniform(-.6,.4),0),'leaf' if i%5 else 'leafy')
                    for i,a in enumerate((-.34,-.02,.30)):
                        h=.80+.06*(i%2)+.035*S(s+i*4)
                        gy=y-.17-.03*(i%2)
                        bunch((x+a,gy,h),.20,s+i,30,False)
                        tube([(x+a+.024,gy,h+.08),(x+a+.04,y-.07,.96),(x+a,y,.98)],.012,'bark',6)
                    g.__exit__(); VI.append((g,s))
            tube([(-.36,y-.05,.24),(-.25,y-.05,.04),(.25,y-.05,.04),(.36,y-.05,.24)],.024,'copperp',8,False)
    with rigid(-2.12):
        g=Grp(.98,-2.12,.02); g.__enter__(); lathe([(0,0),(.22,0),(.31,.26),(.285,.26),(.2,.03),(0,.03)],'rope',(.98,-2.12,.03),26); [ring((.98,-2.12,z),q,.02,'pale',n=28,k=6) for z,q in((.10,.255),(.28,.31))]; [bunch((.98+x,-2.12+y,.44),.24,i+60,26,False) for i,(x,y) in enumerate(((-.12,.05),(.12,.04),(0,-.10)))]; g.__exit__(); vleaf((.92,-2.26,.42),.24,(-1,-.2,0))
    DR=[]
    for j,y in enumerate(ROW):
        with rigid(y):
            for x in(-1.70,-.82,.82,1.70): g=Grp(x,y-.05,.22); g.__enter__(); blob((x,y-.055,.205),(.020,.020,.030),'water',0,1,2); g.__exit__(); DR.append((g,r.random()))
    def at(t):
        [g.set(r=(.020*S(t*TAU+s*.7),.028*S(t*TAU+s),0)) for g,s in VI]
        for g,o in DR: drip(g,(t*2+o)%1,2.5,.26,.21)
    return at
# ================================================================= the riddling rack: a tall A of two oak boards, the bottles stand neck down on both sides
@machine_(5,6,.80)
def riddling_rack():
    flags(3.8,3.7,n=6,seed=11); BO=[]; CO=[]; ny_,nz=8,4; XB,ZT=1.02,2.02; Y0,Y1=-1.42,1.52; L_=math.hypot(XB,ZT-.12); ux,uz=XB/L_,(ZT-.12)/L_
    centers=np.linspace(Y0+.21,Y1-.21,ny_)
    rail=.78
    def turn(ax,u):
        return tuple(Matrix.Rotation(u*TAU/4,4,Vector(ax)).to_euler())
    for e in(-1,1):                                                                          # v runs up the board, w stands out of it
        P=lambda v,y,w=0.:(e*(XB-v*ux+w*uz),y,.12+v*uz+w*ux); q=[P(v,y,w) for w in(-.07,0) for v in(.10,L_-.02) for y in(Y0,Y1)]; o=mesh(q,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],'stave',.012); [tube([P(v,Y0-.02,.004),P(v,Y1+.02,.004)],.008,'dark',5,False) for v in(.56,1.03,1.50)]
        for y in(Y0-.05,Y1+.05): tube([P(-.10,y,-.03),P(L_+.05,y,-.03)],.060,'oak',10,False)
        [tube([P(v,Y0-.10,-.02),P(v,Y1+.10,-.02)],.042,'oak',8,False) for v in(.08,L_)]
        N=np.array(P(0,0,1))-np.array(P(0,0,0)); ax=nrm(np.array([e*.93,0,.37]))              # out and a little up, so the lees slide into the neck
        for j in range(nz):
            for i in range(ny_):
                y=centers[i]; p=P(.30+.47*j,y); lathe([(.060,0),(.100,0),(.100,.014),(.060,.014)],'brass',p,18,tuple(N)); g=Grp(*p); g.__enter__(); M=frame(p,tuple(ax)); lathe([(0,-.05),(.040,-.05),(.040,.08),(.060,.13),(.130,.25),(.135,.60),(.115,.640),(.05,.60),(0,.59)],'rackglass',p,32,tuple(ax)); [mesh([tuple(M@Vector((C(a)*rr-S(a)*w,S(a)*rr+C(a)*w,.6445 if rr>.07 else .63))) for rr in(.060,.112) for w in(-.012,.012)],[(0,1,3,2)],'milk',0,180) for a in np.arange(4)*TAU/4]; [mesh([tuple(M@Vector((C(a+d)*.1365,S(a+d)*.1365,z))) for z in(.36,.52) for d in(-.09,.09)],[(0,1,3,2)],'cork',0,180) for a in np.arange(4)*TAU/4+.4]; g.__exit__(); BO.append((g,ax,j))
        # Brass carriage rides clear of the punts. The sockets reach in,
        # turn one row, then withdraw before the carriage advances.
        along=np.array([-e*ux,0,uz])
        v=.30+rail*np.dot(ax,along)/np.dot(ax,N)
        for y in (Y0-.05,Y1+.05):
            tube([P(.045,y,rail),P(L_-.22,y,rail)],.025,'steel',8,False)
            for h in (.06,L_-.235):
                tube([P(h,y,rail),P(h,y,-.03)],.027,'iron',8,False)
                bolts([P(h,y,rail)],'brass',.039,tuple(N))
        heads=[]
        with Grp() as bar:
            tube([P(v,Y0-.05,rail),P(v,Y1+.05,rail)],.033,'brass',10,False)
            for y in (Y0-.05,Y1+.05):
                lathe([(0,-.06),(.060,-.06),(.060,.06),(0,.06)],'brass',P(v,y,rail),16,tuple(along))
            for y in centers:
                p=P(.30,y)
                with Grp(*p) as socket:
                    lathe([(0,.617),(.065,.617),(.083,.645),(.046,.67),(.026,.68),(.026,.805),(0,.805)],'iron',p,16,tuple(ax))
                    ring(tuple(np.array(p)+ax*.635),.094,.013,'brass',tuple(ax),20,6)
                heads.append(socket)
        CO.append((bar,along,heads,ax))
    boxes([(0,(Y0+Y1)/2,ZT+.02,.20,Y1-Y0+.34,.10)],'oak',.02); [boxes([(0,y,.62,1.36,.07,.12)],'oak',.012) for y in(Y0-.05,Y1+.05)]; bolts([(x,Y0-.095,.68) for x in(-.58,.58)]+[(0,Y0-.12,ZT-.06)],'brass',.032,(0,-1,0))
    GR=Grp(0,Y0-.16,1.30); GR.__enter__(); gear((0,Y0-.16,1.30),.30,20,.06,'brass',(0,-1,0),5); GR.__exit__(); boxes([(0,Y0-.10,.72,.12,.06,.66)],'iron',.01); P_=pulley(0,Y1+.24,1.86,.28,(0,1,0))
    # Brace both drives against the frame, including the hidden rear pulley.
    tube([(0,Y0-.24,1.30),(0,Y0+.03,1.30)],.040,'steel',10)
    boxes([(0,Y1+.08,1.72,.15,.10,.34)],'iron',.012)
    tube([(0,Y1,1.86),(0,Y1+.32,1.86)],.049,'steel',10)
    boxes([(0,y,ZT+.01,.225,.085,.13) for y in (Y0,Y1,.05)],'iron',.01)
    bolts([(0,y,ZT+.14) for y in (Y0,Y1,.05)],'brass',.024)
    boxes([(e*1.025,y,.045,.20,.19,.12) for y in (Y0-.05,Y1+.05) for e in (-1,1)],'iron',.012)
    with rigid(-1.35):
        boxes([(-1.38,-1.72,.05,.62,.30,.075)]+[(-1.38,-1.72+e*.144,.11+i*.103,.63,.027,.091) for e in (-1,1) for i in range(2)],'pale',.008)
        boxes([(-1.38+e*.316,-1.72,.075,.029,.31,.25) for e in (-1,1)],'oak',.006)
        [bottle((-1.58+.20*i,-1.72,.12),.27,'ggreen') for i in range(3)]; glassy((1.32,-1.70,.05),.40,[(0,0),(.30,0),(.06,.05),(.035,.10),(.035,.52),(.17,.66),(.225,.95),(.215,1.60),(.20,1.60)],[(0,.64),(.145,.70),(.205,.95),(.195,1.45),(0,1.45)],'wine'); glassy((1.56,-1.58,.05),.40,[(0,0),(.30,0),(.06,.05),(.035,.10),(.035,.52),(.17,.66),(.225,.95),(.215,1.60),(.20,1.60)],[(0,.64),(.145,.70),(.205,.95),(.195,1.35),(0,1.35)],'wine')
    def at(t):
        q=min(t/.84,1)*nz; k=min(int(q),nz-1); f=q-k; pos=(k+smooth((f-.55)/.45)) if k<nz-1 else nz-1; pos*=1-smooth((t-.86)/.14)
        u=smooth((f-.11)/.29)
        lift=1-smooth(f/.105)+smooth((f-.40)/.135)
        for bar,d,heads,ax in CO:
            bar.set(tuple(d*.47*pos))
            for socket in heads: socket.set(tuple(ax*.074*lift),turn(ax,u))
        GR.set(r=(0,.47*pos/.30,0))
        for g,ax,j in BO: g.set(r=turn(ax,smooth((q-j-.11)/.29)))
        P_.set(r=(0,t*TAU*2,0))
    return at
