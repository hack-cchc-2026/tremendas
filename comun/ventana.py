from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtWidgets import (QWidget, QLabel, QComboBox, QLineEdit, QPushButton,
                             QPlainTextEdit, QVBoxLayout, QFormLayout, QGroupBox,
                             QSpinBox, QStackedWidget, QScrollArea)

from comun.parametros import SEGUNDOS_ALERTA


class Ventana(QWidget):
    enviar = pyqtSignal(str, str)
    accion = "Enviar informe"
    detalle = "Observaciones opcionales"

    def __init__(self, ident):
        super().__init__()
        self.id = ident
        self.setWindowTitle(f"Tremendas  |  {ident} · {self.titulo}")
        self.resize(560, 680)
        self.setStyleSheet("""
            QWidget {background:#f1f5f8; color:#183349; font:10pt 'Segoe UI'}
            QLabel {background:transparent}
            #marca {color:#08776f; font:bold 10pt 'Segoe UI'}
            #titulo {font:bold 20pt 'Segoe UI'}
            QGroupBox {background:white; border:1px solid #d4e0e8;
                border-radius:10px; margin-top:10px; padding:16px 8px 8px}
            QGroupBox::title {subcontrol-origin:margin; left:14px;
                padding:0 5px; color:#12655e; font-weight:bold}
            QLineEdit,QSpinBox,QComboBox,QPlainTextEdit {background:white;
                padding:6px; border:1px solid #bacbd7; border-radius:5px}
            QPushButton {background:#08776f; color:white; padding:10px;
                border-radius:6px; font-weight:bold}
            QPushButton:hover {background:#095f59}
            QPushButton:disabled {background:#536c7c}
            #alerta {background:#ffedce; color:#783e07; padding:6px}
        """)
        contenedor = QVBoxLayout(self)
        contenedor.setContentsMargins(0, 0, 0, 0)
        self.volver = QPushButton("‹  Volver al panel")
        self.volver.hide()
        contenedor.addWidget(self.volver)
        self.pila = QStackedWidget()
        desplazamiento = QScrollArea()
        desplazamiento.setWidgetResizable(True)
        desplazamiento.setFrameShape(QScrollArea.Shape.NoFrame)
        desplazamiento.setWidget(self.pila)
        contenedor.addWidget(desplazamiento)
        disponible = self.screen().availableGeometry()
        self.resize(560, min(740, disponible.height() - 64))
        self.panel = QWidget()
        self.pila.addWidget(self.panel)
        layout = QVBoxLayout(self.panel)
        layout.setContentsMargins(22, 18, 22, 18)
        layout.setSpacing(9)
        self.etiqueta(layout, "TREMENDAS    /    OBRA    /    " + ident, "marca")
        self.etiqueta(layout, self.titulo, "titulo")
        self.texto_estado = self.etiqueta(layout, "Conectando…")
        panel = QGroupBox(self.seccion)
        self.form = QFormLayout(panel)
        self.form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        self.crear_panel()
        layout.addWidget(panel)
        if ident[0] in "AB":
            self.b_plan = QPushButton("Carta Gantt y etapas" if ident == "A" else "Metas y plazos")
            self.b_plan.setEnabled(False)
            layout.addWidget(self.b_plan)
        if ident[0] in "BCD":
            self.b_informes = QPushButton("Informes")
            self.b_informes.setEnabled(False)
            layout.addWidget(self.b_informes)
        self.combo = QComboBox()
        self.entrada = QLineEdit()
        self.entrada.setPlaceholderText(self.detalle)
        self.b_enviar = QPushButton(self.accion)
        self.b_enviar.setEnabled(False)
        self.etiqueta(layout, "Destinatario", "marca")
        for control in (self.combo, self.entrada, self.b_enviar):
            layout.addWidget(control)
        self.texto_alerta = self.etiqueta(layout, "", "alerta")
        self.texto_alerta.hide()
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.texto_alerta.hide)
        self.etiqueta(layout, "Actividad de la sesión", "marca")
        self.log = QPlainTextEdit()
        self.log.setReadOnly(True)
        self.log.setMinimumHeight(80)
        layout.addWidget(self.log, 1)
        self.b_enviar.clicked.connect(self.emitir_mensaje)
        self.entrada.returnPressed.connect(self.b_enviar.click)

    def mostrar_vista(self, nombre):
        self.pila.setCurrentWidget(getattr(self, nombre))
        self.volver.setVisible(nombre != "panel")

    def emitir_mensaje(self):
        self.enviar.emit(self.combo.currentText(), self.entrada.text())

    def mostrar_conexion(self, destinos, texto, conectado):
        actual = self.combo.currentText()
        self.combo.clear()
        self.combo.addItems(destinos)
        self.combo.setCurrentText(actual)
        self.b_enviar.setEnabled(bool(destinos))
        self.texto_estado.setText(texto)
        if hasattr(self, "b_informes"):
            self.b_informes.setEnabled(conectado)
        if not conectado and hasattr(self, "b_plan"):
            self.b_plan.setEnabled(False)

    def etiqueta(self, layout, texto, nombre=""):
        label = QLabel()
        label.setTextFormat(Qt.TextFormat.PlainText)
        label.setText(texto)
        label.setWordWrap(True)
        label.setObjectName(nombre)
        layout.addWidget(label)
        return label

    def indicador(self, nombre, texto):
        campo = QLabel(texto)
        campo.setTextFormat(Qt.TextFormat.PlainText)
        campo.setWordWrap(True)
        self.form.addRow(nombre, campo)
        return campo

    def numero(self, nombre, maximo=2147483647, unidad=""):
        campo = QSpinBox()
        campo.setRange(0, maximo)
        campo.setGroupSeparatorShown(True)
        campo.setSuffix(unidad)
        self.form.addRow(nombre, campo)
        return campo

    def opciones(self, nombre, valores):
        campo = QComboBox()
        campo.addItems(valores)
        self.form.addRow(nombre, campo)
        return campo

    def etapa(self):
        campo = self.numero("Etapa", 9999)
        campo.setMinimum(1)
        campo.setPrefix("B")
        campo.setGroupSeparatorShown(False)
        return campo

    def avisar(self, texto):
        self.texto_alerta.setText(texto[:110])
        self.texto_alerta.show()
        self.timer.start(SEGUNDOS_ALERTA * 1000)
