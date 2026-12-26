
"""Every building. Each function models it and returns at(t), t from 0 to 1 over one loop.
Parts put in K.tint are drawn on a sheet of their own in light grey: the game colours them per recipe."""
from kit import *
from food import loaf,bun,tart,appl,leaf1,sack,choco,cakes,cher,sheaf,jar,cocoapod,egg,plateware,logs,hazel,chocbox,whisk
import animals
import kitchen as bake, botany as bot, produce as prd
B={}
def machine(w,h,dy=.5,t=.12):
    def d(f): B_FN.add(f.__name__); B[f.__name__.replace('_','-')]=dict(f=f,w=w,h=h+1,dy=dy+.5,t=t); return f
    return d
S,C,PI=math.sin,math.cos,math.pi
SPEC['tint']=lambda g:soft(g,(.80,.80,.80),.35,.15,None,5,.2,.3,.25)
def smooth(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def saw(t,k=1,o=0.): return (t*k+o)%1.
def drip(group, cycle, period, distance, fall=.21, size=1.):
    """Grow at the lip, release under gravity, then rest below the surface."""
    seconds=cycle*period
    start=.18
    release=min(.88,period-fall-.22)
    if seconds<=start or seconds>=release+fall:
        # Inside the vessel, including frame zero. Don't unhide tint-only meshes.
        group.set((0,0,-distance),sc=.0001)
        return
    u=max(0.,(seconds-release)/fall)
    radius=smooth((seconds-start)/(release-start))*size
    group.set((0,0,.025*(1-radius)-distance*u*u),sc=(radius,radius,radius*(1+.16*math.sin(math.pi*u))))
# ---- what the machines share
def flags(w,d,m='paving',n=5,z=0.,h=.07,seed=1):
    """an old paved foot: slabs of different size laid in earth, none quite level, corners knocked off, grass and grit in the joints"""
    m=m if m in SPEC else 'paving'; r=random.Random(seed); s=w/n; k=max(1,round(d/s)); q=d/k; X=[-w/2+s*i for i in range(n+1)]; Y=[-d/2+q*j for j in range(k+1)]; J={(i,j):(X[i]+(r.uniform(-.075,.075) if 0<i<n else r.uniform(-.012,.012)),Y[j]+(r.uniform(-.075,.075) if 0<j<k else r.uniform(-.012,.012))) for i in range(n+1) for j in range(k+1)}; used=set(); V=[];F=[];Q=[]
    n0=len(K.objs)
    boxes([(0,0,z-.01,w-.10,d-.10,.035)],'joint',.01)
    def slab(P):                                           # P: corners anticlockwise
        P=[np.array(p) for p in P]; c=sum(P)/len(P); g=.020; o=[]
        for a,p in enumerate(P):
            v=c-p; p=p+v/np.linalg.norm(v)*g*1.45
            if r.random()<.30:                             # a corner broken off
                e0=P[a-1]-p; e1=P[(a+1)%len(P)]-p; t=r.uniform(.05,.12); o+=[p+e0/np.linalg.norm(e0)*t,p+e1/np.linalg.norm(e1)*t*r.uniform(.6,1.2)]
            else: o.append(p)
        b=len(V); m_=len(o); hh=h+r.uniform(-.022,.026); tx,ty=r.uniform(-.030,.030),r.uniform(-.030,.030); of=np.array([r.uniform(0,30),r.uniform(0,30),r.uniform(0,9)])
        for top in(0,1):
            for p in o: zz=(hh+(p[0]-c[0])*tx+(p[1]-c[1])*ty) if top else 0.; V.append((p[0],p[1],z+zz)); Q.append(of+(p[0],p[1],zz))
        F.append(tuple(b+m_+i for i in range(m_))); F.extend((b+i,b+(i+1)%m_,b+m_+(i+1)%m_,b+m_+i) for i in range(m_))
    for i in range(n):
        for j in range(k):
            if (i,j) in used: continue
            u=r.random()
            if u<.22 and i+1<n and (i+1,j) not in used: used|={(i,j),(i+1,j)}; slab([J[i,j],J[i+1,j],J[i+2,j],J[i+2,j+1],J[i+1,j+1],J[i,j+1]])
            elif u<.42 and j+1<k and (i,j+1) not in used: used|={(i,j),(i,j+1)}; slab([J[i,j],J[i+1,j],J[i+1,j+1],J[i+1,j+2],J[i,j+2],J[i,j+1]])
            elif u<.58: a,b,c_,e=J[i,j],J[i+1,j],J[i+1,j+1],J[i,j+1]; t=r.uniform(.38,.62); mid=lambda p,q_:(p[0]+(q_[0]-p[0])*t,p[1]+(q_[1]-p[1])*t); used.add((i,j)); slab([a,mid(a,b),mid(e,c_),e]); slab([mid(a,b),b,c_,mid(e,c_)])
            else: used.add((i,j)); slab([J[i,j],J[i+1,j],J[i+1,j+1],J[i,j+1]])
    o=mesh(V,F,m,.016,30,rest=Q)
    G_=[J[i,j] for i in range(n+1) for j in range(k+1)]; T=[p for p in G_ if r.random()<.42]; T and blades([(p[0]*.985+r.uniform(-.035,.035),p[1]*.985+r.uniform(-.035,.035),z+.03) for p in T for _ in range(5)],.11,.016,'grassd' if 'grassd' in SPEC else 'leaf',1.2,seed)
    blobs([(p[0]*.955+r.uniform(-.03,.03),p[1]*.955+r.uniform(-.03,.03),z+.045,s_,s_*.8,s_*.6) for p in G_ for s_ in [r.uniform(.010,.024)] for _ in range(2)],'stone',1,.2)
    for q_ in K.objs[n0:]: q_['el']=1
    return o
def firebox(x,y,s=1.,pipe=1.35,lean=0.):
    """the small black stove every burning machine has"""
    boxes([(x,y,.06,.56*s,.50*s,.50*s)],'iron',.03); boxes([(x+sx*.22*s,y+sy*.19*s,0,.08*s,.08*s,.08) for sx in(-1,1) for sy in(-1,1)]+[(x,y,.56*s,.62*s,.56*s,.05)],'iron',.012); boxes([(x,y-.255*s,.16,.34*s,.03,.26*s)],'fire',.004); boxes([(x+(i-1.5)*.095*s,y-.28*s,.14,.022,.03,.30*s) for i in range(4)]+[(x,y-.28*s,.13,.42*s,.03,.035),(x,y-.28*s,.13+.29*s,.42*s,.03,.035)],'iron',.006); bolts([(x+e*.24*s,y-.25*s,.50*s) for e in(-1,1)],'brass',.022,(0,-1,0))
    tube([(x,y+.08,.55*s),(x+lean*.3,y+.08,.55*s+pipe*.5),(x+lean,y+.08,.55*s+pipe)],.105*s,'soot',16); ring((x+lean*.3,y+.08,.55*s+pipe*.5),.115*s,.022,'copperp'); lathe([(0,0),(.20*s,0),(.03,.13),(0,.13)],'iron',(x+lean,y+.08,.62*s+pipe),20); [boxes([(x+lean+C(a)*.09*s,y+.08+S(a)*.09*s,.52*s+pipe,.02,.02,.14)],'iron',.003) for a in(.6,2.2,3.7,5.3)]
def pulley(x,y,z,r=.30,axis=(1,0,0),w=.12):
    """the belt wheel of everything on line power; turn the group round its axis"""
    g=Grp(x,y,z); g.__enter__(); ax=np.array(axis,float); gear((x,y,z),r*.86,24,w*.6,'iron',axis,5); M=frame((x,y,z),axis); lathe([(r*.80,-w/2),(r,-w/2),(r*.93,-w*.18),(r*.93,w*.18),(r,w/2),(r*.80,w/2)],'copperp',(x,y,z),40,axis); g.__exit__(); return g
def gauge(p,r,axis=(0,-1,.7),ang=.6): M=frame(p,axis); lathe([(0,0),(r,0),(r,.05),(r*.84,.07),(r*.84,.05),(0,.05)],'brass',p,24,axis); lathe([(0,.052),(r*.82,.052),(0,.056)],'dial',p,24,axis); plate([[(-r*.06,-r*.2),(r*.06,-r*.2),(0,r*.7)]],.012,'ered',M@Matrix.Translation((0,0,.058))@Matrix.Rotation(ang,4,'Z'),.002)
def posts(L,h,s=.13,m='oak',z=0.,cap=True): boxes([(x,y,z,s,s,h) for x,y in L],m,.02); cap and boxes([(x,y,z-.0,s*1.35,s*1.35,.08) for x,y in L],'iron',.012)
def straw(n,x,y,w,d,z=0.,seed=1,h=.16): r=random.Random(seed); blades([(x+r.uniform(-w/2,w/2),y+r.uniform(-d/2,d/2),z) for _ in range(n)],h,.028,'straw',2.2,seed)
def crateof(x,y,z,s,fn=None,h=.30,m='pale',rz=0.):
    w=s; g=Grp(x,y,z); g.__enter__(); boxes([(x+e*w/2,y,z+.02+i*h/2,.035,w,h/2-.02) for e in(-1,1) for i in(0,1)]+[(x,y+e*w*.5,z+.02+i*h/2,w+.03,.035,h/2-.02) for e in(-1,1) for i in(0,1)],m,.007); boxes([(x+a*w/2*.93,y+b*w/2*.93,z,.06,.06,h+.02) for a in(-1,1) for b in(-1,1)],'oak',.008); boxes([(x,y,z,w*.95,w*.95,h*.45)],'dark',.004); fn and fn(x,y,z+h*.45); g.__exit__(); g.set(r=(0,0,rz)); return g
def loose(m,n,R,s,seed=1,sq=.8):
    def f(x,y,z):
        r=random.Random(seed)
        if m=='sugar':
            bake.pile((x,y,z+.038),R*1.36,R*1.34,.117,'sugar',157,s*.51)
            return
        if m in ('nutshell','bean','cocoa','crust'):
            for i in range(n):
                p=(x+r.uniform(-R,R),y+r.uniform(-R,R),z+r.uniform(0,.089))
                a=r.random()*6
                if m=='bean': bake.seeds([(*p,s*1.25,s*.72,s*.53,.1,.3,a)],m)
                elif m=='cocoa': cocoapod(p,s,a)
                elif m=='crust': bun(p,s,m,i)
                else: hazel(p,s*.838,rot=(i*.9,.5,a))
            return
        blobs([(x+r.uniform(-R,R),y+r.uniform(-R,R),z+r.uniform(0,.12),s*r.uniform(.85,1.1),s*r.uniform(.85,1.1),s*sq,0,0,r.random()*6) for _ in range(n)],m,2)
    return f
def apples(n,R,s,seed=1):
    def f(x,y,z): r=random.Random(seed); [appl((x+r.uniform(-R,R),y+r.uniform(-R,R),z+r.uniform(-.02,.08)),s,i,False) for i in range(n)]
    return f
def treewood(x,y,h,r,seed,m='bark'):
    q=random.Random(seed); l=q.uniform(-.10,.10); T=(x+l,y+q.uniform(-.05,.05),h*.62); tube([(x,y,0),(x+l*.3,y,h*.3),T],[r*1.5,r,r*.85],m,12)
    for i in range(6): a=i*TAU/6+q.random(); tube([T,(T[0]+C(a)*h*.16,T[1]+S(a)*h*.16,h*.78),(T[0]+C(a)*h*.34,T[1]+S(a)*h*.34,h*(.90+.1*q.random()))],[r*.7,r*.45,r*.2],m,8)
    return T
def shingles(x,y,z,w,d,rows,n,m='roof',pitch=.6,side=1,th=.05):
    """a roof slope that rises towards +y*side"""
    r=rnd(); q=[]; L=d/C(pitch); s=L/rows
    for j in range(rows):
        for i in range(n+(j%2)):
            u=w/n; cx=x-w/2+u*(i+.5-.5*(j%2)); lo,hi=max(x-w/2,cx-u/2),min(x+w/2,cx+u/2)
            if hi-lo<.04: continue
            f=(j+.5)*s; q.append(((lo+hi)/2,y+side*(-d/2+f*C(pitch)),z+f*S(pitch)+r.uniform(0,.012),hi-lo-.012,s*1.28,th,r.uniform(-.02,.02),side*(pitch-.07)))
    return boxes(q,m,.010)
# ================================================================= phase 1
@machine(4,5,.45)
def gatherer():
    boxes([(e*1.12,0,.10,.15,2.7,.16) for e in(-1,1)]+[(0,y,.10,2.3,.14,.13) for y in(-1.22,1.22)],'oak',.02); lathewheels=[]
    for e in(-1,1): boxes([(e*1.12,-.20,.24,.13,.14,.72),(e*1.12,.62,.24,.12,.12,.40)],'oak',.015); boxes([(e*1.12,.22,.34,.09,1.0,.09,0,-.42)],'oak',.012); bolts([(e*1.20,-.20,.86),(e*1.20,-.20,.36)],'iron',.035,(e,0,0)); boxes([(e*1.12,-1.25,0,.24,.24,.12),(e*1.12,1.25,0,.24,.24,.12)],'iron',.02)
    r=random.Random(3); blob((0,-.30,.0),(1.0,.85,.13),'soil',.25,2.4,4); [tube([(x,-1.05,.04),(x+.02,-.5,.10),(x,.12,.05)],[.02,.045,.02],'soil',6) for x in np.linspace(-.8,.8,9)]; blobs([(r.uniform(-.95,.95),r.uniform(-1.05,.35),.07,.06,.05,.045,0,0,r.random()*6) for _ in range(34)],'stone',2,.2)
    R=Grp(0,-.20,.80); R.__enter__(); cyl(-1.05,-.20,.80,.055,2.1,'iron',16,axis=(1,0,0))
    for e in(-.86,.86): ring((e,-.20,.80),.60,.035,'iron',(1,0,0),48,8); boxes([(e,-.20,.80-.58,.06,.075,1.16,0,k*PI/3) if 0 else(e,-.20+0,.22,.05,.07,1.16) for k in(0,)],'oak',.01); [tube([(e,-.20+C(a)*.05,.80+S(a)*.05),(e,-.20+C(a)*.58,.80+S(a)*.58)],.032,'oak',8) for a in np.arange(6)*TAU/6]
    for k in range(6):
        a=k*TAU/6; c,s=C(a),S(a); cyl(-.90,-.20+c*.58,.80+s*.58,.042,1.8,'oak',12,axis=(1,0,0))
        for x in np.linspace(-.76,.76,9): tube([(x,-.20+c*.58,.80+s*.58),(x,-.20+C(a-.10)*.70,.80+S(a-.10)*.70),(x,-.20+C(a-.26)*.765,.80+S(a-.26)*.765)],[.036,.032,.016],'copperp',8)
    gear((1.00,-.20,.80),.24,16,.07,'brass',(1,0,0),0); R.__exit__()
    boxes([(0,.98,.30,1.9,.80,.05)],'oak',.01); fence(-.95,.60,.95,.60,.34,.26,8,.045,'pale'); fence(-.95,1.37,.95,1.37,.34,.40,8,.045,'pale'); fence(-.95,.6,-.95,1.37,.34,.34,3,.045,'pale'); fence(.95,.6,.95,1.37,.34,.34,3,.045,'pale'); straw(130,-.3,1.0,1.0,.55,.42,4,.30); blobs([(r.uniform(.05,.8),r.uniform(.75,1.25),r.uniform(.42,.56),.13,.12,.10,0,0,r.random()*6) for _ in range(14)],'stone',2,.2); sheaf((-.55,.95,.42),.34,26,2)
    boxes([(0,.50,.26,1.6,.40,.04,0,.55)],'copper',.01); firebox(1.10,.62,.78,.85); return lambda t:R.set(r=(t*TAU/2,0,0))
@machine(3,4,.55)
def kiln():
    flags(1.75,1.7,n=4); r=random.Random(2); pr=[(.0,.05),(.80,.05),(.84,.25),(.80,.60),(.66,1.0),(.44,1.32),(.27,1.45),(.27,1.62),(.18,1.62),(.18,1.45),(0,1.40)]
    # Three wire stays and oxide streaks at the draught collar.
    ring((0,.05,1.46),.303,.021,'iron',n=42)
    ring((0,.05,.70),.801,.022,'iron',n=60)
    for a in (.4,2.7,3.8,5.6):
        tube([(C(a)*r,.05+S(a)*r,z) for r,z in ((.81,.70),(.69,1.0),(.48,1.32),(.31,1.46))],.016,'iron',6)
        blob((C(a)*.81,.05+S(a)*.81,.70),.038,'brass',0,1,2)
    lathe(pr,'clay',(0,.05,0),64,wob=.035); [ring((0,.05,z),R,.045,'clay',n=56,k=8) for z,R in((.30,.84),(.72,.765),(1.44,.28))]; brickring(.86,.05,.24,2,'brick',.12,0,.05,.24,lambda a,f:abs((a-1.5*PI+PI)%TAU-PI)<.42)
    A=[(C(a)*.33,S(a)*.36) for a in np.linspace(0,PI,14)]; plate([[(.33,-.02)]+A+[(-.33,-.02)]],.05,'fire',Matrix.Translation((0,-.80,.12))@Matrix.Rotation(PI/2,4,'X'),.004); r2=.41
    boxes([(C(a)*r2,-.84,.14+S(a)*r2*1.05-.06,.135,.20,.12,0,0,PI/2-a) for a in np.linspace(.05,PI-.05,9)],'brick',.014); boxes([(0,-.98,.06,.86,.30,.09)],'stone',.02)
    g=Grp(.46,-.92,.3); g.__enter__(); boxes([(.72,-.92,.12,.46,.04,.40)],'iron',.012); bolts([(.60,-.95,.20),(.60,-.95,.44),(.86,-.95,.32)],'brass',.025,(0,-1,0)); g.__exit__(); g.set(r=(0,0,-.75)); logs((((-.95,-.70,.09),(-.60,-1.02,.09),.45),((-.80,-.58,.09),(-.48,-.90,.09),.42),((-.84,-.68,.23),(-.52,-.94,.23),.42)),.2); blobs([(r.uniform(-.3,.3),r.uniform(-1.15,-.98),.15,.05,.04,.025) for _ in range(12)],'soot',2)
    [tube([(C(a)*.80*q,.05+S(a)*.80*q,z) for q,z in((1.05,.45),(1.0,.62),(.93,.80))],[.004,.014,.003],'soot',5) for a in(3.7,5.6,4.15,5.2)]; E=Grp(0,.05,1.5); E.__enter__(); disc(0,.05,1.56,.17,'ember',20,3); E.__exit__(); boxes([(-.62,.72,.05,.34,.28,.18,.4),(-.55,.68,.24,.32,.26,.16,-.2)],'copper',.02); return None
@machine(4,5,.55)
def millstone():
    flags(2.7,2.6,n=6); brickring(1.10,.06,.34,2,'granite',.22,0,0,.42); lathe([(0,.36),(1.12,.36),(1.18,.42),(1.16,.52),(0,.52)],'granite',(0,0,0),64); [boxes([(C(a)*.72,S(a)*.72,.515,.62,.035,.02,a+.35)],'stone',.005) for a in np.arange(20)*TAU/20]
    lathe([(1.20,.40),(1.32,.40),(1.34,.62),(1.26,.62)],'oak',(0,0,0),30,ang=10); ring((0,0,.50),1.335,.022,'iron',n=60,k=6,sq=1.8); bake.mill_channel()
    r=random.Random(5); blobs([(C(a)*q,S(a)*q,.545,.035,.02,.018,0,0,a) for a,q in((r.random()*TAU,r.uniform(.3,.95)) for _ in range(130))],'wheat',1)
    T=Grp(0,0,.5); T.__enter__(); cyl(0,0,.5,.12,1.05,'oak',10); ring((0,0,1.35),.125,.025,'brass'); X=Grp(.74,0,1.05); X.__enter__(); lathe([(0,-.15),(.50,-.15),(.53,-.10),(.53,.10),(.50,.15),(0,.15)],'granite',(.74,0,1.05),48,(1,0,0)); ring((.74,0,1.05),.525,.030,'iron',(1,0,0),48,6,1.9); [boxes([(.905,C(a)*.27,1.05+S(a)*.27-.012,.02,.34,.025,0,a)],'stone',.004) for a in np.arange(8)*TAU/8]; lathe([(0,0),(.11,0),(.11,.10),(0,.12)],'brass',(.88,0,1.05),20,(1,0,0)); X.__exit__(); cyl(-.62,0,1.05,.055,1.62,'oak',12,axis=(1,0,0)); boxes([(-.62,0,.55,.10,.30,.52,0,.0,.35)],'pale',.012); T.__exit__()
    # Twin brackets leave the vibrating hopper clear from rim to throat.
    posts(((-1.22,1.16),(1.22,1.16)),1.95,.15)
    for e in (-1,1):
        box(e*1.065,1.16,1.95,.62,.17,.17,'oak',.016)
        box(e*1.00,1.16,1.55,.105,.11,.49,'oak',.012,ry=-e*.78)
        box(e*.79,1.16,1.93,.09,.20,.21,'iron',.012)
        cyl(e*.607,1.16,2.045,.038,.15,'brass',16,axis=(e,0,0),bev=.004)
        bolts([(e*.79,1.056,2.04),(e*1.22,1.07,2.04)],'brass',.033,(0,-1,0))
    H=Grp(0,.92,1.8)
    with H:
        V=[(sx*w,.92+sy*w*.8,z) for w,z in((.60,2.12),(.17,1.83)) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]
        o=mesh(V,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'pale',0,20)
        m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.05
        boxes([(0,.92+e*.48,2.06,1.26,.06,.10) for e in (-1,1)]+
              [(e*.60,.92,2.06,.06,.90,.10) for e in (-1,1)],'oak',.009)
        boxes([(e*.616,1.16,1.98,.065,.14,.17) for e in (-1,1)],'iron',.012)
        bake.pile((0,.92,2.00),.53,.394,.21,'grainh',345,.054)
        boxes([(0,.62,1.74,.24,.66,.05,0,.30)],'pale',.01)
    sack((-1.05,-1.18,0),.36,'jute','flour'); sack((1.12,-1.12,0),.30,'jute',None); boxes([(-.95,-.98,.42,.30,.42,.04,.7,.5)],'copper',.01); firebox(-1.12,.70,.70,1.15)
    def at(t): a=t*TAU/2; T.set(r=(0,0,a*2)); X.set(r=(-t*TAU*1.5,0,0)); H.set((.012*S(t*TAU*8),0,.01*C(t*TAU*8)))
    return at
SPEC['grainh']=lambda g:grain(g,(.80,.50,.15))
@machine(4,4.6,.45)
def kneader():
    flags(2.72,2.76,n=6,seed=19)
    with ground():
        boxes([(sx*.98,sy*.78,0,.17,.17,.52) for sx in(-1,1) for sy in(-1,1)]+[(0,e*.78,.14,1.9,.10,.11) for e in(-1,1)],'oak',.02); boxes([(0,0,.40,2.36,1.86,.09)],'oak',.02)
        for e in(-1,1): planks(0,e*.96,.46,2.46,.12,.24,1,'oak'); planks(0,e*.98,.71,2.46,.12,.20,1,'oak')
        for e in(-1,1): boxes([(e*1.20,0,.46,.12,1.92,.24),(e*1.22,0,.71,.12,1.92,.20)],'oak',.012); boxes([(e*.85,-1.045,.44,.09,.025,.50),(e*.85,1.045,.44,.09,.025,.50)],'iron',.006); bolts([(e*.85,-1.065,z) for z in(.52,.84)],'brass',.028,(0,-1,0)); boxes([(e*1.27,y,.60,.03,.10,.10) for y in(-.86,.86)],'pale',.006)
        D=bake.dough((0,0,.70),(1.04,.80,.27))
        V0=np.array([v.co[:] for v in D.data.vertices])
        disc(0,0,.60,1.0,'milled',40,5,.05)
        for e in (-1,1):
            bake.scatter((-.4*e,e*.903,.92),.64,.046,k=.021,n=144)
        posts(((-1.02,1.16),(1.02,1.16)),1.62,.13); boxes([(0,1.16,1.55,2.3,.16,.14)],'iron',.02); boxes([(e*.46,.62,1.56,.17,1.2,.11) for e in(-1,1)],'iron',.02); bolts([(e*.46,y,1.67) for e in(-1,1) for y in(1.1,.95,.12)],'brass',.03); H=[]
    for e in(-1,1):
        g=Grp(e*.46,.02,1.5); g.__enter__(); gear((e*.46,.02,1.70),.30,18,.08,'copperp',(0,0,1),4); cyl(e*.46,.02,1.30,.055,.42,'steel',14); tube([(e*.46,.02,1.34),(e*.46,.02,1.18),(e*.46+.20,.02,1.06),(e*.46+.28,.02,.90),(e*.46+.16,.02,.76),(e*.46-.10,.02,.74)],[.055,.055,.052,.05,.045,.02],'steel',12); g.__exit__(); H.append((g,e))
    N=Grp(0,.02,1.7); N.__enter__(); gear((0,.02,1.70),.18,10,.08,'brass',(0,0,1),0,.3); N.__exit__(); boxes([(0,.62,1.56,.10,1.2,.08)],'iron',.01)
    with ground():
        tube([(1.02,1.12,1.15),(.80,.98,1.22),(.62,.80,1.18),(.60,.76,1.08)],.045,'copperp',10); lathe([(0,0),(.075,0),(.075,.06),(0,.06)],'brass',(.62,.80,1.02),14)
    firebox(-1.10,.52,.66,1.20)
    with rigid(-1.11):
        sack((1.12,-1.10,0),.30,'paper','flour'); lathe([(0,0),(.12,0),(.15,.24),(.12,.24),(.1,.04),(0,.04)],'pale',(-1.12,-1.08,0),16)
    def at(t):
        a=t*TAU; [g.set(r=(0,0,a if e<0 else a+PI/18)) for g,e in H]; N.set(r=(0,0,-a*1.8+PI/10)); V=V0.copy()
        for e in(-1,1):
            q=a if e<0 else a+PI/18; hx,hy=e*.46+C(q)*.22,.02+S(q)*.22; d=np.hypot(V0[:,0]-hx,V0[:,1]*SY-hy); V[:,2]+=(V0[:,2]>.70)*(-.18*np.exp(-(d/.17)**2)+.135*np.exp(-((d-.30)/.14)**2)+.025*np.sin(20*d-q)*np.exp(-(d/.65)**2)); tx,ty=-S(q),C(q); w=np.exp(-(d/.34)**2)*(V0[:,2]>.66); V[:,0]+=tx*.07*w; V[:,1]+=ty*.07*w/SY
        D.data.vertices.foreach_set('co',V.astype('f').ravel()); D.data.update()
    return at
def oven_vault():
    """Radial brickwork around a short barrel vault. The opening has a roof all the way into the dome."""
    rng=random.Random(812)
    spring=.605
    def blocks(parts,material,bevel):
        verts,faces=[],[]
        for corners in parts:
            start=len(verts)
            verts.extend(corners)
            faces.extend(tuple(start+k for k in f) for f in BF)
        mesh(verts,faces,material,bevel)

    # At each height the dome ends halfway through the vault wall.
    # Only the lower five courses need an opening. Above them is a closed cap.
    def opening(f):
        height=1.08*S(f)
        half=.592*math.sqrt(max(0,1-(height/.896)**2))
        return math.asin(min(.95,half/(1.12*C(f))))
    def segment(a,b,f,g,lo,hi):
        return [((1.12+r)*C(t)*S(u),.22-(1.12+r)*C(t)*C(u),spring+(1.08+r)*S(t))
                for t in (f,g) for u,r in ((a,lo),(b,lo),(b,hi),(a,hi))]
    shell=[]; facing=[]
    for j in range(8):
        f=j*.19
        g=f+.19
        cut=opening(f) if j<5 else 0
        end=TAU-cut
        width=1.12*C((f+g)/2)
        n=max(5,round((end-cut)*width/.265))
        step=(end-cut)/n
        # The backing fills the narrow bed joints, including at the crown.
        for i in range(64):
            a=cut+(end-cut)*i/64
            b=cut+(end-cut)*(i+1)/64
            shell.append(segment(a,b,f,g,-.16,.024))
        if not cut:
            # Break the vertical seams across the three crown courses.
            joints=[step*(i+(.26,.68,.17)[j-5]) for i in range(n+1)]
        else:
            joints=[cut]+[cut+step*(i+.5*(j%2)) for i in range(1-j%2,n)]+[end]
        joints[1:-1]=[a+step*rng.uniform(-.065,.065) for a in joints[1:-1]]
        for a,b in zip(joints,joints[1:]):
            margin=.008/width
            facing.append(segment(a+margin,b-margin,f+.007,g-.007,-.105,.069+rng.uniform(-.012,.012)))
    blocks(shell,'mortar',0)
    blocks(facing,'brick',.014)
    cyl(0,.22,1.59,.115,.16,'brick',18,r2=.09,bev=.012)

    # A continuous, recessed mortar bed and three courses of wedge-shaped
    # voussoirs. Each course bears on the hearth slab, right back to the fire.
    def vault(a,b,y0,y1,inner,outer):
        return [((.50+r)*C(t),y,spring+(.716+r)*S(t))
                for y in (y0,y1) for t,r in ((a,inner),(b,inner),(b,outer),(a,outer))]
    blocks([vault(i*PI/48,(i+1)*PI/48,-.936,-.12,.015,.173) for i in range(48)],'mortar',0)
    arch=[]; key=[]; tunnel=[]
    for row,(front,back,n) in enumerate(((-.97,-.755,13),(-.74,-.525,14),(-.51,-.17,13))):
        for i in range(n):
            is_key=row==0 and i==n//2
            dest=key if is_key else arch if not row else tunnel
            dest.append(vault(PI*i/n+.010,PI*(i+1)/n-.010,front-(.027 if is_key else 0),back,
                              -.012 if is_key else 0,.216 if is_key else .184+rng.uniform(-.005,.006)))
    blocks(tunnel,'brick',.012)
    blocks(arch,'fbrick',.012)
    blocks(key,'stone',.012)
    # A built-up flue collar seals the joint where the chimney meets the dome.
    lathe([(.19,.66),(.305,.66),(.305,2.08),(.216,2.08),(.19,2.04),(.19,.66)],
          'mortar',(.62,.92,0),40,bev=.008)
    brickring(.273,.61,.57,3,'brick',.128,.62,.92,.19)

@machine(4,5.4,.70)
def brick_oven():
    flags(2.85,2.7,n=6); brickwall(-1.28,-1.02,1.28,-1.02,.06,.46,3,'brick',.18,.26,lambda f,h:abs(f-.5)<.18 and h<.85); brickwall(-1.28,-1.02,-1.28,1.18,.06,.46,3,'brick',.18); brickwall(1.28,-1.02,1.28,1.18,.06,.46,3,'brick',.18); boxes([(0,.08,.04,2.4,2.1,.46)],'mortar',.02); boxes([(0,-.98,.10,.80,.12,.34)],'hole',.0); logs((((-.24,-1.08,.17),(-.22,-.7,.17),.40),((.0,-1.10,.17),(0,-.7,.17),.42),((.24,-1.07,.17),(.24,-.7,.17),.40),((-.12,-1.09,.32),(-.12,-.7,.32),.38),((.13,-1.09,.32),(.13,-.7,.32),.40)),.2)
    boxes([(-.86,-1.02,.52,.92,.44,.10),(.03,-1.02,.52,.86,.44,.10),(.88,-1.02,.52,.84,.44,.10)],'stone',.025); boxes([(0,.18,.50,2.62,2.0,.10)],'stone',.02)
    oven_vault()
    boxes([(0,-.25,.60,1.1,1.2,.03)],'fbrick',.0); mesh([(C(a)*.56,-.42,.60+S(a)*.74) for a in np.linspace(0,PI,15)]+[(0,-.42,.60)],[(15,i,i+1) for i in range(14)],'fire',0,180); blobs([(x,-.55,.66,.13,.10,.08) for x in(-.36,-.12,.14,.38)],'ember',2,.2)
    K.tinting=True; [bun((x,y,.71),.162,'tint',i,.70) for i,(x,y) in enumerate(((-.333,-.987),(0,-1.053),(.333,-.982)))]; K.tinting=False
    brickring(.27,1.18,.95,5,'brick',.13,.62,.92,.19); brickring(.31,2.06,.13,1,'fbrick',.15,.62,.92,.2); disc(.62,.92,2.08,.18,'soot',20,3)
    # Keep the peel outside the 1.31-wide slab and 1.37 brick return.
    # The foot stands on the final flag and the ferrule meets the blade.
    tube([(1.442,-1.22,.04),(1.405,-.95,.72),(1.367,-.67,1.43)],.031,'pale',10)
    tube([(1.373,-.715,1.31),(1.366,-.665,1.43)],.039,'brass',12)
    plate([rrect(.40,.44,.10)],.03,'pale',Matrix.Translation((1.36,-.62,1.55))@Matrix.Rotation(1.15,4,'X')@Matrix.Rotation(.2,4,'Z'),.006); boxes([(-1.02,-1.05,.62,.30,.20,.12)],'pale',.01); loaf((-.98,-1.05,.70),.17,True,2,4); sack((-1.20,-1.25,0),.24,'jute','flour')
    return None
SPEC['plaster']=lambda g:stone(g,(.66,.55,.40),.9,.05)
@machine(4,4.6,.40)
def tasting_table():
    flags(2.5,2.4,n=5,h=.04); [tube([(C(a)*.30,S(a)*.30,.40),(C(a)*.62,S(a)*.62,.12),(C(a)*.80,S(a)*.80,.03)],[.09,.075,.09],'oak',10) for a in(.8,2.35,3.9,5.5)]; cyl(0,0,.10,.17,.55,'oak',20); lathe([(0,0),(1.10,0),(1.14,.04),(1.10,.09),(0,.09)],'oak',(0,0,.62),56)
    n=96; V=[(0,0,.735)]; 
    for j,(q,z) in enumerate(((.6,.735),(1.10,.735),(1.20,.70),(1.23,.50),(1.25,.30))):
        for i in range(n): a=i*TAU/n; w=max(0,j-2)*.028*S(a*13+.8*S(a*3)); V.append((C(a)*(q+w),S(a)*(q+w),z+(max(0,j-2)*.012*S(a*4))))
    mesh(V,[(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+j*n+i,1+(j+1)*n+i,1+(j+1)*n+(i+1)%n,1+j*n+(i+1)%n) for j in range(4) for i in range(n)],'linen',0,180); [ring((0,0,z),q,.012,'cred',n=80,k=6) for z,q in((.745,1.02),(.745,.96))]
    plateware((-.08,-.20,.74),.46); loaf((-.08,-.18,.79),.27,True,1,4); blobs([(-.08+C(a)*.34,-.20+S(a)*.34,.80,.018,.014,.01) for a in(.4,2.,2.8,5.1,5.8)],'crumb',1)
    boxes([(.52,-.34,.745,.035,.46,.016,.05),(.62,-.32,.745,.028,.44,.016,.05)],'steel',.006); boxes([(.52,-.10,.745,.09,.14,.014,.05)],'steel',.006); boxes([(-.70,-.30,.745,.035,.46,.016,-.05)],'steel',.006)
    lathe([(0,0),(.11,0),(.11,.012),(.018,.03),(.018,.20),(.10,.28),(.13,.42),(.115,.52),(.105,.52),(.115,.42),(.09,.30),(0,.27)],'glass',(.66,.22,.745),28); lathe([(0,.28),(.085,.30),(.115,.41),(0,.41)],'jam',(.66,.22,.745),24)
    g=Grp(-.56,.46,.74); g.__enter__(); boxes([(-.56,.46,.745,.62,.44,.035)],'leather',.01); boxes([(-.71,.46,.78,.27,.38,.03,0,0,.05),(-.41,.46,.78,.27,.38,.03,0,0,-.05)],'paper',.01); boxes([(-.71,.34+.055*i,.812,.20-.03*(i%3),.010,.004) for i in range(6)]+[(-.41,.42+.055*i,.812,.20-.04*(i%2),.010,.004) for i in range(4)],'ink',.0); boxes([(-.56,.20,.782,.03,.16,.008)],'ribbon',.002); tube([(-.28,.30,.80),(-.10,.58,.82)],.014,'ered',6); g.__exit__(); g.set(r=(0,0,.22))
    lathe([(0,0),(.12,0),(.13,.02),(.035,.05),(.03,.18),(.07,.22),(.03,.24),(0,.24)],'brass',(.18,.62,.745),24); cyl(.18,.62,.96,.032,.26,'linen',12); F=Grp(.18,.62,1.24); F.__enter__(); blob((.18,.62,1.28),(.028,.028,.065),'lampg',0,1,3,fn=lambda V:np.c_[V[:,:2]*(1-.5*np.clip(V[:,2:3],0,1)),V[:,2]]); F.__exit__()
    posts(((-.08,1.08),),1.0,.09,'brass',0,False); H=Grp(-.08,1.08,1.0); H.__enter__(); lathe([(0,-.08),(.07,-.08),(.07,.08),(0,.08)],'brass',(-.08,1.08,1.0),20,(1,0,0)); tube([(-.08,1.08,1.0),(-.08,.70,1.36),(-.08,.10,1.46),(-.08,-.20,1.36)],.028,'brass',10); lathe([(.44,0),(.47,0),(.47,.03),(.43,.17),(.30,.35),(.12,.44),(0,.46),(0,.44),(.11,.42),(.28,.33),(.41,.16)],'steel',(-.08,-.20,.80),48); lathe([(0,0),(.05,.02),(.06,.07),(0,.12)],'brass',(-.08,-.20,1.25),16); H.__exit__()
    K.seed+=3
    def at(t): o=smooth((t-.12)/.22)*(1-smooth((t-.66)/.22)); H.set(r=(-1.02*o,0,0)); F.set(sc=(1+.12*S(t*TAU*3),1,1+.22*S(t*TAU*5+1)),r=(.12*S(t*TAU*2),0,0))
    return at
@machine(4,4.6,.45)
def tinkers_bench():
    with ground():
        boxes([(sx*1.12,sy*.80,0,.17,.17,.72) for sx in(-1,1) for sy in(-1,1)]+[(0,-.80,.16,2.2,.10,.12),(0,.80,.16,2.2,.10,.12)],'oak',.02); planks(0,-.02,.72,2.72,1.95,.12,6,'oak'); planks(0,0,.20,2.2,1.6,.05,5,'pale')
    bolts([(x,y,.841) for x in (-1.16,1.16) for y in (-1.26,-.82,-.35,.12,.53,.98)],'iron',.024)
    boxes([(0,-1.30,.846,1.60,.072,.012)],'brass',.003)
    boxes([(-.76+i*.04,-1.28,.858,.010,.048 if i%5==0 else .024,.003) for i in range(39)],'ink',0)
    crateof(-.55,-.25,.25,.62,loose('copperp',9,.18,.10)); logs((((.2,-.72,.33),(1.0,-.72,.33),.38),((.2,-.52,.33),(1.0,-.52,.33),.38)),.2)
    with rigid(.99):
        boxes([(e*1.18,.98,.48,.12,.16,1.36) for e in(-1,1)],'oak',.015); planks(0,1.05,.92,2.4,.05,.80,1,'pale'); boxes([(0,.92,1.70,2.5,.34,.06)],'oak',.012); [boxes([(x,.99,1.18,.05,.05,h)],'iron',.01) for x,h in((-.95,.42),(-.78,.34))]; boxes([(-.95,.98,1.55,.18,.07,.09),(-.78,.98,1.48,.11,.07,.05)],'steel',.012); gear((-.46,.98,1.38),.19,12,.05,'copperp',(0,-1,0),4); gear((-.10,.98,1.30),.14,10,.05,'brass',(0,-1,0),0); tube([(.16,.98,1.15),(.18,.98,1.42),(.16,.98,1.60)],[.03,.04,.02],'red',8)
        [lathe([(0,0),(.10,0),(.12,.03),(.12,.15),(.09,.18),(0,.18)],m,(x,.92,1.76),20) for x,m in((-.85,'ered'),(-.55,'ecream'),(.62,'ered'))]; [gear((.05+.0*i,.90,1.79+.07*i),.17,12,.05,'copperp',(0,0,1),4) for i in range(3)]
    boxes([(.42,-.12,.84,.46,.34,.10),(.42,-.12,.94,.26,.20,.12),(.42,-.12,1.06,.52,.28,.09)],'iron',.02); boxes([(.42,-.14,1.155,.40,.30,.02,.1)],'copper',.006)
    boxes([(.42,.62,.84,.10,.10,.62),(.60,.62,.84,.06,.10,.62)],'iron',.012); G_=Grp(.42,.62,1.40); G_.__enter__(); boxes([(.42,.20,1.37,.075,1.10,.075)],'pale',.012); boxes([(.42,-.14,1.173,.15,.17,.34)],'steel',.025); bolts([(.42,-.14,1.54)],'brass',.03); cyl(.33,.62,1.41,.045,.32,'brass',14,axis=(1,0,0)); boxes([(.42,.98,1.30,.12,.14,.14)],'iron',.015); G_.__exit__()
    Q=Grp(.78,.30,1.18); Q.__enter__(); L=[((.10+.15*f)*C(-f*TAU),(.10+.15*f)*S(-f*TAU)) for f in np.linspace(0,1,40)]; plate([L,circ(.04,12)],.09,'brass',frame((.74,.30,1.12),(1,0,0)),.008); gear((.92,.30,1.12),.23,16,.06,'copperp',(1,0,0),4); Q.__exit__(); boxes([(1.05,.30,.84,.09,.12,.38)],'iron',.012); cyl(.60,.30,1.12,.035,.56,'steel',12,axis=(1,0,0)); boxes([(.60,.30,1.32,.40,.05,.05)],'iron',.008)
    boxes([(-.72,-.62,.84,.34,.22,.16),(-.88,-.62,1.0,.07,.34,.16),(-.58,-.62,1.0,.07,.34,.16)],'iron',.015); cyl(-1.12,-.62,1.05,.028,.55,'steel',10,axis=(1,0,0)); cyl(-1.10,-.74,1.05,.016,.24,'steel',8,axis=(0,1,0)); boxes([(-.73,-.62,1.02,.13,.20,.22)],'pale',.01)
    r=random.Random(4); [tube([(x+.08*C(k),y+.08*S(k),.86+.018*k) for k in np.linspace(0,7,12)],.010,'pale',5) for x,y in((-.2,-.72),(.05,-.55),(-.3,-.35),(1.05,-.65))]; [gear((x,y,.87+.05*i),.15,12,.05,'copperp',(0,0,1),4) for i,(x,y) in enumerate(((-.62,.15),(-.60,.17),(-.35,.32)))]; tube([(-1.0,.2,.88),(-.95,.55,.88)],.04,'red',8); firebox(1.12,-1.18,.52,.45) if 0 else firebox(-1.16,.42,.62,1.2)
    def at(t):
        q=saw(t,2); Q.set(r=(-q*TAU,0,0)); lift=q if q<.90 else max(0,1-((q-.90)/.055)**2); G_.set(r=(-.36*lift,0,0))
    return at
@machine(4.4,5,.55)
def market_stall():
    planks(0,-.10,.0,2.82,3.48,.056,10,'oak')
    with ground():
        posts(((-1.28,-.34),(1.28,-.34)),1.85,.10,'pale'); posts(((-1.28,.74),(1.28,.74)),2.30,.10,'pale'); planks(0,-.62,.60,2.62,.72,.07,3,'oak'); fence(-1.26,-.96,1.26,-.96,.05,.58,10,.05,'pale'); boxes([(e*1.24,-.62,0,.08,.70,.60) for e in(-1,1)],'oak',.012); boxes([(0,.60,.05,2.4,.85,.30)],'oak',.02)
        n=36; K.awn=[]; YA,YE=.72,-.40; bay=lambda x:abs(S((x+1.52)/3.04*3*PI)); hang=lambda x,f:(2.28-.50*f-.17*bay(x)*S(f*PI*.86)-.05*S(f*PI)+.012*S(x*40)*f)
        for i in range(n):
            x0,x1=-1.52+3.04*i/n,-1.52+3.04*(i+1)/n; V=[(x,YA+(YE-YA)*j/8,hang(x,j/8)) for j in range(9) for x in(x0,x1)]; V+=[(x,YE-.02,hang(x,1.)-.13-.05*abs(S((x+1.52)/3.04*12*PI))) for x in(x0,x1)]; o=mesh(V,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(9)],'cred' if (i//3)%2 else 'linen',0,60); K.awn.append((o,np.array(V)))
        aw=K.awn; tube([(-1.56,YE,1.79),(1.56,YE,1.79)],.034,'pale',8); [tube([(x,YA,2.31),(x,YE-.02,1.81)],.030,'pale',8) for x in(-1.52,-.507,.507,1.52)]; tube([(-1.56,YA,2.31),(1.56,YA,2.31)],.034,'pale',8); [ring((x,YE,1.79),.045,.013,'rope',(1,0,0),14,6) for x in(-1.40,-.507,.507,1.40)]; [tube([(e*1.52,YE,1.79),(e*1.60,YE-.02,1.62),(e*1.54,YE-.03,1.46)],.012,'rope',6) for e in(-1,1)]
    with rigid(-.66):
        crateof(-.92,-.66,.66,.52,apples(7,.15,.105,2),.18); crateof(-.34,-.66,.66,.52,None,.18); [loaf((-.34+x,-.66+y,.76),.155,True,i,4) for i,(x,y) in enumerate(((-.11,.10),(.12,.08),(.0,-.12)))]; lathe([(0,0),(.26,0),(.27,.03),(.27,.16),(.25,.18),(0,.18)],'rind',(1.0,-.72,.67),36,arc=(.6,5.9)); lathe([(0,.008),(.262,.008),(.262,.172),(0,.172)],'cheese',(1.0,-.72,.67),36,arc=(.585,5.915))
    with rigid(.6):
        sack((-.95,.55,.33),.36,'jute','grainh'); sack((-.25,.62,.33),.34,'jute','flour'); crateof(.55,.60,.35,.62,loose('beet',9,.2,.12),.28); crateof(1.05,.62,.35,.40,loose('egg',10,.12,.075,2),.2)
    with rigid(-.62):
        posts(((.36,-.62),),.0001,.2,'brass',.67,False); cyl(.36,-.62,.67,.13,.03,'brass'); cyl(.36,-.62,.68,.022,.60,'brass',12); A=Grp(.36,-.62,1.28); A.__enter__(); tube([(.04,-.62,1.26),(.36,-.62,1.30),(.68,-.62,1.26)],[.014,.028,.014],'brass',8); blob((.36,-.62,1.33),.035,'brass',0,1,2); A.__exit__(); P=[]
        for e in(-1,1): g=Grp(.36+e*.32,-.62,1.26); g.__enter__(); x=.36+e*.32; [tube([(x,-.62,1.26),(x+C(a)*.13,-.62+S(a)*.13,.93)],.006,'brass',4) for a in(.5,2.6,4.7)]; lathe([(0,0),(.09,.01),(.15,.05),(.145,.055),(.08,.025),(0,.02)],'brass',(x,-.62,.89),28); (blobs([(x+q*.04,-.62+.03*q*q,.94,.045,.045,.045) for q in(-1,0,1)],'egg',2) if e>0 else boxes([(x,-.62,.915,.09,.09,.07)],'iron',.01)); g.__exit__(); P.append((g,e))
    with rigid(-.58):
        g=Grp(-1.38,-1.12,0); g.__enter__(); boxes([(-1.10,-1.28,.05,.50,.04,.62,0,-.22)],'oak',.012); boxes([(-1.10,-1.305,.10,.42,.02,.52,0,-.22)],'slateb',.004); boxes([(-1.10-.02*(i%2),-1.358+.022*i,.20+.10*i,.26-.05*(i%2),.012,.02,0,-.22) for i in range(4)],'linen',.002); g.__exit__()
    with rigid(-.76):
        boxes([(.72,-.86,.67,.20,.16,.05)],'oak',.008); lathe([(0,0),(.05,0),(.05,.05),(0,.05)],'gold',(.70,-.86,.71),16); lathe([(0,0),(.05,0),(.05,.03),(0,.03)],'gold',(.77,-.84,.71),16); straw(60,.2,.1,2.,.5,.0,3,.12)
    def at(t):
        a=.17*S(t*TAU); A.set(r=(0,a,0)); [g.set((e*.32*(C(a)-1)-.02*S(a),0,-e*.32*S(a)+.02*(1-C(a)))) for g,e in P]
        for i,(o,V) in enumerate(aw): W=V.copy(); f=np.clip((.72-V[:,1])/1.12,0,1); W[:,2]+=.030*f*f*np.sin(t*TAU+V[:,0]*2.2); W[-2:,1]+=.04*np.sin(t*TAU*2+V[-2:,0]*3.); o.data.vertices.foreach_set('co',W.astype('f').ravel()); o.data.update()
    return at
SPEC['slateb']=lambda g:stone(g,(.05,.055,.06),.8,.05)
@machine(2.4,3.6,.62)
def spring_pump():
    flags(.98,.98,n=3,h=.08,seed=5); r=random.Random(4); blobs([(C(a)*q,.05+S(a)*q*.9,.075,.05,.045,.02) for a,q in((r.random()*TAU,r.uniform(.30,.46)) for _ in range(22))],'grass',1); disc(0,-.30,.084,.24,'water',24,3)
    lathe([(0,.08),(.27,.08),(.28,.12),(.24,.15),(.17,.17),(.145,.24),(.135,.30),(.135,.82),(.155,.86),(.155,.90)],'eblue',(0,.08,0),40); boxes([(C(a)*.140,.08+S(a)*.140,.27,.034,.030,.56,a) for a in np.arange(12)*TAU/12],'eblue',.012); ring((0,.08,.285),.150,.020,'eblue'); ring((0,.08,.83),.155,.020,'eblue'); bolts(around(6,.235,0,.08,.14,.3),'iron',.030)
    lathe([(0,0),(.20,0),(.205,.045),(.18,.055),(.16,.10),(.10,.16),(.045,.185),(.045,.22),(0,.22)],'eblue',(0,.08,.90),36); bolts(around(8,.182,0,.08,.950),'brass',.020); lathe([(0,0),(.052,0),(.056,.035),(.03,.05),(0,.05)],'brass',(0,.08,1.115),18); boxes([(.0,-.055,.40,.20,.02,.13)],'brass',.012)
    tube([(0,.0,.70),(0,-.17,.75),(0,-.30,.70),(0,-.345,.56)],[.072,.064,.058,.064],'eblue',16); ring((0,-.060,.725),.080,.018,'eblue',(0,1,-.2),24,8); ring((0,-.346,.56),.062,.014,'brass',n=24,k=6)
    boxes([(e*.052,.24,.86,.022,.12,.36,0,-.12) for e in(-1,1)],'iron',.008); boxes([(0,.21,.84,.15,.10,.06)],'eblue',.012); cyl(-.085,.235,1.17,.020,.17,'brass',12,axis=(1,0,0)); H=Grp(0,.235,1.17); H.__enter__(); tube([(0,.06,1.20),(0,.235,1.18),(0,.42,1.12),(.12,.54,.90),(.31,.58,.70)],[.024,.036,.030,.026,.024],'iron',10); lathe([(0,0),(.034,.01),(.040,.10),(.034,.20),(0,.21)],'oak',(.35,.585,.54),14,(-.24,0,.97)); cyl(-.045,.08,1.205,.016,.09,'brass',10,axis=(1,0,0)); H.__exit__(); R_=Grp(0,.08,1.0); R_.__enter__(); cyl(0,.08,.86,.017,.35,'steel',12); boxes([(e*.030,.08,1.165,.014,.05,.075) for e in(-1,1)],'steel',.004); R_.__exit__()
    lathe([(0,0),(.15,0),(.19,.26),(.17,.26),(.15,.22),(0,.22)],'pale',(0,-.34,.08),20); [ring((0,-.34,.08+z),q,.014,'iron',n=28,k=6) for z,q in((.05,.160),(.19,.182))]; disc(0,-.34,.31,.165,'water',24,4); W=Grp(0,-.35,.31); W.__enter__(); tube([(0,-.35,.58),(0,-.352,.44),(0,-.35,.31)],[.040,.030,.036],'water',10); W.__exit__()
    return lambda t:(H.set(r=(.30*S(t*TAU),0,0)),R_.set((0,0,-.155*S(.30*S(t*TAU)))),W.set(sc=(.75+.25*C(t*TAU),.75+.25*C(t*TAU),1)))
@machine(2,2.6,.3)
def produce_crate():
    boxes([(0,0,.0,.80,.74,.06)],'dark',.01); [boxes([(0,e*.385,.03+.19*i,.86,.05,.165) for i in range(3)],'pale',.012) for e in(-1,1)]; [boxes([(e*.415,0,.03+.19*i,.05,.80,.165) for i in range(3)],'pale',.012) for e in(-1,1)]; boxes([(a*.38,b*.35,.0,.09,.09,.63) for a in(-1,1) for b in(-1,1)],'oak',.012); bolts([(a*.38,-.415,z) for a in(-1,1) for z in(.11,.30,.49)],'iron',.017,(0,-1,0)); boxes([(0,0,.05,.76,.70,.25)],'dark',.01)
    n=10; V=[(x,y,.40+.05*S(x*9)*C(y*8)) for x in np.linspace(-.37,.37,n) for y in np.linspace(-.33,.33,n)]; mesh(V,[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(n-1) for j in range(n-1)],'linen',0,180); V=[]
    for i,x in enumerate(np.linspace(.02,.42,7)): V+=[(x,-.30,.50),(x,-.40,.625),(x+.01*S(i*2),-.435-.012*S(i*2.4),.50),(x+.02*S(i*2),-.445-.015*S(i*2.1),.36+.10*abs(x-.22)*2)]
    mesh(V,[(4*i+k,4*i+4+k,4*i+5+k,4*i+1+k) for i in range(6) for k in range(3)],'linen',0,180); return None

# ================================================================= phase 2
@machine(4,5,.55)
def range_engine():
    flags(2.8,2.7,n=6); boxes([(-.62,-.15,.10,1.35,1.75,.72)],'iron',.035); boxes([(-.62,-.15,.82,1.46,1.86,.07)],'soot',.02); boxes([(-.62,-1.03,.18,1.10,.04,.56)],'ecream',.02); boxes([(-.62,-1.06,.24,.62,.03,.34)],'fire',.004); boxes([(-.62+(i-2.5)*.115,-1.09,.22,.025,.03,.38) for i in range(6)]+[(-.62,-1.09,.21,.72,.03,.04),(-.62,-1.09,.58,.72,.03,.04)],'iron',.006); boxes([(-1.02,-1.06,.24,.13,.03,.40),(-.22,-1.06,.24,.13,.03,.40)],'ecream',.012); bolts([(-1.10,-1.05,.70),(-.14,-1.05,.70),(-1.10,-1.05,.24),(-.14,-1.05,.24)],'brass',.03,(0,-1,0)); tube([(-1.12,-1.14,.80),(-.12,-1.14,.80)],.028,'brass',10); boxes([(x*.55-.62,y*.75-.15,.0,.16,.16,.12) for x in(-1,1) for y in(-1,1)],'iron',.02)
    # the cooking top: a raised rim, loose rings over the fire, a pan on one of them and a brass rail to hang things on
    boxes([(-.62+e*.70,-.15,.89,.05,1.86,.035) for e in(-1,1)]+[(-.62,-1.055,.89,1.40,.05,.035)],'iron',.010); boxes([(-.62,-.50,.888,1.32,.014,.006),(-.62,-.80,.888,.014,.50,.006)],'hole',.0)
    for x in(-.98,-.28): [lathe([(q-.052,0),(q,0),(q-.006,.018),(q-.046,.018)],'iron',(x,-.77,.888),44) for q in(.255,.195,.135)]; lathe([(0,0),(.075,0),(.070,.018),(0,.018)],'iron',(x,-.77,.888),26); ring((x,-.77,.893),.268,.010,'steel',n=48,k=6)
    vessel(-.98,-.77,.908,[(.17,0),(.205,.03),(.215,.15),(.225,.16)],.018,'copper',44); disc(-.98,-.77,1.03,.195,'wortl',34,6,.02); tube([(-1.18,-.70,1.045),(-1.36,-.60,1.09),(-1.50,-.52,1.10)],[.020,.018,.024],'iron',8)
    boxes([(x,-1.10,.90,.03,.10,.035) for x in(-1.24,.0)],'brass',.006); g=Grp(-.82,-1.15,.92); g.__enter__(); mesh([(-1.00+.36*i/8,-1.155-.012*S(i*1.6)-(.006 if k else 0),.93-.30*k-.02*S(i*.9)*k) for k in(0,1) for i in range(9)],[(i,i+1,10+i,9+i) for i in range(8)],'linen',0,180).modifiers.new('s','SOLIDIFY').thickness=.018; g.__exit__() if 0 else g.__exit__()
    lathe([(0,0),(.40,0),(.52,.10),(.52,1.05),(.40,1.15),(0,1.18)],'copper',(-.62,.72,1.30),48,(0,-1,0)); [ring((-.62,.72-z,1.30),.525,.028,'brass',(0,-1,0),48,8) for z in(.14,.60,1.02)]; [bolts([(-.62+C(a)*.54,.72-z,1.30+S(a)*.54) for a in (.6,1.0,1.4,1.8,2.2,2.6)],'brass',.020,(0,0,1)) for z in(.14,1.02)]; boxes([(-.62,y,.86,.95,.12,.18) for y in(.5,-.25)],'iron',.02); gauge((-.62,-.47,1.36),.15,(0,-1,.35)); cyl(-.62,.20,1.80,.07,.16,'brass',18); V=Grp(-.62,.2,1.95); V.__enter__(); lathe([(0,0),(.06,0),(.10,.07),(0,.12)],'brass',(-.62,.20,1.96),18); V.__exit__()
    lathe([(.16,0),(.20,0),(.17,.10),(.17,1.45),(.23,1.50),(.23,1.58),(.17,1.60),(.14,1.60)],'soot',(-1.08,.98,.80),28); ring((-1.08,.98,1.6),.18,.025,'copperp'); lathe([(0,0),(.21,0),(.25,.06),(.19,.26),(.07,.30),(0,.31)],'ered',(-.28,-.77,.905),30); tube([(-.10,-.81,1.02),(.02,-.87,1.12),(.05,-.89,1.18)],[.05,.035,.03],'ered',8); tube([(-.42,-.77,1.12),(-.28,-.77,1.34),(-.14,-.77,1.12)],.02,'iron',8)
    boxes([(.72,-.55,.08,.28,1.35,.20),(.72,-1.05,.28,.24,.22,.30),(.72,.55,.08,.60,.30,.34)],'iron',.025); boxes([(.72,-.62,.44,.10,.90,.05)],'steel',.01); lathe([(0,0),(.19,0),(.19,.50),(0,.50)],'ecream',(.72,-1.28,.60),30,(0,1,0)); [ring((.72,-1.28+z,.60),.20,.025,'brass',(0,1,0),30,8) for z in(.02,.48)]; tube([(-.30,-.10,1.62),(.10,-.40,1.60),(.55,-.95,1.10),(.72,-1.02,.80)],.055,'copperp',12)
    F_=Grp(.72,.62,.92); F_.__enter__(); x=1.08; lathe([(.62,-.09),(.76,-.09),(.70,-.03),(.70,.03),(.76,.09),(.62,.09)],'ered',(x,.62,.92),56,(1,0,0)); [tube([(x,.62+C(a)*.08,.92+S(a)*.08),(x,.62+C(a)*.64,.92+S(a)*.64)],[.05,.035],'ered',8) for a in np.arange(6)*TAU/6]; lathe([(0,-.13),(.13,-.13),(.13,.13),(0,.13)],'brass',(x,.62,.92),20,(1,0,0)); cyl(.50,.62,.92,.06,.80,'steel',16,axis=(1,0,0)); boxes([(.72,.70,.86,.10,.36,.12)],'iron',.015); F_.__exit__(); boxes([(e,.62,.10,.16,.26,.86) for e in(.50,.90)],'iron',.02); bolts([(e,.62,.97) for e in(.50,.90)],'brass',.035)
    CR=.22; L=1.0; X=Grp(.72,-.30,.60); X.__enter__(); boxes([(.72,-.30,.50,.17,.18,.18)],'steel',.015); cyl(.72,-1.01,.60,.032,.65,'steel',12,axis=(0,1,0)); X.__exit__(); RD=Grp(.72,-.30,.60); RD.__enter__(); boxes([(.72,-.30+L/2,.57,.055,L,.07)],'steel',.012); lathe([(0,-.05),(.09,-.05),(.09,.05),(0,.05)],'brass',(.72,-.30+L,.60),18,(1,0,0)); RD.__exit__()
    logs((((-1.30,-1.32,.10),(-.70,-1.36,.10),.45),((-1.28,-1.20,.24),(-.72,-1.26,.24),.42)),.2); crateof(.15,-1.18,.06,.36,loose('soot',9,.10,.08),.22)
    def at(t):
        a=-t*TAU; F_.set(r=(a,0,0)); py,pz=.62+C(a+PI/2+.0)*0,.92; q=a; cy,cz=.62+.18*C(q)-(-.0)*S(q),.92+.18*S(q); cy,cz=.62+CR*C(q),.92+CR*S(q); yy=cy-math.sqrt(L*L-(cz-.60)**2); X.set((0,yy+.30,0)); RD.set((0,yy+.30,0),(math.asin((cz-.60)/L),0,0)); V.set((0,0,.02*max(0,S(t*TAU*4))))
    return at
@machine(4,5,.45)
def powered_gatherer():
    boxes([(e*1.14,0,.10,.17,2.72,.18) for e in(-1,1)]+[(0,y,.10,2.3,.16,.15) for y in(-1.24,1.24)],'iron',.025); [boxes([(e*1.14,y,.24,.13,.18,.56) for e in(-1,1)],'ecream',.02) for y in(-.62,.18)]; boxes([(e*1.14,-.22,.76,.15,1.15,.10) for e in(-1,1)],'ecream',.02); blob((0,-.25,.0),(1.0,.98,.12),'soil',.25,2.4,4); r=random.Random(3); blobs([(r.uniform(-.95,.95),r.uniform(-1.1,.6),.07,.06,.05,.045,0,0,r.random()*6) for _ in range(30)],'stone',2,.2); boxes([(e*1.14,e2*1.24,0,.26,.26,.12) for e in(-1,1) for e2 in(-1,1)],'iron',.02); RR=[]
    for y,o in((-.62,0.),(.18,PI/6)):
        g=Grp(0,y,.72); g.__enter__(); cyl(-1.05,y,.72,.055,2.1,'steel',16,axis=(1,0,0)); [ring((e,y,.72),.33,.03,'ered',(1,0,0),40,8) for e in(-.90,.90)]
        for k in range(6):
            a=k*TAU/6; cyl(-.92,y+C(a)*.30,.72+S(a)*.30,.034,1.84,'copperp',10,axis=(1,0,0)); [tube([(e,y,.72),(e,y+C(a)*.33,.72+S(a)*.33)],.028,'ered',6) for e in(-.90,.90)]
            sg=1 if o==0 else -1
            for x in np.linspace(-.74,.74,8): x+=.0 if o==0 else .10; tube([(x,y+C(a)*.30,.72+S(a)*.30),(x,y+C(a-.10*sg)*.45,.72+S(a-.10*sg)*.45),(x,y+C(a-.32*sg)*.53,.72+S(a-.32*sg)*.53)],[.030,.027,.012],'steel',7)
        gear((1.06,y,.72),.40,20,.07,'brass',(1,0,0),4); g.__exit__(); RR.append((g,o))
    V=[];n=14
    for i in range(n): a=.10+i*(PI*.62)/(n-1); V+=[(-1.0,.72+C(a)*.62,.66+S(a)*.62),(1.0,.72+C(a)*.62,.66+S(a)*.62)]
    o=mesh(V,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n-1)],'ecream',0,60); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.06; [ring((e,.72,.66),.60,.0,'iron',n=8,k=4) for e in()]; tube([(-1.02,.72+C(a)*.65,.66+S(a)*.65) for a in np.linspace(.1,PI*.72,9)],.035,'copperp',8); tube([(1.02,.72+C(a)*.65,.66+S(a)*.65) for a in np.linspace(.1,PI*.72,9)],.035,'copperp',8); boxes([(0,1.0,1.17,.70,.05,.20,0,-.75)],'brass',.01); bolts([(x,.72+C(1.2)*.66,.66+S(1.2)*.66) for x in(-.8,-.4,.4,.8)],'brass',.03,(0,.4,1))
    crateof(-.45,1.06,.22,.62,loose('stone',9,.2,.10,3),.34); crateof(.42,1.06,.22,.62,None,.34); straw(70,.42,1.06,.5,.5,.42,5,.22); P_=pulley(-1.24,.18,.72,.36); tube([(-1.24,.52,1.10),(-1.24,.9,1.3)],.02,'leather',6)
    def at(t): [g.set(r=(t*TAU*(1 if o==0 else -1)+o,0,0)) for g,o in RR]; P_.set(r=(-t*TAU,0,0))
    return at
