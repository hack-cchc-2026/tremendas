from PyQt6.QtWidgets import QComboBox, QInputDialog

from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QSize
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (QFrame, QHBoxLayout, QLabel, QPushButton, QScrollArea,
                             QStackedWidget, QVBoxLayout, QWidget)

from comun.parametros import SEGUNDOS_ALERTA
from .estilo import ESTILO, etiqueta
from comun.tema_nexoobra import cargar_fuentes, marca, icono, AZUL, TURQUESA
from .ventanas.resumen import ResumenObra
from .ventanas.planificacion import CartaGanttObra
from .ventanas.area import VistaArea, VistaPendiente, VistaPlanificacion
from .ventanas.directiva import VistaDirectiva
from .ventanas.riesgos import VistaRiesgos
from .ventanas.prevencion import VistaPrevencion
from .ventanas.reprogramacion import VistaReprogramacion


class VentanaA(QWidget):
    """Contenedor de ventanas; muestra datos y emite intenciones de navegación."""
    seleccion = pyqtSignal(int)
    nueva = pyqtSignal(str)
    solicitar_vista = pyqtSignal(str)

    def __init__(self, ident):
        super().__init__()
        self.id = ident
        self.setWindowTitle("NexoObra | Dirección de obra")
        cargar_fuentes()
        self.setStyleSheet(ESTILO)
        pantalla = self.screen().availableGeometry()
        self.resize(min(1350,pantalla.width()-32),min(850,pantalla.height()-64))
        self.setMinimumSize(800,530)

        raiz = QVBoxLayout(self)
        raiz.setContentsMargins(0,0,0,0)
        raiz.setSpacing(0)
        cuerpo = QHBoxLayout()
        cuerpo.setSpacing(0)
        raiz.addLayout(cuerpo,1)
        menu = QFrame()
        menu.setObjectName("menu")
        menu.setFixedWidth(272)
        ml = QVBoxLayout(menu)
        ml.setContentsMargins(16,22,16,22)
        ml.setSpacing(10)
        ml.addWidget(marca())
        ml.addSpacing(20)
        ml.addWidget(etiqueta("Dirección de obra","tituloMenu"))
        ml.addSpacing(10)
        cuerpo.addWidget(menu)
        self.botones = {}
        opciones = (("panel","Resumen","inicio"),("planificacion","Carta Gantt y etapas","gantt"),
                    ("ambiental","Gestión ambiental · RCD","ambiental"),("area_plan","Planificación","plan"),
                    ("costos","Costos","costos"),("prevencion","Prevención","prevencion"),("riesgos","Riesgos operacionales","prevencion"),
                    ("trabajadores","Trabajadores","personas"),("directiva","Enviar directiva","enviar"))
        self.iconos = {}
        for indice,(nombre,texto,tipo) in enumerate(opciones):
            boton = QPushButton(texto)
            boton.setObjectName("menuBoton")
            boton.setMinimumHeight(44)
            color = TURQUESA if indice % 2 == 0 else AZUL
            self.iconos[nombre] = (tipo,color)
            boton.setIcon(icono(tipo,color))
            boton.setIconSize(QSize(23,23))
            boton.clicked.connect(lambda _, n=nombre: self.solicitar_vista.emit(n))
            ml.addWidget(boton)
            self.botones[nombre] = boton
        ml.addStretch()

        contenido = QWidget()
        cl = QVBoxLayout(contenido)
        cl.setContentsMargins(24,22,24,18)
        cl.setSpacing(10)
        cuerpo.addWidget(contenido,1)
        cabecera = QFrame()
        cabecera.setObjectName("cabecera")
        header = QHBoxLayout(cabecera)
        header.setContentsMargins(12,10,12,10)
        self.titulo_pagina = etiqueta("Dirección de obra","titulo")
        header.addWidget(self.titulo_pagina)
        header.addStretch()
        self.avatar = etiqueta("—","avatar",Qt.AlignmentFlag.AlignCenter)
        self.avatar.setFixedSize(40,40)
        header.addWidget(self.avatar)
        perfil = QVBoxLayout()
        perfil.setSpacing(2)
        perfil.addWidget(etiqueta("Administrador general","perfil"))
        self.nombre_usuario = etiqueta("Nombre no disponible","subperfil")
        perfil.addWidget(self.nombre_usuario)
        header.addLayout(perfil)
        cl.addWidget(cabecera)
        fila_obra = QHBoxLayout()
        fila_obra.addWidget(etiqueta("Obra actual","campo"))
        self.obras = QComboBox()
        self.obras.setMinimumWidth(180)
        self.obras.setAccessibleName("Obra actual")
        self.obras.activated.connect(lambda _: self.seleccion.emit(self.obras.currentData()))
        fila_obra.addWidget(self.obras,1)
        self.crear_obra = QPushButton("+ Nueva obra")
        self.crear_obra.clicked.connect(self.pedir_nombre)
        fila_obra.addWidget(self.crear_obra)
        cl.addLayout(fila_obra)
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
            "prevencion": VistaPrevencion(),
            "trabajadores": VistaPendiente("Trabajadores","Sin datos de trabajadores disponibles para Dirección."),
            "riesgos": VistaRiesgos(),
            "reprogramacion": VistaReprogramacion(),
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

    def mostrar_perfil(self,nombre):
        self.nombre_usuario.setText(nombre or "Nombre no disponible")
        self.avatar.setText(nombre[0].upper() if nombre else "—")

    def mostrar_vista(self,nombre):
        self.pila.setCurrentWidget(self.vistas[nombre])
        self.texto_alerta.hide()
        for pagina, boton in self.botones.items():
            boton.setProperty("activo",pagina==nombre or (nombre=="reprogramacion" and pagina=="planificacion"))
            tipo,color=self.iconos[pagina]
            boton.setIcon(icono(tipo,"#071B29" if pagina==nombre else color))
            boton.style().unpolish(boton)
            boton.style().polish(boton)

    def mostrar_conexion(self,destinos,texto,conectado):
        self.vistas["directiva"].mostrar_destinos(destinos)
        self.vistas["prevencion"].habilitar("D" in destinos and conectado)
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
        self.vistas["prevencion"].reiniciar()
        for rol in "BCD":
            self.mostrar_informe(rol, "Sin informes")
            self.mostrar_detalle(rol, "Sin informes")
