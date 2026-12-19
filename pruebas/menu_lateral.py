"""Prueba de navegación real de los agentes de escritorio."""
import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PyQt6.QtWidgets import QApplication
from agentes.agente_b.main import crear as crear_b
from agentes.agente_c.main import crear as crear_c
from agentes.agente_d.main import crear as crear_d
from agentes.agente_0.frontend.ventana import Ventana0
from agentes.agente_f.frontend.ventana import VentanaF

def main():
    app = QApplication.instance() or QApplication([])
    b = crear_b("B1")
    c = crear_c("C")
    d = crear_d("D")
    for clave in ("panel","etapa","trabajadores","asistencia","riesgos","reportes","ia","mensajes"):
        b.botones[clave].click()
        assert b.pila.currentWidget() is b.vistas[clave], clave
        assert b.botones[clave].property("activo")
    for clave in ("impacto","simulacion","analisis","panel"):
        c.menu.botones[clave].click()
        assert c.pila.currentWidget() is getattr(c, clave), clave
        assert c.menu.botones[clave].property("activo")
    c.menu.botones["impacto"].click()
    c.impacto.mano.setValue(12345)
    c.menu.botones["impacto"].click()
    assert c.impacto.mano.value() == 12345, "No reiniciar al pulsar el activo"
    d.mostrar_conexion(["A"],"Conectado",True)
    d.b_informes.click()
    assert d.pila.currentWidget() is d.informes
    d.volver.click()
    assert d.pila.currentWidget() is d.panel
    s = Ventana0()
    s.menu.botones["calidad"].click()
    assert s.pila.currentIndex() == 1
    s.menu.botones["panel"].click()
    assert s.pila.currentIndex() == 0
    f = VentanaF()
    f.menu.botones["crear"].click()
    assert f.menu.botones["crear"].property("activo")
    print("OK navegación y selección de menú B, C, D, 0 y F")

if __name__ == "__main__":
    main()
