"""pack.py   turns renders into the sheets the game reads and writes prototypes/art.lua. Things that have not changed are skipped."""
import os,sys,glob,json,re,numpy as np
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); Q=R+'/renders'; G=R+'/mod/kettlevale/graphics'; sys.path.insert(0,R+'/source')
CF=Q+'/pack.json'; CACHE=json.load(open(CF)) if os.path.exists(CF) else {}; PX=64; VER=9
MACH=json.load(open(Q+'/sizes.json')) if os.path.exists(Q+'/sizes.json') else {}
from art.playback import frame_count, preview_times
def load(p,k=2):
    """premultiplied, shrunk k times"""
    a=np.asarray(Image.open(p).convert('RGBA'),'f'); a[...,:3]*=a[...,3:]/255; h,w=a.shape[0]//k*k,a.shape[1]//k*k; return a[:h,:w].reshape(h//k,k,w//k,k,4).mean((1,3))
def pixels(a):
    a=a.copy()
    al=a[...,3:]
    a[...,:3]=np.where(al>.5,a[...,:3]*255/np.maximum(al,.5),0)
    al[al<5]=0
    return np.clip(a+.5,0,255).astype('u1')
def write_png(rgba,p):
    os.makedirs(os.path.dirname(p),exist_ok=True)
    Image.fromarray(rgba).save(p+'.tmp','PNG',compress_level=6)
    os.replace(p+'.tmp',p)
def save(a,p):
    write_png(pixels(a),p)
def box(al,t=6):
    y,x=np.where(al>t)
    if not len(y): return None
    return max(0,int(x.min())-1)&~1,max(0,int(y.min())-1)&~1,min(al.shape[1],int(x.max())+3)&~1,min(al.shape[0],int(y.max())+3)&~1
def entry(f,b,W,H,dy,px=PX,**k): x0,y0,x1,y1=b; return dict(file=f,w=x1-x0,h=y1-y0,shift=[round((x0+x1)/2/px-W/2,5),round((y0+y1)/2/px-H/2-dy,5)],**k)
def shadow(d,f,W,H,dy,only=None):
    a=load(d,4); a[...,:3]=0; a[...,3]=np.clip(a[...,3]*1.05-3,0,255); b=box(a[...,3],4); save(a[b[1]:b[3],b[0]:b[2]],f'{G}/{f}.png'); return entry(f,b,W,H,dy,32,scale=1)
def moving(D,most=3):
    """rectangles that hold everything that moves"""
    from scipy.ndimage import label,find_objects,binary_dilation
    m=binary_dilation(D>14,iterations=5); L,n=label(m)
    # Align before merging. Expanding adjacent bounds afterwards can double the
    # opacity of a shared two-pixel strip along an antialiased silhouette.
    Rr=[even([s[1].start,s[0].start,s[1].stop,s[0].stop],D.shape[1],D.shape[0]) for s in find_objects(L)]
    ar=lambda r:(r[2]-r[0])*(r[3]-r[1]); un=lambda a,b:[min(a[0],b[0]),min(a[1],b[1]),max(a[2],b[2]),max(a[3],b[3])]
    while True:                                            # join what overlaps, then the cheapest pairs until few are left
        best=None
        for i in range(len(Rr)):
            for j in range(i): u=un(Rr[i],Rr[j]); c=ar(u)-ar(Rr[i])-ar(Rr[j]); ov=min(Rr[i][2],Rr[j][2])>max(Rr[i][0],Rr[j][0]) and min(Rr[i][3],Rr[j][3])>max(Rr[i][1],Rr[j][1]); c=-1e9 if ov else c; best=(c,i,j,u) if best is None or c<best[0] else best
        if best is None or (best[0]>-1e8 and best[0]>0 and len(Rr)<=most): return Rr
        _,i,j,u=best; Rr=[r for k,r in enumerate(Rr) if k not in(i,j)]+[u]
