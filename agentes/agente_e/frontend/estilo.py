"""Estilos y componentes visuales de terreno."""
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout, QPushButton
from PyQt6.QtGui import QIcon, QPainter, QPixmap
from PyQt6.QtSvg import QSvgRenderer

from comun.tema_nexoobra import ESTILO_BASE

ESTILO = ESTILO_BASE + """
QLabel#marca {color:#33E2CA;font-size:12pt;font-weight:bold}
QLabel#titulo {font-size:21pt;font-weight:bold}
QLabel#nota,QLabel#pie {color:#C5CED8;font-size:9pt}
QLabel#perfil {background:#203B3D;color:#33E2CA;border-radius:12px;padding:6px 10px}
QLabel#dato {background:#1B222A;color:#F5F7FA;border:1px solid #46505A;padding:18px;border-radius:12px;font-size:13pt;font-weight:bold}
QLabel#registro {background:#1B222A;border:1px solid #46505A;border-radius:12px;padding:16px}
QPushButton {background:#242A31;color:#F5F7FA;border:1px solid #46505A;border-radius:9px;min-height:44px;padding:5px 8px;font-weight:500}
QPushButton:hover {background:#34434E;border-color:#55A9FF}
QPushButton#principal {background:#33E2CA;color:#071B29;border-color:#33E2CA;min-height:48px}
QPushButton#principal:hover {background:#55A9FF}
QPushButton#voz {background:#203B3D;color:#33E2CA;border-color:#4D8580}
QPushButton#enlace {background:transparent;color:#33E2CA;border:none;min-height:28px}
QPushButton:disabled,QPushButton#principal:disabled {background:#39424B;color:#A1ABB5;border-color:#39424B}
QLineEdit:read-only {background:#171D24;color:#C5CED8}
"""

TRAZOS = {
    "voz": "M9 5a3 3 0 0 1 6 0v7a3 3 0 0 1-6 0z M5 10v2a7 7 0 0 0 14 0v-2 M12 19v3 M9 22h6",
    "Accidente": "M9 3h6v6h6v6h-6v6H9v-6H3V9h6z",
    "Incidente": "M12 3 22 21H2Z M12 10v4 M12 17v.3",
    "Riesgo": "M12 2 21 6v5q0 7-9 11Q3 18 3 11V6Z M12 7v5 M12 15v.5",
    "Materiales": "M3 7 12 2l9 5v10l-9 5-9-5z M3 7l9 5 9-5 M12 12v10 M7 5l9 5",
    "Avance": "M3 20h18 M5 16v-3 M11 16V9 M17 16V5 M3 9l6-5 3 1 5-3",
    "Otro": "M3 4h18v13H9l-6 4z M8 10h.2 M12 10h.2 M16 10h.2",
    "Entrada": "M12 3h8v18h-8 M3 12h12 M10 7l5 5-5 5",
    "Salida": "M12 3H4v18h8 M9 12h12 M16 7l5 5-5 5",
    "reloj": "M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0 M12 6v6l4 2",
    "mas": "M12 4v16 M4 12h16",
    "volver": "M20 12H4 M11 5l-7 7 7 7",
    "pin": "M5 10h14v11H5z M8 10V6a4 4 0 0 1 8 0v4 M12 14v3"
}


def dibujo(svg, ancho, alto):
    lienzo = QPixmap(ancho * 2, alto * 2)
    lienzo.fill(Qt.GlobalColor.transparent)
    pintor = QPainter(lienzo)
    QSvgRenderer(svg.encode()).render(pintor)
    pintor.end()
    lienzo.setDevicePixelRatio(2)
    return lienzo


def icono(nombre, color="#33E2CA"):
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
        <path d="{TRAZOS[nombre]}" stroke="{color}" fill="none" stroke-width="1.9"
              stroke-linejoin="round" stroke-linecap="round"/></svg>"""
    return QIcon(dibujo(svg, 32, 32))


def portada():
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 140">
    <rect width="400" height="140" rx="20" fill="#093f40"/>
    <circle cx="300" cy="58" r="38" fill="#ffbd64"/>
    <path fill="#11615c" d="M0 90L65 47 103 73 173 28 280 97 353 54 400 78V118H0Z"/>
    <path fill="#228579" d="M0 92H40V70H72V98H116V64H153V105H196V76H230V100H329V70H378V94H400V120H0Z"/>
    <g fill="none" stroke="#b6ebd8" stroke-width="3" stroke-linejoin="round">
    <path d="M85 124V33H99V124M42 33H221L198 24H42Z M55 24L92 9 167 24 M92 9V24
    M85 34L99 50 85 66 99 82 85 98 99 114 M190 33V64L181 76H199L190 64"/>
    <path stroke="#ffbd64" stroke-width="8" d="M170 79H210"/>
    </g>
    <path fill="#082e34" d="M0 114H35V99H68V117H125V89H215V111H250V72H319V91H370V110H400V120Q400 140 380 140H20Q0 140 0 120Z"/>
    <path stroke="#60b8a6" stroke-width="5" stroke-dasharray="12 9" d="M136 101H210M136 116H210M262 84H314M262 100H360M262 116H360"/>
    </svg>"""
    imagen = QLabel()
    imagen.setPixmap(dibujo(svg, 400, 140))
    imagen.setScaledContents(True)
    imagen.setFixedHeight(136)
    imagen.setMinimumWidth(1)
    return imagen


def etiqueta(texto, estilo=""):
    campo = QLabel()
    campo.setTextFormat(Qt.TextFormat.PlainText)
    campo.setText(texto)
    campo.setObjectName(estilo)
    campo.setWordWrap(True)
    return campo


def boton(texto, funcion, estilo=""):
    b = QPushButton(texto)
    b.setObjectName(estilo)
    if funcion is not None:
        b.clicked.connect(funcion)
    nombres = {"Iniciar sesión": "pin", "Entrada": "Entrada", "Salida": "Salida",
               "Consultar asistencia y atrasos": "reloj", "Reportar algo": "mas",
               "Reportar por voz": "voz", "Volver": "volver"}
    if texto in nombres:
        b.setIcon(icono(nombres[texto], "#071B29" if estilo == "principal" else "#33E2CA"))
        b.setIconSize(QSize(23, 23))
    return b


class Vista(QWidget):
    def __init__(self, titulo):
        super().__init__()
        self.columna = QVBoxLayout(self)
        self.columna.setContentsMargins(0, 0, 0, 0)
        self.columna.setSpacing(12)
        self.titulo = etiqueta(titulo, "titulo")
        self.columna.addWidget(self.titulo)

    def agregar(self, *campos):
        for campo in campos:
            self.columna.addWidget(campo)
