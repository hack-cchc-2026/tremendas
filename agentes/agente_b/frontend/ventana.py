from PyQt6.QtCore import QTimer, pyqtSignal
from PyQt6.QtWidgets import (QSizePolicy, QFrame, QHBoxLayout, QLabel, QScrollArea, QStackedWidget,
                             QVBoxLayout, QWidget)
from .estilo import ESTILO, boton, texto
from comun.tema_nexoobra import cargar_fuentes
from comun.menu_lateral import MenuLateral
from comun.perfil_usuario import PerfilUsuario
from .ventanas.resumen import Resumen
from .ventanas.etapa import Etapa
from .ventanas.planificacion import MetasActividad
from .ventanas.trabajadores import Trabajadores
from .ventanas.asistencia import Asistencia
from .ventanas.reportes import Reportes
from .ventanas.informes import InformesActividad
from .ventanas.jornada import Jornada
from .ventanas.riesgos import RiesgosDotacion
from .ventanas.mensajes import Mensajes


class VentanaB(QWidget):
    abrir_informes = pyqtSignal(str, str)

    def __init__(self, ident):
        super().__init__()
        self.id = ident
        cargar_fuentes()
        self.setObjectName("base")
        self.setWindowTitle(f"NexoObra | {ident} · Control de etapa")
        self.setStyleSheet(ESTILO)
        pantalla = self.screen().availableGeometry()
        self.resize(min(1240,pantalla.width()-36), min(840,pantalla.height()-64))
        raiz = QHBoxLayout(self)
        raiz.setContentsMargins(0,0,0,0)
        raiz.setSpacing(0)
        self.menu = MenuLateral("Control de etapa")
        raiz.addWidget(self.menu)
        contenido = QVBoxLayout()
        contenido.setContentsMargins(22,16,22,14)
        raiz.addLayout(contenido,1)
        cabecera = QFrame()
        cabecera.setObjectName("header")
        h = QHBoxLayout(cabecera)
        h.setContentsMargins(12,10,12,10)
        titulo = texto("Planificación", "titulo")
        h.addWidget(titulo)
        h.addStretch()
        self.obra = texto("Planificación", "suave")
        h.addWidget(self.obra)
        h.addSpacing(20)
        self.perfil_usuario = PerfilUsuario("Encargado de proceso", ident)
        h.addWidget(self.perfil_usuario)
        contenido.addWidget(cabecera)
        self.botones = {}
        for clave, nombre, tipo in (("panel","Resumen","inicio"),("etapa","Mi etapa","gantt"),
                ("planificacion","Metas","plan"),("trabajadores","Trabajadores","personas"),
                ("asistencia","Asistencia","plan"),("riesgos","Riesgos de dotación","prevencion"),
                ("reportes","Reportes","enviar"),("informes","Informes","avance"),
                ("ia","Plan diario IA","plan"),("mensajes","Mensajes","enviar")):
            self.botones[clave] = self.menu.agregar(clave,nombre,tipo)
        salir = self.menu.agregar("salir","Cerrar sesión","enviar")
        salir.clicked.connect(self.close)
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
                          informes=self.informes, ia=Jornada(), mensajes=self.mensajes,riesgos=RiesgosDotacion())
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
        self.menu.activar("panel")

    def mostrar_perfil(self, nombre):
        self.perfil_usuario.mostrar(nombre)

    def habilitar(self, listo):
        for b in (self.b_plan, self.panel.ver, self.etapa.metas, self.panel.actualizar):
            b.setEnabled(listo)

    def mostrar_vista(self, clave):
        vista = self.vistas[clave]
        for pagina in self.vistas.values():
            pagina.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Ignored)
        vista.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        self.pila.setCurrentWidget(vista)
        self.menu.activar(clave)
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
