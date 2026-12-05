import os, json, sqlite3, secrets, re, time
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from getpass import getpass
from pathlib import Path
from datetime import date
from email.message import EmailMessage
from html import escape
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
BASE=Path(__file__).resolve().parent
DB=BASE/'smart.sqlite3'
AREAS={'Servicios Públicos':'SIMAS / Obras Públicas','Alumbrado':'Alumbrado Público','Seguridad':'Seguridad Pública Municipal','Corrupción':'Contraloría Municipal','Otros':'Atención Ciudadana General'}
def conectar():
    return sqlite3.connect(DB, timeout=5)
with conectar() as c:
    c.executescript('''CREATE TABLE IF NOT EXISTS denuncias (folio TEXT PRIMARY KEY, categoria TEXT NOT NULL, departamento TEXT NOT NULL, ubicacion TEXT NOT NULL, descripcion TEXT NOT NULL, fecha_incidente TEXT NOT NULL, latitud REAL NOT NULL, longitud REAL NOT NULL, creado TEXT DEFAULT CURRENT_TIMESTAMP, estatus TEXT DEFAULT 'Pendiente', correo TEXT DEFAULT 'Pendiente', evidencia TEXT); CREATE TABLE IF NOT EXISTS notificaciones (folio TEXT PRIMARY KEY REFERENCES denuncias(folio), asunto TEXT, contenido TEXT);''')
def notificar(folio, d):
    asunto=f'[{d["categoria"]}] {folio}'
    enlace=f'https://www.openstreetmap.org/?mlat={d["latitud"]}&mlon={d["longitud"]}#map=18/{d["latitud"]}/{d["longitud"]}'
    cuerpo='<h2>Nuevo reporte S.M.A.R.T.</h2>'+''.join(f'<p><b>{escape(k)}:</b> {escape(str(v))}</p>' for k,v in d.items() if k!='evidencia')+f'<p><a href="{enlace}">Ver ubicación</a></p>'
    with conectar() as c: c.execute('INSERT INTO notificaciones VALUES (?,?,?)',(folio,asunto,cuerpo))
    estado='Simulado localmente'
    if os.getenv('EMAILJS_PUBLIC_KEY') and os.getenv('EMAILJS_PRIVATE_KEY'):
        try:
            params={k:d[k] for k in ('categoria','departamento','ubicacion','descripcion','fecha','latitud','longitud')}
            params.update(folio=folio, estatus='Pendiente', correo_destino='reporteparras@gmail.com', mapa_url=f'https://www.google.com/maps?q={d["latitud"]},{d["longitud"]}')
            payload={'service_id':'service_xu2pglu','template_id':'template_p8jxhn7','user_id':os.environ['EMAILJS_PUBLIC_KEY'],'accessToken':os.environ['EMAILJS_PRIVATE_KEY'],'template_params':params}
            req=Request('https://api.emailjs.com/api/v1.0/email/send',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'},method='POST')
            with urlopen(req,timeout=4) as response:
                if response.status != 200: raise RuntimeError('Respuesta inesperada')
            estado='Enviado'
        except HTTPError as e:
            detalle = e.read().decode("utf-8", errors="replace")
            print("ERROR EMAILJS:", e.code, detalle)
            estado = f"Error EmailJS HTTP {e.code}; reporte guardado"
        except Exception:
            estado='Error EmailJS; reporte guardado (entrega no confirmada)'
    with conectar() as c: c.execute('UPDATE denuncias SET correo=? WHERE folio=?',(estado,folio))
    return estado
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*a,**kw): super().__init__(*a,directory=str(BASE/'public'),**kw)
    def log_message(self,*a): pass
    def json(self,d,status=200):
        b=json.dumps(d,ensure_ascii=False).encode(); self.send_response(status); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Cache-Control','no-store'); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        u=urlparse(self.path)
        if u.path=='/api/consulta':
            with conectar() as c: r=c.execute('SELECT folio,categoria,departamento,estatus,creado,correo FROM denuncias WHERE folio=?',(parse_qs(u.query).get('folio',[''])[0].upper(),)).fetchone()
            return self.json(dict(zip(['folio','categoria','departamento','estatus','creado','correo'],r)) if r else {'error':'Folio no encontrado'},200 if r else 404)
        return super().do_GET()
    def do_POST(self):
        if self.path!='/api/reportes': return self.json({'error':'Ruta inválida'},404)
        try:
            n=int(self.headers.get('Content-Length','0')); assert 0<n<3000000
            d=json.loads(self.rfile.read(n)); cat=d['categoria']; assert cat in AREAS
            for k in ('ubicacion','descripcion'): assert isinstance(d[k],str) and 0<len(d[k].strip())<=2000
            date.fromisoformat(d['fecha']); lat=float(d['latitud']); lon=float(d['longitud']); assert -90<=lat<=90 and -180<=lon<=180
            evidencia=d.get('evidencia'); assert not evidencia or re.fullmatch(r'data:image/(jpeg|png|webp);base64,[A-Za-z0-9+/=]+',evidencia)
        except Exception: return self.json({'error':'Datos inválidos o ubicación sin seleccionar'},400)
        folio='SMART-'+cat[:3].upper()+'-'+secrets.token_hex(8).upper(); d.update(departamento=AREAS[cat],latitud=lat,longitud=lon)
        try:
            with conectar() as c: c.execute('INSERT INTO denuncias(folio,categoria,departamento,ubicacion,descripcion,fecha_incidente,latitud,longitud,evidencia) VALUES (?,?,?,?,?,?,?,?,?)',(folio,cat,AREAS[cat],d['ubicacion'],d['descripcion'],d['fecha'],lat,lon,evidencia))
        except sqlite3.Error: return self.json({'error':'No se pudo guardar'},500)
        try: estado=notificar(folio,d)
        except Exception: estado='Pendiente; error de notificación'
        self.json({'ok':True,'folio':folio,'departamento':AREAS[cat],'correo':estado},201)
if __name__=='__main__':
    if not os.getenv('EMAILJS_PUBLIC_KEY') and not os.getenv('EMAILJS_PRIVATE_KEY'):
        print('EmailJS: pega tus claves nuevas. Enter sin clave para modo local.')
        os.environ['EMAILJS_PUBLIC_KEY']=getpass('Public Key: ').strip()
        if os.environ['EMAILJS_PUBLIC_KEY']:
            os.environ['EMAILJS_PRIVATE_KEY']=getpass('Private Key: ').strip()
    print('SMART: http://localhost:8000',flush=True); ThreadingHTTPServer(('127.0.0.1',8000),Handler).serve_forever()
