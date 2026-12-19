from comun.modelos import Actividad
from comun.ventana import Ventana


class VentanaB(Ventana):
    titulo = "Control de etapa"
    seccion = "Estado del proceso"
    accion = "Informar avance"

    def crear_panel(self):
        self.actividad = Actividad("Etapa " + self.id, self.id)
        self.duracion = self.numero("Duración estimada", 9999, " días")
        self.duracion.setSpecialValueText("Sin estimar")
        self.avance = self.numero("Avance", 100, " %")
        self.atraso = self.numero("Atraso", 9999, " días")
        self.previa = "B" + str(int(self.id[1:]) - 1)
        self.anterior = self.indicador("Etapa anterior", "Inicio de obra" if
                                       self.previa == "B0" else self.previa + " · Sin informe")

    def recibir_mensaje(self, msg):
        super().recibir_mensaje(msg)
        if msg["origen"] == self.previa:
            self.anterior.setText(self.previa + " · " + msg["cuerpo"][:70])

    def resumen(self):
        self.actividad.duracion_estimada_dias = self.duracion.value() or None
        self.actividad.avance_manual = self.avance.value()
        self.actividad.atraso_dias = self.atraso.value()
        return (f"{self.actividad.nombre} · {self.duracion.text()} · "
                f"Avance {self.actividad.avance:.1f} % · Atraso {self.atraso.text()}")
