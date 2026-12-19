from PyQt6.QtCore import pyqtSignal
from comun import modelos
from comun.riesgos_dotacion import Dotacion, evaluar as evaluar_dotacion
from comun.backend import BackendInformes


class BackendB(BackendInformes):
    titulo = "Control de etapa"
    riesgo = pyqtSignal(dict)
    pronostico = pyqtSignal(int)
    error_riesgo = pyqtSignal(str)
    previa = pyqtSignal(str)
    campos = pyqtSignal(int, int, int, bool)
    nombre_plan = pyqtSignal(str)
    estado = pyqtSignal(str)
    cargar = pyqtSignal(str, list)
    estado_meta = pyqtSignal(int, str)
    listo = pyqtSignal(bool)

    def __init__(self, ident):
        super().__init__(ident)
        self.etapa_previa = "B" + str(int(ident[1:]) - 1)
        self.actividad = modelos.Actividad("Etapa " + ident, ident)
        self.pendientes = []

    def iniciar(self):
        super().iniciar()
        self.previa.emit("Inicio de obra" if self.etapa_previa == "B0" else self.etapa_previa + " · Sin informe")

    def mensaje(self, msg):
        super().mensaje(msg)
        if msg["origen"] == self.etapa_previa:
            self.previa.emit(self.etapa_previa + " · " + msg["cuerpo"][:70])

    def resumen(self):
        a = self.actividad
        plazo = f"{a.duracion_estimada_dias} días" if a.duracion_estimada_dias else "Sin estimar"
        return f"{a.nombre} · {plazo} · Avance {a.avance:.1f} % · Atraso {a.atraso_dias} días"

    def reporte(self, cuerpo, destino):
        a = self.actividad
        reporte = modelos.ReporteActividad(self.id, cuerpo, self.id, avance=a.avance,
                    atraso_dias=a.atraso_dias, metas=a.metas.copy(),
                    duracion_estimada_dias=a.duracion_estimada_dias)
        a.reportes.append(reporte)
        return reporte

    def evaluar_riesgo(self, requerida, minima, disponible, detenida, atraso_previsto=-1):
        try:
            d = Dotacion(requerida,minima,disponible,detenida)
            if type(atraso_previsto) is not int or not -1 <= atraso_previsto <= 9999 or (atraso_previsto >= 0 and atraso_previsto < self.actividad.atraso_dias):
                raise ValueError("El atraso previsto debe incluir el atraso registrado.")
        except ValueError as error:
            self.error_riesgo.emit(str(error))
            return None
        resultado = evaluar_dotacion(d, self.actividad.avance,self.actividad.atraso_dias)
        resultado["atraso_previsto"] = None if atraso_previsto == -1 else atraso_previsto
        self.riesgo.emit(resultado)
        return d, resultado

    def reportar_riesgo(self, requerida, minima, disponible, detenida, atraso_previsto=-1):
        evaluacion = self.evaluar_riesgo(requerida,minima,disponible,detenida,atraso_previsto)
        if evaluacion is None:
            return
        if "A" not in self.destinos:
            self.aviso.emit("Dirección no está conectada. No se envió el reporte.")
            return
        d, resultado = evaluacion
        cuerpo = f"Dotación · {self.actividad.nombre} · {resultado['nivel']} · {disponible}/{requerida} disponibles · {resultado['titulo']}"
        self.enviar.emit("A", cuerpo, dict(tipo="riesgo_dotacion",etapa=self.id,atraso_previsto=resultado["atraso_previsto"],**d.datos()))
        self.registrar.emit("Para A: "+cuerpo)
        self.aviso.emit("Reporte remitido a Dirección. La entrega depende de la conexión.")

    def abrir_plan(self):
        a = self.actividad
        self.estado.emit("")
        self.cargar.emit(f"{self.id} · {a.nombre}", [(m.nombre, m.avance, m.estado) for m in a.metas])
        self.navegar.emit("planificacion")

    def evaluar(self, fila, avance):
        self.estado_meta.emit(fila, modelos.estado_avance(avance))

    def editar(self, duracion, atraso, avance):
        a = self.actividad
        a.duracion_estimada_dias = duracion or None
        a.atraso_dias = atraso
        a.avance_manual = avance
        self.nombre_plan.emit("Guardando avance…")
        self.guardar([dict(nombre=m.nombre, avance=m.avance) for m in a.metas], True)

    def guardar(self, metas, automatico=False):
        a = self.actividad
        self.pendientes.append(automatico)
        self.solicitar.emit(dict(tipo="PLAN", accion="guardar", metas=metas,
                                 duracion=a.duracion_estimada_dias or 0,
                                 atraso=a.atraso_dias, avance=round(a.avance)))

    def recibir_plan(self, msg):
        if msg.get("accion") == "reprogramar":
            actualizado = modelos.CartaGantt.desde_datos(msg["actividades"]).actividades[0]
            self.actividad.atraso_programado_dias = actualizado.atraso_programado_dias
            self.pronostico.emit(actualizado.atraso_proyectado)
            self.aviso.emit(f"Dirección aprobó un atraso total previsto de {actualizado.atraso_proyectado} días. Revisa tu programación.")
            return
        automatico = False
        if self.pendientes and ("error" in msg or msg.get("accion") == "guardar"):
            automatico = self.pendientes.pop(0)
            if automatico and self.pendientes and "error" not in msg:
                return
        if "error" in msg:
            self.estado.emit(msg["error"])
            self.aviso.emit(msg["error"])
            self.nombre_plan.emit("Metas y plazos · Error al guardar")
            return
        a = modelos.CartaGantt.desde_datos(msg["actividades"]).actividades[0]
        a.reportes = self.actividad.reportes
        self.actividad = a
        self.listo.emit(True)
        self.pronostico.emit(a.atraso_proyectado)
        self.campos.emit(a.duracion_estimada_dias or 0, a.atraso_dias, round(a.avance), not a.metas)
        self.nombre_plan.emit(f"Metas y plazos · {len(a.metas)} metas · {a.avance:.1f} %")
        if msg["accion"] == "guardar":
            if not automatico:
                self.volver()
            self.aviso.emit("Actividad guardada")

