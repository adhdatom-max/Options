import unittest
from discover import discover,daily,profile,DAY
class Discovery(unittest.TestCase):
 def test_discover(self):
  def get(path,**kw):
   if path=='/coins/list':return [{'id':'x','name':'X','platforms':{'solana':'mint'}},{'id':'y','name':'Y','platforms':{'ethereum':'address'}}]
   if path=='/coins/categories/list':return [{'category_id':'options','name':'Options'}]
   return [{'id':'x'},{'id':'y'}]
  a,c,e=discover(get);self.assertEqual([x['id'] for x in a],['solana','x']);self.assertFalse(e)
 def test_daily(self):
  self.assertEqual(daily({'prices':[[0,1],[1000,2],[DAY*1000,3]]},DAY),[(0,1),(DAY,3)])
 def test_profile(self):
  self.assertEqual(profile([(i*DAY,100+i) for i in range(31)])['status'],'ready')
 def test_gap(self):
  self.assertNotEqual(profile([(i*DAY*2,100+i) for i in range(31)])['status'],'ready')
