"""Research contracts, independent of the breadth-first unlock order in check.py."""
from collections import Counter
from functools import lru_cache

def audit(d):
    from check import RAW
    ts={t['id']:t for t in d['techs']}
    recipes={r['id']:r for r in d['recipes']}
    machines=d['machines']
    locked={g for t in ts.values() for g in t['gives']}
    assert len(ts)==len(d['techs'])
    @lru_cache(None)
    def prior(k,trail=()):
        assert k not in trail, trail+(k,)
        return set().union(*(prior(q,trail+(k,))|{q} for q in ts[k]['req']))
    def supplies(studied):
        available=set(recipes)-locked
        for k in studied: available.update(ts[k]['gives'])
        have=set(RAW)-{'spring-water'}
        works=set()
        while True:
            n=len(have)
            if 'spring-pump' in have: have.add('spring-water')
            cats={'crafting'}
            for m in have.intersection(machines): cats.update(machines[m].get('cats',[]))
            for k in available:
                r=recipes[k]
                if r['at'] in cats and have.issuperset(r['inp']):
                    have.update(r['out'])
                    works.add(k)
            if len(have)==n: return have,works
    end='the-grand-banquet'
    needed=prior(end)|{end}
    packs=Counter()
    optional=Counter()
    service=Counter()
    for row in d['feast']['sittings']:
        for item,n in row['inp'].items(): service[item]+=row['courses']*n
    research={k for t in ts.values() for k in t['packs']}
    preview={}
    for k,t in ts.items():
        prev=prior(k)
        have,_=supplies(prev)
        want=set(t['packs'])
        if 'trigger' in t: want.add(t['trigger'][0])
        elif t['packs']: want.add('tasting-table')
        assert not want-have,(k,want-have)
        assert len(t['packs'])==len(set(t['packs']))<=9,k
        after,works=supplies(prev|{k})
        assert not set(t['gives'])-works,(k,set(t['gives'])-works)
        if k==end: assert after.issuperset(service)
        # Only edible research lines can be shown as packs. Check every input
        # of each new recipe, plus the full menu when unlocking the table.
        upcoming={n for g in t['gives'] for n in recipes[g]['inp']}
        if k==end: upcoming.update(service)
        upcoming &= research
        seen=set(t['packs'])
        for q in t['req']: seen.update(ts[q]['packs'])
        assert not upcoming-seen,(k,upcoming-seen)
        preview[k]=sorted(upcoming)
        if not t.get('infinite'):
            for p in t['packs']: (packs if k in needed else optional)[p]+=t['count']
    for n,v in d['items'].items():
        if v['group'] not in ('course','drink'): continue
        assert n in research or n in service or any(n in r['inp'] for r in recipes.values()),n
        if n in service and v['group']=='drink':
            assert n in preview[end],n
            assert [g[2] for g in d['goals'] if g[1]==n][-1]==packs[n]+service[n],n
        assert d['report']['food_needed'][n]==packs[n]+optional[n]+service[n]
    return dict(required=sorted(needed),packs=dict(packs),extra=dict(optional),service=dict(service),preview=preview)

def table(d):
    a=d['report']['tasting']
    title={t['id']:t['name'] for t in d['techs']}
    def names(ids): return ', '.join(d['items'][k]['name'] for k in ids) or '—'
    o=['','## Research line check','',
       'Every research is checked using just its ancestors, the starting recipes and harvestable resources. New research foods and drinks used in recipes or at service must appear here or one step back. Parts, ordinary ingredients and fluids cannot go in a tasting table. Their availability is checked with the same recipe graph. Selling and importing are optional outlets.',
       '', '| Research | Route | Tasting or discovery | Direct prerequisites | Research items needed by new recipes or service |',
       '|---|---|---|---|---|']
    for t in d['techs']:
        k=t['id']
        cost=(str(t['trigger'][1])+' '+names([t['trigger'][0]])) if t.get('trigger') else names(t['packs'])
        o.append(f"| {t['name']} | {'Main' if k in a['required'] else 'Extra'} | {cost} | {', '.join(title[r] for r in t['req']) or '—'} | {names(a['preview'][k])} |")
    o+=['','### What to make','',
        'Quantities assume no productivity bonus, sales, drinking or repeatable research. The stock grid tracks the service column alone. A completed technology on an existing farm costs nothing again.','',
        '| Line | Required research | Service | Combined | Other finite research |','|---|---:|---:|---:|---:|']
    for n,v in d['items'].items():
        if v['group'] not in ('course','drink'): continue
        x,y=a['packs'].get(n,0),a['service'].get(n,0)
        o.append(f"| {v['name']} | {x} | {y} | {x+y} | {a['extra'].get(n,0)} |")
    return '\n'.join(o)+'\n'
