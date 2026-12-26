"""writes renders/sizes.json and sets.json: how large every picture is (run in Blender because the models live there)"""
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import machines,carry,world
from pathlib import Path
Q=Path(__file__).resolve().parents[2]/'renders'
Q.mkdir(exist_ok=True)
(Q/'sizes.json').write_text(json.dumps({k:[v['w'],v['h'],v['dy']] for k,v in machines.B.items()}))
(Q/'sets.json').write_text(json.dumps({k:{a:b for a,b in v.items() if a!='f'} for k,v in {**carry.R,**world.R}.items()}))
print('sizes',len(machines.B))
