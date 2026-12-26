"""blender -b -P run.py -- icon <out> <samples> <size> <ids|all>          item icons
                        -- still|anim|shadow|tint|off <out> <samples> <res> <ids|all> [frames|production]   buildings
A file that exists already is kept, so a stopped run can go on."""
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1),0x4000)      # below normal: the computer stays usable
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
a=sys.argv[sys.argv.index('--')+1:]; mode,out,smp,res=a[0],a[1],int(a[2]),float(a[3]); ids=a[4].split(',')
def fit(margin=1.10,tilt=math.radians(52),yaw=0):
    """camera that just holds everything in the scene"""
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); P=[]
    for o in K.objs:
        if o.get('omit_from_fit'): continue
        e=o.evaluated_get(dg); m=e.to_mesh(); V=np.zeros(len(m.vertices)*3,'f'); m.vertices.foreach_get('co',V); V=V.reshape(-1,3); M=np.array(o.matrix_world); P.append(V@M[:3,:3].T+M[:3,3]); e.to_mesh_clear()
    P=np.concatenate(P); d=np.array([0,-math.sin(tilt),math.cos(tilt)]); u=np.array([0,math.cos(tilt),math.sin(tilt)]); r=np.array([1.,0,0]); X,Y=P@r,P@u; s=max(np.ptp(X),np.ptp(Y))*margin; c=r*(X.max()+X.min())/2+u*(Y.max()+Y.min())/2
    cam=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',cam); bpy.context.scene.collection.objects.link(o); o.location=Vector(c+d*30); o.rotation_euler=(-Vector(d)).to_track_quat('-Z','Y').to_euler(); cam.type='ORTHO'; cam.ortho_scale=s; cam.clip_end=200; bpy.context.scene.camera=o; bpy.context.scene.render.resolution_x=bpy.context.scene.render.resolution_y=int(res)
HOUSE={'dairy-barn','export-store','import-store','hen-house','glasshouse','barrel-cellar','orchard','vineyard','grand-banquet'}; GRID={'belt','belt-marble','pipe','cellar-pipe','socket','chute','chute-marble','splitter','splitter-marble'}
os.makedirs(out,exist_ok=True)
try:                                                       # stay behind whatever the person at this computer is doing
    import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
