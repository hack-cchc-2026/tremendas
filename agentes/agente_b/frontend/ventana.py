from comun.ventana import Ventana


class VentanaB(Ventana):
    titulo = "Control de etapa"
    seccion = "Estado del proceso"
    accion = "Informar avance"

    def crear_panel(self):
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
        return f"Avance {self.avance.text()} · Atraso {self.atraso.text()}"
