import os
import sys

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from PyQt6.QtWidgets import QApplication

from comun.cliente import Cliente
from comun.acceso import Inicio, Acceso
from agentes.agente_0.main import crear as crear_0
from agentes.agente_f.main import crear as crear_f
from agentes.agente_a.main import crear as crear_a
from agentes.agente_b.main import crear as crear_b
from agentes.agente_c.main import crear as crear_c
from agentes.agente_d.main import crear as crear_d
from agentes.agente_e.main import crear as crear_e

VENTANAS = {"0": crear_0, "A": crear_a, "B": crear_b, "C": crear_c, "D": crear_d, "E": crear_e, "F": crear_f}


def main(predeterminado=None):
    ident = sys.argv[1] if len(sys.argv) > 1 else predeterminado or ""
    terreno = predeterminado == "E1" or ident.upper() == "E"
    if ident.upper() == "E":
        ident = ""
    app = QApplication([])
    from comun.tema_nexoobra import cargar_fuentes
    cargar_fuentes()

    cliente = Cliente(ident)
    login = Inicio(ident, movil=terreno)
    acceso = Acceso(ident)
    login.ingresar.connect(acceso.ingresar)
    login.guardar.connect(acceso.guardar)
    acceso.solicitar.connect(cliente.enviar)
    acceso.ocupado.connect(login.bloquear)
    acceso.error.connect(login.estado.setText)
    acceso.cambiar.connect(login.mostrar_cambio)
    cliente.senal_acceso.connect(acceso.respuesta)
    cliente.senal_estado.connect(login.estado.setText)
    cliente.senal_listo.connect(lambda: login.bloquear(False))
    cliente.finished.connect(lambda: login.bloquear(True))

    def abrir(codigo):
        cliente.id = codigo
        app.ventana = (crear_a(codigo, cliente, nombre_usuario=acceso.ident)
                       if codigo == "A" else VENTANAS[codigo[0]](codigo, cliente))
        if codigo != "A":
            app.ventana.mostrar_perfil(acceso.ident)
        cliente.finished.connect(app.ventana.close)
        app.ventana.show()
        login.accept()

    acceso.aceptado.connect(abrir)
    login.rejected.connect(app.quit)
    cliente.start()
    login.show()
    resultado = app.exec()
    cliente.desconectar()
    cliente.wait()
    sys.exit(resultado)


if __name__ == "__main__":
    main()
