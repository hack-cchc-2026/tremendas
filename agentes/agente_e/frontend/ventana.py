from comun.ventana import Ventana


class VentanaE(Ventana):
    titulo = "Reporte de terreno"
    seccion = "Datos del incidente"
    accion = "Reportar a seguridad"
    detalle = "Describe qué ocurrió y dónde"

    def crear_panel(self):
        self.fase = self.etapa()
        self.tipo = self.opciones("Tipo de reporte", ["Riesgo", "Incidente", "Accidente"])
        self.indicador("Canal", "D · Seguridad laboral")

    def resumen(self):
        return self.fase.text() + " · " + self.tipo.currentText()
