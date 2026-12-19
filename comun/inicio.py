from pathlib import Path
from comun.tema_nexoobra import cargar_fuentes, ESTILO_BASE
from PyQt6.QtCore import Qt, QSize, pyqtSignal
from PyQt6.QtGui import QPixmap, QIcon
from PyQt6.QtWidgets import (QDialog, QLabel, QLineEdit, QPushButton, QVBoxLayout,
                             QStackedWidget, QWidget, QHBoxLayout, QToolButton, QSizePolicy)


def formato_celular(ventana):
    pantalla = ventana.screen().availableGeometry()
    alto = min(812, pantalla.height()-66)
    ancho = min(390, pantalla.width()-22, max(340, round(alto*0.49)))
    ventana.setFixedSize(ancho, alto)
    ventana.move(pantalla.center()-ventana.rect().center())


class Campo(QWidget):
    def __init__(self, nombre, arte, secreto=True):
        super().__init__()
        self.setFixedHeight(70)
        self.editor = QLineEdit(self)
        self.editor.setAccessibleName(nombre)
        self.editor.setMaxLength(256 if secreto else 40)
        self.etiqueta = QLabel(nombre, self)
        self.etiqueta.setStyleSheet("background:#101216; padding:0 6px; font-size:15px")
        self.etiqueta.adjustSize()
        self.etiqueta.move(18, 0)
        self.etiqueta.setBuddy(self.editor)
        if secreto:
            self.editor.setEchoMode(QLineEdit.EchoMode.Password)
            self.editor.setTextMargins(0,0,38,0)
            self.ojo = QToolButton(self)
            self.ojo.setCheckable(True)
            self.ojo.setIcon(QIcon(arte.copy(420,530,44,36)))
            self.ojo.setIconSize(QSize(30,25))
            self.ojo.setFixedSize(38,38)
            self.ojo.toggled.connect(self.visibilidad)
            self.visibilidad(False)
        else:
            self.editor.setTextMargins(32,0,0,0)
            self.icono = QLabel(self)
            self.icono.setPixmap(arte.copy(113,425,37,41).scaledToHeight(27,Qt.TransformationMode.SmoothTransformation))
            self.icono.move(15,27)

    def visibilidad(self, visible):
        self.editor.setEchoMode(QLineEdit.EchoMode.Normal if visible else QLineEdit.EchoMode.Password)
        ayuda = "Ocultar contraseña" if visible else "Mostrar contraseña"
        self.ojo.setAccessibleName(ayuda)
        self.ojo.setToolTip(ayuda)

    def resizeEvent(self, event):
        self.editor.setGeometry(0,10,self.width(),59)
        if hasattr(self,"ojo"):
            self.ojo.move(self.width()-49,21)


