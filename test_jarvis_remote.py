import unittest, threading, http.client, json
from unittest.mock import Mock
from jarvis_remote import make_server
class RemoteTests(unittest.TestCase):
    def setUp(self):
        self.engine=Mock(return_value='నమస్కారం'); self.token='a'*32
        self.server=make_server(self.engine,self.token,0)
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True); self.thread.start()
    def tearDown(self):
        self.server.shutdown(); self.server.server_close(); self.thread.join()
    def request(self, body, token=None, host=None, extra=None):
        c=http.client.HTTPConnection('127.0.0.1',self.server.server_port,timeout=3)
        headers={'Content-Type':'application/json','Authorization':'Bearer '+(token or self.token)}
        if host: headers['Host']=host
        if extra: headers.update(extra)
        c.request('POST','/chat',json.dumps(body),headers); r=c.getresponse(); result=r.status,json.loads(r.read()); c.close(); return result
    def test_unicode_no_actions(self):
        self.assertEqual(self.request({'message':'తెలుగు'}) ,(200,{'answer':'నమస్కారం'})); self.assertFalse(self.engine.call_args.kwargs['allow_actions'])
    def test_auth(self):
        self.assertEqual(self.request({'message':'hi'},'wrong')[0],401); self.engine.assert_not_called()
    def test_host(self):
        self.assertEqual(self.request({'message':'hi'},host='evil.example')[0],403); self.engine.assert_not_called()
    def test_bad_message(self):
        self.assertEqual(self.request({'message':42})[0],400); self.engine.assert_not_called()
    def test_loopback(self): self.assertEqual(self.server.server_address[0],'127.0.0.1')

    def test_cross_origin(self):
        self.assertEqual(self.request({'message':'hi'},extra={'Origin':'https://evil.example'})[0],403)
        self.engine.assert_not_called()
    def test_same_origin(self):
        self.assertEqual(self.request({'message':'hi'},extra={'Origin':f'http://127.0.0.1:{self.server.server_port}'})[0],200)
    def test_transfer_encoding(self):
        self.assertEqual(self.request({'message':'hi'},extra={'Transfer-Encoding':'chunked'})[0],400)
        self.engine.assert_not_called()
    def test_page_security_headers(self):
        c=http.client.HTTPConnection('127.0.0.1',self.server.server_port,timeout=3)
        c.request('GET','/'); r=c.getresponse()
        self.assertEqual(r.getheader('X-Frame-Options'),'DENY')
        self.assertIn("frame-ancestors 'none'",r.getheader('Content-Security-Policy'))
        r.read(); c.close()
