import os
import sys

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from PyQt6.QtWidgets import QApplication

from comun.cliente import Cliente
from comun.permisos import valido
from agentes.agente_a.frontend.ventana import VentanaA
from agentes.agente_b.frontend.ventana import VentanaB
from agentes.agente_c.frontend.ventana import VentanaC
from agentes.agente_d.frontend.ventana import VentanaD
from agentes.agente_e.frontend.ventana import VentanaE

VENTANAS = {"A": VentanaA, "B": VentanaB, "C": VentanaC, "D": VentanaD, "E": VentanaE}


def main():
    if (len(sys.argv) != 2 or not valido(sys.argv[1].upper())):
        print("Uso: python lanzar.py <id>   (A, B1, B2, C, D, E1, E2...)")
        sys.exit(1)

    ident = sys.argv[1].upper()
    app = QApplication([])

    cliente = Cliente(ident)
    ventana = VENTANAS[ident[0]](ident)

    ventana.senal_enviar.connect(cliente.enviar_senal)
    cliente.senal_conectados.connect(ventana.recibir_conectados)
    cliente.senal_mensaje.connect(ventana.recibir_mensaje)
    cliente.senal_estado.connect(ventana.recibir_estado)
    cliente.finished.connect(ventana.desconectado)

    if ident[0] in "BCD":
        ventana.informes.solicitar.connect(cliente.enviar)
        cliente.senal_informes.connect(ventana.informes.recibir)
    if ident[0] in "AB":
        ventana.plan.connect(cliente.enviar)
        cliente.senal_plan.connect(ventana.planificacion.recibir)
    ventana.rcd.solicitar.connect(cliente.enviar)
    cliente.senal_rcd.connect(ventana.rcd.recibir)
    cliente.start()
    ventana.show()
    resultado = app.exec()
    cliente.desconectar()
    cliente.wait()
    sys.exit(resultado)


if __name__ == "__main__":
    main()

