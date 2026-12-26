"""Kettlevale art kit. Camera, lights, materials and procedural models.
Tiles are units, z is up, a machine stands on z=0 around the origin and its front looks towards -y (down on the screen).
Objects are never stretched: a wheel lying on the ground is drawn as an ellipse, 0.707 as high as wide. Only the ground itself is laid out deeper, see lay()."""
import bpy,math,random,sys,os,numpy as np
from mathutils import Vector,Matrix,noise
TAU=2*math.pi; TILT=math.radians(45); SY=1/math.cos(TILT); PX=64   # the one camera of the whole game: orthographic, 45 degrees, no yaw. a level circle is drawn 0.707 as high as wide, like vanilla
class K: mats={}; stack=[]; root=None; seed=1; objs=[]; tint=[]; tinting=False
# ------------------------------------------------------------------ scene
def reset(samples=64):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences
    for t in ('OPTIX','CUDA'):
        try:
            pr.compute_device_type=t; pr.get_devices()
            for d in pr.devices: d.use=d.type==t
            if any(d.use for d in pr.devices): break
        except Exception as e: print(e)
    c=sc.cycles; c.device='GPU'; c.samples=samples; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=3; c.transmission_bounces=4; c.transparent_max_bounces=8; c.sample_clamp_indirect=4
    try: c.denoiser='OPENIMAGEDENOISE'; c.denoising_use_gpu=True
    except Exception as e: print(e)
    r=sc.render; r.film_transparent=True; r.use_persistent_data=True; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA'; r.filter_size=1.2
    sc.view_settings.view_transform='Khronos PBR Neutral'; sc.view_settings.exposure=.12
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True
    K.mats={}; K.stack=[]; K.objs=[]; K.phase=[]; K.tint=[]; K.tinting=False; K.root=bpy.data.objects.new('root',None); sc.collection.objects.link(K.root); K.rest={K.root:Matrix()}; K.seed=1
    return sc
def world(col,st):
    nt=bpy.context.scene.world.node_tree; bg=next((n for n in nt.nodes if n.type=='BACKGROUND'),None)
    if bg is None: bg=nt.nodes.new('ShaderNodeBackground'); o=nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0],o.inputs[0])
    bg.inputs[0].default_value=(*col,1); bg.inputs[1].default_value=st
def sun(d,st,col,ang=3.):
    l=bpy.data.lights.new('s','SUN'); l.energy=st; l.color=col; l.angle=math.radians(ang); o=bpy.data.objects.new('s',l); bpy.context.scene.collection.objects.link(o); o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler(); return o
SUN=(1,.0,-1.3)                                             # from the left: shadows fall straight to the right, as in vanilla. picture and shadow share it
def daylight(): world((.62,.70,.86),.55); sun(SUN,4.3,(1,.93,.80)); sun((-.9,-.7,-.5),.7,(1,.80,.58),20); sun((.35,1,-.55),1.25,(.86,.92,1),15)
def camera(w,h,dy=0.,res=1.,tilt=TILT):
    """w,h in tiles; dy lifts the machine's centre above the middle of the picture (tiles, positive = lower on the picture)"""
    sc=bpy.context.scene; c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); d=Vector((0,-math.sin(tilt),math.cos(tilt))); o.location=d*60; o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    c.type='ORTHO'; c.sensor_fit='HORIZONTAL'; c.ortho_scale=w; c.shift_y=dy/w; c.clip_end=300; sc.camera=o; sc.render.resolution_x=int(w*PX*res); sc.render.resolution_y=int(h*PX*res); return o
from contextlib import contextmanager
@contextmanager
def layout(depth,anchor=0):
    """Specify placement in world coordinates once, outside every animation pivot."""
    start=len(K.objs)
    yield
    for o in K.objs[start:]:
        if 'layout' not in o: o['layout']=[float(depth),float(anchor)]
def rigid(y=0): return layout(1,y)
def ground(): return layout(SY)
def lay(house=False,grid=False):
    # A moving assembly belongs to a single anchor. Applying a transform to
    # its parent inverse keeps it outside Grp.set(), including nested pivots.
    default=(SY if house or grid else 1,0)
    tops={}
    for o in K.objs:
        t=o
        while t.parent!=K.root: t=t.parent
        mode=tuple(o.get('layout',(SY,0) if o.get('el') else default))
        if tops.setdefault(t,mode)!=mode:
            raise ValueError(f'Multiple layout anchors for {t.name}: {mode} and {tops[t]}')
    for t,(depth,y) in tops.items():
        if depth==1 and y==0: continue
        M=Matrix.Diagonal((1,depth,1,1))
        M.translation.y=(SY-depth)*y
        t.matrix_parent_inverse=M@t.matrix_parent_inverse
    bpy.context.view_layer.update()
def render(p):
    from resources_guard import wait
    wait(p)
    tmp=p+'.partial.png'
    bpy.context.scene.render.filepath=tmp
    bpy.ops.render.render(write_still=True)
    os.replace(tmp,p)
def catcher():
    """ground that shows nothing but the shadow on it"""
    me=bpy.data.meshes.new('g'); me.from_pydata([(-40,-40,0),(40,-40,0),(40,40,0),(-40,40,0)],[],[(0,1,2,3)]); o=bpy.data.objects.new('g',me); bpy.context.scene.collection.objects.link(o); o.is_shadow_catcher=True
def shadow_only():
    """only the shadow on the ground is left in the picture"""
    for o in bpy.context.scene.objects:
        if o.type=='MESH': o.visible_camera=False
        if o.type=='LIGHT': o.hide_render=True
    world((1,1,1),.35); sun(SUN,5,(1,1,1),1.5)
    me=bpy.data.meshes.new('g'); me.from_pydata([(-40,-40,0),(40,-40,0),(40,40,0),(-40,40,0)],[],[(0,1,2,3)]); o=bpy.data.objects.new('g',me); bpy.context.scene.collection.objects.link(o); o.is_shadow_catcher=True; bpy.context.scene.cycles.samples=32
def tint_pass(on):
    """on: only the tinted parts are drawn, everything else cuts them out. off: the machine without them"""
    T=set(o.name for o in K.tint)
    for o in K.objs:
        if on: o.is_holdout=o.name not in T
        else: o.hide_render=o.name in T
def tint_colour(c):
    """preview: the tinted parts in the colour of the usual product"""
    for mt in {o.data.materials[0].name:o.data.materials[0] for o in K.tint}.values():   # once per material: objects share them
        for n in mt.node_tree.nodes:
            if n.type=='MIX' and n.data_type=='RGBA':
                for i in (6,7):
                    q=n.inputs[i]
                    if not q.is_linked: v=q.default_value; m=max(v[:3])/.8; q.default_value=(c[0]*m,c[1]*m,c[2]*m,1)
# ------------------------------------------------------------------ groups that move
class Grp:
    """a rigid group with a pivot. with g: parts made inside belong to it. g.set(move,(rx,ry,rz),scale)"""
    def __init__(s,x=0,y=0,z=0):
        s.p=Vector((x,y,z)); s.e=bpy.data.objects.new('g',None); bpy.context.scene.collection.objects.link(s.e); par=K.stack[-1].e if K.stack else K.root; s.e.parent=par; s.e.matrix_parent_inverse=K.rest[par].inverted(); s.e.matrix_basis=Matrix.Translation(s.p); K.rest[s.e]=Matrix.Translation(s.p)
    def __enter__(s): K.stack.append(s); return s
    def __exit__(s,*a): K.stack.pop()
    def set(s,m=(0,0,0),r=(0,0,0),sc=1.):
        from mathutils import Euler
        q=Matrix.Diagonal((*((sc,)*3 if isinstance(sc,(int,float)) else sc),1)); s.e.matrix_basis=Matrix.Translation(s.p+Vector(m))@Euler(r,'XYZ').to_matrix().to_4x4()@q; return s
    def hide(s,h):
        for o in list(K.objs):
            q=o
            while q:
                if q==s.e: o.hide_render=h; break
                q=q.parent
