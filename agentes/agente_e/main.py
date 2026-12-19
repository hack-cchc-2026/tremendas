"""Conexiones entre la interfaz, el backend y el cliente del agente."""
if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from agentes.agente_e.backend.backend import BackendE
from agentes.agente_e.frontend.ventana import VentanaE


def crear(ident, cliente=None):
    ventana = VentanaE(ident)
    backend = BackendE(ident)
    backend.setParent(ventana)
    vistas = ventana.vistas
    voz = vistas["voz"]
    formulario = vistas["formulario"]
    ventana.volver.clicked.connect(backend.volver)
    backend.cerrar.connect(ventana.close)
    vistas["menu"].navegar.connect(backend.navegar)
    vistas["entrada"].confirmar.connect(backend.marcar)
    vistas["salida"].confirmar.connect(backend.marcar)
    vistas["categorias"].elegir.connect(backend.elegir)
    vistas["categorias"].voz.connect(backend.abrir_voz)
    voz.usar.connect(backend.usar_voz)
    voz.alternar.connect(backend.alternar)
    voz.edicion.connect(backend.validar_voz)
    formulario.revisar.connect(backend.revisar)
    vistas["revision"].confirmar.connect(backend.confirmar)
    backend.pantalla.connect(ventana.mostrar_vista)
    backend.aviso.connect(ventana.mostrar_aviso)
    backend.limpiar.connect(ventana.limpiar)
    backend.hora.connect(ventana.mostrar_hora)
    backend.jornada.connect(vistas["menu"].mostrar_jornada)
    backend.asistencia.connect(vistas["asistencia"].mostrar_registro)
    backend.error.connect(formulario.error.setText)
    backend.categoria.connect(formulario.titulo.setText)
    backend.revision.connect(vistas["revision"].mostrar_datos)
    backend.reiniciar_voz.connect(voz.reiniciar)
    backend.grabando.connect(voz.grabando)
    backend.ejemplo.connect(voz.mostrar_ejemplo)
    backend.contador.connect(voz.contador.setText)
    backend.habilitar.connect(voz.siguiente.setEnabled)
    backend.transcripcion.connect(formulario.descripcion.appendPlainText)
    if cliente is not None:
        backend.servidor=True
        backend.solicitar_jornada.connect(cliente.enviar)
        cliente.senal_jornada.connect(backend.recibir_jornada)
        cliente.finished.connect(lambda: backend.aviso.emit('Sin conexión: no se puede confirmar asistencia.'))
        backend.solicitar_jornada.emit(dict(tipo='JORNADA',accion='estado'))
        cliente.senal_mensaje.connect(backend.mensaje)
    backend.iniciar()
    return ventana


if __name__ == "__main__":
    from agentes.lanzar import main
    main("E1")
