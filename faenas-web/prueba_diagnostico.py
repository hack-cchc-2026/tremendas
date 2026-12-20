import tempfile,os,io,time
from PIL import Image
tmp=tempfile.TemporaryDirectory()
os.environ["FAENAS_DATA"]=tmp.name
from app import app,db
app.testing=True
c=app.test_client()
def post(path,**data):
    with c.session_transaction() as s:data["token"]=s["token"]
    return c.post(path,data=data,follow_redirects=True)
c.get("/")
post("/registro",mail="test@example.com",pwd="password",confirm="password",area="ambiente",size="grande")
post("/",mail="test@example.com",pwd="password")
post("/",name="Obra",place="Santiago",scale="Gran escala industrial",rca="RCA-01",rca_file=(io.BytesIO(b"El titular debera cubrir los acopios de escombros para minimizar polvo en suspension. Se retiran escombros en contenedores en camion."),"RCA_simulada.txt"))
path="/obra/1"
buf=io.BytesIO()
Image.new("RGB",(320,240),"gray").save(buf,"JPEG")
buf.seek(0)
page=post(path,action="upload",files=[(io.BytesIO(b"Inspeccion del sector norte. Se observaron acopios de escombros sin cubierta y polvo en suspension. Se retiran escombros en contenedores en camion."),"acta.txt"),(buf,"control.jpg")])
assert b"data-pending" in page.data,page.status_code
for i in range(150):
    time.sleep(2)
    html=c.get(path+"?diagnostics=1").get_data(as_text=True)
    if "data-pending" not in html:break
assert "192 ter" in html and "76048" in html
assert "Cláusula candidata" in html
assert "Imagen sin detalle" in html
assert html.count("Acción sugerida")==2
from pypdf import PdfReader
pdf=PdfReader(io.BytesIO(c.get(path+"?pdf=1").data))
texto=" ".join(p.extract_text() for p in pdf.pages)
assert "Acción sugerida" in texto and "192 ter" in texto
print("PDF OK")
