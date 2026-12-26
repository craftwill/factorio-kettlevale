
"""The cellar's icons: grain, fruit, bottles, five drinks and the liquids between them. Loaded by food.py."""
from food import *
S_,C_,T_=math.sin,math.cos,math.tau
SPEC['alel']=lambda g:gloss(g,(.66,.215,.010),.04,(.80,.32,.020),1.,.15,2)
SPEC['foam']=lambda g:soft(g,(.90,.80,.60),.55,.35,(.56,.37,.17),22,.55,.15,.35,.8)
def clear(g,lo=.045,mid=.16,c=(.60,.74,.74)):
    """thin glass: only the edges and the light on it are seen, also from the inside"""
    w=g.n('ShaderNodeLayerWeight',{'Blend':.5}).outputs['Facing']; e=g.ramp(w,[(.38,lo),(.72,mid),(.97,.80)]); t=g.n('ShaderNodeBsdfTransparent'); p=g.n('ShaderNodeBsdfPrincipled'); g.set(p.inputs['Base Color'],c); g.set(p.inputs['Roughness'],.04); g.set(p.inputs['Coat Weight'],1.); x=g.n('ShaderNodeMixShader'); g.set(x.inputs[0],e); g.t.links.new(t.outputs[0],x.inputs[1]); g.t.links.new(p.outputs[0],x.inputs[2]); g.t.links.new(x.outputs[0],g.out.inputs[0])
SPEC['clear']=clear; SPEC['spir']=lambda g:clear(g,.22,.42,(.55,.74,.82))
SPEC['cidr']=lambda g:gloss(g,(.76,.34,.018),.04,(.88,.45,.040),1.,.15,2)
SPEC['rumg']=lambda g:gloss(g,(.26,.055,.006),.04,(.40,.105,.012),1.,.10,2)
SPEC['liqr']=lambda g:gloss(g,(.22,.006,.016),.05,(.52,.020,.040),1.,.30)
SPEC['wine']=lambda g:gloss(g,(.78,.54,.095),.04,(.86,.64,.15),1.,.15,2)
SPEC['ggreen']=lambda g:gloss(g,(.008,.050,.016),.035,(.012,.070,.024),1.,0,1.5)
SPEC['gdark']=lambda g:gloss(g,(.026,.014,.007),.035,(.040,.022,.010),1.,0,1.5)
def earthen(g,top=False):
    stria=g.noise(3,3,.61,g.map((1.1,1.3,51)))
    clay=g.noise(9,6,.72)
    a,b=((.049,.012,.005),(.361,.113,.017)) if top else ((.32,.157,.052),(.86,.73,.49))
    c=g.mix(g.add(g.mul(stria,.38),g.mul(clay,.68)),a,b)
    spot=g.ramp(g.noise(45),[(.22,.85),(.27,0.)])
    g.bsdf(Base_Color=g.mix(spot,c,(.06,.022,.009)),Roughness=.24 if top else .45,Coat_Weight=.39 if top else .06,Normal=g.bump(g.add(stria,clay),.55,.012))
