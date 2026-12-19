"""Panel de Dirección: evaluaciones de seguridad recibidas y seguimiento."""
from PyQt6.QtCore import Qt, pyqtSignal, QSignalBlocker
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (QVBoxLayout, QHBoxLayout, QWidget, QComboBox, QPushButton,
                             QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView)
from ..estilo import etiqueta, tarjeta

COLORES = {"Por evaluar":"#FFA54F","Leve":"#55A9FF","Moderada":"#FFA54F","Grave":"#FF8782"}

def clp(valor):
    return "$" + f"{valor:,}".replace(",", ".")


class VistaPrevencion(QWidget):
    actualizar = pyqtSignal()
    preparar = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.filas = []
        self.conectado = False
        self.cargado = False
        l = QVBoxLayout(self)
        l.setContentsMargins(0,0,0,0); l.setSpacing(12)
        cabecera = QHBoxLayout()
        cabecera.addWidget(etiqueta("Prevención","titulo"))
        cabecera.addStretch()
        b = QPushButton("Actualizar")
        b.clicked.connect(self.actualizar.emit);cabecera.addWidget(b)
        l.addLayout(cabecera)
        self.estado = etiqueta("Esperando evaluaciones de la obra.","pista")
        l.addWidget(self.estado)
        indicadores = QHBoxLayout()
        indicadores.setSpacing(12)
        self.kpis = []
        for titulo, color in (("Evaluaciones recibidas","#55A9FF"),("Por evaluar","#FFA54F"),
                              ("Evaluaciones graves","#FF8782"),("Mayor costo estimado","#33E2CA")):
            card, c = tarjeta(13)
            c.addWidget(etiqueta(titulo,"pista"))
            valor = etiqueta("—","titulo")
            valor.setStyleSheet("color:"+color)
            c.addWidget(valor);self.kpis.append(valor)
            indicadores.addWidget(card,1)
        l.addLayout(indicadores)
        card,c = tarjeta(14)
        fila = QHBoxLayout()
        fila.addWidget(etiqueta("Evaluaciones por etapa","tituloTarjeta"))
        fila.addStretch()
        self.etapa = QComboBox(); self.etapa.addItem("Todas las etapas","")
        self.gravedad = QComboBox();self.gravedad.addItems(["Todas las gravedades",*COLORES])
        fila.addWidget(self.etapa);fila.addWidget(self.gravedad)
        c.addLayout(fila)
        self.tabla = QTableWidget(0,5)
        self.tabla.setHorizontalHeaderLabels(["Fecha","Etapa","Origen","Gravedad","Costo estimado"])
        self.tabla.verticalHeader().hide()
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabla.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tabla.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.tabla.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabla.setMinimumHeight(175)
        c.addWidget(self.tabla)
        self.contador = etiqueta("Sin datos confirmados.","pista")
        c.addWidget(self.contador)
        l.addWidget(card,1)
        abajo = QHBoxLayout()
        seguimiento, sc = tarjeta(14)
        sc.addWidget(etiqueta("Seguimiento de prevención","tituloTarjeta"))
        self.seguimiento = etiqueta("Solicita una actualización de evaluaciones, medidas y responsables.")
        sc.addWidget(self.seguimiento)
        sc.addStretch()
        self.solicitar = QPushButton("Preparar solicitud a Prevención")
        self.solicitar.clicked.connect(lambda:self.preparar.emit(self.etapa.currentData() or ""))
        self.solicitar.setEnabled(False);sc.addWidget(self.solicitar)
        abajo.addWidget(seguimiento,1)
        ultimo, uc = tarjeta(14)
        uc.addWidget(etiqueta("Último informe recibido en sesión","tituloTarjeta"))
        self.texto = etiqueta("Sin informes","informe")
        uc.addWidget(self.texto);uc.addStretch()
        abajo.addWidget(ultimo,1)
        l.addLayout(abajo)
        self.etapa.currentIndexChanged.connect(self.filtrar)
        self.gravedad.currentIndexChanged.connect(self.filtrar)

    def habilitar(self, conectado):
        self.conectado=conectado
        self.solicitar.setEnabled(conectado)

    def reiniciar(self):
        self.cargado=False; self.filas=[]
        self.estado.setText("Consultando evaluaciones de la obra…")
        with QSignalBlocker(self.etapa):
            self.etapa.clear();self.etapa.addItem("Todas las etapas","")
        self.gravedad.setCurrentIndex(0)
        self.filtrar()

    def mostrar(self, texto):
        self.texto.setText(texto[:700])

    def mostrar_datos(self, datos):
        if "error" in datos:
            self.reiniciar();self.estado.setText(datos["error"]);return
        self.cargado=True
        self.filas=datos.get("filas",[])
        self.estado.setText(f'{datos.get("nombre","Obra")} · Evaluaciones de D a Dirección · Hasta {datos.get("limite",200)} registros recientes')
        previo=self.etapa.currentData()
        with QSignalBlocker(self.etapa):
            self.etapa.clear();self.etapa.addItem("Todas las etapas","")
            for clave,nombre in dict((x["etapa"],x["nombre"]) for x in self.filas).items():
                self.etapa.addItem(f"{clave} · {nombre}",clave)
            self.etapa.setCurrentIndex(max(0,self.etapa.findData(previo)))
        self.filtrar()

    def filtrar(self,*_):
        etapa=self.etapa.currentData()
        gravedad=self.gravedad.currentText()
        filas=[x for x in self.filas if (not etapa or x["etapa"]==etapa) and
               (gravedad not in COLORES or x["gravedad"]==gravedad)]
        pendientes=sum(x["gravedad"]=="Por evaluar" for x in filas)
        graves=sum(x["gravedad"]=="Grave" for x in filas)
        valores=(len(filas),pendientes,graves,clp(max(x["costo"] for x in filas)) if filas else "—")
        for kpi,v in zip(self.kpis,valores):
            kpi.setText(str(v) if self.cargado else "—")
        self.tabla.setRowCount(len(filas))
        for i,x in enumerate(filas):
            for j,v in enumerate((x["fecha"],x["etapa"]+" · "+x["nombre"],x["fuente"],x["gravedad"],clp(x["costo"]))):
                item=QTableWidgetItem(str(v))
                if j==3:item.setForeground(QColor(COLORES[x["gravedad"]]))
                self.tabla.setItem(i,j,item)
        self.contador.setText(f"{len(filas)} evaluaciones · Las evaluaciones no equivalen a accidentes únicos ni a casos cerrados." if self.cargado else "Sin datos confirmados.")
        if not self.cargado or not filas:
            self.seguimiento.setText("No hay evaluaciones para esta selección. La falta de reportes no confirma ausencia de riesgos.")
        elif graves or pendientes:
            self.seguimiento.setText(f"{graves} evaluaciones graves y {pendientes} por evaluar. Solicita a Prevención estado de las medidas, responsables y plazos.")
        else:
            self.seguimiento.setText("Solicita confirmar las medidas y el estado de seguimiento. La gravedad informada no certifica la resolución del caso.")
