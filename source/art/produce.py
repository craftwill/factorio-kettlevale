"""Small botanical and mineral studies used at several scales."""
from kit import *
from math import cos as C, sin as S, pi
import botany as bot

def shell(p,m,n,rows,fn,axis=(0,0,1),angle=48,bevel=0):
    """Sweep an uneven profile. Last component controls pigment, pores or heat."""
    V=[]; F=[]; A=[]
    for j,row in enumerate(rows):
        for i in range(n):
            k=len(V)
            x,y,z,t=fn(i*TAU/n,row)
            V.append((x,y,z)); A.append(t)
            if j:
                l=k+1 if i<n-1 else k+1-n
                F.append((k-n,l-n,l,k))
    return mesh(V,F,m,bevel,angle,frame(p,axis),al=A)

def mottled(g,c,r=.49):
    n=g.noise(28,4)
    f=g.add(g.a,g.mul(n,.24))
    g.bsdf(Base_Color=g.ramp(f,[(.15,c[0]),(.6,c[1]),(1.,c[2])]),Roughness=r,Normal=g.bump(n,.45,.011))
SPEC['rind-pumpkin']=lambda g:mottled(g,((.19,.034,.001),(.71,.128,.002),(.99,.393,.022)),.35)
SPEC['cap']=lambda g:mottled(g,((.096,.029,.009),(.405,.16,.043),(.87,.58,.27)))
SPEC['taproot']=lambda g:mottled(g,((.125,.054,.019),(.58,.39,.18),(.95,.82,.52)),.7)

def pumpkin(x,y,s,seed=0,z=0):
    h=.69+.087*S(seed*3)
    def skin(a,t):
        b=a*(10+seed%4)+.36*S(t*3)+seed
        q=(.5+.5*C(b))**3
        r=s*C(t)*(1-.147*q+.024*S(a*3+seed))
        return r*C(a),r*S(a),s*h*(1+S(t)*(1-.055*q-.35*S(t)**12)),.61+.15*C(a*2+seed)-.55*q
    shell((x,y,z),'rind-pumpkin',132,np.linspace(-pi/2,pi/2,33),skin)
    for i in range(6):
        a=i*TAU/6+seed
        tube([(x+s*u*C(a)+s*t*t*.21,y+s*u*S(a),z+s*(h*1.64+.54*t)) for t,u in ((0,.38),(.26,.10),(.61,.063),(1,.095))],
             [s*.008,s*.063,s*.051,s*.052],'bark' if i%2 else 'oak',5)
    tube([(x+s*.12,y,z+s*1.52),(x+s*.21,y,z+s*(h*1.64+.54))],s*.093,'pale',7)

def mushroom(x,y,q,r):
    t=(r.uniform(-.6,.54),r.uniform(-.5,1.24),1)
    h=q*r.uniform(1.35,2.6)
    p=(x+t[0]*q*.3,y+t[1]*q*.35,h)
    tube([(x,y,-.02),(x-.035,y,h*.45),p],[q*.39,q*.27,q*.22],'linen',13)
    dome=r.uniform(.42,.87)
    def surface(a,u):
        b,l,tone=u
        k=q*b*(1+.048*C(6*a)+.028*S(3*a)+.018*S(14*a))
        return k*C(a),k*S(a),q*(l+b*b*.085*S(4*a)),tone
    shell(p,'cap',56,[(.91,-.04,.88),(1,0,.78),(.94,.16,.5),(.72,dome*.77,.28),(.35,dome,.12),(0,dome*.98,.02)],surface,t,74)
    def gills(a,u):
        X,Y,Z,_=surface(a,(u,-.16*(1-u)-.06*(1+C(28*a)),0))
        return X,Y,Z,0
    shell(p,'linen',112,[.16,.56,.96],gills,t,20)

