"""Conexiones entre la interfaz, el backend y el cliente del agente."""
if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from agentes.agente_b.backend.backend import BackendB
from agentes.agente_b.frontend.ventana import VentanaB


def crear(ident, cliente=None):
    ventana = VentanaB(ident)
    backend = BackendB(ident)
    backend.setParent(ventana)
    ventana.botones["panel"].clicked.connect(backend.volver)
    ventana.reportes.enviar.connect(backend.comunicar)
    riesgo = ventana.vistas["riesgos"]
    riesgo.evaluar.connect(backend.evaluar_riesgo)
    riesgo.reportar.connect(backend.reportar_riesgo)
    backend.riesgo.connect(riesgo.mostrar)
    backend.pronostico.connect(lambda dias: ventana.panel.pronostico.setText(f"Atraso total previsto en Gantt: {dias} días"))
    backend.error_riesgo.connect(riesgo.error)
    backend.navegar.connect(ventana.mostrar_vista)
    backend.aviso.connect(ventana.avisar)
    backend.conexion.connect(ventana.mostrar_conexion)
    backend.registrar.connect(ventana.mensajes.log.appendPlainText)
    backend.limpiar.connect(ventana.entrada.clear)
    ventana.b_plan.clicked.connect(backend.abrir_plan)
    backend.estado.connect(ventana.planificacion.estado.setText)
    backend.listo.connect(ventana.habilitar)
    informes = ventana.informes
    ventana.abrir_informes.connect(backend.abrir_informes)
    informes.crear.connect(backend.guardar_informe)
    informes.actualizar.connect(backend.preparar)
    informes.cambiar.connect(backend.cambiar)
    informes.anterior.clicked.connect(backend.anterior)
    informes.siguiente.clicked.connect(backend.siguiente)
    informes.lista.currentRowChanged.connect(backend.ver)
    backend.nota.connect(informes.estado.setText)
    backend.habilitar.connect(informes.guardar.setEnabled)
    backend.pestana.connect(informes.mostrar_pestana)
    backend.historial.connect(informes.mostrar_historial)
    backend.detalle.connect(informes.detalle.setPlainText)
    backend.borrador.connect(informes.mostrar_borrador)
    ventana.etapa.edicion.connect(backend.editar)
    ventana.planificacion.editar.connect(backend.evaluar)
    ventana.planificacion.guardar_metas.connect(backend.guardar)
    backend.cargar.connect(ventana.planificacion.mostrar_metas)
    backend.estado_meta.connect(ventana.planificacion.mostrar_estado)
    backend.nombre_plan.connect(ventana.etapa.estado.setText)
    backend.campos.connect(ventana.etapa.mostrar_campos)
    backend.campos.connect(lambda *_: ventana.mostrar_actividad(backend.actividad))
    backend.previa.connect(ventana.panel.anterior.setText)
    jornada=ventana.vistas['ia']
    ventana.botones['ia'].clicked.connect(lambda: jornada.leer() if jornada.version is None and not jornada.pendiente else None)
    if cliente is not None:
        jornada.solicitar.connect(cliente.enviar)
        cliente.senal_jornada.connect(jornada.recibir)
        cliente.senal_jornada.connect(ventana.vistas['asistencia'].mostrar)
        ventana.botones['asistencia'].clicked.connect(lambda: jornada.leer() if jornada.version is None and not jornada.pendiente else None)
        backend.solicitar.connect(cliente.enviar)
        backend.enviar.connect(cliente.enviar_senal)
        cliente.senal_mensaje.connect(backend.mensaje)
        cliente.senal_conectados.connect(backend.conectados)
        cliente.senal_estado.connect(backend.registrar)
        cliente.finished.connect(backend.desconectado)
        cliente.senal_plan.connect(backend.recibir_plan)
        cliente.senal_plan.connect(ventana.mostrar_obra)
        cliente.senal_informes.connect(backend.recibir_informes)
    else:
        jornada.estado.setText('Conecta al servidor para guardar y actualizar jornadas.')
    backend.iniciar()
    return ventana


if __name__ == "__main__":
    from agentes.lanzar import main
    main("B1")
