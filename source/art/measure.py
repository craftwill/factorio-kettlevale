"""Run in Blender. Measure real circular mesh sections after parenting and projection."""
from pathlib import Path
import sys,json,ctypes
ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1),0x4000)
sys.path.insert(0,str(Path(__file__).resolve().parent))
from kit import *
import machines,carry
from bpy_extras.object_utils import world_to_camera_view
# Each data point comes from one level cross-section of an actual mesh.
# Radius only selects the intended rim. Neither fitted diameter is constrained.
parts={
'kneader':('lathe',.072),'market-stall':('lathe',.15),
'conche':('ring',1.362),'copper-vat':('ring',1.157),'decorating-table':('lathe',1.76),
'stand-mixer':('ring',1.29),'sugar-boiler':('ring',1.30),'brew-kettle':('ring',1.165),
'tasting-table':('ring',1.032),'fermenting-tub':('disc',1.15),'churn':('disc',.92),
'grand-banquet':('ring',1.12),'roaster':('lathe',.82),'millstone':('lathe',1.18),
'cheese-press':('ring',.463),'kiln':('ring',.885),'pot-still':('ring',.83),
'fruit-press':('ring',.8),'spring-pump':('lathe',.28),'chocolatier':('lathe',.43)}
def sample(n,kind,target):
    spec=machines.B[n];sc=reset(1);at=spec['f']()
    lay(house=n=='grand-banquet')
    if at:at(spec.get('t',.12))
    cam=camera(spec['w'],spec['h'],spec['dy'],2)
    bpy.context.view_layer.update()
    choices=[]
    for ob in K.objs:
        if ob.get('by')!=kind: continue
        v=np.array([tuple(vert.co) for vert in ob.data.vertices])
        if len(v)<16: continue
        # Search circular sections in the original model, before the transforms under test.
        c=(v[:,:2].max(0)+v[:,:2].min(0))*.5
        radii=np.linalg.norm(v[:,:2]-c,axis=1)
        for r in sorted(set(np.round(radii,4)),key=lambda a:abs(a-target))[:5]:
            if r<target*.6 or r>target*1.4: continue
            near=abs(radii-r)<.0001
            for z in set(np.round(v[near,2],5)):
                section=v[near & (abs(v[:,2]-z)<.00002)]
                if len(section)<16 or min(np.ptp(section[:,:2],axis=0))<r*1.98:continue
                choices.append((abs(r-target),-z,ob,section,r))
    if not choices: raise ValueError((n,kind,target))
    _,_,ob,points,r=min(choices,key=lambda c:c[:2])
    xy=np.array([tuple(world_to_camera_view(sc,cam,ob.matrix_world@Vector(pt)))[:2] for pt in points])
    xy*=np.array([sc.render.resolution_x,sc.render.resolution_y])
    coef=np.linalg.lstsq((xy-xy.mean(0))**2,np.ones(len(xy)),rcond=None)[0]
    w,h=2/np.sqrt(coef)
    return dict(section=kind,radius=float(r),points=len(xy),width=round(float(w),2),height=round(float(h),2),ratio=round(float(h/w),5))
out={}
for n,(kind,r) in parts.items():
    try: out[n]=sample(n,kind,r);print('FIT',n,out[n],flush=True)
    except Exception as e:print('UNMEASURED',n,str(e),flush=True)
Path('../renders/ellipse.json').write_text(json.dumps(out,indent=2))
assert len(out)==len(parts) and all(.702<fit['ratio']<.712 for fit in out.values())