def root(p,s,seed):
    def bulb(a,t):
        u,z=t
        scar=.5+.5*S(18*z+1.34*S(a*3+4*z)+seed)
        k=s*u*(1-.08*C(3*a)-.023*scar**7+.016*C(17*a))
        return k*C(a)+s*.11*z*z,k*S(a),s*z,.65-.19*scar**9+.17*C(a*4)+.11*z
    shell(p,'taproot',68,[(max(.003,(1-max(t,0)**3)**.56*(.93 if t>=0 else .93*max(.005,1+.49*t)**1.14)),t) for t in np.linspace(-1.95,1,59)],bulb)
    x,y,z=p
    for j in range(8):
        a=seed+j*2.4
        tube([(x+s*(C(a)*k+.13*(t-1)**2),y+s*S(a)*k,z+s*(.22-t)) for k,t in ((.61,.26),(.81,.49),(.65,.89),(.43,1.6+.05*j))],[.032*s,.025*s,.013*s,.002*s],'taproot',6)
    A=bot.Garden(seed)
    for j in range(8):
        a=j*2.4+seed
        b=.4+.24*S(j*3.6)
        d=(x+s*b*C(a),y+s*b*S(a),z+s*(1.36+.15*C(j*2)))
        tube([(x,y,z+.71*s),d,(d[0]+.45*s*C(a),d[1]+.45*s*S(a),d[2]+.64*s)],[.096*s,.077*s,.014*s],'comb' if j%3==0 else 'leafy',7)
        length=s*(1.32+.33*C(j*4))
        rise=.56+.65*S(j+seed)
        M=frame(d,x=(C(a),S(a),0))
        def blade(t,u):
            w=(.017+S(pi*t)**.68)*(.33+.035*S(27*t+u+j))
            z=rise*t+.51*S(pi*t)+w*(.38*abs(u)+.18*S(27*t+j)*u*u+.3*C(a)*u)
            rib=.36*math.exp(-abs(u)*14)+.15*max(0,C((t-.14*abs(u))*42))**6
            return length*t,length*(w*u+.13*C(j)*t*t),length*z,.49*t+rib+.11*S(t*13+j)
        A.sheet('sage' if j%3 else 'garden-leaf',M,25,12,blade)
        tube([tuple(M@Vector(blade(t,0)[:3])) for t in np.linspace(0,.91,18)],[.027*s,.013*s,.003*s],'leafy',5)
    A.draw()

def field_rock(g,moss):
    # The colour is carried by the mineral inclusions, not by bands along Z.
    cloud=g.noise(3.1,5,.66)
    grit=g.noise(32,3,.62)
    fleck=g.noise(14,3,.65)
    tone=g.ramp(g.isl,[(0.,(.215,.207,.191)),(.32,(.255,.263,.274)),
                       (.66,(.34,.301,.247)),(1.,(.38,.369,.331))])
    c=g.mix(g.ramp(cloud,[(.27,.51),(.72,1.)]),(.064,.055,.047),tone)
    c=g.mix(g.ramp(fleck,[(.29,.73),(.42,0.),(.61,0.),(.74,.44)]),c,
            g.ramp(fleck,[(.39,(.04,.035,.027)),(.64,(.75,.696,.59))]))
    c=g.mix(g.ramp(grit,[(.27,.91),(.45,0.),(.58,0.),(.76,.86)]),c,
            g.ramp(grit,[(.42,(.013,.012,.011)),(.62,(.85,.825,.746))]))
    # A fracture dies away across the face, with a chipped lip on either side.
    offset=g.n('ShaderNodeCombineXYZ',{0:g.mul(cloud,.19),1:g.mul(fleck,.059)}).outputs[0]
    v=g.n('ShaderNodeVectorMath',{0:g.v,1:offset},operation='ADD').outputs[0]
    line=g.voro(1.22,'DISTANCE_TO_EDGE',v)
    broken=g.ramp(g.noise(1.78,3),[(.503,0.),(.57,1.)])
    crack=g.mul(broken,g.ramp(line,[(.004,1.),(.017,0.)]))
    chip=g.mul(g.a,g.ramp(fleck,[(.28,.08),(.63,.93)]))
    c=g.mix(g.add(chip,g.mul(broken,g.ramp(line,[(.012,.44),(.033,0.)]))),c,(.69,.629,.517))
    c=g.mix(crack,c,(.017,.014,.012))
    shade=g.ao(.092)
    height=g.add(g.mul(grit,.48),g.add(fleck,g.mul(crack,-1.7)))
    if moss:
        sheltered=g.add(g.mul(g.up(),.84),g.mul(shade,.69))
        patch=g.add(g.noise(1.85,4,.51),g.mul(fleck,.19))
        cover=g.mul(g.ramp(sheltered,[(.33,0.),(.72,1.)]),g.ramp(patch,[(.669,0.),(.71,1.)]))
        c=g.mix(cover,c,g.ramp(grit,[(.28,(.023,.031,.003)),(.51,(.093,.124,.016)),(.75,(.35,.37,.061))]))
        height=g.add(height,g.mul(cover,1.35))
    g.bsdf(Base_Color=g.mix(g.mul(shade,.84),c,(.027,.019,.013)),Roughness=.94,
           Specular_IOR_Level=.21,Normal=g.bump(height,.61,.023))
