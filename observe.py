"""Import timestamped, normalized observations from read-only upstream exports."""
import argparse,json,sqlite3,datetime,math
from engine import cost,settlement,volatility
UTC=datetime.timezone.utc
DAY=86400
STRATEGIES=('call','put','straddle','strangle')
def stamp(s):
    d=datetime.datetime.fromisoformat(s.replace('Z','+00:00'))
    if d.tzinfo is None:raise ValueError('Timestamp must include timezone')
    return int(d.timestamp())
def connect(path):
    db=sqlite3.connect(path)
    db.execute('''CREATE TABLE IF NOT EXISTS observations(event_id TEXT,mint TEXT,event_type TEXT,entry INTEGER,expiry INTEGER,strategy TEXT,spot REAL,vol REAL,premium REAL,fee REAL,exit REAL,pnl REAL,PRIMARY KEY(event_id,mint,entry,expiry,strategy))''')
    return db

def ingest(db,data):
    now=int(datetime.datetime.now(UTC).timestamp())
    for a in data['assets']:
        mint=a['mint']; bars={}
        for b in a['daily_closes']:
            t=stamp(b['closed_at']); p=float(b['close'])
            if t<=now and t%DAY==0 and math.isfinite(p) and p>0:bars[t]=p
        for e in a['events']:
            seen=stamp(e['observed_at']); entry=((seen+DAY-1)//DAY)*DAY
            if entry>now or any(entry-i*DAY not in bars for i in range(31)):continue
            s=bars[entry]; v=volatility([bars[entry-i*DAY] for i in range(30,-1,-1)])
            if v<=0:continue
            for days in (7,14,30):
                expiry=entry+days*DAY
                for strategy in STRATEGIES:
                    p=cost(strategy,s,days,v)
                    if p<=s*1e-8:continue
                    fee=p*.02 # illustrative total premium-based cost, not observed fees
                    db.execute('INSERT OR IGNORE INTO observations VALUES(?,?,?,?,?,?,?,?,?,?,NULL,NULL)',(e['id'],mint,e['type'],entry,expiry,strategy,s,v,p,fee))
        for eid,entry,expiry,strategy,s,p,fee in db.execute('SELECT event_id,entry,expiry,strategy,spot,premium,fee FROM observations WHERE mint=? AND exit IS NULL',(mint,)).fetchall():
            if expiry in bars:
                end=bars[expiry]; pnl=(settlement(strategy,s,end)-p-fee)/(p+fee)
                db.execute('UPDATE observations SET exit=?,pnl=? WHERE event_id=? AND mint=? AND entry=? AND expiry=? AND strategy=?',(end,pnl,eid,mint,entry,expiry,strategy))
    db.commit()

def main():
    p=argparse.ArgumentParser();p.add_argument('--db',default='options.sqlite3');p.add_argument('--input');a=p.parse_args()
    with connect(a.db) as db:
        if a.input:
            with open(a.input) as f:ingest(db,json.load(f))
        print('Observations:',db.execute('SELECT count(*) FROM observations').fetchone()[0])
        print('Settled:',db.execute('SELECT count(pnl) FROM observations').fetchone()[0])
        for row in db.execute('SELECT event_type,strategy,(expiry-entry)/86400,count(pnl),avg(pnl) FROM observations WHERE pnl IS NOT NULL GROUP BY 1,2,3'):print(row)
if __name__=='__main__':main()
