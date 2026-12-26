
"""Trees, scenery and the six wild patches."""
from machines import *
import botany as bot
R={}
def rows(name,n,frames=1,w=2,h=2,dy=0,**k):
    def d(f): R[name]=dict(rows=n,frames=frames,w=w,h=h,dy=dy,f=f,**k); return f
    return d
def _birch(g):
    v=g.noise(22,3,.7)
    bark=g.mix(g.ramp(v,[(.50,0.),(.57,1.)]),(.72,.68,.60),(.06,.05,.045))
    # The birch's white bark breaks up into dark, damp wood at ground level.
    # Use world height so the transition continues onto the individual roots.
    z=g.n('ShaderNodeSeparateXYZ',{0:g.geo.outputs['Position']}).outputs['Z']
    foot=g.ramp(g.add(z,g.mul(v,.20)),[(.13,0.),(.34,1.)])
    g.bsdf(Base_Color=g.mix(foot,(.065,.04,.023),bark),Roughness=.7)
SPEC['birch']=_birch
def tree_bark(g):
    # Tube texture coordinates follow the wood grain along the branch.
    ridges=g.noise(3.5,5,.65,g.map((.70,6.,6.)))
    fissures=g.voro(2.4,'DISTANCE_TO_EDGE',g.map((.85,5.,5.)))
    texture=g.add(ridges,g.mul(.50,fissures))
    tone=g.ramp(texture,[(.32,(.045,.025,.012)),(.55,(.13,.070,.033)),(.80,(.34,.19,.095))])
    lichen=g.ramp(g.noise(8,5,.67),[(.53,0.),(.67,.65)])
    tone=g.mix(lichen,tone,(.115,.135,.042))
    tone=g.mix(g.mul(g.ao(.16),.75),tone,(.025,.014,.008))
    g.bsdf(Base_Color=tone,Roughness=.89,Normal=g.bump(texture,.67,.036))
