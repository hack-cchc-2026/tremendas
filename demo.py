"""Demostración local de NexoObra; usa la autenticación y el servidor reales."""
import argparse
import socket
import sqlite3
import tempfile
import threading
import time
from pathlib import Path

from PyQt6.QtCore import QSize, Qt
from PyQt6.QtWidgets import QApplication, QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QStackedWidget, QComboBox
import comun.cliente as transporte
from comun.acceso import Inicio, Acceso
from comun.tema_nexoobra import cargar_fuentes, marca, icono, AZUL, TURQUESA
from agentes.lanzar import VENTANAS
from servidor import almacen, usuarios, obras
from demo_escenarios import sembrar, etapas_demo, ESCENARIOS
from servidor.main import Bus, Manejador

ROOT = Path(__file__).resolve().parent
CLAVE_DEMO = "DemoNexo2026!"
CUENTAS = {"A":"demo.direccion","C":"demo.costos","D":"demo.prevencion",
           "E1":"demo.trabajador","F":"F","0":"demo.supervision"}
CUENTAS.update({f"B{numero}": f"demo.etapa{numero}" for _,_,numero,_,_,_,_ in etapas_demo()})
ESTILO = """
QWidget {background:#101216;color:#F5F7FA;font:11pt 'Poppins'}
QLabel {background:transparent}
#marcaNexo {font-size:25pt;font-weight:bold}
#nota {color:#C5CED8;font-size:10pt}
#titulo {font-size:18pt;font-weight:bold}
QPushButton {background:#242A31;color:#F5F7FA;border:1px solid #46505A;border-radius:9px;
             padding:12px 14px;text-align:left}
QPushButton:hover,QPushButton:focus {border:1px solid #55A9FF;background:#34434E}
QPushButton#salir {background:#33E2CA;color:#071B29;text-align:center}
QPushButton#secundario {background:transparent;color:#55A9FF;border:0;padding:8px;text-align:center}
"""


class ServidorLocal:
    def __init__(self, ruta):
        almacen.RUTA = ruta
        ruta.parent.mkdir(parents=True, exist_ok=True)
        nueva = not ruta.exists()
        self.bus = Bus()
        if nueva:
            with sqlite3.connect(ruta) as db:
                sembrar(db)
            # Solo datos de prueba: las cuentas se crean mediante la API del servidor.
            usuarios.autenticar("F","1234",CLAVE_DEMO)
            for ident, nombre in CUENTAS.items():
                if ident == "F":
                    continue
                usuarios.crear("F",dict(rol=ident[0],identificador=ident,usuario=nombre,correo=nombre+"@test.invalid"))
                usuarios.autenticar(nombre,"1234",CLAVE_DEMO)
            obras.exportar()
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.bind(("127.0.0.1",0))
        self.sock.listen()
        self.sock.settimeout(.2)
        transporte.HOST = "127.0.0.1"
        transporte.PUERTO = self.sock.getsockname()[1]
        self.fin = threading.Event()
        self.hilo = threading.Thread(target=self.escuchar,daemon=True)
        self.hilo.start()

    def escuchar(self):
        while not self.fin.is_set():
            try: sock,_=self.sock.accept()
            except socket.timeout: continue
            except OSError: break
            Manejador(sock,self.bus).start()

    def cerrar(self):
        self.fin.set()
        self.sock.close()
        self.hilo.join(1)