SPEC['jugl']=earthen
SPEC['jugd']=lambda g:earthen(g,True)
SPEC['kern']=lambda g:leaf(g,(.42,.17,.035),(.74,.38,.10))
SPEC['husk']=lambda g:leaf(g,(.20,.105,.035),(.42,.25,.095))
SPEC['mash']=lambda g:soil(g,(.17,.090,.036))
SPEC['pomc']=lambda g:leaf(g,(.27,.125,.040),(.52,.27,.085))
SPEC['skinr']=lambda g:leaf(g,(.30,.018,.014),(.52,.050,.028))
SPEC['grap']=lambda g:gloss(g,(.040,.010,.055),.36,(.15,.055,.17),.35,.12,6)
SPEC['wax']=lambda g:gloss(g,(.40,.012,.012),.30,(.62,.04,.03),.6,.1)
SPEC['mustr']=lambda g:liquid(g,(.46,.17,.012),(.74,.36,.050),.08,.55,.10)
SPEC['wortl']=lambda g:liquid(g,(.40,.155,.022),(.72,.36,.075),.07,.70,.10)
SPEC['gmust']=lambda g:liquid(g,(.20,.020,.060),(.48,.090,.170),.07,.60,.10)
SPEC['cork']=lambda g:soft(g,(.62,.41,.22),.9,.05,(.30,.17,.08),18,.5,0,.4)
SPEC['oakb']=lambda g:wood(g,(.50,.28,.12))
def heap(m,n,R=1.,H=.72,s=(.13,.055,.05),seed=1,z=0.):
    r=random.Random(seed); blob((0,0,z+.06),(R*.95,R*.86,H*.86),m,.08,1.6,4,fn=lambda V:np.c_[V[:,:2],np.maximum(V[:,2],-.08)])
    blobs([(C_(a)*q*R,S_(a)*q*.9*R,z+H*max(0,1-q**1.8)+.03,s[0]*k,s[1]*k,s[2]*k,r.uniform(-.5,.5),r.uniform(-.5,.5),r.random()*6) for a,q,k in((r.random()*T_,r.random()**.6*1.02,r.uniform(.8,1.2)) for _ in range(n))],m,2)
def tub(R=.95,H=.62,m='oakb',n=16,z=0.,hoop='copperp'):
    """an open tub of staves, wall and floor"""
    for i in range(n):
        a0,a1=(i+.02)*T_/n,(i+.98)*T_/n; V=[]
        for zz,q in((z,R*.90),(z+H,R)):
            for a in(a0,(a0+a1)/2,a1): V+=[(C_(a)*q,S_(a)*q,zz),(C_(a)*(q-.08*R),S_(a)*(q-.08*R),zz)]
        mesh(V,[(0,2,8,6),(2,4,10,8),(1,7,9,3),(3,9,11,5),(0,6,7,1),(4,5,11,10),(6,8,9,7),(8,10,11,9),(0,1,3,2),(2,3,5,4)],m,.012*R,30,rest=[(v[0]+i*3.,v[1],v[2]) for v in V])
    disc(0,0,z+.05,R*.85,m,30,3); [ring((0,0,z+H*f),R*(.90+.10*f)+.005,.030*R,hoop,n=52,k=6,sq=1.8) for f in(.22,.78)]
def bottle(p,s,m='ggreen',kind=0,fill=None):
    """kind 0 wine bottle, 1 squat rum flask. returns the height of the mouth"""
    x,y,z=p; pr=[(0,.02),(.30,0),(.335,.05),(.335,1.02),(.30,1.20),(.16,1.42),(.115,1.55),(.115,1.86),(.145,1.88),(.145,1.97),(.10,1.98),(0,1.96)] if kind==0 else [(0,.02),(.46,0),(.52,.07),(.53,.62),(.46,.84),(.26,1.0),(.15,1.10),(.14,1.36),(.18,1.38),(.18,1.48),(.12,1.49),(0,1.47)]
    lathe([(r*s,h*s) for r,h in pr],m,p,48); return z+pr[-1][1]*s