def add(o):
    bpy.context.scene.collection.objects.link(o) if o.name not in bpy.context.scene.collection.objects else None
    par=K.stack[-1].e if K.stack else K.root; o.parent=par; o.matrix_parent_inverse=K.rest[par].inverted(); K.objs.append(o); K.tinting and K.tint.append(o); return o
# ------------------------------------------------------------------ materials
class G:
    def __init__(s,name):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.t.nodes.clear(); s.out=s.n('ShaderNodeOutputMaterial'); a=s.n('ShaderNodeAttribute',attribute_name='rest'); s.v=a.outputs['Vector']; s.a=a.outputs['Alpha']; g=s.n('ShaderNodeNewGeometry'); s.isl=g.outputs['Random Per Island']; s.N=g.outputs['Normal']; s.geo=g
    def n(s,ty,inp=None,**k):
        x=s.t.nodes.new(ty)
        for a,b in k.items(): setattr(x,a,b)
        for a,b in (inp or {}).items(): s.set(x.inputs[a],b)
        return x
    def set(s,k,v):
        if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,k)
        elif isinstance(v,(tuple,list)) and len(v)==3 and k.type=='RGBA': k.default_value=(*v,1)
        else: k.default_value=v
    def math(s,op,a,b=0.,c=False): x=s.n('ShaderNodeMath',operation=op,use_clamp=c); s.set(x.inputs[0],a); s.set(x.inputs[1],b); return x.outputs[0]
    def mul(s,a,b): return s.math('MULTIPLY',a,b)
    def add(s,a,b): return s.math('ADD',a,b)
    def mix(s,f,a,b,mode='MIX'): x=s.n('ShaderNodeMix',data_type='RGBA',blend_type=mode); x.clamp_factor=True; s.set(x.inputs[0],f); s.set(x.inputs[6],a); s.set(x.inputs[7],b); return x.outputs[2]
    def ramp(s,f,st):
        x=s.n('ShaderNodeValToRGB'); s.set(x.inputs[0],f); r=x.color_ramp
        while len(r.elements)<len(st): r.elements.new(.5)
        for e,(p,c) in zip(r.elements,st): e.position=p; e.color=(*c,1) if not isinstance(c,(int,float)) else (c,c,c,1)
        return x.outputs[0]
    def map(s,sc,vec=None): m=s.n('ShaderNodeMapping',{0:vec or s.v}); m.inputs['Scale'].default_value=sc; return m.outputs[0]
    def noise(s,sc,det=4,ro=.6,vec=None): return s.n('ShaderNodeTexNoise',{'Vector':vec or s.v,'Scale':sc,'Detail':det,'Roughness':ro}).outputs[0]
    def voro(s,sc,feat='F1',vec=None): return s.n('ShaderNodeTexVoronoi',{'Vector':vec or s.v,'Scale':sc},feature=feat).outputs[0]
    def bump(s,h,st=.4,d=.02): return s.n('ShaderNodeBump',{'Height':h,'Strength':st,'Distance':d}).outputs[0]
    def ao(s,d=.15): x=s.n('ShaderNodeAmbientOcclusion',{'Distance':d}); x.samples=6; return s.ramp(x.outputs['AO'],[(.25,1.),(.9,0.)])
    def edge(s,r=.02,k=3.6):
        b=s.n('ShaderNodeBevel',{'Radius':r}); b.samples=4; d=s.n('ShaderNodeVectorMath',operation='DOT_PRODUCT'); s.set(d.inputs[0],b.outputs[0]); s.set(d.inputs[1],s.N); return s.ramp(s.add(s.mul(s.math('SUBTRACT',1.,d.outputs['Value']),k),s.mul(s.math('SUBTRACT',s.noise(15),.5),.7)),[(.22,0.),(.46,1.)])
    def up(s): x=s.n('ShaderNodeSeparateXYZ',{0:s.N}); return x.outputs[2]
    def z(s): x=s.n('ShaderNodeSeparateXYZ',{0:s.v}); return x.outputs[2]
    def drift(s,r=.35):
        """coordinates that move in a circle over one loop, so fire and bubbles repeat without a jump"""
        c=s.n('ShaderNodeCombineXYZ'); K.phase.append((c,r)); x=s.n('ShaderNodeVectorMath',{0:s.v,1:c.outputs[0]},operation='ADD'); return x.outputs[0]
    def bsdf(s,**k):
        x=s.n('ShaderNodeBsdfPrincipled')
        for a,b in k.items(): s.set(x.inputs[a.replace('_',' ')],b)
        s.t.links.new(x.outputs[0],s.out.inputs[0]); return x
def phase(t):
    for c,r in K.phase: c.inputs[0].default_value=math.cos(t*TAU)*r; c.inputs[1].default_value=math.sin(t*TAU)*r; c.inputs[2].default_value=math.sin(t*TAU)*r*.5
sc_=lambda c,f:tuple(min(1.,x*f) for x in c)
def wood(g,c,ro=.62,wear=.5,gloss=0.):
    v=g.map((1.1,11,11)); n=g.noise(1.6,5,.65,v); f=g.noise(5.,3,.6,g.map((1.5,30,30))); b=g.mix(g.ramp(n,[(.32,0.),(.68,1.)]),sc_(c,.52),sc_(c,1.25)); b=g.mix(g.mul(g.ramp(f,[(.52,0.),(.66,1.)]),.45),b,sc_(c,.38)); b=g.mix(.55,b,g.mix(g.isl,sc_(c,.66),sc_(c,1.36)),'MIX'); st=g.ramp(g.noise(1.3,5,.66,g.map((.8,2.2,2.2))),[(.46,0.),(.62,1.)]); b=g.mix(g.mul(st,.52),b,sc_(c,.30)); b=g.mix(g.mul(g.edge(.025),wear),b,tuple(min(1,x*1.35+.09) for x in c)); b=g.mix(g.mul(g.ao(),.78),b,sc_(c,.12))
    g.bsdf(Base_Color=b,Roughness=g.add(ro-.12,g.mul(n,.24)),Coat_Weight=gloss,Coat_Roughness=.18,Normal=g.bump(g.add(n,g.mul(f,.6)),.38,.012))
def metal(g,c,ro=.3,ham=0.,pat=(.05,.03,.02),amt=.4,wear=.8,met=1.,age=0.,verd=0.):
    """age: large tarnished fields, dark runs down the surface and dull spots, so a big sheet never looks like one clean skin. verd: green in the corners"""
    n=g.noise(5.,6,.7); n2=g.noise(22,4,.65); hi=tuple(min(1,x*.8+.28) for x in c); b=g.mix(g.ramp(n,[(.35,0.),(.7,.6)]),c,sc_(c,.55)); b=g.mix(g.mul(g.ramp(n,[(.52,0.),(.66,1.)]),amt),b,pat); ru=ro
    if age:
        big=g.noise(1.5,5,.62); f=g.ramp(big,[(.40,0.),(.60,1.)]); run=g.noise(3.4,4,.6,g.map((3.2,3.2,.30))); r2=g.ramp(run,[(.52,0.),(.63,1.)]); spot=g.ramp(g.noise(12,5,.72),[(.60,0.),(.68,1.)])
        b=g.mix(g.mul(f,.80*age),b,sc_(pat,1.6)); b=g.mix(g.mul(r2,.85*age),b,sc_(pat,.62)); b=g.mix(g.mul(spot,.45*age),b,sc_(pat,.6)); ru=g.add(ro,g.mul(g.add(g.mul(f,.7),g.mul(r2,.5)),.24*age))
    b=g.mix(g.mul(g.edge(),wear),b,hi)
    if verd: b=g.mix(g.mul(g.mul(g.ao(.16),g.ramp(g.noise(9,5,.7),[(.42,0.),(.60,1.)])),verd),b,(.13,.30,.23))
    b=g.mix(g.mul(g.ao(),.82),b,sc_(pat,.4)); h=g.mul(n2,.5)
    if ham: h=g.add(h,g.mul(g.voro(ham,'SMOOTH_F1'),2.2))
    g.bsdf(Base_Color=b,Metallic=met,Roughness=g.math('ADD',g.math('SUBTRACT',ru,.10),g.mul(n2,.26),True),Normal=g.bump(h,.36,.016))
