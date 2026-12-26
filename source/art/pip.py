"""Pip. Geometry is in normal 32px tile pixels, nose along +x, z up.

With the project's resource and session guard, run from the repository root
  blender -b -t 8 --python-exit-code 1 -P source/art/pip.py -- 18 2
  source/.venv/Scripts/python.exe -B -I source/art/pip.py pack
Use 'check' in place of 'pack' for the independent geometry and anchor checks.
"""
import sys, os, math
from pathlib import Path
from functools import lru_cache
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'work' / 'pip-art'
OUT.mkdir(exist_ok=True, parents=True)
ROWS, COLS, CELL, LIFT = 20, 8, 80, 6
WORK = range(8, 15)
S, C, TAU = math.sin, math.cos, math.tau
Q = math.sqrt(.5)
V = np.asarray
OCHRE=(.555,.201,.037)
HONEY=(.77,.354,.077)
RUSSET=(.33,.093,.025)
GOLD=(.705,.294,.051)
CREAM=(.97,.722,.409)
WHITE=(1.,.91,.735)
PAW=(.88,.381,.206)
BLUSH=(.555,.132,.084)
TEAL=(.014,.233,.212)
PALE=(.062,.397,.341)
DEEP=(.006,.108,.119)
INK=(.013,.006,.004)
NOSE=(.333,.051,.038)

def facing(d):
    t=(2-d)*TAU/8
    return np.array(((C(t),S(t),0),(-S(t),C(t),0),(0,0,1)))

def project(p,d):
    q=V(p)@facing(d)
    return np.stack((q[...,0],-(q[...,1]+q[...,2])*Q),-1)

def load(i,d):
    # Pip turns the bundle onto the outward forearm when running away.
    f,y,z=((8.8,0,7.9),(8.5,0,6.9),(8.8,0,8.3),(8.5,0,6.9),
           (7.1,0,9.4),(10.8,0,5.2),(11.2,0,2.7))[i-8]
    side=(1,.52,0,0,0,0,0,-.52)[d]
    return np.array((f-(1 if d==0 else 0),-side*7.8,z))

def write_anchors():
    lines=['-- Screen offset from the feet, in tiles. Pose and heading are zero-based.',
           '-- Clockwise headings begin at north. Each pair is {east, south}.','return {']
    for i in WORK:
        pairs=[]
        for d in range(8):
            x,y=project(load(i,d),d)/32
            pairs.append(f'[{d}]={{{x:.6f},{y:.6f}}}')
        lines.append(f'  [{i}]={{'+', '.join(pairs)+'},')
    (OUT/'pip-anchors.lua').write_text('\n'.join(lines+['}','']),encoding='utf8')

def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-8)

def mix(a,b,t):
    return V(a)+(V(b)-V(a))*V(t)[...,None]

@lru_cache(None)
def sides(n,k):
    return [(j*n+a,j*n+(a+1)%n,(j+1)*n+(a+1)%n,(j+1)*n+a)
            for j in range(k-1) for a in range(n)]+[tuple(reversed(range(n))),tuple(range((k-1)*n,k*n))]

