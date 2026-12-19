from PyQt6.QtCore import pyqtSignal
from comun import modelos, costos
from comun.backend import BackendInformes


class BackendC(BackendInformes):
    titulo = "Control de costos"
    montos = pyqtSignal(int, int)
    balance = pyqtSignal(str)
    exceso = pyqtSignal(bool)
    indicadores = pyqtSignal(dict)
    contexto = pyqtSignal(dict)
    resultado = pyqtSignal(dict)
    error_simulacion = pyqtSignal(str)

    def __init__(self, ident):
        super().__init__(ident)
        self.etapa = 1
        self.valores = {}
        self.escenarios = {}

    def cambiar_etapa(self, etapa):
        self.etapa = etapa
        p, g = self.valores.get(etapa, (0, 0))
        self.montos.emit(p, g)
        self.actualizar(p, g)

    def actualizar(self, presupuesto, gasto):
        r = costos.indicadores(presupuesto, gasto)
        if self.valores.get(self.etapa) != (presupuesto, gasto):
            self.escenarios.pop(self.etapa, None)
        self.valores[self.etapa] = (presupuesto, gasto)
        saldo = r["saldo"]
        estado = "Exceso" if saldo < 0 else "Disponible"
        self.saldo = estado + " " + costos.clp(abs(saldo))
        self.balance.emit(self.saldo)
        self.exceso.emit(saldo < 0)
        self.indicadores.emit(r)

    def iniciar(self):
        super().iniciar()
        self.cambiar_etapa(1)

    def abrir_simulacion(self):
        p, g = self.valores[self.etapa]
        self.contexto.emit(dict(etapa=self.etapa, presupuesto=p, gasto=g,
                                escenario=self.escenarios.get(self.etapa)))
        self.navegar.emit("simulacion")

    def invalidar_simulacion(self):
        self.escenarios.pop(self.etapa, None)

    def simular(self, pendiente, medida, costo, ahorro):
        self.invalidar_simulacion()
        p, g = self.valores[self.etapa]
        try:
            r = costos.simular(p, g, pendiente, medida, costo, ahorro)
        except ValueError as error:
            self.error_simulacion.emit(str(error))
            return
        self.escenarios[self.etapa] = r
        self.resultado.emit(r)

    def resumen(self):
        p, g = self.valores[self.etapa]
        r = costos.indicadores(p,g)
        resumen = (f"B{self.etapa} · {self.saldo} · Sobrecosto real {costos.porcentaje(r['sobrecosto_pct'])}"
                   f" · Presupuesto {costos.clp(p)} · Gasto {costos.clp(g)}")
        escenario = self.escenarios.get(self.etapa)
        if escenario:
            resumen += "\n\n" + costos.texto_simulacion(escenario)
        return resumen

    def contenido(self):
        return costos.informe(self.etapa, *self.valores[self.etapa], self.escenarios.get(self.etapa))

    def preparar(self, texto, observacion):
        if not texto.strip():
            cuerpo = self.contenido()
            if observacion.strip():
                cuerpo += "\n\n4. OBSERVACIONES\n" + observacion.strip()
            self.borrador.emit(f"Control de costos · B{self.etapa}", cuerpo)
            self.nota.emit("Revisa el borrador. Guardar conserva una copia del informe en el servidor.")
        else:
            self.nota.emit("Borrador existente conservado. Usa «Usar datos actuales del panel» para regenerarlo con la etapa y valores vigentes.")

    def reporte(self, cuerpo, destino):
        p, g = self.valores[self.etapa]
        return modelos.ReporteEconomico(self.id, cuerpo, f"B{self.etapa}", presupuesto=p, gasto=g,
                                        simulacion=self.escenarios.get(self.etapa))
