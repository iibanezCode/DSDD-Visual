import http.client,json,threading,unittest
from dsdd_visual.server import Server
class Dummy:
 def current(self):return b'{"view":null}'
 def refresh(self):return {'accepted':True}
class ServerTests(unittest.TestCase):
 def setUp(self):self.server=Server(0,Dummy());self.port=self.server.server_address[1];self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
 def tearDown(self):self.server.shutdown();self.server.server_close();self.thread.join()
 def call(self,path='/',method='GET',host=None,headers=None):
  conn=http.client.HTTPConnection('127.0.0.1',self.port,timeout=3);conn.putrequest(method,path,skip_host=True);conn.putheader('Host',host or f'127.0.0.1:{self.port}')
  for k,v in (headers or {}).items():conn.putheader(k,v)
  conn.endheaders();response=conn.getresponse();data=response.read();out=(response.status,dict(response.getheaders()),data);conn.close();return out
 def test_hosts_origins_and_headers(self):
  code,h,_=self.call('/api/snapshot');self.assertEqual(code,200);self.assertEqual(h['Cache-Control'],'no-store');self.assertNotIn('Access-Control-Allow-Origin',h);self.assertEqual(self.call(host='evil.example')[0],403);self.assertEqual(self.call(headers={'Origin':'null'})[0],403);self.assertEqual(self.call(headers={'Sec-Fetch-Site':'cross-site'})[0],403);self.assertEqual(self.call(headers={'Sec-Fetch-Site':'same-site'})[0],403);self.assertEqual(self.call(headers={'Sec-Fetch-Site':'none'})[0],200);self.assertEqual(self.call(headers={'Origin':f'http://localhost:{self.port}'})[0],200)
 def test_routes_and_methods(self):
  for route in ('/x','/api/snapshot/','/static/../x','/%2e%2e/'):self.assertEqual(self.call(route)[0],404)
  for method in ('POST','PUT','DELETE','HEAD','OPTIONS','TRACE'):self.assertEqual(self.call(method=method)[0],405)
 def test_security_headers_on_errors(self):
  for code,headers,_ in (self.call(host='evil.example'),self.call('/missing'),self.call(method='POST')):
   self.assertIn(code,(403,404,405))
   for name in ('Content-Security-Policy','X-Content-Type-Options','Cache-Control','Referrer-Policy'):self.assertIn(name,headers)
   self.assertFalse(any(name.lower().startswith('access-control-') for name in headers))
  self.assertEqual(self.call(host='localhost:1')[0],403)