class Skin:
    """Joined geometry with per-vertex paint and coat roughness."""
    def __init__(self):
        self.verts=[]; self.faces=[]; self.paint=[]; self.n=0

    def strip(self,p,col,rough=.69):
        k,n,_=p.shape
        self.verts.append(p.reshape(-1,3))
        self.faces.extend(tuple(self.n+v for v in f) for f in sides(n,k))
        self.n+=k*n
        colors=np.empty((k,n,4))
        colors[...,:3]=col
        colors[...,3]=rough
        self.paint.append(colors.reshape(-1,4))

    def oval(self,p,r,col,rough=.69,n=12,turn=0,tilt=0):
        a=np.arange(n)*TAU/n
        b=np.linspace(-1.505,1.505,n//2+1)[:,None]
        x,y,z=np.broadcast_arrays(np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),np.sin(b))
        x,y,z=(np.stack((x,y,z),-1)*V(r)).transpose(2,0,1)
        x,z=C(tilt)*x-S(tilt)*z,S(tilt)*x+C(tilt)*z
        self.strip(np.stack((C(turn)*x-S(turn)*y,S(turn)*x+C(turn)*y,z),-1)+p,col,rough)

    def cord(self,points,r,col,n=9,k=3):
        pts=V(points,float)
        # Catmull-Rom spine through knuckles, joints, cloth folds or tail.
        ext=np.concatenate(([2*pts[0]-pts[1]],pts,[2*pts[-1]-pts[-2]]))
        t=np.arange(k)[None,:,None]/k
        a,b,c,d=[ext[j:j+len(pts)-1,None] for j in range(4)]
        line=.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(-a+3*b-3*c+d)*t**3)
        line=np.concatenate((line.reshape(-1,3),pts[-1:]))
        tangent=unit(np.gradient(line,axis=0))
        # Parallel transport down the centre line avoids twists around a bend.
        u=np.eye(3)[np.argmin(abs(tangent[0]))]
        axes=[]
        for w in tangent:
            u=unit(u-w*(u@w))
            axes.append(u)
        ax=V(axes)
        ay=np.cross(tangent,ax)
        rr=np.atleast_1d(r)
        rr=np.interp(np.linspace(0,1,len(line)),np.linspace(0,1,len(rr)),rr)
        phi=(np.arange(n)*TAU/n)[None,:,None]
        shape=line[:,None]+rr[:,None,None]*(np.cos(phi)*ax[:,None]+np.sin(phi)*ay[:,None])
        if V(col).ndim==2:
            col=V([np.interp(np.linspace(0,1,len(line)),np.linspace(0,1,len(col)),ch)
                   for ch in V(col).T]).T[:,None]
        self.strip(shape,col)

    def append(self,m,offset=(0,0,0),yaw=0,pitch=0,roll=0):
        vr=np.concatenate(m.verts)
        x,y,z=vr.T
        y,z=y*C(roll)-z*S(roll),z*C(roll)+y*S(roll)
        x,z=C(pitch)*x-S(pitch)*z,S(pitch)*x+C(pitch)*z
        self.verts.append(np.stack((C(yaw)*x-S(yaw)*y,S(yaw)*x+C(yaw)*y,z),-1)+offset)
        self.paint.extend(m.paint)
        self.faces.extend(tuple(i+self.n for i in f) for f in m.faces)
        self.n+=m.n

def head(shut,twitch):
    h=Skin()
    # A rounded occiput, high brow and long, tapering nose with a flour blaze.
    a=np.arange(24)*TAU/24
    y,z=np.cos(a),np.sin(a)
    rings=[]; colors=[]
    for f,w,v,cz in ((-5.45,.55,.4,0),(-5,2.42,2.1,.02),(-3.7,4.45,3.74,.06),
                     (-2,5.55,4.85,.12),(-.1,5.87,5.13,.06),(1.7,5.48,4.74,-.15),
                     (3.15,4.75,3.82,-.5),(4.55,3.58,2.82,-.81),(5.9,2.35,1.91,-1),
                     (7.08,1.12,.95,-1),(7.45,.45,.46,-1.04)):
        rings.append(np.stack((y*0+f,w*y*(1-.12*z),v*z+cz),-1))
        base=mix(OCHRE,HONEY,np.clip(.28+f*.066+z*.17,0,.88))
        colors.append(mix(base,CREAM,np.clip((-z-.22+.045*f)*4,0,1)))
    h.strip(V(rings),V(colors))
    for e in (-1,1):
        # Each ear is a double-walled cup, rolled rim and darker concha.
        ear=Skin()
        profiles=[(-1.08,.07,RUSSET),(-.96,.53,OCHRE),(-.53,.91,GOLD),
                  (.07,1.,CREAM),(.44,.94,HONEY),(.53,.88,PAW),
                  (.32,.72,(.93,.391,.223)),(-.09,.51,BLUSH),(-.38,.26,(.378,.082,.046)),
                  (-.42,.035,(.30,.064,.041))]
        ear.strip(V([np.stack((0*y+depth,3.16*rad*y,3.58*rad*z),-1)
                     for depth,rad,c in profiles]),V([c for _,_,c in profiles])[:,None])
        h.append(ear,(-2.72,e*4.62,3.59+e*.41),e*(.72+.1*e),.47+.13*e+twitch*e,-e*.44)
        eye=V((3.2,e*4.04,1.16))
        if shut:
            h.cord([(2.04,e*5,1.3),(3.25,e*4.28,.88),(4.39,e*3.54,1.18)],
                   [.09,.245,.08],INK)
        else:
            h.oval(eye,(1.21,1.44,1.47),RUSSET,.64,16,turn=e*.86)
            h.oval(eye+(.24,e*.26,.08),(1.15,1.28,1.34),INK,.154,16,turn=e*.86)
            h.oval(eye+(.92,e*.69,.85),.389,(1.45,1.36,1.18),.21,10)
        h.oval((4.92,e*1.37,-1.69),(2.04,1.89,1.47),CREAM,n=14)
        for j in (-1,0,1):
            h.cord([(5.81,e*2.02,-1.42+j*.23),(6.32+j*.72,e*4.62,-1.3+j*.83),
                    (6.18+j*1.76,e*(8.4-j*.28),-1.49+j*1.7)],
                   [.109,.081,.021],(WHITE if j==0 else (.38,.182,.056)),6)
    h.oval((7.39,0,-.95),(.87,1.143,.866),NOSE,.29,14)
    h.oval((7.86,-.35,-.45),.23,PAW,.38,8)
    for p,r in [((6.74,-.24,.24),.39),((6.29,.36,.7),.22),((6.42,-.81,.46),.31),
                ((6.96,.36,.09),.26),((5.96,-.53,.85),.17)]:
        h.oval(p,r,WHITE,n=8)
    for j in range(3):
        h.cord([(1,j*.64-.7,4.3),(-.32,j*.68-.71,5.11),(-2.3-j*.6,j*.75-.7,5.66-.22*j)],
               [.52,.44,.022],(GOLD,HONEY,OCHRE)[j])
    return h