class Lanzador(QWidget):
    def __init__(self, servidor):
        super().__init__()
        self.servidor = servidor
        self.ventanas, self.clientes, self.sesiones = {}, {}, []
        self.setWindowTitle("NexoObra | Demostración local")
        self.resize(610,570)
        self.setStyleSheet(ESTILO)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24,22,24,22)
        layout.setSpacing(10)
        layout.addWidget(marca())
        nota=QLabel("Demostración local · Datos ficticios\nSelecciona tu área de trabajo.")
        nota.setObjectName("nota"); layout.addWidget(nota)
        self.paginas=QStackedWidget()
        layout.addWidget(self.paginas,1)
        self.botones={}
        menu=QWidget(); ml=QVBoxLayout(menu); ml.setContentsMargins(0,8,0,0);ml.setSpacing(8)
        for codigo, texto, tipo, color, sub in [
            ("A","Dirección de obra","inicio",TURQUESA,False),
            ("B","Planificación","plan",AZUL,True),
            ("C","Costos","costos",TURQUESA,False),
            ("D","Prevención","prevencion",AZUL,False),
            ("E","Trabajadores","personas",TURQUESA,True)]:
            b=self.boton(texto,tipo,color)
            if sub:
                fila=QHBoxLayout(b);fila.setContentsMargins(0,0,15,0);fila.addStretch()
                flecha=QLabel("›");flecha.setStyleSheet("font-size:22pt;color:#F5F7FA")
                flecha.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
                fila.addWidget(flecha)
            b.clicked.connect(lambda _, c=codigo: self.elegir(c))
            self.botones[codigo]=b
            ml.addWidget(b)
        ml.addStretch()
        self.paginas.addWidget(menu)
        for tipo,titulo,opciones in [
            ("B","Planificación",[]),
            ("E","Trabajadores",[("E1","Trabajador de demostración")])]:
            pagina=QWidget(); pl=QVBoxLayout(pagina); pl.setContentsMargins(0,8,0,0)
            volver=QPushButton("‹  Volver"); volver.setObjectName("secundario")
            volver.clicked.connect(lambda: self.paginas.setCurrentIndex(0));pl.addWidget(volver)
            h=QLabel(titulo);h.setObjectName("titulo");pl.addWidget(h)
            if tipo == "B":
                selector = QComboBox()
                selector.setAccessibleName("Seleccionar etapa y obra")
                selector.setStyleSheet("QComboBox {background:#242A31;color:white;padding:10px;border:1px solid #46505A;border-radius:6px}")
                for obra, nombre, numero, etapa, _, _, _ in etapas_demo():
                    selector.addItem(f"{nombre} · {etapa}", f"B{numero}")
                pl.addWidget(selector)
                abrir = self.boton("Abrir etapa seleccionada","plan",AZUL)
                abrir.clicked.connect(lambda _, s=selector: self.abrir(s.currentData()))
                pl.addWidget(abrir)
            for ident,nombre in opciones:
                b=self.boton(nombre,"plan" if tipo=="B" else "personas",AZUL)
                b.clicked.connect(lambda _, ident=ident:self.abrir(ident));pl.addWidget(b)
            extra=QPushButton("Ingresar con otra cuenta")
            extra.clicked.connect(lambda _, tipo=tipo:self.abrir(tipo))
            pl.addWidget(extra);pl.addStretch()
            self.paginas.addWidget(pagina)
        supervision=QPushButton("Supervisión general")
        supervision.setObjectName("secundario")
        supervision.clicked.connect(lambda: self.abrir("0"))
        layout.addWidget(supervision)
        admin=QPushButton("Administración de usuarios")
        admin.setObjectName("secundario")
        admin.clicked.connect(lambda: self.abrir("F"))
        layout.addWidget(admin)
        salir=QPushButton("Cerrar demostración");salir.setObjectName("salir")
        salir.clicked.connect(self.close);layout.addWidget(salir)

    def boton(self,texto,tipo,color):
        b=QPushButton(texto);b.setMinimumHeight(48)
        b.setIcon(icono(tipo,color));b.setIconSize(QSize(26,26))
        return b

    def elegir(self,codigo):
        if codigo in ("B","E"):
            self.paginas.setCurrentIndex(1 if codigo=="B" else 2)
        else: self.abrir(codigo)

    def abrir(self, ident):
        if ident in self.ventanas:
            v=self.ventanas[ident]
            v.showNormal();v.raise_();v.activateWindow()
            return None
        cliente=transporte.Cliente(ident)
        usuario=CUENTAS.get(ident,"")
        login=Inicio(usuario,movil=ident=="E1"); acceso=Acceso(usuario)
        # Solo en demo se precompleta la contraseña de cuentas ficticias.
        if usuario: login.clave.setText(CLAVE_DEMO)
        login.ingresar.connect(acceso.ingresar)
        login.guardar.connect(acceso.guardar)
        acceso.solicitar.connect(cliente.enviar)
        acceso.ocupado.connect(login.bloquear)
        acceso.error.connect(login.estado.setText)
        acceso.cambiar.connect(login.mostrar_cambio)
        cliente.senal_acceso.connect(acceso.respuesta)
        cliente.senal_estado.connect(login.estado.setText)
        cliente.senal_listo.connect(lambda:login.bloquear(False))
        cliente.finished.connect(lambda:login.bloquear(True))
        self.sesiones.append((login,acceso,cliente))
        def entrar(codigo):
            cliente.id=codigo
            ventana=(VENTANAS["A"](codigo,cliente,nombre_usuario=acceso.ident)
                     if codigo=="A" else VENTANAS[codigo[0]](codigo,cliente))
            if codigo != "A":
                ventana.mostrar_perfil(acceso.ident)
            self.clientes[codigo]=cliente
            self.ventanas[codigo]=ventana
            cliente.finished.connect(ventana.close)
            ventana.show()
            login.accept()
        acceso.aceptado.connect(entrar)
        login.rejected.connect(cliente.desconectar)
        cliente.start()
        login.show()
        return login

    def limpiar(self):
        for _,_,cliente in self.sesiones:
            cliente.desconectar()
        for _,_,cliente in self.sesiones:
            cliente.wait()
        self.servidor.cerrar()
        for ventana in self.ventanas.values(): ventana.close()

    def closeEvent(self,event):
        event.accept()
        QApplication.instance().quit()


