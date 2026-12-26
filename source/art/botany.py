"""Folded leaves and flowers. Positions in each inflorescence are in its own tangent plane."""
from kit import *
from math import cos as C, sin as S, pi

def tissue(g,base,body,edge):
    v=g.noise(54,3)
    f=g.add(g.a,g.add(g.mul(v,.15),g.mul(g.isl,.11)))
    color=g.ramp(f,[(.12,base),(.55,body),(1.,edge)])
    bs=g.bsdf(Base_Color=color,Roughness=.57,Normal=g.bump(v,.28,.003))
    trans=g.n('ShaderNodeBsdfTranslucent',{'Color':color})
    g.set(g.out.inputs[0],g.n('ShaderNodeMixShader',{0:.24,1:bs.outputs[0],2:trans.outputs[0]}).outputs[0])
for name,col in {
    'scarlet':((.028,.003,.009),(.71,.009,.013),(1.,.105,.045)),
    'apricot':((.22,.024,.007),(.97,.18,.014),(1.,.61,.10)),
    'porcelain':((.68,.35,.08),(.89,.83,.68),(1.,.99,.97)),
    'cornflower':((.055,.014,.15),(.06,.1,.72),(.34,.53,1.)),
    'spike':((.05,.013,.12),(.25,.068,.59),(.62,.41,.91)),
    'lily-ray':((.88,.37,.07),(.95,.88,.67),(1.,.61,.66)),
    'orchid':((.39,.44,.023),(.95,.85,.39),(1.,1.,.78)),
    'throat':((.46,.08,.002),(.98,.53,.014),(1.,.93,.36)),
    'garden-leaf':((.014,.045,.006),(.044,.18,.014),(.29,.45,.049)),
    'sage':((.018,.038,.012),(.048,.135,.04),(.16,.31,.09)),
    'spent':((.13,.025,.006),(.4,.089,.019),(.73,.38,.13))
}.items(): SPEC[name]=lambda g,c=col:tissue(g,*c)

