"""Demo aislada con registros sintéticos. Ejecutar con python demo_diagnostico.py [foto]."""
import os,tempfile,sys,io
from pathlib import Path
from threading import Timer
import webbrowser
tmp=tempfile.TemporaryDirectory()
os.environ["FAENAS_DATA"]=tmp.name
from app import app
app.config.update(SESSION_COOKIE_NAME="eco_diag_demo")
client=app.test_client()
def post(path,**data):
    with client.session_transaction() as s:data["token"]=s["token"]
    return client.post(path,data=data,follow_redirects=True)
client.get("/")
user=dict(mail="demo@example.invalid",pwd="EcoDemo2026")
post("/registro",**user,confirm=user["pwd"],area="ambiente",size="grande")
post("/",**user)
rca="El titular deberá cubrir los acopios de escombros para minimizar polvo en suspensión. El titular deberá registrar el transporte de residuos en camiones mediante guías de despacho."
post("/",name="EcoFaena · Simulación",place="Santiago",scale="Gran escala industrial",rca="SIM-01",rca_file=(io.BytesIO(rca.encode()),"RCA_simulada.txt"))
docs=[(io.BytesIO("Inspección del sector norte. Se observaron acopios de escombros sin cubierta y polvo en suspensión.".encode()),"acta.txt")]
if len(sys.argv)>1:
    photo=Path(sys.argv[1])
    docs.append((io.BytesIO(photo.read_bytes()),photo.name))
assert post("/obra/1",action="upload",files=docs).status_code==200
Timer(2,lambda:webbrowser.open("http://127.0.0.1:5096/")).start()
app.run(host="127.0.0.1",port=5096)
