import unittest,tempfile,os,datetime
from engine import *
from observe import connect,ingest
class Tests(unittest.TestCase):
 def test_parity(self):self.assertAlmostEqual(premium('call',100,110,30,.6)-premium('put',100,110,30,.6),-10,places=9)
 def test_reference(self):self.assertAlmostEqual(premium('call',100,100,365,.2),7.965567,places=5)
 def test_zero(self):self.assertEqual(premium('put',90,100,30,0),10)
 def test_straddle(self):self.assertEqual(settlement('straddle',100,80),20)
 def test_vol(self):self.assertAlmostEqual(volatility([100]*31),0)
 def test_ingest(self):
  start=datetime.datetime(2025,1,1,tzinfo=datetime.timezone.utc)
  ts=lambda i:(start+datetime.timedelta(days=i)).isoformat()
  data={'assets':[{'mint':'synthetic-test','daily_closes':[{'closed_at':ts(i),'close':100+i+(-1)**i} for i in range(80)],'events':[{'id':'test','type':'test','observed_at':ts(35)}]}]}
  with connect(':memory:') as db:
   ingest(db,data);ingest(db,data)
   self.assertEqual(db.execute('SELECT count(*),count(pnl) FROM observations').fetchone(),(12,12))
if __name__=='__main__':unittest.main()