def enamel(g,c,ro=.22,chip=.75,age=0.):
    """age: a yellowed glaze with fields of tone, rust runs under the chips and grease in the corners, for large panels"""
    n=g.noise(6,5,.65); e=g.mul(g.ramp(g.add(g.mul(g.edge(.018,3.),.8),g.mul(n,.35)),[(.50,0.),(.58,1.)]),chip); b=g.mix(g.ramp(n,[(.3,0.),(.7,.5)]),c,sc_(c,.80)); ru=ro
    if age:
        big=g.noise(1.25,5,.62); b=g.mix(g.mul(g.ramp(big,[(.36,0.),(.64,1.)]),.55*age),b,tuple(x*q for x,q in zip(c,(.62,.52,.40)))); b=g.mix(g.mul(g.ramp(big,[(.30,1.),(.46,0.)]),.30*age),b,tuple(min(1,x*1.22+.03) for x in c))
        run=g.ramp(g.noise(4.2,4,.6,g.map((3.4,.45,3.4))),[(.56,0.),(.66,1.)]); b=g.mix(g.mul(run,.42*age),b,(.20,.105,.045)); sp=g.ramp(g.noise(13,5,.74),[(.655,0.),(.685,1.)]); ring_=g.ramp(g.noise(13,5,.74),[(.60,0.),(.66,1.)]); b=g.mix(g.mul(ring_,.45*age),b,(.24,.10,.035)); b=g.mix(g.mul(sp,.95*age),b,(.055,.035,.026)); e=g.math('MAXIMUM',e,g.mul(sp,.9*age)); ru=g.add(ro,g.mul(g.ramp(big,[(.36,0.),(.64,1.)]),.16*age))
    b=g.mix(e,b,(.075,.055,.045)); b=g.mix(g.mul(g.ao(.20 if age else .15),.80 if age else .72),b,sc_(c,.12)); g.bsdf(Base_Color=b,Roughness=g.add(ru,g.mul(e,.4)),Coat_Weight=.6,Coat_Roughness=.07 if not age else .13,Normal=g.bump(g.math('SUBTRACT',g.mul(n,.15),e),.3,.008))
def marble(g,c):
    """a worktop that is used: grey and warm veins, dull rubbed fields, knife marks and stains"""
    n=g.noise(2.2,7,.65); w=g.n('ShaderNodeVectorMath',{0:g.v,1:g.n('ShaderNodeCombineXYZ',{0:g.mul(n,1.1),1:g.mul(g.noise(1.7,5,.6),1.3),2:n}).outputs[0]},operation='ADD').outputs[0]; v1=g.ramp(g.voro(.95,'DISTANCE_TO_EDGE',w),[(.0,1.),(.075,0.)]); v2=g.ramp(g.voro(2.3,'DISTANCE_TO_EDGE',w),[(.0,1.),(.045,0.)]); b=g.mix(g.ramp(n,[(.32,0.),(.68,1.)]),sc_(c,.70),sc_(c,1.06)); b=g.mix(g.mul(v1,.72),b,(.27,.265,.27)); b=g.mix(g.mul(v2,.40),b,(.42,.34,.25)); st=g.ramp(g.noise(1.6,6,.7),[(.54,0.),(.66,1.)]); b=g.mix(g.mul(st,.34),b,(.42,.30,.17)); cut=g.ramp(g.noise(7,2,.5,g.map((.5,14,14))),[(.70,0.),(.74,1.)]); b=g.mix(g.mul(cut,.30),b,(.36,.33,.30)); b=g.mix(g.mul(g.edge(.03),.5),b,sc_(c,1.2)); b=g.mix(g.mul(g.ao(.18),.82),b,(.12,.095,.07)); g.bsdf(Base_Color=b,Roughness=g.add(.20,g.mul(n,.28)),Coat_Weight=.3,Coat_Roughness=.12,Normal=g.bump(g.math('SUBTRACT',g.mul(n,.4),g.mul(cut,.4)),.25,.012))
def stone(g,c,ro=.75,sp=.35,moss=0.,sc=1.):
    n=g.noise(4*sc,7,.7); vo=g.noise(48*sc,2,.5); b=g.mix(g.ramp(n,[(.3,0.),(.7,1.)]),sc_(c,.60),sc_(c,1.28)); b=g.mix(g.mul(g.ramp(vo,[(.58,0.),(.64,1.)]),sp),b,sc_(c,.25)); b=g.mix(g.mul(g.ramp(vo,[(.36,1.),(.42,0.)]),sp),b,sc_(c,1.9)); b=g.mix(.4,b,g.mix(g.isl,sc_(c,.75),sc_(c,1.3))); b=g.mix(g.mul(g.edge(.03),.45),b,sc_(c,1.65))
    if moss: b=g.mix(g.mul(g.mul(g.ramp(g.up(),[(.35,0.),(.8,1.)]),g.ramp(g.noise(6,5,.7),[(.48,0.),(.6,1.)])),moss),b,(.10,.17,.035))
    b=g.mix(g.mul(g.ao(),.85),b,sc_(c,.12)); g.bsdf(Base_Color=b,Roughness=ro,Normal=g.bump(g.add(n,g.mul(vo,.25)),.6,.03))
def paving(g,c):
    """old flagstones: every slab its own shade, worn pale on the arrises, with cracks, stains, lichen and dirt in the joints"""
    n=g.noise(3.2,8,.72); f=g.noise(26,4,.7); big=g.noise(1.1,4,.6); vo=g.noise(60,2,.5); tone=g.mix(g.isl,sc_(c,.48),sc_(c,1.42)); tone=g.mix(g.mul(g.ramp(g.math('FRACT',g.mul(g.isl,7.3)),[(.55,0.),(.60,1.)]),.35),tone,(.23,.17,.11)); b=g.mix(g.ramp(n,[(.30,0.),(.70,1.)]),sc_(c,.45),sc_(c,1.45)); b=g.mix(.55,b,tone); b=g.mix(g.mul(g.ramp(vo,[(.58,0.),(.64,1.)]),.45),b,sc_(c,.22)); b=g.mix(g.mul(g.ramp(vo,[(.36,1.),(.42,0.)]),.35),b,sc_(c,2.0))
    b=g.mix(g.mul(g.ramp(big,[(.50,0.),(.64,1.)]),.50),b,(.060,.046,.034)); w=g.n('ShaderNodeVectorMath',{0:g.v,1:g.n('ShaderNodeCombineXYZ',{0:g.mul(n,.5),1:g.mul(f,.12)}).outputs[0]},operation='ADD').outputs[0]; cr=g.mul(g.ramp(g.voro(1.15,'DISTANCE_TO_EDGE',w),[(.006,1.),(.020,0.)]),g.ramp(g.noise(.9,2),[(.46,0.),(.54,1.)])); b=g.mix(g.mul(cr,.9),b,sc_(c,.10))
    b=g.mix(g.mul(g.edge(.035,3.2),.55),b,sc_(c,1.9)); li=g.mul(g.ramp(g.noise(7.5,6,.75),[(.61,0.),(.67,1.)]),g.ramp(g.up(),[(.6,0.),(.9,1.)])); b=g.mix(g.mul(li,.55),b,(.36,.36,.20)); b=g.mix(g.mul(g.ao(.13),.92),b,(.030,.026,.014)); g.bsdf(Base_Color=b,Roughness=g.add(.58,g.mul(n,.36)),Normal=g.bump(g.math('SUBTRACT',g.add(g.mul(n,1.4),g.mul(vo,.22)),g.mul(cr,1.6)),.75,.034))