class Garden:
    """Batch zero-thickness patches by tissue, preserving the vein and petal gradient."""
    def __init__(self,seed):
        self.r=random.Random(seed)
        self.parts={}
    def sheet(self,m,M,U,V,fun):
        pts,faces,tone=self.parts.setdefault(m,([],[],[]))
        for i in range(U+1):
            for j in range(V+1):
                x,y,z,a=fun(i/U,2*j/V-1)
                k=len(pts)
                pts.append(tuple(M@Vector((x,y,z))))
                tone.append(a)
                if i and j: faces.append((k-V-2,k-1,k,k-V-1))
    def draw(self):
        for m,(v,f,a) in self.parts.items(): mesh(v,f,m,ang=60,al=a)
    def leaf(self,p,a,s,rise=.8,m='garden-leaf',wide=.26,arch=.52):
        M=frame(p,x=(C(a),S(a),0))
        twist=self.r.uniform(-.22,.22)
        def shape(t,u):
            w=wide*(.018+S(pi*t)**.79)*(1+.06*S(17*t+u))
            return (s*t,s*(u*w+twist*t*t),s*(rise*t+arch*S(pi*t)+w*(abs(u)*.32+u*(twist*2+t*.36))),.68*t+.14*(1-abs(u)))
        self.sheet(m,M,8,4,shape)
    def bloom(self,p,axis,s,kind,opening=1.):
        r=self.r
        M=frame(p,axis)
        ruby=kind in ('scarlet','apricot','spent')
        corn=kind=='cornflower'
        orchid=kind=='orchid'
        lily=kind=='lily-ray'
        count,width=(5,.76) if ruby else (11,.27) if corn else (5,.27) if orchid else (19,.22) if lily else (r.randint(12,17),.125)
        spin=r.random()*TAU
        for i in range(count):
            a=spin+i*TAU/count+r.uniform(-.11,.11)
            span=s*r.uniform(.845,1.14)*(1-.022*i if lily else 1)
            cup=(.32 if ruby else .26 if corn else .12)+r.uniform(-.18,.27)+(.057*i if lily else 0)+(1-opening)*.95
            if kind=='spent': cup-=.72
            skew=r.uniform(-.23,.23)
            def petal(t,u):
                w=(.03+S(pi*t*.86)**.56*t**.38 if ruby or corn else .018+S(pi*t)**.67*(.65+.48*t))
                notch=(.16*(1-C(3*pi*u)) if corn else .038*(1-C(4*pi*u+a)) if ruby else 0)
                x=span*(.05+t*(opening+.21*(1-opening)*S(pi*t))-(notch+(.16 if ruby else .02)*u*u)*t**5)
                y=span*width*w*u
                z=span*(cup*t+.13*S(t*pi)+t*(.09*abs(u)+skew*u)+(.05 if ruby else .016)*S(10*u+a+t)*t**1.7+.04*i/count)
                return x*C(a)-y*S(a),x*S(a)+y*C(a),z,.89*t
            self.sheet(kind,M,9,12 if ruby or corn else 4,petal)
        if orchid:
            def lip(t,u):
                a=pi*u
                k=s*(.085+.26*t**2+.035*t*S(9*a))
                return k*C(a),k*S(a)-s*.21*t,s*(.05+.52*t+.065*S(a*7)*t*t),t*.92
            self.sheet('throat',M,9,48,lip)
            return
        # Disc florets above the petals, with a ring of dark anthers on poppies.
        col='ink' if ruby or corn else 'wheat'
        d=.225 if not ruby else .165
        lathe([(0,.02*s),(s*d,.09*s),(s*d,.17*s),(.7*s*d,.233*s),(0,.25*s)],col,p,14,axis,wob=.085)
        pts=[]
        for j in range(19):
            a=j*2.4
            k=(.21+r.random()*.10 if ruby else .22*math.sqrt(j/19))*s
            q=M@Vector((C(a)*k,S(a)*k,(.21+.085*r.random())*s))
            pts.append((*q,.046*s,.04*s,.084*s))
        blobs(pts,'ink' if ruby or corn else 'throat',1,.14)
    def stem(self,p,h,s,kind,lean=0.,opening=1.):
        r=self.r
        x,y,z=p
        dx,dy=h*(r.uniform(-.27,.27)+lean),h*r.uniform(-.21,.21)
        def pt(t): return (x+t*dx+.04*h*S(4*t),y+dy*t*t,z+t*h)
        tube([pt(t) for t in (0,.38,.74,1)],[.033*h,.019*h,.014*h],'leaf',6)
        for j in range(6):
            self.leaf(pt(.025+.082*j),j*2.4+h*9,h*r.uniform(.34,.58),r.uniform(-.25,.65),'sage' if j%3==0 else 'garden-leaf',.105 if kind=='spike' else .22)
        if kind=='spike':
            for k in range(9):
                for j in range(4):
                    a=j*1.57+k*.8
                    M=frame(pt(.57+k*.054),x=(C(a),S(a),0))
                    b=s*(1.15-k*.061)*r.uniform(.7,1.13)
                    self.sheet('spike',M,4,4,lambda t,u:(b*(t-.36*t*t),b*u*(.08+.31*t),b*(t*t+.22*abs(u)),t*.93))
            return
        axis=(r.uniform(-.78,.78)+lean,r.uniform(-.87,.45),r.uniform(.53,1.4))
        if opening<.35:
            for j in range(4):
                M=frame(pt(1),axis,(C(j*1.57),S(j*1.57),0))
                self.sheet('sage',M,7,4,lambda t,u:(s*.32*S(t*pi),s*.32*u*S(t*pi),s*t,t*.8))
            return
        self.bloom(pt(1),axis,s,kind,opening)

def trail(A,x,y,z,L):
    def pt(t): return (x+.10*L*S(t*6),y-.76*L*S(t*1.94),z+L*(.28*S(4*t)-.49*t))
    tube([pt(i/8) for i in range(9)],.025*L,'leaf',5)
    for j in range(10):
        A.leaf(pt(j/10),j*2.56,L*(.48-j*.023),-.61,'garden-leaf' if j%2 else 'sage',.44,.22)

