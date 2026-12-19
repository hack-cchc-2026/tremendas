"""Conexiones entre la interfaz, el backend y el cliente del agente."""
if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from agentes.agente_c.backend.backend import BackendC
from agentes.agente_c.frontend.ventana import VentanaC


def crear(ident, cliente=None):
    ventana = VentanaC(ident)
    backend = BackendC(ident)
    backend.setParent(ventana)
    ventana.volver.clicked.connect(backend.volver)
    ventana.enviar.connect(backend.comunicar)
    backend.navegar.connect(ventana.mostrar_vista)
    backend.aviso.connect(ventana.avisar)
    backend.conexion.connect(ventana.mostrar_conexion)
    backend.registrar.connect(ventana.log.appendPlainText)
    backend.limpiar.connect(ventana.entrada.clear)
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
    ventana.fase.valueChanged.connect(backend.cambiar_etapa)
    ventana.edicion.connect(backend.actualizar)
    backend.montos.connect(ventana.mostrar_montos)
    backend.balance.connect(ventana.saldo.setText)
    backend.exceso.connect(ventana.cambiar_color)
    backend.indicadores.connect(ventana.mostrar_indicadores)
    ventana.solicitar_impacto.connect(backend.abrir_impacto)
    ventana.impacto.solicitar_gantt.connect(backend.cargar_gantt_costos)
    ventana.impacto.calcular.connect(backend.calcular_impacto)
    ventana.impacto.invalidar.connect(backend.invalidar_impacto)
    ventana.informe_impacto.connect(backend.informe_impacto)
    backend.contexto_impacto.connect(ventana.impacto.mostrar_contexto)
    backend.gantt_costos.connect(ventana.impacto.gantt)
    backend.resultado_impacto.connect(ventana.impacto.mostrar)
    backend.error_impacto.connect(ventana.impacto.error)
    ventana.solicitar_simulacion.connect(backend.abrir_simulacion)
    ventana.simulacion.calcular.connect(backend.simular)
    ventana.simulacion.invalidar.connect(backend.invalidar_simulacion)
    informes.solicitar_analisis.connect(backend.abrir_analisis)
    ventana.analisis.analizar.connect(backend.analizar)
    backend.contexto_analisis.connect(ventana.analisis.mostrar_contexto)
    backend.estado_analisis.connect(ventana.analisis.mostrar_estado)
    ventana.informe_simulado.connect(lambda observacion: backend.abrir_informes("", observacion))
    backend.contexto.connect(ventana.simulacion.mostrar_contexto)
    backend.resultado.connect(ventana.simulacion.mostrar)
    backend.error_simulacion.connect(ventana.simulacion.error)
    if cliente is not None:
        backend.solicitar.connect(cliente.enviar)
        backend.enviar.connect(cliente.enviar_senal)
        cliente.senal_mensaje.connect(backend.mensaje)
        cliente.senal_conectados.connect(backend.conectados)
        cliente.senal_estado.connect(backend.registrar)
        cliente.finished.connect(backend.desconectado)
        cliente.senal_informes.connect(backend.recibir_informes)
        cliente.senal_plan.connect(backend.recibir_gantt_costos)
    backend.iniciar()
    return ventana


if __name__ == "__main__":
    from agentes.lanzar import main
    main("C")

