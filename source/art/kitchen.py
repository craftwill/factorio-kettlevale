"""Geometry shared by the larder, bakery and serving tables."""
from kit import *
from math import sin as S, cos as C, pi
from produce import shell

def grain_skin(g,roast):
    stria=g.noise(4,5,.61,g.map((14.,14.,1.4)))
    stain=g.noise(5,4)
    if roast:
        skin=g.ramp(stain,[(.25,(.20,.05,.012)),(.43,(.39,.12,.031)),(.46,(.75,.35,.10)),(.72,(.98,.67,.31))])
    else:
        skin=g.ramp(stria,[(.27,(.09,.015,.003)),(.49,(.31,.077,.012)),(.72,(.65,.27,.076))])
    tint=g.mix(g.mul(g.a,.71),skin,(.099,.024,.004))
    g.bsdf(Base_Color=tint,Roughness=.47 if roast else .32,Normal=g.bump(g.add(stain,stria),.40,.012),Coat_Weight=.09)
SPEC['testa']=lambda g:grain_skin(g,False)
SPEC['toasted']=lambda g:grain_skin(g,True)
SPEC['hilum']=lambda g:soft(g,(.64,.38,.154),.76,.08,(.19,.07,.021),38,.92,.03,.67)
def hazel(p,s,m='nutshell',rot=(.3,.2,0),cap=True):
    roasted=not cap
    def seed(a,u):
        z,r=u
        groove=(.5+.5*C(2*a+.31*z))**20 if roasted else (.5+.5*S(9*a+.19*z))**4
        d=r*s*(1+.032*C(3*a+.48*z)-(.145 if roasted else .027)*groove)
        return d*C(a)+.11*s*z*z,d*S(a),s*z,groove
    with Grp() as g:
        shell((0,0,0),'toasted' if roasted else 'testa',64,
              [(-.78,.49),(-.68,.69),(-.47,.822),(-.09,.885),(.24,.84),(.53,.7),(.74,.51),(.87,.28),(1.04,.073),(1.10,0)],seed,angle=72)
        lathe([(0,-.804*s),(.44*s,-.783*s),(.55*s,-.749*s),(.59*s,-.71*s)],'hilum',n=32,wob=.045)
        if roasted:
            tube([(s*(.108*z*z+.05),s*.06,z*s) for z in (.76,.98,1.12)],[s*.11,s*.084,s*.014],'toasted',7)
        else:
            # Dry fibrous striations spread unevenly into the shell from the hilum.
            for j in range(13):
                a=2.4*j+rot[0]
                w=.37+.09*S(j*3.1+rot[1])
                tube([(s*t*C(a),s*t*S(a),s*z) for t,z in ((w,-.797),(.47,-.79),(.555+.021*C(j),-.748))],
                     [.003*s,.015*s,.002*s],'scar',4)
    g.set((p[0],p[1],p[2]+s*.8),rot)

def crease(V):
    x,y,z=V.T
    f=np.exp(-((y-.11*np.sin(x*4))*5)**2)
    return np.c_[x,y*(.91+.12*x),z*(1-.55*f)*(1+.04*np.sin(y*17+x*2))]
def roast_surface(g):
    shell=g.mix(g.ramp(g.noise(5,4),[(.32,.02),(.68,.97)]),(.066,)*3,(.49,)*3)
    shell=g.mix(g.mul(g.ao(.055),.86),shell,(.025,)*3)
    g.bsdf(Base_Color=shell,Roughness=.41,Normal=g.bump(g.noise(34,4),.49,.006))
SPEC['roast-surface']=roast_surface
def seeds(L,m):
    if m=='tint':m='roast-surface'
    return blobs(L,'cacao-skin' if m=='bean' else m,4 if m in ('bean','cocoapulp') else 3,.069 if m=='bean' else .12,3.6,crease)
