"""Ventana de escritorio para la plataforma y la base de datos de EcoFaena."""
import sys, os
os.environ.setdefault("QTWEBENGINE_CHROMIUM_FLAGS","--disable-gpu")
os.environ.setdefault("QT_QUICK_BACKEND","software")
from pathlib import Path
from threading import Thread

from PyQt6.QtCore import QUrl, Qt, QStandardPaths, QLockFile
from PyQt6.QtGui import QIcon, QDesktopServices, QShortcut, QKeySequence
from PyQt6.QtWidgets import QApplication, QFileDialog, QMainWindow, QMessageBox
from PyQt6.QtWebEngineCore import QWebEngineSettings, QWebEnginePage, QWebEngineProfile, QWebEnginePermission
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtPrintSupport import QPrinter, QPrintDialog
from werkzeug.serving import make_server


class Pagina(QWebEnginePage):
    def acceptNavigationRequest(self, url, tipo, principal):
        if principal and url.scheme() in ("https", "http") and (
                url.host() != "127.0.0.1" or url.port() != servidor.server_port):
            if tipo == QWebEnginePage.NavigationType.NavigationTypeLinkClicked:
                QDesktopServices.openUrl(url)
            return False
        return super().acceptNavigationRequest(url, tipo, principal)


class Ventana(QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent, Qt.WindowType.Window)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.setWindowTitle("EcoFaena · Control ambiental y prevención")
        self.resize(1100, 820)
        self.vista = QWebEngineView(self)
        self.setCentralWidget(self.vista)
        self.perfil = parent.perfil if parent else QWebEngineProfile(qt)
        self.pagina = Pagina(self.perfil, self.vista)
        self.vista.setPage(self.pagina)
        for attr in ("PluginsEnabled", "PdfViewerEnabled"):
            self.pagina.settings().setAttribute(getattr(QWebEngineSettings.WebAttribute, attr), True)
        self.pagina.newWindowRequested.connect(self.abrir)
        self.pagina.permissionRequested.connect(self.permiso)
        self.vista.printRequested.connect(self.imprimir)
        QShortcut(QKeySequence("Alt+Left"), self, activated=self.vista.back)
        QShortcut(QKeySequence("F5"), self, activated=self.vista.reload)
        QShortcut(QKeySequence("Ctrl+P"), self, activated=self.imprimir)
        self.vista.loadFinished.connect(self.cargada)

    def permiso(self, permiso):
        origen = permiso.origin()
        if (permiso.permissionType() == QWebEnginePermission.PermissionType.Geolocation
                and origen.host() == "127.0.0.1" and origen.port() == servidor.server_port
                and self.pagina.url().path() == "/terreno"):
            self.pagina.runJavaScript("document.getElementById('loc')?.checked === true",
                lambda marcado: (permiso.grant() if marcado else permiso.deny()) if permiso.isValid() else None)
        else:
            permiso.deny()

    def cargada(self, ok):
        if ok:
            self.statusBar().clearMessage()
            self.statusBar().hide()
            print("EcoFaena lista", self.vista.url().path(), flush=True)
        else:
            self.statusBar().show()
            self.statusBar().showMessage("No se pudo abrir la vista. Pulsa F5 para reintentar.")

    def abrir(self, solicitud):
        url = solicitud.requestedUrl()
        if url.scheme() not in ("http", "https"):
            return
        if url.host() != "127.0.0.1" or url.port() != servidor.server_port:
            if solicitud.isUserInitiated():
                QDesktopServices.openUrl(url)
            return
        hija = Ventana(self)
        solicitud.openIn(hija.pagina)
        hija.show()

    def imprimir(self):
        self.impresora = QPrinter()
        if QPrintDialog(self.impresora, self).exec():
            self.vista.print(self.impresora)


def guardar(item):
    carpeta = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.DownloadLocation)
    destino, _ = QFileDialog.getSaveFileName(QApplication.activeWindow(), "Guardar archivo",
                                             str(Path(carpeta) / Path(item.suggestedFileName()).name))
    if destino:
        item.setDownloadDirectory(str(Path(destino).parent))
        item.setDownloadFileName(Path(destino).name)
        item.accept()
    else:
        item.cancel()


if __name__ == "__main__":
    qt = QApplication(sys.argv)
    qt.setApplicationName("EcoFaena")
    qt.setWindowIcon(QIcon(str(Path(__file__).parent / "static" / "ecofaena.jpeg")))
    bloqueo = QLockFile(str(Path.home() / ".ecofaena-desktop.lock"))
    bloqueo.setStaleLockTime(0)
    if not bloqueo.tryLock():
        QMessageBox.information(None, "EcoFaena", "EcoFaena ya está abierta. Busca su ventana en la barra de tareas.")
        sys.exit()
    from app import app
    servidor = make_server("127.0.0.1", 0, app, threaded=True)
    Thread(target=servidor.serve_forever, daemon=True).start()
    principal, terreno = Ventana(), Ventana()
    area = qt.primaryScreen().availableGeometry()
    ancho = min(410, max(340, area.width()//3))
    for ventana, ruta, titulo in [(principal,"/","Oficina"),(terreno,"/movil","Terreno")]:
        ventana.setWindowTitle("EcoFaena · "+titulo)
        ventana.perfil.downloadRequested.connect(guardar)
        ventana.vista.load(QUrl(f"http://127.0.0.1:{servidor.server_port}{ruta}"))
    principal.setGeometry(area.x()+6,area.y()+32,area.width()-ancho-22,area.height()-46)
    principal.vista.setZoomFactor(min(1.0,max(.76,(area.width()-ancho-22)/1090)))
    terreno.setGeometry(area.right()-ancho-6,area.y()+32,ancho,area.height()-46)
    principal.show()
    terreno.show()
    qt.exec()
    servidor.shutdown()
    servidor.server_close()
