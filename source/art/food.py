
"""Every item as a small model, about two units wide. The same pieces are used inside the machines (small=...)."""
from kit import *
import botany as bot, produce as prd, kitchen as bake
B={}
def item(f): B[f.__name__.replace('_','-')]=f; return f
# ---- shared food
def loaf(p=(0,0,0),s=1.,cuts=True,seed=1,sub=5):
    """a round country loaf: flat bottom, split along the scores, dark ridges"""
    def heat(V): return np.clip(.40+V[:,2]*.42+.9*np.maximum(0,ear(V)),0,1)
    def cutd(V): return np.min([np.abs(V[:,0]*.92+V[:,1]*.38-c-.10*np.sin(V[:,1]*3)) for c in(-.44,0.,.44)],0)
    def ear(V): d=cutd(V); return np.exp(-((d-.13)/.05)**2)*(V[:,2]>.25)
    def shape(V):
        V=V.copy(); u=V[:,2]>.05
        if cuts: d=cutd(V); k=np.clip((V[:,2]-.10)*2.2,0,1); V*= (1+k*(.075*np.exp(-((d-.13)/.055)**2)-.115*np.exp(-(d/.075)**2)))[:,None]
        V[:,2]=np.where(V[:,2]<-.30,-.30-(V[:,2]+.30)*-.12,V[:,2]); return V
    al=lambda V:np.where(cutd(V)<.075,np.where(V[:,2]>.22,.10,heat(V)),heat(V)) if cuts else np.clip(.42+V[:,2]*.45,0,1)
    x,y,z=p; return blob((x,y,z+.32*s),(1.*s,.94*s,.74*s),'crust',.045,1.5,sub,(0,0,.35*seed),al,shape,seed*3.)
def bun(p,s,m='dough',seed=0,q=.72): return bake.roll(p,s,m,seed,q)
def tart(p,s,baked=True,sub=1):
    """a fluted case with overlapping apple slices"""
    x,y,z=p; n=26; V=[];pr=[(0,.0),(.78,.0),(.98,.40),(1.04,.43),(1.0,.47),(.90,.40),(.86,.28),(0,.28)]; k=len(pr); N=n*4
    for i in range(N):
        a=i*TAU/N; f=1+.035*math.cos(a*n)
        for j,(r,h) in enumerate(pr): V.append((math.cos(a)*r*(f if 0<j<6 else 1)*s,math.sin(a)*r*(f if 0<j<6 else 1)*s,h*s))
    al=np.tile([.3,.3,.45,.8,.85,.6,.4,.4],N) if baked else 0.
    mesh(V,[(i*k+j,((i+1)%N)*k+j,((i+1)%N)*k+j+1,i*k+j+1) for i in range(N) for j in range(k-1)],'bakedp' if baked else 'dough',0,60,Matrix.Translation(p),al=al)
    lathe([(0,.29*s),(.86*s,.29*s),(.84*s,.32*s),(0,.34*s)],'caramel' if baked else 'creamf',p,40)
    for R,c,o in((.62,17,0.),(.33,10,.2),(.10,4,.5)):
        L=[]
        for i in range(c):
            a=i*TAU/c+o; M=Matrix.Translation(Vector(p)+Vector((math.cos(a)*R*s,math.sin(a)*R*s,(.36+(.62-R)*.12)*s)))@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(.50,4,'X')@Matrix.Rotation(-.18,4,'Y'); u=np.linspace(-1.25,1.25,9); w=.21*s; o_=[(math.sin(t)*w*1.0*0+math.cos(t)*w,math.sin(t)*w) for t in u]; q=[(max(0,math.cos(t))*w*.12-.02*s,math.sin(t)*w*.86) for t in u[::-1]]
            plate([o_+q],.055*s,'caramel' if baked and i%5==0 else('slice' if baked else 'sliceraw'),M,.008*s)
SPEC['slice']=lambda g:gloss(g,(.88,.50,.13),.12,(.97,.72,.28),1.,.4); SPEC['sliceraw']=lambda g:soft(g,(.97,.84,.52),.3,.4,None,5,.1,.3)
def appl(p,s,seed=0,lf=True):
    def f(V): V=V.copy(); r=np.hypot(V[:,0],V[:,1]); V[:,2]-=.42*np.exp(-(r/.26)**2)*(V[:,2]>0)-.22*np.exp(-(r/.24)**2)*(V[:,2]<0); q=1.04+.15*V[:,2]; V[:,0]*=q; V[:,1]*=q; return V
    x,y,z=p; blob((x,y,z+.86*s),(s,s,.92*s),'apple',.03,1.1,4,(.15*math.sin(seed),.2*math.cos(seed*2),seed),None,f,seed*5.); tube([(x,y,z+1.3*s),(x+.05*s,y,z+1.62*s),(x+.16*s,y+.02,z+1.92*s)],[.05*s,.035*s,.06*s],'bark',8)
    lathe([(0,0),(.10*s,.01*s),(.20*s,.09*s),(.22*s,.13*s)],'limeg',(x,y,z+1.36*s),18,wob=.12)
    if lf: leaf1((x+.10*s,y,z+1.66*s),.72*s,(.5,.1,.35),'leaf')
def leaf1(p,L,d,m='leaf',w=.42):
    M=frame(p,(0,0,1),(d[0],d[1],0)); V=[];n=9
    for i in range(n):
        f=i/(n-1); W=w*L*math.sin(math.pi*f**.8)**.8; h=d[2]*L*(f-.9*f*f)
        for k,u in enumerate((-1,-.5,0,.5,1)): V.append((f*L,u*W*.5+.0*k,h+abs(u)*W*.28))
    o=mesh(V,[(i*5+k,(i+1)*5+k,(i+1)*5+k+1,i*5+k+1) for i in range(n-1) for k in range(4)],m,0,180,M); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.02*L; return o
