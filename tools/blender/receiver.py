import http.server, base64, os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'cap'); OK={x+'.png' for x in 'ABCDEFGHIJKLMNOPQ'}; os.makedirs(D,exist_ok=True)
class H(http.server.BaseHTTPRequestHandler):
    def do_POST(s):
        n=os.path.basename(s.path); b=s.rfile.read(int(s.headers['Content-Length'])); assert n in OK or n.startswith('t_')
        open(os.path.join(D,n),'wb').write(base64.b64decode(b.split(b',')[1])); s.send_response(200); s.send_header('Access-Control-Allow-Origin','*'); s.end_headers(); s.wfile.write(b'ok')
    def log_message(s,*a): pass
http.server.HTTPServer(('127.0.0.1',8799),H).serve_forever()
