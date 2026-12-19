"""Motor, persistencia y flujo de ventanas por TCP, en una base temporal."""
import os, sys, socket, tempfile, time, sqlite3
from pathlib import Path
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PyQt6.QtWidgets import QApplication
from comun.modelos import Actividad, CartaGantt
from comun.reprogramacion import proponer, huella
from servidor import almacen, plan, usuarios
from servidor.main import Bus, Manejador
from agentes.lanzar import VENTANAS, Cliente
from agentes.agente_a.backend.backend import BackendA
from agentes.agente_b.backend.backend import BackendB
import comun.cliente as transporte

carta = CartaGantt([Actividad("Preliminares","B1",10,2,20),Actividad("Obra gruesa","B2",15),Actividad("Instalaciones","B3",5)])
p = proponer(carta, "B1", 7)
assert (p["total_actual"],p["total_nuevo"],p["diferencia"]) == (32,37,5)
assert p["filas"][1]["nuevo_inicio"] == 18 and p["filas"][2]["nuevo_inicio"] == 33
carta.actividades[0].atraso_programado_dias = 7
assert proponer(carta,"B1",3)["diferencia"] == -4
def rechaza(f):
    try: f()
    except ValueError: return
    raise AssertionError("Se esperaba rechazo")
rechaza(lambda:proponer(carta,"B1",1))
rechaza(lambda:proponer(carta,"B1",7))
carta.actividades[1].avance_manual=5
rechaza(lambda:proponer(carta,"B1",9))
carta.actividades[1].avance_manual=0
carta.actividades[2].duracion_estimada_dias=None
rechaza(lambda:proponer(carta,"B1",9))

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
    with sqlite3.connect(almacen.RUTA) as db:
        db.executemany("UPDATE actividades SET duracion=?,atraso=?,avance=? WHERE numero=?",
                       [(10,2,20,1),(15,0,0,2),(5,0,0,3)])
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
        ba=a.findChild(BackendA);bb=b.findChild(BackendB)
        esperar(lambda:a.b_plan.isEnabled() and b.b_plan.isEnabled() and "A" in bb.destinos)
        r=b.vistas["riesgos"]
        r.requerida.setValue(10);r.minima.setValue(6);r.disponible.setValue(0)
        r.detenida.setChecked(True);r.confirmar.setChecked(True)
        r.atraso_previsto.setValue(7);r.calcular.click();r.enviar.click()
        esperar(lambda:ba.propuesta is not None)
        ar=a.vistas["riesgos"];ar.b_reprogramar.click()
        v=a.vistas["reprogramacion"]
        assert a.pila.currentWidget()==v and v.aplicar.isEnabled()
        assert v.tabla.item(1,2).text()=="18–32"
        assert plan.gestionar("A",{},set())["actividades"][0]["atraso_programado_dias"]==0
        solicitud=dict(accion="reprogramar",obra=1,etapa="B1",atraso_total=7,huella=ba.propuesta["huella"])
        rechaza(lambda:plan.gestionar("B1",solicitud,set()))
        v.aprobar.emit() # la confirmación visual emite exactamente esta señal
        esperar(lambda:ba.carta.actividades[0].atraso_programado_dias==7 and bb.actividad.atraso_programado_dias==7)
        assert ba.carta.actividades[0].atraso_dias==2 and ba.carta.actividades[0].avance==20
        assert not v.aplicar.isEnabled() and ba.propuesta is None
        rechaza(lambda:plan.gestionar("A",solicitud,set()))
        # B registra avance/atraso real sin eliminar el pronóstico aprobado.
        bb.editar(10,3,25)
        esperar(lambda:ba.carta.actividades[0].atraso_dias==3)
        assert ba.carta.actividades[0].atraso_proyectado==7
        # Una recuperación confirmada permite reducir la previsión, no el atraso real.
        r.disponible.setValue(10);r.detenida.setChecked(False)
        r.atraso_previsto.setValue(3);r.calcular.click();r.enviar.click()
        esperar(lambda:ba.propuesta is not None and ba.propuesta["diferencia"]==-4)
        v.aprobar.emit()
        esperar(lambda:ba.carta.actividades[0].atraso_programado_dias==3)
        with sqlite3.connect(almacen.RUTA) as db:
            assert db.execute("SELECT antes,despues FROM reprogramaciones ORDER BY id").fetchall()==[(2,7),(7,3)]
        a.nueva.emit("Otra obra")
        esperar(lambda:ba.obra==2)
        assert ba.propuesta is None and not v.aplicar.isEnabled()
        a.seleccion.emit(1)
        esperar(lambda:ba.obra==1)
        assert ba.carta.actividades[0].atraso_programado_dias==3
        print("OK motor, permisos, simulación sin escritura, aprobación, persistencia, versión obsoleta, recuperación y separación por obra.")
    finally:
        for cli in clis:cli.desconectar();cli.wait(2000)
        for v in ventanas:v.close()
