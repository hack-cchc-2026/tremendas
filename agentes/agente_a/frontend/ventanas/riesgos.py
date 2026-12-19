from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QWidget,QVBoxLayout,QTableWidget,QTableWidgetItem,QHeaderView,QPushButton
from PyQt6.QtGui import QColor
from ..estilo import etiqueta, tarjeta


class VistaRiesgos(QWidget):
    preparar = pyqtSignal(str)
    reprogramar = pyqtSignal(str)
    def __init__(self):
        super().__init__()
        self.filas=[]
        l=QVBoxLayout(self);l.setContentsMargins(0,0,0,0);l.setSpacing(14)
        l.addWidget(etiqueta("Riesgos operacionales","titulo"))
        l.addWidget(etiqueta("Dotación por etapa · Últimos reportes de Planificación en esta sesión.","pista"))
        card,c=tarjeta()
        self.estado=etiqueta("Sin reportes de dotación","tituloTarjeta")
        c.addWidget(self.estado)
        self.tabla=QTableWidget(0,5)
        self.tabla.setHorizontalHeaderLabels(["Etapa","Disponibles","Requeridos","Brecha","Riesgo"])
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabla.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabla.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tabla.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.tabla.setMinimumHeight(115)
        self.tabla.setMaximumHeight(175)
        self.tabla.setStyleSheet("QTableWidget::item:selected { background: #35434e; color: #ffffff; }")
        self.tabla.verticalHeader().hide()
        c.addWidget(self.tabla);l.addWidget(card)
        detalle,d=tarjeta()
        self.titulo=etiqueta("Plan de recuperación","tituloTarjeta")
        self.texto=etiqueta("Selecciona una etapa con reporte. Las recomendaciones requieren validación de Dirección y Prevención.")
        self.boton=QPushButton("Preparar directiva (sin enviar)")
        self.boton.setStyleSheet("QPushButton {background:#33E2CA;color:#071B29;border-radius:7px;padding:10px 14px} QPushButton:hover {background:#55A9FF} QPushButton:disabled {background:#39424B;color:#A1ABB5}")
        self.boton.setEnabled(False)
        self.boton.clicked.connect(self.emitir)
        self.b_reprogramar=QPushButton("Simular reprogramación de la Gantt")
        self.b_reprogramar.setStyleSheet(self.boton.styleSheet())
        self.b_reprogramar.setEnabled(False)
        self.b_reprogramar.clicked.connect(self.emitir_reprogramacion)
        d.addWidget(self.titulo);d.addWidget(self.texto);d.addWidget(self.b_reprogramar);d.addWidget(self.boton)
        l.addWidget(detalle);l.addStretch()
        self.tabla.currentCellChanged.connect(self.seleccionar)

    def mostrar(self,filas):
        anterior=self.tabla.currentRow()
        previo=self.filas[anterior]["etapa"] if 0<=anterior<len(self.filas) else None
        self.filas=filas
        criticos=sum(r["nivel"]=="CRÍTICO" for r in filas)
        self.estado.setText(f"{len(filas)} {'etapa reportada' if len(filas)==1 else 'etapas reportadas'} · {criticos} {'crítica' if criticos==1 else 'críticas'}" if filas else "Sin reportes de dotación")
        self.tabla.blockSignals(True)
        self.tabla.setRowCount(len(filas))
        colores={"CRÍTICO":"#FF8782","ALTO":"#FFB46A","CONTROLADO":"#33E2CA","CERRADO":"#B8C4D0","REVISAR":"#55A9FF"}
        for i,r in enumerate(filas):
            for j,x in enumerate((r["etapa"]+" · "+r["nombre"],r["disponible"],r["requerida"],r["brecha"],r["nivel"])):
                item=QTableWidgetItem(str(x))
                if j==4:item.setForeground(QColor(colores[r["nivel"]]))
                self.tabla.setItem(i,j,item)
        self.tabla.blockSignals(False)
        if filas:
            fila=next((i for i,r in enumerate(filas) if r["etapa"]==previo),0)
            self.tabla.setCurrentCell(fila,0);self.seleccionar(fila)
        else:self.seleccionar(-1)

    def seleccionar(self,fila,*_):
        if not 0<=fila<len(self.filas):
            self.titulo.setText("Plan de recuperación")
            self.titulo.setStyleSheet("")
            self.texto.setText("Sin datos confirmados para esta obra. Solicita a Planificación un reporte de dotación.")
            self.boton.setEnabled(False);self.b_reprogramar.setEnabled(False);return
        r=self.filas[fila]
        self.titulo.setText(r["nivel"]+" · "+r["etapa"]+" · "+r["titulo"])
        self.titulo.setStyleSheet("color: "+{"CRÍTICO":"#FF8782","ALTO":"#FFB46A","CONTROLADO":"#33E2CA","CERRADO":"#B8C4D0","REVISAR":"#55A9FF"}[r["nivel"]])
        siguientes=r.get("siguientes",[])
        impacto=("Etapas posteriores en la Gantt: "+", ".join(siguientes)+". Verifica si dependen del frente afectado.") if siguientes else "No hay etapas posteriores en la Gantt."
        self.texto.setText(f"Reporte {r['hora']} · Mínimo validado: {r['minima']} · Avance: {r['avance']:.1f}% · Atraso registrado: {r['atraso']} días\n"
                          +impacto+"\n\n"+"\n".join(f"{i}. {rol}: {accion}" for i,(rol,accion) in enumerate(r["acciones"],1)))
        self.b_reprogramar.setEnabled(True)
        self.boton.setEnabled(r["nivel"] in ("CRÍTICO","ALTO","REVISAR"))

    def emitir(self):
        fila=self.tabla.currentRow()
        if 0<=fila<len(self.filas):self.preparar.emit(self.filas[fila]["etapa"])

    def emitir_reprogramacion(self):
        fila=self.tabla.currentRow()
        if 0<=fila<len(self.filas):self.reprogramar.emit(self.filas[fila]["etapa"])
