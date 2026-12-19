"""Punto único de conexiones entre ventanas, backend y transporte del agente A."""
if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from agentes.agente_a.backend.backend import BackendA
from agentes.agente_a.frontend.ventana import VentanaA


def crear(ident, cliente=None, nombre_usuario=""):
    ventana = VentanaA(ident)
    backend = BackendA(ident)
    backend.setParent(ventana)
    vistas = ventana.vistas
    directiva = vistas["directiva"]
    riesgo = vistas["riesgos"]
    prevencion = vistas["prevencion"]
    prevencion.actualizar.connect(backend.consultar_prevencion)
    prevencion.preparar.connect(backend.preparar_prevencion)
    backend.prevencion_actualizada.connect(prevencion.mostrar_datos)

    # FRONTEND → BACKEND: intenciones. Ninguna ventana accede al cliente.
    ventana.seleccion.connect(backend.seleccionar)
    ventana.nueva.connect(backend.crear_obra)
    backend.obras.connect(ventana.mostrar_obras)
    backend.reiniciar.connect(ventana.reiniciar_obra)
    ventana.solicitar_vista.connect(backend.abrir_vista)
    riesgo.preparar.connect(backend.preparar_riesgo)
    reprogramacion = vistas["reprogramacion"]
    riesgo.reprogramar.connect(backend.abrir_reprogramacion)
    ventana.planificacion.reprogramar.connect(backend.abrir_reprogramacion)
    reprogramacion.seleccionar.connect(backend.seleccionar_propuesta)
    reprogramacion.aprobar.connect(backend.aprobar_propuesta)
    reprogramacion.volver.connect(backend.abrir_plan)
    backend.propuesta_actualizada.connect(reprogramacion.mostrar)
    backend.riesgos_actualizados.connect(riesgo.mostrar)
    backend.riesgos_actualizados.connect(vistas["panel"].mostrar_riesgos)
    vistas["panel"].abrir_riesgos.connect(lambda: backend.abrir_vista("riesgos"))
    backend.borrador_riesgo.connect(lambda etapa,texto: (directiva.combo.setCurrentText(etapa),directiva.entrada.setText(texto)))
    directiva.enviar.connect(backend.comunicar)
    ventana.planificacion.cambio.connect(backend.cambiar)
    ventana.planificacion.confirmado.connect(backend.archivar)

    # BACKEND → FRONTEND: contenido, errores y navegación.
    backend.perfil.connect(ventana.mostrar_perfil)
    backend.navegar.connect(ventana.mostrar_vista)
    backend.aviso.connect(ventana.avisar)
    backend.conexion.connect(ventana.mostrar_conexion)
    backend.registrar.connect(backend.guardar_registro)
    backend.limpiar.connect(directiva.entrada.clear)
    backend.estado.connect(ventana.planificacion.estado.setText)
    backend.listo.connect(ventana.b_plan.setEnabled)
    backend.confirmar_archivo.connect(ventana.planificacion.confirmar_archivo)
    backend.gantt.connect(ventana.planificacion.mostrar_gantt)
    backend.gantt.connect(vistas["panel"].mostrar_gantt)
    backend.gantt.connect(vistas["area_plan"].mostrar_gantt)
    backend.informe.connect(ventana.mostrar_informe)
    backend.detalle_informe.connect(ventana.mostrar_detalle)

    # TRANSPORTE ↔ BACKEND: protocolo existente, sin cambios del servidor.
    if cliente is not None:
        backend.solicitar.connect(cliente.enviar)
        backend.enviar.connect(cliente.enviar_senal)
        cliente.senal_mensaje.connect(backend.mensaje)
        cliente.senal_conectados.connect(backend.conectados)
        cliente.senal_estado.connect(backend.registrar)
        cliente.finished.connect(backend.desconectado)
        cliente.senal_plan.connect(backend.recibir_plan)
        cliente.senal_prevencion.connect(backend.recibir_prevencion)

    backend.identificar(nombre_usuario)
    backend.iniciar()
    return ventana


if __name__ == "__main__":
    from agentes.lanzar import main
    main("A")
