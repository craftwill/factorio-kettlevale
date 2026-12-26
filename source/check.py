"""Proves the design works before anything is built: no dead ends, every by-product has a way out, sane ratios, no free money.
Called by design.py; stops with a list of faults. Needs scipy (source/.venv)."""
import math,numpy as np
from scipy.optimize import linprog
RAW={'tea-leaf','coffee-cherry','wheat','salt','fieldstone','old-kitchenware','firewood','sugar-beet','spring-water'}
WORK={'tea-leaf':1,'coffee-cherry':1,'wheat':1,'salt':1,'fieldstone':1,'old-kitchenware':1,'firewood':1,'sugar-beet':1,'spring-water':.005}   # effort of one raw unit
BY={'bran':.5,'compost':.5,'skimmed-milk':.03,'beet-pulp':.4,'used-mould':0.,'draff':.4,'pomace':.4,'tails':.02}                                    # by-products without a recipe of their own
HAND={'crafting'}
def run(d):
    R,M,T,I,F=[x for x in d['recipes'] if not x.get('trade')],d['machines'],d['techs'],d['items'],d['fluids']; known=set(I)|set(F)|set(M); err=[]
    for x in R:
        for k in {**x['inp'],**x['out']}:
            if k not in known: err.append(f"{x['id']}: unknown {k}")
        if x['at'] not in HAND and not any(x['at'] in m.get('cats',[]) for m in M.values()): err.append(f"{x['id']}: nothing can do {x['at']}")
        fi=[k for k in x['inp'] if k in F]; fo=[k for k in x['out'] if k in F]
        for m in M.values():
            if x['at'] in m.get('cats',[]) and (len(fi)>m.get('fluid_in',0) or len(fo)>m.get('fluid_out',0)) and x['at'] not in HAND: err.append(f"{x['id']}: {m['name']} has too few pipes")
            if m['kind']=='kiln' and x['at'] in m['cats'] and len(x['inp'])>1: err.append(x['id']+': a kiln takes one ingredient')
        if x['at'] in HAND and (fi or fo): err.append(x['id']+': fluid in a hand recipe')
    locked={g for t in T for g in t['gives']}; ids=[x['id'] for x in R]
    err+=['technology gives an unknown recipe: '+g for g in locked if g not in ids]+['recipe twice: '+x for x in set(ids) if ids.count(x)>1]
    # walk through the game: what can be made, technology by technology
    have=(set(RAW)-{'spring-water'})|set(d['start']); open_={x['id'] for x in R if x['id'] not in locked}; when={}
    def grow():
        while True:
            n=len(have)
            if 'spring-pump' in have: have.add('spring-water')
            cats=set(HAND)|{c for k in have if k in M for c in M[k].get('cats',[])}
            for x in R:
                if x['id'] in open_ and x['at'] in cats and all(k in have for k in x['inp']): have.update(x['out'])
            if len(have)==n: return
    grow(); done=[]; todo=list(T)
    while todo:
        ok=[t for t in todo if all(q in [y['id'] for y in done] for q in t['req']) and all(p in have for p in t['packs']) and (not t.get('trigger') or t['trigger'][0] in have)]
        if not ok: err.append('stuck before: '+', '.join(t['id'] for t in todo)); break
        for t in ok: done.append(t); todo.remove(t); open_.update(t['gives']); when.update({g:len(done) for g in t['gives']})
        grow()
    miss=[k for k in known if k not in have and k!='coin']
    if miss: err.append('can never be made: '+', '.join(miss))
    # every by-product needs a way out that is open when it first appears
    for x in R:
        if x.get('build') or len(x['out'])<2: continue
        for k in x['out']:
            if k==x.get('main'): continue
            s=d['sink'].get(k)
            if not s: err.append(f"{x['id']}: {k} has no way out")
            elif s=='fuel':
                if not I[k].get('fuel'): err.append(f"{k} should burn but has no fuel value")
            else:
                y=next(z for z in R if z['id']==s)
                if k not in y['inp']: err.append(f"{s} does not use {k}")
                if y['phase']>x['phase']: err.append(f"{x['id']}: {k} waits for {s} in a later phase")
    mainR={}
    for x in R:
        if not x.get('side'): mainR[x.get('main') or next(iter(x['out']))]=x
    cost=dict(BY)
    def c(k,seen=()):
        if k in cost: return cost[k]
        if k in RAW: cost[k]=WORK[k]; return cost[k]
        x=mainR[k]; net=x['out'][k]-x['inp'].get(k,0); cost[k]=(sum(a*c(q) for q,a in x['inp'].items() if q!=k)+x['t']*.12)/net; return cost[k]
    for k in list(I)+list(F):
        if k in mainR or k in RAW: c(k)
    speed={}
    for n,m in M.items():
        for q in m.get('cats',[]): speed.setdefault(q,(n,m['speed']))
    fac={}
    for goal in [p['goal'] for p in d['phases']]+[k for k,v in I.items() if v['group']=='drink']:
        need={goal:30. if goal in [p['goal'] for p in d['phases']] else 10.}; mach={}; raw={}; by={}; used={}; burn=0.
        while need:
            k=next((q for q in need if not deep(q,need,mainR)),next(iter(need))); a=need.pop(k)
            if k in RAW: raw[k]=raw.get(k,0)+a; continue
            if k in BY: used[k]=used.get(k,0)+a; continue
            x=mainR[k]; crafts=a/(x['out'][k]-x['inp'].get(k,0)); n,s=speed.get(x['at'],('tinkers-bench',.75)); mach.setdefault(n,{})[x['id']]=crafts*x['t']/s/60
            for q,v in x['inp'].items():
                if q!=k: need[q]=need.get(q,0)+v*crafts
            for q,v in x['out'].items():
                if q!=k: by[q]=by.get(q,0)+v*crafts
        count={n:sum(math.ceil(v-1e-6) for v in q.values()) for n,q in mach.items()}; mw=sum(M[n]['kw']*c_ for n,c_ in count.items() if M[n].get('power')=='line')/1000
        dig=sum(v for k,v in raw.items() if k!='spring-water')/60/M['gatherer']['speed']
        burn=mw*1000+sum(M[n]['kw']*sum(mach[n].values()) for n in mach if M[n].get('power')=='burn')+dig*M['gatherer']['kw']
        fac[goal]=dict(machines=count,raw={k:round(v,1) for k,v in raw.items()},waste={k:[round(by.get(k,0),1),round(used.get(k,0),1)] for k in {**by,**used}},mw=round(mw,2),firewood=round(burn*60/1000/I['firewood']['fuel']))
    # prices: the stall pays for effort, an import costs a fixed multiple of what the stall would pay
    Q=d['trade']; pr={}
    # Wild and orchard apples are the same item. A stall cannot distinguish
    # those sources. The engine test also inspects every actual mining drop.
    raw={('firewood' if k=='fallen-timber' else k) for k in d['patches']}|{'apple'}
    forbidden=raw & (set(d['sell'])|set(d['export']))
    if forbidden:err.append('Direct harvests offered for sale: '+', '.join(sorted(forbidden)))
    def pack(v,lo):
        for n in (1,2,5,10,20,50):
            if v*n>=lo: break
        return max(1,round(v*n)),n
    for k in d['sell']: s,n=pack(cost[k]*Q['sell_rate'],5); pr.setdefault(k,{}).update(sell=s,sell_n=n)
    for k,n in d['imports'].items():
        # A stall sells integer bundles. Round only once, after multiplying,
        # so seven coins for 50 nuts gives exactly 14 for a ten-nut import.
        if k in Q.get('import_prices',{}):
            price=Q['import_prices'][k]
        elif k in pr:
            v=pr[k]; total=v['sell']*Q['import_x']*n
            price=(total+v['sell_n']-1)//v['sell_n']
        else:
            price=math.ceil(cost[k]*Q['sell_rate']*Q['import_x']*n)
        pr.setdefault(k,{}).update(buy=max(1,price),buy_n=n)
    # The two premium crops share the store's first unlock and standard bundle.
    # Both the coin payment and the delivery must fit in one stack.
    basic_price=pr.get('wheat',{}).get('buy',0)
    for k,multiplier in [('wheat',1),('salt',1),('fieldstone',1),('firewood',1),('tea-leaf',3),('coffee-cherry',6)]:
        if [t['id'] for t in T if k in t.get('imports',[])]!=['imports']:
            err.append(f'{k}: must unlock with the import store alone')
        v=pr.get(k,{})
        if v.get('buy_n')!=20 or v.get('buy')!=basic_price*multiplier:
            err.append(f'{k}: incorrect import bundle or price')
        elif v['buy']>I['coin']['stack'] or v['buy_n']>I[k]['stack']:
            err.append(f'{k}: import order exceeds one stack')
    for k in d['export']: pr[k].update(crate=math.floor(pr[k]['sell']/pr[k]['sell_n']*Q['export_n']*Q['export_bonus']),crate_n=Q['export_n'])
    # free money: spend 100 coins on imports in the best possible way, only copper pots and water are free. more than 100 back is a fault
    rec=[x for x in R if not x.get('build')]; G=sorted({k for x in rec for k in {**x['inp'],**x['out']}}|set(pr)); ix={k:j for j,k in enumerate(G)}; cols=[];gain=[];spend=[]
    for x in rec:
        v=np.zeros(len(G)); [v.__setitem__(ix[k],v[ix[k]]-a) for k,a in x['inp'].items()]; [v.__setitem__(ix[k],v[ix[k]]+a) for k,a in x['out'].items()]; cols.append(v); gain.append(0); spend.append(0)
    for k,v in pr.items():
        if 'buy' in v: q=np.zeros(len(G)); q[ix[k]]=1; cols.append(q); gain.append(0); spend.append(v['buy']/v['buy_n'])
        if 'sell' in v: q=np.zeros(len(G)); q[ix[k]]=-1; cols.append(q); gain.append(max(v['sell']/v['sell_n'],v.get('crate',0)/Q['export_n'])); spend.append(0)
    for k in ('old-kitchenware','spring-water'): q=np.zeros(len(G)); q[ix[k]]=1; cols.append(q); gain.append(0); spend.append(0)
    A=np.array(cols).T; res=linprog(-np.array(gain),A_ub=np.vstack([-A,spend]),b_ub=np.r_[np.zeros(len(G)),100],bounds=(0,None),method='highs'); back=-res.fun if res.status==0 else math.inf
    if back>100: err.append(f'free money: 100 coins of imports can become {back:.0f}')
    if err: raise SystemExit('DESIGN FAULTS\n- '+'\n- '.join(err))
    tot={p['goal']:0 for p in d['phases']}|{k:0 for k,v in I.items() if v['group']=='drink'}
    for t in T:
        if not t.get('infinite'):
            for p in t['packs']: tot[p]+=t['count']
    for s in d['feast']['sittings']:
        for k in tot: tot[k]+=s['inp'].get(k,0)*s['courses']
    sp=1.; lab=0.
    for t in done:
        if not t.get('infinite'): lab+=t['count']*t['time']/sp
        if t.get('effect',{}).get('type')=='laboratory-speed': sp+=t['effect']['modifier']
    return pr,dict(factory=fac,order=[t['id'] for t in done],effort={k:round(v,2) for k,v in cost.items()},food_needed=tot,one_table_hours=round(lab/3600,1),coins_back_from_100=round(back,1))
def deep(q,need,R):
    """is q still an ingredient, at any depth, of something else that is waiting"""
    def uses(k,seen):
        if k in seen or k not in R: return False
        seen.add(k); return any(z==q or uses(z,seen) for z in R[k]['inp'] if z!=k)
    return any(uses(z,set()) for z in need if z!=q)
