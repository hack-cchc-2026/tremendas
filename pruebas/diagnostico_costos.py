"""Prueba de esquema, cálculo, formato e integración IA simulada (sin llamadas ni cobros)."""
import os,sys,json,time
from pathlib import Path
os.environ.setdefault("QT_QPA_PLATFORM","offscreen")
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comun import diagnostico_costos as d, ia_costos
from comun.costos import simular,MEDIDAS
from PyQt6.QtWidgets import QApplication
from agentes.agente_c.main import crear
from agentes.agente_c.backend.backend import BackendC

esc=simular(10000000,5000000,6000000,MEDIDAS[0],300000,900000)
datos=d.contexto(1,10000000,5000000,esc,14000000,"Partida hormigón: 60% de presupuesto, proveedor único.")
local=d.renderizar(datos)
assert local.count("\n## ")==4 and local.startswith("## 1.")
assert "21,43%" in local and "25,71%" in local and "4,00%" in local and "10,00%" in local
assert len(local)<4000
sin=d.renderizar(d.contexto(1,0,0))
assert "No estimable" in sin and "No informado" in sin and "[SUPUESTO]" in sin
a=d.diagnostico_local(datos)
a["areas"]["materiales"]={"puntaje":3,"riesgo":"Proveedor único según informe.","solucion":"Solicitar ofertas comparables."}
a["problema"]="Dependencia de proveedor de hormigón según texto."
a["nivel"]="ALTO"
respuesta={"status":"completed","output":[{"type":"message","content":[{"type":"output_text","text":json.dumps(a)}]}]}
class Respuesta:
    def __enter__(self):return self
    def __exit__(self,*_):pass
    def read(self):return json.dumps(respuesta).encode()
def mock(req,timeout):
    p=json.loads(req.data)
    assert p["store"] is False and p["text"]["format"]["strict"] is True
    assert "proveedor único" in p["input"]
    assert req.full_url=="https://api.openai.com/v1/responses"
    return Respuesta()
old=os.environ.get("OPENAI_API_KEY")
os.environ["OPENAI_API_KEY"]="clave-de-prueba-no-real"
try:
    assert ia_costos.analizar(datos,opener=mock)==a
finally:
    if old is None:os.environ.pop("OPENAI_API_KEY")
    else:os.environ["OPENAI_API_KEY"]=old
app=QApplication([])
v=crear("C");v.presupuesto.setValue(10000000);v.gasto.setValue(5000000)
b=v.findChild(BackendC);b.simular(6000000,MEDIDAS[0],300000,900000)
b.abrir_analisis()
# Simulate completion of the worker; never contact external service.
original=ia_costos.analizar;ia_costos.analizar=lambda datos:a
try:
    v.analisis.analizar.emit(datos["informe"],"",14000000,True)
    fin=time.monotonic()+4
    while b.analisis_pendiente is not None and time.monotonic()<fin:
        app.processEvents();time.sleep(.01)
    assert b.analisis_pendiente is None
    assert v.pila.currentWidget()==v.informes and "IA + cálculo local" in v.informes.texto.toPlainText()
    assert "Proveedor único" in v.informes.texto.toPlainText()
    assert "25,71%" in v.informes.texto.toPlainText()
finally:ia_costos.analizar=original
print("OK 5 secciones, cálculo exacto, datos faltantes, JSON validado, llamada simulada y conexión PyQt6.")
