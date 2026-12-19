from comun.ventana import Ventana


class VentanaC(Ventana):
    titulo = "Control de costos"
    seccion = "Presupuesto por etapa · CLP"

    def crear_panel(self):
        self.montos = {}
        self.fase = self.etapa()
        self.presupuesto = self.numero("Presupuesto")
        self.gasto = self.numero("Gasto acumulado")
        self.saldo = self.indicador("Balance", "Disponible $0")
        self.fase.valueChanged.connect(self.cambiar_etapa)
        self.presupuesto.valueChanged.connect(self.actualizar)
        self.gasto.valueChanged.connect(self.actualizar)

    def cambiar_etapa(self, etapa):
        presupuesto, gasto = self.montos.get(etapa, (0, 0))
        self.presupuesto.setValue(presupuesto)
        self.gasto.setValue(gasto)

    def actualizar(self):
        p, g = self.presupuesto.value(), self.gasto.value()
        self.montos[self.fase.value()] = (p, g)
        estado = "Exceso" if g > p else "Disponible"
        self.saldo.setText(f"{estado} ${abs(p-g):,}".replace(",", "."))
        self.saldo.setStyleSheet("color:#b23920;font-weight:bold" if g > p else "color:#08776f")

    def resumen(self):
        return (f"{self.fase.text()} · Presupuesto ${self.presupuesto.text()} · "
                f"Gasto ${self.gasto.text()} · {self.saldo.text()}")
