import http.client,threading,unittest
from dsdd_visual.server import Server
class Dummy:
 def current(self):return b'{}'
 def refresh(self):return {'accepted':True}
class StaticRoutesTests(unittest.TestCase):
 def setUp(self):self.server=Server(0,Dummy());self.port=self.server.server_address[1];self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
 def tearDown(self):self.server.shutdown();self.server.server_close();self.thread.join()
 def get(self,path,method='GET',host=None,origin=None):
  c=http.client.HTTPConnection('127.0.0.1',self.port,timeout=2);c.putrequest(method,path,skip_host=True);c.putheader('Host',host or f'127.0.0.1:{self.port}')
  if origin:c.putheader('Origin',origin)
  c.endheaders();r=c.getresponse();data=r.read();out=(r.status,dict(r.getheaders()),data);c.close();return out
 def test_whitelist_types_and_headers(self):
  routes={'/':'text/html; charset=utf-8','/static/app.css':'text/css; charset=utf-8','/static/model.js':'text/javascript; charset=utf-8','/static/render.js':'text/javascript; charset=utf-8','/static/status.js':'text/javascript; charset=utf-8','/static/favicon.svg':'image/svg+xml'}
  for route,kind in routes.items():
   with self.subTest(route=route):
    code,h,_=self.get(route);self.assertEqual(code,200);self.assertEqual(h['Content-Type'],kind);self.assertEqual(h['Content-Security-Policy'],"default-src 'self'");self.assertEqual(h['X-Content-Type-Options'],'nosniff');self.assertEqual(h['Cache-Control'],'no-store');self.assertEqual(h['Referrer-Policy'],'no-referrer');self.assertFalse(any(k.lower().startswith('access-control-') for k in h))
  for route in ('/static/x','/static/../server.py','/static/app.css?x=1','/static/%2e%2e/','/favicon.ico','/static/'):
   with self.subTest(route=route):self.assertEqual(self.get(route)[0],404)
  self.assertEqual(self.get('/static/app.css',method='HEAD')[0],405);self.assertEqual(self.get('/static/app.css',method='POST')[0],405);self.assertEqual(self.get('/static/app.css',host='evil.example')[0],403);self.assertEqual(self.get('/static/app.css',origin='http://evil.example')[0],403)