SPEC['tree-bark']=tree_bark
SPEC['leafb']=lambda g:leaf(g,(.16,.25,.04),(.42,.42,.07)); SPEC['leafo']=lambda g:leaf(g,(.055,.12,.025),(.16,.22,.045)); SPEC['pumpk']=lambda g:soft(g,(.80,.26,.03),.35,.2,(.35,.07,.01),5,.2,.2,.3); SPEC['shroom']=lambda g:soft(g,(.34,.17,.065),.72,.12,(.62,.44,.24),7,.35,.05,.1); SPEC['poppy']=lambda g:leaf(g,(.70,.035,.015),(.85,.12,.04)); SPEC['blue2']=lambda g:leaf(g,(.12,.20,.62),(.30,.40,.80)); SPEC['white2']=lambda g:leaf(g,(.85,.82,.70),(.95,.92,.82))
LEAN=(-.22,.16,.30)
# Root centre and radius in tiles. Share these anchors with the shadow pass.
ROOTS=[(0,q) for q in (.24,.22,.27)]+[(0,.10)]*3+[(l*.4,.16) for l in LEAN]
@rows('tree',9,1,6,7,1.9,shadow=True,long=True,roots=ROOTS)
def tree(row):
    kind,v=divmod(row,3); r=random.Random(row*17+3); l=LEAN[v]
    def roots(m):
        offset,q=ROOTS[row]
        rng=random.Random(810+row)
        grass=[]
        for i in range(5):
            a=r.random()+i*1.2
            length=q*rng.uniform(1.75,3.15)
            bend=rng.uniform(-.4,.4)
            def pt(t,b,z): return offset+C(a+b)*length*t,S(a+b)*length*t*.8,z
            z=q*rng.uniform(1.10,1.65)
            tube([pt(.18,0,z),pt(.43,bend*.75,z*.42),pt(.68,bend,.05),pt(1,0,-.015)],
                 [q*.55,q*.49,q*.22,.004],m,10)
            if i%2==0:
                tube([pt(.65,bend,.05),pt(.88,bend+.15,.025),pt(1.06,bend+.32,-.01)],[q*.20,q*.11,.003],m,7)
            for _ in range(12): grass.append(pt(rng.uniform(.6,1.3),rng.uniform(-.7,.7),.0))
        blades(grass,.19,.026,'grass',1.35,row+900)
        blades(grass[::3],.14,.05,'leafo',1.12,row+970)
    if kind==0:   # oak: a thick trunk that forks into heavy limbs, each with its own cloud of leaves and air between them
        h=(3.5,3.1,3.8)[v]; q=ROOTS[row][1]; tube([(0,0,-.05),(l*.2,0,h*.18),(l*.6,.02,h*.36),(l,.02,h*.52)],[q*1.15,q*.84,q*.76,q*.6],'tree-bark',16); roots('tree-bark')
        n=(6,5,7)[v]; L=[(C(a)*(.84+.14*r.random()),S(a)*.62,h*(.62+.09*S(a*2+v)),r.uniform(.50,.64)) for a in (r.random()*.5+i*TAU/n for i in range(n))]+[(l*.6,.10,h*.90,.62),(l-.42,-.05,h*.80,.55),(l+.46,.05,h*.78,.55)]
        for i,(x,y,z,k) in enumerate(L): tube([(l*.8,.02,h*.42),(l*.7+x*.45,y*.45,z-.42),(l+x*.8,y*.8,z-.06)],[q*.42,q*.27,q*.12],'tree-bark',8); crown((l+x,y,z),(k,k*.92,k*.62),720,('leaf','leafo','leafo')[i%3],.115,row*50+i,.8,.35)
    elif kind==1: # birch: tall white stem, small light clumps that hang from thin twigs
        h=(4.5,4.0,4.8)[v]; at=lambda t:(l*t*t*1.6,.02,h*t); tube([(0,0,-.03),at(.25),at(.5),at(.75),at(.98)],[.135,.105,.082,.055,.022],'birch',14); roots('birch'); n=(13,11,14)[v]
        for i in range(n):
            t=.40+.56*(i+.5)/n; a=i*2.4+r.random()*.6; q=(.72*(1.05-t)+.16)*r.uniform(.85,1.15); p=at(t); x,y,z=p[0]+C(a)*q,p[1]+S(a)*q*.75,p[2]-.10-q*.22; tube([p,(p[0]+C(a)*q*.55,p[1]+S(a)*q*.42,p[2]+.05),(x,y,z)],[.034,.022,.009],'bark',6); k=r.uniform(.31,.42); crown((x,y,z-.06),(k,k*.92,k*1.0),300,'leafb',.082,row*50+i,.8,.2)
        crown((*at(.98)[:2],h),(.26,.24,.32),210,'leafb',.078,row*50+40,.8,.2)
    else:         # wild apple: low, crooked, wide open crown with small red fruit
        h=(2.35,2.1,2.55)[v]; top=treewood(ROOTS[row][0],0,h*.86,.17,row+5,'tree-bark'); roots('tree-bark'); L=[(top[0]+x,top[1]+y,h*z,k) for x,y,z,k in((-.82,.05,.80,.50),(.80,.02,.84,.52),(-.28,-.34,.72,.44),(.34,-.30,.76,.42),(-.12,.26,1.06,.56),(.42,.24,.98,.44))[:6-(v==1)]]
        for i,(x,y,z,k) in enumerate(L): tube([(top[0],top[1],h*.62),(top[0]+(x-top[0])*.6,top[1]+(y-top[1])*.6,z-.22),(x,y,z-.05)],[.085,.05,.02],'tree-bark',8); crown((x,y,z),(k,k*.92,k*.66),540,'leaf' if i%2 else 'leafy',.11,row*50+i,.8,.35); [blob((x+C(a)*k*.95*C(b),y+S(a)*k*.9*C(b),z+S(b)*k*.62),.075,'apple',.02,1,3) for a,b in((-PI/2+r.uniform(-1.4,1.4),r.uniform(-.2,1.)) for _ in range(4))]
        [blob((r.uniform(-.9,.9),r.uniform(-.7,.2),.06),.07,'apple',.02,1,3) for _ in range(6)]
    return None
@rows('stump',2,1,2,2,.1,ground=True)
def stump(row):
    lathe([(0,.30),(.24,.30),(.26,.27),(.27,.10),(.36,0),(0,0)],'bark',(0,0,0),30,wob=.06)
    disc(0,0,.305,.235,'pale',28,4)
    for k in range(4):
        rad=.047+.05*k
        lathe([(rad,.306),(rad+.009,.306)],'oak',(.02,-.01,0),36,wob=.1)
    for a in (.3+row,1.9,3.3+row,4.8):
        tube([(0,0,.16),(C(a)*.31,S(a)*.29,.035),(C(a+.23)*.55,S(a+.23)*.45,-.01)],[.11,.07,.002],'tree-bark',8)
    tube([(.03,-.02,.307),(.09,-.10,.307),(.16,-.18,.307)],[.003,.006,.011],'dark',5,False)
    return None
