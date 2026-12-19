from PyQt6.QtCore import QObject, pyqtSignal
from comun.modelos import CartaGantt


class Backend0(QObject):
    solicitar = pyqtSignal(dict)
    opciones = pyqtSignal(list, int)
    detalle = pyqtSignal(str, list, int, str, bool)
    aviso = pyqtSignal(str)
    limpiar = pyqtSignal()

    def __init__(self, parent):
        super().__init__(parent)
        self.actual = 1
        self.obras = {}

    def recibir(self, msg):
        if "error" in msg:
            self.aviso.emit(msg["error"])
            return
        self.obras = {o["id"]: o for o in msg["obras"]}
        self.opciones.emit([(i, o["nombre"]) for i,o in self.obras.items()], self.actual)
        self.seleccionar(self.actual)
        if msg["accion"] == "calificar" and msg["obra"] == self.actual:
            self.limpiar.emit()
            self.aviso.emit("Evaluación guardada.")

    def seleccionar(self, obra):
        if obra != self.actual:
            self.limpiar.emit()
            self.aviso.emit("")
        self.actual = obra
        datos = self.obras[obra]
        carta = CartaGantt.desde_datos(datos["actividades"])
        filas = []
        total = 0
        for a,inicio,dias in carta.tramos():
            filas.append(([a.responsable, f"{a.avance:.0f}% · {a.nombre}"], a.estado,
                          inicio, dias, a.avance, a.atraso_proyectado))
            total += dias + a.atraso_proyectado
        avance = sum(a.avance for a in carta.actividades) / max(1,len(filas))
        notas = datos["historial"]
        calidad = str(notas[0]["nota"]) + "/7" if notas else "Sin evaluar"
        resumen = (f"{len(filas)} etapas    ·    {total} días    ·    Avance medio {avance:.1f}%    ·    Calidad {calidad}"
                   if filas else "Sin etapas. A puede añadirlas desde su carta Gantt.")
        historial = "\n\n".join(f"{n['fecha']}     ·     {n['nota']}/7\n{n['comentario']}" for n in notas)
        self.detalle.emit(resumen, filas, total, historial or "Sin evaluaciones", bool(filas))

    def calificar(self, nota, comentario):
        self.solicitar.emit(dict(tipo="OBRAS", accion="calificar", obra=self.actual,
                                 nota=nota, comentario=comentario.strip()))
