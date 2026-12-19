from PyQt6.QtWidgets import QLabel, QSpinBox, QTableWidgetItem
from comun.planificacion import Planificacion


class MetasActividad(Planificacion):
    direccion = False

    def mostrar_metas(self, titulo, metas):
        self.titulo.setText(titulo)
        self.tabla.setRowCount(0)
        for datos in metas:
            self.fila(*datos)

    def mostrar_estado(self, fila, texto):
        self.tabla.cellWidget(fila, 2).setText(texto)

    def fila(self, nombre, avance, texto=""):
        i = self.tabla.rowCount()
        self.tabla.insertRow(i)
        self.tabla.setRowHeight(i, 44)
        item = QTableWidgetItem(nombre)
        self.tabla.setItem(i, 0, item)
        campo = QSpinBox()
        campo.setRange(0, 100)
        campo.setSuffix(" %")
        campo.setValue(avance)
        estado = QLabel(texto)
        campo.valueChanged.connect(lambda valor: self.editar.emit(self.tabla.row(item), valor))
        self.tabla.setCellWidget(i, 1, campo)
        self.tabla.setCellWidget(i, 2, estado)
        self.tabla.setCurrentCell(i, 0)
        if not nombre:
            self.editar.emit(i, avance)
            self.tabla.editItem(self.tabla.item(i, 0))

    def quitar(self):
        if self.tabla.currentRow() >= 0:
            self.tabla.removeRow(self.tabla.currentRow())

    def guardar(self):
        self.guardar_metas.emit([dict(nombre=self.tabla.item(i, 0).text(),
                                      avance=self.tabla.cellWidget(i, 1).value())
                                 for i in range(self.tabla.rowCount())])