from produce import pumpkin, mushroom, root, stone, crystal
@rows('pumpkins',3,1,3,2.5,.1,ground=True)
def pumpkins(row):
    r=random.Random(row+4); L=[(-.32,.12,.27),(.30,-.08,.33),(-.05,-.42,.19)][:3-(row==1)]; [pumpkin(x*(1 if row<2 else -1),y,s*(1+.08*row),i+row*3) for i,(x,y,s) in enumerate(L)]; P=[(-.75,.35,.05),(-.35,-.10,.04),(.05,.30,.06),(.50,-.42,.04),(.78,.10,.03)]; tube(P,.022,'leaf',6)
    for x,y,z in P+[(-.6,-.35,.02),(.2,.45,.02)]: blades([(x+r.uniform(-.08,.08),y+r.uniform(-.08,.08),z) for _ in range(4)],.26,.17,'leafo',1.8,int(x*50+90))
    return None
@rows('mushrooms',3,1,2.5,2,.05,ground=True)
def mushrooms(row):
    r=random.Random(row+9); P=[]
    while len(P)<(5,3,7)[row]:
        x,y,q=r.uniform(-.46,.46),r.uniform(-.38,.38),r.uniform(.07,.17)
        if all(math.hypot(x-a,y-b)>q+c+.02 for a,b,c in P): P.append((x,y,q))
    for x,y,q in P: mushroom(x,y,q,r)
    straw(18,0,0,1.1,.9,0,row,.10); [blades([(x+r.uniform(-.1,.1),y+r.uniform(-.1,.02),0) for _ in range(5)],.20,.028,'grass',.8,row*9+i) for i,(x,y,q) in enumerate(P)]; return None
def flowers(kind,n,hh,s,row):
    A=bot.Garden(row*7+n)
    r=A.r
    for i in range(n):
        p=(r.uniform(-.55,.55),r.uniform(-.45,.45),0)
        A.stem(p,hh*r.uniform(.68,1.38),s*r.uniform(.81,1.24),kind,opening=(.25,.63,1.,1.,1.,1.)[i%6])
    A.draw()
rows('poppies',4,1,2.5,2,.15,ground=True)(lambda row:flowers('scarlet',(9,6,12,4)[row],.32,.12,row))
rows('cornflowers',3,1,2.5,2,.15,ground=True)(lambda row:flowers('cornflower',(8,7,10)[row],.26,.128,row+20))
rows('daisies',3,1,2,2,.12,ground=True)(lambda row:flowers('porcelain',(10,8,13)[row],.18,.114,row+40))
@rows('tuft',4,1,2,2,.15,ground=True)
def tuft(row): r=random.Random(row); [blades([(x+r.uniform(-.12,.12),y+r.uniform(-.09,.09),0) for _ in range(46)],.42,.034,'grass',.85,row*5+i) for i,(x,y) in enumerate(((-.25,.1),(.24,-.05),(.0,-.26))[:(3,2,3,1)[row]])]; return None
@rows('dry-tuft',4,1,2.5,2,.2,ground=True)
def drytuft(row): r=random.Random(row+30); [blades([(x+r.uniform(-.12,.12),y+r.uniform(-.09,.09),0) for _ in range(48)],.62,.030,'straw',.70,row*5+i+60) for i,(x,y) in enumerate(((-.22,.1),(.25,-.05),(.0,-.28))[:(3,2,3,1)[row]])]; return None
@rows('pebbles',4,1,2,2,0,ground=True)
def pebbles(row): r=random.Random(row+50); blobs([(r.uniform(-.5,.5),r.uniform(-.4,.4),.03,q,q*.85,q*.6,0,0,r.random()*6) for q in (r.uniform(.05,.17) for _ in range((7,4,10,3)[row]))],'moss' if row%2 else 'stone',3,.18); return None
@rows('reeds',3,1,3.5,3,.5,ground=True)
def reeds(row):
    r=random.Random(row+70); blades([(r.uniform(-.35,.35),r.uniform(-.25,.25),0) for _ in range(40)],.95,.040,'grass',.28,row+70)
    for i in range((5,3,6)[row]): x,y,h=r.uniform(-.32,.32),r.uniform(-.2,.2),r.uniform(.9,1.25); tube([(x,y,0),(x+.02,y,h)],.013,'leaf',5); lathe([(0,0),(.034,.01),(.038,.10),(.034,.20),(0,.22)],'bark',(x+.02,y,h-.05),12)
    return None
