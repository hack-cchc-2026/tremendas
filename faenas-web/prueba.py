import os,tempfile,io,zipfile
tmp=tempfile.TemporaryDirectory()
os.environ["FAENAS_DATA"]=tmp.name
from app import app,Image
app.testing=True
c=app.test_client()
def post(path,**data):
    with c.session_transaction() as s:data["token"]=s["token"]
    return c.post(path,data=data,follow_redirects=True)
assert c.get('/').status_code==200
assert b'Confirmar' in c.get('/registro').data
def alta(mail):
    credentials=dict(mail=mail,pwd='test1234',area='prevencion',size='pequena')
    assert b'no coinciden' in post('/registro',**credentials,confirm='incorrecta').data
    assert b'Cuenta creada' in post('/registro',**credentials,confirm='test1234').data
    assert b'ya tiene' in post('/registro',**credentials,confirm='test1234').data
    assert b'incorrectos' in post('/',mail=mail,pwd='incorrecta').data
    assert 'Mis faenas' in post('/',**credentials).get_data(as_text=True)
alta('test@example.com')
post('/',exit="1")
assert 'Mis faenas' in post('/',mail='TEST@example.com',pwd='test1234').get_data(as_text=True)
for i,rca in enumerate(['A',''],1):
    path='/obra/'+str(i)
    page=post('/',name="Torres Norte" if rca else "Obra",place="Comuna",scale="Industrial",rca=rca)
    assert (b'PAS 1420' in page.data)==bool(rca)
    post(path,action="upload",files=(io.BytesIO("Comprobante de recepción de escombros".encode()),"guia.csv"))
    assert b'8 caracteres' in post(path,action="review",id=str(i),tag="0-0").data
    post(path,action="review",id=str(i),tag="Comprobante de recepción")
    from datetime import date
    page=post(path,action="move",day=str(date.today()),stage="Recibido",kind="Escombros",qty="12",unit="kg",dest="Centro",carrier="Camion",proof=str(i),note="prueba")
    assert b'12.0 kg' in page.data
    z=zipfile.ZipFile(io.BytesIO(c.get(path+'?zip=1').data))
    assert 'ecofaena.jpeg' in z.namelist() and len(z.namelist())==12+bool(rca)
    from pypdf import PdfReader
    pages=PdfReader(io.BytesIO(z.read('Informe.pdf'))).pages
    assert all(not page.images for page in pages)
    assert 'Plazos y responsables' in ' '.join(page.extract_text() for page in pages)
    page=post(path,action="inspection",cover="No",plan="No",acute="15",notes="Control inicial")
    assert b"192 ter" in page.data and b"art. 25" in page.data
    page=post(path,action="correct",id=i,obra="Torres Norte" if rca else "Obra",dest="Centro de prueba")
    assert b"Centro de prueba" in page.data
    page=post(path,action="move",movement=i,day=str(date.today()),stage="Recibido",kind="Escombros",qty="15",unit="kg",dest="Centro",carrier="Camion",proof=str(i),note="prueba")
    assert b"15.0 kg" in page.data and b"12.0 kg" not in page.data
    z=zipfile.ZipFile(io.BytesIO(c.get(path+'?zip=1').data))
    assert b"192 ter" in z.read("Planillas/Hallazgos.csv")
    assert b"Centro de prueba" in z.read("Planillas/Evidencias.csv")
    assert b"Control inicial" in z.read("Planillas/Terreno.csv")
print("OK",flush=True)
img=io.BytesIO()
Image.new('RGB',(64,64),'gray').save(img,'JPEG')
img.seek(0)
page=post(path,action="upload",files=(img,"foto.jpg"))
from app import vision,db
vision.shutdown(wait=True)
with app.app_context():
    result=db().execute("SELECT suggestion FROM files WHERE filename='foto.jpg'").fetchone()[0]
    print('vision disponible',result not in ('offline','processing'),'foto',b'foto.jpg' in page.data,flush=True)
post('/',exit="1")
alta('otro@example.com')
assert c.get('/obra/1').status_code==404 and c.get('/archivo/1').status_code==404