def roofside(xa,za,xb,zb,y0,y1,rows,n,m,th=.05):
    """shingles from the upper edge (xa,za) down to (xb,zb), running from y0 to y1"""
    r=rnd(); L=math.hypot(xb-xa,zb-za); a=math.atan2(za-zb,abs(xb-xa))*(1 if xb>xa else -1); q=[]; u=(y1-y0)/n
    for j in range(rows):
        f=(j+.5)/rows
        for i in range(n+1):
            c=y0+u*(i+.5*(j%2)); lo,hi=max(y0,c-u/2),min(y1,c+u/2)
            if hi-lo>.05: q.append((xa+(xb-xa)*f,(lo+hi)/2,za+(zb-za)*f-.02+r.uniform(0,.014),L/rows*1.32,hi-lo-.012,th,0,r.uniform(-.02,.02),a+(-.09 if a>0 else .09)))
    return boxes(q,m,.010)
def yard(w,d,x=0,y=0,m='soil',seed=3,power=4,rough=1.):
    """trodden ground with a ragged edge: thin in the middle of nowhere, never a perfect shape"""
    n=160; V=[(x,y,.03)]; o=random.Random(seed).random()*50
    for j in range(1,7):
        for i in range(n): a=i*TAU/n; q=(abs(C(a))**power+abs(S(a))**power)**(-1/power); k=j/6*(1+rough*(.10*noise.noise((C(a)*2.2+o,S(a)*2.2,0))+.05*noise.noise((C(a)*9+o,S(a)*9,3)))*j/6); V.append((x+C(a)*q*w*k*.97,y+S(a)*q*d*k*.97,.03*(1-(j/6)**3)+.012*noise.noise((C(a)*q*j*1.5+o,S(a)*q*j*1.5,1))*(j<6)))
    mesh(V,[(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+(j-1)*n+i,1+j*n+i,1+j*n+(i+1)%n,1+(j-1)*n+(i+1)%n) for j in range(1,6) for i in range(n)],m,0,180); r=random.Random(seed+1); blobs([(x+w*r.uniform(-1,1),y+d*r.choice((-1,1))*r.uniform(.92,1.02),.0,q,q*.8,q*.5) for q in (r.uniform(.02,.055) for _ in range(40))],m,2,.2)