def scarf(m,x,z,run,wave):
    # Bias-cut teal neckerchief, folded over at the top and knotted to one side.
    a=np.arange(32)*TAU/32
    u,v=np.cos(a),np.sin(a)
    profile=[(-1.33,.87,DEEP),(-1.16,1.02,TEAL),(-.94,1.03,PALE),(-.74,1.,TEAL),
             (.04,1.07,TEAL),(.39,1.03,DEEP),(.78,1.06,PALE),(1.19,.97,TEAL),(1.18,.76,DEEP)]
    m.strip(V([np.stack((x+4.82*r*u,5.55*r*v,z+h-u*(1.58 if run else .68)+.44*np.sin(2*a)),1)
               for h,r,col in profile]),V([col for h,r,col in profile])[:,None],.89)
    root=(x-3.32,-4.19,z+1.06)
    m.oval(root,(1.6,1.48,1.57),TEAL,.89)
    for e in (-1,1):
        tail=V(root)+(-5.72-e*.72,e*1.87-1.54,e*1.78-.85+wave*1.07+run*2.15)
        seg=V([root,V(root)+(-2.22,-.86+e*.61,.92*e+.44+wave*.39+run*.95),
               tail+(1.16,.12,.32),tail])
        m.cord(seg,[.48,1.06,.84,.035],[DEEP,TEAL,PALE,TEAL],11)
        m.cord(seg[:-1]+(0,-.76,.21),[.04,.14,.06],(.831,.496,.149),6)

def paw(m,hand,e,drop=False):
    tip=V(hand)
    m.oval(tip,(1.34,1.04,1.01),PAW,n=10)
    for j in (-1,0,1):
        p=tip+(.51,j*.53,.24)
        q=p+(.86,-e*.25,-.16)
        end=q+(.41-.16*abs(j),-.32*e,-.55 if drop else .12)
        m.cord([p,q,end],[.305,.304,.145],[PAW,(1.,.539,.366),PAW],7,2)

def arm(m,shoulder,hand,e):
    mid=mix(shoulder,hand,.51)+(-.78,e*1.4,-.64)
    m.cord([shoulder,mid,hand],[1.8,1.38,.795],[OCHRE,HONEY,PAW],12,5)

