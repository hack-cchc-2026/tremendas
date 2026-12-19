from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtWidgets import (QWidget, QLabel, QComboBox, QLineEdit, QPushButton,
                             QPlainTextEdit, QVBoxLayout, QFormLayout, QGroupBox,
                             QSpinBox)

from comun.planificacion import Planificacion
from comun import modelos
from comun.informes import Informes
from comun.ventana_rcd import PanelRCD
from comun.parametros import SEGUNDOS_ALERTA
from comun.permisos import puede


class Ventana(QWidget):
    plan = pyqtSignal(dict)
    senal_enviar = pyqtSignal(str, str, dict)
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
        layout = QVBoxLayout(self)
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
            self.planificacion = Planificacion(self)
            self.b_plan = QPushButton("Carta Gantt y etapas" if ident == "A" else "Metas y plazos")
            self.b_plan.setEnabled(False)
            self.b_plan.clicked.connect(self.planificacion.abrir)
            layout.addWidget(self.b_plan)
        if ident[0] in "BCD":
            self.informes = Informes(self)
            self.b_informes = QPushButton("Informes")
            self.b_informes.setEnabled(False)
            self.b_informes.clicked.connect(self.informes.abrir)
            layout.addWidget(self.b_informes)
        self.rcd = PanelRCD(self)
        self.b_rcd = QPushButton("Gestión ambiental · RCD")
        self.b_rcd.setEnabled(False)
        self.b_rcd.clicked.connect(self.rcd.abrir)
        layout.addWidget(self.b_rcd)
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
        self.b_enviar.clicked.connect(self.enviar)
        self.entrada.returnPressed.connect(self.b_enviar.click)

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

    def reporte(self, cuerpo, destino):
        if self.id == "A":
            return modelos.Directiva(self.id, cuerpo, destinatario=destino)
        if self.id.startswith("B"):
            self.actividad.avance_manual = self.avance.value()
            self.actividad.atraso_dias = self.atraso.value()
            return modelos.ReporteActividad(
                self.id, cuerpo, self.id, avance=self.actividad.avance,
                atraso_dias=self.actividad.atraso_dias, metas=self.actividad.metas.copy(),
                duracion_estimada_dias=self.actividad.duracion_estimada_dias)
        etapa = "B" + str(self.fase.value())
        if self.id == "C":
            return modelos.ReporteEconomico(self.id, cuerpo, etapa,
                                            presupuesto=self.presupuesto.value(),
                                            gasto=self.gasto.value())
        if self.id == "D":
            return modelos.EvaluacionSeguridad(
                self.id, cuerpo, etapa, gravedad=self.gravedad.currentText(),
                costo_estimado=self.costo.value(), reporte_origen=self.reportes.currentText())
        clases = {"Riesgo": modelos.RiesgoLaboral, "Incidente": modelos.IncidenteLaboral,
                  "Accidente": modelos.AccidenteLaboral}
        return clases[self.tipo.currentText()](self.id, cuerpo, etapa,
                                                obrero=modelos.Obrero(self.id))

    def enviar(self):
        destino = self.combo.currentText()
        if not destino:
            return
        detalle = self.entrada.text().strip()
        if self.id[0] in ("A", "E") and not detalle:
            self.avisar("Escribe el mensaje antes de enviar.")
            return
        cuerpo = " · ".join(filter(None, [self.resumen(), detalle]))
        reporte = self.reporte(cuerpo, destino)
        self.senal_enviar.emit(destino, cuerpo, reporte.datos())
        if self.id.startswith("B"):
            self.actividad.reportes.append(reporte)
        self.log.appendPlainText(f"Para {destino}: {cuerpo}")
        self.entrada.clear()

    def recibir_conectados(self, lista):
        self.b_rcd.setEnabled(True)
        if self.id[0] in "BCD":
            self.b_informes.setEnabled(True)
        actual = self.combo.currentText()
        self.combo.clear()
        self.combo.addItems([x for x in lista if puede(self.id, x)])
        if self.combo.findText(actual) >= 0:
            self.combo.setCurrentText(actual)
        self.b_enviar.setEnabled(bool(self.combo.count()))
        self.texto_estado.setText("Conectados: " + ", ".join(lista))
        if not self.combo.count():
            self.texto_estado.setText("En línea · Esperando destinatarios disponibles")

    def recibir_mensaje(self, msg):
        self.ultimo_reporte = msg.get("datos", {})
        origen = msg["origen"]
        cuerpo = msg["cuerpo"]
        self.log.appendPlainText(f'[{msg["hora"]}] De {origen}: {cuerpo}')
        self.avisar(f"De {origen}: {cuerpo}")

    def recibir_estado(self, texto):
        self.log.appendPlainText(texto)

    def desconectado(self):
        self.b_rcd.setEnabled(False)
        self.rcd.close()
        if self.id[0] in "AB":
            self.b_plan.setEnabled(False)
            self.planificacion.close()
        if self.id[0] in "BCD":
            self.b_informes.setEnabled(False)
            self.informes.setEnabled(False)
            self.informes.close()
        self.combo.clear()
        self.b_enviar.setEnabled(False)
        self.texto_estado.setText("Sin conexión · Revisa el servidor y vuelve a abrir la ventana")