sack=bake.sack
choco=bake.candy
def cakes(p,s,tiers=3,garnish=True):
    x,y,z=p; h=z
    for i in range(tiers):
        R=(1.0-.29*i)*s; H=.50*s; lathe([(0,0),(R*.98,0),(R,.03*s),(R,H-.06*s),(R*.95,H),(0,H)],'creamf',(x,y,h),64,wob=.012); n=int(24*(1-.25*i))
        for a in np.arange(n)*TAU/n:
            bake.piping((x+math.cos(a)*R,y+math.sin(a)*R,h),.081*s,a)
        bake.ganache((x,y,h+H),R,s,i+3)
        h+=H+.04*s
        if garnish and i<tiers-1:
            q=(R+(1.0-.29*(i+1))*s)/2; m=int(10-3*i); [cher((x+math.cos(a)*q,y+math.sin(a)*q,h),.085*s,False) for a in (np.arange(m)+.5)*TAU/m]
    if garnish:
        for a in np.arange(7)*TAU/7:
            bake.piping((x+math.cos(a)*.256*s,y+math.sin(a)*.256*s,h),.14*s,a)
        bake.piping((x,y,h),.16*s)
        cher((x,y,h+.165*s),.17*s,True)
def cher(p,s,stem=True):
    x,y,z=p; blob((x,y,z+s*.9),s,'cherry',.03,1,3,fn=lambda V:np.c_[V[:,:2],V[:,2]-.25*np.exp(-(np.hypot(V[:,0],V[:,1])/.3)**2)*(V[:,2]>0)])
    if stem: tube([(x,y,z+s*1.5),(x+.2*s,y,z+s*2.6),(x+.9*s,y+.2*s,z+s*3.6)],[.06*s,.05*s,.09*s],'leafd',6)
def sheaf(p,s,n=70,seed=0,ears=True):
    x,y,z=p; r=random.Random(seed); T=[];E_=[]
    for i in range(n):
        a=r.uniform(0,TAU); q=r.random()**.5; bx,by=math.cos(a)*q,math.sin(a)*q; P=[(x+bx*.42*s,y+by*.42*s,z),(x+bx*.16*s,y+by*.16*s,z+.62*s),(x+bx*.62*s,y+by*.62*s,z+(1.45-.25*q)*s)]; T.append(P); d=nrm(np.array(P[2])-np.array(P[1])+np.array([bx*.25*s,by*.25*s,-.05*s])); E_.append((np.array(P[2]),d))
    for P in T: tube(P,.020*s,'straw',5)
    L=[]
    for c,d in E_:
        M=frame((0,0,0),tuple(d)); e=M.to_euler()
        for j in range(5):
            for w in range(3): t=w*TAU/3+j*.9; o=M@Vector((math.cos(t)*.045*s,math.sin(t)*.045*s,j*.075*s)); L.append((*(c+np.array(o)),.036*s,.036*s,.066*s,*e))
    blobs(L,'wheat',1); blades([tuple(c+d*.30*s) for c,d in E_],.24*s,.012*s,'straw',.5,seed,2); ring((x,y,z+.62*s),.20*s,.045*s,'rope',n=24,k=6); ring((x,y,z+.69*s),.20*s,.04*s,'rope',n=24,k=6)
def jar(p,s,m,lid=True,fill=.80,h=1.35):
    x,y,z=p; lathe([(0,.04*s),(.56*s,.04*s),(.62*s,.12*s),(.62*s,h*fill*s),(0,h*fill*s)],m,p,40); lathe([(0,0),(.64*s,0),(.70*s,.08*s),(.70*s,(h-.25)*s),(.58*s,(h-.08)*s),(.58*s,h*s)],'glass',p,44); ring((x,y,z+h*s),.585*s,.035*s,'glass',n=40,k=8)
    return z+h*s
def cocoapod(p,s,rz=0.,m='cocoa'):
    x,y,z=p; n=60;k=26;V=[]
    for j in range(k):
        f=j/(k-1); r=math.sin(math.pi*min(1,f*1.02))**.62*(1-.18*f)*.46
        for i in range(n): a=i*TAU/n; q=r*(1+.075*math.cos(a*10)); V.append(((f-.5)*2.1,math.cos(a)*q,math.sin(a)*q))
    mesh([(a*s,b*s,c*s) for a,b,c in V],[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k-1) for i in range(n)],m,0,180,Matrix.Translation((x,y,z+.44*s))@Matrix.Rotation(rz,4,'Z')); c,d=math.cos(rz),math.sin(rz); tube([(x-c*1.03*s,y-d*1.03*s,z+.44*s),(x-c*1.3*s,y-d*1.3*s,z+.52*s)],[.07*s,.10*s],'bark',8)
def egg(p,s,m='egg',rot=(1.35,0,.5)): blob((p[0],p[1],p[2]+s*.74),(s*.76,s*.76,s),m,0.,1,4,rot,None,lambda V:np.c_[V[:,:2]*(1-.14*V[:,2:3]),V[:,2]])
def plateware(p,s,m='china'): x,y,z=p; lathe([(0,.02*s),(.55*s,0),(.62*s,.03*s),(1.*s,.14*s),(.99*s,.17*s),(.60*s,.07*s),(0,.05*s)],m,p,56); ring((x,y,z+.157*s),.985*s,.016*s,'gold',n=56,k=6); ring((x,y,z+.082*s),.66*s,.009*s,'gold',n=56,k=6)
# ---- raw
@item
def wheat(): K.stack or None; g=Grp(); g.__enter__(); sheaf((0,0,0),1.15); g.__exit__(); g.set((-.45,.25,-.1),(.12,.38,0))
@item
def salt():
    for i,p in enumerate(((-.1,.12,.29),(-.53,.04,.04),(.49,-.05,.18),(.08,-.44,.03))):
        prd.crystal(p,(.89,.62,.63,.48)[i],21+i)
    r=random.Random(2)
    boxes([(r.uniform(-.93,.95),r.uniform(-.85,-.54),.02,k,k,k,r.random()*3,r.random()) for k in (r.uniform(.023,.13) for i in range(55))],'halite',.002)
@item
def fieldstone():
    for p,r,s in(((-.42,.12,.40),(.62,.52,.46),3),((.48,.05,.36),(.54,.50,.40),8),((.02,-.42,.27),(.46,.38,.32),14),((.05,.18,.86),(.46,.42,.34),21)): prd.stone(p,r,s)
@item
def old_kitchenware():
    vessel(0,.1,0,[(.62,0),(.80,.10),(.86,.72),(.92,.80)],.05,'copper',wob=.06); disc(0,.1,.16,.76,'soot'); tube([(.84,.0,.62),(1.2,-.12,.74),(1.66,-.25,.80)],[.07,.055,.07],'iron',10); bolts([(.86,.04,.60),(.92,-.03,.60)],'brass',.05,(1,0,0)); tube([(-.15,.35,.30),(-.55,.30,1.15),(-.80,.22,1.62),(-.98,.1,1.52)],.045,'steel',10); blob((.02,.30,.38),(.30,.26,.20),'steel',0,1,3)
    lathe([(0,0),(.40,0),(.46,.05),(.40,.09),(.10,.16),(.09,.24),(0,.26)],'copper',(-.62,-.62,.06),40,(-.18,-.42,.9))
