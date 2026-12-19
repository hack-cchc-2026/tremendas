from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QTableWidget, QTableWidgetItem, QHeaderView
from PyQt6.QtGui import QColor
from ..estilo import Pagina, tarjeta, texto

EQUIPO = (("Juan Pérez","Electricidad","Presente","Cableado","07:55"),
          ("Pedro Díaz","Ayudante","Atrasado","Ductos","08:18"),
          ("María Soto","Inspección","Ausente","Pruebas","—"))


class Trabajadores(Pagina):
    def __init__(self):
        super().__init__("Trabajadores", "Selecciona una persona para revisar su ficha.")
        self.caja.addWidget(texto("Demostración · Personal y asignaciones de ejemplo", "demo"))
        self.tabla = tabla_equipo(["Nombre","Oficio","Asistencia","Meta"], (0,1,2,3))
        self.caja.addWidget(self.tabla)
        card, l = tarjeta()
        self.nombre = texto("", "h")
        self.ficha = texto("")
        l.addWidget(self.nombre)
        l.addWidget(self.ficha)
        self.caja.addWidget(card)
        self.tabla.currentCellChanged.connect(self.mostrar)
        self.tabla.setCurrentCell(0,0)
        self.caja.addStretch()

    def mostrar(self, fila, *_):
        nombre, oficio, estado, meta, entrada = EQUIPO[fila]
        self.nombre.setText(nombre)
        self.ficha.setText(f"{oficio}   ·   {estado}   ·   Entrada {entrada}\nMeta asignada: {meta}")


def tabla_equipo(titulos, indices):
    tabla = QTableWidget(len(EQUIPO), len(indices))
    tabla.setHorizontalHeaderLabels(titulos)
    tabla.verticalHeader().hide()
    tabla.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    tabla.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
    tabla.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
    tabla.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
    tabla.setAlternatingRowColors(True)
    tabla.setShowGrid(False)
    tabla.setMinimumHeight(220)
    for i, persona in enumerate(EQUIPO):
        tabla.setRowHeight(i, 46)
        for j, k in enumerate(indices):
            item = QTableWidgetItem(persona[k])
            if k == 2:
                item.setForeground(QColor(("#33E2CA","#FFA54F","#FF8782")[i]))
            tabla.setItem(i,j,item)
    return tabla
