from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
                             QPlainTextEdit, QPushButton, QListWidget, QTabWidget, QWidget)


class Informes(QDialog):
    solicitar = pyqtSignal(dict)

    def __init__(self, ventana):
        super().__init__(ventana)
        self.ventana = ventana
        self.setWindowTitle("Informes · " + ventana.id)
        self.resize(560, 510)
        self.setModal(True)
        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)
        nuevo, historial = QWidget(), QWidget()
        self.tabs.addTab(nuevo, "Crear informe")
        self.tabs.addTab(historial, "Mis informes")
        form = QVBoxLayout(nuevo)
        self.titulo = QLineEdit()
        self.titulo.setMaxLength(100)
        self.texto = QPlainTextEdit()
        actualizar = QPushButton('Usar datos actuales del panel')
        actualizar.clicked.connect(self.actualizar)
        form.addWidget(actualizar)
        self.guardar = QPushButton("Guardar informe")
        for campo in (QLabel("Título"), self.titulo, QLabel("Revisa los datos y añade observaciones"),
                      self.texto, self.guardar):
            form.addWidget(campo)
        columna = QVBoxLayout(historial)
        self.lista = QListWidget()
        self.detalle = QPlainTextEdit()
        self.detalle.setReadOnly(True)
        columna.addWidget(self.lista)
        columna.addWidget(self.detalle)
        fila = QHBoxLayout()
        columna.addLayout(fila)
        self.anterior = QPushButton("Más recientes")
        self.siguiente = QPushButton("Más antiguos")
        fila.addWidget(self.anterior)
        fila.addWidget(self.siguiente)
        self.estado = QLabel()
        self.estado.setWordWrap(True)
        layout.addWidget(self.estado)
        self.pagina = 0
        self.filas = []
        self.guardar.clicked.connect(self.crear)
        self.lista.currentRowChanged.connect(self.ver)
        self.anterior.clicked.connect(lambda: self.consultar(self.pagina - 1))
        self.siguiente.clicked.connect(lambda: self.consultar(self.pagina + 1))
        self.tabs.currentChanged.connect(self.cambiar)

    def actualizar(self):
        self.texto.clear()
        self.cargar()

    def abrir(self):
        self.cargar()
        self.tabs.setCurrentIndex(0)
        self.estado.setText('El historial se guarda por identificador de agente.')
        self.open()

    def cargar(self):
        if not self.texto.toPlainText():
            self.titulo.setText(self.ventana.titulo + " · " + self.ventana.id)
            partes = [self.ventana.resumen(), self.ventana.entrada.text().strip()]
            if self.ventana.id == "D":
                partes.insert(1, self.ventana.reportes.currentData())
            self.texto.setPlainText("\n\n".join(filter(None, partes)))


    def cambiar(self, indice):
        if indice == 1:
            self.consultar(0)
        else:
            self.estado.clear()
            if not self.texto.toPlainText():
                self.cargar()

    def crear(self):
        titulo = self.titulo.text().strip()
        contenido = self.texto.toPlainText().strip()
        if not titulo or not contenido or len(contenido) > 4000:
            self.estado.setText("Completa el título y el contenido (máximo 4000 caracteres).")
            return
        self.guardar.setEnabled(False)
        self.estado.setText("Guardando…")
        self.solicitar.emit({"tipo": "GUARDAR_INFORME", "titulo": titulo, "contenido": contenido})

    def consultar(self, pagina):
        self.solicitar.emit({"tipo": "LISTAR_INFORMES", "pagina": pagina})

    def recibir(self, msg):
        self.guardar.setEnabled(True)
        if "error" in msg:
            self.estado.setText(msg["error"])
            return
        self.lista.clear()
        self.detalle.clear()
        self.pagina = msg["pagina"]
        self.filas = msg["lista"]
        for fila in self.filas:
            self.lista.addItem(f'{fila["fecha"]}   ·   {fila["titulo"]}')
        self.lista.setCurrentRow(0)
        self.anterior.setEnabled(self.pagina > 0)
        self.siguiente.setEnabled(msg["mas"])
        self.estado.setText(f"Página {self.pagina + 1}" if self.filas else "Aún no hay informes.")
        if msg["guardado"]:
            self.texto.clear()
            self.tabs.blockSignals(True)
            self.tabs.setCurrentIndex(1)
            self.tabs.blockSignals(False)
            self.estado.setText("Informe guardado en el servidor.")

    def ver(self, indice):
        if indice >= 0:
            fila = self.filas[indice]
            self.detalle.setPlainText(f'{fila["titulo"]}\n{fila["autor"]} · {fila["fecha"]}\n\n'
                                      + fila["contenido"])
