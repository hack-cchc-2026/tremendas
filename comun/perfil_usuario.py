"""Perfil visual de sesión, sin exponer credenciales ni datos adicionales."""
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QLabel, QHBoxLayout, QVBoxLayout, QWidget


class PerfilUsuario(QWidget):
    def __init__(self, cargo, codigo="", compacto=False):
        super().__init__()
        self.setObjectName("perfilUsuario")
        self.compacto = compacto
        self.codigo = codigo
        self.cargo = cargo + (f" · {codigo}" if codigo else "")
        fila = QHBoxLayout(self)
        fila.setContentsMargins(0, 0, 0, 0)
        fila.setSpacing(6 if compacto else 10)
        self.avatar = QLabel("—")
        self.avatar.setObjectName("avatar")
        self.avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        tam = 28 if compacto else 40
        self.avatar.setFixedSize(tam, tam)
        if compacto:
            self.avatar.setStyleSheet("border-radius:14px;font-size:11pt")
        fila.addWidget(self.avatar)
        datos = QVBoxLayout()
        datos.setSpacing(1)
        self.rol = QLabel(self.cargo)
        self.rol.setObjectName("cargoUsuario")
        self.rol.setTextFormat(Qt.TextFormat.PlainText)
        self.nombre = QLabel()
        self.nombre.setObjectName("nombrePerfil")
        self.nombre.setTextFormat(Qt.TextFormat.PlainText)
        if compacto:
            self.rol.setStyleSheet("font-size:8pt")
            self.nombre.setStyleSheet("font-size:8pt")
        datos.addWidget(self.rol)
        datos.addWidget(self.nombre)
        fila.addLayout(datos)
        self.mostrar("")

    def mostrar(self, usuario):
        usuario = (usuario or "").strip()
        nombre = usuario or "Usuario no disponible"
        limite = 96 if self.compacto else 215
        self.nombre.setText(self.nombre.fontMetrics().elidedText(nombre, Qt.TextElideMode.ElideRight, limite))
        self.nombre.setToolTip(nombre)
        self.avatar.setText(usuario[0].upper() if usuario else "—")
        self.setAccessibleName(f"{self.cargo}: {nombre}")