def bunch(p,s,seed=1,n=46,leafy=True,m='grap'):
    """grapes hang in a cone, every one touches its neighbours"""
    r=random.Random(seed); x,y,z=p; L=[]
    for i in range(n*6):
        if len(L)>=n: break
        f=r.random()**.75; q=(.62*(1-f)**.7+.10)*(1. if r.random()<.8 else .6); a=r.random()*T_; c=np.array([C_(a)*q,S_(a)*q*.85,-1.35*f])
        if all(np.linalg.norm(c-o)>.235 for o in L): L.append(c)
    blobs([(x+c[0]*s,y+c[1]*s,z+c[2]*s,.168*s,.168*s,.178*s) for c in L],m,3,.02); blob((x,y,z-.45*s),(.42*s,.36*s,.55*s),m,.05,1,3); tube([(x,y,z-.1*s),(x+.02*s,y,z+.20*s),(x+.12*s,y+.03*s,z+.42*s)],[.045*s,.04*s,.065*s],'bark',8)
    if leafy: vleaf((x+.06*s,y,z+.18*s),.95*s,(.9,-.35,.25)); tube([(x+.05*s,y,z+.22*s),(x-.25*s,y-.1*s,z+.38*s),(x-.42*s,y-.1*s,z+.22*s),(x-.36*s,y-.12*s,z+.12*s)],.018*s,'grass',6)
def vleaf(p,L,d,m='leaf'):
    """a vine leaf with five lobes, a little folded along the middle"""
    M=frame(p,(d[2]*.0-.15,-.55,1.),(d[0],d[1],0)); K_=40; V=[(0.45*L,0,.03*L)]
    for i in range(K_): a=i*T_/K_; q=L*(.44+.13*C_(5*a)+.035*C_(15*a)-.16*math.exp(-((a-math.pi)/.35)**2)); u,v=.45*L+C_(a)*q,S_(a)*q; V.append((u,v,.16*abs(v)-.10*max(0,u-.6*L)))
    o=mesh([tuple(M@Vector(v)) for v in V],[(0,1+i,1+(i+1)%K_) for i in range(K_)],m,0,180); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=.02*L
    [tube([tuple(M@Vector(v)) for v in((.02*L,0,.025*L),(.45*L+C_(a)*.22*L,S_(a)*.22*L,.02*L+.16*abs(S_(a))*.22*L+.012*L),(.45*L+C_(a)*.42*L,S_(a)*.42*L,.16*abs(S_(a))*.42*L+.008*L))],[.018*L,.012*L,.005*L],'leafy',5) for a in(0,1.2,-1.2,2.35,-2.35)]
def jug(p,s,rz=0.,stop=True):
    """salt-glazed: pale below, dark brown shoulder, one ear"""
    x,y,z=p; lathe([(0,0),(.46*s,0),(.478*s,.045*s),(.45*s,.081*s),(.514*s,.11*s),(.56*s,.40*s),(.555*s,.70*s)],'jugl',p,48); lathe([(.553*s,.68*s),(.565*s,.70*s),(.545*s,.88*s),(.42*s,1.08*s),(.22*s,1.20*s),(.18*s,1.28*s),(.18*s,1.42*s),(.225*s,1.45*s),(.225*s,1.54*s),(.15*s,1.55*s),(.14*s,1.40*s),(0,1.40*s)],'jugd',p,48,wob=.012)
    for u in (.133,.165,.617,.642):
        ring((x,y,z+s*u),s*(.519 if u<.4 else .556),s*.01,'jugl')
    def glaze(a,t):
        dip=.065*(.5+.5*C_(7*a+S_(11*a)))**4+.09*(.5+.5*C_(3*a+.095))**19
        h=.756-t*(.084+dip)
        k=s*(.562+.008*S_(3.1*t)+.002*C_(9*a))
        return k*C_(a),k*S_(a),h*s,0
    prd.shell(p,'jugd',147,[0,.4,.9,1.],glaze)
    for i in range(3):
        ring((x,y,z+s*(1.26+.046*i)),s*.181,.008*s,'jugd')
    u,v=C_(rz),S_(rz); tube([(x+u*.17*s,y+v*.17*s,z+1.40*s),(x+u*.46*s,y+v*.46*s,z+1.46*s),(x+u*.66*s,y+v*.66*s,z+1.18*s),(x+u*.52*s,y+v*.52*s,z+.88*s)],[.06*s,.065*s,.065*s,.08*s],'jugd',12); stop and lathe([(0,0),(.125*s,0),(.150*s,.20*s),(0,.21*s)],'cork',(x,y,z+1.46*s),18)