def milkcan(x,y,s,full=False):
    with rigid(y):
        lathe([(0,0),(.24*s,0),(.25*s,.04*s),(.25*s,.46*s),(.14*s,.62*s),(.14*s,.70*s),(.18*s,.73*s),(.12*s,.76*s)],'steel',(x,y,.03),32); ring((x,y,.03+.22*s),.255*s,.014*s,'copperp',n=32,k=6); [tube([(x+e*.24*s,y,.03+.42*s),(x+e*.33*s,y,.03+.52*s),(x+e*.20*s,y,.03+.60*s)],.018*s,'steel',6) for e in(-1,1)]; full and disc(x,y,.03+.74*s,.12*s,'milk',20,3)
@machine(6,7.4,1.0)
def dairy_barn():
    r=random.Random(2); yard(2.44,2.42,0,-.03,power=10,rough=.40); straw(330,0,-1.0,4.2,2.1,.03,3,.13); X0=-.50; HW=1.40; YF,YB=.42,2.20; EZ,KX,KZ,RZ=1.30,.98,2.02,2.42
    boxes([(X0,(YF+YB)/2,0,2*HW+.12,YB-YF+.12,.12)],'granite',.03); boxes([(X0,(YF+YB)/2+.05,.05,2*HW-.2,YB-YF-.15,1.2)],'hole',.0)
    n=17; w=2*HW/n                                                                           # the front: planks as high as the gable is at that place
    top=lambda x:EZ+(KZ-EZ)*(HW-abs(x))/(HW-KX) if abs(x)>KX else KZ+(RZ-KZ)*(KX-abs(x))/KX
    for i in range(n):
        x=-HW+w*(i+.5); h=top(x)-.03; z0=.10 if abs(x)>.62 else 1.36
        if abs(x)<.30: boxes([(X0+x,YF,1.36,w-.012,.07,.12),(X0+x,YF,2.08,w-.012,.07,max(.03,h-2.08))],'red',.008)
        else: boxes([(X0+x,YF,z0,w-.012,.07,h-z0,r.uniform(-.004,.004))],'red',.008)
    [fence(X0+e*HW,YF,X0+e*HW,YB,.10,1.22,9,.07,'red') for e in(-1,1)]; boxes([(X0+e*HW,y,.08,.13,.13,1.28) for e in(-1,1) for y in(YF-.03,YB)],'cream',.015)
    boxes([(X0+e*.66,YF-.06,.08,.12,.07,1.34) for e in(-1,1)]+[(X0,YF-.06,1.36,1.46,.08,.13)],'cream',.012); boxes([(X0+e*.335,YF-.06,1.44,.09,.07,.66) for e in(-1,1)]+[(X0,YF-.06,2.06,.80,.08,.09),(X0,YF-.09,1.44,.80,.16,.07)],'cream',.010)
    for e in(-1,1):                                                                          # doors rolled aside on an iron rail
        x=X0+e*1.02; boxes([(x+(k-2)*.125,YF-.11,.14,.118,.05,1.12) for k in range(5)],'red',.006); boxes([(x,YF-.145,z,.62,.03,.09) for z in(.16,.66,1.15)],'cream',.008); boxes([(x,YF-.142,.40,.72,.028,.075,0,0,e*.72),(x,YF-.142,.90,.72,.028,.075,0,0,-e*.72)],'cream',.006)
    tube([(X0-1.40,YF-.12,1.36),(X0+1.40,YF-.12,1.36)],.022,'iron',8,False); bolts([(X0+x,YF-.13,1.36) for x in(-1.25,-.80,.80,1.25)],'iron',.05,(0,-1,0))
    straw(190,X0,YF-.02,.58,.16,1.50,6,.34); boxes([(X0,YF-.24,2.34,.10,.50,.11)],'oak',.012)
    with rigid(YF-.42):
        lathe([(0,-.03),(.07,-.03),(.05,0),(.07,.03),(0,.03)],'iron',(X0,YF-.42,2.26),18,(1,0,0)); tube([(X0,YF-.47,2.24),(X0,YF-.47,2.10),(X0+.03,YF-.47,2.04),(X0-.02,YF-.47,2.01)],.014,'rope',6)
    mesh([(X0+C(a)*q*.95,YF-.42+S(a)*q*.46,.045) for q in(0,1) for a in np.arange(20)*TAU/20],[(i,(i+1)%20,20+(i+1)%20,20+i) for i in range(20)],'earthl',0,180); straw(150,X0,YF-.45,1.7,.70,.04,21,.14)
    with rigid(YF-.16):
        tube([(X0+.48,YF-.065,1.40),(X0+.48,YF-.16,1.40),(X0+.48,YF-.16,1.31)],.018,'iron',8,False)
        lathe([(0,0),(.05,0),(.12,.10),(.03,.14),(0,.14)],'iron',(X0+.48,YF-.16,1.18),16); blob((X0+.48,YF-.17,1.17),(.055,.055,.05),'lampg',0,1,2)
    for e in(-1,1): roofside(X0+e*.02,RZ+.06,X0+e*(KX+.04),KZ+.05,YF-.22,YB+.12,4,11,'slate' if e<0 else 'slated'); roofside(X0+e*(KX+.01),KZ+.05,X0+e*(HW+.17),EZ-.10,YF-.22,YB+.12,4,11,'slate' if e<0 else 'slated'); boxes([(X0+e*(KX/2),YF-.24,(KZ+RZ)/2-.05,math.hypot(KX,RZ-KZ)+.03,.05,.13,0,0,e*math.atan2(RZ-KZ,KX)),(X0+e*(KX+HW+.1)/2,YF-.24,(KZ+EZ)/2-.08,math.hypot(HW+.1-KX,KZ-EZ+.1),.05,.13,0,0,e*math.atan2(KZ-EZ+.1,HW+.1-KX))],'cream',.010)
    boxes([(X0,(YF+YB)/2-.05,RZ+.05,.17,YB-YF+.36,.07)],'copper',.02)
    with rigid(1.62):
        lathe([(.17,0),(.20,0),(.18,.05),(.18,.24),(.26,.28),(0,.46)],'ecream',(X0,1.62,RZ+.02),8); boxes([(X0+C(a)*.18,1.62+S(a)*.18,RZ+.11,.05,.05,.12,a) for a in np.arange(8)*TAU/8+TAU/16],'hole',.0); tube([(X0,1.62,RZ+.46),(X0,1.62,RZ+.80)],.016,'iron',6); WV=Grp(X0,1.62,RZ+.7); WV.__enter__(); plate([[(-.2,0),(.05,0),(.12,.10),(.22,.12),(.17,.20),(.09,.21),(.0,.14),(-.14,.24),(-.24,.20)]],.02,'copperp',Matrix.Translation((X0,1.62,RZ+.74))@Matrix.Rotation(PI/2,4,'X'),.003); WV.__exit__()
    # the milk tank and its pipe
    TX,TY=1.72,1.10
    with rigid(TY):
        [boxes([(TX+C(a)*.34,TY+S(a)*.34,0,.09,.09,.30)],'iron',.01) for a in(.8,2.35,3.93,5.5)]; lathe([(0,.22),(.38,.22),(.50,.32),(.50,1.30),(.42,1.44),(.16,1.54),(0,1.55)],'steel',(TX,TY,0),48); [ring((TX,TY,z),.505,.024,'copperp',n=48,k=8,sq=1.4) for z in(.44,1.22)]; lathe([(0,0),(.15,0),(.15,.05),(.04,.08),(0,.12)],'brass',(TX,TY,1.53),24)
        ring((TX,TY,1.44),.42,.022,'steel',n=48,k=6)
        bolts(around(14,.421,TX,TY,1.452),'brass',.016)
        tube([(TX-.085,TY,1.59),(TX-.085,TY,1.68),(TX+.085,TY,1.68),(TX+.085,TY,1.59)],.017,'iron',8,False)
        cyl(TX,TY-.46,.98,.075,.08,'steel',20,axis=(0,-1,0))
        gauge((TX,TY-.52,.98),.11,(0,-1,.2)); tube([(TX,TY-.50,.36),(TX,TY-.66,.36),(TX,TY-.70,.26)],.045,'copperp',10)
        tube([(X0+HW,.86,1.02),(X0+HW+.10,.86,1.045),(X0+HW+.14,.86,1.045)],.05,'copperp',12)
        tube([(X0+HW+.36,.86,1.05),(TX-.36,.92,1.06)],.05,'copperp',12)
        for dx in (.13,.35): cyl(X0+HW+dx,.86,1.045,.082,.026,'brass',18,axis=(1,0,0),bev=.004)
        lathe([(0,0),(.075,0),(.075,.24),(0,.24)],'glass',(X0+HW+.13,.86,1.045),18,(1,0,.02)); MK=Grp(X0+HW+.25,.86,1.05); MK.__enter__(); lathe([(0,0),(.058,0),(.058,.22),(0,.22)],'milkw',(X0+HW+.14,.86,1.045),16,(1,0,.02)); MK.__exit__()
    # The front gate and side rails share their corner posts. Short returns meet the barn and tank.
    H=2.24
    rail_posts=set()
    for x0,y0,x1,y1 in ((-H,.38,-H,-2.2),(H,.37,H,-2.2),(-H,-2.2,-.72,-2.2),(H,-2.2,.72,-2.2),(-H,.38,-1.92,.38),(H,.37,.90,.37)):
        boxes([((x0+x1)/2,(y0+y1)/2,z,max(.055,abs(x1-x0)),max(.055,abs(y1-y0)),.10) for z in(.24,.50)],'cream',.012)
        steps=max(1,round(math.hypot(x1-x0,y1-y0)/.72))
        rail_posts.update((round(x0+(x1-x0)*i/steps,3),round(y0+(y1-y0)*i/steps,3)) for i in range(steps+1))
    posts(sorted(rail_posts),.70,.11,'cream',0,False)
    boxes([(0,-2.20,z,1.33,.07,.085) for z in(.19,.52)]+[(e*.61,-2.20,.13,.09,.09,.52) for e in(-1,1)]+[(0,-2.16,.36,1.26,.045,.066,0,0,-.268)],'oak',.009)
    boxes([(-.61,-2.25,z,.29,.025,.056) for z in(.20,.54)]+[(.65,-2.25,.53,.22,.025,.064)],'iron',.006)
    bolts([(-.54,-2.26,z) for z in(.23,.57)]+[(.59,-2.26,.56)],'brass',.021,(0,-1,0))
    boxes([(-1.95,-1.16,.0,.40,1.35,.10)]+[(-1.95+e*.19,-1.16,.05,.05,1.35,.26) for e in(-1,1)]+[(-1.95,-1.16+e*.66,.05,.40,.05,.26) for e in(-1,1)],'oak',.015); blob((-1.95,-1.16,.20),(.17,.62,.09),'bran',.18,3.,4); straw(80,-1.95,-1.16,.26,1.15,.24,8,.15)
    blob((1.92,-1.42,.12),(.24,.40,.24),'straw',.12,2.2,4); straw(260,1.90,-1.42,.44,.72,.22,12,.24); milkcan(-1.92,.02,.92); milkcan(1.06,-1.86,.86,True); milkcan(1.52,-1.95,.80); boxes([(-1.30,-2.0,.0,.52,.32,.30,.12)],'strawb',.05); boxes([(-1.30+q,-2.0+q*.12,.0,.025,.34,.312,.12) for q in(-.12,.12)],'rope',.004)
    with rigid(-1.08): left=animals.cow(-.96,-1.08,.02,PI+.10,.90,0,1)
    with rigid(-.97): right=animals.cow(1.02,-.97,.02,-.41,.90,1,4)
    CW=[(left,0.,.78,0.),(right,.37,.86,-.05)]
    def at(t):
        for p,o,n0,tn in CW: u=(t+o)%1; ear=max(0,S(u*TAU*2))**8; p(n0+.05*S(u*TAU),tn+.05*S(u*TAU+1),.5-.5*C(u*TAU*4),S(u*TAU*2)*(.4+.6*S(u*TAU*.5)**2),ear)
        WV.set(r=(0,0,.35*S(t*TAU))); MK.set(sc=(1,.72+.28*C(t*TAU*4),.72+.28*C(t*TAU*4)))
    return at
