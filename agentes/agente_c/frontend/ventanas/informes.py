from comun.informes import Informes
from PyQt6.QtGui import QTextCursor


class InformesCostos(Informes):
    area = "Costos"

    def __init__(self, ventana):
        super().__init__(ventana)
        self.texto.setMinimumHeight(320)
        self.texto.setMaximumHeight(550)
        form=self.tabs.widget(0).layout()
        form.addStretch(1)
        form.setStretch(4,4)

    def mostrar_borrador(self,titulo,contenido):
        super().mostrar_borrador(titulo,contenido)
        self.texto.moveCursor(QTextCursor.MoveOperation.Start)