def drops(L,m='spir'): blobs([(x,y,z,s,s,s) for x,y,z,s in L],m,2,.02)
def glassy(p,s,prof,liq,m,top=None):
    """a glass and what is in it: outer wall, liquid just inside, a bright rim"""
    x,y,z=p; lathe([(r*s,h*s) for r,h in liq],m,p,40); lathe([(r*s,h*s) for r,h in prof],'clear',p,44); q=max(prof,key=lambda v:v[1]); ring((x,y,z+q[1]*s),q[0]*s,.014*s,'clear',n=40,k=6)
@item
def malt():
    vessel(0,0,0,[(.52,0),(.86,.24),(1.0,.52),(1.02,.58)],.07,'oakb'); r=random.Random(3)
    bake.pile((0,0,.472),.895,.864,.433,'kern',530,.129)
    for i in range(27):
        a=r.random()*T_; q=r.random()**.6*.8; x,y,z=C_(a)*q,S_(a)*q,.505+.43*(1-q**1.6)
        b=r.random()*T_
        tube([(x,y,z),(x+C_(b)*.051,y+S_(b)*.055,z+.046),(x+C_(b+.67)*.10,y+S_(b+.67)*.10,z+.03)],[.011,.007,.001],'creamf',5)
    bake.seeds([(x,y,.05,.126,.055,.045,0,0,x*5) for x,y in ((-1.05,-.45),(-.85,-.72),(.98,-.60),(.70,-.86),(1.15,-.25))],'kern')
@item
def draff():
    tub(1.0,.56); bake.pile((0,0,.492),.888,.864,.37,'husk',1350,.137)
    tube([(.15,.05,.80),(.55,.30,1.25),(1.05,.62,1.80)],[.05,.045,.055],'pale',10); boxes([(-.02,-.06,.70,.42,.34,.04,.55,0,-.75)],'pale',.02)
@item
def clay_jug(): jug((0,0,0),1.15,.35)
@item
def valley_ale():
    lathe([(0,.10),(.52,.10),(.56,.30),(.55,1.18),(0,1.18)],'alel',(0,0,0),48); lathe([(0,0),(.62,0),(.66,.05),(.64,.14),(.62,.30),(.61,1.36),(.63,1.42),(.58,1.42),(.565,1.30),(.565,.16),(0,.10)],'clear',(0,0,0),56); ring((0,0,1.41),.605,.024,'clear',n=52,k=8); ring((0,0,.10),.63,.030,'clear',n=52,k=8)
    boxes([(C_(a)*.60,S_(a)*.60,.24,.035,.18,.80,a) for a in np.arange(12)*T_/12+.13],'clear',.016); tube([(.58,0,1.18),(.92,-.05,1.26),(1.10,-.07,.90),(1.02,-.06,.48),(.58,0,.34)],[.085,.085,.085,.08,.08],'clear',14)
    r=random.Random(4)
    bake.foam((0,0,1.37),.59,.232,6,n=620)
    tube([(-.407,-.413,1.42),(-.462,-.456,1.36),(-.47,-.44,1.26),(-.486,-.424,1.06)],[.081,.084,.045,.012],'froth',14)
    blobs([(C_(a)*.565,S_(a)*.565,z,.013,.013,.015) for a,z in((r.uniform(-2.9,-.2),.2+.95*r.random()**.6) for _ in range(70))],'foam',1)
    # A single ear of barley. Keep a dark cleft between the two ranks
    # of grains so the chevrons still read in a 32 pixel inventory slot.
    with Grp() as ear:
        tube([(0,0,0),(-.03,.01,.38),(0,0,.83),(0,0,1.48)],[.044,.042,.054,.028],'wheat',10)
        ring((-.03,.01,.34),.042,.014,'kern',n=12,k=6)
        tube([(-.03,0,.35),(-.19,.02,.46),(-.36,.03,.75)],[.022,.058,.002],'straw',8)
        tube([(0,.015,.59),(0,.04,.99),(0,.04,1.48)],[.06,.112,.056],'husk',12)
        for side in (-1,1):
            for j in range(4):
                z=.57+.185*j+.028*side
                w=.215-.022*max(0,j-1)
                end=(side*w,-.056,z+.235)
                tube([(side*.01,-.04,z),(side*w*.40,-.086,z+.092),(side*w*.78,-.076,z+.179),end],
                     [.024,.089,.068,.009], 'wheat' if (j+side)%3 else 'kern',12)
                tube([end,(side*(w+.048),-.042,z+.34),(side*(w+.075),0,z+.46)],[.019,.012,.001],'straw',6)
        tube([(0,-.08,1.26),(0,-.09,1.46),(.01,-.07,1.61),(.018,0,1.79)],[.019,.082,.025,.001],'wheat',12)
    ear.set((-.06,-.72,.045),(-.21,-.59,0))