def prueba(app,lanzador):
    def esperar(condicion):
        limite=time.monotonic()+8
        while time.monotonic()<limite:
            app.processEvents()
            if condicion(): return
            time.sleep(.01)
        raise AssertionError("Tiempo de espera agotado")
    lanzador.botones["B"].click();assert lanzador.paginas.currentIndex()==1
    lanzador.botones["E"].click();assert lanzador.paginas.currentIndex()==2
    for ident in ("A","B1","B6","B11","B16","C","D","E1","F","0"):
        login=lanzador.abrir(ident)
        esperar(login.entrar.isEnabled);login.entrar.click()
        esperar(lambda: ident in lanzador.ventanas)
    a,b,c=[lanzador.ventanas[k] for k in ["A","B1","C"]]
    esperar(lambda:b.b_plan.isEnabled() and a.b_plan.isEnabled())
    assert a.nombre_usuario.text()==CUENTAS["A"]
    for ident, ventana in lanzador.ventanas.items():
        if ident != "A":
            assert ventana.perfil_usuario.nombre.toolTip()==CUENTAS[ident], ident
    assert a.panel.cronograma.total==105
    b.avance.setValue(80)
    esperar(lambda:a.planificacion.tabla.item(0,3).text()=="80.0 %")
    c.presupuesto.setValue(100);c.gasto.setValue(120)
    c.combo.setCurrentText("A");c.b_enviar.click()
    esperar(lambda:"Exceso" in a.informes["C"].text())
    a.botones["directiva"].click();a.combo.setCurrentText("D")
    a.entrada.setText("Revisar acceso de prueba");a.b_enviar.click()
    esperar(lambda:not a.entrada.text())
    print("OK: selector, autenticación de perfiles y etapas de cuatro obras, Gantt, costos y directiva.")


def ejecutar(ruta,comprobar=False):
    app=QApplication([]);app.setQuitOnLastWindowClosed(False)
    cargar_fuentes()
    servidor=ServidorLocal(ruta)
    lanzador=Lanzador(servidor)
    try:
        if comprobar:
            prueba(app,lanzador);return 0
        lanzador.show()
        return app.exec()
    finally:
        lanzador.limpiar()


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--prueba",action="store_true")
    args=parser.parse_args()
    if args.prueba:
        with tempfile.TemporaryDirectory() as tmp:
            raise SystemExit(ejecutar(Path(tmp)/"prueba.db",True))
    raise SystemExit(ejecutar(ROOT/"datos_demo"/"nexoobra_cuatro_obras_demo.db"))