def baseline(i):
    running=4<=i<=7 or i==19
    carrying=8<=i<=11
    beat=(i-4)%4
    airborne=beat%2==0 and (running or carrying)
    wave=(1.,.21,-.93,-.08)[beat] if running or carrying else S(i*1.77)*.5
    # Hip, collar, skull, yaw, pitch, roll. Forward compression before a press.
    hip=(-2.53,0,5.63)
    neck=(.12,0,11.25)
    skull=(1.51,0,15.48)
    pose=(.0,.0,.0)
    if running:
        up=1.22 if airborne else -.29
        hip=(-4.1,0,5.59+up)
        neck=(2.04,0,7.03+up)
        skull=(5.71,.46*wave,9.16+up)
        pose=(.057*wave,-.145+.09*wave,.05*wave)
    elif carrying:
        up=.85 if airborne else -.31
        hip=(-2.78,0,6.25+up)
        neck=(.16,0,11.62+up)
        skull=(1.46,.32*wave,15.89+up)
        pose=(.108*wave,.134+.017*wave,.089*wave)
    elif i==1:
        neck=(.06,0,11.73)
        skull=(1.27,0,16.02)
        pose=(.08,.087,-.045)
    elif i==2:
        skull=(1.88,0,14.86)
        pose=(.028,-.161,.09)
    elif i==3:
        neck=(.02,0,12.55)
        skull=(.5,0,17.06)
        pose=(-.25,.395,-.157)
    elif i==12:
        neck=(-1.03,0,12.62)
        skull=(-.49,0,17.)
        pose=(-.086,.253,.044)
    elif i==13:
        neck=(1.51,0,9.91)
        skull=(3.51,0,13.65)
        pose=(-.055,-.15,.062)
    elif i==14:
        hip=(-2.95,0,4.91)
        neck=(1.68,0,8.32)
        skull=(4.95,0,10.71)
        pose=(0,-.344,-.096)
    elif i==15:
        neck=(.55,0,10.26)
        skull=(2.36,0,14.07)
        pose=(-.245,-.24,-.31)
    elif i==16:
        hip=(-2.64,0,4.96)
        neck=(.25,-.85,6.46)
        skull=(3.9,-2.44,5.54)
        pose=(-.79,-.288,-.31)
    elif i==17:
        neck=(0,0,11.71)
        skull=(1.06,-.43,16.04)
        pose=(.29,.135,-.32)
    elif i==18:
        hip=(-2.41,0,7.07)
        neck=(1.86,0,12.14)
        skull=(3.94,0,16.57)
        pose=(.04,-.28,.056)
    return V(hip),V(neck),V(skull),pose,running,carrying,airborne,wave