def pile(p,w,d,h,m,n=650,size=.11):
    """The bed tracks the local height of the loose grains, including an uneven edge."""
    x,y,z=p
    r=random.Random(n)
    def top(a,t):
        k=t*(1+.05*S(7*a)+.028*C(a*16))
        return x+C(a)*w*k,y+S(a)*d*k,z+h*(1-t**1.6)*(.94+.08*S(a*5+2*t)*t+.084*C(11*t+2*a)*t)
    def bed(a,t):
        u,v,b=top(a,t)
        return u,v,b-size*.63*(1-t**4),0
    shell((0,0,0),m,53,np.linspace(.001,1,18),bed)
    L=[]
    for i in range(n):
        a,t=r.random()*TAU,r.random()**.5
        u,v,b=top(a,t)
        k=size*r.uniform(.54,1.28)
        L.append((u,v,b+r.uniform(-.4,.20)*size,k,k*.51,k*(.43 if m in ('kern','grainh','bean') else .136),r.uniform(-.9,.9),r.uniform(-.8,.8),r.random()*TAU))
    if m in ('kern','grainh','bean'): seeds(L,m)
    elif m=='sugar':
        boxes([(u,v,b,k,k,k,j,l,t) for u,v,b,k,_,_,j,l,t in L],m,.001)
    elif m=='compost':
        blobs([(*q[:4],q[3]*.8,q[3]*.77,*q[6:]) for q in L],m,1,.36,2.4)
        blobs([(u,v,b+.058,k*1.34,k*.31,k*.18,j,l,t) for u,v,b,k,_,_,j,l,t in L[::4]],'branf',1,.31)
        blobs([(u,v,b+.061,k,k*.5,k*.11,j,l,t) for u,v,b,k,_,_,j,l,t in L[1::6]],'leafd',1,.24)
    else: blobs(L,m,1,.24)

def milled(g,loose=False):
    # Fine bran and starchy dust. Coverage breaks up well before the mesh edge.
    fine=g.noise(96,3,.64)
    small=g.noise(31,4,.68)
    grain=g.add(g.mul(small,.57),g.mul(fine,.43))
    c=g.ramp(grain,[(.24,(.55,.47,.34)),(.49,(.895,.836,.73)),(.69,(1.,.982,.923))])
    if loose:
        scatter=g.add(g.noise(12,4,.72),g.mul(fine,1.4))
        mask=g.add(g.a,g.mul(g.math('SUBTRACT',scatter,1.2),.92))
        alpha=g.mul(g.ramp(g.a,[(.005,0.),(.26,1.)]),g.ramp(mask,[(.026,0.),(.48,.51),(.83,1.)]))
    else:
        c=g.mix(g.mul(g.ao(.07),.54),c,(.41,.318,.22))
        c=g.mix(g.mul(g.a,.41),c,(.43,.325,.208))
        alpha=1.
    g.bsdf(Base_Color=c,Roughness=.98,Specular_IOR_Level=.18,
           Normal=g.bump(g.add(grain,g.mul(g.noise(12,4),.42)),.51,.008),Alpha=alpha)
SPEC['milled']=milled
SPEC['dusting']=lambda g:milled(g,True)

def dusting(p,w,d,k,drag=False):
    """Uneven dust with narrow swept channels and the powder pushed up at their lips."""
    x,y,z=p
    rng=rnd()
    seed=rng.uniform(0,20)
    nx,ny=152,68 if d>.08 else 16
    u,v=np.meshgrid(np.linspace(-1,1,nx),np.linspace(-1,1,ny))
    def gaussian(t):return np.exp(-t*t)
    def drift(count):
        a=rng.uniform(0,TAU)
        return np.sin(count*(u*C(a)+v*S(a))+rng.uniform(0,TAU))
    cloud=sum(drift(i)*(.11 if i<12 else .065) for i in (4,7,9,14,19,26,34))
    radius=np.hypot(u,v+.12*np.sin(5*u+seed))
    bed=np.clip(1.31-radius*1.36+cloud,0,1.1)
    bed*=np.clip(6*(1-np.maximum(abs(u),abs(v))),0,1)
    edge=np.zeros_like(bed)
    direction=1 if x>0 else -1
    lean=.47*S(seed*2)
    if drag:
        lean=.52
        marks=[(-.34,-.35)]
    else:marks=[(-.29,-.41),(.035,.09)] if w>.8 or .4<w<.5 else [(-.28,-.28)]
    for offset,start in marks:
        t=v-offset-.32*u*u-lean*u-.088*np.sin(seed+4*u)
        reach=np.clip((direction*u-start)*4,0,1)
        if drag:reach*=np.clip((.47-u)*5,0,1)
        edge+=gaussian((t+.09)/.047)*reach*bed
        bed*=1-.95*gaussian(t/.09)*reach
    # A few small, irregular agglomerates, on the same sheet as the dust.
    lumps=np.zeros_like(bed)
    for i in range(48):
        a,b=rng.uniform(-.85,.85),rng.uniform(-.73,.73)
        r=k*rng.uniform(.22,.75)
        lumps+=gaussian((u-a)*w/r)*gaussian((v-b)*d/(r*.84))
    lumps*=np.clip((1-np.maximum(abs(u),abs(v)))*10,0,1)
    density=bed+.51*edge+.93*lumps
    height=k*(.41*bed+.33*edge+.59*lumps)
    verts=np.stack((x+w*u,y+d*v,z+.0015+height),axis=-1).reshape(-1,3)
    faces=[(i,i+1,i+nx+1,i+nx) for i in range(nx*(ny-1)) if i%nx!=nx-1]
    obj=mesh(verts,faces,'dusting',ang=74,al=density.ravel())
    obj.visible_shadow=False

