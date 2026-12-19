from PyQt6.QtCore import pyqtSignal
from comun import modelos
from comun.backend import Backend


class BackendA(Backend):
    informe = pyqtSignal(str, str)
    gantt = pyqtSignal(str, list, int)
    estado = pyqtSignal(str)
    listo = pyqtSignal(bool)
    confirmar_archivo = pyqtSignal()

    def resumen(self):
        return "Directiva"

    def reporte(self, cuerpo, destino):
        return modelos.Directiva(self.id, cuerpo, destinatario=destino)

    def mensaje(self, msg):
        super().mensaje(msg)
        origen = msg["origen"]
        if origen[0] in "BCD":
            self.informe.emit(origen[0], origen + " · " + msg["cuerpo"][:70])

    def abrir_plan(self):
        self.estado.emit("")
        self.navegar.emit("planificacion")
        self.solicitar.emit({"tipo": "PLAN"})

    def cambiar(self, accion, nombre, etapa):
        if accion == "renombrar" and not etapa:
            self.estado.emit("Selecciona una actividad.")
        elif accion == "archivar":
            self.confirmar_archivo.emit()
        else:
            self.solicitar.emit(dict(tipo="PLAN", accion=accion, nombre=nombre, id=etapa))

    def archivar(self, confirmado):
        if confirmado:
            self.solicitar.emit(dict(tipo="PLAN", accion="archivar"))

    def recibir_plan(self, msg):
        if "error" in msg:
            self.estado.emit(msg["error"])
            return
        self.listo.emit(True)
        self.carta = modelos.CartaGantt.desde_datos(msg["actividades"])
        filas = []
        total = 0
        for a, inicio, dias in self.carta.tramos():
            total += dias + a.atraso_dias
            rango = f"{inicio}–{inicio + dias - 1}" + ("" if a.duracion_estimada_dias else "*")
            columnas = [a.responsable, a.nombre, rango, f"{a.avance:.1f} %"]
            filas.append((columnas, f"{a.estado} · {a.atraso_dias} días de atraso",
                          inicio, dias, a.avance, a.atraso_dias))
        titulo = f"Carta Gantt · {len(filas)} etapas · Día 1 a {total}" if filas else "Sin etapas activas"
        self.gantt.emit(titulo, filas, total)
        if msg["accion"] != "leer":
            self.estado.emit("Plan actualizado. Al reactivar se conserva la actividad original.")