@item
def pomace():
    r=random.Random(9)
    def slab(M0,w,d,h,n):                                                                  # skins and pulp pressed flat, lying in layers
        g=Grp(0,0,0); g.__enter__(); boxes([(0,0,.02,w*1.86,d*1.86,h-.06)],'mash',.06)
        for m,k in(('pomc',n),('skinr',n//4)): blobs([(r.uniform(-w,w),r.uniform(-d,d),h*(.90+.12*r.random()),.15*q,.09*q,.018,r.uniform(-.25,.25),r.uniform(-.25,.25),r.random()*6) for q in(r.uniform(.6,1.3) for _ in range(k))],m,1,.3); blobs([(x,y,r.uniform(.04,h),.13*q if abs(y)>=d else .035,.13*q if abs(x)>=w else .035,.030,0,0,r.uniform(-.2,.2)) for q,(x,y) in((r.uniform(.6,1.2),((r.choice((-1,1))*w*.97,r.uniform(-d,d)) if r.random()<.45 else (r.uniform(-w,w),r.choice((-1,1))*d*.97))) for _ in range(k))],m,1,.3)
        g.__exit__(); g.set(*M0)
    slab(((-.05,.18,0),(0,0,.22)),.88,.62,.40,150); slab(((.02,.16,.40),(0,0,.02)),.80,.56,.36,130); slab(((.62,-.78,0),(.0,0,-.5)),.34,.28,.30,50)
    blobs([(x,y,.03,.06,.032,.025,0,0,x*7) for x,y in((-.75,-.80),(-.45,-.95),(-.20,-.74),(.10,-.98))],'bean',2); blobs([(x,y,.03,.13,.08,.02,.1,.1,x*5) for x,y in((-.95,-.62),(-.55,-.70),(-.05,-.85))],'skinr',1,.3)
@item
def cellar_cider():
    jug((-.42,.22,0),1.12,2.75); glassy((.62,-.10,0),1.,[(0,0),(.32,0),(.35,.06),(.42,1.10),(.385,1.10),(.32,.10),(0,.09)],[(0,.11),(.315,.12),(.372,.90),(0,.90)],'cidr')
    bake.foam((.62,-.10,.904),.37,.02,6,.34,n=171)
    with Grp(-.1,-.72,0) as g:
        def slice_(V):
            x,y,z=bake.dent(V).T
            return np.c_[x,np.maximum(y,-.038),z]
        blob((-.10,-.72,.33),(.40,.40,.37),'apple',.021,1.1,5,fn=slice_)
        blob((-.10,-.741,.33),(.375,.013,.342),'sliceraw',.016,1.1,5,fn=bake.dent)
        for e in (-1,1):
            tube([(-.10,-.76,.46),(-.1+e*.079,-.76,.34),(-.10,-.76,.23)],[.003,.024,.004],'beet',6)
            blob((-.1+.04*e,-.78,.33),(.023,.013,.053),'bean',.02,1,3,(0,e*.32,0))
    g.set(r=(-.55,0,-.15))
@item
def glass_bottle(): g=Grp(); g.__enter__(); bottle((0,0,0),1.2,'ggreen'); g.__exit__(); g.set(r=(0,.0,0)); lathe([(0,0),(.10,0),(.12,.34),(0,.35)],'cork',(.68,-.42,.11),18,(.8,.5,0)); lathe([(0,0),(.10,0),(.12,.34),(0,.35)],'cork',(.52,-.70,.11),18,(1,-.25,0))
@item
def beet_rum():
    lathe([(0,.05),(.47,.05),(.49,.60),(.42,.80),(0,.80)],'rumg',(-.22,.10,0),44); t=bottle((-.22,.10,0),1.12,'gdark',1); lathe([(0,0),(.19,0),(.22,.05),(.20,.26),(.16,.31),(0,.32)],'wax',(-.22,.10,t-.16),30,wob=.10); [tube([(-.22+C_(a)*.19,.10+S_(a)*.19,t-.10),(-.22+C_(a)*.20,.10+S_(a)*.20,t-.10-l)],[.05,.045],'wax',8) for a,l in((-1.3,.24),(-2.2,.14),(-.5,.17))]; lathe([(.598,.22),(.606,.22),(.606,.66),(.598,.66)],'paper',(-.22,.10,0),24,arc=(-2.45,-.70)); lathe([(0,0),(.17,.0),(.16,.03),(0,.035)],'wax',(-.22,-.505,.44),24,(0,-1,0),wob=.12)
    glassy((.78,-.34,0),.92,[(0,0),(.34,0),(.38,.05),(.40,.66),(.365,.66),(.345,.12),(0,.11)],[(0,.13),(.335,.14),(.350,.42),(0,.42)],'rumg'); boxes([(.42,-.95,0,.26,.26,.20,.5),(.12,-.98,0,.25,.25,.19,-.2)],'caramel',.035)
@item
def grape(): bunch((0,0,1.55),1.15,3,52)
@item
def cherry_liqueur():
    lathe([(0,.07),(.52,.07),(.60,.30),(.52,.62),(.30,.80),(0,.82)],'liqr',(-.12,.12,0),44); lathe([(0,0),(.50,0),(.58,.05),(.66,.30),(.57,.66),(.34,.88),(.17,.98),(.145,1.28),(.21,1.36),(.17,1.36),(.11,1.28)],'clear',(-.12,.12,0),12); boxes([(-.12+C_(a)*.585,.12+S_(a)*.585,.13,.03,.13,.32,a) for a in np.arange(12)*T_/12+.26],'clear',.012); blob((-.12,.12,1.62),(.20,.20,.24),'clear',0,1,2); lathe([(0,0),(.115,0),(.13,.14),(.20,.17),(0,.19)],'gold',(-.12,.12,1.27),24); ring((-.12,.12,.98),.18,.028,'gold',n=30,k=6)
    cher((.60,-.42,0),.36,True); cher((.18,-.74,0),.34,True); choco((-.52,-.68,0),.36,0)
@item
def valley_sparkling():
    x,y=-.52,.26; t=bottle((x,y,0),1.18,'ggreen'); lathe([(.360,1.40),(.215,1.66),(.150,1.84),(.150,2.20),(.185,2.22),(.19,2.34),(.20,2.40),(.16,2.52),(0,2.55)],'gold',(x,y,0),40,wob=.05); lathe([(.399,.42),(.408,.42),(.408,.98),(.399,.98)],'paper',(x,y,0),24,arc=(-2.5,-.65)); lathe([(0,0),(.12,0),(.11,.025),(0,.03)],'gold',(x+.0,y-.408,.72),24,(0,-1,0)); ring((x,y,1.62),.235,.022,'ribbon',n=30,k=6)
    G_=Grp(.55,-.30,0); G_.__enter__(); p=(.55,-.30,0); lathe([(0,0),(.32,0),(.32,.02),(.06,.05),(.035,.10),(.035,.52),(.06,.56)],'clear',p,36); glassy(p,1.,[(.05,.54),(.17,.66),(.225,.95),(.215,1.72),(.195,1.72),(.205,.95),(.15,.69),(.0,.62)],[(0,.64),(.145,.70),(.195,.95),(.190,1.52),(0,1.52)],'wine'); r=random.Random(7); blobs([(p[0]+C_(a)*q,p[1]+S_(a)*q,1.54,k,k,k*.7) for a,q,k in((r.random()*T_,r.uniform(.02,.17),r.uniform(.018,.042)) for _ in range(40))],'foam',1); blobs([(p[0]+C_(a)*.198,p[1]+S_(a)*.198,z,.011,.011,.013) for a,z in((r.uniform(-2.9,-.2),r.uniform(.75,1.5)) for _ in range(46))],'creamf',1); blobs([(p[0]+.03*S_(z*9),p[1]-.2,z,.012,.012,.012) for z in np.linspace(.72,1.48,14)],'creamf',1); G_.__exit__(); G_.set(sc=1.28)
# ---- liquids
@item
def wort(): 
    vessel(0,0,0,[(.55,0),(.86,.16),(.96,.66),(1.02,.74)],.05,'copper'); disc(0,0,.60,.91,'wortl',56,9,.007); ring((0,0,.73),1.0,.03,'copperp',n=56); [tube([(e*.98,-.16,.60),(e*1.22,-.12,.66),(e*1.22,.12,.66),(e*.98,.16,.60)],.045,'brass',8) for e in(-1,1)]
    bake.foam((0,0,.605),.891,.02,21,.32,n=284)
    tube([(.12,.02,.55),(.42,.28,1.15),(.78,.55,1.80)],[.05,.045,.055],'pale',10); boxes([(.02,-.05,.50,.34,.26,.05,.7,0,-.9)],'pale',.02)
@item
def apple_must():
    tub(.92,.62,z=0); disc(0,0,.50,.83,'mustr',48,8,.01); g=Grp(.10,-.05,.42); g.__enter__(); appl((.18,.02,.40),.30,2,False); appl((-.38,.22,.40),.27,5,False); g.__exit__()
    tube([(.2,.75,1.75),(.05,.35,1.55),(0,.10,1.20),(.03,.08,.62),(.03,.08,.52)],[.102,.064,.042,.032,.093],'cidr',16)
    bake.foam((0,0,.512),.815,.02,7,.46,n=167)
    bake.scatter((.068,.048,.526),.291,.262,'husk',47,.027)
    for i in range(7):
        a=i*2.4
        tube([(.03,.08,.52),(.03+.089*C_(a),.08+.09*S_(a),.56),(.03+.16*C_(a),.08+.16*S_(a),.59+.08*S_(a*2))],[.041,.02,.004],'cidr',7)
@item
def young_cider():
    lathe([(0,.08),(.72,.08),(.82,.34),(.74,.70),(.50,.96),(0,.98)],'cidr',(0,0,0),48); lathe([(0,0),(.74,0),(.88,.34),(.80,.72),(.54,1.02),(.20,1.24),(.17,1.50),(.22,1.54),(.17,1.55)],'clear',(0,0,0),52)
    bake.foam((0,0,.985),.483,.02,15,.69,n=259)
    lathe([(0,0),(.15,0),(.18,.20),(0,.21)],'cork',(0,0,1.44),18); tube([(0,0,1.6),(0,0,1.9),(.16,-.02,2.02),(.30,-.03,1.84),(.42,-.03,1.98),(.44,-.03,2.14)],.035,'clear',8); ring((0,0,1.0),.55,.03,'rope',n=40,k=6)
@item
def beet_wash():
    tub(.92,.62)
    disc(0,0,.50,.83,'mustr',48,8,.013)
    bake.foam((0,0,.512),.821,.031,13,.88,n=421)
    r=random.Random(275)
    for j in range(71):
        a,q,b=r.random()*TAU,r.random()**.67*.62,r.random()*TAU
        x,y=q*C_(a)-.04,q*S_(a)
        tube([(x+.105*t*C_(b),y+.091*t*S_(b)+.035*t*t,.512+.015*C_(t*3+a)) for t in (-1,-.5,0,.5,1)],
             [.005,.022,.012,.004],'pulp' if j%4 else 'beet',5,False)
    with Grp(.72,-.74,.26) as g: prd.root((.72,-.74,.26),.234,7)
    g.set(r=(.26,.58,0))
@item
def raw_spirit(): lathe([(0,.07),(.50,.07),(.60,.70),(0,.70)],'spir',(0,0,0),44); lathe([(0,0),(.55,0),(.58,.05),(.74,1.02),(.70,1.02),(.55,.09),(0,.06)],'clear',(0,0,0),52); disc(0,0,.71,.61,'spir',40,6,.03); [boxes([(C_(a)*.60,S_(a)*.60,.10,.03,.03,.50,a)],'clear',.01) for a in np.arange(10)*T_/10]; tube([(-1.05,.55,1.72),(-.62,.36,1.80),(-.30,.20,1.72),(-.26,.18,1.50)],[.11,.10,.09,.09],'copperp',14); ring((-.26,.18,1.50),.095,.022,'brass',n=24,k=6); tube([(-.26,.18,1.48),(-.25,.16,1.1),(-.24,.15,.70)],[.055,.035,.045],'spir',10); drops([(-.05,.1,.95,.05),(-.42,.05,.90,.04)])
@item
def grape_must(): tub(.92,.62); disc(0,0,.50,.83,'gmust',48,8,.05); r=random.Random(4); blobs([(C_(a)*q,S_(a)*q,.53,.13,.13,.12) for a,q in((r.random()*T_,r.random()**.5*.68) for _ in range(17))],'grap',3,.02); bunch((.52,-.62,.86),.52,5,30,False)
@item
def base_wine():
    lathe([(0,.62),(.10,.64),(.40,.82),(.52,1.10),(0,1.10)],'wine',(0,0,0),44); lathe([(0,0),(.52,0),(.52,.03),(.10,.08),(.055,.16),(.055,.50),(.10,.57),(.42,.78),(.58,1.12),(.52,1.62),(.49,1.62),(.54,1.12),(.40,.82),(0,.61)],'clear',(0,0,0),52); ring((0,0,1.62),.505,.016,'clear',n=48,k=6); disc(0,0,1.105,.53,'wine',40,6,.02)
@item
def tails():
    lathe([(0,0),(.62,0),(.72,.08),(.80,.46),(.78,.66),(.70,.66),(.71,.46),(.62,.12),(0,.10)],'jugl',(0,0,0),52); lathe([(.80,.44),(.815,.47),(.80,.66),(.74,.70),(.69,.66),(.705,.50)],'jugd',(0,0,0),52); disc(0,0,.54,.70,'cloudy',44,8,.04); tube([(-1.10,.55,1.52),(-.66,.36,1.60),(-.32,.20,1.52),(-.28,.18,1.32)],[.11,.10,.09,.09],'copperp',14); ring((-.28,.18,1.32),.095,.022,'brass',n=24,k=6); tube([(-.28,.18,1.30),(-.27,.17,.9),(-.26,.16,.54)],[.05,.032,.042],'cloudy',10); [ring((-.26,.16,.548),q,.014,'cloudy',n=30,k=5) for q in(.12,.22)]
SPEC['cloudy']=lambda g:liquid(g,(.52,.55,.44),(.74,.76,.64),.08,0,.10)