@rows('lilies',3,1,2,2,0,ground=False)
def lilies(row):
    r=random.Random(row+90)
    for i in range((4,3,5)[row]):
        x,y,s,a=r.uniform(-.55,.55),r.uniform(-.5,.5),r.uniform(.16,.27),r.random()*6
        z=.025+.013*i
        def pad(q,t):
            u=s*t*(1+.034*S(q*5+i)+.017*C(q*9))
            return (x+C(q)*u,y+S(q)*u,z+.011*t*t*(1+.68*S(q*4)))
        angles=np.linspace(a+.28,a+TAU-.28,42)
        V=[(x,y,z)]+[pad(q,t) for t in (.66,1.) for q in angles]
        n=len(angles)
        F=[(0,k,k+1) for k in range(1,n)]+[(k,k+n,k+n+1,k+1) for k in range(1,n)]
        mesh(V,F,'leafo',0,65)
        for q in np.linspace(a+.44,a+TAU-.44,9):
            tube([pad(q,t) for t in (.04,.42,.85)],[.005,.004,.001],'leafb',5,False)
        if i==0:
            A=bot.Garden(row+7)
            A.bloom((x,y,.057),(.23*S(a),-.1,1),.157,'lily-ray')
            A.draw()
    return None
@rows('old-cart',2,1,4,3.6,.35,shadow=True,long=True)
def cart(row):
    s=1 if row==0 else -1; G=Grp(0,0,0); G.__enter__(); planks(0,.08,.40,1.75,.98,.06,5,'dark'); fence(-.86,.58,.86,.58,.44,.34,6,.05,'dark',jit=.05); fence(-.86,-.42,.40,-.42,.44,.30,4,.05,'dark',jit=.06); boxes([(.95,.25,.34,.95,.08,.08,-.08,0,.22),(.95,-.10,.34,.95,.08,.08,.06,0,.24)],'oak',.012)
    def wheel(x,y,z,ax,r=.42): ring((x,y,z),r,.045,'oak',ax,40,8); ring((x,y,z),r+.045,.014,'iron',ax,40,6); M=frame((x,y,z),ax); [tube([tuple(M@Vector((0,0,0))),tuple(M@Vector((C(a)*r,S(a)*r,0)))],.026,'oak',6) for a in np.arange(8)*TAU/8+.2]; lathe([(0,-.07),(.09,-.06),(.09,.06),(0,.07)],'iron',(x,y,z),16,ax)
    tube([(-.35,-.60,.44),(-.35,.74,.44)],.05,'iron',10)
    wheel(-.35,-.56,.44,(0,1,0)); wheel(-.35,.70,.44,(0,1,0))
    # The load tilts with the bed. The loose wheel lies independently on the ground.
    with Grp() as load:
        pumpkin(-.35*s,.18,.21,2); pumpkin(.08*s,.25,.16,5)
    load.set((0,0,.46))
    straw(90,-.1,.1,1.4,.8,.47,row+2,.18)
    G.__exit__(); G.set((0,0,.025-.035*s),r=(0,.10*s,.12*s))
    wheel(.55,-.95,.07,(.05,.1,1)); straw(60,.2,-.8,1.9,.7,0,row+5,.13); blades([(random.Random(i).uniform(-1.1,1.1),random.Random(i+99).uniform(-.75,-.5),0) for i in range(60)],.32,.03,'grass',.8,row); return None
