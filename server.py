import json, sqlite3, os, secrets, webbrowser, threading, uuid
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from datetime import datetime
ROOT=Path(__file__).resolve().parent
DATA=Path(os.getenv('LOCALAPPDATA',str(Path.home()/'.local/share')))/'TEIS-Web'; DATA.mkdir(parents=True,exist_ok=True)
DB=DATA/'examinations.sqlite3'; TOKEN=secrets.token_urlsafe(32); PORT=8765

def db():
 c=sqlite3.connect(DB); c.execute('create table if not exists state (id integer primary key, body text not null)'); return c

def validate(s):
 if not isinstance(s,dict) or s.get('version')!=1 or not isinstance(s.get('cases'),list) or not isinstance(s.get('judgments'),list): raise ValueError('Invalid backup structure')
 for c in s['cases']:
  if not isinstance(c,dict) or not isinstance(c.get('id'),str) or not isinstance(c.get('evidence'),list) or not isinstance(c.get('grounds'),list): raise ValueError('Invalid case')
  for e in c['evidence']:
   if not isinstance(e,dict) or e.get('source') not in ('NIPO','WIPO','Google') or not isinstance(e.get('id'),str): raise ValueError('Invalid evidence')
 return s

def load():
 with db() as c:
  r=c.execute('select body from state where id=1').fetchone(); return json.loads(r[0]) if r else {'version':1,'cases':[],'judgments':[]}
def save(s):
 validate(s)
 with db() as c: c.execute('insert or replace into state values(1,?)',(json.dumps(s,ensure_ascii=False),))
class Handler(BaseHTTPRequestHandler):
 def reply(self,body,typ='application/json',status=200):
  if not isinstance(body,bytes): body=json.dumps(body).encode()
  self.send_response(status); self.send_header('Content-Type',typ); self.send_header('Content-Length',str(len(body))); self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'"); self.end_headers(); self.wfile.write(body)
 def allowed(self): return self.headers.get('Host')==f'127.0.0.1:{PORT}'
 def do_GET(self):
  if not self.allowed(): return self.reply({'error':'Invalid host'},status=403)
  if self.path=='/api/state':
   if self.headers.get('X-TEIS-Token')!=TOKEN:return self.reply({'error':'Unauthorized'},status=403)
   return self.reply(load())
  if self.path=='/': return self.reply((ROOT/'index.html').read_text().replace('__TOKEN__',TOKEN).encode(),'text/html; charset=utf-8')
  if self.path in ('/app.js','/smart.js','/nipo-direct.js','/simple.js','/style.css'):return self.reply((ROOT/self.path[1:]).read_bytes(),'text/javascript' if self.path.endswith('.js') else 'text/css')
  self.reply({'error':'Not found'},status=404)
 def do_POST(self):
  if not self.allowed() or self.headers.get('Origin')!=f'http://127.0.0.1:{PORT}' or self.headers.get('X-TEIS-Token')!=TOKEN:return self.reply({'error':'Unauthorized'},status=403)
  try:
   if self.path not in ('/api/state','/api/pdf','/api/word'):raise ValueError('Unknown endpoint')
   n=int(self.headers.get('Content-Length','0'))
   if not 0<n<=20_000_000:raise ValueError('Invalid request size')
   body=self.rfile.read(n)
   if self.path=='/api/word':
    from word_import import extract_word
    return self.reply(extract_word(body))
   if self.path=='/api/pdf':
    from pdf_import import extract
    return self.reply(extract(body))
   save(json.loads(body)); self.reply({'ok':True})
  except Exception as e:self.reply({'error':str(e)},status=400)
if __name__=='__main__':
 server=ThreadingHTTPServer(('127.0.0.1',PORT),Handler); print(f'TEIS running at http://127.0.0.1:{PORT}\nData: {DATA}\nKeep this window open. Ctrl+C to stop.'); threading.Timer(.6,lambda:webbrowser.open(f'http://127.0.0.1:{PORT}')).start(); server.serve_forever()