SPEC['slated']=lambda g:stone(g,(.052,.060,.074),.7,.25)
SPEC['roofd']=lambda g:brick(g,(.24,.070,.040))
SPEC['strawb']=lambda g:wood(g,(.80,.56,.20),.9,.2)
@machine(4,5,.55)
def churn():
    boxes([(e*1.10,0,.0,.18,2.2,.13) for e in(-1,1)],'iron',.02); [boxes([(e*1.10,s*.46,.08,.12,.13,1.42,0,s*.55)],'iron',.015) for e in(-1,1) for s in(-1,1)]; [boxes([(e*1.10,0,.62,.10,.92,.09)],'iron',.012) for e in(-1,1)]; boxes([(0,-1.0,.0,2.2,.12,.10),(0,1.0,0,2.2,.12,.10)],'iron',.015); Z=1.34; [lathe([(0,-.09),(.15,-.09),(.15,.09),(0,.09)],'brass',(e*1.10,0,Z),24,(1,0,0)) for e in(-1,1)]
    vessel(0,-.10,.08,[(.72,0),(.98,.10),(1.0,.22),(1.04,.24)],.05,'copper'); disc(0,-.10,.20,.92,'milk',62,12,.011); bake.foam((0,-.10,.206),.917,.012,13,.377,n=305,dairy=True); B_=Grp(0,0,Z); B_.__enter__(); n=20; lathe([(0,-.74)]+[(.56+.16*(1-(z/.80)**2)-.03,z) for z in np.linspace(-.74,.74,9)]+[(0,.74)],'dark',(0,0,Z),40,(0,1,0))
    pr=[(z,.56+.16*(1-(z/.80)**2)) for z in np.linspace(-.80,.80,11)]
    for i in range(n):
        a0,a1=(i+.03)*TAU/n,(i+.97)*TAU/n; V=[]
        for z,q in pr:
            for a in(a0,a1): V+=[(C(a)*q,z,Z+S(a)*q),(C(a)*(q-.07),z,Z+S(a)*(q-.07))]
        F=[];k=len(pr)
        for j in range(k-1): b=4*j; F+=[(b,b+2,b+6,b+4),(b+1,b+5,b+7,b+3),(b,b+4,b+5,b+1),(b+2,b+3,b+7,b+6)]
        F+=[(0,1,3,2),(4*k-4,4*k-2,4*k-1,4*k-3)]; mesh(V,F,'oak' if i%3 else 'pale',.006,30,rest=[(v[1],C(i)*.2+v[0],v[2]) for v in V])
    [ring((0,y,Z),.565+.16*(1-(y/.80)**2),.032,'iron',(0,1,0),48,6,1.) for y in(-.62,-.24,.24,.62)]; [lathe([(0,0),(.50,0),(.50,.05),(0,.05)],'oak',(0,y,Z),32,(0,s,0)) for y,s in((-.74,-1),(.74,1))]; boxes([(0,-.84,Z-.05,.60,.05,.10)],'iron',.01); bolts([(-.24,-.86,Z),(.24,-.86,Z)],'brass',.05,(0,-1,0)); lathe([(0,0),(.16,0),(.16,.05),(.12,.08),(0,.08)],'brass',(0,0,Z+.70),22); [cyl(e*.66,0,Z,.075,e*.46,'steel',14,axis=(1,0,0)) for e in(-1,1)]; B_.__exit__()
    P_=pulley(1.32,0,Z,.36); tube([(-1.22,0,Z),(-1.42,0,Z-.02),(-1.44,-.02,Z-.35),(-1.42,-.02,.20)],.05,'copperp',12); ring((-1.24,0,Z),.075,.025,'brass',(1,0,0),20,6)
    for x in(-.42,.42): tube([(x,-1.05,.24),(x,-1.22,.24),(x,-1.26,.16)],.05,'copperp',10); lathe([(0,0),(.13,0),(.16,.20),(.14,.20),(.12,.15),(0,.15)],'steel',(x,-1.28,-.02),20); disc(x,-1.28,.14,.13,'creamy' if x<0 else 'skim',18,3)
    return lambda t:(B_.set(r=(t*TAU,0,0)),P_.set(r=(t*TAU,0,0)))
