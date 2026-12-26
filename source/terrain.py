"""terrain.py [name ...]   seamless ground pictures (2048 px = 32 tiles), tile borders and the water ripple. writes mod/kettlevale/graphics/terrain"""
import sys,os,numpy as np
from PIL import Image,ImageDraw; from scipy.ndimage import gaussian_filter as gf; from scipy.spatial import cKDTree
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O=R+'/mod/kettlevale/graphics/terrain'; N=2048; os.makedirs(O+'/edges',exist_ok=True); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
def fbm(seed,scale,oct=5,pers=.55,n=N):
    """seamless noise, mean 0, spread 1. scale = size of the largest lumps in pixels"""
    r=np.random.default_rng(seed); f=np.hypot(*np.meshgrid(np.fft.fftfreq(n)*n,np.fft.rfftfreq(n)*n,indexing='ij')); out=0
    for o in range(oct): c=n/scale*2**o; g=np.exp(-((f-c)/(c*.45))**2); z=np.fft.irfft2(np.fft.rfft2(r.normal(size=(n,n)))*g,(n,n)); out=out+z/z.std()*pers**o
    return out/out.std()
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); sun=(-.88,-.48)
def lit(h,k=1.): return np.clip(((np.roll(h,1,1)-np.roll(h,-1,1))*-sun[0]*-1+(np.roll(h,1,0)-np.roll(h,-1,0))*-sun[1]*-1)*-k,-1,1)
def mix(a,b,t): t=t[...,None] if np.ndim(t)==2 else t; return a*(1-t)+b*t
col=lambda *c:np.array(c,float)
def cells(seed,m):
    """seamless cells: distance to the nearest and to the second nearest point, and which cell"""
    r=np.random.default_rng(seed); P=r.uniform(0,N,(m,2)); Q=np.concatenate([P+np.array([i,j])*N for i in(-1,0,1) for j in(-1,0,1)]); g=np.stack(np.meshgrid(np.arange(0,N,2),np.arange(0,N,2),indexing='ij'),-1).reshape(-1,2); w=np.stack([fbm(seed+7,90,3,.6,N//2),fbm(seed+8,90,3,.6,N//2)],-1).reshape(-1,2)*5; d,i=cKDTree(Q).query(g+w,k=2); up=lambda a:np.asarray(Image.fromarray(a.reshape(N//2,N//2).astype('f')).resize((N,N),2)); return up(d[:,0]),up(d[:,1]),np.repeat(np.repeat((i[:,0]%m).reshape(N//2,N//2),2,0),2,1)
def blades(img,n,seed,L,cols,ang=-1.57,spread=.7,w=2,flow=None,mask=None):
    """n blades of grass, back to front, lit at the tip, wrapping round the borders"""
    D=ImageDraw.Draw(img); r=np.random.default_rng(seed); P=r.uniform(0,N,(n,2)); P=P[np.argsort(P[:,1])]; a=ang+r.normal(size=n)*spread*.5; l=r.uniform(*L,n); ci=r.integers(0,len(cols),n); sh=r.uniform(.86,1.12,n)
    if flow is not None: a+=flow[P[:,1].astype(int)%N,P[:,0].astype(int)%N]
    if mask is not None: k=mask[P[:,1].astype(int)%N,P[:,0].astype(int)%N]>r.random(n); P,a,l,ci,sh=P[k],a[k],l[k],ci[k],sh[k]
    for (x,y),b,q,c,s in zip(P,a,l,ci,sh):
        x1,y1=x+np.cos(b)*q*.55,y+np.sin(b)*q*.55; b2=b+(.5 if c%2 else -.5); x2,y2=x1+np.cos(b2)*q*.45,y1+np.sin(b2)*q*.45; base=tuple(int(v*s*.74) for v in cols[c]); tip=tuple(min(255,int(v*s*1.06)) for v in cols[c])
        for ox in((0,N) if x<30 else (0,-N) if x>N-30 else (0,)):
            for oy in((0,N) if y<30 else (0,-N) if y>N-30 else (0,)): D.line((x+ox,y+oy,x1+ox,y1+oy),fill=base,width=w); D.line((x1+ox,y1+oy,x2+ox,y2+oy),fill=tip,width=max(1,w-1))
    return img
def stamp(img,n,seed,f,mask=None):
    D=ImageDraw.Draw(img); r=np.random.default_rng(seed)
    for _ in range(n):
        x,y=r.uniform(0,N,2)
        if mask is not None and mask[int(y)%N,int(x)%N]<r.random(): continue
        q=r.bit_generator.state
        for ox in((0,N) if x<30 else (0,-N) if x>N-30 else (0,)):
            for oy in((0,N) if y<30 else (0,-N) if y>N-30 else (0,)): r.bit_generator.state=q; f(D,x+ox,y+oy,r)
    return img
I=lambda a:Image.fromarray(np.clip(a,0,255).astype('u1'))
GREEN=[(88,108,44),(98,116,50),(78,98,42),(108,122,54),(84,102,38),(118,126,62)]; GOLD=[(170,142,80),(186,156,90),(152,126,70),(196,170,106),(140,118,64),(160,140,86)]
def loam():
    d,e,i=cells(3,5200); h=(1-np.clip(d/17,0,1)**2)*2.2+fbm(1,40,5,.6)*.55+fbm(2,8,2)*.25; l=lit(gf(h,.8,mode='wrap'),1.1); big=fbm(4,520,4); c=mix(col(92,66,42),col(76,53,34),st(-1,1.4,big)); r=np.random.default_rng(5).uniform(.90,1.10,5200)[i]; c=c*r[...,None]*(1+.30*l)[...,None]*(.80+.20*st(0,6,e-d))[...,None]
    def peb(D,x,y,r): q=r.uniform(1.6,4.2); g=int(r.uniform(104,142)); D.ellipse((x-q,y-q*.7+1.5,x+q+1,y+q*.7+2),fill=(48,34,23)); D.ellipse((x-q,y-q*.7,x+q,y+q*.7),fill=(g,g-8,g-20)); D.ellipse((x-q*.6,y-q*.55,x+q*.2,y),fill=(g+20,g+12,g))
    def root(D,x,y,r): a=r.uniform(0,6.28); q=r.uniform(5,13); D.line((x,y,x+np.cos(a)*q,y+np.sin(a)*q),fill=(126,98,62),width=1)
    return stamp(stamp(I(c),900,6,peb),1500,7,root)
def grass(seed,cols,dens=1.,extra=None):
    big=fbm(seed,600,4); c=mix(col(66,80,34),col(82,84,42),st(-1.2,1.6,big))*(1+.10*fbm(seed+1,12,3))[...,None]; fl=fbm(seed+2,300,3)*.35; im=I(c); im=blades(im,int(120000*dens),seed+3,(7,15),cols,flow=fl); return blades(im,int(30000*dens),seed+4,(12,22),cols[2:]+cols[-1:]*1,flow=fl,mask=st(-.4,1.4,fbm(seed+5,170,4)))
def sunny(im,k,w): a=np.asarray(im.convert('RGB'),float); return I(a*np.array(w)*k)      # the whole valley is lit like a morning, not like a forest floor
def meadow(): return sunny(grass(20,GREEN),1.24,(1.04,1.03,.92))
def clover():
    im=grass(40,[(84,104,46),(92,112,50),(76,96,42),(102,118,54),(82,100,40),(108,120,58)],.8); m=st(-.3,1.,fbm(45,190,4))
    def leaf(D,x,y,r):
        a=r.uniform(0,6.28); q=r.uniform(2.6,4.0); s=r.uniform(.85,1.15)
        for k in range(3): b=a+k*2.094; u,v=x+np.cos(b)*q*.95,y+np.sin(b)*q*.85; D.ellipse((u-q,v-q*.85+1,u+q,v+q*.85+1),fill=(48,70,34)); D.ellipse((u-q,v-q*.85,u+q,v+q*.85),fill=(int(88*s),int(118*s),int(56*s))); D.line((x,y,u,v),fill=(118,146,92),width=1)
    def flower(D,x,y,r):
        c=((226,220,206),(212,168,180))[int(r.random()<.3)]; q=r.uniform(2.2,3.4); D.ellipse((x-q,y-q+1.5,x+q,y+q+2),fill=(50,70,36))
        for k in range(9): a=k*.7; D.ellipse((x+np.cos(a)*q*.6-1.4,y+np.sin(a)*q*.5-1.4,x+np.cos(a)*q*.6+1.4,y+np.sin(a)*q*.5+1.4),fill=tuple(int(v*(1.0 if k%2 else .9)) for v in c))
    return sunny(stamp(stamp(im,16000,46,leaf,m),900,47,flower,m),1.20,(1.02,1.03,.95))
def barley():
    big=fbm(60,520,4); c=mix(col(120,98,56),col(104,88,48),st(-1.2,1.6,big))*(1+.12*fbm(61,10,3))[...,None]; fl=fbm(62,360,3)*.55+.55; im=blades(I(c),105000,63,(9,20),GOLD,flow=fl); im=blades(im,34000,64,(16,30),GOLD[1:],flow=fl,mask=st(-.5,1.3,fbm(65,150,4)))
    return blades(im,9000,66,(7,14),GREEN,flow=fl,mask=st(.4,1.6,fbm(67,240,4)))
def salt():
    d,e,i=cells(80,430); d2,e2,_=cells(81,5200); rim=np.exp(-((e-d-9)/6.)**2); crack=1-st(0,5.5,e-d); h=rim*2.4+fbm(82,30,5,.6)*.5-crack*3+.5*np.exp(-((e2-d2)/2.5)**2); l=lit(gf(h,.9,mode='wrap'),.9); c=mix(col(196,184,170),col(178,164,150),st(-1,1.4,fbm(83,420,4))); c=mix(c,col(212,186,176),st(.2,1.8,fbm(84,300,3))*.45); c=c*np.random.default_rng(85).uniform(.95,1.04,430)[i][...,None]*(1+.16*l)[...,None]; c=mix(c,col(126,104,88),crack*.80); c=c+rim[...,None]*9
    def cry(D,x,y,r): q=r.uniform(1.2,3.2); a=r.uniform(0,1.57); p=[(x+np.cos(a+k*1.571)*q*(1+.4*(k%2)),y+np.sin(a+k*1.571)*q*.85*(1+.4*(k%2))) for k in range(4)]; D.polygon([(u+1,v+1.5) for u,v in p],fill=(156,138,124)); D.polygon(p,fill=(222,210,199)); D.line((p[0],p[1]),fill=(240,232,224))
    return stamp(I(c),1500,86,cry,st(-.5,1.5,fbm(87,160,3)))
def shallows():
    d,e,i=cells(100,2300); r=np.random.default_rng(101); g=r.uniform(.78,1.15,2300)[i]; hue=r.random(2300)[i]; h=(1-np.clip(d/24,0,1)**2)*3+fbm(102,16,3)*.3; l=lit(gf(h,1.2,mode='wrap'),.9); st_=mix(col(132,136,118),col(150,130,100),(hue>.6)*1.); c=mix(col(116,112,82),st_*g[...,None],st(0,7,e-d)*(hue>.35)); c=c*(1+.22*l)[...,None]; c=mix(c,col(48,108,104),np.full((N,N),.50)); ca=np.abs(fbm(103,120,3,.5)); c=c+(np.exp(-(ca/.13)**2)*15)[...,None]; return I(c)
def deeps():
    # The deep bed carries the bulk of its colour. A low-alpha water pass
    # keeps the shallow transition from revealing rectangular tile edges.
    b=fbm(120,420,5,.55)
    c=mix(col(38,100,107),col(26,78,91),st(-1.3,1.3,b))
    w=st(.7,1.7,fbm(121,140,4))
    c=mix(c,col(40,96,77),w*.55)
    ca=np.abs(fbm(122,170,3,.5))
    c=c+(np.exp(-(ca/.12)**2)*8)[...,None]
    return I(c)
def path():
    d,e,i=cells(140,2100); r=np.random.default_rng(141); g=r.uniform(.84,1.12,2100)[i]; warm=r.random(2100)[i]; h=(1-np.clip(d/26,0,1)**4)*3+fbm(142,14,3)*.25; l=lit(gf(h,1.1,mode='wrap'),1.0); c=mix(col(150,142,126),col(168,146,116),warm)*g[...,None]*(1+.26*l)[...,None]
    # Fine limestone dust settles in the joints. Keep lichen in isolated
    # pockets so the same flagstone works on meadow and dry salt flats.
    damp=fbm(143,90,4)
    grit=fbm(144,9,3,.6)
    rubble=st(.65,2.2,grit)
    lichen=st(.62,1.66,damp+.33*grit)
    mortar=mix(col(77,67,54),col(95,94,59),lichen)
    mortar+=(9*grit+17*rubble+10*lit(grit,.48))[...,None]
    return I(mix(mortar,c,st(1.0,5.0,e-d)))
def ripple(): z=fbm(160,90,4,.6,512); return I(127+z*42)
P=dict(loam=loam,meadow=meadow,clover=clover,**{'barley-grass':barley,'salt-flat':salt,'spring-shallows':shallows,'spring-deeps':deeps,'garden-path':path,'ripple':ripple})
# ---- borders, 64 px cells: the layout Dead Titan uses, with grass that hangs over the edge
C=64; COL=dict(inner=(0,8),outer=(576,8),side=(1152,8),u=(1728,1),o=(2304,1)); yy,xx=np.mgrid[0:C,0:C]+.5
def wob(r,p): z=sum(gf(r.normal(size=(C+48,C+48)),s)[24:-24,24:-24]*s*3.545*k for s,k in((8,1.),(3.6,.62),(1.6,.34))); e=np.minimum(np.minimum(xx,C-xx),np.minimum(yy,C-yy)); return z*p*st(0,14,e)
def dist(kind,rot):
    H=C/2; d=H-yy if kind=='side' else H-np.hypot(C-xx,yy) if kind=='outer' else np.hypot(xx,C-yy)-H if kind=='inner' else np.where(yy<C*.62,np.hypot(xx-C/2,yy-C*.62)-13,abs(xx-C/2)-13) if kind=='u' else np.hypot(xx-C/2,yy-C/2)-12
    return np.rot90(d,-rot)
def edge(rough,hard,cols,dark,seed,bl=0,L=(6,13),shore=False,crumb=None):
    M=np.zeros((256,2496)); O_=np.zeros((256,2496,4)); r=np.random.default_rng(seed)
    for k,(x0,n) in COL.items():
        for dd in range(1 if k=='o' else 4):
            for i in range(n):
                q=dist(k,dd)+wob(r,rough); s=np.s_[dd*C:dd*C+C,x0+i*C:x0+i*C+C]; M[s]=st(-hard,hard,q); gy,gx=np.gradient(gf(q,1.2)); sl=np.clip(-(gx*sun[0]+gy*sun[1]),-1,1); a=np.exp(-np.clip(-q,0,99)/(4.2*(1.05-.5*sl)))*(q<0)*.42; c=np.broadcast_to(col(*dark),(C,C,3)).copy()
                if shore: f=np.exp(-((q+7+wob(r,1.4))/1.3)**2)*.34; wet=np.exp(-((q+2.2)/2.4)**2)*.55; c=mix(c,col(70,58,40),wet); a=np.maximum(a,wet); c=mix(c,col(226,238,232),f); a=np.maximum(a,f)
                im=Image.fromarray((np.dstack([c,a*255])).clip(0,255).astype('u1'),'RGBA').resize((C*2,C*2),1); D=ImageDraw.Draw(im); pts=np.argwhere((q>-.5)&(q<3.5)); r.shuffle(pts); pts=pts[:int(len(pts)*bl)]; pts=pts[np.argsort(pts[:,0])]
                for y,x in pts:
                    g=np.array([gx[y,x],gy[y,x]]); g/=np.linalg.norm(g)+1e-6; u=(g if crumb else -g)*.9+np.array([0,-.55])+r.normal(size=2)*.32; u/=np.linalg.norm(u); l=r.uniform(*L); p0=np.array([x,y],float); p1,p2=p0+u*l*.55,p0+u*l+np.array([0,l*.12])
                    if min(p2.min(),p1.min(),x,y)<1.5 or max(p2.max(),p1.max(),x,y)>C-1.5: continue
                    c_=(LIGHT if crumb else cols)[r.integers(4)%len(LIGHT if crumb else cols)]; D.line((*(p0*2),*(p1*2)),fill=tuple(int(v*.78) for v in c_)+(255,),width=4); D.line((*(p1*2),*(p2*2)),fill=tuple(c_)+(255,),width=2)
                if crumb:
                    for y,x in np.argwhere((q>-6)&(q<1.5))[::crumb]:
                        w=r.uniform(1.,3.6)
                        if min(x,y)<6 or max(x,y)>C-6: continue
                        x,y=x+r.uniform(-1,1),y+r.uniform(-1,1); c_=cols[r.integers(len(cols))]; D.ellipse((2*x-w,2*y-w*.8+2,2*x+w+1,2*y+w*.8+2),fill=(*dark,150)); D.ellipse((2*x-w,2*y-w*.8,2*x+w,2*y+w*.8),fill=(*c_,255))
                O_[s]=np.asarray(im.resize((C,C),1),float)
    return M,O_
LIGHT=[tuple(int(v*k) for v,k in zip(c,(1.29,1.28,1.14))) for c in GREEN]; EARTH=[(92,66,42),(104,76,50),(80,58,38)]; ED=dict(loam=(4.6,2.0,EARTH,(24,16,10),1,.34,(6,12),29),**{'salt-flat':(4.2,1.4,[(206,194,180),(190,176,160),(224,214,202)],(60,44,34),2,0,(6,12),23),'barley-grass':(5.,1.4,GOLD,(50,38,20),3,.42,(8,17),None),'meadow':(5.,1.4,LIGHT,(28,34,14),4,.46,(6,13),None),'clover':(4.6,1.6,LIGHT[:4],(30,38,16),5,.34,(5,10),None),'garden-path':(2.6,1.2,[(150,142,126),(168,150,122)],(40,34,22),6,0,(5,10),31),'spring-shallows':(4.5,12.,GREEN,(0,0,0),7,0,(5,10),None)})
def borders(n):
    ro,ha,cols,dk,se,bl,L,cr=ED[n]
    for sh in((False,) if n in('spring-shallows','garden-path') else(False,True)):
        M,O2=edge(ro,ha,cols,dk,se,bl,L,sh,cr)
        if n=='spring-shallows': O2[...,3]=0
        Image.fromarray(O2.clip(0,255).astype('u1')).save(f'{O}/edges/{n}{"-shore" if sh else ""}.png')
        if not sh: Image.fromarray((M*255).astype('u1')).save(f'{O}/edges/{n}-mask.png')
if __name__=='__main__':
    for n in sys.argv[1:] or list(P)+['edges']:
        if n=='edges': [borders(k) for k in ED]
        else: P[n]().save(f'{O}/{n}.png')
        print(n,flush=True)
