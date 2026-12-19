from comun.ventana import Ventana


class VentanaD(Ventana):
    titulo = "Seguridad laboral"
    seccion = "Evaluación del incidente"
    accion = "Comunicar evaluación"

    def crear_panel(self):
        self.reportes = self.opciones("Reporte", ["Registro manual"])
        self.fase = self.etapa()
        self.gravedad = self.opciones("Gravedad", ["Por evaluar", "Leve", "Moderada", "Grave"])
        self.costo = self.numero("Costo estimado", unidad=" CLP")
        self.reportes.currentIndexChanged.connect(self.seleccionar)

    def recibir_mensaje(self, msg):
        super().recibir_mensaje(msg)
        if msg["origen"].startswith("E"):
            self.reportes.addItem(msg["origen"] + " · " + msg["hora"], msg["cuerpo"])
            if self.reportes.count() == 2:
                self.reportes.setCurrentIndex(1)

    def seleccionar(self):
        cuerpo = self.reportes.currentData() or ""
        fase = cuerpo.split(" · ")[0]
        if fase.startswith("B") and fase[1:].isdigit() and len(fase) <= 5:
            self.fase.setValue(int(fase[1:]))
        self.costo.setValue(0)
        self.gravedad.setCurrentIndex(0)

    def resumen(self):
        return (f"{self.fase.text()} · {self.reportes.currentText()} · "
                f"{self.gravedad.currentText()} · Estimación ${self.costo.text()}")
