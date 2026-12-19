from PyQt6.QtCore import pyqtSignal
from comun import modelos
from comun.backend import BackendInformes


class BackendC(BackendInformes):
    titulo = "Control de costos"
    montos = pyqtSignal(int, int)
    balance = pyqtSignal(str)
    exceso = pyqtSignal(bool)

    def __init__(self, ident):
        super().__init__(ident)
        self.etapa = 1
        self.valores = {}

    def cambiar_etapa(self, etapa):
        self.etapa = etapa
        p, g = self.valores.get(etapa, (0, 0))
        self.montos.emit(p, g)
        self.actualizar(p, g)

    def actualizar(self, presupuesto, gasto):
        self.valores[self.etapa] = (presupuesto, gasto)
        saldo = presupuesto - gasto
        estado = "Exceso" if saldo < 0 else "Disponible"
        self.saldo = f"{estado} ${abs(saldo):,}".replace(",", ".")
        self.balance.emit(self.saldo)
        self.exceso.emit(saldo < 0)

    def iniciar(self):
        super().iniciar()
        self.cambiar_etapa(1)

    def resumen(self):
        p, g = self.valores[self.etapa]
        return f"B{self.etapa} · Presupuesto ${p} · Gasto ${g} · {self.saldo}"

    def reporte(self, cuerpo, destino):
        p, g = self.valores[self.etapa]
        return modelos.ReporteEconomico(self.id, cuerpo, f"B{self.etapa}", presupuesto=p, gasto=g)
