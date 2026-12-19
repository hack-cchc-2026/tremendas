"""Conexiones entre la interfaz, el backend y el cliente del agente."""
if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from agentes.agente_a.backend.backend import BackendA
from agentes.agente_a.frontend.ventana import VentanaA


def crear(ident, cliente=None):
    ventana = VentanaA(ident)
    backend = BackendA(ident)
    backend.setParent(ventana)
    ventana.volver.clicked.connect(backend.volver)
    ventana.enviar.connect(backend.comunicar)
    backend.navegar.connect(ventana.mostrar_vista)
    backend.aviso.connect(ventana.avisar)
    backend.conexion.connect(ventana.mostrar_conexion)
    backend.registrar.connect(ventana.log.appendPlainText)
    backend.limpiar.connect(ventana.entrada.clear)
    ventana.b_plan.clicked.connect(backend.abrir_plan)
    backend.estado.connect(ventana.planificacion.estado.setText)
    backend.listo.connect(ventana.b_plan.setEnabled)
    ventana.planificacion.cambio.connect(backend.cambiar)
    ventana.planificacion.confirmado.connect(backend.archivar)
    backend.confirmar_archivo.connect(ventana.planificacion.confirmar_archivo)
    backend.gantt.connect(ventana.planificacion.mostrar_gantt)
    backend.informe.connect(ventana.mostrar_informe)
    if cliente is not None:
        backend.solicitar.connect(cliente.enviar)
        backend.enviar.connect(cliente.enviar_senal)
        cliente.senal_mensaje.connect(backend.mensaje)
        cliente.senal_conectados.connect(backend.conectados)
        cliente.senal_estado.connect(backend.registrar)
        cliente.finished.connect(backend.desconectado)
        cliente.senal_plan.connect(backend.recibir_plan)
    backend.iniciar()
    return ventana


if __name__ == "__main__":
    from agentes.lanzar import main
    main("A")
