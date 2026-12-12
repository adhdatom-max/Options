import datetime as dt, json, pathlib, time, urllib.request, urllib.parse, urllib.error, os, math
from discover import daily, profile, save
ROOT=pathlib.Path(__file__).resolve().parent/'research'
END=dt.datetime(2027,1,1,tzinfo=dt.timezone.utc)
count=0
class Stop(Exception): pass
def get(path,**params):
 global count
 if dt.datetime.now(dt.timezone.utc)>=END or count>=25: raise Stop('Expiry or 25-request run limit reached')
 key=os.getenv('COINGECKO_API_KEY') or os.getenv('CG_PRO_API_KEY')
 if not key:
  for line in (pathlib.Path.home()/'.local/share/sol-ping-echo/coingecko.env').read_text().splitlines():
   if line.startswith('COINGECKO_API_KEY='): key=line.split('=',1)[1].strip().strip('\"\'')
 if not key: raise Stop('No key configured')
 count+=1
 try:
  with urllib.request.urlopen(urllib.request.Request('https://pro-api.coingecko.com/api/v3'+path+'?'+urllib.parse.urlencode(params),headers={'x-cg-pro-api-key':key}),timeout=45) as r:return json.load(r)
 except urllib.error.HTTPError as e:
  if e.code in (401,402,403,429):raise Stop(f'HTTP {e.code}; stopped without retry') from None
  raise

def main():
 registry=json.loads((ROOT/'registry.json').read_text()); assets=registry['assets']; status=json.loads((ROOT/'status.json').read_text()); results={a['id']:a for a in status['results']}; archive=ROOT/'full_history';archive.mkdir(exist_ok=True)
 try:
  if not any(a.get('symbol','').lower()=='ore' or a['name'].lower()=='ore' for a in assets):
   coins=get('/coins/list',include_platform='true'); matches=[c for c in coins if c['symbol'].lower()=='ore' and c['name'].lower()=='ore' and c.get('platforms',{}).get('solana')]
   if len(matches)==1:
    c=matches[0];assets.append({'id':c['id'],'name':c['name'],'mint':c['platforms']['solana'],'symbol':'ore','categories':[],'classification':'synthetic_research_underlying'});save(ROOT/'registry.json',registry)
   else: print('ORE unresolved; matching IDs:',[c['id'] for c in matches],flush=True)
  for a in assets:
   ident=a['id']; path=archive/(ident+'.json')
   try:
    if path.exists(): data=json.loads(path.read_text())
    else:
     data=get('/coins/'+urllib.parse.quote(ident,safe='')+'/market_chart',vs_currency='usd',days='max',interval='daily'); rows=daily(data,int(time.time()))
     if not rows: raise ValueError('No valid daily prices')
     save(path,data)
    rows=daily(data,int(time.time())); old=ROOT/(ident+'.json'); combined=dict(rows)
    if old.exists():combined.update(dict(daily(json.loads(old.read_text()),int(time.time()))))
    rows=sorted(combined.items()); p=profile(rows); p.setdefault('as_of',dt.datetime.fromtimestamp(rows[-1][0],dt.timezone.utc).isoformat()); results[ident]={**a,'daily_points':len(rows),'history_start':dt.datetime.fromtimestamp(rows[0][0],dt.timezone.utc).isoformat(),**p}; print(ident,len(rows),p['status'],flush=True)
    status['results']=list(results.values());save(ROOT/'status.json',status)
   except Stop:raise
   except Exception as e:print(ident,'retained previous data:',type(e).__name__,flush=True)
 except Stop as e:print(e,flush=True)
 print('Requests attempted:',count,flush=True)
if __name__=='__main__':main()
