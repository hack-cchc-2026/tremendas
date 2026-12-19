import os
import sys

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from PyQt6.QtWidgets import QApplication

from comun.cliente import Cliente
from comun.permisos import valido
from agentes.agente_a.main import crear as crear_a
from agentes.agente_b.main import crear as crear_b
from agentes.agente_c.main import crear as crear_c
from agentes.agente_d.main import crear as crear_d
from agentes.agente_e.main import crear as crear_e

VENTANAS = {"A": crear_a, "B": crear_b, "C": crear_c, "D": crear_d, "E": crear_e}


def main(predeterminado=None):
    if predeterminado and len(sys.argv) == 1:
        sys.argv.append(predeterminado)
    if (len(sys.argv) != 2 or not valido(sys.argv[1].upper())):
        print("Uso: python lanzar.py <id>   (A, B1, B2, C, D, E1, E2...)")
        sys.exit(1)

    ident = sys.argv[1].upper()
    app = QApplication([])

    cliente = Cliente(ident)
    ventana = VENTANAS[ident[0]](ident, cliente)
    cliente.start()
    ventana.show()
    resultado = app.exec()
    cliente.desconectar()
    cliente.wait()
    sys.exit(resultado)


if __name__ == "__main__":
    main()