def brick(g,c,ro=.82):
    n=g.noise(9,5,.7); b=g.mix(g.isl,sc_(c,.50),sc_(c,1.45)); b=g.mix(g.ramp(n,[(.35,0.),(.7,.6)]),b,sc_(c,.55)); b=g.mix(g.mul(g.edge(.02),.45),b,tuple(min(1,x*1.2+.12) for x in c)); b=g.mix(g.mul(g.ao(.1),.75),b,(.05,.03,.022)); g.bsdf(Base_Color=b,Roughness=ro,Normal=g.bump(n,.7,.02))
def cloth(g,c,ro=.9,weave=70):
    n=g.noise(3,4,.6); w=g.math('MAXIMUM',g.math('SINE',g.mul(g.n('ShaderNodeSeparateXYZ',{0:g.v}).outputs[0],weave*3)),g.math('SINE',g.mul(g.n('ShaderNodeSeparateXYZ',{0:g.v}).outputs[1],weave*3))); b=g.mix(g.ramp(n,[(.3,0.),(.7,1.)]),sc_(c,.74),sc_(c,1.08)); b=g.mix(g.mul(g.ao(.12),.7),b,sc_(c,.25)); g.bsdf(Base_Color=b,Roughness=ro,Sheen_Weight=.25,Normal=g.bump(g.add(g.mul(w,.12),n),.35,.012))
def soft(g,c,ro=.5,sss=.25,deep=None,sc=7,bump=.25,coat=0.,var=.35,crev=.55):
    """food with light in it: dough, cheese, butter, cream, fruit flesh"""
    n=g.noise(sc,5,.6); b=g.mix(g.ramp(n,[(.3,0.),(.7,1.)]),sc_(c,1-var),sc_(c,1.08)); b=g.mix(g.mul(g.ao(.14),crev),b,deep or sc_(c,.35)); g.bsdf(Base_Color=b,Roughness=ro,Subsurface_Weight=sss,Subsurface_Radius=(1.,.55,.3),Subsurface_Scale=.05,Coat_Weight=coat,Coat_Roughness=.08,Normal=g.bump(n,bump,.02))
def crust(g,lo,hi,dark,dust=0.,gloss=.25):
    """baked: pale where it was covered, golden on the shoulder, dark on ridges and top. rest alpha (0..1) is how much heat a spot got"""
    n=g.noise(4,6,.65); f=g.noise(30,4,.7); h=g.add(g.a,g.mul(g.math('SUBTRACT',n,.5),.75)); b=g.ramp(h,[(.05,lo),(.42,hi),(.78,sc_(hi,.55)),(1.,dark)]); b=g.mix(g.mul(g.ramp(f,[(.55,0.),(.72,1.)]),.35),b,dark); b=g.mix(g.mul(g.ao(.1),.6),b,sc_(dark,.6))
    if dust: b=g.mix(g.mul(g.mul(g.ramp(g.up(),[(.45,0.),(.95,1.)]),g.ramp(g.noise(9,6,.75),[(.44,0.),(.60,1.)])),dust),b,(.93,.86,.74))
    g.bsdf(Base_Color=b,Roughness=.46,Subsurface_Weight=.12,Subsurface_Radius=(1,.5,.25),Subsurface_Scale=.04,Coat_Weight=gloss,Coat_Roughness=.25,Normal=g.bump(g.add(n,g.mul(f,.5)),.55,.022))
def crumbm(g,c): v=g.voro(26); n=g.noise(14,5,.7); b=g.mix(g.ramp(v,[(.08,1.),(.36,0.)]),c,sc_(c,.55)); g.bsdf(Base_Color=g.mix(g.ramp(n,[(.4,0.),(.7,.4)]),b,sc_(c,1.15)),Roughness=.85,Subsurface_Weight=.3,Subsurface_Scale=.04,Normal=g.bump(g.math('SUBTRACT',v,g.mul(n,.3)),.9,.03))
def gloss(g,c,ro=.12,c2=None,coat=1.,sss=0.,sc=4,met=0.):
    n=g.noise(sc,4,.55); b=g.mix(g.ramp(n,[(.35,0.),(.68,1.)]),c,c2 or sc_(c,1.5)); b=g.mix(g.mul(g.ao(.12),.5),b,sc_(c,.3)); g.bsdf(Base_Color=b,Roughness=ro,Coat_Weight=coat,Coat_Roughness=.04,Subsurface_Weight=sss,Subsurface_Scale=.04,Metallic=met,Normal=g.bump(n,.12,.02))
def fruit(g,c,c2,ro=.28,sp=.3):
    """two colours meeting along streaks from the stem, with pale dots"""
    v=g.noise(2.2,4,.6,g.map((3.2,3.2,.5))); b=g.mix(g.ramp(g.add(v,g.mul(g.z(),.55)),[(.40,0.),(.72,1.)]),c,c2); d=g.voro(20); b=g.mix(g.mul(g.ramp(d,[(.05,1.),(.10,0.)]),sp),b,(.95,.80,.45)); b=g.mix(g.mul(g.ao(.1),.6),b,sc_(c,.25)); g.bsdf(Base_Color=b,Roughness=ro,Coat_Weight=.6,Coat_Roughness=.12,Subsurface_Weight=.12,Subsurface_Scale=.05)
def leaf(g,c,c2=None):
    n=g.noise(3,3); b=g.mix(g.isl,sc_(c,.55),c2 or sc_(c,1.7)); b=g.mix(g.mul(g.ao(.35),.70),b,sc_(c,.18)); g.bsdf(Base_Color=b,Roughness=.48,Subsurface_Weight=.15,Subsurface_Radius=(.4,1,.2),Subsurface_Scale=.04,Normal=g.bump(n,.3,.02))
def soil(g,c): n=g.noise(9,8,.75); v=g.voro(16); b=g.mix(g.ramp(n,[(.3,0.),(.72,1.)]),sc_(c,.35),sc_(c,1.35)); b=g.mix(g.mul(g.ao(.1),.7),b,sc_(c,.15)); g.bsdf(Base_Color=b,Roughness=.95,Normal=g.bump(g.add(n,g.mul(v,.6)),1.,.05))
def crystal(g,c,c2): n=g.noise(4,4,.6); g.bsdf(Base_Color=g.mix(g.ramp(n,[(.35,0.),(.65,1.)]),c,c2),Roughness=.18,Subsurface_Weight=.55,Subsurface_Radius=(1,.7,.6),Subsurface_Scale=.12,Coat_Weight=.6,Coat_Roughness=.08,Normal=g.bump(g.noise(16,4,.7),.35,.02))
def grain(g,c): n=g.noise(30,4,.7); v=g.voro(55); b=g.mix(g.ramp(v,[(.1,1.),(.5,0.)]),sc_(c,.8),sc_(c,1.15)); b=g.mix(g.mul(g.ao(.1),.5),b,sc_(c,.35)); g.bsdf(Base_Color=b,Roughness=.9,Subsurface_Weight=.2,Subsurface_Scale=.02,Normal=g.bump(g.add(n,v),.55,.015))
def glass(g,c=(.80,.92,.90),al=.05):
    f=g.n('ShaderNodeFresnel',{'IOR':1.45}).outputs[0]; e=g.math('ADD',al,g.mul(f,.55),True); t=g.n('ShaderNodeBsdfTransparent'); p=g.n('ShaderNodeBsdfPrincipled'); g.set(p.inputs['Base Color'],c); g.set(p.inputs['Roughness'],.05); g.set(p.inputs['Coat Weight'],1.); x=g.n('ShaderNodeMixShader'); g.set(x.inputs[0],e); g.t.links.new(t.outputs[0],x.inputs[1]); g.t.links.new(p.outputs[0],x.inputs[2]); g.t.links.new(x.outputs[0],g.out.inputs[0])