@machine(4,5,.50)
def cheese_press():
    flags(2.80,2.72,n=6,seed=9)
    with ground():
        boxes([(sx*1.08,sy*.62,0,.17,.17,.50) for sx in(-1,1) for sy in(-1,1)],'oak',.02); planks(0,0,.48,2.56,1.62,.11,5,'oak'); boxes([(0,-.86,.50,2.6,.08,.18),(0,.86,.50,2.6,.08,.18)],'oak',.012); boxes([(0,.0,.585,2.3,1.35,.015)],'steel',.004)
        boxes([(0,-.61,.60,2.25,.07,.006)]+[(e*(.12+.145*i),-.44,.60,.022,.34,.007,.36*e) for i in range(7) for e in(-1,1)],'iron',.002)
        bolts([(e*1.19,y,.591) for y in(-.64,-.16,.28,.64) for e in(-1,1)],'brass',.024)
        blobs([(.70*C(a),-.55+.045*S(a*2),.61,.05,.026,.022) for a in(.35,1.,1.08,1.66,2.45,2.72)],'cheese',2)
    posts(((-1.16,.52),(1.16,.52)),2.02,.17,'oak',.55,False); boxes([(0,.52,1.92,2.75,.34,.22)],'oak',.03); boxes([(0,.52,1.90,2.80,.10,.27)],'iron',.012); Q=[]
    for i,x in enumerate((-.55,.55)):
        lathe([(.30,0),(.44,0),(.44,.36),(.40,.36),(.40,.02),(.30,.02)],'pale',(x,.10,.60),30); [ring((x,.10,.60+z),.445,.018,'iron',n=36,k=6,sq=1.6) for z in(.08,.28)]; lathe([(0,.02),(.39,.02),(.39,.30),(.37,.33),(0,.34)],'cheese',(x,.10,.60),36); lathe([(.36,.32),(.45,.36),(.50,.32),(.49,.31),(.43,.33)],'linen',(x,.10,.60),40,wob=.12)
        g=Grp(x,.10,1.0); g.__enter__(); lathe([(0,0),(.37,0),(.37,.10),(0,.12)],'oak',(x,.10,.95),32); boxes([(x,.10,1.05,.70,.14,.08)],'iron',.012); g.__exit__(); w=Grp(x,.10,1.0); w.__enter__(); cyl(x,.10,1.08,.065,1.35,'steel',16); tube([(x+C(a)*.070,.10+S(a)*.070,1.14+1.22*a/(TAU*12)) for a in np.linspace(0,TAU*12,150)],.016,'steel',5,False); boxes([(x,.10,2.38,.90,.085,.075)],'iron',.012); [blob((x+e*.45,.10,2.42),.075,'ered',0,1,2) for e in(-1,1)]; lathe([(0,0),(.10,0),(.10,.12),(0,.14)],'brass',(x,.10,2.36),16); w.__exit__(); cyl(x,.10,1.86,.13,.12,'brass',20); Q.append((g,w,i))
    boxes([(0,.26,1.88,2.3,.55,.10)],'iron',.02)
    with rigid(-.86):
        tube([(0,-.92,.62),(0,-1.08,.60),(0,-1.12,.46)],.05,'copperp',10); lathe([(0,0),(.19,0),(.23,.30),(.21,.30),(.18,.12),(0,.12)],'steel',(0,-1.14,.02),24); disc(0,-1.14,.258,.205,'skim',24,3); D_=Grp(0,-1.13,.44); D_.__enter__(); blob((0,-1.13,.44),(.028,.028,.04),'skim',0,1,2); D_.__exit__()
    planks(0,1.12,.10,2.6,.42,.06,2,'pale'); planks(0,1.12,.95,2.6,.42,.06,2,'pale'); boxes([(e*1.24,1.12,0,.10,.44,1.05) for e in(-1,1)],'oak',.012); [lathe([(0,0),(.21,0),(.235,.03),(.235,.15),(.21,.18),(0,.18)],m,(x,1.12,z),28) for x,z,m in((-.85,1.02,'rind'),(-.32,1.02,'cheese'),(.24,1.02,'rind'),(.24,1.20,'cheese'),(.86,1.02,'rind'))]; cyl(1.14,.30,1.2,.055,.30,'steel',14,axis=(1,0,0)); boxes([(1.16,.40,1.14,.14,.24,.12)],'iron',.01); P_=pulley(1.38,.30,1.2,.32)
    with rigid(-.76):
        lathe([(0,0),(.22,0),(.24,.03),(.24,.17),(.22,.20),(0,.20)],'rind',(-.98,-1.10,.0),28); crateof(.98,-1.12,0,.36,loose('salt',14,.12,.06),.18)
    def at(t):
        for g,w,i in Q: u=(t+.5*i)%1; d=.10*(smooth(u/.35)*(1-smooth((u-.60)/.35))); g.set((0,0,.10-d)); w.set((0,0,.10-d),(0,0,-d/.10*TAU))
        P_.set(r=(t*TAU,0,0))
        drip(D_,saw(t,3),4.4/3,.265)
    return at
def orchard_skin(g):
    # Neutral values carry the recipe tint. The stem and marks stay darker than the cheek.
    # Keep the ridges below white even in the untinted pass that the game multiplies.
    f=g.add(g.mul(g.noise(23,4),.24),g.mul(g.a,.44))
    cheek=g.mix(g.ramp(f,[(.21,0.),(.54,1.)]),(.043,)*3,(.44,)*3)
    cheek=g.mix(g.mul(g.ao(.07),.72),cheek,(.016,)*3)
    dots=g.ramp(g.voro(47),[(.075,.66),(.143,0.)])
    g.bsdf(Base_Color=g.mix(dots,cheek,(.95,)*3),Roughness=.30,Coat_Weight=.23,Normal=g.bump(g.noise(56),.44,.003))
SPEC['orchard-skin']=orchard_skin
def orchard_fruit(p,s):
    x,y,z=p
    a=x*23+y*54
    q=s*(.98+.12*C(a))
    blob(p,(s,s*.963,q),'orchard-skin',.042,1.5,4,
         al=lambda v:np.clip(.53+.34*v[:,0]+.27*v[:,2]+C(a)*.13,0,1),fn=bake.dent)
    tube([(x,y,z+q*.49),(x+.088*s*C(a),y,z+q*.97),(x+.34*s*C(a),y+.27*s*S(a),z+q*1.29)],
         [.082*s,.076*s,.065*s],'dark',6)

@machine(6,7,.7)
def orchard():
    H=2.25; yard(2.43,2.43,power=10,rough=.40); r=random.Random(4); P=[(r.uniform(-2.1,2.1),r.uniform(-2.1,2.1),.04) for _ in range(900)]; blades([p for p in P if abs(p[0])>.28],.17,.030,'grass',.8,3,3)
    for y in(-H,H): boxes([(0,y,z,4.6,.06,.10) for z in(.22,.46)],'pale',.012); posts([(x,y) for x in np.linspace(-H,H,6)],.66,.11,'oak',0,False)
    for x in(-H,H): boxes([(x,0,z,.06,4.6,.10) for z in(.22,.46)],'pale',.012); posts([(x,y) for y in np.linspace(-H,H,6)[1:-1]],.66,.11,'oak',0,False)
    # Stone ends hold water inside the fence. A brass-handled sluice sits across the back.
    boxes([(e*.20,y,.0,.13,.40,.13,r.uniform(-.05,.05)) for e in(-1,1) for y in np.linspace(-1.84,1.84,10)]+[(0,e*2.09,.0,.53,.12,.13) for e in(-1,1)],'stone',.024)
    boxes([(0,0,.03,.30,4.08,.044)],'water',.0)
    boxes([(0,1.55,.04,.46,.06,.31),(0,1.55,.35,.55,.13,.06)],'oak',.01)
    with rigid(1.55):
        tube([(-.11,1.55,.38),(-.11,1.55,.52),(.11,1.55,.52),(.11,1.55,.38)],.022,'brass',8,False)
    T=[]
    for i,(x,y) in enumerate(((-1.18,1.15),(1.15,1.20),(-1.12,-.98),(1.20,-1.02))):
        with rigid(y):
            lathe([(0,.05),(.40,.05),(.46,.02),(.52,0),(.40,.0)],'compost',(x,y,.02),28,wob=.2); top=treewood(x,y,1.75,.085,i+3); tube([(x+.26,y-.05,0),(x+.20,y-.05,1.0)],.030,'pale',8); ring((x+.10,y-.03,.78),.13,.02,'rope',n=18,k=5); g=Grp(x,y,1.1); g.__enter__(); s=i*7+2; crown((top[0],top[1],1.72),(.86,.90,.61),1500,'leaf',.125,s,.8,.50); crown((top[0]+.1,top[1]-.1,1.98),(.52,.54,.36),420,'leafy',.11,s+1,.8,.55)
            K.tinting=True; q=random.Random(i); [orchard_fruit((top[0]+C(a)*.82*C(b),top[1]+S(a)*.86*C(b)-.05,1.74+S(b)*.56),q.uniform(.082,.108)) for a,b in((-PI/2+q.uniform(-1.6,1.6),q.uniform(-.1,1.25)) for _ in range(17))]; K.tinting=False; g.__exit__(); T.append((g,i))
    K.tinting=True
    for x,y in ((-1.5,-1.45),(-.72,-1.5),(1.62,-1.5),(.8,-1.42),(.72,.7),(-.62,.65),(1.62,.75)):
        with rigid(y): orchard_fruit((x,y,.10),.085)
    with rigid(-1.88):
        for a,q in ((0,.0),(.3,.15),(1.4,.15),(2.5,.15),(3.6,.15),(4.7,.15),(5.6,.15)):
            orchard_fruit((.62+C(a)*q,-1.88+S(a)*q*.8,.37+.05*(q<.1)),.085)
        K.tinting=False
        lathe([(0,0),(.20,0),(.29,.30),(.27,.30),(.2,.22),(0,.22)],'rope',(.62,-1.88,.03),24)
        for a in np.arange(12)*TAU/12:
            tube([(.62+C(a)*q,-1.88+S(a)*q,z) for q,z in ((.20,.04),(.29,.32))],.011,'oak',5,False)
        for z,q in ((.12,.24),(.32,.29)): ring((.62,-1.88,z),q,.02,'pale',n=26,k=6)
    # Both rails and the rungs use the same slope and are seated on the soil.
    with rigid(-1.28):
        boxes([(-1.78+e*.16,-1.28,.02,.05,.06,1.45,0,-.38) for e in(-1,1)],'pale',.01)
        boxes([(-1.78,-1.28+u*S(.38),.72+u*C(.38),.32,.05,.05) for u in np.linspace(-.61,.61,6)],'pale',.008)
    def at(t): [g.set(r=(.022*S(t*TAU+i*1.3),.030*S(t*TAU+i),0)) for g,i in T]
    return at
B['orchard']['c']=(.70,.035,.02)
@machine(4,4.6,.45)
def pastry_table():
    with ground():
        boxes([(sx*1.08,sy*.86,0,.18,.18,.66) for sx in(-1,1) for sy in(-1,1)]+[(0,e*.86,.18,2.1,.10,.12) for e in(-1,1)],'oak',.02); planks(0,0,.22,2.1,1.6,.05,5,'pale'); boxes([(0,0,.60,2.62,2.10,.10)],'oak',.02); boxes([(0,0,.70,2.70,2.18,.13)],'marble',.03)
    sack((-.60,-.35,.27),.27,'paper','flour'); sack((.05,-.42,.27),.26,'jute',None); crateof(.70,-.40,.27,.45,None,.22)
    with ground():
        r=random.Random(2); [bake.scatter((x,y,.834),a,b,n=620,k=.017) for x,y,a,b in((-.2,.05,.95,.62),(.95,-.55,.28,.22),(.8,.75,.3,.18))]; o=mesh([(x+.03*S(y*9),y+.03*S(x*8+1),.85+.010*S(x*5)) for x in np.linspace(-1.02,.62,14) for y in np.linspace(-.52,.55,10)],[(i*10+j,i*10+10+j,i*10+11+j,i*10+j+1) for i in range(13) for j in range(9)],'dough',0,180); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.035
        bake.scatter((-.47,.06,.86),.43,.39,n=445,k=.011)
        boxes([(-.12,e*.92,.83,2.3,.09,.07) for e in(-1,1)],'brass',.012); boxes([(x,e*.92,.83,.10,.15,.13) for e in(-1,1) for x in(-1.26,1.02)],'iron',.015); R0=.17; Y=Grp(0,0,.87+R0); Y.__enter__(); g=Grp(0,0,.87+R0); g.__enter__(); lathe([(0,-.70),(R0,-.70),(R0,.70),(0,.70)],'pale',(0,0,.87+R0),36,(0,1,0),.02); [lathe([(0,0),(.05,0),(.05,.10),(.075,.14),(.075,.32),(.05,.36),(0,.36)],'red',(0,e*.70,.87+R0),20,(0,e,0)) for e in(-1,1)]; boxes([(0,0,.87+2*R0-.004,.05,1.2,.008)],'milled',.0); boxes([(0,0,.866,.05,1.2,.008)],'dark',.0); g.__exit__(); boxes([(0,e*.92,.88,.20,.06,.24) for e in(-1,1)],'iron',.012); Y.__exit__()
    with rigid(-.08):
        [tart((x,y,.84),.155,False) if i%2==0 else lathe([(.13,0),(.17,0),(.20,.11),(.175,.11),(.14,.03),(0,.03),(0,0)],'steel',(x,y,.84),28) for i,(x,y) in enumerate(((.92,.30),(.92,-.08),(.92,-.46)))]; boxes([(1.05,.72,.84,.23,.26,.13),(.882,.715,.84,.058,.258,.124,.13)],'butter-cut',.008); bake.scatter((.949,.572,.843),.145,.038,'butter-cut',25,.013); C_=Grp(.55,-.78,.9); C_.__enter__(); ring((.62,-.74,.93),.09,.018,'brass',(1,.3,0),24,6); tube([(.62,-.74,.93),(.40,-.70,.96),(.20,-.68,.94)],[.02,.025,.03],'red',8); C_.__exit__(); C_.set((.48,-.12,0))
    # A toothed rack on the near slider drives the outside pinion at its pitch radius.
    P_=pulley(-.30,-1.61,.70,.26,(0,1,0))
    cyl(-.30,-1.70,.70,.045,.35,'steel',16,axis=(0,1,0))
    boxes([(-.30,-1.48,.53,.22,.15,.30)],'iron',.012)
    with ground(),Y:
        boxes([(-.10,-1.14,.96,1.38,.065,.062),(0,-1.04,.96,.10,.24,.07)],'steel',.008)
        boxes([(-.76+i*.068,-1.14,.938,.034,.05,.026) for i in range(20)],'brass',.004)
    def at(t): x=-.20+.62*S(t*TAU); Y.set((x,0,0)); g.set(r=(0,x/R0,0)); P_.set(r=(0,x/.26,0))
    return at
# ================================================================= phase 3
@machine(4,5,.55)
def sugar_boiler():
    flags(2.8,2.7,n=6); brickring(1.02,.06,.50,3,'brick',.20,0,-.05,.27,lambda a,f:abs((a-1.5*PI+PI)%TAU-PI)<.26 and f<.8); lathe([(0,.10),(.92,.10),(.92,.30),(0,.30)],'fire',(0,-.05,0),48); boxes([(0,-1.12,.08,.52,.10,.36)],'iron',.012); boxes([((i-2)*.095,-1.18,.12,.045,.03,.26) for i in range(5)],'ember',.004); [boxes([(C(a)*1.08,-.05+S(a)*1.08,.34,.10,.05,.14,a+PI/2)],'ember',.004) for a in np.arange(10)*TAU/10+.2]
    vessel(0,-.05,.58,[(.80,0),(1.10,.10),(1.22,.34),(1.27,.40)],.05,'copper',64); ring((0,-.05,.98),1.265,.035,'copperp',n=64,k=8); [tube([(e*1.25,-.30,.90),(e*1.45,-.24,.97),(e*1.45,.14,.97),(e*1.25,.20,.90)],.04,'brass',8) for e in(-1,1)]; bolts([(e*1.27,y,.93) for e in(-1,1) for y in(-.30,.20)],'brass',.03,(1,0,0)); K.tinting=True; disc(0,-.05,.86,1.18,'tintl',64,10,.03); K.tinting=False; lathe([(1.12,.885),(1.20,.885),(1.205,.93),(1.19,.93)],'sugar',(0,-.05,0),64,wob=.02)
    posts(((-1.26,1.16),(1.26,1.16)),2.05,.14,'wiron'); boxes([(0,1.16,1.95,2.7,.18,.16),(0,.55,1.97,.20,1.35,.12)],'wiron',.02); boxes([(0,-.05,1.86,.36,.36,.30)],'copperp',.03); gauge((.52,1.02,1.88),.15,(0,-1,.6)); G_=Grp(0,-.05,1.); G_.__enter__(); cyl(0,-.05,.80,.05,1.1,'steel',14); [boxes([(e*.55,-.05,.84,1.02,.05,.15,0,.25*e)],'pale',.012) for e in(-1,1)]; [boxes([(e*1.02,-.05,.84,.07,.18,.20)],'pale',.012) for e in(-1,1)]; gear((0,-.05,1.80),.30,18,.07,'brass',(0,0,1),4); G_.__exit__()
    P_=pulley(-.62,1.16,2.24,.30,(1,0,0)); cyl(-.82,1.16,2.24,.05,.40,'steel',16,axis=(1,0,0)); boxes([(-.78,1.16,2.08,.10,.10,.20),(-.46,1.16,2.08,.10,.10,.20)],'iron',.01); BB=[]; r=random.Random(5)
    K.tinting=True
    for i in range(11): a=r.random()*TAU; q=r.uniform(.25,1.0); x,y=C(a)*q,-.05+S(a)*q; g=Grp(x,y,.86); g.__enter__(); blob((x,y,.86),(.12,.12,.09),'tintl',.02,1,3); g.__exit__(); BB.append((g,r.random(),r.uniform(.6,1.2)))
    K.tinting=False
    crateof(1.05,-1.22,.05,.40,loose('sugar',12,.12,.07),.2); sack((-1.10,-1.18,.04),.27,'linen','sugar'); lathe([(0,0),(.09,0),(.13,.06),(.13,.10),(0,.05)],'copperp',(1.30,.62,.70),16)
    def at(t):
        G_.set(r=(0,0,t*TAU/2)); P_.set(r=(t*TAU,0,0))
        for g,o,s in BB: u=(t*2+o)%1; k=smooth(u/.8) if u<.86 else 0.02; g.set(sc=max(.02,s*k))
    return at
SPEC['tintl']=lambda g:liquid(g,(.52,.52,.52),(.86,.86,.86),.06,.8,.10)
B['sugar-boiler']['c']=(.90,.40,.05)
def pane(g,c,al):
    """Thin, two-sided greenhouse glass. Condensation catches the light close to the frame."""
    facing=g.n('ShaderNodeLayerWeight',{'Blend':.5}).outputs['Facing']
    grain=g.noise(12,4,.6,g.map((1.,.55,1.3)))
    mist=g.mul(g.ao(.12),g.ramp(grain,[(.22,.02),(.75,.18)]))
    amount=g.add(g.ramp(facing,[(.05,al),(.95,al+.25)]),mist)
    clear=g.n('ShaderNodeBsdfTransparent')
    frost=g.n('ShaderNodeBsdfDiffuse',{'Color':g.mix(grain,sc_(c,.78),c)})
    mix=g.n('ShaderNodeMixShader')
    g.set(mix.inputs[0],amount)
    g.t.links.new(clear.outputs[0],mix.inputs[1])
    g.t.links.new(frost.outputs[0],mix.inputs[2])
    g.t.links.new(mix.outputs[0],g.out.inputs[0])
