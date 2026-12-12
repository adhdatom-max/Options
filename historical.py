"""Offline historical windows; no network or writes to research data."""
import json,time,statistics,math
from pathlib import Path
from discover import daily,profile,DAY
from engine import cost,settlement,volatility

def analyze(rows):
 bars=dict(rows); result={}; run=0; previous=None; runs={}
 for t in sorted(bars):
  run=run+1 if previous is not None and t-previous==DAY else 1
  runs[t]=run;previous=t
 for d in (7,14,30):
  moves=[]; models={k:[] for k in ('call','put','straddle','strangle')}
  for t,s in sorted(bars.items()):
   end=t+d*DAY
   if runs.get(end,0)<d+1:continue
   e=bars[end];moves.append(e/s-1)
   if runs[t]<31:continue
   v=volatility([bars[t-i*DAY] for i in range(30,-1,-1)])
   for k,vals in models.items():
    p=cost(k,s,d,v)
    if p>s*1e-8:vals.append(settlement(k,s,e)/p-1)
  result[str(d)]={'moves':moves,'models':{k:{'n':len(v),'profitable':sum(x>1e-10 for x in v),'median_return':statistics.median(v) if v else None} for k,v in models.items()}}
 return result,run

def enrich(root, status):
 now=int(time.time())
 for a in status.get('results',[]):
  ident=a['id']; bars={}
  for path in (root/'full_history'/(ident+'.json'),root/(ident+'.json')):
   try:bars.update(daily(json.loads(path.read_text()),now))
   except (OSError,ValueError,KeyError,TypeError):continue
  if not bars:continue
  rows=sorted(bars.items()); hist,run=analyze(rows)
  a.update(profile(rows));
  if a['status']!='ready':
   for i in range(len(rows)-1,29,-1):
    fallback=profile(rows[:i+1])
    if fallback['status']=='ready':
     a.update(fallback);a['volatility_as_of']=fallback['as_of'];a['historical_fallback']=True;break
  a['daily_points']=len(rows);a['consecutive_days']=run;a['historical']=hist
 return status