@rows('old-oven',1,1,4,3.8,.4,shadow=True,long=True)
def oldoven(row):
    skip=lambda a,f:(abs((a-1.5*PI+PI)%TAU-PI)<.42 and f<.50) or (-.5<((a+PI)%TAU-PI)<1.5 and f>.42+.16*S(a*7)); brickring(1.0,0,.32,2,'stone',.26,0,.05,.40); dome(.80,.98,.32,8,'brick',0,.05,.15,.24,skip,'soot'); boxes([(-.16,-.80,.32,.13,.16,.36),(.42*.75,-.80,.32,.13,.16,.36)],'brick',.02); boxes([(.08,-.82,.70,.62,.20,.12)],'stone',.025); brickring(.17,1.12,.42,4,'brick',.09,-.26,.22,.12); boxes([(.95,-.55,.02,.24,.12,.09,.5),(1.12,-.30,.02,.24,.12,.09,1.9),(.72,-.98,.02,.24,.12,.09,-.3),(-.98,-.72,.02,.24,.12,.09,.9)],'brick',.02); r=random.Random(4); blobs([(r.uniform(.6,1.25),r.uniform(-.7,.5),.07,.14,.11,.09,0,0,r.random()*6) for _ in range(9)],'moss',3,.2); boxes([(.08,-.92,.28,.74,.30,.08)],'stone',.03); disc(0,-.2,.32,.42,'soot',24,4); blades([(r.uniform(-1.2,1.2),r.uniform(-1.0,-.7),0) for _ in range(80)],.30,.03,'grass',.8,3); blades([(C(a)*1.05,S(a)*.95+.05,0) for a in (r.random()*TAU for _ in range(90))],.28,.03,'grass',.9,5); crown((.45,.45,.85),(.30,.28,.18),130,'leaf',.09,3,1.,.4); return None
@rows('flower-bed',4,1,2.5,2.8,.2,shadow=True,long=True)
def flowerbed(row):
    bot.planter(row)
    return None
@rows('pumpkin-patch',1,1,2.5,2.8,.2,shadow=True,long=True)
def ppatch(row):
    bot.planter(row,True)
    # Fruit stays round.
    for x,y,r,k in ((-.16,.12,.21,1),(.20,-.10,.17,4),(-.18,-.24,.12,7)):
        with rigid(y): pumpkin(x,y,r,k,.142)
    with rigid(-.36):
        A=bot.Garden(70)
        bot.trail(A,.19,-.36,.238,.27)
        A.draw()
    with ground(): blades([(random.Random(i).uniform(-.36,.36),random.Random(i+50).uniform(-.32,.32),.12) for i in range(16)],.22,.13,'leafo',1.6,4); return None
# ---- wild patches: 4 variations, 8 pictures each, from full to nearly empty
def patch(n,make,w=3.5,h=3,dy=.1,keep=(1.,.86,.72,.58,.45,.33,.22,.12)):
    def f(row):
        r=random.Random(row*31+7); P=[]; tries=0
        while len(P)<n and tries<4000:
            tries+=1; p=(r.uniform(-.62,.62),r.uniform(-.56,.56))
            if all((p[0]-q[0])**2+(p[1]-q[1])**2>(.92/math.sqrt(n))**2 for q in P): P.append(p)
        P.sort(key=lambda p:p[0]**2+p[1]**2); G=[]
        for i,(x,y) in enumerate(P):
            with rigid(y), Grp(x,y,0) as g: make(x,y,r,i+row*20)
            G.append(g)
        def at(t): k=max(1,round(len(G)*keep[min(7,int(t*8+.5))])); [g.hide(i>=k) for i,g in enumerate(G)]
        return at
    return dict(rows=4,frames=8,w=w,h=h,dy=dy,f=f,ground=True)
def p_wheat(x,y,r,i):
    for _ in range(3):
        a,b,h=x+r.uniform(-.09,.09),y+r.uniform(-.08,.08),r.uniform(.62,.86); l,m=r.uniform(-.13,.16),r.uniform(-.06,.06); top=(a+l,b+m,h); tube([(a,b,0),(a+l*.3,b,h*.55),top],.012,'straw',5); D=nrm(np.array([l*1.4,m,.5])); blobs([(top[0]+D[0]*.035*k+(.022 if k%2 else -.022),top[1]+D[1]*.035*k,top[2]+D[2]*.035*k,.022,.019,.036) for k in range(8)],'wheat',1,0); blades([tuple(np.array(top)+D*.05*k) for k in range(5)],.17,.008,'straw',.25,i+_)
    blades([(x+r.uniform(-.1,.1),y+r.uniform(-.08,.08),0) for _ in range(5)],.40,.026,'straw',.7,i)
