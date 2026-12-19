"""Edición de jornada y revisión de una propuesta de asignaciones."""
from PyQt6.QtCore import pyqtSignal,QDate,QSignalBlocker,QRunnable,QObject,QThreadPool
from PyQt6.QtWidgets import (QDateEdit,QHBoxLayout,QTableWidget,QTableWidgetItem,QHeaderView,
                             QPlainTextEdit,QCheckBox,QAbstractItemView,QVBoxLayout)
from ..estilo import Pagina,boton,texto
from comun import plan_diario,ia_plan_diario

class FinIA(QObject):
    resultado=pyqtSignal(object,str)

class TrabajoIA(QRunnable):
    def __init__(self,clave,plan):
        super().__init__();self.clave=clave;self.plan=plan;self.senal=FinIA()
    def run(self):
        try: salida=ia_plan_diario.analizar(self.plan)
        except ValueError as e: salida=str(e)
        except Exception: salida="No se pudo completar la consulta IA; conserva el plan local."
        self.senal.resultado.emit(self.clave,salida)

class Jornada(Pagina):
    solicitar=pyqtSignal(dict)
    def __init__(self):
        super().__init__("Plan diario inteligente","Planifica por turnos AM/PM y actualiza la jornada cuando cambie la asistencia.")
        self.caja.setSpacing(8)
        self.version=None;self.dirty=False;self.clave=None;self.pendiente=False;self.trabajos={};self.ultima=None
        fila=QHBoxLayout();self.fecha=QDateEdit(QDate.currentDate())
        self.fecha.setCalendarPopup(True);self.fecha.setDisplayFormat("dd/MM/yyyy")
        fila.addWidget(texto("Fecha"));fila.addWidget(self.fecha)
        cargar=boton("Cargar / descartar edición");cargar.clicked.connect(self.leer);fila.addWidget(cargar);fila.addStretch()
        self.caja.addLayout(fila)
        self.estado=texto("Carga la jornada para comenzar.","badge");self.caja.addWidget(self.estado)
        panel=QHBoxLayout();panel.setSpacing(22);self.caja.addLayout(panel,1)
        izquierda=QVBoxLayout();derecha=QVBoxLayout();izquierda.setSpacing(7);derecha.setSpacing(8)
        panel.addLayout(izquierda, 6);panel.addLayout(derecha,4)
        izquierda.addWidget(texto("Personal de la etapa","h"))
        izquierda.addWidget(texto("Utiliza el identificador E de cada trabajador, oficio confirmado y estado: Pendiente, Presente, Ausente o Retirado. No se presume ausencia por falta de marcación.","suave"))
        self.personal=self.tabla(["ID E","Oficio","Estado"])
        izquierda.addWidget(self.personal);self.agregar_controles(izquierda,self.personal,["E","", "Pendiente"])
        izquierda.addWidget(texto("Tareas de la jornada","h"))
        izquierda.addWidget(texto("AM o PM; prioridad 3 = crítica, 1 = baja; oficio igual al del personal; Liberada = Sí solo tras validar precedencias, permisos, materiales y seguridad.","suave"))
        self.tareas=self.tabla(["Tarea","Oficio","Bloque","Mín.","Objetivo","Prioridad","Liberada"])
        izquierda.addWidget(self.tareas);self.agregar_controles(izquierda,self.tareas,["","","AM","1","1","2","No"])
        self.metas=texto("");izquierda.addWidget(self.metas);self.metas_pendientes=[]
        importar=boton("Importar metas pendientes como borrador");importar.clicked.connect(self.importar_metas);izquierda.addWidget(importar)
        fila=QHBoxLayout();self.guardar=boton("Guardar y recalcular plan","primario")
        self.guardar.setEnabled(False);self.guardar.clicked.connect(self.enviar);fila.addWidget(self.guardar)
        self.ia=QCheckBox("Recomendaciones automáticas IA");self.ia.setChecked(True);fila.addWidget(self.ia)
        izquierda.addLayout(fila)
        self.plan=QPlainTextEdit();self.plan.setReadOnly(True);self.plan.setMinimumHeight(180)
        derecha.addWidget(texto("Propuesta actual · no autorizada","h"));derecha.addWidget(self.plan,2)
        self.recomendaciones=QPlainTextEdit();self.recomendaciones.setReadOnly(True);self.recomendaciones.setMinimumHeight(110)
        derecha.addWidget(texto("Análisis de recuperación IA","h"));derecha.addWidget(self.recomendaciones,1)
        self.ia.toggled.connect(self.configurar_ia)
        self.fecha.dateChanged.connect(self.leer)
        izquierda.addStretch()

    def tabla(self,titulos):
        t=QTableWidget(0,len(titulos));t.setHorizontalHeaderLabels(titulos);t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        if len(titulos)==7:
            for k in (2,3,4,5,6):t.horizontalHeader().setSectionResizeMode(k,QHeaderView.ResizeMode.ResizeToContents)
        t.setMinimumHeight(145);t.setMaximumHeight(166);t.verticalHeader().setDefaultSectionSize(32)
        t.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        t.itemChanged.connect(self.editar);return t

    def agregar_controles(self,layout,tabla,valores):
        fila=QHBoxLayout()
        add=boton("Agregar fila");remove=boton("Eliminar seleccionada")
        add.clicked.connect(lambda:self.fila(tabla,valores,True))
        remove.clicked.connect(lambda:self.eliminar(tabla))
        fila.addWidget(add);fila.addWidget(remove);fila.addStretch();layout.addLayout(fila)

    def fila(self,t,vals,editar=False):
        if t.rowCount()>=(60 if t is self.personal else 30):return
        with QSignalBlocker(t):
            i=t.rowCount();t.insertRow(i)
            for j,v in enumerate(vals):t.setItem(i,j,QTableWidgetItem(str(v)))
        if editar:self.editar()

    def eliminar(self,t):
        if t.currentRow()>=0:t.removeRow(t.currentRow());self.editar()

    def importar_metas(self):
        existentes={fila[0].casefold() for fila in self.datos(self.tareas)}
        for m in self.metas_pendientes:
            if m.casefold() not in existentes:self.fila(self.tareas,[m,"","AM","1","1","2","No"],True)

    def editar(self,*_):
        self.dirty=True;self.estado.setText("Cambios sin guardar. Guarda para recalcular.")
        self.guardar.setEnabled(self.version is not None and not self.pendiente)
    
    def dia(self):return self.fecha.date().toString("yyyy-MM-dd")
    def leer(self,*_):
        self.version=None;self.dirty=False;self.pendiente=True;self.clave=None;self.ultima=None
        self.guardar.setEnabled(False);self.plan.clear();self.recomendaciones.clear()
        self.estado.setText("Consultando jornada…")
        self.solicitar.emit(dict(tipo="JORNADA",accion="leer",fecha=self.dia()))

    def datos(self,t):
        return [[t.item(i,j).text().strip() if t.item(i,j) else "" for j in range(t.columnCount())] for i in range(t.rowCount())]

    def enviar(self):
        if self.version is None or self.pendiente:return
        try:
            p=[dict(id=i,oficio=o,estado=e) for i,o,e in self.datos(self.personal)]
            t=[]
            for n,o,b,m,r,pr,l in self.datos(self.tareas):
                if l.casefold() not in ("sí","si","no"):raise ValueError("Liberada debe ser Sí o No.")
                t.append(dict(nombre=n,oficio=o,bloque=b.upper(),minimo=int(m),requerida=int(r),prioridad=int(pr),lista=l.casefold()!="no"))
            p,t=plan_diario.validar(p,t)
        except (ValueError,KeyError) as e:self.estado.setText(str(e));return
        self.pendiente=True;self.guardar.setEnabled(False)
        self.solicitar.emit(dict(tipo="JORNADA",accion="guardar",fecha=self.dia(),version=self.version,personal=p,tareas=t))

    def recibir(self,d):
        if "error" in d:
            if d.get("fecha") not in (None,self.dia()):return
            self.pendiente=False;self.guardar.setEnabled(self.version is not None);self.estado.setText(d["error"]);return
        if d.get("fecha")!=self.dia() or "plan" not in d:return
        if self.version is not None and d["version"]<self.version:return
        if self.dirty and (not self.pendiente or d.get("evento")):
            self.estado.setText("Asistencia actualizada en servidor. Hay una edición local: carga la jornada antes de guardar para evitar sobrescribir cambios.")
            self.guardar.setEnabled(False)
        else:
            self.version=d["version"];self.dirty=False
            for t in (self.personal,self.tareas):
                with QSignalBlocker(t):t.setRowCount(0)
            for x in d["personal"]:self.fila(self.personal,[x["id"],x["oficio"],x["estado"]])
            for x in d["tareas"]:self.fila(self.tareas,[x["nombre"],x["oficio"],x["bloque"],x["minimo"],x["requerida"],x["prioridad"],"Sí" if x["lista"] else "No"])
            self.estado.setText(f"{d['nombre']} · revisión {self.version} · datos del servidor")
            self.guardar.setEnabled(True)
        if not d.get("evento"):self.pendiente=False
        self.metas_pendientes=d["metas"]
        self.metas.setText("Metas pendientes de Gantt: "+(", ".join(d["metas"]) or "Sin metas pendientes"))
        self.plan.setPlainText(plan_diario.texto(d["plan"]))
        self.ultima=d["plan"];clave=(d["fecha"],d["version"])
        if self.clave!=clave:
            self.clave=clave
            self.recomendaciones.clear()
            self.configurar_ia()

    def configurar_ia(self,*_):
        if not self.ia.isChecked():
            self.recomendaciones.setPlainText("IA desactivada; el plan local sigue actualizado.");return
        if not self.ultima or not self.ultima["tareas"]:return
        if self.clave in self.trabajos:return
        self.recomendaciones.setPlainText("Consultando IA…")
        job=TrabajoIA(self.clave,self.ultima);self.trabajos[self.clave]=job
        job.senal.resultado.connect(self.fin_ia);QThreadPool.globalInstance().start(job)

    def fin_ia(self,clave,salida):
        self.trabajos.pop(clave,None)
        if clave==self.clave and self.ia.isChecked():self.recomendaciones.setPlainText(salida)