def fire(g,st=5.,c=((1,.10,.005),(1,.42,.06),(1,.80,.38)),sc=5): v=g.drift(.45); n=g.noise(sc,4,.6,v); e=g.ramp(n,[(.30,(.10,.008,.001)),(.46,c[0]),(.60,c[1]),(.76,c[2])]); s=g.ramp(n,[(.28,.05),(.70,1.)]); g.bsdf(Base_Color=(.02,.01,.008),Roughness=.9,Emission_Color=e,Emission_Strength=g.mul(s,st))
def lamp(g,c,st): g.bsdf(Base_Color=c,Emission_Color=c,Emission_Strength=st)
def liquid(g,c,c2,ro=.06,bub=0.,move=.12):
    """a surface that moves: slow swirls, and bubbles when it boils"""
    v=g.drift(move); n=g.noise(3.2,4,.55,v); w=g.n('ShaderNodeVectorMath',{0:v,1:g.n('ShaderNodeCombineXYZ',{0:g.mul(n,.5),1:g.mul(n,.4)}).outputs[0]},operation='ADD').outputs[0]; s=g.noise(2.4,5,.6,w); b=g.mix(g.ramp(s,[(.38,0.),(.62,1.)]),c,c2); h=s
    if bub: q=g.voro(9,'F1',v); q2=g.voro(17,'F1',v); f=g.math('MAXIMUM',g.ramp(q,[(.10,1.),(.30,0.)]),g.mul(g.ramp(q2,[(.12,1.),(.30,0.)]),.6)); b=g.mix(g.mul(f,.55*bub),b,tuple(min(1,x*1.3+.22) for x in c2)); h=g.add(s,g.mul(f,2.*bub))
    b=g.mix(g.mul(g.ao(.12),.5),b,sc_(c,.4)); g.bsdf(Base_Color=b,Roughness=ro,Coat_Weight=1.,Coat_Roughness=.03,Subsurface_Weight=.15,Subsurface_Scale=.05,Normal=g.bump(h,.35,.03))
SPEC={
 'paving':lambda g:paving(g,(.235,.220,.195)),'joint':lambda g:soil(g,(.105,.085,.045)),
 'oak':lambda g:wood(g,(.42,.225,.095)),'pale':lambda g:wood(g,(.60,.39,.19)),'dark':lambda g:wood(g,(.135,.066,.032),.55),'red':lambda g:wood(g,(.47,.060,.036),.55,.75),'blue':lambda g:wood(g,(.10,.23,.33),.55,.75),'green':lambda g:wood(g,(.085,.20,.105),.55,.75),'cream':lambda g:wood(g,(.74,.63,.44),.5,.4),'bark':lambda g:wood(g,(.17,.105,.065),.9,.2),
 'copper':lambda g:metal(g,(.97,.43,.21),.27,16,(.20,.07,.03),.30,age=.85,verd=.55),'copperp':lambda g:metal(g,(1.,.47,.24),.24,0,(.22,.08,.035),.32,age=.55,verd=.45),'brass':lambda g:metal(g,(.95,.60,.18),.26,0,(.15,.085,.025),.40,age=.55),'iron':lambda g:metal(g,(.125,.118,.118),.46,0,(.15,.062,.027),.40,.85,.75,age=.40),'steel':lambda g:metal(g,(.58,.57,.55),.24,0,(.16,.12,.09),.3),'gold':lambda g:metal(g,(1.,.60,.10),.26,0,(.42,.17,.02),.2,.6,.85),'soot':lambda g:metal(g,(.045,.040,.038),.58,0,(.095,.045,.024),.4,.7,.4,age=.45),
 'ecream':lambda g:enamel(g,(.76,.64,.43),.24,.8,.6),'ered':lambda g:enamel(g,(.54,.043,.028),.22,.8,.35),'emint':lambda g:enamel(g,(.225,.455,.345),.24,.85,.85),'eblue':lambda g:enamel(g,(.075,.20,.32)),'ewhite':lambda g:enamel(g,(.84,.81,.74),.2,.35),'china':lambda g:enamel(g,(.90,.88,.84),.10,0.),
 'stone':lambda g:stone(g,(.33,.315,.28)),'granite':lambda g:stone(g,(.40,.365,.33),.6,.6),'moss':lambda g:stone(g,(.30,.29,.25),.8,.3,.9),'marble':lambda g:marble(g,(.70,.665,.61)),'clay':lambda g:stone(g,(.55,.25,.125),.85,.12),'brick':lambda g:brick(g,(.47,.155,.080)),'fbrick':lambda g:brick(g,(.52,.36,.21)),'mortar':lambda g:stone(g,(.40,.34,.27),.95,.1),'roof':lambda g:brick(g,(.36,.12,.075),.7),'slate':lambda g:brick(g,(.10,.115,.13),.55),
 'canvas':lambda g:cloth(g,(.74,.62,.42)),'belt':lambda g:cloth(g,(.34,.25,.15),.9,60),'slat':lambda g:stone(g,(.32,.31,.29),.3,.10,0,.8),'wiron':lambda g:enamel(g,(.66,.68,.64),.33,.85,.7),'linen':lambda g:cloth(g,(.86,.80,.68)),'cred':lambda g:cloth(g,(.55,.045,.035)),'jute':lambda g:cloth(g,(.44,.29,.14),.95,40),'paper':lambda g:cloth(g,(.80,.68,.49),.85,25),'ribbon':lambda g:gloss(g,(.55,.02,.03),.35,(.75,.05,.05),.3),'leather':lambda g:soft(g,(.20,.085,.035),.5,0,None,14,.4),'rope':lambda g:cloth(g,(.55,.38,.18),.95,30),
 'dough':lambda g:soft(g,(.87,.72,.48),.55,.45,(.55,.34,.16),5,.2),'flour':lambda g:grain(g,(.92,.86,.75)),'bran':lambda g:grain(g,(.50,.27,.105)),'wheat':lambda g:leaf(g,(.80,.42,.075),(1.,.68,.18)),'straw':lambda g:leaf(g,(.70,.50,.18),(.90,.72,.34)),'crust':lambda g:crust(g,(.86,.58,.27),(.60,.235,.050),(.095,.028,.010),.50,.35),'bakedp':lambda g:crust(g,(.90,.64,.31),(.70,.325,.080),(.19,.060,.016),0.,.4),'crumb':lambda g:crumbm(g,(.92,.77,.49)),'spongec':lambda g:crumbm(g,(.97,.66,.21)),
 'butter':lambda g:soft(g,(.97,.77,.25),.32,.5,(.75,.42,.05),5,.12,.35,.12),'cheese':lambda g:soft(g,(.97,.66,.14),.42,.45,(.65,.32,.05),6,.15,.2,.16),'rind':lambda g:soft(g,(.72,.48,.17),.6,.15,(.40,.24,.07),9,.4,.2),'creamf':lambda g:soft(g,(.97,.91,.77),.35,.5,(.80,.62,.38),4,.1,.3,.08,.4),'milk':lambda g:liquid(g,(.90,.86,.78),(.97,.95,.90),.12),
 'apple':lambda g:fruit(g,(.50,.022,.016),(.66,.075,.030),.20,.22),'cherry':lambda g:gloss(g,(.30,.004,.014),.10,(.62,.015,.03),1.,.15),'beet':lambda g:soft(g,(.80,.60,.42),.6,.2,(.36,.17,.09),10,.5),'cocoa':lambda g:fruit(g,(.72,.20,.025),(.93,.52,.06),.45,.1),'cocoapulp':lambda g:soft(g,(.93,.86,.74),.3,.4,(.6,.35,.2),12,.3,.5),'bean':lambda g:gloss(g,(.075,.026,.012),.28,(.17,.060,.026),.5,0,7),'nutshell':lambda g:gloss(g,(.34,.135,.040),.32,(.60,.29,.10),.35,0,3),'nut':lambda g:soft(g,(.88,.60,.28),.45,.2,(.45,.2,.06),8,.35,.25,.45),
 'choc':lambda g:gloss(g,(.105,.034,.013),.13,(.19,.066,.026),1.,.05),'chocm':lambda g:liquid(g,(.055,.018,.008),(.135,.050,.021),.10,0,.10),'milkchoc':lambda g:gloss(g,(.30,.120,.045),.18,(.42,.18,.075),.8,.05),'caramel':lambda g:gloss(g,(.62,.215,.022),.10,(.90,.44,.075),1.,.45),'syrup':lambda g:liquid(g,(.55,.17,.012),(.93,.46,.055),.05,1.,.10),'sugar':lambda g:crystal(g,(.93,.90,.85),(1.,.98,.95)),'salt':lambda g:crystal(g,(.90,.57,.50),(.97,.88,.83)),'jam':lambda g:gloss(g,(.42,.006,.022),.06,(.72,.03,.045),1.,.35),'batter':lambda g:liquid(g,(.90,.66,.27),(.97,.80,.44),.2,0,.08),'egg':lambda g:soft(g,(.73,.43,.24),.42,.25,(.4,.2,.1),12,.12,.15,.16),'eggw':lambda g:soft(g,(.93,.86,.75),.42,.25,(.6,.45,.32),12,.10,.15,.08),
 'vanilla':lambda g:gloss(g,(.030,.013,.008),.35,(.085,.036,.018),.5,0,18),'petal':lambda g:soft(g,(.98,.93,.74),.45,.4,(.8,.6,.2),5,.2),'leaf':lambda g:leaf(g,(.10,.22,.030),(.28,.42,.075)),'leafd':lambda g:leaf(g,(.045,.13,.030),(.13,.25,.050)),'leafy':lambda g:leaf(g,(.30,.33,.05),(.62,.52,.10)),'grass':lambda g:leaf(g,(.14,.24,.040),(.34,.42,.10)),'soil':lambda g:soil(g,(.125,.066,.033)),'compost':lambda g:soil(g,(.090,.045,.022)),'water':lambda g:liquid(g,(.05,.20,.25),(.18,.42,.46),.03,0,.2),
 'glass':lambda g:glass(g),'pane':lambda g:glass(g,(.55,.80,.72),.42),'steam':lambda g:glass(g,(.85,.93,.90),.40),'fire':lambda g:fire(g),'ember':lambda g:fire(g,2.6,sc=9),'gas':lambda g:fire(g,4.,((.02,.10,1),(.08,.35,1),(.5,.8,1)),7),'lampg':lambda g:lamp(g,(1,.70,.30),7.),'glow':lambda g:lamp(g,(1,.48,.14),2.6),'hole':lambda g:g.bsdf(Base_Color=(.012,.008,.006),Roughness=.9),'dial':lambda g:gloss(g,(.88,.84,.74),.3,(.92,.89,.80),.5),'ink':lambda g:g.bsdf(Base_Color=(.02,.015,.012),Roughness=.5),
 'cowb':lambda g:soft(g,(.34,.13,.050),.75,.05,(.1,.04,.02),6,.3),'coww':lambda g:soft(g,(.88,.80,.68),.75,.1,(.4,.3,.2),6,.3),'nose':lambda g:soft(g,(.72,.36,.29),.5,.3,None,9,.2),'henr':lambda g:leaf(g,(.40,.13,.035),(.72,.30,.09)),'henw':lambda g:leaf(g,(.78,.70,.57),(.97,.92,.82)),'comb':lambda g:soft(g,(.72,.035,.030),.45,.3,None,9,.3),'beak':lambda g:soft(g,(.90,.48,.07),.4,.1,None,9,.1)}
