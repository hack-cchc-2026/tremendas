from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QSizePolicy, QVBoxLayout, QWidget

from comun.ventana import Ventana


class VentanaA(Ventana):
    titulo = "Dirección de obra"
    seccion = "Último informe recibido por área"
    accion = "Enviar directiva"
    detalle = "Escribe una instrucción para el equipo"

    def __init__(self, ident):
        super().__init__(ident)
        self.setWindowTitle("NexoObra | Dirección de obra")
        self.resize(1280, 790)
        self.setMinimumSize(960, 740)
        self.organizar_panel()
        self.setStyleSheet(self.estilo())

    def crear_panel(self):
        self.informes = {}
        for rol, nombre in zip("BCD", ["Avance", "Costos", "Seguridad"]):
            self.informes[rol] = self.indicador(nombre, "Sin informes")

    @staticmethod
    def etiqueta_visual(texto, nombre):
        etiqueta = QLabel(texto)
        etiqueta.setObjectName(nombre)
        etiqueta.setTextFormat(Qt.TextFormat.PlainText)
        etiqueta.setWordWrap(True)
        return etiqueta

    @staticmethod
    def tarjeta(nombre="tarjeta", margen=20):
        panel = QFrame()
        panel.setObjectName(nombre)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(margen, margen, margen, margen)
        layout.setSpacing(12)
        return panel, layout

    def organizar_panel(self):
        # Retain the controls and signals created in Ventana. Only their visual
        # placement changes; no new actions or data sources are introduced.
        raiz = self.layout()
        while raiz.count():
            item = raiz.takeAt(0)
            if item.widget():
                item.widget().hide()
        raiz.setContentsMargins(0, 0, 0, 0)
        raiz.setSpacing(0)

        cabecera = QFrame()
        cabecera.setObjectName("cabeceraA")
        cabecera.setFixedHeight(76)
        superior = QHBoxLayout(cabecera)
        superior.setContentsMargins(26, 12, 26, 12)
        logo = QLabel()
        imagen = QPixmap(str(Path(__file__).with_name("nexoobra-horizontal.png")))
        if not imagen.isNull():
            logo.setPixmap(imagen.scaledToWidth(232, Qt.TransformationMode.SmoothTransformation))
            logo.setAccessibleName("NexoObra")
        else:
            logo.setText("NexoObra")
            logo.setObjectName("marcaAlternativa")
        superior.addWidget(logo)
        superior.addStretch()
        superior.addWidget(self.etiqueta_visual("Tremendas  /  Agente A", "perfilA"))
        raiz.addWidget(cabecera)

        cuerpo = QWidget()
        cuerpo.setObjectName("cuerpoA")
        columnas = QHBoxLayout(cuerpo)
        columnas.setContentsMargins(0, 0, 0, 0)
        columnas.setSpacing(0)
        raiz.addWidget(cuerpo, 1)

        lateral = QFrame()
        lateral.setObjectName("lateralA")
        lateral.setFixedWidth(248)
        menu = QVBoxLayout(lateral)
        menu.setContentsMargins(17, 24, 17, 24)
        menu.setSpacing(12)
        menu.addWidget(self.etiqueta_visual("Dirección de obra", "tituloLateralA"))
        menu.addSpacing(12)
        # Current section: a passive label, not an additional button.
        actual = self.etiqueta_visual("Resumen", "seleccionA")
        actual.setMinimumHeight(44)
        menu.addWidget(actual)
        for boton in (self.b_plan, self.b_rcd):
            boton.setObjectName("navegacionA")
            boton.setMinimumHeight(46)
            menu.addWidget(boton)
            boton.show()
        menu.addStretch()
        columnas.addWidget(lateral)

        contenido = QWidget()
        contenido.setObjectName("contenidoA")
        principal = QVBoxLayout(contenido)
        principal.setContentsMargins(28, 26, 28, 24)
        principal.setSpacing(17)
        columnas.addWidget(contenido, 1)
        principal.addWidget(self.etiqueta_visual("Dirección de obra", "tituloA"))
        self.texto_estado.setObjectName("estadoA")
        principal.addWidget(self.texto_estado)
        self.texto_estado.show()

        tarjetas = QHBoxLayout()
        tarjetas.setSpacing(14)
        for rol, nombre in zip("BCD", ["Avance", "Costos", "Seguridad"]):
            card, interior = self.tarjeta(margen=18)
            card.setMinimumHeight(170)
            interior.addWidget(self.etiqueta_visual(nombre, "tituloTarjetaA"))
            valor = self.informes[rol]
            self.form.removeWidget(valor)
            valor.setObjectName("informeA")
            valor.setAlignment(Qt.AlignmentFlag.AlignCenter)
            valor.setMinimumHeight(86)
            valor.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            interior.addWidget(valor, 1)
            valor.show()
            tarjetas.addWidget(card, 1)
        principal.addLayout(tarjetas)

        inferior = QHBoxLayout()
        inferior.setSpacing(14)
        directiva, form = self.tarjeta()
        directiva.setMinimumHeight(278)
        form.addWidget(self.etiqueta_visual("Enviar directiva", "tituloTarjetaA"))
        form.addWidget(self.etiqueta_visual("Destinatario", "campoA"))
        self.combo.setMinimumHeight(40)
        form.addWidget(self.combo)
        self.combo.show()
        form.addWidget(self.etiqueta_visual("Instrucción", "campoA"))
        self.entrada.setMinimumHeight(46)
        form.addWidget(self.entrada)
        self.entrada.show()
        self.b_enviar.setObjectName("enviarA")
        self.b_enviar.setMinimumHeight(44)
        form.addWidget(self.b_enviar)
        self.b_enviar.show()
        form.addStretch()
        inferior.addWidget(directiva, 5)

        actividad, historial = self.tarjeta()
        historial.addWidget(self.etiqueta_visual("Actividad de la sesión", "tituloTarjetaA"))
        self.log.setObjectName("historialA")
        self.log.setMinimumHeight(100)
        historial.addWidget(self.log, 1)
        self.log.show()
        inferior.addWidget(actividad, 5)
        principal.addLayout(inferior, 1)
        principal.addWidget(self.texto_alerta)
        self.texto_alerta.hide()

    @staticmethod
    def estilo():
        return """
        QWidget {font: 10pt 'Segoe UI'; color: #173449; background: #f2f6f8}
        QLabel {background: transparent}
        QFrame#cabeceraA {background: #ffffff; border-bottom: 1px solid #dce5e9}
        QLabel#marcaAlternativa {font-size: 25pt; font-weight: bold; color: #102e43}
        QLabel#perfilA {color: #58717e; font-size: 10pt; font-weight: bold}
        QFrame#lateralA {background: #102e43}
        QLabel#tituloLateralA {color: #ffffff; font-size: 15pt; font-weight: bold}
        QLabel#seleccionA {background: #087e79; color: white; border-radius: 8px;
            padding: 12px 14px; font-weight: bold; font-size: 11pt}
        QPushButton#navegacionA {background: #ffffff; color: #173449; text-align: left;
            padding: 10px 12px; border-radius: 7px; font-weight: bold; border: 1px solid #e2ecee}
        QPushButton#navegacionA:hover {background: #d9eeeb; border-color: #91c5bd}
        QPushButton#navegacionA:disabled {background: #315063; color: #a5b5be; border-color: #315063}
        QLabel#tituloA {font-size: 27pt; font-weight: bold; color: #102e43}
        QLabel#estadoA {color: #526b78; font-size: 11pt}
        QFrame#tarjeta {background: #fff; border: 1px solid #d6e1e6; border-radius: 12px}
        QLabel#tituloTarjetaA {color: #102e43; font-size: 17pt; font-weight: bold}
        QLabel#informeA {background: #edf3f5; border-radius: 9px; color: #536b79;
            padding: 12px; font-size: 12pt; font-weight: bold}
        QLabel#campoA {font-size: 10pt; font-weight: bold; color: #4a6574}
        QComboBox, QLineEdit, QPlainTextEdit {background: #ffffff; border: 1px solid #c5d4dc;
            color: #173449; padding: 9px; border-radius: 7px; selection-background-color: #087e79}
        QComboBox:focus, QLineEdit:focus, QPlainTextEdit:focus {border: 1px solid #087e79}
        QPlainTextEdit#historialA {background: #edf3f5; border: none; padding: 12px; font-size: 10pt}
        QPushButton {background: #087e79; color: white; padding: 10px 14px;
            border-radius: 7px; font-weight: bold; border: 1px solid #087e79}
        QPushButton:hover {background: #096963}
        QPushButton:disabled {background: #8ea4a9; border-color: #8ea4a9}
        QLabel#alerta {background: #fff0d6; color: #783e07; border-radius: 7px; padding: 10px}
        QHeaderView::section {background: #e7eef1; color: #173449; padding: 8px; border: 0;
            border-bottom: 1px solid #c5d4dc; font-weight: bold}
        QTableWidget {background: #ffffff; alternate-background-color: #f1f6f7;
            border: 1px solid #c5d4dc; gridline-color: #dce5e9; selection-background-color: #087e79}
        """

    def recibir_mensaje(self, msg):
        super().recibir_mensaje(msg)
        origen = msg["origen"]
        self.informes[origen[0]].setText(origen + " · " + msg["cuerpo"][:70])

    def resumen(self):
        return "Directiva"
