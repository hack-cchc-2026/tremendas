from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QComboBox,
                             QTableWidget, QTableWidgetItem, QHeaderView,
                             QPushButton, QMessageBox, QAbstractItemView)
from PyQt6.QtGui import QColor
from ..estilo import etiqueta, tarjeta
from comun.planificacion import Barra
from comun.tema_nexoobra import leyenda_gantt


class VistaReprogramacion(QWidget):
    seleccionar = pyqtSignal(str)
    aprobar = pyqtSignal()
    volver = pyqtSignal()

    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0,0,0,0)
        layout.setSpacing(14)
        layout.addWidget(etiqueta("Reprogramación de la Gantt", "titulo"))
        layout.addWidget(etiqueta("Simulación automática a partir del atraso total previsto por Planificación. No modifica la obra hasta confirmar.", "pista"))
        panel, p = tarjeta()
        fila = QHBoxLayout()
        fila.addWidget(etiqueta("Etapa reportada", "campo"))
        self.etapas = QComboBox()
        fila.addWidget(self.etapas, 1)
        p.addLayout(fila)
        self.estado = etiqueta("Sin propuesta", "tituloTarjeta")
        p.addWidget(self.estado)
        self.detalle = etiqueta("Solicita un reporte de dotación con atraso estimado.")
        p.addWidget(self.detalle)
        layout.addWidget(panel)
        comparacion, c = tarjeta()
        c.addWidget(etiqueta("Comparación de cronogramas", "tituloTarjeta"))
        self.tabla = QTableWidget(0, 5)
        self.tabla.setHorizontalHeaderLabels(["Etapa", "Vigente (días)", "Propuesto (días)", "Desplazamiento inicio", "Gantt propuesta"])
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.tabla.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.tabla.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        self.tabla.verticalHeader().hide()
        self.tabla.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabla.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.tabla.setMinimumHeight(180)
        c.addWidget(self.tabla)
        c.addWidget(leyenda_gantt())
        c.addWidget(etiqueta("Los rangos incluyen el atraso previsto. Se conserva la duración base y el avance de cada etapa.", "pista"))
        layout.addWidget(comparacion)
        acciones = QHBoxLayout()
        self.regresar = QPushButton("Volver a Carta Gantt")
        self.aplicar = QPushButton("Aprobar reprogramación")
        self.aplicar.setEnabled(False)
        acciones.addWidget(self.regresar)
        acciones.addStretch()
        acciones.addWidget(self.aplicar)
        layout.addLayout(acciones)
        layout.addStretch()
        self.regresar.clicked.connect(self.volver.emit)
        self.aplicar.clicked.connect(self.confirmar)
        self.etapas.activated.connect(lambda _: self.seleccionar.emit(self.etapas.currentData() or ""))

    def mostrar(self, datos):
        self.etapas.blockSignals(True)
        self.etapas.clear()
        for etapa, nombre in datos["etapas"]:
            self.etapas.addItem(etapa + " · " + nombre, etapa)
        self.etapas.setCurrentIndex(self.etapas.findData(datos["etapa"]))
        self.etapas.blockSignals(False)
        self.tabla.setRowCount(0)
        propuesta = datos.get("propuesta")
        self.estado.setText(datos["estado"])
        self.detalle.setText(datos["detalle"])
        self.aplicar.setEnabled(bool(propuesta) and not datos.get("pendiente"))
        if not propuesta:
            return
        for i, r in enumerate(propuesta["filas"]):
            self.tabla.insertRow(i)
            delta = r["nuevo_inicio"] - r["inicio"]
            valores = [r["etapa"]+" · "+r["nombre"], f'{r["inicio"]}–{r["fin"]}',
                       f'{r["nuevo_inicio"]}–{r["nuevo_fin"]}', f"{delta:+d} días" if delta else "Sin cambio"]
            for j, valor in enumerate(valores):
                item = QTableWidgetItem(valor)
                if j == 2 and (r["inicio"],r["fin"]) != (r["nuevo_inicio"],r["nuevo_fin"]):
                    item.setForeground(QColor("#FFB46A"))
                self.tabla.setItem(i,j,item)
            self.tabla.setCellWidget(i,4,Barra(r["nuevo_inicio"],r["dias"],r["avance"],
                                              r["atraso_nuevo"],propuesta["total_nuevo"]))

    def confirmar(self):
        if QMessageBox.question(self, "Confirmar cambio de fechas",
                               "¿Aplicar la propuesta al cronograma vigente? Confirma que se revisaron recursos, seguridad y precedencias. No autoriza el reinicio de trabajos.") == QMessageBox.StandardButton.Yes:
            self.aprobar.emit()
