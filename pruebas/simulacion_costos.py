"""Control de costos: fórmulas y flujo C→A, guardado real en SQLite."""
import os,sys,socket,tempfile,time
from pathlib import Path
os.environ.setdefault("QT_QPA_PLATFORM","offscreen")
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from PyQt6.QtWidgets import QApplication
from comun.costos import indicadores,simular,MEDIDAS
from servidor import almacen,usuarios
from servidor.main import Bus,Manejador
from agentes.lanzar import VENTANAS,Cliente
from agentes.agente_c.backend.backend import BackendC
import comun.cliente as transporte

assert indicadores(100,115)["sobrecosto_pct"]==15
assert indicadores(100,80)["sobrecosto_pct"]==0
assert indicadores(0,20)["sobrecosto_pct"] is None
r=simular(10_000_000,5_000_000,6_000_000,MEDIDAS[0],300_000,900_000)
assert (r["sin_medida"],r["con_medida"],r["pct_base"],r["pct_medida"],r["neto"],r["diferencia_pp"])==(11_000_000,10_400_000,10,4,600_000,6)
assert simular(100,120,50,MEDIDAS[0],0,50)["con_medida"]==120
assert simular(100,100,50,MEDIDAS[0],20,10)["neto"]==-10
assert simular(0,10,50,MEDIDAS[0],20,10)["pct_medida"] is None
for args in ((100,50,-1,MEDIDAS[0],0,0),(100,50,10,MEDIDAS[0],0,11)):
    try:simular(*args)
    except ValueError:pass
    else:raise AssertionError("Supuesto inválido admitido")

app=QApplication([])
def esperar(f):
    fin=time.monotonic()+6
    while time.monotonic()<fin:
        app.processEvents()
        if f():return
        time.sleep(.01)
    raise AssertionError("Tiempo agotado")

with tempfile.TemporaryDirectory() as tmp,socket.socket() as s:
    almacen.RUTA=Path(tmp)/"test.db"
    bus=Bus()
    s.bind(("127.0.0.1",0));s.listen();s.settimeout(4)
    transporte.PUERTO=s.getsockname()[1]
    clis=[];ventanas=[]
    try:
        for ident in ("A","C"):
            usuarios.crear("F",dict(rol=ident[0],identificador=ident,correo=ident+"@test.invalid"))
            cli=Cliente(ident);v=VENTANAS[ident[0]](ident,cli)
            clis.append(cli);ventanas.append(v)
            cli.start();Manejador(s.accept()[0],bus).start()
            cli.enviar(dict(tipo="REGISTRO",origen=ident,clave="1234",nueva="Prueba-costos-456"))
            esperar(lambda:ident in bus.conex)
        a,c=ventanas
        backend=c.findChild(BackendC)
        esperar(lambda:c.b_enviar.isEnabled() and a.b_plan.isEnabled())
        c.presupuesto.setValue(10000000);c.gasto.setValue(5000000)
        c.b_simular.click();v=c.simulacion
        v.pendiente.setValue(6000000);v.costo.setValue(300000);v.ahorro.setValue(900000)
        v.emitir()
        assert v.tabla.item(2,1).text()=="10,00%" and v.tabla.item(2,2).text()=="4,00%"
        assert c.gasto.value()==5000000
        # Debe invalidarse el escenario si cambia un supuesto.
        v.ahorro.setValue(1000000)
        assert not v.b_informe.isEnabled() and 1 not in backend.escenarios
        v.ahorro.setValue(900000);v.emitir()
        v.b_informe.click()
        assert c.pila.currentWidget()==c.informes
        contenido=c.informes.texto.toPlainText()
        assert "10,00%" in contenido and "4,00%" in contenido and "600.000" in contenido
        c.informes.guardar.click()
        esperar(lambda:c.informes.lista.count()==1)
        assert "## 3. Simulación de Ganancia" in c.informes.detalle.toPlainText()
        c.volver.click();c.combo.setCurrentText("A");c.b_enviar.click()
        esperar(lambda:"10,00%" in a.vistas["costos"].texto.text())
        assert "4,00%" in a.vistas["costos"].texto.text()
        c.fase.setValue(2);assert c.gasto.value()==0 and 2 not in backend.escenarios
        c.fase.setValue(1);assert c.gasto.value()==5000000 and 1 in backend.escenarios
        c.gasto.setValue(6000000);assert 1 not in backend.escenarios
        print("OK porcentajes, simulaciones, invalidación, informes SQLite, C→A y aislamiento de etapas.")
    finally:
        for cli in clis:cli.desconectar();cli.wait(2000)
        for v in ventanas:v.close()
