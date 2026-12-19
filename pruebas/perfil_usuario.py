"""Comprueba el perfil de sesión en cada rol sin conectar al servidor."""
import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PyQt6.QtWidgets import QApplication
from agentes.agente_a.main import crear as crear_a
from agentes.agente_b.main import crear as crear_b
from agentes.agente_c.main import crear as crear_c
from agentes.agente_d.main import crear as crear_d
from agentes.agente_e.main import crear as crear_e
from agentes.agente_0.frontend.ventana import Ventana0
from agentes.agente_f.frontend.ventana import VentanaF


def main():
    app = QApplication.instance() or QApplication([])
    a = crear_a("A", nombre_usuario="direccion.demo")
    assert a.nombre_usuario.text() == "direccion.demo"
    assert a.avatar.text() == "D"
    ventanas = [
        (crear_b("B7"), "planificador.demo", "B7"),
        (crear_c("C"), "costos.demo", "C"),
        (crear_d("D"), "prevencion.demo", "D"),
        (crear_e("E1"), "obrero.demo", "E1"),
        (Ventana0(), "direccion.demo", "0"),
        (VentanaF(), "admin.demo", "F"),
    ]
    for ventana, usuario, ident in ventanas:
        assert ventana.perfil_usuario.avatar.text() == "—"
        ventana.mostrar_perfil(usuario)
        perfil = ventana.perfil_usuario
        assert perfil.nombre.text() == usuario
        assert perfil.avatar.text() == usuario[0].upper()
        assert perfil.codigo == ident
        assert perfil.nombre.toolTip() == usuario
        ventana.mostrar_perfil("a" * 40)
        assert perfil.nombre.toolTip() == "a" * 40
        ventana.mostrar_perfil("")
        assert perfil.avatar.text() == "—"
    print("OK: usuario, rol, avatar y nombres largos en todos los agentes.")


if __name__ == "__main__":
    main()