class Inicio(QDialog):
    ingresar = pyqtSignal(str, str)
    guardar = pyqtSignal(str, str)

    def __init__(self, ident="", movil=False):
        super().__init__()
        cargar_fuentes()
        self.setWindowTitle("NexoObra · Iniciar sesión")
        self.setStyleSheet(ESTILO_BASE + """
            QDialog, QWidget {background:#101216; color:#F5F7FA; font:16px 'Poppins'}
            QLineEdit {padding:0 14px; border:1px solid #596675; border-radius:13px; font-size:18px}
            QLineEdit:focus {border:2px solid #33E2CA}
            QPushButton {background:#33E2CA; color:#071B29; font:bold 19px 'Poppins'; border:none; border-radius:28px}
            QPushButton:hover {background:#55A9FF}
            QPushButton:disabled {background:#39424B; color:#A1ABB5}
            QPushButton#ayuda {background:#101216;color:#33E2CA;font:17px 'Poppins'}
            QPushButton#ayuda:hover {text-decoration:underline}
            QToolButton {border:none;border-radius:10px}
            QToolButton:checked {border-bottom:2px solid #8af1dd}
            QPushButton:focus,QToolButton:focus {border:1px solid #33E2CA}
            QLabel#estado {color:#ffbcaa; font-size:14px}
        """)
        self.movil = movil or ident.upper() == "E" or (ident.upper().startswith("E") and ident[1:].isdigit())
        arte = QPixmap(str(Path(__file__).with_name("nexo-login.png")))
        # Regiones del diseño aprobado. Los controles y el texto del formulario son nativos.
        self.logo = arte.copy(98,211,252,49)
        self.edificio = arte.copy(504,178,568,678)
        self.raiz = QHBoxLayout(self)
        self.raiz.setSpacing(0)
        self.formulario = QWidget()
        self.formulario.setMaximumWidth(420)
        self.col = QVBoxLayout(self.formulario)
        self.col.setContentsMargins(0,0,0,0)
        self.col.setSpacing(0)
        self.raiz.addStretch(1)
        self.raiz.addWidget(self.formulario,40)
        self.ilustracion = QLabel()
        self.ilustracion.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.ilustracion.setSizePolicy(QSizePolicy.Policy.Ignored,QSizePolicy.Policy.Ignored)
        self.raiz.addWidget(self.ilustracion,58)
        self.raiz.addStretch(1)
        self.col.addStretch(1)
        self.marca = QLabel("NexoObra")
        self.col.addWidget(self.marca)
        self.mini = QLabel()
        self.mini.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.col.addWidget(self.mini)
        self.espacio = QWidget()
        self.col.addWidget(self.espacio)
        self.titulo = QLabel("Iniciar sesión")
        self.col.addWidget(self.titulo)
        self.col.addSpacing(18)
        self.pila = QStackedWidget()
        self.pila.setFixedHeight(238)
        self.col.addWidget(self.pila)
        usuario = Campo("Usuario", arte, False)
        clave = Campo("Contraseña", arte)
        nueva = Campo("Nueva contraseña", arte)
        repetir = Campo("Repite la contraseña", arte)
        self.usuario, self.clave = usuario.editor, clave.editor
        self.nueva, self.repetir = nueva.editor, repetir.editor
        self.usuario.setText(ident)
        self.entrar = QPushButton("Iniciar sesión")
        self.confirmar = QPushButton("Guardar y entrar")
        for uno, dos, boton in ((usuario, clave, self.entrar),(nueva, repetir, self.confirmar)):
            pagina = QWidget()
            caja = QVBoxLayout(pagina)
            caja.setContentsMargins(0,0,0,0)
            caja.setSpacing(0)
            caja.addWidget(uno)
            caja.addSpacing(14)
            caja.addWidget(dos)
            caja.addSpacing(26)
            boton.setFixedHeight(56)
            caja.addWidget(boton)
            self.pila.addWidget(pagina)
        self.ayuda = QPushButton("¿Olvidaste tu contraseña?")
        self.ayuda.setObjectName("ayuda")
        self.ayuda.setFixedHeight(42)
        self.ayuda.setAutoDefault(False)
        self.ayuda.clicked.connect(self.recuperar)
        self.col.addSpacing(8)
        self.col.addWidget(self.ayuda)
        self.pista = QLabel("Usa al menos 8 caracteres.")
        self.pista.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.pista.setFixedHeight(42)
        self.pista.hide()
        self.col.addWidget(self.pista)
        self.estado = QLabel()
        self.estado.setObjectName("estado")
        self.estado.setTextFormat(Qt.TextFormat.PlainText)
        self.estado.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.estado.setWordWrap(True)
        self.estado.setMinimumHeight(42)
        self.col.addWidget(self.estado)
        self.celular = QPushButton("Vista móvil para obreros")
        self.celular.setAutoDefault(False)
        self.celular.setStyleSheet("QPushButton {background:#101216;color:#C5CED8;font-size:14px;text-decoration:underline}")
        self.celular.setFixedHeight(28)
        self.celular.clicked.connect(self.usar_celular)
        self.col.addWidget(self.celular)
        self.col.addStretch(1)
        self.entrar.clicked.connect(lambda: self.ingresar.emit(self.usuario.text(),self.clave.text()))
        self.confirmar.clicked.connect(lambda: self.guardar.emit(self.nueva.text(),self.repetir.text()))
        self.entrar.setDefault(True)
        self.bloquear(True)
        pantalla = self.screen().availableGeometry()
        self.setMinimumSize(325,515)
        ancho = min(408 if self.movil else 1090,pantalla.width()-24)
        alto = min(826 if self.movil else 720,pantalla.height()-65)
        if self.movil:
            formato_celular(self)
        else:
            self.resize(ancho,alto)
        self.adaptar()
        (self.clave if ident else self.usuario).setFocus()

    def usar_celular(self):
        self.movil = True
        self.celular.hide()
        formato_celular(self)
        self.adaptar()
        self.usuario.setFocus()

    def adaptar(self):
        vertical = self.movil or self.width() < 810
        self.celular.setVisible(not vertical and self.pila.currentIndex()==0)
        margen = 22 if vertical else min(60,self.width()//20)
        self.raiz.setContentsMargins(margen,10,margen,10)
        self.raiz.setSpacing(0 if vertical else 14)
        self.ilustracion.setVisible(not vertical)
        self.mini.setVisible(vertical)
        self.espacio.setFixedHeight(6 if vertical else max(12,min(50,self.height()-530)))
        alineacion = Qt.AlignmentFlag.AlignCenter if vertical else Qt.AlignmentFlag.AlignLeft
        self.marca.setAlignment(alineacion)
        self.titulo.setAlignment(alineacion)
        self.titulo.setStyleSheet("font:bold %dpx 'Poppins'" % (30 if vertical else 37))
        suave = Qt.TransformationMode.SmoothTransformation
        self.marca.setPixmap(self.logo.scaledToWidth(194 if vertical else 244,suave))
        if vertical:
            h = max(24,min(245,self.height()-510))
            self.mini.setFixedHeight(h)
            self.mini.setPixmap(self.edificio.scaledToHeight(h,suave))
        else:
            self.ilustracion.setPixmap(self.edificio.scaled(int(self.width()*.49),self.height()-36,
                Qt.AspectRatioMode.KeepAspectRatio,suave))

    def resizeEvent(self, evento):
        super().resizeEvent(evento)
        self.adaptar()

    def recuperar(self):
        self.estado.setText("Contacta a la administración de tu obra para recuperar el acceso.")

    def bloquear(self, ocupado):
        for campo in (self.usuario,self.clave,self.nueva,self.repetir):
            campo.setReadOnly(ocupado)
        self.entrar.setDisabled(ocupado)
        self.confirmar.setDisabled(ocupado)

    def mostrar_cambio(self):
        self.titulo.setText("Crea tu contraseña")
        self.clave.clear()
        self.ayuda.hide()
        self.celular.hide()
        self.pista.show()
        self.pila.setCurrentIndex(1)
        self.nueva.setFocus()
        self.confirmar.setDefault(True)