SPEC['glassa']=lambda g:pane(g,(.42,.65,.61),.14)
SPEC['glassb']=lambda g:pane(g,(.17,.32,.39),.21)
SPEC['glassf']=lambda g:pane(g,(.50,.64,.63),.13)
SPEC['glassmist']=lambda g:pane(g,(.65,.78,.80),.35)
SPEC['earthl']=lambda g:soil(g,(.27,.165,.09))
@machine(6,7.4,1.0)
def glasshouse():
    W,YF,YB=2.05,-2.1,2.15; zs,zr=1.42,2.95; top=lambda x:zs+(zr-zs)*(1-abs(x)/W); r=random.Random(6)
    brickwall(-W,YF,W,YF,0,.42,3,'fbrick',.18,.30,lambda f,h:abs(f-.5)<.10); brickwall(-W,YB,W,YB,0,.42,3,'fbrick',.18,.30); [brickwall(e*W,YF,e*W,YB,0,.42,3,'fbrick',.18,.30) for e in(-1,1)]; boxes([(0,(YF+YB)/2,0,2*W-.1,YB-YF-.1,.05)],'earthl',.0); boxes([(0,YF+.25+.42*i,.05,.62,.38,.04,r.uniform(-.03,.03)) for i in range(10)],'stone',.02)
    X=np.linspace(-W,W,7); Y=np.linspace(YF,YB,6)
    for x in X:                                                                              # gables: thin bars up to the roof
        for y in(YF,YB):
            if not(y==YF and abs(x)<.1): tube([(x,y,.42),(x,y,top(x))],.026,'wiron',6,False)
    for e in(-1,1):
        for y in Y: tube([(e*W,y,.42),(e*W,y,zs),(0,y,zr)],.028 if y not in(YF,YB) else .07,'wiron',8,False)
        for f in(.36,.70): tube([(e*W*f,YF,top(W*f)),(e*W*f,YB,top(W*f))],.022,'wiron',6,False)
        tube([(e*W,YF-.10,zs),(e*W,YB+.06,zs)],.070,'wiron',8,False); tube([(e*W,YF,.44),(e*W,YB,.44)],.050,'wiron',8,False); boxes([(e*W,y,.0,.17,.17,zs) for y in(YF,YB)],'wiron',.02); [tube([(e*(W+.05),y,zs+.02),(e*(W+.05),y,.10)],.035,'copperp',8,False) for y in(YF-.10,)]
        roof='glassa' if e<0 else 'glassb'
        for i in range(5):
            for f0,f1 in((0.,.36),(.36,.70),(.70,1.)):
                if i in(1,3) and f0==.36: continue
                j=r.uniform(-.010,.010); a,b=e*W*f0,e*W*f1; mesh([(a,Y[i],top(a)+j),(a,Y[i+1],top(a)+j),(b,Y[i+1],top(b)+j),(b,Y[i],top(b)+j)],[(0,1,2,3)],roof,0,180)
            mesh([(e*W,Y[i],.42),(e*W,Y[i+1],.42),(e*W,Y[i+1],zs),(e*W,Y[i],zs)],[(0,1,2,3)],roof,0,180)
    tube([(-W-.05,YF,1.42),(W+.05,YF,1.42)],.045,'wiron',8,False); [tube([(e*W,YF,.44),(e*.33,YF,.44)],.050,'wiron',8,False) for e in (-1,1)]; boxes([(0,(YF+YB)/2,zr-.02,.20,YB-YF+.30,.11)],'copperp',.03)
    for y in (YF-.08,YB+.08):
        with rigid(y): lathe([(0,0),(.07,0),(.11,.10),(.03,.24),(0,.36)],'copperp',(0,y,zr+.07),14)
    n=int((YB-YF)/.17); [boxes([(0,YF+.12+i*.17,zr+.08,.03,.05,.09)],'copperp',.008) for i in range(n)]
    for i in range(6):
        a,b=X[i],X[i+1]
        mesh([(a,YB,.42),(b,YB,.42),(b,YB,top(b)),(a,YB,top(a))],[(0,1,2,3)],'glassb',0,180)
        if i not in(2,3): mesh([(a,YF,.42),(b,YF,.42),(b,YF,1.42),(a,YF,1.42)],[(0,1,2,3)],'glassf',0,180)
        mesh([(a,YF,1.42),(b,YF,1.42),(b,YF,top(b)),(a,YF,top(a))],[(0,1,2,3)],'glassf',0,180)
    for z in (.44,zs):
        tube([(-W,YB,z),(W,YB,z)],.032,'wiron',8,False)
    for e in (-1,1):
        tube([(e*W,YB,zs),(0,YB,zr-.27)],.016,'copperp',8,False)
    [mesh([(e*W,YF-.01,.44),(e*(W-.75),YF-.01,.44),(e*W,YF-.01,1.15)],[(0,1,2)],'glassmist',0,180) for e in(-1,1)]                             # mist in the lower corners only
    for e in (-1,1):
        mesh([(e*.33,YF,.44),(e*W/3,YF,.44),(e*W/3,YF,1.42),(e*.33,YF,1.42)],[(0,1,2,3)],'glassf',0,180)
        boxes([(e*.33,YF-.03,.05,.08,.09,1.40)],'cream',.012)
        bolts([(e*W,YF-.09,z) for z in (.5,1.26,1.37)],'brass',.029,(0,-1,0))
    boxes([(0,YF-.03,1.42,.80,.10,.10)],'cream',.012)
    with rigid(YF-.05):
        DR=Grp(-.29,YF-.05,0); DR.__enter__(); boxes([(0,YF-.05,.08,.58,.05,.40),(0,YF-.05,1.30,.58,.05,.10),(-.26,YF-.05,.40,.07,.05,1.0),(.26,YF-.05,.40,.07,.05,1.0)],'green',.010); boxes([(0,YF-.05,.48,.46,.02,.82)],'glassf',.0); blob((.20,YF-.10,.72),.04,'brass',0,1,2); DR.__exit__(); DR.set(r=(0,0,-.55))
    T=[]
    for i,(x,y) in enumerate(((-1.08,1.32),(1.10,1.31),(-1.05,.05),(1.07,.02),(-1.11,-1.26),(1.07,-1.27))):
        with rigid(y):
            h=1.56 if y>0 else 1.42
            with Grp(x,y,.28) as g:
                tp=treewood(x,y,h,.065,i+9)
                leaves=crown((tp[0],tp[1],h*.98),(.68,.73,.42),350,'leaf' if i%2 else 'leafd',.24,i+3,.8,.45)
                # Train the outer branches under the sloping panes. Move whole leaves without flattening them.
                points=np.empty(len(leaves.data.vertices)*3,'f')
                leaves.data.vertices.foreach_get('co',points)
                v=points.reshape(-1,5,3)
                v[:,:,2]-=np.maximum(0,(v[:,:,2]-top(v[:,:,0])+.11).max(axis=1))[:,None]
                leaves.data.vertices.foreach_set('co',points)
                leaves.data.update()
                K.tinting=True
                for a,z in ((-1.6,h*.55),(-.4,h*.40),(-2.7,h*.34)):
                    blob((x+C(a)*.10,y+S(a)*.10-.05,z),(.095,.095,.18),'tint',.02,1,3,(.25*S(a),.25*C(a),0),fn=bake.pod)
                for a in (-2.7,-1.6,-.5,1.2):
                    u=tp[0]+C(a)*.44
                    blob((u,tp[1]+S(a)*.52,min(h*.98+.28,top(u)-.24)),(.105,.105,.19),'tint',.02,1,3,(.9*C(a),.9*S(a),0),fn=bake.pod)
                K.tinting=False
            T.append((g,i))
            lathe([(0,0),(.24,0),(.30,.26),(.26,.26)],'clay',(x,y,.04),22)
            disc(x,y,.28,.26,'soil',18,3)
    VV=[]
    for e in(-1,1):                                                                          # two vents on each side, open even at rest
        for i in(1,3):
            a,b=e*W*.36,e*W*.70
            z=top(a)+.035
            with Grp(a,0,z) as g:
                corners=[(a,Y[i],z),(a,Y[i+1],z),(b,Y[i+1],top(b)+.035),(b,Y[i],top(b)+.035)]
                mesh(corners,[(0,1,2,3)],'glassa' if e<0 else 'glassb',0,180)
                for j,p in enumerate(corners): tube([p,corners[(j+1)%4]],.030,'wiron',6,False)
            VV.append((g,e,i))
            for y in (Y[i]+.09,Y[i+1]-.16):
                cyl(a,y,z,.045,.07,'brass',12,axis=(0,1,0),bev=.005)
    with rigid(.9):
        cyl(W-.02,.9,.95,.04,.26,'iron',16,axis=(1,0,0))
        P_=pulley(W+.22,.9,.95,.34)
    with rigid(YF-.24):
        for x in (-1.55,-1.12,1.30):
            ring((x,YF-.24,.185),.17,.015,'clay',n=20,k=6)
            disc(x,YF-.24,.173,.143,'soil',18,3,.018)
            bot.bouquet((x,YF-.24,.166),.248,int(x*30),('orchid','spike','porcelain') if x>0 else ('scarlet','apricot','porcelain'))
            crown((x,YF-.24,.30),.18,60,'leaf',.09,int(x*9),1.,.4)
        lathe([(0,0),(.15,0),(.17,.22),(.14,.22),(.13,.05),(0,.05)],'steel',(.80,YF-.24,0),22)
        tube([(.95,YF-.24,.06),(1.08,YF-.28,.16),(1.14,YF-.30,.26)],.022,'steel',8)
        ring((.80,YF-.24,.26),.11,.012,'steel',(1,0,0),20,6)
    def at(t): o=.5-.5*C(t*TAU); [g.set(r=(0,-e*(.30+.34*o*(1 if i==1 else .6)),0)) for g,e,i in VV]; [g.set(r=(.02*S(t*TAU+i),.02*S(t*TAU+i*2),0)) for g,i in T]; P_.set(r=(t*TAU,0,0))
    return at
B['glasshouse']['c']=(.92,.32,.03)
@machine(4,5,.55)
def roaster():
    flags(2.82,2.75,n=6,seed=17)
    boxes([(0,.35,.0,2.6,1.75,.14)],'iron',.03); boxes([(e*1.16,.45,.12,.14,1.1,1.45) for e in(-1,1)],'wiron',.04); [ring((e*1.24,.45,1.22),.34,.04,'copperp',(e,0,0),36,8) for e in(-1,1)]; bolts([(e*1.24,.45+C(a)*.44,1.22+S(a)*.44) for e in(-1,1) for a in np.arange(6)*TAU/6],'brass',.03,(1,0,0)); boxes([(0,.45,.14,2.1,.62,.20)],'soot',.02); Z=1.22; RY=.45
    blobs([(x,RY-.30+.0*i,.44,.055,.05,.15) for i,x in enumerate(np.linspace(-.92,.92,11))]+[(x,RY+.12,.44,.055,.05,.14) for x in np.linspace(-.85,.85,10)],'gas',2,.05,fn=lambda V:np.c_[V[:,:2]*(1-.5*np.clip(V[:,2:3],0,1)),V[:,2]]); D_=Grp(0,RY,Z); D_.__enter__(); n=30
    V=[];F=[]
    for i in range(n):
        a0,a1=i*TAU/n,(i+.62)*TAU/n; b=len(V)
        for x in(-1.0,1.0):
            for a in(a0,a1): V+=[(x,RY+C(a)*.58,Z+S(a)*.58)]
        F+=[(b,b+1,b+3,b+2)]
    o=mesh(V,F,'steel',0,20); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.03; [ring((x,RY,Z),.585,.038,'steel',(1,0,0),48,8) for x in(-1.0,-.5,0,.5,1.0)]; [tube([(x,RY,Z),(x,RY+C(a)*.57,Z+S(a)*.57)],.03,'steel',6) for x in(-1.0,1.0) for a in np.arange(3)*TAU/3]; cyl(-1.25,RY,Z,.06,2.5,'steel',14,axis=(1,0,0)); D_.__exit__(); r=random.Random(3); K.tinting=True; bake.seeds([(r.uniform(-.92,.92),RY+C(a)*q,Z+S(a)*q,.075,.055,.045,r.random(),r.random(),r.random()*6) for a,q in((r.uniform(-2.7,-.2),r.uniform(.25,.52)) for _ in range(190))],'tint')
    TY=-.92; bake.seeds([(C(a)*q,TY+S(a)*q*.98,.60,.065,.048,.04,r.random(),0,r.random()*6) for a,q in((r.random()*TAU,r.random()**.5*.70) for _ in range(200))],'tint'); K.tinting=False; vessel(0,TY,.42,[(.70,0),(.80,.06),(.82,.22)],.04,'copperp'); cyl(0,TY,.05,.10,.4,'iron',14); [tube([(0,TY,.10),(C(a)*.45,TY+S(a)*.35,.03)],.05,'iron',8) for a in(.4,2.7,4.7)]; A=Grp(0,TY,.6); A.__enter__(); cyl(0,TY,.5,.06,.26,'brass',14); [boxes([(C(a)*.37,TY+S(a)*.37,.60,.66,.035,.09,a)],'steel',.008) for a in(0.,TAU/3,2*TAU/3)]; A.__exit__()
    boxes([(0,-.18,.70,.40,.42,.05,0,.75)],'steel',.01); lathe([(0,0),(.16,0),(.36,.36),(.33,.36),(.13,.04)],'copperp',(-.62,.95,1.75),26); boxes([(-.62,.95,1.55,.26,.26,.24)],'wiron',.02); lathe([(0,0),(.11,0),(.11,.75),(.18,.80),(.18,.84),(0,.92)],'soot',(.72,.98,1.40),20); cyl(1.20,RY,Z,.060,.25,'brass',18,axis=(1,0,0)); P_=pulley(1.40,RY,Z,.34); gauge((.62,-.10,1.0),.12,(0,-1,.5)); boxes([(.62,-.02,.14,.10,.10,.88)],'iron',.01); tube([(-.70,-.02,1.02),(-.70,-.36,.98)],.03,'red',8); sack((1.12,-1.10,0),.32,'jute','grainh') if 0 else sack((1.14,-1.08,0),.30,'jute',None); crateof(-1.12,-1.10,.06,.36,loose('bean',13,.10,.055),.21)
    return lambda t:(D_.set(r=(-t*TAU/3,0,0)),A.set(r=(0,0,t*TAU/3)),P_.set(r=(-t*TAU,0,0)))
B['roaster']['c']=(.16,.055,.025)
@machine(4,4.8,.45)
def conche():
    bolts([(C(a)*1.30,S(a)*1.30,.82) for a in np.arange(18)*TAU/18],'brass',.024)
    [ring((0,0,z),r,.019,'copperp',n=64) for z,r in ((.18,1.12),(.40,1.13),(.62,1.27))]
    flags(2.75,2.65,'x',6); lathe([(0,.05),(1.05,.05),(1.12,.12),(1.12,.42),(1.24,.52),(0,.52)],'granite',(0,0,0),64); vessel(0,0,.50,[(1.12,0),(1.26,.10),(1.30,.34),(1.34,.38)],.06,'copperp',64); ring((0,0,.88),1.33,.032,'brass',n=64,k=8); n=72;R_=12; V=[(0,0,.70)]
    for j in range(1,R_+1):
        for i in range(n): a=i*TAU/n; q=1.22*j/R_; V.append((C(a)*q,S(a)*q,.70))
    F=[(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+(j-1)*n+i,1+j*n+i,1+j*n+(i+1)%n,1+(j-1)*n+(i+1)%n) for j in range(1,R_) for i in range(n)]; o=mesh(V,F,'chocm',0,180); V=np.array(V); an,qr=np.arctan2(V[:,1],V[:,0]),np.hypot(V[:,0],V[:,1]); T=Grp(0,0,.9); T.__enter__(); cyl(0,0,.62,.13,.85,'steel',20); lathe([(0,0),(.24,0),(.24,.10),(.12,.22),(0,.24)],'brass',(0,0,1.44),26); boxes([(0,0,1.22,2.1,.20,.14)],'iron',.025); X=[]
    for e in(-1,1):
        boxes([(e*1.02,0,.90,.10,.18,.42)],'iron',.02); g=Grp(e*.62,0,1.0); g.__enter__(); lathe([(0,-.30),(.33,-.30),(.36,-.26),(.36,.26),(.33,.30),(0,.30)],'granite',(e*.62,0,1.0),44,(1,0,0)); ring((e*.62,0,1.0),.362,.0,'choc',(1,0,0),8,4) if 0 else lathe([(.361,-.20),(.366,-.14),(.366,.12),(.361,.18)],'choc',(e*.62,0,1.0),44,(1,0,0),wob=.04); lathe([(0,.30),(.10,.30),(.10,.36),(0,.36)],'brass',(e*.62,0,1.0),18,(e,0,0)); [boxes([(e*.62+e*.305,C(a)*.20,1.0+S(a)*.20-.012,.012,.18,.024,0,a)],'stone',.002) for a in np.arange(5)*TAU/5]; g.__exit__(); X.append((g,e))
    tube([(.0,-.10,1.28),(.0,-.75,1.18),(.0,-1.0,.92),(.0,-1.02,.74)],[.035,.035,.03],'steel',8); boxes([(0,-1.02,.70,.30,.05,.16)],'pale',.01); T.__exit__()
    lathe([(0,0),(.10,0),(.13,.03),(.10,.05)],'copperp',(1.30,-.30,.86),16,(1,-.2,-.4)); tube([(1.32,-.32,.84),(1.41,-.35,.74),(1.42,-.36,.56)],.055,'copperp',12); cyl(1.42,-.36,.53,.076,.08,'iron',16); ring((1.42,-.36,.67),.058,.018,'brass'); tube([(1.41,-.36,.72),(1.41,-.36,.94),(1.41,-.55,.99)],.027,'brass',10); blob((1.41,-.55,.99),.05,'ered',0,1,2); tube([(-.72,-.85,.38),(-.95,-1.16,.38),(-.95,-1.16,.48)],.036,'copperp',10); gauge((-.95,-1.16,.48),.16,(0,-1,.55)); posts(((-1.24,1.14),),1.75,.15,'wiron'); boxes([(-.62,.62,1.62,.12,1.45,.12,-.86)],'wiron',.02) if 0 else tube([(-1.24,1.14,1.68),(-.5,.45,1.78),(0,0,1.76)],.07,'wiron',10); cyl(0,0,1.62,.08,.16,'brass',16); cyl(-1.24,1.14,1.62,.065,.40,'steel',18); ring((-1.24,1.14,1.76),.08,.025,'brass'); P_=pulley(-1.24,1.14,1.92,.30,(0,0,1)); sack((1.12,1.05,.05),.34,'jute','bean'); sack((1.14,-1.14,.05),.26,'linen','sugar'); choco((-1.12,-1.18,.08),.17,0); choco((-.90,-1.26,.08),.15,1)
    def at(t):
        a=t*TAU; T.set(r=(0,0,a)); W=V.copy(); [g.set(r=(-a*2*e,0,0)) for g,e in X]; z=np.zeros(len(V))
        for e in(0,PI): d=(an-a-e-PI/2*0+PI)%TAU-PI; b=np.exp(-((qr-.62)/.34)**2); z+=b*(-.055*np.exp(-(d/.22)**2)+.090*np.exp(-((d-.55)/.20)**2)+.035*np.exp(-((d+.55)/.35)**2))
        d=(an-a+PI/2+PI)%TAU-PI; z+=np.exp(-((qr-1.0)/.12)**2)*.05*np.exp(-((d-.22)/.14)**2); z+=.016*np.sin(3*an-a*3+qr*7)*(qr<1.15); W[:,2]+=z; o.data.vertices.foreach_set('co',W.astype('f').ravel()); o.data.update(); P_.set(r=(0,0,a))
    return at
@machine(4,4.8,.50)
def chocolatier():
    with ground():
        boxes([(sx*1.12,sy*.84,0,.14,.14,.62) for sx in(-1,1) for sy in(-1,1)],'wiron',.02); boxes([(0,0,.58,2.66,2.0,.09)],'marble',.025)
    boxes([(0,e*.42,.67,2.5,.07,.20) for e in(-1,1)],'steel',.015); boxes([(0,0,.67,2.3,.74,.05)],'copperp',.012); disc(0,0,.735,.34,'chocm',30,5); boxes([(0,0,.70,.60,.72,.045)],'chocm',.01); planks(0,0,.16,2.2,1.6,.05,5,'pale'); crateof(-.6,-.35,.22,.5,None,.25); crateof(.15,-.35,.22,.5,None,.25)
    [cyl(e*1.16,-.40,.86,.06,.80,'steel',14,axis=(0,1,0)) for e in(-1,1)]; W_=Grp(0,0,.9); W_.__enter__(); N=27; sp=2.6/N; [tube([(-1.3+sp*i,-.38,.915),(-1.3+sp*i,.38,.915)],.012,'steel',5,False) for i in range(N)]; W_.__exit__(); [tube([(-1.16,y,.915),(1.16,y,.915)],.014,'steel',5,False) for y in(-.36,0,.36)]
    M_=[]; sq=.52
    for i in range(6):
        for y in(-.19,.19):
            row=[]
            for c in(0,1): g=Grp(0,y,.925); g.__enter__(); choco((0,y,.925),.155,1 if not c else 0) if c else hazel((0,y,.922),.096,'nut',(.67,.2,0),False); g.__exit__(); row.append(g)
            M_.append((row,i))
    boxes([(e*1.10,0,.90,.46,.92,.40) for e in(-1,1)],'ecream',.05); boxes([(e*.865,0,.92,.02,.70,.24) for e in(-1,1)],'hole',.0); boxes([(e*1.10,0,1.30,.30,.70,.05) for e in(-1,1)],'copperp',.02); bolts([(e*1.10+q*.16,-.47,1.18) for e in(-1,1) for q in(-1,1)],'brass',.03,(0,-1,0))
    boxes([(0,.62,.67,.16,.14,1.30)],'wiron',.02); vessel(0,.10,1.52,[(.10,0),(.34,.10),(.40,.36),(.43,.40)],.04,'copperp',40); disc(0,.10,1.80,.37,'chocm',32,5,.03); boxes([(0,.0,1.42,.12,.84,.12)],'copperp',.015); boxes([(0,.42,1.62,.12,.42,.10)],'wiron',.012); CU=Grp(0,0,1.42); CU.__enter__(); nn=22; VV=[(.018*S(y*30),y,z) for z in(1.43,1.2,1.0,.76) for y in np.linspace(-.35,.35,nn)]; cu=mesh(VV,[(k*nn+j,k*nn+j+1,(k+1)*nn+j+1,(k+1)*nn+j) for k in range(3) for j in range(nn-1)],'choc',0,180); m=cu.modifiers.new('s','SOLIDIFY'); m.thickness=.035; CU.__exit__(); VV=np.array(VV)
    with rigid(-.76):
        chocbox((-.62,-.76,.67),.30,True); chocbox((.10,-.78,.67),.28,False); boxes([(.80,-.76,.67,.42,.30,.03)],'paper',.004); [choco((.66+.14*i,-.80+.10*(i%2),.70),.075,i%3) for i in range(3)]
    with rigid(.74):
        boxes([(-.72,.74,.67,.36,.30,.18),(-.70,.74,.85,.34,.28,.16,.1)],'cream2',.01); boxes([(-.72,.74,.665,.05,.31,.19)],'ribbon',.002); boxes([(.72,.72,.67+.09*i,.44,.30,.05,.05*i) for i in range(4)],'copper',.012)
    P_=pulley(1.42,.55,1.05,.28); tube([(1.43,.55,1.05),(1.12,.52,1.12)],.03,'steel',8)
    def at(t):
        W_.set(((t*9*sp)%sp,0,0))
        for row,i in M_:
            x=-1.30+((i/6+t/3*1.)%1)*2.60; c=x>0; [g.set((x,0,0)) for g in row]; row[0].hide(c or x<-1.06); row[1].hide(not c or x>1.06)
        q=VV.copy(); q[:,0]+=.012*np.sin(q[:,1]*18+t*TAU*2+q[:,2]*5); cu.data.vertices.foreach_set('co',q.astype('f').ravel()); cu.data.update(); P_.set(r=(t*TAU,0,0))
    return at
