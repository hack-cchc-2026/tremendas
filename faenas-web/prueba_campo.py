import tempfile,os,io,zipfile
from pathlib import Path
tmp=tempfile.TemporaryDirectory()
os.environ["FAENAS_DATA"]=tmp.name
from app import app,db,campo
from unittest.mock import patch
from PIL import Image
from datetime import date
app.testing=True
a=app.test_client()
b=app.test_client()
def post(c,path,**kwargs):
    with c.session_transaction() as s:kwargs['token']=s['token']
    return c.post(path,data=kwargs,follow_redirects=True)
a.get('/')
b.get('/terreno')
post(a,'/registro',mail='a@a.cl',pwd='password',confirm='password',area='ambiente',size='grande')
post(a,'/',mail='a@a.cl',pwd='password')
post(a,'/',name='Torres Norte',place='Santiago',scale='Grande',rca='SIM-001')
post(a,'/clave/1',enable='1')
with app.app_context():code=db().execute('SELECT code FROM fieldkeys').fetchone()[0]
post(b,'/movil',action='register',email='trabajador@example.com',name='Operador',pwd='password',code=code)
assert b.get('/obra/1').status_code==302
assert b.get('/terreno?p=1').status_code==200
assert b.get('/terreno?p=2').status_code==403
def send(blob,parent=''):
    return post(b,'/terreno',p='1',kind='truck',parent=parent,photo=(io.BytesIO(blob),'test.jpg'))
def state(r):
    return b.get('/estado-terreno/'+r.json['receipt']).json
path=Path('tmp/EcoFaena_Pruebas.zip')
if path.exists():
    with zipfile.ZipFile(path) as z:
        results=[state(send(z.read(n))) for n in z.namelist() if n.endswith('.jpg')]
        assert len(results)==3 and all(v['state']=='Prueba' for v in results)
        assert 'EXIF' in results[0]['origin'] and 'Sin ubicación' in results[1]['origin']
        print([(v['state'],v['taken']) for v in results])
buf=io.BytesIO()
Image.new('RGB',(64,64),'gray').save(buf,'JPEG')
with patch('campo.visual',return_value=('Carga expuesta','Escombros','AB1234')),patch('equipo.classify',return_value=('Escombros',True)):
    r=send(buf.getvalue())
    campo.POOL.submit(lambda:None).result()
    assert '192 ter' in state(r)['message']
    parent=state(r)['fid']
from PIL.TiffImagePlugin import IFDRational as R
ex=Image.Exif()
ex[34665]={36867:'2026:12:03 12:00:00'}
ex[34853]={1:'S',2:(R(33),R(27),R(0)),3:'W',4:(R(70),R(39),R(0))}
img=io.BytesIO()
Image.new('RGB',(64,64),'white').save(img,'JPEG',exif=ex)
with patch('campo.visual',return_value=('Cubierta visible','Sin identificar','AB1234')),patch('equipo.classify',return_value=('16-1',True)):
    after=send(img.getvalue(),str(parent))
    campo.POOL.submit(lambda:None).result()
    assert state(after)['confidence']=='Alta'
    assert b'Antes' in a.get('/bandeja/1').data
    assert b'Validado con foto' in post(a,'/bandeja/1',action='close',fid=state(after)['fid'],reason='Validación simulada').data
    with app.app_context():
        import json
        assert len(json.loads(db().execute('SELECT links FROM fieldlog WHERE fid=?',(state(after)['fid'],)).fetchone()[0]))==3
page=post(a,'/obra/1',action='move',kind='Escombros',qty='2500',unit='kg',carrier='Demo',dest='Centro',day=str(date.today()),stage='Despachado',note='Guia')
assert b'AB1234' in page.data
zipdata=zipfile.ZipFile(io.BytesIO(a.get('/obra/1?zip=1').data))
assert b'2.5;' in zipdata.read('Planillas/Base SINADER RETC borrador.csv')
assert b'AB1234' in zipdata.read('Planillas/Control de cargas.csv')
assert code.encode() not in zipdata.read('Informe.pdf')
post(a,'/clave/1',disable='1')
assert b.get('/terreno?p=1').status_code==200
post(a,'/equipo/1',remove='trabajador@example.com')
assert send(buf.getvalue()).status_code==403
print('OK')
