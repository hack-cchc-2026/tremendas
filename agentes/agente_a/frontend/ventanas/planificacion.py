from PyQt6.QtWidgets import QMessageBox, QTableWidgetItem, QPushButton
from PyQt6.QtCore import pyqtSignal
from comun.planificacion import Barra, Planificacion


class CartaGanttObra(Planificacion):
    direccion = True
    reprogramar = pyqtSignal()

    def __init__(self, ventana):
        super().__init__(ventana)
        boton = QPushButton("Reprogramación de la Gantt")
        boton.clicked.connect(self.reprogramar.emit)
        self.layout().insertWidget(1, boton)

    def cambiar(self, accion):
        seleccion = self.tabla.item(self.tabla.currentRow(), 0)
        self.cambio.emit(accion, self.nombre.text(), seleccion.text() if seleccion else "")

    def confirmar_archivo(self):
        respuesta = QMessageBox.question(self, "Archivar", "¿Archivar la última etapa conservando sus datos?")
        self.confirmado.emit(respuesta == QMessageBox.StandardButton.Yes)

    def mostrar_gantt(self, titulo, filas, total):
        self.titulo.setText(titulo)
        self.tabla.setRowCount(0)
        for i, (columnas, nota, inicio, dias, avance, atraso) in enumerate(filas):
            self.tabla.insertRow(i)
            for j, texto in enumerate(columnas):
                item = QTableWidgetItem(texto)
                item.setToolTip(nota)
                self.tabla.setItem(i, j, item)
            self.tabla.setCellWidget(i, 4, Barra(inicio, dias, avance, atraso, total))

