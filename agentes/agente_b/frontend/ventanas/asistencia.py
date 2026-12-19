from PyQt6.QtWidgets import QTableWidget,QTableWidgetItem,QHeaderView
from ..estilo import Pagina, texto

class Asistencia(Pagina):
    def __init__(self):
        super().__init__("Asistencia","Disponibilidad de los trabajadores programados en la jornada seleccionada.")
        self.estado=texto("Abre Plan diario IA y carga una jornada.","badge")
        self.caja.addWidget(self.estado)
        self.tabla=QTableWidget(0,3);self.tabla.setHorizontalHeaderLabels(["Trabajador","Oficio","Estado"])
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabla.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tabla.setMinimumHeight(260);self.caja.addWidget(self.tabla);self.caja.addStretch()

    def mostrar(self,d):
        if "personal" not in d:return
        self.estado.setText(f"Jornada {d['fecha']} · revisión {d['version']}")
        self.tabla.setRowCount(len(d["personal"]))
        for i,x in enumerate(d["personal"]):
            for j,k in enumerate(("id","oficio","estado")):self.tabla.setItem(i,j,QTableWidgetItem(x[k]))
