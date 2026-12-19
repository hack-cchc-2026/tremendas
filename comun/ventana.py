from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtWidgets import (QWidget, QLabel, QComboBox, QLineEdit, QPushButton,
                             QPlainTextEdit, QVBoxLayout, QFormLayout, QGroupBox,
                             QSpinBox, QStackedWidget, QScrollArea, QHBoxLayout, QFrame, QSizePolicy)

from comun.parametros import SEGUNDOS_ALERTA
from comun.tema_nexoobra import cargar_fuentes, ESTILO_BASE
from comun.menu_lateral import MenuLateral
from comun.perfil_usuario import PerfilUsuario


class Ventana(QWidget):
    enviar = pyqtSignal(str, str)
    accion = "Enviar informe"
    detalle = "Observaciones opcionales"

    def __init__(self, ident):
        super().__init__()
        cargar_fuentes()
        self.id = ident
        self.setWindowTitle(f"NexoObra  |  {ident} · {self.titulo}")
        self.setStyleSheet(ESTILO_BASE)
        raiz = QHBoxLayout(self)
        raiz.setContentsMargins(0, 0, 0, 0)
        raiz.setSpacing(0)
        self.menu = MenuLateral(self.titulo)
        raiz.addWidget(self.menu)
        contenedor = QVBoxLayout()
        contenedor.setContentsMargins(0, 0, 0, 0)
        contenedor.setSpacing(0)
        raiz.addLayout(contenedor, 1)
        cabecera = QFrame()
        cabecera.setObjectName("header")
        encabezado = QHBoxLayout(cabecera)
        encabezado.setContentsMargins(24,12,24,12)
        titulo = QLabel(self.titulo)
        titulo.setObjectName("titulo")
        encabezado.addWidget(titulo)
        encabezado.addStretch()
        cargo = {"C":"Jefe de costos", "D":"Jefe de prevención"}.get(ident[0], self.titulo)
        self.perfil_usuario = PerfilUsuario(cargo, ident)
        encabezado.addWidget(self.perfil_usuario)
        self.volver = self.menu.agregar("panel", "Resumen", "inicio")
        contenedor.addWidget(cabecera)
        self.pila = QStackedWidget()
        self.desplazamiento = QScrollArea()
        self.desplazamiento.setWidgetResizable(True)
        self.desplazamiento.setFrameShape(QScrollArea.Shape.NoFrame)
        self.desplazamiento.setWidget(self.pila)
        contenedor.addWidget(self.desplazamiento, 1)
        disponible = self.screen().availableGeometry()
        self.resize(min(1400, disponible.width()-36), min(900, disponible.height()-64))
        self.panel = QWidget()
        self.pila.addWidget(self.panel)
        layout = QVBoxLayout(self.panel)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)
        self.texto_estado = self.etiqueta(layout, "Conectando…", "suave")
        if ident[0] in "AB":
            self.b_plan = self.menu.agregar("planificacion", "Carta Gantt y etapas" if ident == "A" else "Metas y plazos", "gantt")
            self.b_plan.setEnabled(False)
        if ident[0] in "BCD":
            self.b_informes = self.menu.agregar("informes", "Informes", "avance")
            self.b_informes.setEnabled(False)
        cuerpo = QHBoxLayout()
        cuerpo.setSpacing(20)
        layout.addLayout(cuerpo, 1)
        izquierda = QVBoxLayout()
        derecha = QVBoxLayout()
        cuerpo.addLayout(izquierda, 5)
        cuerpo.addLayout(derecha, 4)
        panel = QGroupBox(self.seccion)
        self.form = QFormLayout(panel)
        self.form.setSpacing(14)
        self.form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        self.crear_panel()
        izquierda.addWidget(panel)
        izquierda.addStretch()
        mensaje = QGroupBox("Comunicación")
        comunicacion = QVBoxLayout(mensaje)
        self.combo = QComboBox()
        self.entrada = QLineEdit()
        self.entrada.setPlaceholderText(self.detalle)
        self.b_enviar = QPushButton(self.accion)
        self.b_enviar.setEnabled(False)
        self.etiqueta(comunicacion, "Destinatario", "marca")
        for control in (self.combo, self.entrada, self.b_enviar):
            comunicacion.addWidget(control)
        derecha.addWidget(mensaje)
        self.texto_alerta = self.etiqueta(derecha, "", "alerta")
        self.texto_alerta.hide()
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.texto_alerta.hide)
        registro = QGroupBox("Actividad de la sesión")
        registro_layout = QVBoxLayout(registro)
        self.log = QPlainTextEdit()
        self.log.setReadOnly(True)
        self.log.setMinimumHeight(140)
        registro_layout.addWidget(self.log)
        derecha.addWidget(registro, 1)
        self.b_enviar.clicked.connect(self.emitir_mensaje)
        self.entrada.returnPressed.connect(self.b_enviar.click)
        self.menu.activar("panel")

    def mostrar_perfil(self, nombre):
        self.perfil_usuario.mostrar(nombre)

    def mostrar_vista(self, nombre):
        vista = getattr(self, nombre)
        for i in range(self.pila.count()):
            pagina = self.pila.widget(i)
            pagina.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred if pagina is vista else QSizePolicy.Policy.Ignored)
        self.pila.setCurrentWidget(vista)
        self.desplazamiento.verticalScrollBar().setValue(0)
        self.menu.activar(nombre)

    def emitir_mensaje(self):
        self.enviar.emit(self.combo.currentText(), self.entrada.text())

    def mostrar_conexion(self, destinos, texto, conectado):
        actual = self.combo.currentText()
        self.combo.clear()
        self.combo.addItems(destinos)
        self.combo.setCurrentText(actual)
        self.b_enviar.setEnabled(bool(destinos))
        self.texto_estado.setText(texto)
        if hasattr(self, "b_informes"):
            self.b_informes.setEnabled(conectado)
        if not conectado and hasattr(self, "b_plan"):
            self.b_plan.setEnabled(False)

    def etiqueta(self, layout, texto, nombre=""):
        label = QLabel()
        label.setTextFormat(Qt.TextFormat.PlainText)
        label.setText(texto)
        label.setWordWrap(True)
        label.setObjectName(nombre)
        layout.addWidget(label)
        return label

    def indicador(self, nombre, texto):
        campo = QLabel(texto)
        campo.setTextFormat(Qt.TextFormat.PlainText)
        campo.setWordWrap(True)
        self.form.addRow(nombre, campo)
        return campo

    def numero(self, nombre, maximo=2147483647, unidad=""):
        campo = QSpinBox()
        campo.setRange(0, maximo)
        campo.setGroupSeparatorShown(True)
        campo.setSuffix(unidad)
        self.form.addRow(nombre, campo)
        return campo

    def opciones(self, nombre, valores):
        campo = QComboBox()
        campo.addItems(valores)
        self.form.addRow(nombre, campo)
        return campo

    def etapa(self):
        campo = self.numero("Etapa", 9999)
        campo.setMinimum(1)
        campo.setPrefix("B")
        campo.setGroupSeparatorShown(False)
        return campo

    def avisar(self, texto):
        self.texto_alerta.setText(texto[:110])
        self.texto_alerta.show()
        self.timer.start(SEGUNDOS_ALERTA * 1000)
