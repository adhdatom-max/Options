import unittest,tempfile,json,os
from pathlib import Path
from unittest.mock import patch
import serve

class CacheTest(unittest.TestCase):
 def test_reuse_and_atomic_replacement(self):
  with tempfile.TemporaryDirectory() as tmp,patch.object(serve,'ROOT',Path(tmp)):
   root=Path(tmp)/'cache'
   root.mkdir()
   def publish(name,value):
    (root/'tmp').write_text(json.dumps(value))
    os.replace(root/'tmp',root/name)
   def read(name,default):
    file=root/name
    return json.loads(file.read_text()) if file.exists() else default
   serve._responses.clear()
   with patch.object(serve,'read',side_effect=read) as r:
    for n in [1,2]:
     publish('snapshot.json',{'generated_at':n,'data':{'results':[n]},'radar':{'events':[{'asset_id':'a','title':'b'}]}})
     r.reset_mock()
     for _ in range(100):
      self.assertEqual(json.loads(serve.response_bytes('/data')),{'results':[n]})
     self.assertEqual(r.call_count,1)
     self.assertEqual(json.loads(serve.response_bytes('/status'))['generated_at'],n)
    self.assertIsNone(json.loads(serve.response_bytes('/radar'))['events'][0]['ai_note'])
    publish('notes.json',{serve.hashlib.sha256(b'a|b').hexdigest():'fixture'})
    self.assertEqual(json.loads(serve.response_bytes('/radar'))['events'][0]['ai_note'],'fixture')
    (root/'snapshot.json').unlink()
    self.assertEqual(json.loads(serve.response_bytes('/data')),{'results':[]})
   serve._responses.clear()
