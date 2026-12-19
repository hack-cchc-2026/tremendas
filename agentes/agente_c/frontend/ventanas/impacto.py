from PyQt6.QtCore import pyqtSignal, QSignalBlocker
from PyQt6.QtWidgets import (QWidget,QVBoxLayout,QFormLayout,QLabel,QSpinBox,QDoubleSpinBox,
    QLineEdit,QPushButton,QGroupBox,QScrollArea,QTableWidget,QHeaderView,QPlainTextEdit,QHBoxLayout)
from comun.costos import MAX_MONTO

class VistaImpacto(QWidget):
    calcular = pyqtSignal(dict)
    solicitar_gantt = pyqtSignal()
    invalidar = pyqtSignal()
    informe = pyqtSignal()

    def __init__(self,parent):
        super().__init__(parent)
        root=QVBoxLayout(self)
        scroll=QScrollArea();scroll.setWidgetResizable(True);root.addWidget(scroll)
        body=QWidget();scroll.setWidget(body);l=QVBoxLayout(body)
        titulo=QLabel("Impacto económico de atrasos y desperdicios");titulo.setObjectName("titulo");titulo.setWordWrap(True);l.addWidget(titulo)
        self.contexto=QLabel();self.contexto.setWordWrap(True);l.addWidget(self.contexto)
        columnas=QHBoxLayout();columnas.setSpacing(20);l.addLayout(columnas,1)
        izquierda=QVBoxLayout();derecha=QVBoxLayout();columnas.addLayout(izquierda,5);columnas.addLayout(derecha,6)
        grupo=QGroupBox("1 · Plazos y costos adicionales");f=QFormLayout(grupo)
        self.fuente=QLabel("Días manuales por confirmar");self.fuente.setWordWrap(True)
        cargar=QPushButton("Actualizar días desde Gantt");cargar.clicked.connect(self.solicitar_gantt.emit)
        f.addRow(cargar);f.addRow(self.fuente)
        self.real=self.numero(9999);self.futuro=self.numero(9999)
        self.mano=self.numero();self.equipos=self.numero();self.generales=self.numero()
        self.pendiente=self.numero(minimo=-1);self.pendiente.setSpecialValueText("Sin estimar");self.pendiente.setValue(-1)
        for nombre,campo in (("Días reales ya incurridos",self.real),("Días futuros adicionales",self.futuro),
          ("Mano de obra ociosa (CLP/día)",self.mano),("Equipos ociosos (CLP/día)",self.equipos),
          ("Gastos generales adicionales (CLP/día)",self.generales),("Pendiente normal, sin pérdidas futuras (CLP)",self.pendiente)):
            f.addRow(nombre,campo)
        nota=QLabel("Los costos históricos deben estar incluidos en el gasto acumulado. Usa costos incrementales, no el costo total de la jornada.");nota.setWordWrap(True);f.addRow(nota);izquierda.addWidget(grupo)
        grupo=QGroupBox("2 · Desperdicio de materiales");gl=QVBoxLayout(grupo)
        self.tabla=QTableWidget(4,4);self.tabla.setHorizontalHeaderLabels(["Material / unidad","Merma real","Merma futura","Costo unidad CLP"])
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabla.verticalHeader().hide();self.tabla.setMinimumHeight(222);self.tabla.verticalHeader().setDefaultSectionSize(42)
        self.filas=[]
        for i in range(4):
            nombre=QLineEdit();nombre.setMaxLength(60);nombre.setPlaceholderText("Ej. cemento / saco")
            real=QDoubleSpinBox();futuro=QDoubleSpinBox()
            for c in (real,futuro):c.setRange(0,1_000_000);c.setDecimals(3);c.setGroupSeparatorShown(True)
            precio=self.numero()
            for j,c in enumerate((nombre,real,futuro,precio)):self.tabla.setCellWidget(i,j,c)
            nombre.textChanged.connect(self.editar)
            for c in (real,futuro,precio):c.valueChanged.connect(self.editar)
            self.filas.append((nombre,real,futuro,precio))
        gl.addWidget(self.tabla);derecha.addWidget(grupo)
        grupo=QGroupBox("3 · Medidas preventivas (supuestos)");f=QFormLayout(grupo)
        self.evitar_atraso=self.numero(100);self.evitar_atraso.setSuffix(" %")
        self.evitar_merma=self.numero(100);self.evitar_merma.setSuffix(" %")
        self.implementar=self.numero()
        f.addRow("Reducción de costo por atraso futuro",self.evitar_atraso);f.addRow("Reducción de merma futura",self.evitar_merma)
        f.addRow("Costo de implementar medidas (CLP)",self.implementar)
        b=QPushButton("Calcular pérdidas y costo final");b.clicked.connect(self.emitir);f.addRow(b);izquierda.addWidget(grupo);izquierda.addStretch()
        self.resultado=QPlainTextEdit();self.resultado.setReadOnly(True);self.resultado.setMinimumHeight(230);derecha.addWidget(QLabel("Resultado económico"));derecha.addWidget(self.resultado,1)
        self.b_informe=QPushButton("Preparar informe económico");self.b_informe.setEnabled(False);self.b_informe.clicked.connect(self.informe.emit);derecha.addWidget(self.b_informe)
        self.origen="Manual"
        self.real.valueChanged.connect(self.dias_editados);self.futuro.valueChanged.connect(self.dias_editados)
        for c in (self.mano,self.equipos,self.generales,self.pendiente,self.evitar_atraso,self.evitar_merma,self.implementar):c.valueChanged.connect(self.editar)
    def numero(self,maximo=MAX_MONTO,minimo=0):
        c=QSpinBox();c.setRange(minimo,maximo);c.setGroupSeparatorShown(True);return c
    def editar(self,*_):
        self.resultado.setPlainText("Datos modificados. Vuelve a calcular.")
        self.b_informe.setEnabled(False);self.invalidar.emit()
    def dias_editados(self,*_):
        self.origen="Manual";self.fuente.setText("Días editados manualmente; confirmar con Planificación.");self.editar()
    def mostrar_contexto(self,d):
        self.contexto.setText(f"B{d['etapa']} · Presupuesto ${d['presupuesto']:,} · Gasto ${d['gasto']:,}".replace(",","."))
        self.origen="Manual";self.fuente.setText("Días manuales por confirmar; actualiza desde Gantt.")
        campos=(self.real,self.futuro,self.mano,self.equipos,self.generales,self.pendiente,self.evitar_atraso,self.evitar_merma,self.implementar)
        for c in campos:
            with QSignalBlocker(c):c.setValue(-1 if c is self.pendiente else 0)
        for fila in self.filas:
            for c in fila:
                with QSignalBlocker(c):
                    if isinstance(c,QLineEdit):c.clear()
                    else:c.setValue(0)
        registro=d.get("registro")
        if registro:
            x=registro["datos"]
            for c, clave in zip(campos,("dias_reales","dias_futuros","mano_obra","equipos","generales","pendiente","evitar_atraso","evitar_merma","implementar")):
                with QSignalBlocker(c):c.setValue(x[clave])
            for fila,mat in zip(self.filas,x["materiales"]):
                for c,clave in zip(fila,("nombre","real","futuro","precio")):
                    with QSignalBlocker(c):
                        if isinstance(c,QLineEdit):c.setText(mat[clave])
                        else:c.setValue(mat[clave])
            self.origen=x["origen"];self.fuente.setText("Último cálculo · "+self.origen+"; actualiza si cambió la Gantt.")
            self.mostrar(registro["texto"])
        else:
            self.editar()
    def gantt(self,d):
        if "error" in d:
            self.fuente.setText(d["error"]+" Compras/Costos puede ingresar días manuales.");return
        with QSignalBlocker(self.real),QSignalBlocker(self.futuro):
            self.real.setValue(d["atraso_real"]);self.futuro.setValue(d["atraso_adicional"])
        self.origen="Gantt · "+d["obra_nombre"]+" / "+d["nombre"]
        self.fuente.setText(self.origen+" · avance "+str(round(d["avance"],1))+"% · atraso total registrado: "+str(d["atraso_total"])+" días totales.")
        self.editar()
    def emitir(self):
        ms=[dict(nombre=n.text(),real=a.value(),futuro=b.value(),precio=p.value()) for n,a,b,p in self.filas]
        self.calcular.emit(dict(pendiente=self.pendiente.value(),dias_reales=self.real.value(),dias_futuros=self.futuro.value(),
            mano_obra=self.mano.value(),equipos=self.equipos.value(),generales=self.generales.value(),materiales=ms,
            evitar_atraso=self.evitar_atraso.value(),evitar_merma=self.evitar_merma.value(),implementar=self.implementar.value(),origen=self.origen))
    def mostrar(self,texto):
        self.resultado.setPlainText(texto);self.b_informe.setEnabled(True)
    def error(self,texto):
        self.resultado.setPlainText(texto);self.b_informe.setEnabled(False)
