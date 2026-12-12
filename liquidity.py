"""Bounded CoinGecko Solana on-chain pool research; no execution."""
import json, math, re, datetime as dt
from discover import api
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def number(value):
    try:
        n=float(value)
        return n if math.isfinite(n) and n>=0 else None
    except (ValueError,TypeError):
        return None

def summarize(payload,mint):
    pools=[]; seen=set()
    for row in payload.get('data',[]):
        a=row.get('attributes',{}); address=a.get('address')
        if not address or address in seen: continue
        seen.add(address)
        pools.append({'address':address,'name':a.get('name'),'reserve_usd':number(a.get('reserve_in_usd')),'volume_24h_usd':number((a.get('volume_usd') or {}).get('h24'))})
    return {'mint':mint,'status':'ready' if pools else 'no_pools_returned','pools':pools,'as_of':dt.datetime.now(dt.timezone.utc).isoformat()}

def collect(assets,get=api,limit=10):
    out={}
    for a in assets[:limit]:
        mint=a.get('mint','')
        if not re.fullmatch(r'[1-9A-HJ-NP-Za-km-z]{32,44}',mint): continue
        try: out[a['id']]=summarize(get('/onchain/networks/solana/tokens/'+mint+'/pools',page=1),mint)
        except Exception: out[a['id']]={'status':'unavailable','mint':mint}
    return out

if __name__=='__main__':
    from discover import save
    root=ROOT/'research'
    assets=json.loads((root/'registry.json').read_text())['assets']
    save(root/'liquidity.json',collect(assets))
