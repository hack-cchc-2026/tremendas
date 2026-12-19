from comun.informes import Informes
from PyQt6.QtGui import QTextCursor
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QPushButton,QDialog,QVBoxLayout,QTextBrowser


class InformesCostos(Informes):
    area = "Costos"
    solicitar_analisis=pyqtSignal()

    def __init__(self, ventana):
        super().__init__(ventana)
        self.texto.setMinimumHeight(320)
        self.texto.setMaximumHeight(550)
        form=self.tabs.widget(0).layout()
        analizar=QPushButton("Diagnóstico predictivo · texto libre e IA")
        analizar.clicked.connect(self.solicitar_analisis.emit)
        form.insertWidget(0,analizar)
        previa=QPushButton("Vista previa Markdown")
        previa.clicked.connect(self.preview)
        form.addWidget(previa)
        form.addStretch(1)
        form.setStretch(form.indexOf(self.texto),4)

    def mostrar_borrador(self,titulo,contenido):
        super().mostrar_borrador(titulo,contenido)
        self.texto.moveCursor(QTextCursor.MoveOperation.Start)


    def preview(self):
        dialogo=QDialog(self);dialogo.setWindowTitle("Vista previa del informe")
        dialogo.resize(1000,760)
        l=QVBoxLayout(dialogo)
        navegador=QTextBrowser();navegador.setOpenExternalLinks(False)
        navegador.setMarkdown(self.texto.toPlainText());l.addWidget(navegador)
        dialogo.exec()
