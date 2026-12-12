from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
import json,argparse,threading,hashlib
from urllib.parse import urlsplit
from cache import read,refresh
ROOT=Path(__file__).resolve().parent
class Handler(BaseHTTPRequestHandler):
 def do_GET(self):
  path=urlsplit(self.path).path
  if path=='/':
   self.send(200,(ROOT/'index.html').read_bytes(),'text/html; charset=utf-8');threading.Thread(target=refresh,daemon=True).start();return
  if path=='/solana-history':
   try:
    obj=json.loads((ROOT/'research'/'solana-history.json').read_text())
   except (OSError,ValueError):
    obj={'assets':[]}
   self.send(200,json.dumps(obj).encode(),'application/json');return
  snap=read('snapshot.json',{})
  if path in ('/data','/radar','/status'):
   if path=='/status':obj={'generated_at':snap.get('generated_at')}
   elif path=='/data':obj=snap.get('data',{'results':[]})
   else:
    obj=snap.get('radar',{'events':[],'errors':[]});notes=read('notes.json',{})
    for e in obj['events']:
     key=hashlib.sha256((e['asset_id']+'|'+e['title']).encode()).hexdigest();e['ai_note']=notes.get(key)
   self.send(200,json.dumps(obj).encode(),'application/json');return
  self.send(404,b'Not found','text/plain')
 def send(self,status,data,kind):
  self.send_response(status);self.send_header('Content-Type',kind);self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(data)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8788);a=p.parse_args();ThreadingHTTPServer(('172.17.0.1',a.port),Handler).serve_forever()