def shaft(x,y,w,d,deep):
    """a hole in the ground with a stone rim. the ground round it hides what is below"""
    if 'mask' not in K.mats:
        m=bpy.data.materials.new('mask'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); a=nt.nodes.new('ShaderNodeHoldout'); b=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(a.outputs[0],b.inputs[0]); K.mats['mask']=m
    # Keep the invisible cutting plane and underground walls out of the icon camera bounds.
    buried=len(K.objs)
    b=6.; q=[(x-w/2,y-d/2),(x+w/2,y-d/2),(x+w/2,y+d/2),(x-w/2,y+d/2)]; o=mesh([(u,v,-.004) for u,v in((x-b,y-b),(x+b,y-b),(x+b,y+b),(x-b,y+b))]+[(u,v,-.004) for u,v in q],[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],'mask',0,180); o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False
    boxes([(x,y+d/2+.04,-deep,w+.1,.08,deep),(x-w/2-.04,y,-deep,.08,d,deep),(x+w/2+.04,y,-deep,.08,d,deep)],'stone',.01); boxes([(x,y,-deep-.05,w+.1,d+.1,.05)],'hole',.0)
    for obj in K.objs[buried:]: obj['omit_from_fit']=True
    boxes([(x,y+e*(d/2+.05),.0,w+.22,.12,.09) for e in(-1,1)]+[(x+e*(w/2+.05),y,.0,.12,d+.2,.09) for e in(-1,1)],'granite',.02)
def store(red):
    # The loading hatch needs a real opening between paved strips.
    for x,y,w,d,n in ((0,.30,3.75,3.10,7),(-1.17,-1.59,1.41,.68,3),(1.17,-1.59,1.41,.68,3)):
        with Grp() as paving: flags(w,d,n=n,h=.05)
        paving.set((x,y,0))
    W,D_=1.62,1.35; H=1.55; brickwall(-W,-D_+.25,W,-D_+.25,.05,H,9,'brick',.14,.28,lambda f,h:abs(f-.5)<.17 and h<.78); [brickwall(e*W,-D_+.25,e*W,D_+.1,.05,H,9,'brick',.14,.28) for e in(-1,1)]; boxes([(0,.2,.05,2*W-.1,2*D_-.4,H-.05)],'hole',.0)
    boxes([(0,-D_+.20,.05,1.08,.10,1.26)],'ered' if red else 'doorg',.02); boxes([(e*.27,-D_+.13,.15,.42,.03,z1) for e in(-1,1) for z1 in(1.02,)],'red' if red else 'green',.012); boxes([(e*.60,-D_+.17,.05,.14,.16,1.38) for e in(-1,1)]+[(0,-D_+.17,1.33,1.38,.18,.16)],'cream',.015); bolts([(e*.10,-D_+.11,.62) for e in(-1,1)],'brass',.05,(0,-1,0))
    boxes([(e*.43,-D_+.105,z,.18,.035,.045) for e in (-1,1) for z in (.25,1.01)],'iron',.006)
    bolts([(e*.37,-D_+.09,z) for e in (-1,1) for z in (.27,1.03)],'brass',.018,(0,-1,0))
    return W,D_,H

def shop_lamp(x,y,z):
    with rigid(y):
        lathe([(0,0),(.05,0),(.10,.045),(.107,.19),(.085,.225),(0,.225)],'lampg',(x,y,z),16)
        lathe([(0,.20),(.13,.20),(.13,.225),(.055,.278),(0,.278)],'copperp',(x,y,z),16)
        ring((x,y,z+.042),.103,.014,'iron',n=16,k=5)
        boxes([(x,y+.10,z+.26,.054,.25,.045)]+[(x+e*.097,y,z+.04,.022,.025,.17) for e in (-1,1)],'iron',.006)

def shop_roof(x,y,z,ridge,front,back):
    """Layered brick stack, copper flashings and joint straps on the ridge."""
    with rigid(y):
        boxes([(x,y,z,.32,.32,.91)],'mortar',.006)
        boxes([(x+e*.087,y,z+.01+j*.15,.165,.36,.14) if j%2 else (x,y+e*.087,z+.01+j*.15,.36,.165,.14)
               for j in range(6) for e in (-1,1)],'brick',.008)
        boxes([(x,y,z+.91,.43,.43,.09)],'fbrick',.02)
        boxes([(x,y,z+.25,.42,.42,.05,0,0,math.copysign(.65,x))],'copperp',.008)
    boxes([(0,y0,ridge+.055,.204,.055,.112) for y0 in np.linspace(front,back,6)],'copperp',.01)
    bolts([(0,y0,ridge+.164) for y0 in np.linspace(front,back,6)],'brass',.017)

def shop_drive(w):
    with rigid(.45):
        cyl(w-.045,.45,.95,.048,.265,'iron',16,axis=(1,0,0))
        return pulley(w+.18,.45,.95,.36)
SPEC['doorg']=lambda g:enamel(g,(.03,.13,.11))
@machine(5,6.4,.80)
def import_store():
    W,D_,H=store(False); RZ=H+1.30; YF=-D_+.25; n=9
    for j in range(n):                                                                       # brick gable, narrower with every course
        z=H+.02+(RZ-H-.05)*j/n; hw=(W-.02)*(1-(j+.35)/n); q=[-hw,hw]
        if j in(2,3,4,5): brickwall(-hw,YF,-.36,YF,z,(RZ-H)/n+.01,1,'brick',.14,.28) if hw>.5 else None; brickwall(.36,YF,hw,YF,z,(RZ-H)/n+.01,1,'brick',.14,.28) if hw>.5 else None
        else: brickwall(-hw,YF,hw,YF,z,(RZ-H)/n+.01,1,'brick',.14,.28)
    boxes([(0,YF+.36,H+.30,.70,.04,.62)],'hole',.0); boxes([(e*.37,YF-.08,H+.26,.09,.08,.70) for e in(-1,1)]+[(0,YF-.08,H+.92,.86,.10,.10),(0,YF-.12,H+.22,.86,.18,.08)],'cream',.012); straw(26,0,YF-.02,.5,.08,H+.30,6,.16)
    for e in(-1,1): roofside(e*.02,RZ+.08,e*(W+.20),H-.06,YF-.20,D_+.24,8,11,'slate' if e<0 else 'slated'); boxes([(e*(W+.2)/2,YF-.22,(RZ+H)/2-.10,math.hypot(W+.2,RZ-H+.14),.06,.14,0,0,e*math.atan2(RZ-H+.14,W+.2))],'cream',.012)
    boxes([(0,.12,RZ+.07,.17,D_*2+.2,.08)],'copperp',.02)
    shop_roof(-.95,.55,H+.55,RZ,YF-.07,1.46)
    with rigid(.55): boxes([(-.95,.55,H+1.55,.22,.22,.02)],'soot',.0)
    a0=math.atan2(RZ-H+.14,W+.2); boxes([(.86,.30,RZ-.60,.62,.66,.09,0,0,a0)],'cream',.015); boxes([(.875,.30,RZ-.555,.50,.54,.07,0,0,a0)],'pane',.01)
    boxes([(.90,.30,RZ-.51,.032,.55,.032,0,0,a0),(.90,.30,RZ-.51,.51,.035,.032,0,0,a0)],'copperp',.005)
    # The travelling block follows the beam. Its hook, line and load share a plumb line through the hatch.
    hatch=-1.63
    shaft(0,hatch,.76,.55,1.10)
    boxes([(e*.56,hatch,.09,.30,.65,.045,0,0,-e*.30) for e in(-1,1)],'oak',.012)
    boxes([(e*.56,hatch+q,.135,.28,.05,.03,0,0,-e*.30) for e in(-1,1) for q in(-.2,.2)],'iron',.006)
    boxes([(0,-1.03,H+1.02,.13,1.36,.13)],'oak',.02)
    boxes([(0,-1.65,H+1.,.145,.05,.155)],'iron',.008)
    with rigid(hatch):
        radius=.122
        height=H+.90
        GR=pulley(0,hatch+radius,height,radius,(1,0,0),.10)
        with Grp() as block:
            boxes([(e*.074,hatch+radius,height-.04,.035,.09,.166) for e in (-1,1)],'iron',.008)
            cyl(-.11,hatch+radius,height,.03,.22,'brass',12,axis=(1,0,0))
        with Grp(0,hatch,height) as RP:
            tube([(0,hatch,height),(0,hatch,1.)],.018,'rope',6,False)
        with Grp(0,hatch,1.) as SK:
            sack((0,hatch,.62),.27,'jute',None)
        with Grp(0,hatch,1.) as HK:
            lathe([(0,0),(.05,.01),(.055,.06),(.03,.10),(0,.10)],'iron',(0,hatch,1.0),14)
            tube([(0,hatch,1.0),(.05,hatch,.95),(.03,hatch,.90),(-.03,hatch,.91)],.014,'iron',6)
    with rigid(-1.65):
        crateof(-1.20,-1.65,.05,.52,loose('cocoa',7,.15,.11,2,.7),.34,'pale',.12)
        crateof(1.22,-1.65,.05,.50,loose('nutshell',14,.15,.085,2),.34,'pale',-.1)
    with rigid(-1.38):
        sack((-1.66,-1.38,.05),.30,'jute','grainh')
        sack((1.68,-1.38,.05),.28,'jute',None)
    shop_lamp(.86,YF-.19,1.02)
    P_=shop_drive(W)
    boxes([(-1.12,-1.18,.88,.50,.05,.36)],'oak',.012)
    boxes([(-1.12,-1.21,.93,.40,.02,.26)],'slateb',.003)
    plate([[(-.12,-.05),(.04,-.05),(.04,-.11),(.15,0),(.04,.11),(.04,.05),(-.12,.05)]],.012,'linen',Matrix.Translation((-1.12,-1.23,1.06))@Matrix.Rotation(PI/2,4,'X'),.002)
    def at(t):
        up=smooth(t/.38)
        inn=smooth((t-.40)/.14)
        out=smooth((t-.60)/.12)
        dn=smooth((t-.72)/.26)
        y=1.56*(inn-out)
        # Descend out of sight before picking up the next load.
        z=-1.64+2.91*(up-dn)
        SK.set((0,y,z))
        SK.hide(t>.54)
        HK.set((0,y,z))
        block.set((0,y,0))
        RP.set((0,y,0),sc=(1,1,(height-1-z)/(height-1)))
        GR.set((0,y,0),(-z/radius,0,0))
        P_.set(r=(t*TAU*2,0,0))
    return at