def scatter(p,w,d,m='flour',n=340,k=.027,slope=0):
    if m=='flour':return dusting(p,w,d,k)
    x,y,z=p
    r=random.Random(int((x+2)*155))
    crumbs=[]
    for _ in range(n):
        a,t=r.uniform(0,TAU),r.random()**.63
        q=k*r.uniform(.26,1.5)*(1-t*.55)
        v=t*(1+.13*S(a*5)+.11*C(a*3))
        crumbs.append((x+w*v*C(a),y+d*v*S(a),z+slope*v*C(a),q,q*.83,q*.54,0.,0.,a))
    blobs(crumbs,m,1,.31,3.)

def scooped(b,s):
    # A scoop has drawn flour towards the front and banked the far side.
    def level(u,v):
        a=u+.18-.28*v
        t=math.hypot(a/.39,(v+.13)/.68)
        scoop=max(0,1-t*t)**1.36
        lip=math.exp(-((t-1.01)/.115)**2)*max(0,v+.46)
        rough=sum(k*noise.noise(Vector((u*f,v*f,2.6))) for k,f in ((.096,4),(.036,12),(.019,29)))
        return max(0.,1-u*u-v*v)**.77*(.295-.235*scoop+.076*lip+.07*u+rough)
    def heap(a,t):
        u,v=t*C(a),t*S(a)
        depth=max(0,1-((u+.18-.28*v)/.39)**2-((v+.13)/.68)**2)
        return s*.753*u,s*.753*v,s*level(u,v),depth
    shell(b,'milled',128 if s>.2 else 64,np.linspace(1.,.0001,62 if s>.2 else 24),heap,angle=66)
    return heap

def mill_channel():
    # Low banks pushed towards the wooden rim. Some grain still shows between them.
    phase=rnd().uniform(0,10)
    def bank(a,t):
        u,v=C(a),S(a)
        drift=noise.noise(Vector((u*3,v*3,phase)))
        small=noise.noise(Vector((u*16,v*16,t*2)))
        r=1.239-t*(.195+.102*drift+.026*small+.031*S(9*a))
        crest=math.sin(pi*t)**.67
        z=.527+(.047+.041*drift+.018*small)*(1-t)+(.052+.042*drift+.031*small)*crest
        return r*u,r*v,z,.44*t*t+.23*abs(small)
    shell((0,0,0),'milled',224,np.linspace(0,1,17),bank,angle=55)