def sheet(F,r,f):
    # Convert one crop at a time. The longest cycles no longer require
    # several copies of a complete floating-point sprite sheet in memory.
    w,h=r[2]-r[0],r[3]-r[1]; c=max(1,min(len(F),4096//w)); n=-(-len(F)//c)
    S=np.zeros((n*h,c*w,4),'u1')
    for i,a in enumerate(F):
        S[i//c*h:i//c*h+h,i%c*w:i%c*w+w]=pixels(a[r[1]:r[3],r[0]:r[2]])
    write_png(S,f'{G}/{f}.png')
    return dict(frames=len(F),cols=c)
class Sequence:
    """Reopen individual frames for the large banquet instead of retaining a full turn."""
    def __init__(self,paths): self.paths=paths
    def __len__(self): return len(self.paths)
    def __getitem__(self,i): return load(self.paths[i])
def even(r,W,H): return [max(0,r[0])&~1,max(0,r[1])&~1,min(W,r[2]+1)&~1,min(H,r[3]+1)&~1]
def machine(n,W,H,dy):
    d=f'{Q}/m/{n}'; e={}; o=f'entity/{n}/'
    if os.path.exists(d+'/shadow.png'): e['shadow']=shadow(d+'/shadow.png',o+'shadow',W+5,H+2,dy)
    if os.path.exists(d+'/off.png'): a=load(d+'/off.png'); b=box(a[...,3]); save(a[b[1]:b[3],b[0]:b[2]],f'{G}/{o}off.png'); e['off']=entry(o+'off',b,W,H,dy)
    if n in STILL: a=load(d+'/still.png'); b=box(a[...,3]); save(a[b[1]:b[3],b[0]:b[2]],f'{G}/{o}whole.png'); e['whole']=entry(o+'whole',b,W,H,dy); e['base']=e['whole']; return e
    count=frame_count(n)
    P=[f'{d}/f{i:03d}.png' for i in range(count)]
    if not all(map(os.path.isfile,P)):
        if CACHE.get('m:'+n,{}).get('e',{}).get('anims'):
            return None
        if not os.path.exists(d+'/still.png'): return None
        a=load(d+'/still.png'); b=box(a[...,3]); save(a[b[1]:b[3],b[0]:b[2]],f'{G}/{o}whole.png'); e['whole']=entry(o+'whole',b,W,H,dy); e['base']=e['whole']; return e
    F=Sequence(P) if count*W*H>6000 else [load(p) for p in P]
    base=F[0].copy()
    # Accumulate in two frames rather than stacking another whole banquet loop in RAM.
    lo=base.copy(); hi=base.copy()
    for f in F:
        np.minimum(lo,f,out=lo)
        np.maximum(hi,f,out=hi)
    Rr=moving((hi-lo).max(-1)); e['anims']=[]
    for i,r in enumerate(Rr): k=sheet(F,r,o+f'move{i+1}'); e['anims'].append(entry(o+f'move{i+1}',r,W,H,dy,**k)); base[r[1]:r[3],r[0]:r[2]]=0
    b=box(base[...,3])
    if b: save(base[b[1]:b[3],b[0]:b[2]],f'{G}/{o}base.png'); e['base']=entry(o+'base',b,W,H,dy)
    T=None
    if n in COL:
        paths=[f'{d}/t{i:03d}.png' for i in range(count)]
        if not all(map(os.path.isfile,paths)):raise OSError('Waiting for tint renders: '+n)
        T=[load(p) for p in paths]
        mask=T[0][...,3].copy()
        for t in T[1:]: np.maximum(mask,t[...,3],out=mask)
        b=even(box(mask),base.shape[1],base.shape[0])
        k=sheet(T,b,o+'tint'); e['tint']=[entry(o+'tint',b,W,H,dy,**k)]
    web(n,F,T); return e
# The live preview follows the recipe examples in the photo harness.
COL={'brick-oven':(.80,.50,.22),'orchard':(1,.24,.13),'sugar-boiler':(1,.74,.34),'glasshouse':(1,.62,.16),'roaster':(.42,.24,.14),'tunnel-oven':(1,.84,.5),'fermenting-tub':(.98,.86,.5),'fruit-press':(.92,.34,.16)}
def web(n,F,T):
    """the moving picture for the live page"""
    L=[]; os.makedirs(Q+'/web',exist_ok=True)
    for i in range(len(F)):
        a=F[i].copy()
        if T is not None: c=np.array([*COL[n],1]); t=T[i]*c; a=t+a*(1-t[...,3:]/255)
        al=a[...,3:]; L.append(Image.fromarray(np.clip(np.concatenate([np.where(al>.5,a[...,:3]*255/np.maximum(al,.5),0),al],-1),0,255).astype('u1')))
    L[0].save(f'{Q}/web/{n}.webp',save_all=True,append_images=L[1:],duration=preview_times(n,len(L)),loop=0,quality=82,method=2)
STILL=('produce-crate','pantry-cupboard','copper-vat','line-post','lantern')
def root_contact(shadow,dy,root):
    """Overlap the cast shadow with a soft contact footprint under the root flare."""
    h,w=shadow.shape[:2]
    x0,r=root
    y,x=np.ogrid[:h,:w]
    # The long shadow pass has its own canvas at 32 px/tile. Project the
    # ground at 45 degrees, including the off-centre wild apple trunks.
    dx=(x+.5-w/2)/32-x0
    dy_ground=((y+.5-h/2)/32-dy)*np.sqrt(2)
    # Extend a short distance into the cast shadow. This keeps the full
    # width of the foot in contact after the game filters the thin trunks.
    d=np.hypot(dx-np.clip(dx,0,.26),dy_ground)
    t=np.clip((3.25*r-d)/(1.7*r),0,1)
    shadow[...,3]=np.maximum(shadow[...,3],255*t*t*(3-2*t))
def rowset(n,s):
    P=sorted(glob.glob(f'{Q}/rows/{n}/r*_f*.png'))
    if len(P)<s['rows']*s['frames']: return None
    o=f'set/{n}'; W,H,dy=s['w'],s['h'],s['dy']; A=[[load(f'{Q}/rows/{n}/r{r:02d}_f{f:03d}.png') for f in range(s['frames'])] for r in range(s['rows'])]; h,w=A[0][0].shape[:2]
    if s.get('ground'):
        for q in A:
            for a in q: a[a[...,3]<8]=0
    if s.get('crop')=='tile':
        from belt_joints import belt_joints
        belt_joints(A)
    sh=[f'{Q}/rows/{n}/s{r:02d}.png' for r in range(s['rows'])] if s.get('shadow') else []
    e=dict(file=o,w=w,h=h,shift=[0,-dy] if dy else [0,0],rows=len(A),frames=s['frames'])
    if s.get('bake'):                                      # pipes: a soft shadow painted under them
        for q,p in zip(A,sh): t=load(p); t[...,:3]=0; t*=.75; q[0][:]=q[0]+t*(1-q[0][...,3:]/255)
    elif sh and all(map(os.path.exists,sh)):
        S=[load(p,4) for p in sh]
        if 'roots' in s:
            for a,root in zip(S,s['roots'],strict=True): root_contact(a,dy,root)
        for a in S: a[...,:3]=0; a[a[...,3]<8]=0
        if not n.startswith('chute'):save(np.concatenate(S),f'{G}/{o}-shadow.png')
        e['shadow']=dict(file=o+'-shadow',w=S[0].shape[1],h=S[0].shape[0],shift=e['shift'],scale=1)
    if n.startswith('chute'):                              # the game wants the four directions next to each other
        for j,way in enumerate(('in','out')): I=[j*4+(i+2*j)%4 for i in range(4)]; save(np.concatenate([A[i][0] for i in I],1),f'{G}/{o}-{way}.png'); save(np.concatenate([S[i] for i in I],1),f'{G}/{o}-{way}-shadow.png')   # the game turns the exit half round
        return e
    if n in('tuft','reeds'):                       # lift the greens, soften the baked shadow
        for q in A:
            for a in q: l=a[...,:3].max(-1)/np.maximum(a[...,3],1); g=np.clip((l-.06)/.10,0,1)[...,None]; a[...,:3]=np.minimum(a[...,:3]*(1+.5*g),a[...,3:]); a[...,3:]*=.55+.45*g; a[...,:3]=np.minimum(a[...,:3],a[...,3:])
    if n.startswith('ore-'):                               # each of eight variations sits a little off the middle of its tile, so a field never shows rows
        O=((-14,8),(12,-13),(15,10),(-7,-15),(8,15),(-15,-6),(14,-3),(-3,12)); A=[[np.roll(a,O[v][::-1],(0,1)) for a in A[v%len(A)]] for v in range(8)]
    if n.startswith('ore-'): A=[list(q) for q in zip(*A)]    # the game wants fullness going down and variety going across
    save(np.concatenate([np.concatenate(q,1) for q in A]),f'{G}/{o}.png'); return e
def arm(n):
    e={}
    for r,(k,h) in enumerate((('upper',166),('open',198),('closed',198))): a=load(f'{Q}/rows/{n}/r{r:02d}_f000.png',1); c=a.shape[0]//2; a=a[c-h//2:c+h//2]; save(a,f'{G}/set/{n}-{k}.png'); e[k]=dict(file=f'set/{n}-{k}',w=a.shape[1],h=a.shape[0],scale=.25)
    return e
def lua(v):
    if isinstance(v,bool): return str(v).lower()
    if isinstance(v,(int,float)): return repr(v)
    if isinstance(v,str): return json.dumps(v)
    if isinstance(v,(list,tuple)): return '{'+','.join(lua(x) for x in v)+'}'
    return '{'+','.join(f'[{lua(k)}]={lua(x)}' for k,x in v.items())+'}'
def stamp(L): return [VER]+sorted([os.path.basename(p),int(os.path.getmtime(p))] for p in L)
def job(k):
    kind,n=k.split(':'); P=glob.glob(f'{Q}/m/{n}/*.png') if kind=='m' else glob.glob(f'{Q}/rows/{n}/*.png')
    if not P: return k,None,None
    st=json.loads(json.dumps(stamp(P)+[MACH.get(n) if kind=='m' else SETS.get(n)]))
    if n in ('belt','belt-marble'):st.append('matched-ports-v1')
    if kind=='m' and n not in STILL:
        frames=frame_count(n)
        st.append(frames)
        if any(not os.path.isfile(f'{Q}/m/{n}/{letter}{i:03d}.png') for letter in ('ft' if n in COL else 'f') for i in range(frames)):
            return k,CACHE.get(k,{}).get('e'),None
    if CACHE.get(k,{}).get('stamp')==st: return k,CACHE[k]['e'],st
    try: e=machine(n,*MACH[n]) if kind=='m' else arm(n) if n.startswith('arm-') and n!='arm-base' else rowset(n,SETS[n])
    except (OSError,SyntaxError) as x: print('not finished',n,x); return k,CACHE.get(k,{}).get('e'),None      # a picture is being written right now
    print('packed',n,flush=True); return k,e,st
_S=json.load(open(Q+'/sets.json')) if os.path.exists(Q+'/sets.json') else {}; SETS=_S
if __name__=='__main__':
    from multiprocessing import Pool
    y,x=np.mgrid[0:64,0:64]-31.5; g=np.clip(1-np.hypot(x,y)/31,0,1)**2.2; os.makedirs(G+'/set',exist_ok=True); Image.fromarray(np.dstack([g*255,g*205,g*120,g*255]).astype('u1')).save(G+'/set/glow.png'); Image.fromarray(np.dstack([x*0,x*0,x*0,np.clip(1-np.hypot(x,y*1.5)/30,0,1)**1.2*165]).astype('u1')).save(G+'/set/dish-shadow.png')
    J=[f'm:{n}' for n in MACH]+[f'r:{n}' for n in SETS]
    with Pool(4) as p: out=p.map(job,J,chunksize=1)
    A={}
    for k,e,st in out:
        if e: A[k[2:]]=e
        if e and st: CACHE[k]=dict(e=e,stamp=st)
    json.dump(CACHE,open(CF,'w')); ic=0
    for d in('icons','micons'):
        for p in glob.glob(f'{Q}/{d}/*.png'):
            t=f'{G}/icons/{os.path.basename(p)}'
            if not os.path.exists(t) or os.path.getmtime(t)<os.path.getmtime(p):
                try: save(load(p,2),t); ic+=1
                except OSError: pass
    open(R+'/mod/kettlevale/prototypes/art.lua','w',encoding='utf8',newline='\n').write('-- written by source/pack.py, do not edit\nreturn '+lua(A)+'\n'); print(len(A),'pieces,',ic,'new icons')