except Exception: pass
K.idle=False  # Icons show a working appliance. World renders set the idle flag per pass.
if mode=='micon':                                          # building icons: a view of their own, turned a little and closer to the eye
    import machines,carry,world as W_
    def ladle(x,z): tube([(x,-.12,z),(x+.02,-.12,z-.24),(x+.10,-.12,z-.44)],[.035,.03,.028],'iron',10); [tube([(x+.10,-.12,z-.44),(x+.10+e*.26,-.13,z-.60),(x+.10+e*.29,-.13,z-.72)],[.026,.024,.022],'iron',8) for e in(-1,1)]; lathe([(0,-.22),(.12,-.21),(.22,-.13),(.28,.0),(.30,.06),(.27,.06),(.20,-.08),(.10,-.16),(0,-.17)],'copperp',(x+.10,-.13,z-.72),40); disc(x+.10,-.13,z-.71,.262,'syrup',30,4)
    def armicon(k):
        def f(): carry.armbase(k); m=(('oak','copperp','pale'),('oak','iron','steel'),('ered','gold','steel'))[k]; tube([(0,0,.36),(-.10,-.05,1.15 if k!=1 else 1.35)],.075,m[0],12); blob((-.10,-.05,1.15 if k!=1 else 1.35),.12,m[1],0,1,3); z=1.15 if k!=1 else 1.35; x1=.62 if k!=1 else .95; tube([(-.10,-.05,z),(x1,-.12,z+.02)],.06,m[0],12); blob((x1,-.12,z+.02),.09,m[1],0,1,3); ladle(x1,z) if k==1 else ([tube([(x1,-.12,z),(x1+.16*e,-.13,z-.22),(x1+.17*e,-.13,z-.42),(x1+.06*e,-.13,z-.62)],[.045,.05,.045,.035],m[2],10) for e in(-1,1)],[blob((x1+.06*e,-.13,z-.63),(.055,.055,.07),'copperp',0,1,2) for e in(-1,1)],machines.bun((x1,-.13,z-.72),.13,'crust',1))
        return f
    def cut(name,row,z=0):
        def f():
            T={**carry.R,**W_.R}; at=T[name]['f'](row); at and at(0.)
            if 'belt' in name:                             # the model is longer than a tile: keep one tile and a half
                for o in list(K.objs):
                    m=o.modifiers.new('c','BOOLEAN'); m.operation='INTERSECT'; m.solver='EXACT'; m.object=BX[0]
        return f
    BX=[None]
    L={k:v['f'] for k,v in machines.B.items()}; L.update({'tongs-arm':armicon(0),'ladle-arm':armicon(1),'quick-tongs':armicon(2),'conveyor':cut('belt',0),'marble-conveyor':cut('belt-marble',0),'sorting-gate':cut('splitter',0),'marble-gate':cut('splitter-marble',0),'cellar-chute':cut('chute',0),'marble-chute':cut('chute-marble',0),'copper-pipe':cut('pipe',4),'cellar-pipe':cut('cellar-pipe',1),'flower-bed':cut('flower-bed',0),'pumpkin-patch':cut('pumpkin-patch',0),'garden-tree':cut('tree',6),'old-oven':cut('old-oven',0)})
    for n in (list(L) if ids==['all'] else ids):
        p=f'{out}/{n}.png'
        if os.path.exists(p): continue
        t=time.time(); reset(smp); K.root.scale=(1,1,1); K.seed=1
        try:
            if 'conveyor' in n: me=bpy.data.meshes.new('b'); me.from_pydata([(x,y,z) for x in(-.75,.75) for y in(-.6,.6) for z in(-.2,.4)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); BX[0]=bpy.data.objects.new('b',me); bpy.context.scene.collection.objects.link(BX[0]); BX[0].hide_render=True; BX[0].parent=K.root
            at=L[n]()
            if n in machines.B: lay(house=n in HOUSE)
            at and at(machines.B.get(n,{}).get('t',.12)); K.tint and tint_colour(machines.B.get(n,{}).get('c',(.62,.28,.08)))
        except Exception as e: import traceback; traceback.print_exc(); print('FAILED',n,flush=True); continue
        phase(.1); K.root.rotation_euler=(0,0,math.radians(24 if n not in('grand-banquet','garden-tree') else 0)); world((.80,.80,.86),.62); sun((.8,.75,-1.35),3.7,(1,.95,.85),8); sun((-.9,-.6,-.55),1.5,(1,.70,.42),12); sun((.5,-1,-.35),1.7,(.85,.92,1),10); fit(1.06,math.radians(45 if n in ("samovar","espresso-bar") else 50)); render(p); print('done',n,round(time.time()-t,1),flush=True)
elif mode=='icon':
    import food
    for n in (list(food.B) if ids==['all'] else ids):
        p=f'{out}/{n}.png'
        if os.path.exists(p): continue
        t=time.time(); reset(smp); K.root.scale=(1,1,1); K.seed=1
        try: food.B[n]()
        except Exception as e: import traceback; traceback.print_exc(); print('FAILED',n,flush=True); continue
        phase(.1); world((.80,.80,.86),.62); sun((.8,.75,-1.35),3.7,(1,.95,.85),8); sun((-.9,-.6,-.55),1.5,(1,.70,.42),12); sun((.5,-1,-.35),1.7,(.85,.92,1),10); fit(tilt=math.radians(45 if food.B[n].__module__=="hot_drinks" else 52)); render(p); print('done',n,round(time.time()-t,1),flush=True)
elif mode=='rows':                                        # belts, arms, pipes, trees, resources: <out>/<name>/rRR_fNNN.png and sRR.png for shadows
    import carry,world as W_; T={**carry.R,**W_.R}
    for n in (list(T) if ids==['all'] else ids):
        s_=T[n]; d=f'{out}/{n}'; os.makedirs(d,exist_ok=True); t=time.time()
        for r in range(s_['rows']):
            fr=s_['frames']; F=[f for f in range(fr) if not os.path.exists(f'{d}/r{r:02d}_f{f:03d}.png')]; sh=s_.get('shadow') and not os.path.exists(f'{d}/s{r:02d}.png')
            if not F and not sh: continue
            reset(smp); K.seed=1+r
            try: at=s_['f'](r) or (lambda t:None)
            except Exception as e: import traceback; traceback.print_exc(); print('FAILED',n,r,flush=True); break
            if not s_.get('flat'): lay(grid=n in GRID)  # hands are sized in screen space and rotated in game
            daylight(); camera(s_['w'],s_['h'],s_['dy'],res,0. if s_.get('flat') else TILT)
            if s_.get('ground'): catcher()
            for f in F: phase(f/fr); at(f/fr); render(f'{d}/r{r:02d}_f{f:03d}.png')
            if sh: at(0.); s_.get('long') and camera(s_['w']+8,s_['h']+2,s_['dy'],res); shadow_only(); render(f'{d}/s{r:02d}.png')
        print('done',n,'rows',round(time.time()-t,1),flush=True)
else:
    import machines,carry
    from playback import frame_count
    for n in (list(machines.B) if ids==['all'] else ids):
        spec=machines.B[n]; t=time.time(); d=f'{out}/{n}'; os.makedirs(d,exist_ok=True)
        fr=frame_count(n) if mode in ('anim','tint') and (len(a)<=5 or a[5]=='production') else (int(a[5]) if len(a)>5 and a[5]!='production' else 48)
        L=[0] if mode in('still','shadow','off') else list(range(fr)); name=lambda f:f'{d}/shadow.png' if mode=='shadow' else f'{d}/{mode}.png' if mode in('still','off') else f'{d}/t{f:03d}.png' if mode=='tint' else f'{d}/f{f:03d}.png'
        if all(os.path.exists(name(f)) for f in L): continue
        reset(smp); K.seed=1
        K.idle=mode=='off'
        try: at=spec['f']() or (lambda t:None)
        except Exception as e: import traceback; traceback.print_exc(); print('FAILED',n,flush=True); continue
        lay(house=n in HOUSE); daylight(); w,h,dy=spec['w'],spec['h'],spec['dy']; camera(w+(5 if mode=='shadow' else 0),h+(2 if mode=='shadow' else 0),dy,res)   # long shadows need room
        if mode=='shadow': shadow_only()
        if mode=='tint':
            if not K.tint: print('no tint',n,flush=True); continue
            tint_pass(True)
        elif K.tint: tint_colour(spec.get('c',(.62,.28,.08))) if mode in ('still','proof') else tint_pass(False)
        if mode=='off':                                    # fires out, lamps out
            for q in ('fire','ember','gas','lampg','glow'):
                if q in K.mats:
                    for x in K.mats[q].node_tree.nodes:
                        if x.type=='BSDF_PRINCIPLED':
                            for l in list(x.inputs['Emission Strength'].links): K.mats[q].node_tree.links.remove(l)
                            x.inputs['Emission Strength'].default_value=0.
        for f in L:
            if os.path.exists(name(f)): continue
            u=(f/fr) if mode in('anim','tint','proof') else spec.get('t',.12); phase(u); at(u); render(name(f))
        print('done',n,mode,round(time.time()-t,1),flush=True)