def sack(p,s,m='jute',fill=None,h=1.25):
    # Open cuffs fold back. The closed version pulls up into small pleats above the tie.
    base=[(0,.01),(.62,.01),(.79,.082),(.87,.21),(.86,.47),(.81,.63),(.74,.82)]
    cuff=[(.7,1.01),(.77,1.12),(.848,1.08),(.858,.96),(.82,.93),(.78,1.02),(.71,.97)]
    neck=[(.63,1.),(.46,1.12),(.17,1.29),(.135,1.37),(.27,1.51),(.31,1.62),(.23,1.6),(.02,1.43)]
    def folds(a,u):
        r,z=u
        t=.075*S(a*5+z*2)+.065*C(a*9-z)+.05*S(a*15+z)
        f=r*s*(1+t*(.12+z**3*.56)+.035*C(a*4)-.056*math.exp(-((z-.23-.08*S(a*4))/.051)**2))
        return C(a)*f,S(a)*f*(1 if fill else .83),s*z*(1+.048*S(4*a)*z+.032*S(a*7))*(h/1.1 if fill else 1),0
    shell(p,m,82,base+(cuff if fill else neck),folds,angle=74)
    x,y,z=p
    if fill:
        b=(x,y,z+.977*s*h/1.1)
        if fill=='flour':
            heap=scooped(b,s)
            crumbs=[]
            r=random.Random(271)
            for i in range(95):
                a,t=r.random()*TAU,r.uniform(.38,.91)
                u,v,h,_=heap(a,t)
                q=s*r.uniform(.004,.023)
                crumbs.append((x+u,y+v,b[2]+h-.19*q,q,q*.8,q*.57))
            blobs(crumbs,'milled',1,.39,3.)
        else: pile(b,.75*s,.75*s,.21*s,fill,155,.11*s)
        tube([(x+s*.88*C(a),y+s*.88*S(a),z+s*(.707+.02*C(a*2))) for a in np.linspace(0,TAU,65)],.022*s,'rope',7,False)
    else:
        for i in range(3): ring((x,y,z+s*(1.28+.052*i)),.183*s,.035*s,'rope',n=20,k=6)
    for u,v in ((-1,-1),(1,-1)):
        path=[(x+s*u*q*.68,y+s*v*q*.75,z+s*t) for q,t in ((.69,.035),(.85,.22),(.86,.5),(.78,.76),(.68,1.))]
        tube(path,s*.013,'rope',5)

def dough_surface(g):
    dust=g.noise(5,6,.69)
    pore=g.voro(44)
    punct=g.ramp(pore,[(.05,.89),(.18,0.)])
    skin=g.mix(g.ramp(dust,[(.38,.08),(.63,.92)]),(.742,.535,.303),(.99,.916,.757))
    skin=g.mix(g.mul(g.a,.73),skin,(.49,.307,.153))
    g.bsdf(Base_Color=g.mix(punct,skin,(.20,.079,.018)),Roughness=.59,Subsurface_Weight=.11,
           Normal=g.bump(g.add(g.mul(dust,.55),g.mul(punct,-1.)),.58,.021))
SPEC['proved']=dough_surface
def dough(p,dims):
    def overlap(V):
        x,y,z=V.T
        d=np.abs(y+.25+.25*np.sin(x*3+z*.76)-.25*x+.033*np.sin(x*17))
        e=np.abs(x-.46+.18*np.sin(y*4+1.1)+.024*np.sin(y*20))
        return np.maximum(np.exp(-(d/.068)**2),np.exp(-(e/.075)**2)*np.clip((.51-y)*1.5,0,1))*(z>0)
    def knead(V):
        x,y,z=V.T
        w=overlap(V)
        return np.c_[x+.039*np.sin(y*4+z),y+.027*np.cos(x*3),np.maximum(-.77,z+.08*np.sin(y*7+x)*z-w*.195)]
    return blob(p,dims,'proved',.061,1.38,6,al=overlap,fn=knead)
def roll(p,s,m,seed,q):
    def score(V):
        x,y,z=V.T
        return np.exp(-(np.minimum(abs(x-.3+.24*y),abs(x+.32+.24*y))/.101)**2)*(z>0)
    def shape(V):
        x,y,z=V.T
        return np.c_[x,.91*y,np.maximum(-.8,z-.36*score(V))]
    return blob(p,(s,s,s*q),'roll-tint' if m=='tint' else 'crust',.039,2.,4,(0,0,.47*seed),
                lambda v:np.clip(.41+.41*v[:,2]-.76*score(v),0,1),shape,seed*2.+1)
def scored_crust(g):
    grain=g.noise(31,4,.67)
    heat=g.add(g.a,g.mul(g.math('SUBTRACT',grain,.49),1.46))
    crust=g.mix(heat,(.99,)*3,(.13,)*3)
    flour=g.ramp(g.noise(19,5,.71),[(.475,0.),(.624,.85)])
    dust=g.mul(flour,g.ramp(g.up(),[(.3,0.),(.93,1.)]))
    g.bsdf(Base_Color=g.mix(dust,crust,(1.,)*3),Roughness=.57,Normal=g.bump(g.noise(87,3),.61,.011))
