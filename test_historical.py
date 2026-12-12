import unittest
from historical import analyze,DAY
class Tests(unittest.TestCase):
 def test_windows(self):
  h,r=analyze([(i*DAY,100+i+(-1)**i) for i in range(60)])
  self.assertEqual(r,60);self.assertEqual(len(h['7']['moves']),53);self.assertEqual(h['7']['models']['straddle']['n'],23)
 def test_gap(self):
  h,r=analyze([(i*DAY,100+i) for i in range(20) if i!=10]);self.assertEqual(r,9);self.assertEqual(len(h['7']['moves']),5)