# ================================================================= phase 4
@machine(5,6.6,.75)
def export_store():
    W,D_,H=1.62,1.35,1.45; YF=-D_+.69; RZ=H+1.22; n=9; flags(3.75,3.7,n=7,h=.05); door=lambda f,h:abs(f-.5)<.20 and h<.80
    brickwall(-W,YF,W,YF,.05,H,9,'fbrick',.14,.28,door); [brickwall(e*W,YF,e*W,D_+.29,.05,H,9,'fbrick',.14,.28) for e in(-1,1)]; boxes([(0,.63,.05,2*W-.1,1.98,H-.05)],'hole',.0)
    for j in range(n): z=H+.02+(RZ-H-.05)*j/n; hw=(W-.02)*(1-(j+.35)/n); brickwall(-hw,YF,hw,YF,z,(RZ-H)/n+.01,1,'fbrick',.14,.28)
    for e in(-1,1): roofside(e*.02,RZ+.08,e*(W+.20),H-.06,YF-.18,D_+.43,8,11,'roof' if e<0 else 'roofd'); boxes([(e*(W+.2)/2,YF-.20,(RZ+H)/2-.10,math.hypot(W+.2,RZ-H+.14),.06,.15,0,0,e*math.atan2(RZ-H+.14,W+.2))],'wiron',.012)
    boxes([(0,.47,RZ+.07,.18,2.64,.08)],'copperp',.02)
    shop_roof(.92,.88,H+.55,RZ,YF-.07,1.66)
    with rigid(.88):
        for q in (-.09,.09):
            lathe([(0,0),(.08,0),(.07,.16),(.055,.16),(.055,.04),(0,.04)],'clay',(.92+q,.88,H+1.55),16)
            ring((.92+q,.88,H+1.695),.069,.012,'clay',n=16,k=6)
    # the sign in the gable: a gold cake on green enamel
    with rigid(YF-.08):
        sign=H+.57
        lathe([(0,0),(.36,0),(.38,.03),(.36,.095),(0,.095)],'doorg',(0,YF-.065,sign),44,(0,-1,0))
        ring((0,YF-.16,sign),.365,.028,'gold',(0,1,0),44,8)
        boxes([(0,YF-.18,sign-.19+.13*i,.40-.11*i,.04,.115) for i in range(3)],'gold',.012)
        blob((0,YF-.19,sign+.235),(.045,.03,.044),'ered',0,1,2)
        bolts([(e*.285,YF-.155,sign) for e in (-1,1)],'brass',.018,(0,-1,0))
    boxes([(e*.66,YF-.10,.05,.13,.14,1.24) for e in(-1,1)]+[(0,YF-.10,1.22,1.46,.18,.13)],'wiron',.015)
    st=[]
    anchor=YF-.10
    with rigid(anchor):
        for i in range(7):
            x=-.51+.17*i
            with Grp(x,anchor,1.22) as g:
                boxes([(x,anchor,.54,.158,.016,.68)],'leather',.004)
            st.append((g,x))
    # awning, short and sagging between three ribs
    V=[];nx,ny=24,5; f=lambda x,q:(x,YF-.085-.39*q,1.62-.18*q-.055*S(q*PI)*abs(S(x*PI*1.0)))
    for i in range(nx):
        x0,x1=-1.05+2.1*i/nx,-1.05+2.1*(i+1)/nx; P=[f(x,j/ny) for j in range(ny+1) for x in(x0,x1)]; e=f(x0,1.),f(x1,1.); P+=[(x0,e[0][1]-.015,e[0][2]-.13-.03*(i%2)),(x1,e[1][1]-.015,e[1][2]-.13-.03*((i+1)%2))]; mesh(P,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(ny+1)],'cred' if (i//2)%2 else 'linen',0,60)
    [tube([(x,YF-.07,1.62),(x,YF-.28,1.53),(x,YF-.48,1.44)],.022,'iron',6) for x in(-1.05,0,1.05)]; [tube([(e*1.05,YF-.08,1.25),(e*1.05,YF-.47,1.44)],.018,'iron',6) for e in(-1,1)]
    # The rollers, goods and cart are one assembly in true depth. The raised end meets the door.
    with rigid(anchor):
        A=.23
        RY,RZ0=anchor-.59,.445
        CY=anchor-1.435
        boxes([(0,RY,RZ0-.105,1.,1.38,.05,0,A)],'oak',.015)
        boxes([(e*.49,RY,RZ0-.083,.06,1.38,.116,0,A) for e in(-1,1)],'iron',.012)
        for q in np.linspace(-.62,.62,9):
            cyl(-.49,RY+q*C(A),RZ0-.035+q*S(A),.035,.98,'steel',12,axis=(1,0,0),bev=.006)
        boxes([(e*.44,RY+q,.05,.08,.08,RZ0-.10+q*math.tan(A)) for e in (-1,1) for q in (-.5,.45)],'iron',.01)
        # Thin hoops, rope ties and a short canvas hood leave the upper ramp visible.
        boxes([(0,CY,.23,1.17,.67,.07)],'dark',.012)
        boxes([(e*.56,CY,.30,.06,.65,.29) for e in (-1,1)]+[(0,CY-.315,.30+.096*i,1.18,.06,.088) for i in range(3)],'green',.008)
        boxes([(e*.56,CY,.575,.09,.67,.05) for e in (-1,1)]+[(0,CY-.315,.575,1.23,.09,.05)],'oak',.009)
        boxes([(x,CY-.348,.245,.052,.026,.35) for x in (-.48,.48)],'iron',.004)
        bolts([(x,CY-.36,z) for x in (-.48,.48) for z in (.30,.53)],'brass',.018,(0,-1,0))
        def hoop(a,y,w=.594,h=.286):
            return (-C(a)*w,y,.60+S(a)*h)
        cv=[]
        n2=16
        for dy in (-.35,-.14,.07,.28):
            cv.extend(hoop(PI*i/n2,CY+dy,h=.286 if abs(dy)>.2 else .269) for i in range(n2+1))
        m_=n2+1
        mesh(cv,[(k*m_+i,k*m_+i+1,(k+1)*m_+i+1,(k+1)*m_+i) for k in range(3) for i in range(n2)]+[tuple(range(m_))],'linen',0,40).modifiers.new('s','SOLIDIFY').thickness=.018
        for dy in (-.35,-.035,.28):
            tube([hoop(PI*i/14,CY+dy,.606,.29 if abs(dy)>.2 else .27) for i in range(15)],.016,'oak' if abs(dy)>.2 else 'rope',7)
        cyl(-.70,CY,.269,.042,1.40,'iron',16,axis=(1,0,0))
        for e in (-1,1):
            x=e*.67
            ring((x,CY,.269),.24,.028,'oak',(1,0,0),36,8)
            ring((x,CY,.269),.26,.012,'iron',(1,0,0),36,6)
            for a in np.arange(8)*TAU/8: tube([(x,CY,.269),(x,CY+C(a)*.24,.269+S(a)*.24)],.015,'oak',6)
            lathe([(0,-.06),(.06,-.05),(.05,.06),(0,.07)],'brass',(x,CY,.269),14,(e,0,0))
        EC=[]
        for k in range(2):
            with Grp() as g:
                boxes([(0,0,0,.46,.38,.29)],'pale',.015)
                boxes([(sx*.21,sy*.18,0,.057,.046,.30) for sx in (-1,1) for sy in (-1,1)]+[(0,-.19,.12,.46,.032,.06)],'oak',.007)
                boxes([(0,0,.29,.465,.39,.032)],'oak',.008)
                lathe([(0,0),(.093,0),(.093,.01),(0,.01)],'ribbon',(0,-.02,.322),18)
            EC.append(g)
    with rigid(-1.36):
        crateof(-1.36,-1.36,.05,.56,None,.36,'pale',.1)
        for i,(x,y) in enumerate(((-.12,.1),(.13,.08),(0,-.12))): loaf((-1.36+x,-1.36+y,.26),.17,True,i,4)
        boxes([(1.36,-1.36,.05,.60,.55,.42,-.12),(1.38,-1.32,.47,.44,.42,.30,.2)],'pale',.02)
        boxes([(1.36,-1.36,z,.62,.57,.045,-.12) for z in (.09,.36)]+[(1.38,-1.32,.68,.46,.44,.04,.2)],'oak',.006)
    shop_lamp(-1.275,YF-.19,1.04)
    P_=shop_drive(W)
    def at(t):
        swing=0.
        for k,g in enumerate(EC):
            u=(t+k*.5)%1
            q=1.14-2.12*u
            y=RY+q*C(A)
            # As the crate tips forward, one bottom edge bears on the bed and the other on the rollers.
            bed=.301
            half=.203
            rise=RZ0+q*S(A)-bed
            slope=.5*math.tan(A)
            a=math.atan(slope)+math.asin(rise/(2*half*math.hypot(1,slope)))
            a=max(0.,min(A,a))
            z=bed+max(half*S(a),rise)
            g.set((0,y,z),(a,0,0))
            g.hide(u>.98)
            # Follow the upper leading edge, then let the flaps fall behind the departing box.
            edge=anchor-y+.195*C(a)+.322*S(a)
            drop=1.22-(z+.322*C(a)-.195*S(a))
            swing=max(swing,math.atan2(edge,drop)*smooth((y-anchor+.84)/.16))
        for g,x in st: g.set(r=(-swing*(1 if abs(x)<.30 else .06),0,0))
        P_.set(r=(t*TAU*2,0,0))
    return at
@machine(4,5.2,.55)
def hen_house():
    yard(1.57,.90,.01,-.69,'earthl',8,power=6,rough=.75); straw(170,0,-.8,2.8,1.3,.02,4,.12); posts([(x,y) for x in(-.78,.78) for y in(.10,1.22)],.50,.13,'oak',0,False); boxes([(0,.62,.46,1.95,1.42,.09)],'oak',.02); Z=.55; HW=.86; EZ,RZ=1.36,2.14; n=11; w=2*HW/n; r=random.Random(3)
    for i in range(n):
        x=-HW+w*(i+.5); h=EZ+(RZ-EZ)*(HW-abs(x))/HW-.04; door=abs(x+.16)<.24
        boxes([(x,0,1.24 if door else Z,w-.010,.07,h-(1.24 if door else Z))],'blue',.010)
    [fence(e*HW,0,e*HW,1.24,Z,.80,8,.07,'blue') for e in(-1,1)]; boxes([(0,.62,Z,2*HW-.15,1.1,.75)],'hole',.0); boxes([(e*HW,-.02,Z-.02,.11,.11,.84) for e in(-1,1)]+[(-.16+e*.27,-.045,Z,.08,.06,.72) for e in(-1,1)]+[(-.16,-.045,1.23,.64,.07,.09)],'cream',.012); boxes([(.54,-.045,.86,.28,.03,.30)],'pane',.006); boxes([(.54,-.055,.84,.36,.04,.045),(.54,-.055,1.15,.36,.04,.045),(.54,-.06,.86,.028,.03,.30)],'cream',.006)
    with rigid(-.045):
        lathe([(0,0),(.14,0),(.14,.02),(0,.02)],'hole',(0,-.045,1.62),24,(0,-1,0)); ring((0,-.065,1.62),.15,.025,'cream',(0,1,0),28,8)
    for e in(-1,1): roofside(e*.02,RZ+.05,e*(HW+.24),EZ-.20,-.20,1.36,6,8,'roof' if e<0 else 'roofd'); boxes([(e*(HW+.24)/2,-.22,(RZ+EZ-.15)/2-.08,math.hypot(HW+.24,RZ-EZ+.25),.05,.12,0,0,e*math.atan2(RZ-EZ+.25,HW+.24))],'cream',.010)
    boxes([(0,.58,RZ+.04,.14,1.60,.06)],'copper',.02); boxes([(1.10,.66,Z+.06,.44,.96,.36)],'blue',.02); boxes([(1.13,.66,Z+.44,.54,1.04,.05,0,0,.24)],'roofd',.012); boxes([(1.335,.66+q,Z+.12,.02,.24,.22) for q in(-.3,0,.3)],'cream',.006)
    with rigid(.62):
        cyl(-1.15,.62,.95,.044,.36,'iron',16,axis=(1,0,0))
        P_=pulley(-1.12,.62,.95,.28)
    boxes([(-.18,-.62,.24,.46,1.25,.05,0,.44)],'pale',.01); boxes([(-.18,-.62+q*C(.44),.285+q*S(.44),.46,.05,.04) for q in np.linspace(-.52,.52,7)],'oak',.006)
    with rigid(-1.12):
        [tube([(.74+C(a)*q*(1+.06*S(a*3+i)),-1.12+S(a)*q*(1+.06*C(a*2+i)),z+.02*S(a*4+i*2)) for a in np.arange(20)*TAU/20],.013,'straw',5,True,True) for i,(q,z) in enumerate((r.uniform(.21,.34),r.uniform(.03,.12)) for _ in range(34))]; blades([(.74+C(a)*q,-1.12+S(a)*q,.05) for a,q in((r.random()*TAU,r.uniform(.05,.36)) for _ in range(150))],.13,.024,'straw',2.4,5); blobs([(.68,-1.10,.12,.075,.095,.07,0,0,.4),(.82,-1.14,.12,.075,.095,.07,0,0,1.8),(.74,-1.02,.13,.075,.095,.07,0,0,2.8)],'egg',3,0)
    # Leave the west coupling clear even with its blind flange fitted.
    with rigid(-.31):
        lathe([(0,0),(.24,0),(.26,.06),(.22,.06),(.2,.03),(0,.03)],'steel',(-1.08,-.31,0),26); disc(-1.08,-.31,.045,.21,'water',20,3); lathe([(0,0),(.10,0),(.12,.22),(0,.30)],'steel',(-1.08,-.31,.04),18)
    blobs([(r.uniform(-1.2,.4),r.uniform(-1.4,-.9),.015,.022,.018,.012) for _ in range(60)],'wheat',1)
    A=[]
    for x,y,z,face,size,kind,seed,phase_ in ((-.83,-1.13,.02,-.5,1.35,0,1,0.),(.19,-1.24,.02,PI-.5,1.30,1,2,.37),(1.10,-.66,.02,PI+.9,1.35,2,3,.7),(-.18,-.36,.40,-1.22,1.15,0,5,.55)):
        with rigid(y): A.append((animals.hen(x,y,z,face,size,kind,seed),phase_))
    def at(t):
        for k,(g,o) in enumerate(A): u=(t+o)%1; p=max(0,S(u*TAU*3))**1.5 if u<.5 and k<3 else 0; g(p,.6*S((u-.5)*TAU*2)*(u>.5))
        P_.set(r=(t*TAU,0,0))
    return at
@machine(5,6.6,.85)
def stand_mixer():
    boxes([(0,.1,.0,3.3,3.2,.16)],'iron',.06); plate([rrect(3.1,3.0,.6)],.34,'emint',Matrix.Translation((0,.1,.14)),.07); plate([rrect(3.16,3.06,.62)],.05,'steel',Matrix.Translation((0,.1,.26)),.012); boxes([(0,1.18,.40,1.05,.80,2.05)],'emint',.22); boxes([(0,.76,.50,.62,.04,1.0)],'steel',.02); gauge((-.0,.72,1.25),.20,(0,-1,.25)); lathe([(0,0),(.07,0),(.07,.09),(0,.10)],'gold',(.18,.70,.82),16,(0,-1,0)); lathe([(0,0),(.07,0),(.07,.09),(0,.10)],'ered',(-.18,.70,.82),16,(0,-1,0))
    lathe([(0,0),(.52,0),(.64,.14),(.66,1.2),(.60,1.9),(.42,2.25),(0,2.32)],'emint',(0,1.62,2.72),48,(0,-1,-.02)); [ring((0,1.62-z,2.72-.02*z),q,.035,'steel',(0,-1,0),48,8) for z,q in((.32,.655),(1.62,.645))]; lathe([(0,0),(.24,0),(.24,.05),(.12,.10),(0,.10)],'gold',(0,-.70,2.68),30,(0,-1,-.02)); boxes([(e*.665,.55,2.68,.02,.90,.09) for e in(-1,1)],'gold',.006)
    bolts([(x,y,.478) for x in(-1.36,1.36) for y in(-1.18,-.4,.5,1.36)]+[(x,y,.478) for x in(-.7,.7) for y in(-1.30,1.50)],'brass',.030); boxes([(e*1.18,1.18,.475,.50,.52,.05) for e in(1,)],'steel',.012); boxes([(1.18,1.02+.085*i,.53,.38,.035,.012) for i in range(5)],'soot',.003); lathe([(1.30,0),(1.36,0),(1.36,.022),(1.30,.022)],'steel',(0,-.42,.475),64); lathe([(0,0),(1.29,0),(1.29,.012),(0,.012)],'iron',(0,-.42,.475),64)
    bolts([(C(b)*.668,1.62-z,2.72-.02*z+S(b)*.668) for z in(.24,.40,1.56,1.72) for b in np.linspace(.35,PI-.35,9)],'brass',.016,(0,0,1)); boxes([(0,1.62-.98,2.72+.655,.46,.52,.03)],'steel',.012); boxes([(0,1.62-.80-.085*i,2.72+.688,.32,.032,.012) for i in range(5)],'soot',.003); tube([(.42,1.55,3.20),(.62,1.30,3.10),(.72,1.20,2.50),(.62,1.30,1.60)],.035,'copperp',10)
    vessel(0,-.42,.42,[(.62,0),(.92,.14),(1.16,.62),(1.22,1.0),(1.27,1.03)],.05,'steel',64); ring((0,-.42,1.44),1.255,.035,'steel',n=64,k=8); n=136;R_=49; V=[(0,-.42,1.05)]+[(C(i*TAU/n)*1.10*j/R_,-.42+S(i*TAU/n)*1.10*j/R_,1.05) for j in range(1,R_+1) for i in range(n)]; F=[(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+(j-1)*n+i,1+j*n+i,1+j*n+(i+1)%n,1+(j-1)*n+(i+1)%n) for j in range(1,R_) for i in range(n)]; o=mesh(V,F,'beaten',0,180); V=np.array(V); tube([(1.22,-.30,1.25),(1.52,-.30,1.22),(1.52,-.55,1.05),(1.18,-.62,.95)],.045,'steel',10)
    HB=Grp(0,-.42,2.2); HB.__enter__(); lathe([(0,0),(.36,0),(.40,.10),(.40,.26),(0,.26)],'steel',(0,-.42,1.98),40); cyl(.40,-.42,1.91,.115,.205,'brass',24); ring((.40,-.42,1.94),.111,.012,'iron',n=24,k=6); HB.__exit__(); OR=.40; WK=Grp(0,-.42,2.0); WK.__enter__(); cyl(0,-.42,1.72,.075,.30,'steel',16); [tube([(C(a)*q,-.42+S(a)*q,z) for q,z in((.06,1.76),(.30,1.48),(.40,1.16),(.28,.86),(0,.78),(-.28,.86),(-.40,1.16),(-.30,1.48),(-.06,1.76))],.022,'steel',7) for a in np.arange(5)*PI/5]; WK.__exit__()
    P_=pulley(.74,1.45,1.0,.42); tube([(.55,1.45,1.0),(.95,1.45,1.0)],.05,'steel',10); sack((-1.35,-1.42,.02),.36,'paper','flour'); crateof(1.38,-1.42,.02,.52,loose('egg',10,.15,.085,3),.24); tube([(1.0,-1.20,1.44),(1.03,-1.24,1.30),(1.02,-1.23,1.10)],[.05,.04,.05],'creamy',8); boxes([(-1.42,.95,.48,.05,.05,.05)],'steel',.0) if 0 else lathe([(0,0),(.20,0),(.26,.30),(.24,.30),(.2,.25),(0,.25)],'ecream',(-1.18,1.05,.48),28); disc(-1.18,1.05,.72,.23,'creamf',20,3,.03)
    def at(t):
        a=t*TAU; x,y=C(a)*OR,S(a)*OR; WK.set((x,y,0),(0,0,-a*4)); HB.set(r=(0,0,a)); W=V.copy(); d=np.hypot(V[:,0]-x,V[:,1]+.42-y); q=np.hypot(V[:,0],V[:,1]+.42); an=np.arctan2(V[:,1]+.42,V[:,0]); W[:,2]+=(-.12*np.exp(-(d/.36)**2)+.10*np.exp(-((d-.50)/.12)**2)+.04*np.exp(-((d-.72)/.09)**2))*np.clip((1.10-q)/.25,0,1)+.075*(.5+.5*np.sin(q*24-an*2+a*2+.83*np.cos(an-a)))**3*np.clip(q*5,0,1)*np.clip((1.10-q)*8,0,1); o.data.vertices.foreach_set('co',W.astype('f').ravel()); o.data.update(); P_.set(r=(t*TAU*2,0,0))
    return at
@machine(6,6.6,.70)
def tunnel_oven():
    flags(4.83,3.50,n=9,seed=33)
    for e in (-1,1):
        boxes([(e*2.25,-1.91,.075,.065,.90,.065),(e*1.86,-1.91,.075,.065,.90,.065)],'iron',.008)
        planks(e*2.05,-2.03,.13,.61,.62,.06,4,'oak')
    crateof(2.05,-2.03,.19,.45,loose('crust',8,.13,.08),.22)
    bolts([(x,-1.55,.65) for x in(-1.90,-1.1,-.36,.36,1.10,1.90)],'brass',.022,(0,-1,0))
    boxes([(x,y,0,.26,.26,.36) for x in(-1.9,-.65,.65,1.9) for y in(-.95,1.35)],'iron',.02); boxes([(0,.2,.30,4.3,2.7,.16)],'iron',.03); boxes([(0,.35,.44,3.5,2.35,1.10)],'steel',.05); lathe([(1.175*C(a),1.175*S(a)*.62) for a in np.linspace(0,PI,2)],'steel') if 0 else None
    A=np.linspace(0,PI,19); V=[(x,.35+C(a)*1.19,1.50+S(a)*.72) for x in(-1.72,1.72) for a in A]; n=len(A); mesh(V,[(i,i+1,n+i+1,n+i) for i in range(n-1)]+[tuple(range(n)),tuple(n+i for i in range(n))],'emint',.0,40); [tube([(x,.35+C(a)*1.21,1.50+S(a)*.74) for a in A],.045,'steel',8) for x in(-1.72,-1.15,-.575,0,.575,1.15,1.72)]; bolts([(x,.35+C(a)*1.215,1.50+S(a)*.745) for x in(-1.43,-.86,-.29,.29,.86,1.43) for a in(2.35,)],'brass',.03,(0,-.7,.7)); boxes([(0,-.84,1.46,3.5,.08,.10)],'gold',.015)
    for x in np.linspace(-1.43,1.43,6): boxes([(x,-.86,.62,.44,.06,.78)],'iron',.02); boxes([(x,-.885,.68,.35,.03,.66)],'glow',.01); boxes([(x,-.90,.66,.03,.03,.70),(x,-.90,1.0,.36,.03,.03)],'iron',.003); boxes([(x,-1.0,.60,.40,.20,.03)],'copperp',.008)
    # the hood is built from pressed plates: rivet rows beside every band, louvres, hatches, a steam line along the back and a cable run
    up=lambda x,a,q=0.:(x,.35+C(a)*(1.195+q),1.50+S(a)*(.725+q)); bolts([up(x+e*.075,a) for x in(-1.15,-.575,0,.575,1.15) for e in(-1,1) for a in np.linspace(.35,PI-.35,11)],'steel',.017,(0,-.1,1))
    for k_,x in enumerate((-1.43,-.29,.86)):
        a_=1.42; N_=Vector((0,C(a_)/1.19,S(a_)/.72)).normalized(); M=frame(up(x,a_),N_,(1,0,0)); at_=lambda u,v,w:tuple(M@Vector((u,v,w))); plate([rrect(.40,.44,.05)],.022,'iron',M,.008); plate([rrect(.33,.37,.03)],.030,'emint',M,.008); bolts([at_(u*.175,v*.195,.022) for u in(-1,1) for v in(-1,1)],'brass',.013,tuple(N_)); [plate([rrect(.24,.030,.01)],.030,'soot',M@Matrix.Translation((0,-.12+.06*q_,.022))@Matrix.Rotation(.5,4,'X'),.004) for q_ in range(5)]
    for x in(-.86,.29,1.43):
        a_=1.36; N_=Vector((0,C(a_)/1.19,S(a_)/.72)).normalized(); M=frame(up(x,a_),N_,(1,0,0)); at_=lambda u,v,w:tuple(M@Vector((u,v,w))); lathe([(0,0),(.17,0),(.17,.022),(.15,.032),(0,.040)],'steel',up(x,a_),30,tuple(N_)); bolts([at_(C(q_)*.155,S(q_)*.155,.024) for q_ in np.arange(8)*TAU/8],'brass',.011,tuple(N_)); tube([at_(-.06,0,.03),at_(-.05,0,.09),at_(.05,0,.09),at_(.06,0,.03)],.012,'iron',7)
    tube([(-1.78,1.30,1.10),(-1.78,1.34,1.72),(-1.55,1.24,1.98),(0,1.22,2.00),(1.50,1.24,1.98),(1.70,1.30,1.60)],.055,'copperp',12); [ring((x,1.22,2.0),.066,.016,'brass',(1,0,0),20,7) for x in(-1.1,-.35,.35,1.1)]; [lathe([(.17,0),(.27,0),(.29,.02),(.27,.05),(.17,.07)],'soot',(x,.95,2.10),26) for x in(-.9,.9)]
    boxes([(0,-.905,1.575,1.10,.03,.13)],'brass',.012); boxes([(0,-.922,1.590,1.02,.01,.10)],'ered',.004); boxes([((i-4)*.105,-.930,1.615,.055,.008,.05) for i in range(9)],'gold',.003)
    K.tw=[]
    boxes([(0,-1.24,.70,4.7,.04,.10),(0,-1.24+.50*0-.0,.62,4.7,.44,.05)],'steel',.01); boxes([(0,-1.50,.62,4.7,.05,.16)],'steel',.01); boxes([(e*2.35,-1.26,.30,.10,.50,.36) for e in(-1,1)],'iron',.02); [cyl(e*2.36,-1.48,.70,.07,.46,'steel',14,axis=(0,1,0)) for e in(-1,1)]; N=7
    for i in range(N):
        g=Grp(0,-1.26,.72); g.__enter__(); boxes([(0,-1.26,.71,.54,.38,.03)],'iron',.012); K.tinting=True; [bun((x,-1.26+y,.77),.095,'tint',i+k,.75) for k,(x,y) in enumerate(((-.14,-.09),(.14,-.09),(-.14,.10),(.14,.10)))]; K.tinting=False; g.__exit__(); K.tw.append((g,i))
    TW=K.tw; boxes([(e*2.18,-1.24,.60,.44,.64,.66) for e in(-1,1)],'emint',.05); boxes([(e*1.95,-1.24,.72,.02,.42,.34) for e in(-1,1)],'hole',.0); boxes([(e*2.18,-1.24,1.26,.34,.50,.04) for e in(-1,1)],'steel',.015); [gauge((x,-.60,1.98),.13,(0,-.8,1),a) for x,a in((-1.43,.8),(-.86,-.4),(-.29,.2),(.29,1.2))]
    [lathe([(.13,0),(.17,0),(.15,.06),(.15,.95),(.21,1.0),(.21,1.06),(.13,1.06)],'copperp' if x<0 else 'steel',(x,.95,2.05),24) for x in(-.9,.9)]; [lathe([(0,0),(.24,0),(.02,.14)],'iron',(x,.95,3.18),20) for x in(-.9,.9)]; [boxes([(x+C(a)*.13,.95+S(a)*.13,3.08,.02,.02,.14)],'iron',.002) for x in(-.9,.9) for a in(0.8,2.4,3.9,5.5)]; P_=pulley(2.10,.55,1.05,.44); boxes([(1.92,.55,.44,.30,.80,1.0)],'wiron',.04); boxes([(-1.95,.4,.44,.34,1.5,.80)],'wiron',.05); bolts([(-1.95,-.36,z) for z in(.6,1.1)],'brass',.04,(0,-1,0)); crateof(-2.05,-2.03,.19,.44,None,.24); [bun((-2.05+x,-2.03+y,.40),.10,'crust',i) for i,(x,y) in enumerate(((-.08,.07),(.1,.05),(0,-.08)))]
    def at(t):
        for g,i in TW: x=-2.18+((i/N+t/N)%1)*4.36; g.set((x,0,0))
        P_.set(r=(t*TAU,0,0))
    return at
B['tunnel-oven']['c']=(.80,.40,.12)
@machine(5,6,.60)
def decorating_table():
    lathe([(0,0),(1.60,0),(1.66,.05),(1.66,.16),(0,.16)],'iron',(0,0,.0),64); lathe([(0,0),(1.42,0),(1.50,.08),(1.50,.52),(0,.52)],'emint',(0,0,.14),64); ring((0,0,.62),1.50,.035,'gold',n=64,k=8); lathe([(0,0),(1.72,0),(1.76,.04),(1.72,.09),(0,.09)],'marble',(0,0,.64),72); TT=Grp(0,0,.75); TT.__enter__(); gear((0,0,.76),1.06,48,.06,'brass',(0,0,1),0); lathe([(0,0),(.95,0),(.98,.04),(.95,.07),(0,.07)],'china',(0,0,.80),64); ring((0,0,.865),.955,.016,'gold',n=64,k=6); cakes((0,0,.87),.82,3,True); TT.__exit__(); AR=[]
    for k in range(3):
        a=-PI/2+.52+k*TAU/3+ (0.52 if 0 else 0); bx,by=C(a)*1.42,S(a)*1.42; lathe([(0,0),(.17,0),(.17,.06),(.10,.12),(.10,.92),(.10,.99),(0,1.01)],'steel',(bx,by,.72),22); g=Grp(bx,by,1.78); g.__enter__(); ux,uy=-C(a),-S(a); cyl(bx,by,1.72,.11,.14,'gold',18); tube([(bx,by,1.80),(bx+ux*.32,by+uy*.32,2.12),(bx+ux*.62,by+uy*.62,2.10)],[.065,.06,.05],'emint',10); tx,ty=bx+ux*.612,by+uy*.612; ring((tx,ty,2.05),.10,.025,'steel',n=20,k=6); lathe([(0,0),(.022,0),(.045,.10),(.14,.40),(.10,.52),(.04,.56),(.09,.64),(0,.66)],'linen',(tx,ty,1.52),24,wob=.06); lathe([(0,-.11),(.014,-.11),(.05,.06),(0,.06)],'steel',(tx,ty,1.52),14); g.__exit__(); AR.append((g,k,(ux,uy)))
    lathe([(0,0),(.22,0),(.30,.18),(.28,.18),(.2,.04),(0,.04)],'eblue',(1.38,-.86,.73),30); [cher((1.38+x,-.86+y,.83),.075,False) for x,y in((-.08,.05),(.08,.06),(0,-.08),(.0,.02))]; lathe([(0,0),(.20,0),(.27,.16),(.25,.16),(.18,.04),(0,.04)],'copperp',(-1.42,-.72,.73),28); disc(-1.42,-.72,.86,.23,'chocm',20,3); [bake.piping((x,y,.737),s) for x,y,s in ((.4,-1.35,.052),(.62,-1.28,.032),(-.5,-1.42,.06),(-.9,-1.2,.03))]; boxes([(-.2,-1.50,.735,.40,.05,.015,.2)],'steel',.004); P_=pulley(1.70,.55,.42,.32); boxes([(0,-1.50,.24,.62,.05,.26)],'steel',.015); gauge((0,-1.53,.37),.10,(0,-1,.1))
    def at(t):
        TT.set(r=(0,0,-t*TAU)); P_.set(r=(t*TAU,0,0))
        for g,k,u in AR: q=max(0,S(((t*3+k/3)%1)*TAU)); g.set((0,0,-.09*q),(0,0,0))
    return at

import brew                                               # the cellar has a file of its own
import hot_machines
