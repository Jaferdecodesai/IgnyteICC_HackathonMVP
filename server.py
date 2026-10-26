"""Run: python3 server.py --port 8097. Binds loopback only."""
import argparse
import json
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from engine import Engine, WorkflowError

ROOT=Path(__file__).resolve().parent
engine=None

class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs): super().__init__(*args,directory=str(ROOT/'web'),**kwargs)
    def end_headers(self):
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Cache-Control','no-store')
        super().end_headers()
    def respond(self,value,status=200,download=False):
        data=json.dumps(value,ensure_ascii=False).encode()
        self.send_response(status); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Content-Length',str(len(data)))
        if download:self.send_header('Content-Disposition','attachment; filename="boundary-evidence.json"')
        self.end_headers();self.wfile.write(data)
    def do_GET(self):
        if self.headers.get('Host','').split(':')[0] not in ('localhost','127.0.0.1'):
            return self.respond({'error':'Loopback host required'},403)
        p=urlparse(self.path)
        try:
            if p.path=='/api/state': return self.respond(engine.state())
            if p.path=='/api/rank': return self.respond(engine.rank(float(parse_qs(p.query).get('weight',['70'])[0])))
            if p.path=='/api/export': return self.respond(engine.state(),download=True)
            if p.path.startswith('/api/public/story/'):
                result=engine.public_story(p.path.removeprefix('/api/public/story/'))
                return self.respond(result) if result else self.respond({'error':'Article unavailable'},404)
            if p.path.startswith('/api/'):return self.respond({'error':'Not found'},404)
            return super().do_GET()
        except (ValueError,WorkflowError) as e:return self.respond({'error':str(e)},400)
    def do_POST(self):
        if self.headers.get('Host','').split(':')[0] not in ('localhost','127.0.0.1'):
            return self.respond({'error':'Loopback host required'},403)
        # Avoid writes through cross-origin browser requests. Development server has no public auth.
        if self.headers.get('Origin') and self.headers['Origin'] != 'http://'+self.headers.get('Host',''):
            return self.respond({'error':'Cross-origin write rejected'},403)
        if self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.respond({'error':'JSON required'},415)
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0 < length <= 65536:return self.respond({'error':'Request too large or empty'},413)
            data=json.loads(self.rfile.read(length))
            if not isinstance(data,dict):raise WorkflowError('Expected a JSON object.')
            for key in ('athlete_id','story_id','language','action'):
                if key in data and (not isinstance(data[key],str) or len(data[key])>100): raise WorkflowError('Invalid '+key)
            path=urlparse(self.path).path
            if path=='/api/story':result=engine.generate(data.get('athlete_id'),data.get('language','en'))
            elif path=='/api/approve':result=engine.approve(data.get('story_id'))
            elif path=='/api/consent':result=engine.consent(data.get('athlete_id'),data.get('consent'))
            elif path=='/api/event':result=engine.fan_action(data.get('story_id'),data.get('action'))
            elif path=='/api/reset':result=engine.reset()
            elif path=='/api/import':result=engine.import_dataset(data.get('athletes'))
            else:return self.respond({'error':'Not found'},404)
            return self.respond(result)
        except (ValueError,WorkflowError) as e:return self.respond({'error':str(e)},400)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=8097);parser.add_argument('--db',default=str(ROOT/'boundary.sqlite3'));args=parser.parse_args()
    engine=Engine(args.db)
    server=ThreadingHTTPServer(('127.0.0.1',args.port),Handler)
    print(f'Boundary: http://127.0.0.1:{args.port}',flush=True)
    server.serve_forever()