def mouse(i):
    m=Skin()
    hip,neck,skull,pose,run,carry,air,wave=baseline(i)
    # Pear-shaped haunch, thinning towards the shoulder, pale ventral bib.
    # Rotate the whole skin along the spine so the running belly stays low.
    a=np.arange(28)*TAU/28
    u,v=np.cos(a),np.sin(a)
    ba=unit(neck-hip)
    ba[2]=max(ba[2],.34)
    ba=unit(ba)
    belly=np.array((ba[2],0,-ba[0]))
    verts=[]; colors=[]
    for frac,r,w in ((-.69,.55,.64),(-.6,2.52,2.8),(-.37,4.5,4.51),
                     (-.07,5.49,5.36),(.18,5.75,5.73),(.48,5.44,5.4),(.82,4.51,4.57),
                     (1.05,3.96,3.8),(1.32,2.93,2.95),(1.51,.45,.42)):
        center=mix(hip,neck,frac)
        row=center+belly*(u*r)[:,None]+np.array((0.,w,0.))*v[:,None]
        row[:,2]=np.maximum(row[:,2],.49)
        base=mix(RUSSET,GOLD,np.clip(.53+.49*u+.22*frac,.075,1))
        colors.append(mix(base,CREAM,np.clip(4.4*(u-.47),0,1)))
        verts.append(row)
    m.strip(V(verts),V(colors))
    # Little swept tufts along the back. Fixed roots across poses.
    for a in (-.81,-.42,0,.42,.81):
        p=mix(hip,neck,.29)-belly*(C(a)*5.14)+(0,5.21*S(a),0)
        m.cord([p,p-.56*belly-.53*ba,p-.64*belly-2.12*ba],
               [.53,.47,.021],[OCHRE,GOLD,RUSSET],7)
    # Long tapering, recurved prehensile tail. At rest it wraps around the feet.
    start=hip+(-3.11,0,-1.35)
    tail=[start,(-9.47,-.52,2.17),(-12.42,-2.52,.91),(-11.63,-7.63,.74),
          (-5.63,-10.25,.63),(.4,-9.86,.47),(2.03,-7.86,.59),(.62,-6.84,.55)]
    if run or carry or i in (12,13,14,18):
        tail=[start,(-9.76,.43*wave,4.11),(-13.36,1.71*wave,4.03+wave*1.22),
              (-15.53,2.76*wave,7.77+wave*2.32),(-14.72,2.84*wave,10.48+wave*2.48),
              (-12.05,2.23*wave,11.97+wave*2.33),(-10.63,2.01*wave,10.43+wave*1.22)]
        if run:
            tail=[start,(-9.18,.49*wave,6.11),(-13.44,2.39*wave,6.14+wave*1.47),
                  (-16.19,3.77*wave,5.09+wave*2.49),(-17.32,4.65*wave,3.49+wave*1.89),
                  (-17.26,6.68*wave,2.68+wave*1.49),(-16.06,8.29*wave,2.84+wave*1.31)]
    elif i==16:
        tail=[start,(-8.67,2.42,1.75),(-12.13,-.82,.89),(-10.83,-6.62,.76),
              (-4.55,-10.19,.68),(3.55,-11.46,.77),(9.57,-10.24,1.16),(10.45,-7.42,1.87)]
    else:
        tail[-2]=V(tail[-2])+(1.42*wave,.31,.62*wave)
        tail[-1]=V(tail[-1])+(2.84*wave,.66,1.02*wave)
    m.cord(tail,[1.23,.94,.78,.63,.49,.33,.095],
           [RUSSET,(.54,.176,.094),PAW,(.93,.415,.247)],12,5)
    feet=[]
    for e in (-1,1):
        phase=e*wave
        stride=run or carry
        foot=V((-.14,3.91*e,.82))
        if stride:
            foot=V(((-6.99 if run else -2.48)+phase*5.53,
                    e*3.56,1.78+.91*phase if air else .87+.86*int(phase>0)))
        if i==19: foot=V((-10.38,e*3.41,2.65+phase))
        if i==18: foot=V((-1.13,e*3.24,.89))
        if i==14: foot=V((-1.35,e*5.2,.82))
        if i==16: foot=V((.09,e*3.61,.76))
        heel=foot+(-1.2,0,.39)
        knee=mix(hip,foot,.33)+(1.08,e*2.24,.37)
        m.oval(knee,(3.03,2.26,3.48),OCHRE,n=16,tilt=.32)
        m.cord([knee,mix(knee,heel,.63)+(-1.29,0,-.19),heel],
               [2.43,1.83,.86],[GOLD,OCHRE,PAW],12)
        m.oval(foot,(2.45,1.23,.87),PAW,n=12,tilt=-.08 if i==18 else .0)
        for j in (-1,0,1):
            m.oval(foot+(1.8-.25*abs(j),j*.71,-.11),(.98,.421,.539),
                   (.96,.475,.282),n=8,turn=.16*j)
        feet.append(foot)
        if i not in WORK:
            hand=(4.77,.98*e,7.12)
            if run: hand=(6.83-4.42*phase,e*3.51,1.84+.89*phase if air else 1.12)
            if i==19: hand=(11.77,e*3.29,2.76+.35*phase)
            if i==16: hand=(6.72,-4.31+e*1.65,1.16)
            if i==17: hand=(1.11+e*1.43,-5.43,14.21-e*.65)
            if i==18: hand=(10.04,e*3.67,10.81)
            if i==15: hand=(6.53,e*2.14,4.41)
            arm(m,neck+(-.73,3.56*e,-1.33),hand,e)
            paw(m,hand,e,run or i==18)
            if run: feet.append(V(hand))
    scarf(m,neck[0],neck[2],int(run),wave)
    m.append(head(i in (2,16,17),.16*wave),skull,*pose)
    if i==19:
        m.oval((15.26,-1.74,1.14),(2.16,1.04,.35),(.85,.248,.017),n=12,turn=-.64,tilt=.36)
        m.cord([(12.63,.11,.48),(15.26,-1.74,1.41),(16.51,-2.6,1.86)],
               [.16,.13,.02],RUSSET,6)
    return m,V(feet),V(tail)

