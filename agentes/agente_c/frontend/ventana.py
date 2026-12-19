from .ventanas.informes import InformesCostos
from .ventanas.simulacion import SimulacionCostos
from .ventanas.analisis import VistaAnalisis
from .ventanas.impacto import VistaImpacto
from PyQt6.QtCore import pyqtSignal, QSignalBlocker, QLocale
from PyQt6.QtWidgets import QMessageBox, QSizePolicy
from comun.ventana import Ventana
from comun.tema_nexoobra import cargar_fuentes, ESTILO_BASE
from comun.costos import porcentaje


ESTILO_COSTOS = ESTILO_BASE


class VentanaC(Ventana):
    titulo = "Control de costos"
    seccion = "Presupuesto por etapa · CLP"
    edicion = pyqtSignal(int, int)
    abrir_informes = pyqtSignal(str, str)
    solicitar_simulacion = pyqtSignal()
    informe_simulado = pyqtSignal(str)
    solicitar_impacto = pyqtSignal()
    informe_impacto = pyqtSignal()

    def __init__(self, ident):
        super().__init__(ident)
        cargar_fuentes()
        self.setStyleSheet(ESTILO_COSTOS)
        self.setWindowTitle("NexoObra | Control de costos")
        self.resize(min(1400,self.screen().availableGeometry().width()-36), min(900,self.screen().availableGeometry().height()-64))
        # Conserva las ventanas y conexiones existentes del agente.
        self.informes = InformesCostos(self)
        self.pila.addWidget(self.informes)
        self.analisis=VistaAnalisis(self);self.pila.addWidget(self.analisis)
        self.simulacion = SimulacionCostos(self)
        self.pila.addWidget(self.simulacion)
        self.impacto=VistaImpacto(self);self.pila.addWidget(self.impacto)
        self.b_impacto=self.menu.agregar("impacto","Atrasos y desperdicios","gantt")
        self.b_impacto.clicked.connect(lambda: self.solicitar_impacto.emit() if self.pila.currentWidget() is not self.impacto else None)
        self.impacto.informe.connect(self.pedir_informe_impacto)
        self.b_simular = self.menu.agregar("simulacion","Simular medidas","costos")
        self.b_simular.clicked.connect(lambda: self.solicitar_simulacion.emit() if self.pila.currentWidget() is not self.simulacion else None)
        self.simulacion.abrir_informe.connect(self.pedir_informe_simulado)
        self.b_analisis = self.menu.agregar("analisis","Diagnóstico predictivo","avance")
        self.b_analisis.clicked.connect(lambda: self.informes.solicitar_analisis.emit() if self.pila.currentWidget() is not self.analisis else None)
        # Informes al final de la barra, conservando el botón y su conexión.
        self.menu.caja.removeWidget(self.b_informes)
        self.menu.caja.insertWidget(self.menu.caja.count()-1,self.b_informes)
        self.b_informes.clicked.connect(self.pedir_informes)
        self.mostrar_vista("panel")

    def mostrar_vista(self,nombre):
        for i in range(self.pila.count()):
            pagina=self.pila.widget(i)
            pagina.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred if pagina is getattr(self,nombre) else QSizePolicy.Policy.Ignored)
        super().mostrar_vista(nombre)
        self.pila.updateGeometry()

    def crear_panel(self):
        self.fase = self.etapa()
        self.presupuesto = self.numero("Presupuesto")
        self.gasto = self.numero("Gasto acumulado")
        for campo in (self.presupuesto,self.gasto):
            campo.setLocale(QLocale(QLocale.Language.Spanish,QLocale.Country.Chile))
        self.saldo = self.indicador("Balance", "Disponible $0")
        self.sobrecosto = self.indicador("Sobrecosto real (%)", "—")
        self.consumo = self.indicador("Consumo del presupuesto", "—")
        self.ayuda = self.indicador("Cómo se calcula", "Sobrecosto % = máximo(gasto − presupuesto, 0) ÷ presupuesto × 100. Sin presupuesto no se calcula.")
        self.ayuda.setObjectName("pista")
        self.presupuesto.valueChanged.connect(self.emitir_montos)
        self.gasto.valueChanged.connect(self.emitir_montos)

    def emitir_montos(self):
        self.edicion.emit(self.presupuesto.value(), self.gasto.value())

    def mostrar_montos(self, presupuesto, gasto):
        with QSignalBlocker(self.presupuesto), QSignalBlocker(self.gasto):
            self.presupuesto.setValue(presupuesto)
            self.gasto.setValue(gasto)

    def mostrar_indicadores(self,r):
        self.sobrecosto.setText(porcentaje(r["sobrecosto_pct"]))
        self.consumo.setText(porcentaje(r["consumo_pct"]))
        self.sobrecosto.setStyleSheet("font-weight:bold;color:"+("#FF8782" if r["exceso"] else "#33E2CA"))

    def cambiar_color(self, exceso):
        color = "#FF8782" if exceso else "#33E2CA"
        self.saldo.setStyleSheet(f"color:{color};font-weight:bold")

    def pedir_informes(self):
        self.abrir_informes.emit(self.informes.texto.toPlainText(), self.entrada.text())

    def pedir_informe_simulado(self):
        if self.informes.texto.toPlainText().strip():
            if QMessageBox.question(self,"Reemplazar borrador","¿Crear un nuevo borrador con la simulación actual? El borrador anterior sin guardar se reemplazará.") != QMessageBox.StandardButton.Yes:
                return
        self.informe_simulado.emit(self.entrada.text())

    def pedir_informe_impacto(self):
        if self.informes.texto.toPlainText().strip():
            if QMessageBox.question(self,"Reemplazar borrador","¿Crear un nuevo borrador con el impacto económico actual?") != QMessageBox.StandardButton.Yes:
                return
        self.informe_impacto.emit()
