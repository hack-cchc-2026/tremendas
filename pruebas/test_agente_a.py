"""Prueba de la navegación y señales del agente A sin servidor real."""
import os
import sys
from pathlib import Path
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PyQt6.QtWidgets import QApplication
from agentes.agente_a.main import crear
from agentes.agente_a.backend.backend import BackendA


def main():
    app = QApplication.instance() or QApplication([])
    ventana = crear("A", nombre_usuario="Sofia.demo")
    assert ventana.nombre_usuario.text() == "Sofia.demo"
    assert ventana.avatar.text() == "S"
    backend = ventana.findChild(BackendA)
    backend.conectados(["A", "B1", "B2", "C", "D", "E1"])
    assert "E1" not in backend.destinos
    backend.recibir_plan(dict(accion="leer", obra=1, obras=[dict(id=1,nombre="Obra de ejemplo")], actividades=[
        dict(nombre="Obras preliminares", responsable="B1", duracion_estimada_dias=7,
             atraso_dias=0, avance_manual=100, metas=[]),
        dict(nombre="Obra gruesa", responsable="B2", duracion_estimada_dias=21,
             atraso_dias=2, avance_manual=55, metas=[]),
        dict(nombre="Instalaciones", responsable="B3", duracion_estimada_dias=14,
             atraso_dias=0, avance_manual=0, metas=[]),
    ]))
    assert ventana.panel.cronograma.total == 44
    assert ventana.vistas["area_plan"].tabla.rowCount() == 3
    assert len({id(v) for v in ventana.vistas.values()}) == len(ventana.vistas)
    for nombre, boton in ventana.botones.items():
        boton.click()
        assert ventana.pila.currentWidget() is ventana.vistas[nombre]
    for origen, cuerpo in [("B1","Avance de ejemplo"), ("B2","Otro avance"),
                           ("C","Costo de ejemplo"), ("D","Seguridad de ejemplo")]:
        backend.mensaje(dict(origen=origen, cuerpo=cuerpo, hora="10:00"))
    assert "B1" in backend.informes_recibidos and "B2" in backend.informes_recibidos
    assert ventana.panel.informes["C"].text() == "C · Costo de ejemplo"
    assert ventana.vistas["prevencion"].texto.text() == "D · Seguridad de ejemplo"
    envios = []
    backend.enviar.connect(lambda *args: envios.append(args))
    directiva = ventana.vistas["directiva"]
    directiva.combo.setCurrentText("C")
    directiva.entrada.setText(" ")
    directiva.boton.click()
    assert not envios
    directiva.entrada.setText("Revisar presupuesto")
    directiva.boton.click()
    assert len(envios) == 1 and envios[0][0] == "C"
    assert not directiva.entrada.text()
    backend.comunicar("E1", "No permitido")
    assert len(envios) == 1
    backend.desconectado()
    assert not directiva.boton.isEnabled()
    assert ventana.pila.currentWidget() is ventana.panel
    ventana.close()
    app.processEvents()
    print("OK: navegación, Gantt, informes, directivas y desconexión.")


if __name__ == "__main__":
    main()