def working(i,d):
    _,neck,*_=baseline(i)
    m=Skin()
    forward=Skin()
    cargo=load(i,d)
    # The near hand curls around the lower edge. The far hand steadies the rear.
    for e in (-1,1):
        near=int(d<=4 and e==-1 or d>4 and e==1)
        hand=cargo+(-1.55 if near else -.65,e*2.85,-1.98 if i!=14 else .89)
        if d in (0,4):
            hand=cargo+(1.5 if d==4 else -1.1,e*2.98,-1.86 if i!=14 else .67)
        arm(m,neck+(-.73,3.56*e,-1.33),hand,e)
        paw(m,hand,e,i>=13)
        if near or d in (0,4):
            paw(forward,hand,e,i>=13)
    return m,forward

def check_mesh(m,i,headings):
    v=np.concatenate(m.verts)
    p=np.concatenate(m.paint)
    assert v.shape==(m.n,3) and p.shape==(m.n,4)
    assert np.isfinite(v).all() and np.isfinite(p).all()
    assert all(min(f)>=0 and max(f)<m.n and len(f)==len(set(f)) for f in m.faces)
    for d in headings:
        a=project(v,d)+(0,LIFT)
        assert abs(a).max()<18.85,(i,d,a.min(0),a.max(0))

def check():
    for i in range(ROWS):
        m,feet,tail=mouse(i)
        check_mesh(m,i,range(COLS))
        if i in WORK:
            for d in range(COLS):
                for armset in working(i,d): check_mesh(armset,i,[d])
    print('160 mouse cells and 56 foreground paw cells fit. No invalid face, vertex or colour.')

def render(samples=18,res=2):
    # One Cycles frame. Each body mesh is lit in all eight orientations via
    # linked duplicates. Only the grip has a view-dependent offset.
    import ctypes
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(Path(__file__).parent))
    import kit
    import resources_guard
    if os.name=='nt':
        ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1),0x4000)
    def guard():
        busy=resources_guard.conflict(render=True)
        free=resources_guard.available()
        if busy or free<3.5:
            raise RuntimeError(f'FARM_RELEASE_MEMORY {free:.2f} GiB {busy}')
    guard()
    sc=kit.reset(samples)
    sc.render.threads_mode='FIXED'
    sc.render.threads=8
    sc.render.use_persistent_data=False
    sc.cycles.max_bounces=3
    sc.cycles.diffuse_bounces=2
    sc.cycles.glossy_bounces=2
    kit.daylight()
    height=ROWS+len(WORK)
    kit.camera(COLS*CELL/64,height*CELL/64)
    sc.render.resolution_x=COLS*CELL*res
    sc.render.resolution_y=height*CELL*res
    sc.render.resolution_percentage=100
    def paint(g):
        v=g.n('ShaderNodeAttribute',attribute_name='pip')
        c=v.outputs['Color']
        r=v.outputs['Alpha']
        grain=g.noise(77,3,.63,g.map((.68,1.53,1.03)))
        coat=g.mix(g.ramp(grain,[(.24,.235),(.72,.0)]),c,(.034,.012,.005))
        shaded=g.mix(g.mul(g.ao(.071),.48),coat,(.021,.008,.005))
        g.bsdf(Base_Color=shaded,Roughness=r,Sheen_Weight=g.mul(r,.053),
               Normal=g.bump(grain,g.mul(r,.216),.003))
    kit.SPEC['pip']=paint
    def place(m,i,dirs):
        check_mesh(m,i,dirs)
        base=kit.mesh(np.concatenate(m.verts)/32,m.faces,'pip',0,180)
        col=base.data.color_attributes.new('pip','FLOAT_COLOR','POINT')
        col.data.foreach_set('color',np.concatenate(m.paint).astype('f').ravel())
        for j,d in enumerate(dirs):
            o=base if j==0 else base.copy()
            if j: sc.collection.objects.link(o)
            o.rotation_euler=(0.,0.,(2-d)*TAU/8)
            o.location=((d+.5-COLS/2)*CELL/64,((height/2-i-.5)*CELL/64-LIFT/32)/Q,0.)
    for i in range(ROWS):
        place(mouse(i)[0],i,range(COLS))
        if i in WORK:
            for d in range(COLS):
                hands,front=working(i,d)
                place(hands,i,[d])
                place(front,ROWS+i-WORK.start,[d])
    guard()
    tmp=OUT/'atlas.partial.png'
    sc.render.filepath=str(tmp)
    kit.bpy.ops.render.render(write_still=True)
    os.replace(tmp,OUT/'atlas.png')
    print('Pip atlas ready to pack.',flush=True)

