if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from agentes.agente_0.backend.backend import Backend0
from agentes.agente_0.frontend.ventana import Ventana0


def crear(ident, cliente):
    ventana = Ventana0()
    backend = Backend0(ventana)
    ventana.seleccionar.connect(backend.seleccionar)
    ventana.evaluar.connect(backend.calificar)
    backend.opciones.connect(ventana.listar)
    backend.detalle.connect(ventana.mostrar)
    backend.aviso.connect(ventana.estado.setText)
    backend.limpiar.connect(ventana.limpiar)
    backend.solicitar.connect(cliente.enviar)
    cliente.senal_obras.connect(backend.recibir)
    return ventana


if __name__ == "__main__":
    from agentes.lanzar import main
    main("0")