def logs(L,r=.2):
    for a,b,s in L: a,b=np.array(a,float),np.array(b,float); d=nrm(b-a); tube([a,(a+b)/2+[0,0,.015],b],[r*s,r*s*1.05,r*s*.96],'bark',14,al=0); [lathe([(0,-.004),(r*s*.86,-.004),(r*s*.84,.014),(0,.018)],'pale',tuple(q),20,tuple(e)) for q,e in((a,-d),(b,d))]
@item
def firewood():
    # Split ends and growth rings, visible even at inventory size.
    u=Vector((.69,.72,0)).normalized(); side=Vector((u.y,-u.x,0)); up=Vector((0,0,1))
    middle=Vector((0,0,.48))
    for i,(sx,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        A=middle+.231*(sx*side+sz*up)-(.80+.045*(i%3))*u; B=A+u*(1.62+.05*i)
        logs([(A,B,1.)],.235)
        for r in(.060,.108,.166): ring(A-u*.017,r,.007,'oak',tuple(-u),28,5)
        tube([A-u*.025,A-u*.025+Vector((.032,-.04,.08)),A-u*.025+Vector((.06,-.07,.14))],.008,'bark',6)
        for j in range(6):
            angle=.28+.49*j; offset=(side*math.cos(angle)+up*math.sin(angle))*.227
            tube([A+offset,A+.53*u+offset*1.07,B+offset*.96],[.009,.017,.010],'oak' if j%3 else 'bark',6)
    for along in (-.05,.03):
        rope=[]
        for i,(sx,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for a in np.linspace(i*math.pi/2,(i+1)*math.pi/2,10):
                rope.append(middle+along*u+side*(.231*sx+.255*math.cos(a))+up*(.231*sz+.255*math.sin(a)))
        tube(rope+rope[:1],.038,'rope',8)
@item
def sugar_beet():
    with Grp(0,0,.6) as g:
        prd.root((0,0,.61),.56,6)
    g.set((-.05,.1,-.1),(.19,.90,0))
# ---- parts
@item
def plank(): g=Grp(); g.__enter__(); boxes([(0,.30,0,2.1,.46,.15,.05),(-.02,-.28,.0,2.1,.46,.15,-.03),(.05,.02,.155,2.05,.46,.15,.22)],'pale',.02); bolts([(-.85,-.17,.305),(.92,.22,.305)],'iron',.035); g.__exit__(); g.set((0,0,0),(0,0,.42))
@item
def hearth_brick(): boxes([(-.50,.10,0,.92,.46,.32,.35),(.42,-.22,0,.92,.46,.32,.10),(.35,.42,0,.92,.46,.32,.5),(-.02,.06,.33,.95,.47,.32,-.28),(.02,.12,.66,.90,.46,.32,.42)],'brick',.035)
@item
def copper_sheet(): boxes([(.05,.12,0,1.55,1.15,.07,.32),(-.03,.0,.08,1.5,1.12,.07,.12)],'copper',.02); boxes([(-.05,-.06,.16,1.45,1.1,.06,-.14)],'copper',.02); bolts([(-.65,-.38,.22),(.52,-.55,.22),(.60,.36,.22),(-.55,.52,.22)],'brass',.045)
@item
def crank(): gear((-.12,.05,.14),.92,16,.20,'copperp',(.10,-.18,1),5); tube([(-.12,.05,.36),(.42,-.32,.50),(.80,-.58,.56)],[.10,.085,.08],'iron',12); cyl(.80,-.58,.52,.075,.18,'iron'); lathe([(0,0),(.12,0),(.17,.18),(.13,.42),(.17,.60),(.10,.70),(0,.72)],'red',(.80,-.58,.68),24)
@item
def kitchen_timer():
    lathe([(0,0),(.88,0),(.96,.08),(.96,.34),(.86,.44),(.80,.44)],'ered',(0,0,0),56); lathe([(0,.40),(.82,.40),(.82,.43),(0,.43)],'dial',(0,0,0),56); ring((0,0,.44),.85,.055,'brass'); boxes([(math.cos(a)*.68,math.sin(a)*.68,.43,.13 if i%3==0 else .07,.035,.012,a) for i,a in enumerate(np.arange(12)*TAU/12)],'ink',.002)
    g=Grp(0,0,.45); g.__enter__(); lathe([(0,0),(.20,0),(.20,.10),(.12,.16),(0,.16)],'brass',(0,0,.44),28); plate([[(-.07,-.12),(.07,-.12),(.025,.58),(-.025,.58)]],.04,'ered',Matrix.Translation((0,0,.50)),.006); g.__exit__(); g.set(r=(0,0,-.75)); boxes([(0,1.02,.12,.34,.16,.18)],'brass',.03)
@item
def mixer_motor():
    lathe([(0,0),(.50,0),(.60,.08),(.62,.85),(.52,1.02),(.36,1.10),(0,1.12)],'ecream',(-.62,.05,.62),48,(1,-.12,0)); [ring((-.62+.25*i+.12,.05-.03*i,.62),.622,.022,'copperp',(1,-.12,0),48,8) for i in range(4)]; lathe([(0,0),(.10,0),(.10,.62),(.07,.66),(0,.66)],'steel',(.48,-.08,.62),20,(1,-.12,0)); gear((.86,-.13,.62),.36,12,.12,'copperp',(1,-.12,0),0); boxes([(-.05,.0,0,1.1,.95,.12),(-.38,.0,.1,.12,.7,.3),(.28,.0,.1,.12,.7,.3)],'iron',.02); bolts([(-.5,-.38,.12),(.4,-.38,.12),(.4,.38,.12)],'brass',.05); tube([(-.35,-.52,.75),(-.55,-.85,.50),(-.3,-1.0,.10)],.05,'rope',8)
@item
def salt_glass(): 
    for i in range(3): M=Matrix.Translation((-.10+.18*i,.42-.34*i,.04))@Matrix.Rotation(.12*i-.1,4,'Z')@Matrix.Rotation(1.20,4,'X'); plate([rrect(1.55,1.35,.08,0,.68)],.07,'pane',M,.015); plate([rrect(1.55,1.35,.08,0,.68),rrect(1.47,1.27,.06,0,.68)],.075,'emint',M,.004)
    boxes([(0,.1,0,1.8,.14,.10,.1),(0,-.32,0,1.8,.14,.10,.1)],'oak',.015)
@item
def thermostat():
    g=Grp(0,0,.4); g.__enter__(); lathe([(0,0),(.80,0),(.86,.06),(.86,.24),(.78,.32),(.72,.32)],'brass',(0,0,0),56); lathe([(0,.27),(.74,.27),(.74,.29),(0,.29)],'dial',(0,0,0),56); V=lambda a,r:(math.cos(a)*r,math.sin(a)*r)
    for i,(a,b,m) in enumerate(((3.6,2.6,'eblue'),(2.5,1.5,'emint'),(1.4,-.45,'ered'))): plate([[V(t,.66) for t in np.linspace(a,b,10)]+[V(t,.50) for t in np.linspace(b,a,10)]],.015,m,Matrix.Translation((0,0,.29)),.002)
    plate([[(-.035,-.14),(.035,-.14),(.012,.60),(-.012,.60)]],.03,'ink',Matrix.Translation((0,0,.33))@Matrix.Rotation(-.95,4,'Z'),.004); lathe([(0,.3),(.07,.3),(.07,.38),(0,.40)],'brass',(0,0,0),20); lathe([(0,.36),(.5,.35),(.76,.31)],'glass',(0,0,0),40); g.__exit__(); g.set((-.12,.18,.38),(.42,.0,.15)); tube([(.10,-.62,.30),(.22,-.95,.18),(.62,-1.12,.13),(1.15,-.92,.12)],[.08,.06,.05,.05],'copperp',10); lathe([(0,0),(.11,0),(.11,.34),(0,.42)],'steel',(1.08,-.95,.12),16,(1,.38,0))
@item
def fine_china(): plateware((0,0,0),1.05); plateware((.02,.02,.14),1.0); plateware((-.02,0,.28),.96); lathe([(0,.0),(.26,.0),(.24,.05),(.42,.26),(.46,.50),(.43,.50),(.38,.28),(.2,.10),(0,.09)],'china',(-.02,0,.35),44); ring((-.02,0,.85),.445,.016,'gold',n=44,k=6); ring((.50,-.02,.62),.14,.032,'china',(0,1,.1),24,8)
@item
def gift_box(): boxes([(0,0,0,1.45,1.2,.62,.28)],'cream2',.03); boxes([(0,0,.62,1.55,1.3,.22,.28)],'cream2',.03); boxes([(0,0,-.005,.20,1.32,.86,.28),(0,0,-.005,1.57,.20,.86,.28)],'ribbon',.008); [tube([(0,0,.86),(.32*c,.32*s,1.20),(.62*c,.62*s,1.06),(.45*c,.45*s,.88),(0,0,.86)],[.03,.085,.10,.085,.03],'ribbon',10) for c,s in((.96,.28),(-.96,-.28),(.4,-.9))]; blob((0,0,.92),(.13,.13,.10),'ribbon',.05,1,3)
SPEC['cream2']=lambda g:cloth(g,(.86,.76,.56),.6,14)
# ---- food
@item
def flour():
    sack((0,.05,0),1.0,'paper','flour')
    bake.scatter((-.56,-.73,.016),.56,.24,k=.031,n=1020)
    bake.scatter((.62,-.75,.011),.38,.29,k=.026,n=590)
    boxes([(.0,-.82,.33,.52,.03,.32)],'ribbon',.004)
    for x in (-.09,0,.09):
        tube([(x,-.842,.37),(x,-.842,.61)],[.022,.009],'wheat',7)
@item
def bran(): bake.pile((0,0,.024),1.,.85,.67,'branf',1420,.119)
SPEC['branf']=lambda g:leaf(g,(.44,.20,.065),(.74,.45,.19))
@item
def levain():
    jar((0,0,0),1.12,'starter',True,.66)
    bake.foam((0,0,.996),.682,.159,36,n=205)
    ring((0,0,.72),.80,.035,'cred',n=44)
    # The loose linen cover has slipped back over the far side of the lip.
    def napkin(a,row):
        r,h=row
        v=math.sin(11*a+.4)+.53*math.cos(17*a)
        k=r*(1+.025*v+.054*math.sin(4*a))
        return k*math.cos(a),k*math.sin(a),h+.041*r*v+.09*math.sin(3*a)*r*r,r
    prd.shell((.085,.25,1.58),'starter-cloth',116,[(0,.038),(.38,.032),(.565,.009),(.64,-.016),(.69,-.093),(.749,-.169)],napkin,(.08,-.28,1),72)
def linen_top(g):
    weave=g.noise(124,2)
    color=g.mix(g.ramp(g.a,[(.582,0.),(.592,1.),(.624,1.),(.633,0.),(.692,0.),(.702,1.),(.721,1.),(.732,0.)]),(.92,.795,.574),(.56,.056,.02))
    g.bsdf(Base_Color=color,Normal=g.bump(weave,.56,.014),Roughness=.83)
SPEC['starter-cloth']=linen_top
SPEC['starter']=bake.whip_bubbles
@item
def dough():
    bake.dough((0,0,.536),(.99,.91,.69))
    bake.dusting((.08,-.72,.016),1.14,.40,.036,drag=True)
    bake.scatter((-.76,.06,.02),.35,.59,n=230)
@item
def country_loaf(): loaf((0,0,0),1.05)
@item
def compost():
    bake.pile((0,0,.037),1.,.84,.71,'compost',780,.103)
    tube([(0,-.05,.72),(.03,-.07,1.05),(0,-.10,1.28)],[.05,.045,.03],'grass',8); leaf1((0,-.10,1.26),.60,(.9,-.3,.7),'grass',.55); leaf1((0,-.10,1.26),.60,(-.9,-.1,.8),'grass',.55)
@item
def butter(): boxes([(0,0,0,2.1,1.35,.08,.25)],'pale',.05); g=Grp(); g.__enter__(); boxes([(.20,.02,.08,1.05,.72,.62)],'butter-cut',.024); bake.curl(); boxes([(-.52,.0,.08,.15,.72,.62,0,0,-.18),(-.80,-.04,.09,.15,.72,.60,.05,0,-1.15)],'butter-cut',.017); g.__exit__(); g.set(r=(0,0,.25))
@item
def cheese():
    a0,a1=-.95,-1.9+TAU; lathe([(0,0),(.95,0),(1.02,.10),(1.02,.52),(.95,.62),(0,.62)],'rind',(0,0,0),56,arc=(a0,a1)); lathe([(0,.012),(.985,.012),(.985,.608),(0,.608)],'cheese',(0,0,0),56,arc=(a0-.012,a1+.012)); g=Grp(); g.__enter__(); w=(.0,.72); lathe([(0,0),(.95,0),(1.02,.10),(1.02,.52),(.95,.62),(0,.62)],'rind',(0,0,0),14,arc=w); lathe([(0,.012),(.985,.012),(.985,.608),(0,.608)],'cheese',(0,0,0),14,arc=(w[0]-.02,w[1]+.02)); g.__exit__(); g.set((.05,-.62,0),(0,0,-1.72)); r=random.Random(1)
    M=lambda a,q,z:(math.cos(a)*q,math.sin(a)*q,z); blobs([(*M(a0-.02,q,z),s,.02,s,0,0,a0) for q,z,s in((.35,.35,.07),(.62,.20,.09),(.75,.44,.06))]+[(*M(a1+.02,q,z),s,.02,s,0,0,a1) for q,z,s in((.40,.22,.08),(.68,.40,.08))],'rind',2)
@item
def apple(): appl((-.42,.12,0),.68,1); appl((.52,-.18,0),.64,4,False)
@item
def pastry():
    r=random.Random(2)
    for i in range(7): z=.085*i; boxes([(r.uniform(-.02,.02),r.uniform(-.02,.02),z,1.75-.03*i,1.25-.02*i,.055,.22+r.uniform(-.02,.02))],'dough',.024); boxes([(0,0,z+.055,1.72-.03*i,1.22-.02*i,.030,.22)],'butter',.01)
    M=Matrix.Translation((-.50,.08,.60))@Matrix.Rotation(.22,4,'Z'); n=14; V=[]
    for j in range(n):
        f=j/(n-1)*math.pi*1.12; q=.20
        for y in(-.60,.60): V+=[(-.0+q*math.sin(f)*1.0-.62*0+(.55-.55*math.cos(f)*.5) if 0 else (.35*f/math.pi*1.2-.1),y,q*math.sin(f)+.02)]
    o=mesh(V,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(n-1)],'dough',0,180,M); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.05
    bake.scatter((.336,.06,.595),.405,.46,k=.016)
@item
def raw_tart(): tart((0,0,0),1.04,False)
@item
def orchard_tart(): tart((0,0,0),1.08,True)
def shreds(m,n=95,r=1.,h=.7,w=.045,L=.42):
    q=random.Random(6)
    for i in range(n): a=q.random()*TAU; R=q.random()**.6*r; b=q.random()*TAU; z=h*(1-(R/r)**1.7)+.05; x,y=math.cos(a)*R,math.sin(a)*R*.85; tube([(x-math.cos(b)*L/2,y-math.sin(b)*L/2,z-.05),(x,y,z+.07),(x+math.cos(b)*L/2,y+math.sin(b)*L/2,z-.04)],[w*.6,w,w*.6],m,6)
@item
def beet_pulp():
    bake.pile((0,0,.035),.91,.79,.57,'pulp',720,.095)
    r=random.Random(3)
    for j in range(215):
        a,q,b=r.random()*TAU,r.random()**.5,r.random()*TAU
        def pt(t):
            x=.87*q*math.cos(a)+t*.205*math.cos(b)
            y=.76*q*math.sin(a)+t*.205*math.sin(b)
            return (x,y,max(.014,.65*(1-(x*x+y*y*1.31)**.75)+.052*math.sin(j+t*4)))
        tube([pt(t) for t in (-1,-.5,0,.5,1)],[.008,.027,.021,.006],('pulp','pulp','beet','bran')[j%4],4,False)
    for a in(-.3,.6,1.4): leaf1((.23,.10,.547),.54,(math.cos(a),math.sin(a),.40))
SPEC['pulp']=lambda g:soft(g,(.80,.62,.60),.5,.35,(.42,.22,.22),8,.3,.2,.35)
@item
def sugar():
    bake.pile((0,0,.02),1.05,.92,.21,'sugar',2140,.047)
    boxes([(-.34,.12,.10,.50,.50,.51,.3),(.30,.18,.11,.50,.50,.5,-.2),(-.02,-.36,.10,.5,.51,.50,.7),(.0,.12,.60,.5,.5,.5,.15)],'sugar',.012)
    bake.scatter((0,.12,1.10),.24,.23,'sugar',230,.022)
@item
def caramel():
    s=.62
    for i,(x,y,z,a) in enumerate(((-.46,.20,0,.2),(.36,.26,0,-.3),(-.04,-.42,0,.55),(-.04,.06,.46,.05))):
        with Grp() as g:
            boxes([(0,0,0,s,s,s*.72)],'toffee-cut',.034)
            boxes([(0,0,.434,s*.969,s*.976,.026)],'caramel',.012)
            bake.scatter((.02,-.02,.461),.23,.21,'halite',21,.029)
        g.set((x,y,z),(0,0,a))
SPEC['scar']=lambda g:soft(g,(.62,.46,.27),.9,.05,(.34,.21,.10),12,.4,0,.3)
SPEC['limeg']=lambda g:soft(g,(.42,.44,.07),.35,.2,(.20,.24,.03),6,.2,.4,.3)
hazel=bake.hazel
@item
def hazelnut(): hazel((-.48,.18,0),.58,rot=(.5,-.3,0)); hazel((.50,.16,0),.56,rot=(3.65,.22,.14)); hazel((.0,-.48,0),.55,rot=(-.91,.86,-.13)); leaf1((-.2,.55,.6),.9,(-.7,.6,.5),'leaf',.75); leaf1((.1,.5,.6),.8,(.8,.6,.4),'leaf',.75)
@item
def roasted_hazelnut():
    for i,p in enumerate(((-.62,.30,0),(.02,.42,0),(.64,.28,0),(-.34,-.24,0),(.34,-.28,0),(0,.08,.52))): hazel(p,.38,'nut',(i*1.3,i*.8,0),False)
    bake.scatter((0,-.56,.02),.99,.23,'bean',71,.053)
@item
def cocoa_pod():
    cocoapod((-.10,.38,.0),1.02,.35)
    g=Grp(); g.__enter__(); n=40;k=22;V=[]
    for j in range(k):
        f=j/(k-1); r=math.sin(math.pi*min(1,f*1.02))**.62*(1-.18*f)*.50
        for i in range(n): a=math.pi+i*math.pi/(n-1); q=r*(1+.075*math.cos(a*10)); V.append(((f-.5)*2.1,math.cos(a)*q,math.sin(a)*q+.5))
    F=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(k-1) for i in range(n-1)]; o=mesh(V,F,'cocoa',0,180); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.07; s.offset=-1
    mesh([((v[0])*.93,v[1]*.86,.5+(v[2]-.5)*.0-.03) for v in V],F,'cocoapulp',0,180)
    r=random.Random(2)
    seeds=[]
    for i in range(12):
        x=(i%6-2.5)*.255
        y=(-.124 if i<6 else .124)*(1-.6*x*x)
        k=r.uniform(.89,1.16)*(1-.36*x*x)
        seeds.append((x,y,.485+r.uniform(0,.065),.153*k,.124*k,.139*k,r.random(),r.random()*.4,r.uniform(-.8,.8)))
        tube([(x,y,.52),(x+.084,y*.67,.645),(x+.16,y*.43,.564)],[.007,.013,.003],'creamf',6)
    bake.seeds(seeds,'cocoapulp')
    tube([(-.81,0,.48),(-.36,.031,.59),(.11,-.013,.63),(.82,0,.48)],[.032,.048,.015,.005],'beet',7)
    g.__exit__(); g.set((.18,-.50,-.02),(-.30,0,.18))
