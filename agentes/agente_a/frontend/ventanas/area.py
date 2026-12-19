from PyQt6.QtWidgets import QVBoxLayout, QWidget, QTableWidget, QTableWidgetItem, QHeaderView
from ..estilo import etiqueta, tarjeta


class VistaArea(QWidget):
    """Último reporte recibido de un área, sin consultar datos de otros agentes."""
    def __init__(self, titulo, pie="Último informe recibido"):
        super().__init__()
        l = QVBoxLayout(self)
        l.setContentsMargins(0,0,0,0)
        l.addWidget(etiqueta(titulo,"titulo"))
        card, interior = tarjeta()
        interior.addWidget(etiqueta(pie,"tituloTarjeta"))
        self.texto = etiqueta("Sin informes","informe")
        interior.addWidget(self.texto)
        l.addWidget(card)
        l.addStretch()

    def mostrar(self, texto):
        self.texto.setText(texto)


class VistaPlanificacion(VistaArea):
    def __init__(self):
        super().__init__("Planificación")
        card, interior = tarjeta()
        interior.addWidget(etiqueta("Etapas programadas","tituloTarjeta"))
        self.tabla = QTableWidget(0,4)
        self.tabla.setHorizontalHeaderLabels(["Etapa","Actividad","Días","Avance"])
        self.tabla.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        interior.addWidget(self.tabla)
        self.layout().insertWidget(2,card)

    def mostrar_gantt(self, titulo, filas, total):
        self.tabla.setRowCount(len(filas))
        for i,(columnas,nota,*_) in enumerate(filas):
            for j,texto in enumerate(columnas):
                item = QTableWidgetItem(texto)
                item.setToolTip(nota)
                self.tabla.setItem(i,j,item)


class VistaPendiente(QWidget):
    def __init__(self,titulo,mensaje):
        super().__init__()
        l = QVBoxLayout(self)
        l.setContentsMargins(0,0,0,0)
        l.addWidget(etiqueta(titulo,"titulo"))
        card, interior = tarjeta()
        interior.addWidget(etiqueta(mensaje,"informe"))
        l.addWidget(card)
        l.addStretch()
