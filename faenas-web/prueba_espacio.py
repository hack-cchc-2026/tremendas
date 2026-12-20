import tempfile,os,io
from datetime import date,timedelta
from unittest.mock import patch
tmp=tempfile.TemporaryDirectory()
os.environ['FAENAS_DATA']=tmp.name
from app import app,db,vision
from revision import trends
app.testing=True
c=app.test_client()
def send(path,batch=False,**kwargs):
    with c.session_transaction() as s:kwargs['token']=s['token']
    return c.post(path,data=kwargs,headers={'X-EcoFaena':'queue'} if batch else {},follow_redirects=True)
def login(mail):
    c.get('/')
    assert b'empresa' in send('/registro',mail=mail,pwd="password1",confirm="password1").data
    send('/registro',mail=mail,pwd="password1",confirm="password1",area="ambiente",size="grande")
    assert b'Gran escala industrial" checked' in send('/',mail=mail,pwd='password1').data

login('ana@example.com')
send('/perfil',person='Ana',company='Empresa de prueba',position='Jefa',area='prevencion',size='mediana')
assert b'mediana escala" checked' in c.get('/').data
for path in ('/','/perfil','/alertas','/tareas'):
    html=c.get(path).data
    assert html.count(b'href="/perfil"')==1 and b'href="/perfil"' in html.split(b'<header>')[1].split(b'</header>')[0]
send('/proyectos',project='Anterior',company='Prueba',role='Seguridad',period='2024')
assert b'Anterior' in c.get('/proyectos').data
send('/',name='Faena Alfa',place='Centro',scale='Grande',rca='A')
due=str(date.today()+timedelta(days=3))
task=dict(title='Revisar permiso',person='Ana',state='Pendiente',due=due,p='1')
assert b'Revisar permiso' in send('/tareas',**task).data
assert b'Revisar permiso' in c.get('/alertas').data
task['state']='Resuelta'
send('/tareas',id='1',**task)
assert b'Revisar permiso' not in c.get('/alertas').data
assert b'Consultas frecuentes' in c.get('/ayuda').data
path='/obra/1'
rca=send('/rca/1',action='upload',rca=(io.BytesIO('El titular deberá presentar un informe 15 días corridos desde el inicio de construcción.'.encode()),'rca.txt'))
assert b'1 posibles compromisos' in rca.data
assert b'2026-12-16' in send('/rca/1',action='anchors',start='2026-12-01',notice='2026-11-01').data
send('/rca/1',action='edit',index='0',person="Ana",due="",begin="",state="Verificado",note="Registro 123",proof="Acta")
assert b'Registro 123' in c.get('/rca/1?csv=1').data
for i in range(2):
    raw=f"Comprobante de recepción de residuos\nFolio: 789\nEmisor: Gestor de prueba\nVence: {due}"
    assert send(path,batch=True,action='upload',files=(io.BytesIO(raw.encode()),f'prueba{i}.txt')).json['saved']==1
assert b'Mismo emisor' in c.get(path).data
from pypdf import PdfReader
pdf=PdfReader(io.BytesIO(c.get(path+'?pdf=1').data))
body=' '.join(page.extract_text() for page in pdf.pages)
assert all(v in body for v in ('Faena Alfa','Registro 123','2026-12-16','prueba0.txt','prueba1.txt','Mismo emisor'))
assert not any(page.images for page in pdf.pages)
assert b'prueba1.txt' in c.get('/alertas').data
with patch('revision.ollama',return_value='{"evidencia":"inventado","pregunta":"¿Fecha?"}'):
    send(path,analyze='1')
    vision.submit(lambda:None).result()
    assert b'Sin cita verificable' in c.get(path).data
assert send(path,batch=True,action='upload',files=(io.BytesIO(b'a'*41000000+b'b'*1000000),'grande.txt')).json['saved']==1
with app.app_context():
    db().execute("INSERT INTO moves(p,m,kind,unit,stage,qty) VALUES(1,'2025-12','Madera','kg','Generado',100)")
    assert trends(db(),1,'2026-01',{('Madera','kg'):{'Generado':125}})
    assert not trends(db(),1,'2026-01',{('Madera','t'):{'Generado':125}})
from espacio import SCALES
inputs={k:(io.BytesIO(v.encode()),k+".txt") for k,v in [('0-0','Permiso de edificación Municipalidad Folio 123'),('0-4','Comprobante declaración RETC'),('0-1','Permiso municipal Municipalidad Folio 88')]}
with patch('app.review_one') as review:
    page=send('/',name='Faena chica',place='Centro',scale=SCALES[0],rca='NO-GUARDAR',**inputs)
    vision.submit(lambda:None).result()
    assert review.call_count==3 and page.status_code==200
with app.app_context():
    assert db().execute('SELECT rca FROM projects WHERE id=2').fetchone()[0]==''
    assert {r[0] for r in db().execute('SELECT tag FROM files WHERE p=2')}==set(inputs)
with patch('app.review_one'):
    page=send('/',name='Industrial',place='Centro',scale=SCALES[1],rca_file=(io.BytesIO(b'El titular debera presentar un informe mensual.'),'resolucion.txt'),dia_file=(io.BytesIO(b'Declaracion de impacto ambiental'),'declaracion.txt'))
    vision.submit(lambda:None).result()
assert b'declaracion.txt' in page.data and b'resolucion.txt' in c.get('/rca/3').data
assert send('/obra/3/eliminar',confirm='2').status_code==400
assert send('/obra/3/eliminar',confirm='3').status_code==200
assert c.get('/obra/3').status_code==404 and c.get('/obra/2').status_code==200
with app.app_context():
    for table in ('files','rca_docs'):
        assert not db().execute(f'SELECT 1 FROM {table} WHERE p=3').fetchone()
send('/',exit='1')
login('otra@example.com')
for route in ['/perfil','/proyectos','/tareas','/alertas']:
    html=c.get(route).data
    assert b'Empresa de prueba' not in html and b'Revisar permiso' not in html and b'prueba1.txt' not in html and b'Anterior' not in html
assert send('/tareas',id='1',**task).status_code==404
assert c.get('/obra/1').status_code==404
assert c.get('/rca/1').status_code==404
assert send('/obra/1/eliminar',confirm='1').status_code==404
print("OK perfil, historial, tareas, alertas, cola, carga 42 MB, IA aislada, tendencias y cuentas")
