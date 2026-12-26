"""Animals sculpted as one skin: soft unions of bones and muscles on a grid, turned into a mesh, painted per point, and bent smoothly at neck and tail (no ball joints)."""
from kit import *
import openvdb
S,C,PI=math.sin,math.cos,math.pi
def _st(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
class Sculpt:
    def __init__(s,lo,hi,h): s.lo=np.array(lo,float); s.h=h; n=[int((b-a)/h)+1 for a,b in zip(lo,hi)]; s.P=np.stack(np.meshgrid(*[a+np.arange(k)*h for a,k in zip(lo,n)],indexing='ij'),-1); s.d=np.full(n,9.); s.id=np.zeros(n,int)
    def put(s,d,k=.05,tag=0):
        n=d<s.d; s.id=np.where(n,tag,s.id); q=np.clip(.5+.5*(s.d-d)/k,0,1) if k>0 else (d<s.d)*1.; s.d=s.d*(1-q)+d*q-k*q*(1-q)
    def cap(s,a,b,ra,rb=None,k=.05,tag=0,flat=1.):
        """a bone from a to b, thick at the ends as given. flat < 1 squeezes it sideways (y)"""
        rb=ra if rb is None else rb; f=np.array([1,1/flat,1]); a,b=np.array(a,float),np.array(b,float); m=(a+b)/2; m=np.array([0,m[1],0]); P=(s.P-m)*f+m; a2,b2=(a-m)*f+m,(b-m)*f+m; v=b2-a2; t=np.clip(((P-a2)@v)/(v@v+1e-9),0,1); s.put((np.linalg.norm(P-a2-t[...,None]*v,axis=-1)-(ra+(rb-ra)*t))*min(1,flat),k,tag)
    def ell(s,c,r,k=.05,tag=0,rot=(0,0,0)):
        from mathutils import Euler
        M=np.array(Euler(rot).to_matrix()); r=np.array(r,float); q=(s.P-np.array(c))@M; a=np.linalg.norm(q/r,axis=-1); b=np.linalg.norm(q/r**2,axis=-1)+1e-9; s.put(a*(a-1)/b,k,tag)
    def two(s,f,*a,**k):
        for e in(-1,1): g=[(np.array(x)*np.array([1,e,1])).tolist() if isinstance(x,(tuple,list)) and len(x)==3 and i<(2 if f=='cap' else 1) else x for i,x in enumerate(a)]; getattr(s,f)(*g,**k)
    def mesh(s):
        g=openvdb.FloatGrid(9.); g.copyFromArray(s.d); V,T,Q=g.convertToPolygons(isovalue=0.,adaptivity=0.); i=np.clip(np.round(V).astype(int),0,np.array(s.d.shape)-1); return V*s.h+s.lo,[tuple(int(x) for x in f[::-1]) for f in Q]+[tuple(int(x) for x in f[::-1]) for f in T],s.id[i[:,0],i[:,1],i[:,2]]
def _coat(g):
    """short hair: the painted colour, a fine streaky break-up, soft edge light"""
    nt=g.nt if hasattr(g,'nt') else g.t; a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='paint'; n=g.noise(46,4,.7); m=g.noise(7,4,.6); b=g.mix(g.ramp(n,[(.30,.30),(.62,0.)]),a.outputs['Color'],(.02,.014,.010)); b=g.mix(g.ramp(m,[(.35,.22),(.6,0.)]),b,(.10,.065,.04)); b=g.mix(g.mul(g.ao(.16),.55),b,(.012,.008,.006)); g.bsdf(Base_Color=b,Roughness=.60,Sheen_Weight=.06,Sheen_Roughness=.4,Subsurface_Weight=.03)
SPEC['coat']=_coat
def noise3(P,f,seed): return np.array([noise.noise(Vector(p)*f+Vector((seed*7.3,seed*3.1,seed))) for p in P])
def painted(V,F,col,bend):
    o=mesh(V,F,'coat',0,180); a=o.data.color_attributes.new('paint','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[col,np.ones(len(col))].astype('f').ravel()); return o
def rot(P,p,ay=0.,az=0.,ax=0.):
    """turn points round p, every point by its own angle"""
    q=P-p; x,y,z=q.T; c,s=np.cos(ay),np.sin(ay); x,z=x*c+z*s,-x*s+z*c; c,s=np.cos(az),np.sin(az); x,y=x*c-y*s,x*s+y*c; c,s=np.cos(ax),np.sin(ax); y,z=y*c-z*s,y*s+z*c; return np.stack([x,y,z],-1)+p
_CACHE={}
def cow(x,y,z,face,s=1.,kind=0,seed=1,head=.0):
    """a dairy cow, 1 high at the shoulder, looking along face (radians, 0 = right). returns pose(nod, turn, chew, tail, ear)"""
    if 'cow' not in _CACHE:
        k=Sculpt((-1.0,-.36,-.02),(1.34,.36,1.20),.0135)
        k.ell((-.10,0,.695),(.50,.232,.262),.05); k.ell((.27,0,.70),(.25,.185,.285),.09); k.ell((-.50,0,.775),(.25,.195,.215),.08); k.ell((-.12,0,.60),(.36,.205,.20),.08)                                   # barrel, chest, rump, belly
        k.cap((.36,0,.965),(-.62,0,.955),.040,.036,.07); k.two('cap',(-.40,.15,.925),(-.47,.165,.90),.034,.034,k=.07); k.two('cap',(-.70,.065,.86),(-.72,.07,.83),.036,.034,k=.06)                              # spine, hip bones, pin bones
        k.two('ell',(.31,.135,.70),(.135,.075,.235),k=.08); k.two('ell',(-.50,.125,.63),(.165,.080,.225),k=.07)                                                                                                    # shoulder blade, thigh
        for yy,dx in((.115,.02),):
            k.two('cap',(.31+dx,yy,.56),(.325+dx,yy,.31),.070,.046,k=.05); k.two('cap',(.325+dx,yy,.31),(.32+dx,yy,.09),.040,.030,k=.02); k.two('ell',(.33+dx,yy,.305),(.046,.043,.055),k=.02); k.two('cap',(.32+dx,yy,.085),(.345+dx,yy,.035),.036,.042,k=.02,tag=2)
            k.two('cap',(-.52,yy+.012,.55),(-.625,yy+.005,.345),.078,.046,k=.05); k.two('cap',(-.625,yy+.005,.345),(-.585,yy,.10),.038,.031,k=.02); k.two('ell',(-.632,yy+.005,.35),(.046,.038,.058),k=.02); k.two('cap',(-.585,yy,.09),(-.56,yy,.035),.037,.043,k=.02,tag=2)
        k.ell((-.36,0,.425),(.145,.105,.085),.05,3); [k.cap((-.36+dx,yy,.36),(-.36+dx,yy,.315),.016,.013,.02,3) for dx in(-.05,.05) for yy in(-.05,.05)]
        k.cap((.36,0,.80),(.66,0,.93),.150,.108,.10,flat=.72); k.cap((.40,0,.64),(.66,0,.80),.085,.060,.08,flat=.45)                                                                                             # neck, dewlap
        k.ell((.755,0,.955),(.115,.092,.105),.05); k.cap((.77,0,.925),(1.005,0,.790),.083,.062,.05,flat=.95); k.cap((.79,0,.855),(.955,0,.765),.058,.044,.04,flat=.85); k.ell((1.035,0,.775),(.066,.066,.056),.035,4); k.two('ell',(.80,.070,.965),(.040,.026,.026),k=.03)
        k.two('ell',(.715,.165,.965),(.036,.080,.022),k=.025,tag=5,rot=(0,0,0)); k.cap((-.735,0,.925),(-.795,0,.80),.026,.020,.03,6); k.cap((-.795,0,.80),(-.805,0,.40),.018,.013,.02,6); k.ell((-.805,0,.33),(.034,.030,.085),.02,7)
        _CACHE['cow']=k.mesh()
    V0,F,ID=_CACHE['cow']; n=noise3(V0*np.array([1,.75,1]),2.3,seed)+.35*noise3(V0,6.,seed+3)+.10*noise3(V0,19.,seed+5); pal=(((.72,.67,.58),(.016,.013,.012)),((.74,.68,.58),(.27,.095,.030)),((.62,.44,.25),(.24,.105,.040)))[kind]; m=_st(-.02,.05,n-(.02 if kind<2 else .2)); m=np.where(V0[:,2]<.34,m*.12,m); hd=_st(.60,.70,V0[:,0]); blaze=np.exp(-(V0[:,1]/.034)**2); m=m*(1-hd)+(1-blaze*.96)*hd*(1. if kind<2 else .75)
    col=np.array(pal[0])*(1-m[:,None])+np.array(pal[1])*m[:,None]; g=_st(.60,.40,V0[:,2])[:,None]*.20; col=col*(1-g)+np.array((.16,.10,.055))*g
    for t,cc,q in((2,(.035,.028,.024),1.),(3,(.62,.33,.27),.9),(4,((.40,.24,.21),(.55,.32,.27),(.045,.036,.034))[kind],1.),(7,pal[1] if kind!=1 else (.55,.45,.33),1.)): w=(ID==t)[:,None]*q; col=col*(1-w)+np.array(cc)*w
    nos=np.zeros(len(V0)); 
    for e in(-1,1): nos=np.maximum(nos,np.exp(-(np.linalg.norm((V0-np.array([1.088,e*.030,.795]))/np.array([1,1,.8]),axis=1)/.016)**2))
    col=col*(1-nos[:,None])+np.array((.015,.010,.010))*nos[:,None]; ei=(ID==5)&(V0[:,0]>.722); col[ei]=col[ei]*.45+np.array((.50,.27,.21))*.55; G=Grp(x,y,z); G.__enter__(); K.root_off=None; base=np.array([x,y,z],float); body=painted(V0*s+base,F,col,None); P=[(body,V0,ID)]
    for e in(-1,1):
        for c_,r_,m_ in(((.835,e*.083,.952),(.021,.013,.018),'ink'),((.843,e*.094,.958),(.005,.004,.005),'milk')): o=blob(tuple(np.array(c_)*s+base),tuple(np.array(r_)*s),m_,0,1,2); v=np.zeros(len(o.data.vertices)*3,'f'); o.data.vertices.foreach_get('co',v); P.append((o,(v.reshape(-1,3)-base)/s,None))
    o=boxes([(0.700*s+x,.225*s+y,.905*s+z,.012*s,.045*s,.055*s)],'butter',.004); v=np.zeros(len(o.data.vertices)*3,'f'); o.data.vertices.foreach_get('co',v); P.append((o,(v.reshape(-1,3)-base)/s,None)); G.__exit__(); G.set(r=(0,0,face))
    def pose(nod=0.,turn=0.,chew=0.,tail=0.,ear=0.):
        for o,V,I in P:
            W=V.copy(); jaw=(W[:,0]>.78)&(W[:,2]<.865-(W[:,0]-.78)*.50); W[:,2]-=jaw*chew*.018; W[:,1]+=jaw*chew*.012
            if I is not None:
                q=I==5; e=np.sign(W[:,1]); W[:,2]+=q*ear*_st(.10,.24,np.abs(W[:,1]))*.055; q=(I>=6); W[:,1]+=q*tail*_st(.90,.30,W[:,2])*.26
            w=_st(.30,.70,W[:,0])*(W[:,2]>.50); W=rot(W,np.array([.42,0,.80]),ay=nod*w,az=turn*w); w2=_st(.62,.82,W[:,0]) if nod<.2 else _st(.55,.80,V[:,0]); W=rot(W,np.array([.42+.32*C(nod),0,.80-.32*S(nod)+.1]),ay=-.25*nod*w2)
            o.data.vertices.foreach_set('co',(W*s+base).astype('f').ravel()); o.data.update()
    pose(head); return pose
def hen(x,y,z,face,s=1.,kind=0,seed=1):
    """a laying hen, about .5 high. returns pose(peck 0..1, turn, lift)"""
    if 'hen' not in _CACHE:
        k=Sculpt((-.42,-.19,-.01),(.36,.19,.60),.0072)
        k.ell((-.01,0,.255),(.165,.105,.110),.03); k.ell((.085,0,.245),(.095,.088,.100),.05); k.cap((-.10,0,.285),(-.235,0,.385),.070,.030,.05,flat=.55); [k.cap((-.17,0,.33),(-.285-.01*i,0,.41+.035*i),.026,.016,.03,6,flat=.5) for i in range(3)]; k.two('ell',(-.045,.092,.272),(.125,.026,.068),k=.018,tag=5,rot=(0,.22,0)); k.two('ell',(-.03,.055,.175),(.050,.036,.052),k=.03)
        k.cap((.115,0,.300),(.170,0,.430),.062,.036,.05); k.ell((.180,0,.462),(.040,.031,.036),.02,1); k.cap((.210,0,.458),(.248,0,.446),.013,.003,.008,2)
        [k.ell((.150+.018*i,0,.503+.006*(1.5-abs(i-1.5))),(.012,.006,.020),.006,3) for i in range(4)]; k.two('ell',(.208,.012,.428),(.011,.006,.019),k=.004,tag=3); k.two('ell',(.188,.028,.455),(.014,.005,.012),k=.004,tag=3)
        k.two('cap',(-.015,.048,.150),(.005,.050,.018),.0125,.0105,k=.012,tag=2); [k.two('cap',(.005,.050,.012),(.005+dx,.050+dy,.007),.0095,.006,k=.006,tag=2) for dx,dy in((.055,0),(.042,.030),(.042,-.028),(-.032,0))]
        _CACHE['hen']=k.mesh()
    V0,F,ID=_CACHE['hen']; a,b,c=(((.40,.135,.038),(.20,.060,.018),(.62,.30,.10)),((.66,.62,.54),(.42,.38,.32),(.72,.68,.60)),((.150,.125,.108),(.060,.050,.048),(.34,.26,.17)))[kind]
    r=np.random.default_rng(seed); L=np.stack([V0[:,0]*17+V0[:,2]*7,np.arctan2(V0[:,1],V0[:,2]-.25)*3.4],-1); row=np.floor(L[:,0]); u=(L[:,1]+.5*(row%2))%1-.5; f=L[:,0]%1; sc=np.clip((.42-np.hypot(u,(f-.42)*.9))/.16,0,1); n=.5+.5*noise3(V0,9.,seed); t=(.42*sc+.58*n)[:,None]; col=np.array(b)*(1-t)+np.array(a)*t; nk=_st(.32,.42,V0[:,2])[:,None]*(V0[:,0]>.08)[:,None]; col=col*(1-nk*.7)+np.array(c)*nk*.7; wg=(ID==5)[:,None]*(np.sin(V0[:,0]*95+V0[:,2]*30)>.2)[:,None]*.35; col=col*(1-wg)+np.array(b)*wg; tl=(ID==6)[:,None]; col=col*(1-tl*.7)+np.array((.022,.026,.020))*tl*.7
    for q,cc in((2,(.62,.36,.07)),(3,(.62,.022,.018))): col[ID==q]=cc
    G=Grp(x,y,z); G.__enter__(); base=np.array([x,y,z],float); P=[(painted(V0*s+base,F,col,None),V0)]
    for e in(-1,1): o=blob(tuple(np.array((.193,e*.030,.468))*s+base),tuple(np.array((.0065,.004,.0065))*s),'ink',0,1,2); v=np.zeros(len(o.data.vertices)*3,'f'); o.data.vertices.foreach_get('co',v); P.append((o,(v.reshape(-1,3)-base)/s))
    G.__exit__(); G.set(r=(0,0,face))
    def pose(peck=0.,turn=0.):
        for o,V in P:
            up=V[:,2]>.155; W=np.where(up[:,None],rot(V,np.array([0,0,.17]),ay=np.full(len(V),.42*peck)*_st(.155,.21,V[:,2])),V); p=np.array([.11*C(.42*peck)+.12*S(.42*peck),0,.17+.12*C(.42*peck)-.11*S(.42*peck)]); w=_st(.275,.40,V[:,2])*_st(.05,.12,V[:,0]); W=rot(W,p,ay=1.75*peck*w,az=turn*w); o.data.vertices.foreach_set('co',(W*s+base).astype('f').ravel()); o.data.update()
    pose(); return pose
