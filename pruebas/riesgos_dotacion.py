"""Flujo real B→A con la obra del servidor, sin tocar datos externos."""
import os,sys,socket,tempfile,time
from pathlib import Path
os.environ.setdefault("QT_QPA_PLATFORM","offscreen")
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from PyQt6.QtWidgets import QApplication
from comun.riesgos_dotacion import Dotacion,evaluar
from servidor import almacen,usuarios
from servidor.main import Bus,Manejador
from agentes.lanzar import VENTANAS,Cliente
from agentes.agente_b.backend.backend import BackendB
import comun.cliente as transporte

assert evaluar(Dotacion(10,6,0,True),35,2)["nivel"]=="CRÍTICO"
assert evaluar(Dotacion(10,6,8,False),35,0)["nivel"]=="ALTO"
assert evaluar(Dotacion(10,6,10,False),35,0)["nivel"]=="CONTROLADO"
assert evaluar(Dotacion(10,6,0,False),100,0)["nivel"]=="CERRADO"
assert evaluar(Dotacion(10,6,10,True),35,0)["nivel"]=="ALTO"
try: Dotacion(5,6,0,False)
except ValueError: pass
else: raise AssertionError("Mínimo imposible")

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
        for ident in ("A","B1"):
            usuarios.crear("F",dict(rol=ident[0],identificador=ident,correo=ident+"@test.invalid"))
            cli=Cliente(ident);v=VENTANAS[ident[0]](ident,cli)
            clis.append(cli);ventanas.append(v)
            cli.start();Manejador(s.accept()[0],bus).start()
            cli.enviar(dict(tipo="REGISTRO",origen=ident,clave="1234",nueva="Prueba-riesgos-456"))
            esperar(lambda:ident in bus.conex)
        a,b=ventanas
        esperar(lambda:a.b_plan.isEnabled() and b.b_plan.isEnabled() and "A" in b.findChild(BackendB).destinos)
        b.botones["riesgos"].click()
        r=b.vistas["riesgos"]
        r.requerida.setValue(10);r.minima.setValue(6);r.disponible.setValue(0)
        r.detenida.setChecked(True);r.confirmar.setChecked(True)
        r.calcular.click()
        assert "CRÍTICO" in r.estado.text()
        r.enviar.click()
        ar=a.vistas["riesgos"]
        esperar(lambda:len(ar.filas)==1 and ar.filas[0]["nivel"]=="CRÍTICO")
        assert ar.filas[0]["brecha"]==10 and ar.filas[0]["minimo_falta"]==6
        assert "1 críticas" in a.panel.estado_riesgo.text()
        a.botones["riesgos"].click()
        assert a.pila.currentWidget()==ar
        ar.boton.click()
        assert a.pila.currentWidget()==a.vistas["directiva"]
        assert a.combo.currentText()=="B1" and a.entrada.text()
        # La preparación no envía una directiva automáticamente.
        assert "proponer recuperación" in a.entrada.text()
        a.nueva.emit("Segunda obra")
        esperar(lambda:a.obras.currentData()==2)
        assert not ar.filas
        a.seleccion.emit(1)
        esperar(lambda:a.obras.currentData()==1 and len(ar.filas)==1)
        r.disponible.setValue(10);r.detenida.setChecked(False)
        r.calcular.click();r.enviar.click()
        esperar(lambda:ar.filas[0]["nivel"]=="CONTROLADO")
        assert "0 alertas" in a.panel.estado_riesgo.text()
        print("OK motor, reporte crítico, preparación de directiva, separación por obra y recuperación.")
    finally:
        for cli in clis:cli.desconectar();cli.wait(2000)
        for v in ventanas:v.close()