def mat(n):
    if n not in K.mats: g=G(n); SPEC[n](g); K.mats[n]=g.m
    return K.mats[n]
# ------------------------------------------------------------------ parts. positions are (x,y,z); z of boxes, cylinders and lathes is their underside
def frame(p,z=(0,0,1),x=None):
    z=Vector(z).normalized(); x=Vector(x) if x is not None else (Vector((1,0,0)) if abs(z.x)<.9 else Vector((0,1,0))); y=z.cross(x).normalized(); x=y.cross(z); m=Matrix((x,y,z)).transposed().to_4x4(); m.translation=Vector(p); return m
B_FN=set()                                                # model functions themselves, filled by machines.py
def rnd(): K.seed+=1; return random.Random(K.seed*7919)
def mesh(V,F,m,bev=0.,ang=35,M=None,seg=2,rest=None,al=0.,sub=0):
    V=np.asarray(V,float).reshape(-1,3); me=bpy.data.meshes.new('p'); q=V if rest is None else np.asarray(rest,float); o3=np.array([rnd().uniform(0,40),rnd().uniform(0,40),0.]); W=V if M is None else np.c_[V,np.ones(len(V))]@np.array(M).T[:,:3]
    me.from_pydata(W.tolist(),[],F); a=me.attributes.new('rest','FLOAT_COLOR','POINT'); d=np.ones((len(V),4),'f'); d[:,:3]=q+(o3 if rest is None or rest is not None else 0); d[:,3]=al; a.data.foreach_set('color',d.ravel())
    import bmesh
    b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); me.set_sharp_from_angle(angle=math.radians(ang)); me.materials.append(mat(m)); o=bpy.data.objects.new('p',me); add(o); f=sys._getframe(1).f_code.co_name; o['by']='<module>' if f in B_FN else f
    if bev: x=o.modifiers.new('b','BEVEL'); x.width=bev; x.segments=seg; x.limit_method='ANGLE'; x.angle_limit=math.radians(30); x.harden_normals=True
    if sub: x=o.modifiers.new('s','SUBSURF'); x.levels=x.render_levels=sub
    return o
BF=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def boxes(L,m,bev=.012):
    """many boxes in one mesh, every one its own shade. each: (x,y,z,w,d,h[,rz[,rx[,ry]]])"""
    from mathutils import Euler
    V=[];F=[];Q=[]; r=rnd()
    for b in L:
        x,y,z,w,d,h=b[:6]; R=Euler((b[7] if len(b)>7 else 0,b[8] if len(b)>8 else 0,b[6] if len(b)>6 else 0)).to_matrix(); n=len(V); ax=np.argsort([-w,-d,-h],kind='stable'); of=[r.uniform(0,30) for _ in range(3)]
        for sx,sy,sz in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)):
            c=np.array([sx*w/2,sy*d/2,sz*h/2]); V.append(tuple(R@Vector(c)+Vector((x,y,z+h/2)))); Q.append(c[ax]+of)
        F+=[tuple(n+i for i in f) for f in BF]
    return mesh(V,F,m,bev,rest=Q)
def box(x,y,z,w,d,h,m,bev=.02,rz=0,rx=0,ry=0): return boxes([(x,y,z,w,d,h,rz,rx,ry)],m,bev)
def planks(x,y,z,w,d,th,n,m,along='x',gap=.012,bev=.008,jit=.006):
    r=rnd(); L=[]
    for i in range(n):
        if along=='x': s=d/n; L.append((x+r.uniform(-1,1)*jit*2,y-d/2+s*(i+.5),z+r.uniform(-1,1)*jit,w,s-gap,th))
        else: s=w/n; L.append((x-w/2+s*(i+.5),y+r.uniform(-1,1)*jit*2,z+r.uniform(-1,1)*jit,s-gap,d,th))
    return boxes(L,m,bev)
def fence(x0,y0,x1,y1,z,h,n,th,m,bev=.008,jit=.01):
    """upright boards along a line"""
    a=math.atan2(y1-y0,x1-x0); L=math.hypot(x1-x0,y1-y0); r=rnd(); return boxes([(x0+(x1-x0)*(i+.5)/n,y0+(y1-y0)*(i+.5)/n,z,L/n-.012,th,h+r.uniform(-1,1)*jit,a) for i in range(n)],m,bev)
