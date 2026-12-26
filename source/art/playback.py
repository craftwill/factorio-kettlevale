"""Machine periods are authored in one place, alongside the runtime prototypes."""
from decimal import Decimal, ROUND_CEILING
from functools import lru_cache
from pathlib import Path
import re

MACHINES = Path(__file__).resolve().parents[2]/'mod/kettlevale/prototypes/machines.lua'

@lru_cache
def periods():
    text=MACHINES.read_text(encoding='utf8').split('local X = {',1)[1].split('ft.machine_info',1)[0]
    # Match one literal machine table, allowing its nested coordinates and sound list.
    rows=re.finditer(r'(?:\[")?([a-z][a-z0-9-]*)(?:"\])?\s*=\s*\{((?:[^{}]|\{[^{}]*\})*)\}', text)
    turns={}
    for row in rows:
        name,properties=row.groups()
        seconds=re.search(r'\bturn\s*=\s*([.0-9]+)',properties)
        if not seconds or name in turns:
            raise ValueError('Missing or repeated cycle duration for '+name)
        turns[name]=Decimal(seconds[1])
    if not turns or turns['gatherer']!=Decimal('3.2'):
        raise ValueError('Check gatherer cycle in machines.lua')
    return turns

def frame_count(name):
    """Keep every fast machine at 48, including engines. Give slower ones 15 poses/s."""
    return max(48,int((periods()[name]*15).to_integral_value(rounding=ROUND_CEILING)))

def preview_times(name,count):
    """Evenly sample the cycle. Spread integer millisecond rounding over the loop."""
    total=int(periods()[name]*1000)
    stops=[round(i*total/count) for i in range(count+1)]
    return [b-a for a,b in zip(stops,stops[1:])]
