from .ventanas.informes import InformesCostos
from .ventanas.simulacion import SimulacionCostos
from .ventanas.analisis import VistaAnalisis
from .ventanas.impacto import VistaImpacto
from PyQt6.QtCore import pyqtSignal, QSignalBlocker, QLocale
from PyQt6.QtWidgets import QPushButton, QMessageBox, QSizePolicy
from comun.ventana import Ventana
from comun.tema_nexoobra import cargar_fuentes, marca
from comun.costos import porcentaje


ESTILO_COSTOS = """
QWidget {background:#101216;color:#F5F7FA;font:10pt 'Poppins'}
QLabel {background:transparent}
QLabel#marcaNexo {font-size:24pt;font-weight:bold}
QLabel#marca {color:#33E2CA;font-weight:bold}
QLabel#titulo {font-size:22pt;font-weight:bold}
QLabel#pista {color:#C5CED8;font-size:9pt}
QLabel#destacado {color:#33E2CA;font-size:13pt;font-weight:bold}
QGroupBox {background:#1B222A;border:1px solid #46505A;border-radius:10px;margin-top:14px;padding:14px 10px 10px}
QGroupBox::title {subcontrol-origin:margin;left:14px;padding:0 6px;color:#F5F7FA;font-weight:bold}
QLineEdit,QSpinBox,QDoubleSpinBox,QComboBox,QPlainTextEdit {background:#242A31;color:#F5F7FA;padding:7px;border:1px solid #596675;border-radius:6px}
QComboBox QAbstractItemView,QListWidget {background:#242A31;color:#F5F7FA;selection-background-color:#33E2CA;selection-color:#071B29}
QPushButton {background:#33E2CA;color:#071B29;padding:10px 14px;border-radius:7px;font-weight:bold}
QPushButton:hover {background:#55A9FF}
QPushButton:disabled {background:#39424B;color:#A1ABB5}
QTableWidget {background:#171D24;gridline-color:#46505A;border:1px solid #46505A}
QHeaderView::section {background:#242A31;color:#F5F7FA;padding:7px;border:0;border-bottom:1px solid #46505A;font-weight:bold}
QTabWidget::pane {border:1px solid #46505A}
QTabBar::tab {background:#242A31;padding:10px;color:#C5CED8}
QTabBar::tab:selected {color:#33E2CA;border-bottom:2px solid #33E2CA}
QScrollArea {background:transparent;border:none}
QLabel#alerta {background:#4E331B;color:#FFD9A4;padding:6px}
"""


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
        self.resize(920, min(850,self.screen().availableGeometry().height()-64))
        # Conserva las ventanas y conexiones existentes del agente.
        panel_layout=self.panel.layout()
        encabezado=panel_layout.itemAt(0).widget()
        encabezado.hide()
        panel_layout.insertWidget(0,marca())
        self.informes = InformesCostos(self)
        self.pila.addWidget(self.informes)
        self.analisis=VistaAnalisis(self);self.pila.addWidget(self.analisis)
        self.simulacion = SimulacionCostos(self)
        self.pila.addWidget(self.simulacion)
        self.impacto=VistaImpacto(self);self.pila.addWidget(self.impacto)
        self.b_impacto=QPushButton("Analizar atrasos y desperdicios")
        panel_layout.insertWidget(panel_layout.indexOf(self.b_informes),self.b_impacto)
        self.b_impacto.clicked.connect(self.solicitar_impacto.emit)
        self.impacto.informe.connect(self.pedir_informe_impacto)
        self.b_simular = QPushButton("Simular medidas de control de costos")
        panel_layout.insertWidget(panel_layout.indexOf(self.b_informes),self.b_simular)
        self.b_simular.clicked.connect(self.solicitar_simulacion.emit)
        self.simulacion.abrir_informe.connect(self.pedir_informe_simulado)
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
