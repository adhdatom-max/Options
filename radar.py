"""Read-only local event radar. Headline matches are not verified causal links."""
import datetime as dt, json, re, sqlite3
from pathlib import Path
UTC=dt.timezone.utc

def radar(assets, source=None, now=None):
    source=Path(source or Path.home()/'.local/share/sol-ping-echo'); now=now or dt.datetime.now(UTC)
    events=[]; errors=[]; seen=set()
    for filename, query in [('institutional.db','SELECT title, first_seen, url, evidence FROM news ORDER BY first_seen DESC LIMIT 500'),('world_intel.db','SELECT title, issued, NULL, NULL FROM events ORDER BY issued DESC LIMIT 500')]:
        try:
            with sqlite3.connect((source/filename).resolve().as_uri()+'?mode=ro',uri=True,timeout=2) as db:
                rows=db.execute(query).fetchall()
        except sqlite3.Error as e:
            errors.append(filename+': '+str(e)); continue
        for title,stamp,url,evidence in rows:
            if not isinstance(title,str): continue
            try:
                t=dt.datetime.fromisoformat(str(stamp).replace('Z','+00:00'))
                if t.tzinfo is None or not dt.timedelta(0)<=now-t<=dt.timedelta(days=7): continue
            except ValueError: continue
            for a in assets:
                name=a.get('name') or a.get('id',''); aliases=[name]
                if a.get('id')=='solana': aliases+=['Solana']
                if not any(len(x)>=3 and re.search(r'(?<!\w)'+re.escape(x)+r'(?!\w)',title,re.I) for x in aliases): continue
                key=(title.casefold(),a.get('id'))
                if key in seen: continue
                seen.add(key)
                events.append(dict(title=title,observed=t.isoformat(),asset_id=a.get('id'),asset=name,source=filename,url=url if isinstance(url,str) and url.startswith(('https://','http://')) else None,evidence=str(evidence or 'Local discovery; underlying source not verified')[:300],direction='Unknown',scenario='Two-direction sensitivity',ready=a.get('status')=='ready'))
    events.sort(key=lambda e:e['observed'],reverse=True)
    return dict(events=events[:30],errors=errors,window_days=7,generated_at=now.isoformat())
