"""Tile-level layout tools for the ten Kettlevale menu scenes. Run from repo root."""
from pathlib import Path
import json,random,math
from itertools import product
D=json.loads(Path('design/design.json').read_bytes())
M=D['machines']
R={e['id']:e for e in D['recipes']}
N,E,S,W=range(0,16,4)
delta={N:(0,-1),E:(1,0),S:(0,1),W:(-1,0)}
def points(p):
    for (x,y),(a,b) in zip(p,p[1:]):
        assert (x==a) != (y==b),p
        dx,dy=(a>x)-(a<x),(b>y)-(b<y)
        d={(u,v):k for k,(u,v) in delta.items()}[dx,dy]
        while (x,y)!=(a,b):
            yield x,y,d
            x+=dx;y+=dy
    yield x,y,d

class Plan:
    def __init__(self,sid,title,note,day,zoom,camera):
        self.meta=dict(id=sid,title=title,note=note,day=day,zoom=zoom,camera=camera)
        self.places={};self.entities=[];self.road=set();self.wires=[];self.rng=random.Random(int(sid)+707)
    def add(self,n,x,y,d=0,**kw):
        a=M.get(n,{})
        size=a.get('size',1)
        x0=x-(size-1)/2;y0=y-(size-1)/2
        assert int(x0)==x0 and int(y0)==y0,(n,x,y,size)
        obj=dict(n=n,x=x,y=y,d=d,**kw)
        for i,j in product(range(size),range(size)):
            xy=(int(x0)+i,int(y0)+j)
            if xy in self.places:raise ValueError((self.meta['id'],xy,self.places[xy],obj))
            self.places[xy]=obj
        self.entities.append(obj)
        return obj
    def machine(self,n,x,y,r=None,d=0,**kw):
        if r:
            if not r.startswith('sell-'):assert R[r]['at'] in M[n]['cats'],(n,r)
            kw['r']=r
        return self.add(n,x,y,d,**kw)
    def arm(self,x,y,towards,only=None,fast=False):
        return self.add('quick-tongs' if fast else 'tongs-arm',x,y,(towards+8)%16,**({'filter':only} if only else {}))
    def crate(self,x,y,stock=None):
        return self.add('produce-crate',x,y,**({'stock':stock} if stock else {}))
    def feeder(self,x,y,towards,stock):
        dx,dy=delta[towards];self.crate(x-dx,y-dy,stock);self.arm(x,y,towards)
    def collect(self,x,y,towards,only=None,fast=False):
        dx,dy=delta[towards];self.arm(x,y,towards,only,fast);self.crate(x+dx,y+dy)
    def belt(self,item,*p,marble=False,end=None,density=1):
        for x,y,d in points(p):
            if (x,y)==p[-1] and end!=None:d=end
            self.add('marble-conveyor' if marble else 'conveyor',x,y,d,item=item,density=density)
    def pipe(self,fluid,*p):
        for x,y,d in points(p):
            if (x,y) in self.places:
                obj=self.places[x,y];assert obj.get('fluid')==fluid and obj['n']=='copper-pipe',(obj,fluid)
            else:self.add('copper-pipe',x,y,fluid=fluid)
    def tank(self,x,y,fluid=None):
        self.add('copper-vat',x,y,**({'fluid':fluid} if fluid else {}))
    def feedpipe(self,fluid,x,y,top):
        # Top feed from the tank's south-east port.
        self.tank(x-1,top,fluid)
        if y>top+2:self.pipe(fluid,(x,top+2),(x,y))
        elif y==top+2:self.add('copper-pipe',x,y,fluid=fluid)
        else:assert y==top+1,(x,y,top)
    def patch(self,n,x,y,rx,ry):
        # Put crop tiles under the entire footprint before placing the reels.
        for (i,j),machine in list(self.places.items()):
            if M.get(machine['n'],{}).get('kind')=='drill':
                self.entities.insert(0,dict(n=n,x=i,y=j,ore=2400))
        for i in range(x-rx,x+rx+1):
            for j in range(y-ry,y+ry+1):
                if (i,j) in self.places or (i,j) in self.road:continue
                if ((i-x)/rx)**2+((j-y)/ry)**2 < self.rng.uniform(.75,1.26):
                    self.add(n,i,j,ore=self.rng.randint(1500,2800))
    def path(self,*p,w=1):
        for x,y,d in points(p):
            for i in range(w):
                for j in range(w):self.road.add((x+i,y+j))
    def plaza(self,x,y,w,h):
        self.road.update(product(range(x,x+w),range(y,y+h)))
    def flowers(self,*pts):
        for x,y in pts:self.add('flower-bed',x,y)
    def garden(self,*pts):
        for x,y in pts:self.add('garden-tree',x,y)
    def lamps(self,*pts):
        for x,y in pts:self.add('lantern',x,y)
    def grid(self,*engines):
        # Cover the loads, then connect posts along a tree with short wire spans.
        for x,y in engines:self.add('range-engine',x,y)
        loads=[(e['x'],e['y'],M[e['n']]['size']) for e in self.entities if M.get(e['n'],{}).get('power')=='line' or e['n']=='range-engine']
        assert sum(M[e['n']].get('kw',0) for e in self.entities if M.get(e['n'],{}).get('power')=='line')<=900*len(engines)
        def dist(p,q):return math.hypot(p[0]-q[0],p[1]-q[1])
        def covers(p,q):return max(abs(p[0]-q[0]),abs(p[1]-q[1]))<=3+(q[2]-1)/2
        def options(x,y,r):
            return [(a,b) for a in range(round(x)-r,round(x)+r+1) for b in range(round(y)-r,round(y)+r+1) if (a,b) not in self.places]
        def penalty(p):
            return (p in self.road)*.6+sum(1.2 for e in self.entities if e.get('r') and abs(p[0]-e['x'])<=1 and 1<p[1]-e['y']<4)
        posts=[]
        while loads:
            opts=set(p for q in loads for p in options(*q[:2],5) if covers(p,q))
            def score(p):
                return (sum(covers(p,q) for q in loads),-penalty(p)-sum(dist(p,q)*.08 for q in loads if covers(p,q)),p)
            p=max(opts,key=score)
            self.add('line-post',*p);posts.append(p);loads=[q for q in loads if not covers(p,q)]
        if not posts:return
        connected=[posts.pop(0)]
        while posts:
            length,a,b=min((dist(a,b),a,b) for a in connected for b in posts)
            if self.meta['id']=='05' and length>15:
                # A working stove engine on each bank. Keep the pond free of posts.
                connected.append(posts.pop(0))
                continue
            if length>9:
                n=math.ceil(length/8.85)
                x=a[0]+(b[0]-a[0])/n;y=a[1]+(b[1]-a[1])/n
                valid=[p for p in options(x,y,9) if dist(p,a)<=9 and dist(p,b)<length-1]
                c=min(valid,key=lambda p:(dist(p,(x,y))+penalty(p)+max(0,dist(p,b)-(n-1)*9)*3,p))
                self.add('line-post',*c);b=c
            else:posts.remove(b)
            self.wires.append([*a,*b]);connected.append(b)
    def export(self):
        from land import landscape
        tiles,legend,scenery,deco=landscape(self.meta['id'],set(self.places),self.road)
        return dict(**self.meta,entities=self.entities+scenery,tiles=tiles,legend=legend,wires=self.wires,deco=deco)

