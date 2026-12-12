"""Paid CoinGecko discovery and daily history; no execution."""
import argparse, datetime as dt, json, math, os, pathlib, re, time, urllib.request, urllib.parse, urllib.error
from engine import volatility, cost
UTC=dt.timezone.utc
DAY=86400
SOL='So11111111111111111111111111111111111111112'
ROOT=pathlib.Path(__file__).resolve().parent

def api(path, **params):
    key=os.getenv('COINGECKO_API_KEY') or os.getenv('CG_PRO_API_KEY')
    if not key:
        for line in (pathlib.Path.home()/'.local/share/sol-ping-echo/coingecko.env').read_text().splitlines():
            if line.startswith('COINGECKO_API_KEY='): key=line.split('=',1)[1].strip().strip('\"\'')
    if not key: raise RuntimeError('Paid CoinGecko key not configured')
    url='https://pro-api.coingecko.com/api/v3'+path+'?'+urllib.parse.urlencode(params)
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={'x-cg-pro-api-key':key,'accept':'application/json'}),timeout=45) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code==429 and attempt<2: time.sleep(30*(attempt+1)); continue
            raise RuntimeError(f'CoinGecko HTTP {e.code} for {path}') from None

def discover(get=api):
    coins=get('/coins/list',include_platform='true')
    categories=get('/coins/categories/list')
    selected=[c for c in categories if re.search(r'\b(options?|derivatives?)\b',c['name'],re.I)]
    matches={}; errors=[]
    for c in selected:
        for page in range(1,101):
            try: rows=get('/coins/markets',vs_currency='usd',category=c['category_id'],per_page=250,page=page)
            except Exception as e: errors.append({'category':c['category_id'],'error':str(e)});break
            for row in rows: matches.setdefault(row['id'],[]).append(c['name'])
            if len(rows)<250:break
        else: errors.append({'category':c['category_id'],'error':'pagination cap reached'})
    assets=[{'id':'solana','name':'Solana','mint':SOL,'categories':[],'classification':'synthetic_research_underlying'}]
    for c in coins:
        mint=(c.get('platforms') or {}).get('solana')
        if c['id'] in matches and mint and c['id']!='solana':
            assets.append({'id':c['id'],'name':c['name'],'mint':mint,'categories':sorted(set(matches[c['id']])),'classification':'protocol_category_candidate_unverified'})
    return assets,selected,errors

def daily(payload,now):
    out={}
    for ms,p in payload['prices']:
        t=int(ms)//1000
        if ms%86400000==0 and t<=now and math.isfinite(p) and p>0:out[t]=p
    return sorted(out.items())

def profile(rows):
    if len(rows)<31 or any(b[0]-a[0]!=DAY for a,b in zip(rows[-31:],rows[-30:])):return {'status':'insufficient_consecutive_history'}
    s=rows[-1][1];v=volatility([p for _,p in rows[-31:]])
    return {'status':'ready','spot_usd':s,'annualized_realized_volatility':v,'as_of':dt.datetime.fromtimestamp(rows[-1][0],UTC).isoformat(),'model_premiums_usd':{str(d):{k:cost(k,s,d,v) for k in ('call','put','straddle','strangle')} for d in (7,14,30)}}

def save(path,data):
    tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(data,indent=2));tmp.replace(path)

def main():
    p=argparse.ArgumentParser();p.add_argument('--discover-only',action='store_true');a=p.parse_args()
    dest=ROOT/'research';dest.mkdir(exist_ok=True)
    assets,categories,errors=discover();print('Discovered:',len(assets),'including SOL; category errors:',len(errors),flush=True)
    save(dest/'registry.json',{'assets':assets,'categories':categories,'errors':errors,'live_options_markets_verified':False})
    if a.discover_only:return
    now=int(time.time());results=[]
    for asset in assets:
        try:
            data=api('/coins/'+urllib.parse.quote(asset['id'],safe='')+'/market_chart',vs_currency='usd',days=180)
            rows=daily(data,now);save(dest/(asset['id']+'.json'),data)
            result={**asset,'daily_points':len(rows),**profile(rows)}
        except Exception as e:result={**asset,'status':'error','error':str(e)}
        results.append(result);print(asset['id'],result['status'],result.get('daily_points',''),flush=True)
        save(dest/'status.json',{'as_of':dt.datetime.now(UTC).isoformat(),'results':results,'discovery_errors':errors,'pricing':'synthetic model, not executable quotes'})
if __name__=='__main__':main()