def lathe(prof,m,p=(0,0,0),n=40,axis=(0,0,1),bev=0.,ang=35,al=None,wob=0.,arc=None):
    """profile of (r,z) turned round an axis; open ends are closed where r is 0"""
    A=np.linspace(0,TAU,n,endpoint=False) if arc is None else np.linspace(arc[0],arc[1],n); k=len(prof); V=[];a=[]; s=rnd().uniform(0,50)
    for t in A:
        for j,(r,z) in enumerate(prof): w=1+wob*noise.noise(Vector((math.cos(t)*1.6+s,math.sin(t)*1.6,z*2))); V.append((math.cos(t)*r*w,math.sin(t)*r*w,z)); a.append(al[j] if al else 0.)
    N=n if arc is None else n-1; F=[]
    for i in range(N):
        for j in range(k-1):
            q=[i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+j+1,i*k+j+1]
            if prof[j][0]<1e-6: q=[q[0],q[2],q[3]]
            elif prof[j+1][0]<1e-6: q=[q[0],q[1],q[2]]
            F.append(tuple(q))
    if arc is not None: F+=[tuple(range(k)),tuple((n-1)*k+j for j in range(k))]
    o=mesh(V,F,m,bev,ang,frame(p,axis),al=np.array(a)); 
    if any(r<1e-6 for r,_ in prof):
        import bmesh
        b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5); b.to_mesh(o.data); b.free()
    return o
def cyl(x,y,z,r,h,m,n=32,r2=None,axis=(0,0,1),bev=.012): r2=r if r2 is None else r2; return lathe([(0,0),(r,0),(r2,h),(0,h)],m,(x,y,z),n,axis,bev)
def vessel(x,y,z,prof,th,m,n=56,**k):
    """open bowl or pan: outer profile from the bottom centre up, wall th"""
    q=[(0,prof[0][1])]+list(prof)+[(max(r-th,.001),zz) for r,zz in prof[::-1] if zz>prof[0][1]+th]+[(max(prof[0][0]-th,.001),prof[0][1]+th),(0,prof[0][1]+th)]; return lathe(q,m,(x,y,z),n,**k)
def disc(x,y,z,r,m,n=48,rings=8,amp=0.,fr=4.):
    V=[(0,0,0)]; s=rnd().uniform(0,30)
    for j in range(1,rings+1):
        for i in range(n): a=i*TAU/n; q=r*j/rings; X,Y=math.cos(a)*q,math.sin(a)*q; V.append((X,Y,amp*noise.noise(Vector((X*fr+s,Y*fr,0)))*(1-(j/rings)**4)))
    F=[(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+(j-1)*n+i,1+j*n+i,1+j*n+(i+1)%n,1+(j-1)*n+(i+1)%n) for j in range(1,rings) for i in range(n)]
    return mesh(V,F,m,0,180,Matrix.Translation((x,y,z)))
def spline(P,k=8):
    P=np.asarray(P,float); Q=np.r_[[2*P[0]-P[1]],P,[2*P[-1]-P[-2]]]; o=[]
    for i in range(1,len(Q)-2):
        for t in np.linspace(0,1,k+1)[:-1]: a,b,c,d=Q[i-1:i+3]; o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return np.array(o+[Q[-2]])
def nrm(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def tube(P,r,m,n=12,smooth=True,closed=False,al=0.):
    P=np.asarray(P,float); r=np.atleast_1d(np.asarray(r,float)); P=spline(P) if smooth and len(P)>2 else P; k=len(P); R=np.interp(np.linspace(0,1,k),np.linspace(0,1,len(r)),r) if len(r)>1 else np.full(k,r[0]); T=nrm(np.gradient(P,axis=0)); u=np.array([0,0,1.]) if abs(T[:,2]).mean()<.75 else np.array([0,1.,0]); A=nrm(np.cross(T,u)); B=np.cross(A,T); a=np.linspace(0,TAU,n,endpoint=False)
    V=(P[:,None]+R[:,None,None]*(np.cos(a)[None,:,None]*A[:,None]+np.sin(a)[None,:,None]*B[:,None])).reshape(-1,3); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; Q=np.c_[np.repeat(L,n),np.tile(np.cos(a),k)*np.repeat(R,n),np.tile(np.sin(a),k)*np.repeat(R,n)]
    return mesh(V,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k-1) for i in range(n)]+[tuple(range(n))[::-1],tuple((k-1)*n+i for i in range(n))],m,0,60,rest=Q,al=al)
def ring(p,R,r,m,axis=(0,0,1),n=48,k=10,sq=1.): 
    M=frame(p,axis); V=[(math.cos(i*TAU/n)*(R+r*math.cos(j*TAU/k)),math.sin(i*TAU/n)*(R+r*math.cos(j*TAU/k)),r*sq*math.sin(j*TAU/k)) for i in range(n) for j in range(k)]; return mesh(V,[(i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k) for i in range(n) for j in range(k)],m,0,60,M)
_ICO={}
def ico(s):
    if s not in _ICO:
        import bmesh
        b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=s,radius=1.); b.verts.ensure_lookup_table(); _ICO[s]=(np.array([v.co[:] for v in b.verts]),[tuple(v.index for v in f.verts) for f in b.faces]); b.free()
    return _ICO[s]
def blob(p,r,m,amp=.06,fr=1.6,sub=4,rot=(0,0,0),al=None,fn=None,seed=None):
    """a sphere pushed about by noise; r may be three radii. fn(V) may reshape it, al(V) gives the heat for crusts"""
    from mathutils import Euler
    V,F=ico(sub); V=V.copy(); s=rnd().uniform(0,60) if seed is None else seed; r=(r,)*3 if isinstance(r,(int,float)) else r
    if amp: V=V*(1+amp*np.array([noise.fractal(Vector(v*fr)+Vector((s,0,0)),1.,2.,3) for v in V]))[:,None]
    if fn: V=fn(V)
    a=al(V) if al else 0.; return mesh(V*np.array(r),F,m,0,180,Matrix.Translation(p)@Euler(rot).to_matrix().to_4x4(),al=a)
def blobs(L,m,sub=2,amp=.05,fr=1.5,fn=None):
    """many small blobs in one mesh. each: (x,y,z,rx,ry,rz[,ax,ay,az])"""
    from mathutils import Euler
    V0,F0=ico(sub); V=[];F=[];Q=[]; r=rnd(); W=[V0*(1+amp*np.array([noise.noise(Vector(v*fr)+Vector((k*9.,0,0))) for v in V0]))[:,None] for k in range(4)]
    if fn: W=[fn(w) for w in W]
    for i,b in enumerate(L): w=W[i%4]*np.array(b[3:6]); R=np.array(Euler(b[6:9]).to_matrix()) if len(b)>6 else np.eye(3); n=len(V)*len(V0); V.append(w@R.T+np.array(b[:3])); Q.append(w+np.array([r.uniform(0,30) for _ in range(3)])); F+=[tuple(n+j for j in f) for f in F0]
    return mesh(np.concatenate(V),F,m,0,180,rest=np.concatenate(Q))
