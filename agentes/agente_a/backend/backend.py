from PyQt6.QtCore import pyqtSignal
from comun import modelos
from comun.backend import Backend


class BackendA(Backend):
    perfil = pyqtSignal(str)
    informe = pyqtSignal(str, str)
    detalle_informe = pyqtSignal(str, str)
    obras = pyqtSignal(list, int)
    reiniciar = pyqtSignal()
    gantt = pyqtSignal(str, list, int)
    estado = pyqtSignal(str)
    listo = pyqtSignal(bool)
    confirmar_archivo = pyqtSignal()

    def __init__(self, ident):
        super().__init__(ident)
        self.obra = 1
        self.informes_recibidos = {}
        self.registro_sesion = []

    def identificar(self, nombre):
        self.nombre_usuario = nombre.strip()
        self.perfil.emit(self.nombre_usuario)

    def guardar_registro(self, texto):
        # Se conserva en el backend local de A; no se muestra como una ventana.
        self.registro_sesion.append(texto)
        self.registro_sesion = self.registro_sesion[-200:]

    def abrir_vista(self, nombre):
        permitidas = {"panel", "planificacion", "ambiental", "area_plan",
                      "costos", "prevencion", "trabajadores", "directiva"}
        if nombre not in permitidas:
            return
        if nombre == "planificacion":
            self.abrir_plan()
        else:
            self.navegar.emit(nombre)

    def resumen(self):
        return "Directiva"

    def reporte(self, cuerpo, destino):
        return modelos.Directiva(self.id, cuerpo, destinatario=destino)

    def mensaje(self, msg):
        super().mensaje(msg)
        origen = msg["origen"]
        if msg.get("obra", 1) == self.obra and origen[0] in "BCD":
            texto = origen + " · " + msg["cuerpo"]
            self.informes_recibidos[origen] = dict(msg)
            self.informe.emit(origen[0], texto[:100])
            self.detalle_informe.emit(origen[0], texto)

    def seleccionar(self, obra):
        self.solicitar.emit(dict(tipo="PLAN", obra=obra))

    def crear_obra(self, nombre):
        self.solicitar.emit(dict(tipo="PLAN", accion="crear_obra", nombre=nombre))

    def abrir_plan(self):
        self.estado.emit("")
        self.navegar.emit("planificacion")
        self.seleccionar(self.obra)

    def cambiar(self, accion, nombre, etapa):
        if accion == "renombrar" and not etapa:
            self.estado.emit("Selecciona una actividad.")
        elif accion == "archivar":
            self.confirmar_archivo.emit()
        else:
            self.solicitar.emit(dict(tipo="PLAN", obra=self.obra, accion=accion, nombre=nombre, id=etapa))

    def archivar(self, confirmado):
        if confirmado:
            self.solicitar.emit(dict(tipo="PLAN", obra=self.obra, accion="archivar"))

    def recibir_plan(self, msg):
        if "error" in msg:
            self.estado.emit(msg["error"])
            self.aviso.emit(msg["error"])
            return
        if self.obra != msg["obra"]:
            self.reiniciar.emit()
            self.estado.emit("")
        self.obra = msg["obra"]
        self.obras.emit(msg["obras"], self.obra)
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