def timber(g):
    v=g.noise(7,5,.63,g.map((.68,12,12)))
    c=g.ramp(v,[(.26,(.054,.021,.009)),(.53,(.34,.153,.052)),(.71,(.64,.435,.218))])
    damp=g.ramp(g.add(g.z(),g.mul(g.noise(12),.165)),[(.12,.84),(.23,0.)])
    g.bsdf(Base_Color=g.mix(damp,c,(.04,.048,.013)),Roughness=.83,Normal=g.bump(v,.64,.023))
SPEC['old-board']=timber
def planter(row,squash=False):
    r=random.Random(row+337)
    with ground():
        boxes([(0,e*.423,.008+k*.105,1,.072,.101,r.uniform(-.009,.009)) for k in range(2) for e in (-1,1)]+
              [(e*.46,0,.006+k*.105,.074,.775,.10) for k in range(2) for e in (-1,1)]+
              [(d*.45,e*.406,0,.082,.089,r.uniform(.22,.25)) for d in (-1,1) for e in (-1,1)],'old-board',.006)
        blobs([(x,y,z,.012,.007,.012) for x in (-.451,.452) for y in (-.461,.461) for z in (.055,.16)],'iron',2,.04)
        boxes([(0,0,.01,.86,.79,.146)],'soil',.012)
        blobs([(r.uniform(-.416,.416),r.uniform(-.375,.375),.152,q,q*.79,q*.60) for q in [r.uniform(.007,.041) for _ in range(290)]],'soil',1,.29)
        for e in (-1,1):
            blades([(e*.45+r.uniform(-.082,.07),-.457,.008) for _ in range(35)],.047,.018,'leafo',1.,row+e)
    if squash: return
    # Different planting plans, from a scarlet and blue border to a bank of lavender.
    palette=[('scarlet','cornflower','porcelain'),('spike','spike','porcelain'),
             ('apricot','scarlet','spent'),('cornflower','porcelain','porcelain')][row]
    for i in range(15):
        x,y=r.uniform(-.36,.36),r.uniform(-.31,.32)
        if i<5: x,y=[(-.28,.17),(.095,.23),(.29,-.12),(-.14,-.19),(.025,.006)][i]
        kind=palette[(0,0,1,0,2)[i] if i<5 else r.randrange(3)]
        h=(.4+y*.38+r.uniform(-.09,.125))*(1.43 if kind=='spike' else 1)
        s=(.078 if kind=='spike' else .166 if i<5 else .094)*r.uniform(.76,1.18)
        with rigid(y):
            A=Garden(row*200+i)
            A.stem((x,y,.148),h,s,kind,x*.64,1 if i<6 else r.choice((.22,.62,.86,1)))
            A.draw()
    for j,px in enumerate(((-.34,-.22,.13),(.16,.33),(-.27,),(-.35,.01,.095,.32))[row]):
        with rigid(-.36):
            A=Garden(row*3+j)
            trail(A,px,-.36,.226,r.uniform(.177,.304))
            A.draw()
    # Moss settles where the damp lower board butts into the uprights.
    with ground():
        patches=[]
        for x in (-.41,.419,r.uniform(-.28,.31)):
            for j in range(81):
                t=r.uniform(-1,1)
                k=r.uniform(.003,.013)
                patches.append((x+t*.082,-.46-r.uniform(0,.009),.012+r.random()**2*(1-t*t)*.048,k,k*.61,k*.83))
        blobs(patches,'leafo',1,.31)

def bouquet(p,s,seed,kinds=('scarlet','porcelain','spike')):
    A=Garden(seed)
    for i in range(6):
        a=i*2.4
        A.stem((p[0]+s*.26*C(a),p[1]+s*.26*S(a),p[2]),s*(.92+.39*S(a)),s*(.26+.15*(i%3==0)),kinds[i%3],C(a)*.33)
    A.draw()

