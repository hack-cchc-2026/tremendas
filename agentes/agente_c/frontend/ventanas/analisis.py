from PyQt6.QtCore import pyqtSignal, QLocale
from PyQt6.QtWidgets import QWidget,QVBoxLayout,QFormLayout,QGroupBox,QPlainTextEdit,QSpinBox,QPushButton,QLabel,QHBoxLayout,QMessageBox
from comun.costos import MAX_MONTO

class VistaAnalisis(QWidget):
    analizar=pyqtSignal(str,str,int,bool)

    def __init__(self,parent):
        super().__init__(parent)
        self.ventana=parent
        l=QVBoxLayout(self);l.setContentsMargins(22,18,22,18);l.setSpacing(12)
        titulo=QLabel("Diagnóstico predictivo de costos");titulo.setObjectName("titulo");l.addWidget(titulo)
        self.contexto=QLabel();self.contexto.setWordWrap(True);l.addWidget(self.contexto)
        grupo=QGroupBox("Datos del informe");f=QFormLayout(grupo)
        self.entrada=QPlainTextEdit();self.entrada.setPlaceholderText("Pega el informe libre o partidas con cantidades, APU, cotizaciones, rendimientos y riesgos.");self.entrada.setMaximumHeight(155)
        self.obra=QPlainTextEdit();self.obra.setPlaceholderText("Contexto opcional: etapa, plazos, moneda, IVA, proveedores…");self.obra.setMaximumHeight(100)
        self.ingreso=QSpinBox();self.ingreso.setRange(-1,MAX_MONTO);self.ingreso.setValue(-1);self.ingreso.setSpecialValueText("No informado");self.ingreso.setGroupSeparatorShown(True);self.ingreso.setLocale(QLocale(QLocale.Language.Spanish,QLocale.Country.Chile))
        f.addRow("Informe de costos",self.entrada);f.addRow("Contexto de obra",self.obra);f.addRow("Ingreso total de venta (CLP)",self.ingreso)
        nota=QLabel("Usa la misma base de IVA/impuestos que el costo. El presupuesto del panel es de costos, no el ingreso de venta.");nota.setWordWrap(True);f.addRow(nota);l.addWidget(grupo)
        self.local=QPushButton("Generar diagnóstico local");self.ia=QPushButton("Analizar con IA")
        fila=QHBoxLayout();fila.addWidget(self.local);fila.addWidget(self.ia);l.addLayout(fila)
        self.estado=QLabel("Los cálculos usan los valores confirmados del panel y la simulación vigente. La IA interpreta el texto libre si se autoriza el envío.");self.estado.setWordWrap(True);l.addWidget(self.estado);l.addStretch()
        self.local.clicked.connect(lambda:self.emitir(False));self.ia.clicked.connect(lambda:self.emitir(True))

    def mostrar_contexto(self,texto):
        self.contexto.setText(texto)
        self.entrada.clear();self.obra.clear();self.ingreso.setValue(-1)

    def emitir(self,ia):
        if ia and QMessageBox.question(self,"Autorizar análisis externo",
            "Se enviarán los valores de esta etapa y el texto escrito a la API de OpenAI. Retira datos personales o confidenciales antes de continuar. Puede generar consumo de API. ¿Continuar?")!=QMessageBox.StandardButton.Yes:return
        if self.ventana.informes.texto.toPlainText().strip() and QMessageBox.question(self,"Reemplazar borrador","El análisis generará un nuevo borrador y reemplazará el anterior sin guardar. ¿Continuar?")!=QMessageBox.StandardButton.Yes:return
        self.analizar.emit(self.entrada.toPlainText(),self.obra.toPlainText(),self.ingreso.value(),ia)

    def mostrar_estado(self,texto,ocupado):
        self.estado.setText(texto);self.local.setEnabled(not ocupado);self.ia.setEnabled(not ocupado)
