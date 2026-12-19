from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPainter, QColor
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget,
                             QTableWidgetItem, QLabel, QSpinBox, QLineEdit, QHeaderView,
                             QWidget, QMessageBox)
from comun.modelos import CartaGantt, Meta


class Barra(QWidget):
    def __init__(self, inicio, dias, actividad, total):
        super().__init__()
        self.inicio, self.dias, self.actividad, self.total = inicio, dias, actividad, total

    def paintEvent(self, evento):
        p = QPainter(self)
        escala = self.width() / self.total
        x = round((self.inicio - 1) * escala)
        ancho = max(1, round(self.dias * escala))
        p.fillRect(x, 7, ancho, 16, QColor("#b9dcd9"))
        p.fillRect(x, 7, round(ancho * self.actividad.avance / 100), 16, QColor("#08776f"))
        p.fillRect(x + ancho, 7, round(escala * self.actividad.atraso_dias), 16, QColor("#dc823a"))
        p.end()


class Planificacion(QDialog):
    def __init__(self, ventana):
        super().__init__(ventana)
        self.v = ventana
        self.direccion = ventana.id == "A"
        self.pendientes = 0
        if not self.direccion:
            self.campos = (ventana.duracion, ventana.atraso, ventana.avance)
            for campo in self.campos:
                campo.setEnabled(False)
                campo.setKeyboardTracking(False)
                campo.valueChanged.connect(self.guardar_panel)
        self.setWindowTitle("Carta Gantt" if self.direccion else "Metas · " + ventana.id)
        self.resize(960 if self.direccion else 590, 480)
        layout = QVBoxLayout(self)
        self.titulo = QLabel()
        self.titulo.setTextFormat(Qt.TextFormat.PlainText)
        layout.addWidget(self.titulo)
        self.tabla = QTableWidget()
        self.tabla.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabla.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        columnas = (["Etapa", "Actividad", "Días", "Avance", "Cronograma"] if self.direccion
                    else ["Meta", "Avance", "Estado"])
        self.tabla.setColumnCount(len(columnas))
        self.tabla.setHorizontalHeaderLabels(columnas)
        self.tabla.verticalHeader().hide()
        cabecera = self.tabla.horizontalHeader()
        cabecera.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        cabecera.setSectionResizeMode(4 if self.direccion else 0, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.tabla)
        botones = QHBoxLayout()
        layout.addLayout(botones)
        if self.direccion:
            self.tabla.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
            self.nombre = QLineEdit()
            self.nombre.setPlaceholderText("Nombre de actividad")
            self.nombre.setMaxLength(80)
            botones.addWidget(self.nombre)
            self.boton(botones, "Añadir / reactivar B", lambda: self.cambiar("agregar"))
            self.boton(botones, "Renombrar", lambda: self.cambiar("renombrar"))
            self.boton(botones, "Archivar última", lambda: self.cambiar("archivar"))
            layout.addWidget(QLabel("Verde oscuro · completado     Verde claro · pendiente     Naranja · atraso"
                                    "     * Sin estimar, se representa con un día"))
        else:
            self.boton(botones, "Añadir meta", lambda: self.fila("", 0))
            self.boton(botones, "Quitar seleccionada", self.quitar)
            self.boton(botones, "Guardar actividad", self.guardar)
            layout.addWidget(QLabel("Se guardan también la duración, el atraso y el avance del panel."))
        self.estado = QLabel()
        layout.addWidget(self.estado)

    def boton(self, layout, nombre, funcion):
        boton = QPushButton(nombre)
        boton.clicked.connect(funcion)
        layout.addWidget(boton)

    def abrir(self):
        self.estado.clear()
        if not self.direccion:
            self.tabla.setRowCount(0)
            for meta in self.v.actividad.metas:
                self.fila(meta.nombre, meta.avance)
        else:
            self.v.plan.emit({"tipo": "PLAN"})
        self.exec()

    def cambiar(self, accion):
        fila = self.tabla.currentRow()
        if accion == "renombrar" and fila < 0:
            self.estado.setText("Selecciona una actividad.")
            return
        if accion == "archivar":
            if QMessageBox.question(self, "Archivar", "¿Archivar la última etapa conservando sus datos?") != QMessageBox.StandardButton.Yes:
                return
        self.v.plan.emit(dict(tipo="PLAN", accion=accion, nombre=self.nombre.text(),
                              id=self.tabla.item(fila, 0).text() if fila >= 0 else ""))

    def fila(self, nombre, avance):
        i = self.tabla.rowCount()
        self.tabla.insertRow(i)
        self.tabla.setRowHeight(i, 44)
        self.tabla.setItem(i, 0, QTableWidgetItem(nombre))
        campo = QSpinBox()
        campo.setRange(0, 100)
        campo.setSuffix(" %")
        campo.setValue(avance)
        estado = QLabel(Meta(nombre, avance).estado)
        campo.valueChanged.connect(lambda valor: estado.setText(Meta("", valor).estado))
        self.tabla.setCellWidget(i, 1, campo)
        self.tabla.setCellWidget(i, 2, estado)
        self.tabla.setCurrentCell(i, 0)
        if not nombre:
            self.tabla.editItem(self.tabla.item(i, 0))

    def quitar(self):
        if self.tabla.currentRow() >= 0:
            self.tabla.removeRow(self.tabla.currentRow())

    def guardar_panel(self):
        if not self.v.b_plan.isEnabled():
            return
        metas = [dict(nombre=m.nombre, avance=m.avance) for m in self.v.actividad.metas]
        self.pendientes += 1
        self.v.b_plan.setText("Guardando avance…")
        self.enviar_actividad(metas)

    def guardar(self):
        metas = [dict(nombre=self.tabla.item(i, 0).text().strip(),
                      avance=self.tabla.cellWidget(i, 1).value()) for i in range(self.tabla.rowCount())]
        self.enviar_actividad(metas)

    def enviar_actividad(self, metas):
        self.v.plan.emit(dict(tipo="PLAN", accion="guardar", metas=metas,
                              duracion=self.v.duracion.value(), atraso=self.v.atraso.value(),
                              avance=self.v.avance.value()))

    def recibir(self, msg):
        automatico = self.pendientes > 0 and (msg.get("accion") == "guardar" or "error" in msg)
        if automatico:
            self.pendientes -= 1
            if self.pendientes:
                return
        if "error" in msg:
            if automatico:
                self.v.b_plan.setText("Metas y plazos · Error al guardar")
                self.v.avisar(msg["error"])
            self.estado.setText(msg["error"])
            return
        self.v.b_plan.setEnabled(True)
        self.carta = CartaGantt.desde_datos(msg["actividades"])
        if not self.direccion:
            a = self.carta.actividades[0]
            a.reportes = self.v.actividad.reportes
            self.v.actividad = a
            for campo in self.campos:
                campo.blockSignals(True)
                campo.setEnabled(True)
            self.v.duracion.setValue(a.duracion_estimada_dias or 0)
            self.v.atraso.setValue(a.atraso_dias)
            self.v.avance.setValue(round(a.avance))
            for campo in self.campos:
                campo.blockSignals(False)
            self.v.avance.setEnabled(not a.metas)
            self.v.avance.setToolTip("El avance se calcula desde las metas" if a.metas else "")
            self.titulo.setText(f"{a.responsable} · {a.nombre}")
            self.v.b_plan.setText(f"Metas y plazos · {len(a.metas)} metas · {a.avance:.1f} %")
            if msg["accion"] == "guardar":
                if not automatico:
                    self.accept()
                self.v.avisar("Actividad guardada")
            return
        tramos = list(self.carta.tramos())
        total = sum(d + a.atraso_dias for a, _, d in tramos)
        self.titulo.setText(f"Carta Gantt    /    {len(tramos)} etapas    /    Día 1 a {total}" if total else "Sin etapas activas")
        self.tabla.setRowCount(0)
        for i, (a, inicio, dias) in enumerate(tramos):
            self.tabla.insertRow(i)
            rango = f"{inicio}–{inicio + dias - 1}" + ("" if a.duracion_estimada_dias else "*")
            for j, valor in enumerate([a.responsable, a.nombre, rango, f"{a.avance:.1f} %"]):
                item = QTableWidgetItem(valor)
                item.setToolTip(f"{a.estado} · {a.atraso_dias} días de atraso")
                self.tabla.setItem(i, j, item)
            self.tabla.setCellWidget(i, 4, Barra(inicio, dias, a, total))
        if msg["accion"] != "leer":
            self.estado.setText("Plan actualizado. Al reactivar se conserva la actividad original.")
