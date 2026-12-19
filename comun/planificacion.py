from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPainter, QColor
from PyQt6.QtWidgets import (QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget,
                             QTableWidgetItem, QLabel, QSpinBox, QLineEdit, QHeaderView,
                             QWidget, QMessageBox)



class Barra(QWidget):
    def __init__(self, inicio, dias, avance, atraso, total):
        super().__init__()
        self.inicio, self.dias, self.avance, self.atraso, self.total = inicio, dias, avance, atraso, total

    def paintEvent(self, evento):
        p = QPainter(self)
        escala = self.width() / self.total
        x = round((self.inicio - 1) * escala)
        ancho = max(1, round(self.dias * escala))
        p.fillRect(x, 7, ancho, 16, QColor("#b9dcd9"))
        p.fillRect(x, 7, round(ancho * self.avance / 100), 16, QColor("#08776f"))
        p.fillRect(x + ancho, 7, round(escala * self.atraso), 16, QColor("#dc823a"))
        p.end()


class Planificacion(QWidget):
    cambio = pyqtSignal(str, str, str)
    confirmado = pyqtSignal(bool)
    editar = pyqtSignal(int, int)
    guardar_metas = pyqtSignal(list)

    def __init__(self, ventana):
        super().__init__(ventana)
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
