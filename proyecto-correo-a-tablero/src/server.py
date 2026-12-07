"""Loopback-only by default. This API is for the synthetic lab, not public deployment."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import json,os,sys
from pathlib import Path
from lab import Lab
LAB=Lab()
class Handler(BaseHTTPRequestHandler):
    def send(self,value,status=200,html=False):
        body=value.encode() if html else json.dumps(value,ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header('Content-Type',('text/html' if html else 'application/json')+'; charset=utf-8')
        self.send_header('Content-Length',str(len(body)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        if self.path=='/health':self.send({'status':'ok'})
        elif self.path=='/':self.send(Path(__file__).with_name('panel.html').read_text(encoding='utf-8'),html=True)
        elif self.path=='/snapshot':self.send(LAB.snapshot())
        else:self.send({'error':'Ruta no encontrada'},404)
    def do_POST(self):
        if self.path not in ('/ingest','/watch'):
            return self.send({'error':'Ruta no encontrada'},404)
        if self.headers.get_content_type()!='application/json':
            return self.send({'error':'Se requiere application/json'},415)
        try:
            count=int(self.headers.get('Content-Length','0'))
            if not 1<=count<=380000:return self.send({'error':'Petición vacía o demasiado grande'},413)
            data=json.loads(self.rfile.read(count))
            if not isinstance(data,dict):raise ValueError
        except (ValueError,UnicodeError):
            return self.send({'error':'Objeto JSON inválido'},400)
        try:
            self.send(LAB.ingest(data) if self.path=='/ingest' else LAB.watch())
        except Exception as e:
            self.log_error('Database operation rolled back: %s',type(e).__name__)
            self.send({'error':'No se completó la operación; no se cambió el lote vigente'},500)
if __name__=='__main__':
    LAB.setup()
    ThreadingHTTPServer((os.getenv('NEXO_BIND','127.0.0.1'),int(os.getenv('NEXO_PORT','8080'))),Handler).serve_forever()
