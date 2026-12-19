if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from agentes.agente_f.backend.backend import BackendF
from agentes.agente_f.frontend.ventana import VentanaF


def crear(ident, cliente):
    ventana = VentanaF()
    backend = BackendF(ventana)
    ventana.seleccionar.connect(backend.seleccionar)
    ventana.crear.connect(backend.crear)
    backend.sugerir.connect(ventana.sugerir)
    backend.resultado.connect(ventana.mostrar)
    backend.ocupado.connect(ventana.boton.setDisabled)
    backend.solicitar.connect(cliente.enviar)
    cliente.senal_usuario.connect(backend.recibir)
    cliente.finished.connect(backend.desconectado)
    backend.seleccionar("A")
    return ventana


if __name__ == "__main__":
    from agentes.lanzar import main
    main("F")
