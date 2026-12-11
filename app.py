"""Local-only HTTP server: static assets, validated JSON requests, source snapshots."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import argparse,json,webbrowser,urllib.request,math
from datetime import datetime,timezone
import ports, actual_data, live_data, engine
ROOT=Path(__file__).resolve().parent
class Handler(BaseHTTPRequestHandler):
    def send(self,code,body,ctype):
        self.send_response(code); self.send_header('Content-Type',ctype); self.send_header('Content-Length',str(len(body))); self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.end_headers(); self.wfile.write(body)
    def reply(self,d,code=200): self.send(code,json.dumps(d,allow_nan=False).encode(),'application/json; charset=utf-8')
    def do_GET(self):
        files={'/':('index.html','text/html'),'/style.css':('style.css','text/css'),'/app.js':('app.js','text/javascript'),'/logo.svg':('logo.svg','image/svg+xml'),'/logo.png':('logo.png','image/png'),'/intro.js':('intro.js','text/javascript')}
        if self.path in files:
            f,t=files[self.path]; return self.send(200,(ROOT/'static'/f).read_bytes(),t)
        try:
            if self.path=='/api/ports': return self.reply({'ports':[{'id':i,'name':n,'state':s} for i,n,s in ports.PORTS],'source':ports.SOURCE})
            if self.path=='/api/references': return self.reply(actual_data.references())
            if self.path=='/api/fx':
                try:
                    with urllib.request.urlopen('https://api.frankfurter.dev/v1/latest?base=USD&symbols=INR',timeout=8) as r: d=json.load(r)
                    rate=float(d['rates']['INR']); date=str(d['date']); datetime.strptime(date,'%Y-%m-%d')
                    if not math.isfinite(rate) or not 0<rate<1000: raise ValueError('Bad rate')
                    return self.reply({'rate':rate,'date':date,'source':'Frankfurter reference rate','fetched_at':datetime.now(timezone.utc).isoformat()})
                except Exception: return self.reply({'error':'FX unavailable; display USD or enter a dated reference rate in Settings.'},503)
            return self.reply({'error':'Not found'},404)
        except Exception: return self.reply({'error':'Unable to read source data.'},500)
    def do_POST(self):
        try:
            if self.headers.get('Origin') not in (None,f'http://localhost:{self.server.server_port}',f'http://127.0.0.1:{self.server.server_port}'): return self.reply({'error':'Origin denied'},403)
            if not self.headers.get('Content-Type','').startswith('application/json'): return self.reply({'error':'JSON required'},415)
            n=int(self.headers.get('Content-Length',0));
            if not 0<n<=100000: raise ValueError('Invalid request size.')
            p=json.loads(self.rfile.read(n));
            if not isinstance(p,dict): raise ValueError('JSON object required.')
            if self.path=='/api/traffic': return self.reply(actual_data.traffic(p.get('port')))
            if self.path=='/api/marine':
                try: return self.reply(live_data.marine(p.get('port')))
                except Exception: return self.reply({'error':'Live marine forecast unavailable. Saved forecast shown separately.'},503)
            if self.path=='/api/screen': return self.reply(engine.screen(p))
            if self.path=='/api/voyage': return self.reply(engine.voyage_cost(p))
            if self.path=='/api/plan': return self.reply(engine.compare(p))
            if self.path=='/api/delay': return self.reply(engine.delay_cost(p))
            return self.reply({'error':'Not found'},404)
        except (ValueError,TypeError,KeyError) as ex: return self.reply({'error':str(ex)},400)
        except Exception: return self.reply({'error':'Request could not be processed.'},500)
if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--port',type=int,default=8765); parser.add_argument('--no-browser',action='store_true'); a=parser.parse_args(); server=ThreadingHTTPServer(('127.0.0.1',a.port),Handler); url=f'http://127.0.0.1:{a.port}'; print('NaviFreight AI:',url,flush=True)
    if not a.no_browser: webbrowser.open(url)
    try: server.serve_forever()
    except KeyboardInterrupt: server.server_close()
