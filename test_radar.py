import unittest,tempfile,sqlite3,datetime as dt
from pathlib import Path
from radar import radar
class Tests(unittest.TestCase):
 def test_matching(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp); now=dt.datetime(2026,12,11,tzinfo=dt.timezone.utc)
   with sqlite3.connect(p/'institutional.db') as db:
    db.execute('create table news(title,first_seen,url,evidence)')
    db.executemany('insert into news values(?,?,?,?)',[(t,s,None,None) for t,s in [('Solana event',now.isoformat()),('Solana future',(now+dt.timedelta(days=1)).isoformat()),('Solana old',(now-dt.timedelta(days=8)).isoformat()),('Unrelated',now.isoformat())]])
   result=radar([dict(id='solana',name='Solana',status='ready')],p,now)
   self.assertEqual(len(result['events']),1);self.assertEqual(result['events'][0]['direction'],'Unknown');self.assertTrue(result['errors'])
 def test_missing(self):
  with tempfile.TemporaryDirectory() as p:
   self.assertEqual(radar([],p)['events'],[]);self.assertEqual(len(radar([],p)['errors']),2)
if __name__=='__main__':unittest.main()