SPEC['roll-tint']=scored_crust

def piping(p,s,seed=0,m='creamf'):
    def ridge(a,row):
        t,r=row
        k=s*r*(1+.205*C(7*a-(18 if m=='vanilla-whip' else 6.6)*t+seed)+.04*S(14*a-13*t))
        return k*C(a)+s*t**4*.48,k*S(a)+s*.19*S(t*4),s*(t*1.59+r*.112*S(a*3)),0
    profile=[(0,.35),(.045,.78),(.16,.94),(.32,.91),(.49,.68),(.64,.46),(.82,.27),(.95,.12),(1.04,.001)]
    if m=='vanilla-whip':
        t,v=zip(*profile)
        profile=[(u,np.interp(u,t,v)*(1+.063*S(19*u))) for u in np.linspace(0,1.04,87)]
    shell(p,m,98 if m=='vanilla-whip' else 49,profile,ridge,angle=72)
def ganache(p,R,s,seed):
    r=random.Random(seed)
    drops=[(a+r.uniform(-.1,.1),r.uniform(.04,.33)*s,r.uniform(.031,.087)*s/R) for a in np.arange(0,TAU,.53*s/R)]
    def flow(a,t):
        k,z=t
        d=max(L*math.exp(-((a-b+pi)%TAU-pi)**2/w**2) for b,L,w in drops)
        h=.047*s+.019*s*S(7*a)+d
        return R*k*C(a),R*k*S(a),z*(h if z<0 else s),0
    shell(p,'choc',224,[(0,.043),(.94,.045),(1.,.028),(1.02,-.06),(1.024,-.79),(1.019,-1.),(.972,-.96)],flow,angle=70)

def candy(p,s,kind):
    x,y,z=p
    if kind==0:
        boxes([(x,y,z,1.3*s,1.3*s,.72*s)],'choc',.14*s)
        for i in range(5):
            tube([(x+s*(-.55+i*.225+.12*t+.075*S(5*t)),y+s*(t-.5),z+s*(.724-.07*abs(2*t-1)**6)) for t in np.linspace(0,1,13)],[.009*s,.041*s,.02*s],'milkchoc',7)
        return
    def flutes(a,row):
        u,z=row
        k=s*u*(1+.052*S(a*14+z*2))
        return k*C(a),k*S(a),s*z,0
    shell(p,'milkchoc' if kind==1 else 'choc',84,[(0,0),(.66,0),(.68,.12),(.61,.45),(.45,.64),(.29,.684),(0,.68)],flutes)
    if kind==1: hazel((x,y,z+.57*s),.27*s,'nut',(.54,1.1,0),False)
    scatter((x,y,z+.69*s),.35*s,.32*s,'nut' if kind==1 else 'gold',24,.068*s)

SPEC['cacao-skin']=lambda g:soft(g,(.24,.072,.021),.5,.023,(.07,.012,.006),14,.57,.078,.56)
def cut(g,butter):
    draw=g.noise(3,4,.61,g.map((1.8,3.,41.)))
    skin=g.noise(10,5,.73)
    a,b=((.94,.608,.075),(1.,.934,.462)) if butter else ((.265,.046,.007),(.84,.31,.059))
    col=g.mix(g.add(g.mul(draw,.57 if butter else .19),g.mul(skin,.51 if butter else .73)),a,b)
    g.bsdf(Base_Color=col,Normal=g.bump(g.add(draw,skin),.37 if butter else .34,.006 if butter else .005),Roughness=.32 if butter else .184,
           Subsurface_Weight=.23,Coat_Weight=.11 if butter else .48)
SPEC['butter-cut']=lambda g:cut(g,True)
SPEC['toffee-cut']=lambda g:cut(g,False)
def curl():
    V=[]; F=[]
    for i,t in enumerate(np.linspace(0,pi*2.44,55)):
        for j in range(21):
            w=j/10-1
            k=.208-.019*t+.008*C(w*8)
            V.append((.13+k*S(t)+.05*w,.185*w+.025*S(t),.906-k*C(t)))
            a=len(V)-1
            if i*j:F.append((a-22,a-21,a,a-1))
    o=mesh(V,F,'butter-cut',ang=75)
    o.modifiers.new('curl','SOLIDIFY').thickness=.026

