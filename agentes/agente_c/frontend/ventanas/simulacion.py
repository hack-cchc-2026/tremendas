from PyQt6.QtCore import Qt, pyqtSignal, QSignalBlocker, QLocale
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QFormLayout,
                             QLabel, QGroupBox, QComboBox, QSpinBox, QPushButton,
                             QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView)
from PyQt6.QtGui import QColor
from comun import costos


def etiqueta(texto, nombre=""):
    l=QLabel(texto)
    l.setTextFormat(Qt.TextFormat.PlainText)
    l.setWordWrap(True)
    l.setObjectName(nombre)
    return l


class SimulacionCostos(QWidget):
    calcular = pyqtSignal(int,str,int,int)
    invalidar = pyqtSignal()
    abrir_informe = pyqtSignal()

    def __init__(self, parent):
        super().__init__(parent)
        l=QVBoxLayout(self)
        l.setContentsMargins(22,18,22,18)
        l.setSpacing(12)
        l.addWidget(etiqueta("Simulación de medidas", "titulo"))
        self.contexto=etiqueta("Selecciona una etapa desde el panel. Análisis estimado en CLP.", "pista")
        l.addWidget(self.contexto)
        grupo=QGroupBox("Supuestos de la medida")
        form=QFormLayout(grupo)
        self.pendiente=self.monto(-1)
        self.pendiente.setSpecialValueText("Sin estimar")
        self.medida=QComboBox()
        self.medida.addItems(costos.MEDIDAS)
        self.costo=self.monto()
        self.ahorro=self.monto()
        form.addRow("Gasto futuro sin medida", self.pendiente)
        form.addRow("Medida",self.medida)
        form.addRow("Costo de implementar",self.costo)
        form.addRow("Ahorro futuro estimado",self.ahorro)
        form.addRow(etiqueta("El gasto futuro es lo que falta por gastar sin aplicar la medida. El ahorro no puede incluir dinero ya gastado ni superar ese monto.", "pista"))
        b=QPushButton("Calcular escenario")
        b.clicked.connect(self.emitir)
        form.addRow(b)
        l.addWidget(grupo)
        grupo=QGroupBox("Resultado · Sin medida frente a con medida")
        r=QVBoxLayout(grupo)
        self.estado=etiqueta("Completa los supuestos para comparar.", "destacado")
        r.addWidget(self.estado)
        self.tabla=QTableWidget(3,3)
        self.tabla.setHorizontalHeaderLabels(["Indicador","Sin medida","Con medida"])
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabla.verticalHeader().hide()
        self.tabla.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabla.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.tabla.setFixedHeight(132)
        r.addWidget(self.tabla)
        self.explicacion=etiqueta("Costo final = gasto acumulado + gasto futuro + costo de la medida − ahorro.\nSobrecosto % = exceso sobre el presupuesto ÷ presupuesto × 100.", "pista")
        r.addWidget(self.explicacion)
        l.addWidget(grupo)
        self.b_informe=QPushButton("Crear informe con la simulación")
        self.b_informe.setEnabled(False)
        self.b_informe.clicked.connect(self.abrir_informe.emit)
        l.addWidget(self.b_informe)
        l.addStretch()
        for campo in (self.pendiente,self.costo,self.ahorro):
            campo.valueChanged.connect(self.editar)
        self.medida.currentIndexChanged.connect(self.editar)
        self.limpiar_tabla()

    def monto(self, minimo=0):
        c=QSpinBox()
        c.setRange(minimo,costos.MAX_MONTO)
        c.setValue(minimo)
        c.setGroupSeparatorShown(True)
        c.setLocale(QLocale(QLocale.Language.Spanish,QLocale.Country.Chile))
        c.setPrefix("$ ")
        return c

    def limpiar_tabla(self):
        for i,n in enumerate(("Costo final proyectado","Sobrecosto proyectado CLP","Sobrecosto proyectado %")):
            for j,t in enumerate((n,"—","—")):
                self.tabla.setItem(i,j,QTableWidgetItem(t))
        self.b_informe.setEnabled(False)
        self.explicacion.setText("Costo final con medida = gasto acumulado + pendiente + costo − ahorro.\nSobrecosto % = exceso sobre el presupuesto ÷ presupuesto × 100.")

    def editar(self,*_):
        self.limpiar_tabla()
        self.estado.setText("Supuestos modificados · vuelve a calcular")
        self.invalidar.emit()

    def emitir(self):
        self.calcular.emit(self.pendiente.value(),self.medida.currentText(),self.costo.value(),self.ahorro.value())

    def mostrar_contexto(self,datos):
        self.contexto.setText(f"B{datos['etapa']} · Presupuesto {costos.clp(datos['presupuesto'])} · Gasto acumulado {costos.clp(datos['gasto'])}")
        escenario=datos["escenario"]
        with QSignalBlocker(self.pendiente),QSignalBlocker(self.medida),QSignalBlocker(self.costo),QSignalBlocker(self.ahorro):
            self.pendiente.setValue(escenario["pendiente"] if escenario else -1)
            self.medida.setCurrentText(escenario["medida"] if escenario else costos.MEDIDAS[0])
            self.costo.setValue(escenario["costo"] if escenario else 0)
            self.ahorro.setValue(escenario["ahorro"] if escenario else 0)
        if escenario:
            self.mostrar(escenario)
        else:
            self.limpiar_tabla()
            self.estado.setText("Completa el gasto pendiente y los supuestos de la medida.")
            self.explicacion.setText("Costo final con medida = gasto acumulado + pendiente + costo − ahorro.\nSobrecosto % = exceso sobre el presupuesto ÷ presupuesto × 100.")

    def mostrar(self,r):
        pp=r["diferencia_pp"]
        cambio=("Sin porcentaje válido" if pp is None else
                ("Reducción de " if pp>0 else "Aumento de " if pp<0 else "Variación de ")+
                f"{abs(pp):.2f}".replace(".", ",")+" puntos porcentuales")
        self.estado.setText(costos.efecto(r) + " · " + cambio)
        for i,(a,b) in enumerate(((costos.clp(r["sin_medida"]),costos.clp(r["con_medida"])),
                                  (costos.clp(r["exceso_base"]),costos.clp(r["exceso_medida"])),
                                  (costos.porcentaje(r["pct_base"]),costos.porcentaje(r["pct_medida"])))):
            for j,t in enumerate((a,b),1):
                item=QTableWidgetItem(t)
                if j==2:
                    item.setForeground(QColor("#33E2CA" if r["neto"]>=0 else "#FFB46A"))
                self.tabla.setItem(i,j,item)
        self.explicacion.setText(
            f"Sin medida: {costos.clp(r['gasto'])} + {costos.clp(r['pendiente'])} = {costos.clp(r['sin_medida'])}.\n"
            f"Con medida: {costos.clp(r['sin_medida'])} + {costos.clp(r['costo'])} − {costos.clp(r['ahorro'])} = {costos.clp(r['con_medida'])}.\n"
            "El porcentaje es el exceso sobre el presupuesto dividido por el presupuesto × 100. "
            "El gasto real no cambia; el resultado depende de los supuestos ingresados.")
        self.b_informe.setEnabled(True)

    def error(self,texto):
        self.limpiar_tabla()
        self.estado.setText(texto)
