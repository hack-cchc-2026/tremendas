from pathlib import Path
from PyQt6.QtWidgets import QComboBox, QInputDialog

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (QFrame, QHBoxLayout, QLabel, QPushButton, QScrollArea,
                             QStackedWidget, QVBoxLayout, QWidget)

from comun.parametros import SEGUNDOS_ALERTA
from .estilo import ESTILO, etiqueta
from .ventanas.resumen import ResumenObra
from .ventanas.planificacion import CartaGanttObra
from .ventanas.area import VistaArea, VistaPendiente, VistaPlanificacion
from .ventanas.directiva import VistaDirectiva


class VentanaA(QWidget):
    """Contenedor de ventanas; muestra datos y emite intenciones de navegación."""
    seleccion = pyqtSignal(int)
    nueva = pyqtSignal(str)
    solicitar_vista = pyqtSignal(str)

    def __init__(self, ident):
        super().__init__()
        self.id = ident
        self.setWindowTitle("NexoObra | Dirección de obra")
        self.setStyleSheet(ESTILO)
        pantalla = self.screen().availableGeometry()
        self.resize(min(1350,pantalla.width()-32),min(850,pantalla.height()-64))
        self.setMinimumSize(800,530)

        raiz = QVBoxLayout(self)
        raiz.setContentsMargins(0,0,0,0)
        raiz.setSpacing(0)
        cabecera = QFrame()
        cabecera.setObjectName("cabecera")
        cabecera.setFixedHeight(72)
        header = QHBoxLayout(cabecera)
        header.setContentsMargins(24,10,24,10)
        logo = QLabel()
        pix = QPixmap(str(Path(__file__).with_name("nexoobra-horizontal.png")))
        if pix.isNull():
            logo.setText("NexoObra")
        else:
            logo.setPixmap(pix.scaledToWidth(232,Qt.TransformationMode.SmoothTransformation))
            logo.setAccessibleName("NexoObra")
        header.addWidget(logo)
        header.addStretch()
        self.obras = QComboBox()
        self.obras.setMinimumWidth(205)
        self.obras.setAccessibleName("Obra actual")
        self.obras.activated.connect(lambda _: self.seleccion.emit(self.obras.currentData()))
        header.addWidget(self.obras)
        self.crear_obra = QPushButton("+ Nueva obra")
        self.crear_obra.clicked.connect(self.pedir_nombre)
        header.addWidget(self.crear_obra)
        header.addSpacing(18)
        avatar = etiqueta(ident,"avatar",Qt.AlignmentFlag.AlignCenter)
        avatar.setFixedSize(40,40)
        header.addWidget(avatar)
        perfil = QVBoxLayout()
        perfil.setSpacing(2)
        perfil.addWidget(etiqueta("Administrador general","perfil"))
        perfil.addWidget(etiqueta(f"Agente {ident}","subperfil"))
        header.addLayout(perfil)
        raiz.addWidget(cabecera)

        cuerpo = QHBoxLayout()
        cuerpo.setSpacing(0)
        raiz.addLayout(cuerpo,1)
        menu = QFrame()
        menu.setObjectName("menu")
        menu.setFixedWidth(265)
        ml = QVBoxLayout(menu)
        ml.setContentsMargins(16,22,16,22)
        ml.setSpacing(10)
        ml.addWidget(etiqueta("Dirección de obra","tituloMenu"))
        ml.addSpacing(10)
        cuerpo.addWidget(menu)
        self.botones = {}
        opciones = (("panel","⌂   Resumen"),("planificacion","▤   Carta Gantt y etapas"),
                    ("ambiental","♧   Gestión ambiental · RCD"),("area_plan","▦   Planificación"),
                    ("costos","◉   Costos"),("prevencion","◇   Prevención"),
                    ("trabajadores","♙   Trabajadores"),("directiva","➤   Enviar directiva"))
        for nombre,texto in opciones:
            boton = QPushButton(texto)
            boton.setObjectName("menuBoton")
            boton.setMinimumHeight(42)
            boton.clicked.connect(lambda _, n=nombre: self.solicitar_vista.emit(n))
            ml.addWidget(boton)
            self.botones[nombre] = boton
        ml.addStretch()

        contenido = QWidget()
        cl = QVBoxLayout(contenido)
        cl.setContentsMargins(24,22,24,18)
        cl.setSpacing(10)
        cuerpo.addWidget(contenido,1)
        self.pila = QStackedWidget()
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        scroll.setWidget(self.pila)
        cl.addWidget(scroll,1)
        self.texto_alerta = etiqueta("","aviso")
        self.texto_alerta.hide()
        cl.addWidget(self.texto_alerta)
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.texto_alerta.hide)

        self.panel = ResumenObra()
        self.planificacion = CartaGanttObra(self)
        self.vistas = {
            "panel": self.panel,
            "planificacion": self.planificacion,
            "ambiental": VistaPendiente("Gestión ambiental · RCD","Integración ambiental pendiente en esta versión."),
            "area_plan": VistaPlanificacion(),
            "costos": VistaArea("Costos"),
            "prevencion": VistaArea("Prevención"),
            "trabajadores": VistaPendiente("Trabajadores","Sin datos de trabajadores disponibles para Dirección."),
            "directiva": VistaDirectiva()
        }
        for vista in self.vistas.values():
            self.pila.addWidget(vista)
        # Aliases used by the existing launcher and integration tests.
        self.b_plan = self.botones["planificacion"]
        self.b_plan.setEnabled(False)
        self.informes = self.panel.informes
        self.combo = self.vistas["directiva"].combo
        self.entrada = self.vistas["directiva"].entrada
        self.b_enviar = self.vistas["directiva"].boton
        self.mostrar_vista("panel")

    def mostrar_vista(self,nombre):
        self.pila.setCurrentWidget(self.vistas[nombre])
        self.texto_alerta.hide()
        for pagina, boton in self.botones.items():
            boton.setProperty("activo",pagina==nombre)
            boton.style().unpolish(boton)
            boton.style().polish(boton)

    def mostrar_conexion(self,destinos,texto,conectado):
        self.vistas["directiva"].mostrar_destinos(destinos)
        if not conectado:
            self.b_plan.setEnabled(False)
            self.avisar(texto)

    def avisar(self,texto):
        self.texto_alerta.setText(texto)
        self.texto_alerta.show()
        self.timer.start(SEGUNDOS_ALERTA*1000)

    def mostrar_informe(self,rol,texto):
        self.panel.mostrar_informe(rol,texto)

    def mostrar_detalle(self,rol,texto):
        vista = {"B":"area_plan","C":"costos","D":"prevencion"}.get(rol)
        if vista:
            self.vistas[vista].mostrar(texto)

    def pedir_nombre(self):
        nombre, ok = QInputDialog.getText(self, "Nueva obra", "Nombre de la obra")
        if ok:
            self.nueva.emit(nombre)

    def mostrar_obras(self, obras, actual):
        self.obras.clear()
        for obra in obras:
            self.obras.addItem(obra["nombre"], obra["id"])
        self.obras.setCurrentIndex(self.obras.findData(actual))

    def reiniciar_obra(self):
        self.planificacion.nombre.clear()
        for rol in "BCD":
            self.mostrar_informe(rol, "Sin informes")
            self.mostrar_detalle(rol, "Sin informes")
