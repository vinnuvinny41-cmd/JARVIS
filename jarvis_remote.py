"""Optional loopback-only chat API. Use an authenticated SSH tunnel remotely."""
import hmac
import json
import secrets
from http.server import BaseHTTPRequestHandler, HTTPServer

PAGE = '''<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>JARVIS Remote</title><h1>JARVIS Remote</h1><input id="token" type="password" placeholder="Session token"><p><textarea id="msg" placeholder="Message"></textarea></p><button id="send">Send</button><pre id="out" style="white-space:pre-wrap"></pre><script>send.onclick=async()=>{send.disabled=true;try{let r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json','Authorization':'Bearer '+token.value},body:JSON.stringify({message:msg.value})});let j=await r.json();out.textContent=j.answer||j.error;}catch(e){out.textContent='Connection failed';}finally{send.disabled=false;}};</script>'''

def make_server(engine, token, port=8765):
    if not isinstance(token, str) or len(token) < 32 or not token.isascii():
        raise ValueError('Token must contain at least 32 ASCII characters')
    history = []
    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            super().setup(); self.connection.settimeout(10)
        def log_message(self, *args): pass
        def reply(self, code, payload, mime='application/json'):
            data = (json.dumps(payload, ensure_ascii=False) if mime=='application/json' else payload).encode('utf-8')
            self.send_response(code); self.send_header('Content-Type',mime+'; charset=utf-8'); self.send_header('Content-Length',str(len(data))); self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('X-Frame-Options','DENY'); self.send_header('Referrer-Policy','no-referrer'); self.send_header('Content-Security-Policy',"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"); self.end_headers(); self.wfile.write(data)
        def valid_host(self):
            return self.headers.get('Host') in ('127.0.0.1:'+str(self.server.server_port), 'localhost:'+str(self.server.server_port))
        def do_GET(self):
            if not self.valid_host(): return self.reply(403,{'error':'Invalid host'})
            if self.path != '/': return self.reply(404,{'error':'Not found'})
            self.reply(200,PAGE,'text/html')
        def do_POST(self):
            if not self.valid_host(): return self.reply(403,{'error':'Invalid host'})
            if self.headers.get('Origin') not in (None, 'http://'+self.headers.get('Host','')): return self.reply(403,{'error':'Invalid origin'})
            if self.path != '/chat': return self.reply(404,{'error':'Not found'})
            auth = self.headers.get('Authorization','')
            if not hmac.compare_digest(auth.encode('utf-8'), ('Bearer '+token).encode('ascii')): return self.reply(401,{'error':'Unauthorized'})
            if self.headers.get_content_type() != 'application/json': return self.reply(415,{'error':'JSON required'})
            if self.headers.get('Transfer-Encoding') or len(self.headers.get_all('Content-Length', [])) != 1: return self.reply(400,{'error':'Invalid framing'})
            try: n=int(self.headers.get('Content-Length','0'))
            except ValueError: n=0
            if not 0<n<=16384: return self.reply(413,{'error':'Invalid body size'})
            try:
                raw=self.rfile.read(n)
                if len(raw)!=n: raise ValueError()
                obj=json.loads(raw); msg=obj['message']
                if not isinstance(msg,str) or not msg.strip() or len(msg)>4000: raise ValueError()
            except (ValueError,KeyError,TypeError,RecursionError,TimeoutError): return self.reply(400,{'error':'Invalid message'})
            try: answer=engine(msg,history,allow_actions=False)
            except Exception: return self.reply(502,{'error':'AI request failed'})
            self.reply(200,{'answer':answer})
    return HTTPServer(('127.0.0.1',port),Handler)

if __name__=='__main__':
    from jarvis_online_v40_11 import process_turn
    token=secrets.token_urlsafe(32)
    with make_server(process_turn,token) as server:
        print('Open http://127.0.0.1:8765/\nSession token: '+token,flush=True)
        server.serve_forever()
