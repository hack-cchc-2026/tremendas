from pathlib import Path
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (QSizePolicy, QFrame, QHBoxLayout, QLabel, QScrollArea, QStackedWidget,
                             QVBoxLayout, QWidget)
from .estilo import ESTILO, boton, texto
from .ventanas.resumen import Resumen
from .ventanas.etapa import Etapa
from .ventanas.planificacion import MetasActividad
from .ventanas.trabajadores import Trabajadores
from .ventanas.asistencia import Asistencia
from .ventanas.reportes import Reportes
from .ventanas.informes import InformesActividad
from .ventanas.asistente import Asistente
from .ventanas.riesgos import RiesgosDotacion
from .ventanas.mensajes import Mensajes


class VentanaB(QWidget):
    abrir_informes = pyqtSignal(str, str)

    def __init__(self, ident):
        super().__init__()
        self.id = ident
        self.setObjectName("base")
        self.setWindowTitle(f"NexoObra | {ident} · Control de etapa")
        self.setStyleSheet(ESTILO)
        pantalla = self.screen().availableGeometry()
        self.resize(min(1240,pantalla.width()-36), min(840,pantalla.height()-64))
        raiz = QVBoxLayout(self)
        raiz.setContentsMargins(0,0,0,0)
        raiz.setSpacing(0)
        cabecera = QFrame()
        cabecera.setObjectName("header")
        h = QHBoxLayout(cabecera)
        h.setContentsMargins(22,10,22,10)
        logo = QLabel("NexoObra")
        pix = QPixmap(str(Path(__file__).parents[2] / "agente_a/frontend/nexoobra-horizontal.png"))
        if not pix.isNull():
            logo.setPixmap(pix.scaled(164,45,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation))
        h.addWidget(logo)
        h.addStretch()
        self.obra = texto("Planificación", "suave")
        h.addWidget(self.obra)
        h.addSpacing(20)
        perfil = texto(ident + "   ·   Encargado de proceso", "badge")
        perfil.setWordWrap(False)
        h.addWidget(perfil)
        raiz.addWidget(cabecera)
        cuerpo = QHBoxLayout()
        cuerpo.setSpacing(0)
        raiz.addLayout(cuerpo,1)
        menu = QFrame()
        menu.setObjectName("rail")
        menu.setFixedWidth(214)
        lateral = QVBoxLayout(menu)
        lateral.setContentsMargins(12,18,12,14)
        lateral.setSpacing(5)
        lateral.addWidget(texto("   CONTROL DE ETAPA", "marca"))
        lateral.addSpacing(8)
        self.botones = {}
        for clave, nombre in (("panel","Resumen"),("etapa","Mi etapa"),("planificacion","Metas"),
                              ("trabajadores","Trabajadores"),("asistencia","Asistencia"),("riesgos","Riesgos de dotación"),
                              ("reportes","Reportes"),("informes","Informes"),
                              ("ia","Asistente IA"),("mensajes","Mensajes")):
            b = boton(nombre, "nav")
            b.setCheckable(True)
            b.setAutoExclusive(True)
            lateral.addWidget(b)
            self.botones[clave] = b
        lateral.addStretch()
        salir = boton("Cerrar sesión", "nav")
        salir.clicked.connect(self.close)
        lateral.addWidget(salir)
        nav = QScrollArea()
        nav.setFixedWidth(236)
        nav.setStyleSheet("QScrollArea {background:#102e43}")
        nav.setWidgetResizable(True)
        nav.setWidget(menu)
        cuerpo.addWidget(nav)
        contenido = QVBoxLayout()
        contenido.setContentsMargins(22,16,22,14)
        cuerpo.addLayout(contenido, 1)
        self.aviso = texto("", "demo")
        self.aviso.hide()
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.aviso.hide)
        contenido.addWidget(self.aviso)
        self.pila = QStackedWidget()
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setWidget(self.pila)
        contenido.addWidget(self.scroll,1)
        self.conexion = texto("Conectando…", "suave")
        contenido.addWidget(self.conexion)
        self.panel = Resumen()
        self.etapa = Etapa()
        self.duracion, self.atraso, self.avance = self.etapa.campos
        self.planificacion = MetasActividad(self)
        self.reportes = Reportes()
        self.entrada = self.reportes.entrada
        self.informes = InformesActividad(self)
        self.mensajes = Mensajes()
        self.vistas = dict(panel=self.panel, etapa=self.etapa, planificacion=self.planificacion,
                          trabajadores=Trabajadores(), asistencia=Asistencia(), reportes=self.reportes,
                          informes=self.informes, ia=Asistente(), mensajes=self.mensajes,riesgos=RiesgosDotacion())
        for clave, vista in self.vistas.items():
            self.pila.addWidget(vista)
            if clave not in ("panel", "planificacion", "informes"):
                self.botones[clave].clicked.connect(lambda _, k=clave: self.mostrar_vista(k))
        self.b_informes = self.botones["informes"]
        self.volver = self.botones["panel"]
        self.b_plan = self.botones["planificacion"]
        self.b_plan.setEnabled(False)
        self.panel.ver.clicked.connect(self.b_plan.click)
        self.etapa.metas.clicked.connect(self.b_plan.click)
        self.panel.actualizar.clicked.connect(self.botones["etapa"].click)
        self.panel.reportar.clicked.connect(self.botones["reportes"].click)
        self.mensajes.responder.clicked.connect(self.botones["reportes"].click)
        self.botones["informes"].clicked.connect(self.pedir_informes)
        self.habilitar(False)

    def habilitar(self, listo):
        for b in (self.b_plan, self.panel.ver, self.etapa.metas, self.panel.actualizar):
            b.setEnabled(listo)

    def mostrar_vista(self, clave):
        vista = self.vistas[clave]
        for pagina in self.vistas.values():
            pagina.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Ignored)
        vista.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        self.pila.setCurrentWidget(vista)
        self.botones[clave].setChecked(True)
        self.scroll.verticalScrollBar().setValue(0)

    def pedir_informes(self):
        self.abrir_informes.emit(self.informes.texto.toPlainText(), self.entrada.text())

    def mostrar_conexion(self, destinos, estado, conectado):
        self.conexion.setText(estado)
        self.reportes.actualizar(destinos)
        if not conectado:
            self.habilitar(False)
            self.avisar(estado)

    def mostrar_actividad(self, actividad):
        self.panel.mostrar(actividad)
        self.etapa.nombre.setText(actividad.nombre)

    def mostrar_obra(self, mensaje):
        if "obra" in mensaje:
            self.obra.setText(f"Obra {mensaje['obra']}")

    def avisar(self, mensaje):
        self.aviso.setText(mensaje)
        self.aviso.show()
        self.timer.start(4500)
