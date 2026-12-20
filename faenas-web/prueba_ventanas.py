"""Prueba de dos sesiones de escritorio en una base aislada."""
import os,tempfile,runpy,sys
from pathlib import Path
sys.stdout.reconfigure(errors="replace")
tmp=tempfile.TemporaryDirectory()
os.environ['FAENAS_DATA']=tmp.name
desktop=runpy.run_path('EcoFaena.pyw')
from PyQt6.QtCore import QTimer,QUrl
from PyQt6.QtWidgets import QApplication
from werkzeug.serving import make_server
from threading import Thread
from app import app,db,generate_password_hash
import ambiente,equipo
if "--real" not in sys.argv:ambiente.visual_check=lambda image:'roof'
if "--real" not in sys.argv:equipo.classify=lambda *a:('',False)
if "--real" not in sys.argv:ambiente.ollama=lambda *a,**k:'{"indice":0}'
with app.app_context():
 c=db()
 c.execute("insert into users values('a@a.cl',?)",(generate_password_hash('password'),))
 c.execute("insert into projects values(1,'a@a.cl','Casa Roble','Chile','Pequeña y mediana escala','')")
 c.execute("insert into workers values('b@a.cl','Prueba',?)",(generate_password_hash('password'),))
 c.execute("insert into members values(1,'b@a.cl')")
 c.commit()
qt=QApplication(sys.argv)
server=make_server('127.0.0.1',0,app,threaded=True)
Thread(target=server.serve_forever,daemon=True).start()
V=desktop['Ventana']
V.__init__.__globals__.update(qt=qt,servidor=server)
a,b=V(),V()
base=f'http://127.0.0.1:{server.server_port}'
for window,path in [(a,'/'),(b,'/movil')]:
 window.vista.load(QUrl(base+path))
 window.resize(980 if window is a else 385,730)
 window.show()
def js(w,s):
 w.pagina.runJavaScript(s,lambda v:print(w is a,str(v)[:220],flush=True))
def login():
 for w,name,email in [(a,'mail','a@a.cl'),(b,'email','b@a.cl')]:
  js(w,f"""document.querySelector('[name={name}]').value='{email}';document.querySelector('[name=pwd]').value='password';document.querySelector('main form button').click();true""")
def enter():
 js(a,"location.href='/obra/1';true")
 js(b,"location.href='/terreno?p=1';true")
def test():
 if "--gps" in sys.argv:
  js(b,"document.getElementById('loc').checked=true;Object.defineProperty(navigator,'geolocation',{value:{getCurrentPosition:()=>{}}});true")
 if "--real" in sys.argv:
  import base64
  data=base64.b64encode((Path.home()/"Downloads/camion.webp").read_bytes()).decode()
  js(b,"const dt=new DataTransfer();dt.items.add(new File([Uint8Array.from(atob('"+data+"'), c=>c.charCodeAt(0))],'foto.webp',{type:'image/webp'}));form.elements.photo.files=dt.files;form.requestSubmit();true")
  return
 js(a,"document.body.innerText.slice(0,210)")
 js(b,"""let cn=document.createElement('canvas');cn.width=300;cn.height=250;cn.toBlob(blob=>{const dt=new DataTransfer();dt.items.add(new File([blob],'test.png',{type:'image/png'}));form.elements.photo.files=dt.files;form.requestSubmit()});document.body.innerText.slice(0,190)""")
def hover():
 from PyQt6.QtTest import QTest
 from PyQt6.QtCore import QPoint
 for win in (a,b):
  for x in range(10,win.width(),40):
   QTest.mouseMove(win.vista,QPoint(x,20),2)
  shot=win.vista.grab().toImage()
  print("render",len({shot.pixel(x,y) for x in range(5,shot.width(),17) for y in range(5,shot.height(),17)}),flush=True)
QTimer.singleShot(6400,hover)
def check():
 js(a,"location.hash='diagnostico';true")
 js(b,"document.getElementById('respuesta').innerText")
def result():
 js(a,"document.querySelector('[data-page]:not([hidden])').innerText.slice(0,190)")
 js(b,"document.body.innerText.includes('art. 33') && !button.disabled && document.getElementById('respuesta').innerText.includes('guardada')")
def final():
 js(b,"document.getElementById('respuesta').innerText")
 js(a,"document.querySelector('#diagnostico').innerText")
if "--real" in sys.argv:QTimer.singleShot(39500,final)
for ms,fn in [(1700,login),(3200,enter),(4900,test),(8000,check),(10000,result),(41000 if "--real" in sys.argv else 11200,qt.quit)]:QTimer.singleShot(ms,fn)
qt.exec()
server.shutdown()
