from smoke import *
from http.server import BaseHTTPRequestHandler,HTTPServer
import tempfile,threading
doc=fitz.open()
doc.new_page().insert_text((40,40),'Pressão 42')
pdf=doc.tobytes()
class Mock(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def do_GET(self):
        name=self.path.split('/')[2]
        expected='/frmAgyliti/'+name+('/DownloadSalasTempHR' if name=='JaSaude' else '/relDadosSensor')+'.aspx'
        if self.path.split('?')[0]!=expected or url.parse_qs(url.urlsplit(self.path).query)!=dict(item=['A & B'],dataInicial=['2026-01-01'],dataFinal=['2026-01-02']):
            self.send_error(400)
            return
        self.send_response(200)
        self.send_header('Content-Type','application/pdf')
        self.send_header('Content-Disposition','attachment; filename="JaSaudeSalasTempHR_20260102_120000.pdf"' if name=='JaSaude' else 'inline; filename=DadosSensor.pdf')
        self.end_headers()
        self.wfile.write(pdf)
with HTTPServer(('127.0.0.1',0),Mock) as server,tempfile.TemporaryDirectory() as t:
    threading.Thread(target=server.serve_forever,daemon=True).start()
    fixture={n:dict(query=dict(item='A & B',dataInicial='2026-01-01',dataFinal='2026-01-02'),expect=['Pressão 42']) for n in ['Bacio','DadosSensor','JaSaude']}
    base='http://127.0.0.1:'+str(server.server_port)
    check(base,fixture,pathlib.Path(t)/'pass')
    pdf+=b'<html>'
    try: check(base,fixture,pathlib.Path(t)/'fail')
    except ValueError as e:
        if 'framing' not in str(e): raise
        print('Rejected trailing HTML')
    else: raise RuntimeError('Accepted broken PDF')
    server.shutdown()
