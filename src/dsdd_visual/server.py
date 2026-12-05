"""Loopback-only HTTP service with explicit origin and route checks."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import json
STATIC=Path(__file__).with_name('static')
class Server(ThreadingHTTPServer):
    daemon_threads=True
    def __init__(self,port,cycle):self.cycle=cycle;super().__init__(('127.0.0.1',port),Handler)
class Handler(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def setup(self):super().setup();self.connection.settimeout(10)
    def log_message(self,*args):pass
    def end_headers(self):
        self.send_header('Content-Security-Policy',"default-src 'self'");self.send_header('X-Content-Type-Options','nosniff');self.send_header('Cache-Control','no-store');self.send_header('Referrer-Policy','no-referrer');super().end_headers()
    def reply(self,status,body,content_type='text/plain; charset=utf-8',extra=None):
        self.send_response(status);self.send_header('Content-Type',content_type);self.send_header('Content-Length',str(len(body)))
        for k,v in (extra or {}).items():self.send_header(k,v)
        self.end_headers()
        if self.command!='HEAD':self.wfile.write(body)
    def allowed(self):
        port=self.server.server_address[1];allowed={f'127.0.0.1:{port}',f'localhost:{port}'};host=self.headers.get('Host');origin=self.headers.get('Origin');fetch=self.headers.get('Sec-Fetch-Site')
        return len(self.headers.get_all('Host',[]))==1 and len(self.headers.get_all('Origin',[]))<=1 and host in allowed and ((origin in {'http://'+h for h in allowed}) if origin is not None else fetch in (None,'same-origin','none'))
    def do_GET(self):
        if not self.allowed():self.reply(403,b'Forbidden');return
        if self.path=='/api/snapshot':self.reply(200,self.server.cycle.current(),'application/json; charset=utf-8');return
        if self.path=='/api/refresh':self.reply(200,json.dumps(self.server.cycle.refresh()).encode(),'application/json; charset=utf-8');return
        routes={'/':('index.html','text/html; charset=utf-8'),'/static/app.css':('app.css','text/css; charset=utf-8'),'/static/model.js':('model.js','text/javascript; charset=utf-8'),'/static/render.js':('render.js','text/javascript; charset=utf-8'),'/static/status.js':('status.js','text/javascript; charset=utf-8'),'/static/favicon.svg':('favicon.svg','image/svg+xml')}
        if self.path in routes:
            name,kind=routes[self.path];self.reply(200,(STATIC/name).read_bytes(),kind);return
        self.reply(404,b'Not found')
    def method_not_allowed(self):
        if not self.allowed():self.reply(403,b'Forbidden');return
        self.reply(405,b'Method not allowed',extra={'Allow':'GET'})
    def send_error(self,code,message=None,explain=None):
        if code==501:self.method_not_allowed();return
        super().send_error(code,message,explain)
    do_POST=do_PUT=do_DELETE=do_HEAD=do_OPTIONS=do_TRACE=do_PATCH=method_not_allowed