def p_pots(x,y,r,i):
    a=r.random()*TAU; k=i%5
    if k in(0,3): s=r.uniform(.17,.23); M=(r.uniform(-.7,.7),r.uniform(-.9,.1),1); lathe([(0,0),(s*.8,0),(s,.05),(s*1.02,s*1.0),(s*1.12,s*1.05),(s*.94,s*1.0),(s*.88,.06),(0,.04)],'copper',(x,y,.02),30,M); v=nrm(np.array(M)); p=np.array([x,y,.02])+v*s*.8; q=nrm(np.cross(v,[C(a),S(a),.3])); tube([tuple(p+q*s),tuple(p+q*(s+.16)),tuple(p+q*(s+.30))],[.022,.018,.022],'iron',6)
    elif k==1: s=.19; lathe([(0,0),(s*.4,.02),(s,.07),(s*1.05,.05),(0,-.02)],'copperp',(x,y,.06),30,(r.uniform(-.4,.4),-.4,1)); blob((x,y-.01,.11),.03,'brass',0,1,2)
    elif k==2: d=(C(a)*.17,S(a)*.15); tube([(x-d[0],y-d[1],.05),(x+d[0]*.4,y+d[1]*.4,.09),(x+d[0]*1.2,y+d[1]*1.2,.06)],.016,'copper',7); lathe([(0,0),(.055,.01),(.075,.05),(.066,.05),(.045,.02),(0,.015)],'copper',(x+d[0]*1.4,y+d[1]*1.4,.04),18,(.2,-.3,1))
    else: s=.15; lathe([(0,0),(s*.9,0),(s*1.05,.10),(s*.8,.20),(s*.35,.25),(0,.26)],'copper',(x,y,0),26,(r.uniform(-.3,.3),-.2,1)); tube([(x+s*.9,y,.10),(x+s*1.5,y-.02,.18),(x+s*1.8,y-.02,.23)],[.035,.024,.02],'copper',7); tube([(x-s*.6,y,.22),(x,y,.38),(x+s*.6,y,.22)],.013,'iron',6)
def p_stone(x,y,r,i):
    s=r.uniform(.15,.25)
    stone((x,y,s*.42),(s,s*.86,s*.72),i+3,'lichen' if i%3 else 'stone')
def p_logs(x,y,r,i):
    a=r.uniform(-.9,.9)+(PI/2 if i%4==0 else 0); L=r.uniform(.26,.40); q=r.uniform(.07,.115); d=(C(a)*L,S(a)*L); z=q*.8+.09*(i%3==0); tube([(x-d[0],y-d[1],z),(x,y,z+.02),(x+d[0],y+d[1],z)],[q,q*1.05,q*.95],'bark',14); u=np.array([d[0],d[1],0])/L; [lathe([(0,0),(q*.90,0),(0,.012)],'pale',(x+e*d[0]*1.0,y+e*d[1]*1.0,z),16,tuple(e*u)) for e in(-1,1)]
    if i%2: tube([(x,y,z+q*.5),(x-d[1]*.4,y+d[0]*.4,z+.22),(x-d[1]*.5+.05,y+d[0]*.5,z+.34)],[.035,.022,.010],'bark',6)
def p_salt(x,y,r,i): crystal((x,y,.024),r.uniform(.16,.32),i+3)
def p_beet(x,y,r,i): root((x,y,.027),.121,i)
# Leave real transparent gutters for the ?15 px variation offsets in pack.py,
# including the long shadows cast by the wheat when the sun is on its left.
R['ore-wheat']=patch(16,p_wheat,4.5,3.5,.35); R['ore-old-kitchenware']=patch(11,p_pots,4,3.5); R['ore-fieldstone']=patch(12,p_stone); R['ore-fallen-timber']=patch(10,p_logs); R['ore-salt']=patch(13,p_salt); R['ore-sugar-beet']=patch(10,p_beet,3.5,3,.2)

from hot_drinks import sprig
R['ore-tea-leaf']=patch(6,lambda x,y,r,i:sprig(x,y,0,r.uniform(.34,.54),False,False,i),4,3.5,.22)
R['ore-coffee-cherry']=patch(5,lambda x,y,r,i:sprig(x,y,0,r.uniform(.48,.68),True,False,i),4,3.5,.22)