def whip_bubbles(g,tint=False):
    # Scattered pinholes amid the films. These move with the surface rest coordinates.
    v=g.voro(30)
    n=g.noise(15)
    pits=g.ramp(g.add(v,g.mul(n,.44)),[(.29,.95),(.48,0.)])
    hi,lo=((.98,)*3,(.19,)*3) if tint else ((.96,.829,.56),(.32,.114,.014))
    g.bsdf(Base_Color=g.mix(pits,hi,lo),Roughness=.33,Coat_Weight=.22,Normal=g.bump(g.add(g.mul(pits,-.5),n),.63,.019))
SPEC['froth']=whip_bubbles
SPEC['froth-tint']=lambda g:whip_bubbles(g,True)
def foam(p,R,h,seed,cover=1.,tint=False,n=200,dairy=False):
    x,y,z=p
    r=random.Random(seed)
    m='froth-tint' if tint else 'froth'
    def height(a,t):
        return h*(.32+.53*(1-t*t)+.14*S(5*a+t*8+seed)*t+.11*S(t*21+3*a)*t)
    def reach(a):
        return R*(.93+.124*S(5*a+seed)+.087*S(8*a+seed*3)+.064*C(13*a)+.071*C(3*a)) if tint and cover==1. else R
    if cover==1.:
        def cap(a,u):
            t,l=u
            return t*reach(a)*C(a),t*reach(a)*S(a),height(a,t)+l,0
        shell(p,m,72,[(v,0) for v in np.linspace(.001,.986,23)]+[(1.,-h*.19),(.987,-h*.69),(.98,-h*1.2)],cap,angle=70)
    # Bubble film stands above a darker opening, with the edge of the film catching light.
    def film(a,row):
        t,k,shade=row
        return t*C(a),t*S(a),k,shade
    V=[]; F=[]; A=[]
    for j in range(n):
        a=r.random()*TAU
        k=R*(.005+(.043 if dairy else .10 if tint and cover==1. else .064)*r.random()**3.3)
        t=r.uniform(1-cover,1.)*(1-k/R)
        d=(.7+.27*S(a*4+seed))
        if cover<1.:t=1.-(1.-t)*d
        u,v,b=x+reach(a)*t*C(a),y+reach(a)*t*S(a),z+(height(a,t) if cover==1. else .001)
        for l,row in enumerate(((1.,-.18,.01),(.98,.04,.02),(.91,.14,.12),(.858,.11,.84),(.004,.025,1))):
            for i in range(11):
                dx,dy,dz,tone=film(i*TAU/11,row)
                V.append((u+k*dx,v+k*dy,b+k*dz)); A.append(tone)
                if l:
                    b1=len(V)-1; b2=b1+1 if i<10 else b1-10
                    F.append((b1-11,b2-11,b2,b1))
    mesh(V,F,'film-tint' if tint else 'milk-film' if dairy else 'film',ang=66,al=A)
SPEC['milk-film']=lambda g:g.bsdf(Base_Color=g.mix(g.a,(1.,1.,1.),(.39,.53,.59)),Coat_Weight=.65,Roughness=.09)
def film_shader(g,tint):
    bright,dark=((1.,)*3,(.16,)*3) if tint else ((.99,.94,.78),(.38,.284,.158))
    g.bsdf(Base_Color=g.mix(g.a,bright,dark),Roughness=.085,Coat_Weight=.66,Transmission_Weight=0. if tint else .33)
SPEC['film']=lambda g:film_shader(g,False)
SPEC['film-tint']=lambda g:film_shader(g,True)
def batter(g):
    f=g.voro(19)
    pits=g.ramp(f,[(.035,.79),(.131,0.)])
    g.bsdf(Base_Color=g.mix(pits,(.89,.559,.205),(.21,.087,.013)),Roughness=.22,
           Normal=g.bump(g.mul(pits,-.4),.76,.024),Coat_Weight=.34)
SPEC['beaten']=batter
def dent(V):
    x,y,z=V.T
    return np.c_[x*(1+.14*z),y*(1+.14*z),z-.47*np.exp(-((x*x+y*y)/.09))*(z>0)]
def pod(V):
    x,y,z=V.T
    k=(1+.117*np.cos(9*np.arctan2(y,x)))*(1-.18*z)
    return np.c_[x*k,y*k,z]
