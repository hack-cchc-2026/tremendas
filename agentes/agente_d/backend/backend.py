from PyQt6.QtCore import pyqtSignal
from comun import modelos
from comun.backend import BackendInformes


class BackendD(BackendInformes):
    titulo = "Seguridad laboral"
    nuevo = pyqtSignal(str, bool)
    seleccion = pyqtSignal(int)

    def __init__(self, ident):
        super().__init__(ident)
        self.reportes = [("Registro manual", "")]
        self.indice = 0
        self.actualizar(1, "Por evaluar", 0)

    def actualizar(self, etapa, gravedad, costo):
        self.etapa, self.gravedad, self.costo = etapa, gravedad, costo

    def mensaje(self, msg):
        super().mensaje(msg)
        if msg["origen"].startswith("E"):
            nombre = msg["origen"] + " · " + msg["hora"]
            self.reportes.append((nombre, msg["cuerpo"]))
            self.nuevo.emit(nombre, len(self.reportes) == 2)

    def seleccionar(self, indice):
        self.indice = indice
        fase = self.reportes[indice][1].split(" · ")[0]
        if fase.startswith("B") and len(fase) <= 5 and fase[1:].isdecimal():
            self.etapa = max(1, int(fase[1:]))
        self.actualizar(self.etapa, "Por evaluar", 0)
        self.seleccion.emit(self.etapa)

    def resumen(self):
        nombre = self.reportes[self.indice][0]
        return f"B{self.etapa} · {nombre} · {self.gravedad} · Estimación ${self.costo} CLP"

    def contenido(self):
        return (self.resumen() + "\n\n" + self.reportes[self.indice][1]).strip()

    def reporte(self, cuerpo, destino):
        return modelos.EvaluacionSeguridad(self.id, cuerpo, f"B{self.etapa}",
                    gravedad=self.gravedad, costo_estimado=self.costo,
                    reporte_origen=self.reportes[self.indice][0])
