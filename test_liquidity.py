import unittest
from liquidity import summarize,collect
class Liquidity(unittest.TestCase):
    def test_pool(self):
        row={'attributes':{'address':'pool','reserve_in_usd':'123','volume_usd':{'h24':'45'}}}
        r=summarize({'data':[row,row]},'mint')
        self.assertEqual(len(r['pools']),1)
        self.assertEqual(r['pools'][0]['reserve_usd'],123)
    def test_missing(self):
        self.assertEqual(summarize({'data':[]},'mint')['status'],'no_pools_returned')
    def test_bound(self):
        calls=[]
        def get(path,**kw):
            calls.append(path);return {'data':[]}
        collect([{'id':str(i),'mint':'So11111111111111111111111111111111111111112'} for i in range(12)],get)
        self.assertEqual(len(calls),10)
    def test_invalid(self):
        self.assertEqual(collect([{'id':'x','mint':'bad'}],lambda *a,**k: self.fail()),{})