SPEC['lichen']=lambda g:field_rock(g,True)
SPEC['bare-fieldstone']=lambda g:field_rock(g,False)
def stone(p,q,seed,m='lichen'):
    """Intersect cleavage planes, then nick the shared edges of the resulting faces."""
    from itertools import combinations
    r=random.Random(seed)
    planes=[(r.uniform(-.28,.28),r.uniform(-.32,.32),1,.77),(0,0,-1,.82)]
    for count,z,d in [(6,0,.86),(5,.82,1.165),(4,-.95,1.25)]:
        start=r.random()*TAU
        for i in range(count):
            t=start+TAU*i/count+r.uniform(-.23,.23)
            planes.append((C(t),S(t),z+r.uniform(-.23,.23),d+r.uniform(-.12,.12)))
    N=np.array(planes)[:,:3]
    D=np.array(planes)[:,3]
    triples=np.array(list(combinations(range(len(N)),3)))
    triples=triples[np.abs(np.linalg.det(N[triples]))>1e-6]
    points=np.linalg.solve(N[triples],D[triples][...,None])[...,0]
    points=points[(points@N.T<=D+1e-6).all(axis=1)]
    V=list(points)
    A=[.85]*len(V)
    F=[]
    edges={}
    for normal,limit in zip(N,D):
        face=np.flatnonzero(abs(points@normal-limit)<1e-5)
        if len(face)<3:continue
        centre=points[face].mean(axis=0)
        u=points[face[0]]-centre
        v=np.cross(normal,u)
        face=sorted(face,key=lambda i:math.atan2((points[i]-centre)@v,(points[i]-centre)@u))
        ring=[]
        for i,j in zip(face,face[1:]+face[:1]):
            ring.append(i)
            a,b=sorted((i,j))
            if (a,b) not in edges:
                length=np.linalg.norm(points[a]-points[b])
                cuts=[]
                for k in range(1,int(length/.13)+1):
                    t=(k+r.uniform(-.24,.24))/(int(length/.13)+1)
                    cuts.append(len(V))
                    V.append(((1-t)*points[a]+t*points[b])*r.uniform(.927,1.007))
                    A.append(r.uniform(.26,1.))
                edges[a,b]=cuts
            ring.extend(edges[a,b] if a==i else edges[a,b][::-1])
        inner=[]
        for i in ring:
            t=min(.48,r.uniform(.035,.104)/max(.01,np.linalg.norm(V[i]-centre)))
            inner.append(len(V))
            V.append((1-t)*V[i]+t*centre+normal*r.uniform(.001,.022))
            A.append(0.)
        mid=len(V)
        V.append(centre+normal*r.uniform(-.044,.025))
        A.append(0.)
        for j,i in enumerate(ring):
            F.extend([(ring[j-1],i,inner[j],inner[j-1]),(inner[j-1],inner[j],mid)])
    rock=np.array(V)*q
    mesh(rock+p,F,'bare-fieldstone' if m=='stone' else m,ang=17,rest=rock*(.47/q[0]),al=A)
def halite(g):
    cloud=g.noise(8,5,.69)
    vein=g.noise(6,3,.62,g.map((1.,1.,9.)))
    c=g.ramp(g.add(cloud,g.mul(vein,.21)),[(.28,(.22,.044,.018)),(.46,(.73,.255,.155)),(.59,(.87,.51,.403)),(.73,(.98,.91,.86))])
    g.bsdf(Base_Color=c,Transmission_Weight=.44,IOR=1.54,Roughness=.155,Coat_Weight=.39,Normal=g.bump(vein,.26,.008))
SPEC['halite']=halite
def crystal(p,s,seed):
    r=random.Random(seed)
    with Grp() as group:
        L=[(0,0,0,s,s,.98*s)]
        for i in range(13):
            k=s*r.uniform(.13,.46)
            L.append((s*r.choice([-.41,.38]),s*r.uniform(-.47,.47),s*r.uniform(-.03,.87),k,k,k*.94))
        boxes(L,'halite',.007*s)
    group.set(p,(r.uniform(-.41,.5),r.uniform(-.51,.34),r.random()*3))