def shade(i,d,feet,tail):
    # Small contact lobes follow the feet and curling tail. The softer body
    # shadow is compressed along the kit sun vector so it stays inside a cell.
    y,x=np.mgrid[0:CELL,0:CELL]*.5+.25-CELL/4
    y-=LIFT
    def lobe(x0,y0,rx,ry):
        return np.exp(-(((x-x0)/rx)**2+((y-y0)/ry)**2))
    hip,neck,skull,pose,run,carrying,air,wave=baseline(i)
    def ground(p):
        return project((p[0],p[1],0),d)
    hx,hy=ground(hip)
    sx,sy=ground(skull)
    sh=.31*lobe(hx+1.,hy,5.42,3.66)
    sh+=.198*lobe(sx+3.4,sy,5.34,3.79)
    sh+=.15*lobe((hx+sx)*.5+2.79,(hy+sy)*.5,7.14,4.23)
    for f in feet:
        sh+=.29*min(1.,1.2/f[2])*lobe(*ground(f),2.42,1.4)
    if not (run or carrying or i in (12,13,14,18)):
        ts=np.zeros_like(sh)
        for a,b in zip(tail,tail[1:]):
            for p in np.linspace(a,b,6):
                xx,yy=ground(p)
                ts=np.maximum(ts,.19*lobe(xx+.52,yy,.97,.81))
        sh+=ts
    taper=np.clip((19.05-np.maximum(abs(x),abs(y+LIFT)))*.5,0,1)
    return np.minimum(sh,.664)*taper

def pack():
    # Box-filter premultiplied RGBA, as in source/pack.py. The two output
    # textures preserve transparent padding at every 80px cell boundary.
    from PIL import Image
    im=Image.open(OUT/'atlas.png').convert('RGBA')
    width=COLS*CELL
    factor=im.width//width
    assert factor and im.size==(width*factor,(ROWS+len(WORK))*CELL*factor)
    atlas=Image.new('RGBA',(width,(ROWS+len(WORK))*CELL))
    for i in range(ROWS+len(WORK)):
        if i<ROWS: _,feet,tail=mouse(i)
        for d in range(COLS):
            x=d*CELL; y=i*CELL
            block=im.crop(tuple(a*factor for a in (x,y,x+CELL,y+CELL)))
            a=np.asarray(block,dtype='f')/255
            a[...,:3]*=a[...,3:]
            a=a.reshape(CELL,factor,CELL,factor,4).mean(axis=(1,3))
            assert a[...,-1].max()>.5,(i,d,'blank cell')
            if i<ROWS:
                s=shade(i,d,feet,tail)[...,None]*(1-a[...,3:])
                a[...,:3]+=s*(.094,.061,.035)
                a[...,3:]+=s
            a[...,:3]/=np.maximum(a[...,3:],1.e-6)
            a[a[...,3]<.015]=0
            assert max(a[0,:,3].max(),a[-1,:,3].max(),a[:,0,3].max(),a[:,-1,3].max())<.02,(i,d,'clip')
            atlas.paste(Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1')),(x,y))
    for name,a,b in [('pip',0,ROWS),('pip-paws',ROWS,ROWS+len(WORK))]:
        tmp=OUT/(name+'.partial.png')
        atlas.crop((0,a*CELL,width,b*CELL)).save(tmp)
        os.replace(tmp,OUT/(name+'.png'))
    print('Packed and checked all 216 cells for content and clipping.')

if __name__=='__main__':
    write_anchors()
    if '--' in sys.argv:
        render(*map(int,sys.argv[sys.argv.index('--')+1:]))
    elif sys.argv[-1]=='check':
        check()
    elif sys.argv[-1]=='pack':
        pack()
    else:
        raise SystemExit(__doc__)