def plate(loops,th,m,M=None,bev=.008):
    """flat part cut from sheet: the first loop is the outline, the others are holes"""
    cu=bpy.data.curves.new('c','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=max(th/2-bev,1e-4); cu.bevel_depth=bev; cu.bevel_resolution=1; cu.offset=-bev
    for L in loops:
        s=cu.splines.new('POLY'); s.points.add(len(L)-1); s.use_cyclic_u=True
        for p,q in zip(s.points,L): p.co=(q[0],q[1],0,1)
    o=bpy.data.objects.new('c',cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); V=np.array([v.co[:] for v in me.vertices])+[0,0,th/2]; F=[tuple(p.vertices) for p in me.polygons]; bpy.data.meshes.remove(me); return mesh(V,F,m,0,40,M)
def circ(r,n=32,x=0,y=0): return [(x+r*math.cos(i*TAU/n),y+r*math.sin(i*TAU/n)) for i in range(n)]
def rrect(w,h,r,x=0,y=0,n=5): return [(x+sx*(w/2-r)+r*math.cos(a+t),y+sy*(h/2-r)+r*math.sin(a+t)) for sx,sy,a in ((1,-1,-math.pi/2),(1,1,0),(-1,1,math.pi/2),(-1,-1,math.pi)) for t in np.linspace(0,math.pi/2,n)]
def gear(p,r,teeth,th,m,axis=(0,0,1),spokes=5,hub=.24,mhub='brass'):
    L=[]; h=r*.13
    for i in range(teeth):
        a=i*TAU/teeth; w=TAU/teeth
        for f,q in ((0,0),(.12,h),(.42,h),(.54,0)): L.append(((r-h+q)*math.cos(a+f*w),(r-h+q)*math.sin(a+f*w)))
    H=[]
    if spokes:
        for i in range(spokes):
            a0,a1=(i+.16)*TAU/spokes,(i+.84)*TAU/spokes; o_,i_=r*.72,r*.34; H.append([(o_*math.cos(t),o_*math.sin(t)) for t in np.linspace(a0,a1,8)]+[(i_*math.cos(t),i_*math.sin(t)) for t in np.linspace(a1-.1,a0+.1,5)])
    M=frame(p,axis); plate([L]+H,th,m,M,min(.01,th*.2)); return lathe([(0,-th*.35),(r*hub,-th*.35),(r*hub,th*1.35),(0,th*1.35)],mhub,p,20,axis,.008)
def bolts(P,m='brass',r=.028,axis=(0,0,1)):
    V=[];F=[];pr=[(0,0),(1.5,0),(1.5,.25),(1.,.25),(1.,.75),(.7,.95),(0,.95)]; n=8
    for p in P:
        M=frame(p,axis); b=len(V)
        for i in range(n):
            for q,z in pr: V.append(tuple(M@Vector((q*r*math.cos(i*TAU/n),q*r*math.sin(i*TAU/n),z*r))))
        k=len(pr); F+=[(b+i*k+j,b+((i+1)%n)*k+j,b+((i+1)%n)*k+j+1,b+i*k+j+1) for i in range(n) for j in range(k-1)]
    return mesh(V,F,m,0,40)
def around(n,r,x=0,y=0,z=0,a0=0.): return [(x+r*math.cos(a0+i*TAU/n),y+r*math.sin(a0+i*TAU/n),z) for i in range(n)]
def brickwall(x0,y0,x1,y1,z,h,rows,m='brick',th=.12,bw=.24,skip=None):
    a=math.atan2(y1-y0,x1-x0); L=math.hypot(x1-x0,y1-y0); r=rnd(); q=[]; n=max(1,round(L/bw)); s=L/n; rh=h/rows
    for j in range(rows):
        o=.5*(j%2); k=[(i+.5-o)*s for i in range(n+(j%2))]
        for c in k:
            lo,hi=max(0,c-s/2),min(L,c+s/2); w=hi-lo-.014; c=(lo+hi)/2
            if w<.03 or (skip and skip(c/L,(j+.5)/rows)): continue
            q.append((x0+(x1-x0)*c/L,y0+(y1-y0)*c/L,z+j*rh,w,th+r.uniform(0,.018),rh-.013,a+r.uniform(-.012,.012)))
    boxes(q,m,.012); return q
def brickring(R,z,h,rows,m='brick',th=.14,x=0,y=0,bw=.24,skip=None,R1=None):
    """courses of bricks round a circle; R1 is the radius at the top, for domes call it row by row"""
    r=rnd(); q=[]; rh=h/rows
    for j in range(rows):
        Rj=R+(0 if R1 is None else (R1-R)*(j/max(1,rows-1))); n=max(6,round(TAU*Rj/bw))
        for i in range(n):
            a=(i+.5*(j%2))*TAU/n
            if skip and skip(a%TAU,(j+.5)/rows): continue
            q.append((x+Rj*math.cos(a),y+Rj*math.sin(a),z+j*rh,TAU*Rj/n-.016,th+r.uniform(0,.02),rh-.013,a+math.pi/2))
    return boxes(q,m,.014)
def dome(R,H,z,rows,m='brick',x=0,y=0,th=.13,bw=.24,skip=None,mt='mortar'):
    """a dome of tilted bricks over a mortar shell"""
    r=rnd(); q=[]
    for j in range(rows):
        f=(j+.5)/rows*math.pi/2*.97; Rj,zj=R*math.cos(f),z+H*math.sin(f); n=max(4,round(TAU*Rj/bw)); rh=(math.pi/2*(R+H)/2)/rows; t=math.atan2(H*math.cos(f),R*math.sin(f))
        for i in range(n):
            a=(i+.5*(j%2))*TAU/n
            if skip and skip(a%TAU,f): continue
            q.append((x+Rj*math.cos(a),y+Rj*math.sin(a),zj-rh/2,TAU*Rj/n-.018,th,rh-.014,a+math.pi/2,(math.pi/2-t)))
    boxes(q,m,.014)
    if mt: lathe([((R-.03)*math.cos(f),z+(H-.03)*math.sin(f)) for f in np.linspace(0,math.pi/2,14)][:-1]+[(0,z+H-.03)],mt,(x,y,0),48)
def crown(p,r,n,m='leaf',size=.11,seed=0,flat=.8,shell=.55):
    """a tree top of real leaves: folded leaves spread through a lumpy ball"""
    R=np.random.default_rng(abs(int(seed+5))); r3=np.array(r if not isinstance(r,(int,float)) else (r,r,r*flat)); D=nrm(R.normal(size=(n,3))); D[:,2]=np.where(D[:,2]<-.35,-D[:,2],D[:,2]); q=shell+(1-shell)*R.random(n)**.5; lump=np.array([1+.38*noise.noise(Vector(d*2.1)+Vector((seed*3.1,0,0))) for d in D]); C=D*(q*lump)[:,None]*r3+np.array(p); X=nrm(np.cross(D,R.normal(size=(n,3)))); N=nrm(D+R.normal(size=(n,3))*.45); X=nrm(X-N*(X*N).sum(1,keepdims=True)); Y=np.cross(N,X); s=size*(.7+.6*R.random(n))[:,None]
    V=np.stack([C-X*s,C+Y*s*.45-X*s*.1-N*s*.12,C+X*s,C-Y*s*.45-X*s*.1-N*s*.12,C+N*s*.10],1).reshape(-1,3); F=[]
    for i in range(n): b=i*5; F+=[(b,b+1,b+4),(b+1,b+2,b+4),(b+2,b+3,b+4),(b+3,b,b+4)]
    me=bpy.data.meshes.new('l'); me.from_pydata(V.tolist(),[],F); a=me.attributes.new('rest','FLOAT_COLOR','POINT'); d=np.ones((len(V),4),'f'); d[:,:3]=V; a.data.foreach_set('color',d.ravel()); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); me.materials.append(mat(m)); return add(bpy.data.objects.new('l',me))
def blades(P,h,w,m,lean=.35,seed=0,seg=4):
    """grass, straw, stalks: tapered bent strips from the ground points P"""
    R=np.random.default_rng(seed+9); V=[];F=[]
    for x,y,z in P:
        a=R.random()*TAU; b=R.random()*TAU; H=h*R.uniform(.65,1.15); l=lean*R.uniform(.2,1.)*H; dx,dy=math.cos(a),math.sin(a); sx,sy=math.cos(b),math.sin(b); n=len(V)
        for j in range(seg+1): f=j/seg; W=w*(1-f)**.7*.5+.001; cx,cy,cz=x+dx*l*f*f,y+dy*l*f*f,z+H*f*(1-.18*f*lean); V+=[(cx-sx*W,cy-sy*W,cz),(cx+sx*W,cy+sy*W,cz)]
        F+=[(n+2*j,n+2*j+1,n+2*j+3,n+2*j+2) for j in range(seg)]
    return mesh(V,F,m,0,180)
def pipe_stub(x,y,z,d,m='copperp',r=.13,L=.3):
    """a flanged pipe end that reaches the edge of the machine, where the game's own pipe takes over"""
    d=np.array(d,float); a=np.array((x,y,z),float); tube([a-d*L,a],r,m,16,False); lathe([(r,0),(r*1.55,0),(r*1.55,.05),(r,.05)],'brass',tuple(a-d*.07),24,tuple(d),.006); bolts([tuple(a-d*.02+np.array(frame((0,0,0),tuple(d))@Vector(q))) for q in around(6,r*1.32)],'iron',.014,tuple(d))