@item
def roasted_cocoa():
    r=random.Random(5); L=[]
    for i in range(48): a=r.random()*TAU; q=r.random()**.55*.92; L.append((math.cos(a)*q,math.sin(a)*q*.85,.12+.62*(1-q**1.6),.225,.145,.105,r.uniform(-.6,.6),r.uniform(-.6,.6),r.random()*6))
    bake.pile((0,0,.073),.87,.72,.46,'bean',84,.189)
    bake.seeds(L,'bean')
@item
def praline(): choco((-.44,.16,0),.72,1); choco((.50,-.16,0),.70,0)
def chocbox(p,s,open_=True):
    x,y,z=p; g=Grp(x,y,z); g.__enter__(); w,d=1.9*s,1.35*s; boxes([(x,y,z,w,d,.07*s)]+[(x,y+e*(d/2),z,w,.06*s,.42*s) for e in(-1,1)]+[(x+e*(w/2),y,z,.06*s,d+.06*s,.42*s) for e in(-1,1)],'cream2',.012*s); boxes([(x,y,z+.07*s,w-.08*s,d-.08*s,.12*s)],'ribbon',.01*s)
    for i in range(6): lathe([(0,0),(.20*s,0),(.27*s,.12*s),(.255*s,.12*s),(.19*s,.02*s),(0,.02*s)],'dark',(x+(i%3-1)*.58*s,y+(i//3-.5)*.58*s,z+.19*s),18); choco((x+(i%3-1)*.58*s,y+(i//3-.5)*.58*s,z+.20*s),.33*s,(i*2+i//3)%3)
    if open_: h=Grp(x,y+d/2,z+.42*s); h.__enter__(); boxes([(x,y,z+.42*s,w+.1*s,d+.1*s,.07*s)],'cream2',.012*s); boxes([(x,y,z+.415*s,.20*s,d+.12*s,.085*s)],'ribbon',.004*s); h.__exit__(); h.set(r=(-1.75,0,0))
    g.__exit__(); return g
@item
def praline_box(): g=chocbox((0,-.25,0),1.05); g.set(r=(0,0,.16))
@item
def egg_(): egg((-.42,.12,0),.66,'egg',(1.2,0,.5)); egg((.45,.18,0),.66,'eggw',(1.3,0,-.5)); egg((.0,-.46,0),.64,'egg',(1.45,0,1.5)); blades([(math.cos(a)*q,math.sin(a)*q*.8,0) for a,q in((i*2.4,.25+.62*((i*37%100)/100)) for i in range(90))],.40,.045,'straw',1.8,3)
B['egg']=B.pop('egg-')
@item
def cherry(): 
    for x,y,e in((-.46,-.10,1),(.46,-.22,-1)): cher((x,y,0),.54,False); tube([(x,y,.80),(x+.10*e,y+.15,1.4),(.02,.35,2.0)],[.05,.04,.05],'grass',8)
    leaf1((.02,.35,1.95),1.05,(.9,.2,.1),'leaf',.52)
@item
def vanilla():
    for i,(a,o) in enumerate(((.30,.10),(.48,-.18),(.12,.34))): c,s=math.cos(a),math.sin(a); tube([(-1.15*c+o*-s,-1.15*s+o*c-.2,.10+.08*i),(-.4*c+o*-s,-.4*s+o*c-.12,.14+.08*i),(.5*c+o*-s,.5*s+o*c-.14,.12+.08*i),(1.15*c+o*-s,1.15*s+o*c-.05,.20+.08*i)],[.045,.085,.085,.03],'vanilla',10)
    x,y,z=-.15,.30,.42
    A=bot.Garden(4)
    A.bloom((x,y,z),(.13,-.42,1),.81,'orchid')
    A.draw()
@item
def cherry_jam(): t=jar((0,0,0),1.05,'jam',True,.88,1.25); lathe([(0,.10),(.60,.10),(.68,.02),(.72,-.10),(.92,-.30),(.95,-.33),(.90,-.30),(.66,-.06)],'cred',(0,0,t),60,wob=.13); ring((0,0,t-.07),.70,.035,'rope',n=40,k=6); boxes([(0,-.735,.38,.66,.02,.46)],'paper',.004); cher((-.02,-.80,.46),.11,False); cher((.72,-.75,0),.20,True)
@item
def sponge():
    for z in(0,.48): lathe([(0,0),(.96,0),(1.0,.06),(1.0,.30),(.96,.38),(0,.42)],'bakedp',(0,0,z),56,wob=.03,al=[.5,.5,.45,.30,.42,.40]); lathe([(0,.05),(1.018,.05),(1.018,.33),(0,.33)],'spongec',(0,0,z),56,wob=.009)
    lathe([(0,0),(.97,0),(1.03,.04),(.97,.08),(0,.08)],'creamf',(0,0,.41),56,wob=.05)
    r=random.Random(27)
    L=[]
    for i in range(3860):
        a=r.random()*TAU; q=r.random()**.81*.99; k=r.uniform(.002,.013)*(.77+.4*math.sin(a*2+q*7)**2)
        L.append((q*math.cos(a),q*math.sin(a),.9-.042*q+.004,k,k*.8,k*.55))
    blobs(L,'flour',1,.32)
@item
def banquet_cake(): cakes((0,0,0),1.05)
@item
def coin():
    def c(p,ax):
        lathe([(0,0),(.64,0),(.68,.03),(.68,.13),(.64,.16),(.56,.16),(.54,.13),(0,.13)],'gold',p,48,ax); M=frame(p,ax); boxes([],'gold') if 0 else None; L=[]
        for j in range(5):
            for e in(-1,1): q=M@Vector((e*.085,-.22+j*.12,.14)); L.append((*q,.045,.08,.03,*(M@Matrix.Rotation(-e*.6,4,'Z')).to_euler()))
        q=M@Vector((0,.40,.14)); L.append((*q,.045,.09,.03,*M.to_euler())); blobs(L,'gold',2,0); a,b=M@Vector((0,-.42,.14)),M@Vector((0,.3,.14)); tube([a,b],.02,'gold',6)
    c((-.35,.30,0),(0,0,1)); c((-.32,.27,.17),(.03,0,1)); c((.42,-.05,.02),(-.05,.02,1)); c((.10,-.42,.30),(.12,-.62,.78))
def mould(dirty):
    g=Grp(); g.__enter__(); w,d=1.95,1.35; plate([rrect(w,d,.16)]+[circ(.235,24,(i-1)*.60,(j-.5)*.60) for i in range(3) for j in range(2)],.09,'copper',Matrix.Translation((0,0,.30)),.02); ring((0,0,.34),.01,.005,'copper',n=6,k=4)
    for i in range(3):
        for j in range(2):
            x,y=(i-1)*.60,(j-.5)*.60; lathe([(0,.03),(.10,.05),(.19,.14),(.235,.34),(.25,.34),(.20,.12),(.1,.0),(0,-.01)],'copperp',(x,y,0),28)
            if dirty: disc(x,y,.24,.215,'choc',24,5,.05); tube([(x+.15,y-.15,.36),(x+.24,y-.24,.40),(x+.30,y-.34,.39)],[.05,.09,.05],'choc',8)
    boxes([(-w/2-.08,0,.31,.22,.42,.06),(w/2+.08,0,.31,.22,.42,.06)],'copper',.02); bolts([(-w/2+.10,.0,.39),(w/2-.10,.0,.39)],'brass',.04)
    if dirty: blob((.30,-.02,.38),(.38,.17,.055),'choc',.35,2.4,4); blob((-.62,.05,.38),(.17,.30,.05),'choc',.35,2.4,4)
    g.__exit__(); g.set(r=(.10,0,.25))
@item
def praline_mould(): mould(False)
@item
def used_mould(): mould(True)
# ---- fluids: each in its own vessel, so that the four white ones cannot be confused
@item
def spring_water():
    lathe([(0,.06),(.66,.06),(.80,1.0),(.72,1.0),(.62,.72),(0,.72)],'oak',(0,0,0),18,wob=.0); [ring((0,0,z),r,.035,'iron',n=40,k=6,sq=1.6) for z,r in((.25,.72),(.78,.79))]; disc(0,0,.88,.70,'water',40,8,.022); tube([(-.80,0,.95),(-.72,.1,1.45),(0,.18,1.78),(.72,.1,1.45),(.80,0,.95)],.035,'iron',8)
    lathe([(0,0),(.123,.02),(.19,.11),(.203,.21),(.165,.31),(.069,.47),(.01,.64),(0,.647)],'spring-drop',(.92,-.61,.034),52,(-.16,.11,1),ang=65)
    for x,y,z,r in ((.79,-.67,.79,.042),(1.07,-.52,.59,.06)):
        blob((x,y,z),r,'spring-drop',0,1,3)
def drop(g):
    # Reflected sky and dark horizon, with a small bright window and a lower caustic.
    def direction(v):
        return g.n('ShaderNodeVectorMath',{0:g.N,1:v},operation='DOT_PRODUCT').outputs['Value']
    z=g.add(.5,g.mul(.5,direction((0,.616,.788))))
    sky=g.ramp(z,[(0.,(.29,.92,1.)),(.24,(.022,.32,.48)),(.42,(.008,.068,.10)),(.49,(.028,.23,.36)),(.75,(.30,.68,.74)),(1.,(.53,.92,.98))])
    glint=g.ramp(direction((-.465,-.625,.626)),[(.967,0.),(.99,1.)])
    rim=g.ramp(direction((.24,-.879,-.41)),[(.89,0.),(.973,.8)])
    lit=g.add(glint,rim)
    edge=g.n('ShaderNodeFresnel',{'IOR':1.33}).outputs[0]
    bs=g.bsdf(Base_Color=g.mix(edge,sky,(.71,1.,1.)),Emission_Color=g.mix(lit,(0,0,0),(.87,.99,1.)),Emission_Strength=1.9,Roughness=.045,IOR=1.33,Coat_Weight=.9)
    clear=g.n('ShaderNodeBsdfTransparent')
    g.set(g.out.inputs[0],g.n('ShaderNodeMixShader',{0:g.add(.72,g.add(edge,lit)),1:clear.outputs[0],2:bs.outputs[0]}).outputs[0])
SPEC['spring-drop']=drop
@item
def milk():
    pr=[(.0,.0),(.44,.0),(.50,.06),(.50,.95),(.44,1.15),(.24,1.42),(.22,1.62),(.27,1.66),(.27,1.76)]; lathe([(0,.04),(.46,.05),(.46,.94),(.40,1.13),(.21,1.38),(0,1.38)],'milkw',(0,0,0),40); lathe(pr,'glass',(0,0,0),44)
    def lid(a,u):
        r,z=u
        d=r+.012*math.cos(a*21)*min(1.,max(0.,(1.84-z)*14))
        return d*math.cos(a),d*math.sin(a),z,0
    prd.shell((0,0,0),'ered',126,[(.259,1.7),(.303,1.69),(.284,1.809),(.245,1.837),(0,1.837)],lid)
    ring((0,0,1.832),.221,.01,'creamf')
    for z in (.085,.128,.937): ring((0,0,z),.498,.012,'clear')
    for a in np.arange(24)*TAU/24:
        tube([(.50*math.cos(a),.50*math.sin(a),z) for z in (.16,.27,.32)],[.004,.014,.002],'clear',6)
    lathe([(.498,.35),(.507,.375),(.509,.76),(.5,.776)],'paper',n=64)
    for z in (.395,.73): ring((0,0,z),.509,.014,'ered')
    for x in (-.078,0,.078):
        tube([(x,-.512,.431),(x,-.516,.688)],[.013,.007],'wheat',6)
        for i in range(4):
            tube([(x,-.514,.476+.041*i),(x+.034*(-1)**i,-.519,.508+.041*i)],[.017,.005],'wheat',6)
SPEC['milkw']=lambda g:soft(g,(.93,.90,.83),.25,.4,(.75,.68,.58),3,.03,.5,.05,.2); SPEC['skim']=lambda g:soft(g,(.62,.74,.80),.18,.3,(.38,.50,.58),3,.03,.6,.05,.2); SPEC['creamy']=lambda g:soft(g,(.97,.83,.50),.25,.5,(.80,.55,.22),4,.06,.5,.08,.3)
@item
def cream():
    lathe([(0,0),(.42,0),(.62,.18),(.66,.45),(.50,.80),(.42,1.02),(.52,1.18),(.48,1.18),(.38,1.02),(.40,.9),(0,.9)],'eblue',(0,0,0),48); disc(0,0,1.06,.42,'creamy',36,6,.03); ring((.70,0,.62),.27,.06,'eblue',(0,1,0),28,10)
    tube([(-.39,-.05,1.104),(-.54,-.079,1.14),(-.69,-.15,1.02),(-.81,-.16,.68),(-.84,-.17,.22),(-.842,-.17,.088)],[.151,.125,.082,.054,.047,.094],'creamy',22)
    def puddle(a,t):
        k=t*(1+.13*math.sin(4*a)+.054*math.sin(9*a))
        h=(.041+.024*math.cos(t*23)*math.exp(-t*3)+.084*math.exp(-t*19))*(1-t**15)
        return k*.51*math.cos(a),k*.415*math.sin(a),h,0
    prd.shell((-.84,-.17,.002),'creamy',76,np.linspace(.001,1,40),puddle)
    bake.foam((0,0,1.069),.4,.01,22,.24,n=62,dairy=True)
@item
def skimmed_milk(): lathe([(0,.10),(.62,.12),(.70,.62),(0,.62)],'skim',(0,0,0),48); lathe([(0,0),(.64,0),(.68,.10),(.78,.90),(.73,.90),(.66,.14),(0,.08)],'glass',(0,0,0),56); lathe([(0,.63),(.6,.63),(.665,.646),(.688,.681)],'skim',n=64,ang=75); bake.foam((0,0,.636),.648,.01,53,.35,n=145,dairy=True); [boxes([(math.cos(a)*.74,math.sin(a)*.74,.12,.03,.03,.72,a)],'glass',.01) for a in np.arange(12)*TAU/12]
@item
def beet_syrup(): vessel(0,0,0,[(.60,0),(.78,.10),(.84,.60),(.90,.66)],.05,'copper'); disc(0,0,.50,.78,'syrup',48,8,.05); tube([(.84,0,.55),(1.25,-.10,.68),(1.75,-.2,.74)],[.06,.05,.075],'iron',10); tube([(-.05,.0,.52),(-.04,.03,1.2),(.0,.06,1.75)],[.12,.05,.045],'caramel',10); lathe([(0,0),(.12,-.02),(.26,.10),(.30,.26),(.26,.26),(.2,.1),(0,.04)],'steel',(0,.06,1.65),28,(-.5,0,.85)); tube([(.16,.06,1.86),(.6,.2,2.2),(.95,.3,2.35)],.035,'steel',8)
@item
def chocolate():
    vessel(0,0,0,[(.45,0),(.74,.20),(.92,.60),(.97,.66)],.05,'ecream'); disc(0,0,.52,.86,'chocm',48,8,.06); ring((0,0,.53),.30,.05,'choc',n=36,k=8,sq=.6); tube([(.1,.05,.45),(.30,.25,1.0),(.62,.62,1.75)],[.11,.045,.05],'pale',10); tube([(.88,-.28,.64),(.98,-.33,.55),(.90,-.32,.25),(.82,-.30,.12)],[.05,.08,.07,.10],'choc',10)
def whisk(p,s,ax=(0,0,1),m='steel'):
    M=frame(p,ax)
    for i in range(5): a=i*math.pi/5; tube([tuple(M@Vector((math.cos(a)*q*s,math.sin(a)*q*s,z*s))) for q,z in((.05,1.),(.30,.62),(.36,.28),(.18,.03),(0,0),(-.18,.03),(-.36,.28),(-.30,.62),(-.05,1.))],.020*s,m,6)
    tube([tuple(M@Vector((0,0,z*s))) for z in(.95,1.3,1.75)],[.075*s,.085*s,.07*s],m if m!='steel' else 'copperp',12)
@item
def cake_batter():
    vessel(0,0,0,[(.42,0),(.74,.22),(.94,.64),(1.0,.68)],.05,'steel')
    whisk((-.15,-.1,.40),.95,(.45,.35,.9))
    def swirl(a,t):
        d=(.5+.5*math.cos(23*t-2*a+1.1*math.cos(a)))**3
        h=(.04+.13*d)*(1-t**6)*min(1,t*7)
        return .87*t*math.cos(a),.87*t*math.sin(a),.513+h,0
    prd.shell((0,0,0),'beaten',127,np.linspace(.001,1.,88),swirl,angle=80)
@item
def vanilla_cream():
    lathe([(0,0),(.62,0),(.95,.10),(.93,.14),(.6,.05),(0,.05)],'eblue',(0,0,-.02),48)
    bake.piping((0,0,.03),.80,1,'vanilla-whip')
    tube([(.15,-.30,.62),(.55,-.35,.80),(1.0,-.12,1.25)],[.05,.075,.03],'vanilla',8)
def custard(g):
    fleck=g.ramp(g.voro(23),[(.062,1.),(.137,0.)])
    col=g.mix(g.noise(6),(.96,.71,.36),(.99,.96,.86))
    g.bsdf(Base_Color=g.mix(fleck,col,(.08,.017,.004)),Roughness=.38,Normal=g.bump(g.noise(90),.25,.007),Subsurface_Weight=.13)
SPEC['vanilla-whip']=custard
import drinks                                              # the cellar has a file of its own

import hot_drinks
