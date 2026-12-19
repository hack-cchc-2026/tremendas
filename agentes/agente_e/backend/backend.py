from datetime import datetime, time
from PyQt6.QtCore import QObject, QTimer, pyqtSignal


class BackendE(QObject):
    """Marcaciones confirmadas por servidor cuando está conectado; otros reportes siguen locales."""
    pantalla = pyqtSignal(str, bool)
    aviso = pyqtSignal(str)
    cerrar = pyqtSignal()
    jornada = pyqtSignal(str, bool, bool)
    asistencia = pyqtSignal(str, str)
    hora = pyqtSignal(str, str)
    categoria = pyqtSignal(str)
    error = pyqtSignal(str)
    revision = pyqtSignal(str, str)
    limpiar = pyqtSignal()
    transcripcion = pyqtSignal(str)
    reiniciar_voz = pyqtSignal()
    grabando = pyqtSignal()
    ejemplo = pyqtSignal(str)
    contador = pyqtSignal(str)
    habilitar = pyqtSignal(bool)
    reporte_confirmado = pyqtSignal(dict)
    marcacion_confirmada = pyqtSignal(str, datetime)
    solicitar_jornada=pyqtSignal(dict)

    def __init__(self, ident, inicio_turno=time(8)):
        super().__init__()
        self.id, self.turno = ident, inicio_turno
        self.entrada = self.salida = None
        self.servidor=False
        self.conectado=False
        self.esperando=None
        self.actual = "inicio"
        self.origen_voz = "menu"
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)

    def iniciar(self):
        self.borrador = {}
        self.navegar("menu")

    def navegar(self, nombre):
        if self.actual == "voz":
            self.timer.stop()
            self.reiniciar_voz.emit()
        if nombre == "voz":
            self.origen_voz = self.actual
        self.actual = nombre
        if nombre == "inicio":
            self.cerrar.emit()
            self.borrador = {}
            self.limpiar.emit()
        elif nombre in ("menu", "asistencia"):
            self.actualizar_jornada()
            self.consultar_estado()
        elif nombre in ("entrada", "salida"):
            self.hora.emit(nombre, datetime.now().strftime("%d/%m/%Y    ·    %H:%M"))
        self.pantalla.emit(nombre, nombre not in ("inicio", "menu"))

    def volver(self):
        anterior = {"revision": "formulario", "formulario": "categorias", "voz": self.origen_voz}
        self.navegar(anterior.get(self.actual, "menu"))

    def marcar(self, tipo):
        if self.servidor:
            if not self.conectado:
                self.aviso.emit("Sin conexión: no se puede confirmar asistencia.")
            elif self.esperando:
                self.aviso.emit("Espera la confirmación del servidor antes de marcar.")
            else:
                self.esperando="marcar"
                self.solicitar_jornada.emit(dict(tipo="JORNADA",accion="marcar",marca=tipo))
            return
        ahora = datetime.now().replace(second=0, microsecond=0)
        if tipo == "entrada" and not self.entrada:
            self.entrada = ahora
        elif tipo == "salida" and self.entrada and not self.salida:
            self.salida = ahora
        else:
            return
        self.marcacion_confirmada.emit(tipo, ahora)
        self.navegar("asistencia")

    def conectados(self, lista):
        conectado = self.id in lista
        if conectado and not self.conectado:
            self.conectado = True
            self.consultar_estado()
        elif not conectado and self.conectado:
            self.desconectado()

    def desconectado(self):
        self.conectado = False
        self.esperando = None
        self.actualizar_jornada()
        self.aviso.emit("Sin conexión: no se puede confirmar asistencia.")

    def consultar_estado(self):
        if self.servidor and self.conectado and not self.esperando:
            self.esperando = "estado"
            self.actualizar_jornada()
            self.solicitar_jornada.emit(dict(tipo="JORNADA",accion="estado"))

    def recibir_jornada(self,msg):
        pendiente = self.esperando
        self.esperando = None
        if "error" in msg:
            self.actualizar_jornada()
            self.aviso.emit(msg["error"])
            return
        if not msg.get("confirmado"):
            self.actualizar_jornada()
            return
        self.entrada=datetime.fromisoformat(msg["entrada"]) if msg.get("entrada") else None
        self.salida=datetime.fromisoformat(msg["salida"]) if msg.get("salida") else None
        accion = msg.get("accion", pendiente)
        if accion == "marcar" and self.actual in ("entrada","salida"):
            self.actual = "asistencia"
            self.actualizar_jornada()
            self.pantalla.emit("asistencia", True)
        else:
            self.actualizar_jornada()

    def actualizar_jornada(self):
        estado = "Entrada pendiente"
        if self.entrada:
            esperado = datetime.combine(self.entrada.date(), self.turno)
            minutos = int((self.entrada - esperado).total_seconds() // 60)
            estado = f"Entrada con {minutos} min de atraso" if minutos > 0 else "Entrada a tiempo"
        resumen = "Jornada finalizada" if self.salida else estado
        habilitado = not self.servidor or (self.conectado and not self.esperando)
        if self.servidor and not self.conectado:
            resumen = "Esperando conexión"
        elif self.servidor and self.esperando == "estado":
            resumen = "Consultando asistencia…"
        self.jornada.emit(f"{resumen}\nInicio de turno · {self.turno:%H:%M}",
                          habilitado and not self.entrada, habilitado and bool(self.entrada and not self.salida))
        entrada = self.entrada.strftime("%d/%m · %H:%M") if self.entrada else "Sin registrar"
        salida = self.salida.strftime("%d/%m · %H:%M") if self.salida else "Sin registrar"
        self.asistencia.emit(estado, f"Inicio previsto    {self.turno:%H:%M}\n\nEntrada    {entrada}\n\nSalida    {salida}")

    def elegir(self, categoria):
        self.categoria.emit(categoria)
        self.error.emit("")
        self.navegar("formulario")

    def revisar(self, datos):
        texto = datos["descripcion"].strip()
        if not texto:
            self.error.emit("Escribe una descripción para continuar.")
            return
        self.error.emit("")
        self.borrador = dict(datos, descripcion=texto, autor=self.id)
        self.revision.emit(datos["tipo"] + "   ·   " + datos["etapa"], texto)
        self.navegar("revision")

    def confirmar(self):
        self.reporte_confirmado.emit(self.borrador.copy())
        self.borrador = {}
        self.limpiar.emit()
        self.navegar("menu")
        self.aviso.emit("Reporte simulado. No se envió a ningún destinatario.")

    def abrir_voz(self):
        self.navegar("voz")

    def alternar(self):
        if self.timer.isActive():
            self.timer.stop()
            self.ejemplo.emit("Falta una baranda en el segundo piso, junto a la escalera.")
        else:
            self.segundos = 0
            self.reiniciar_voz.emit()
            self.grabando.emit()
            self.timer.start(1000)

    def tick(self):
        self.segundos += 1
        self.contador.emit(f"{self.segundos // 60:02}:{self.segundos % 60:02}")
        if self.segundos >= 60:
            self.alternar()

    def validar_voz(self, texto):
        self.habilitar.emit(bool(texto.strip()))

    def usar_voz(self, texto):
        self.transcripcion.emit(texto.strip())
        self.navegar("categorias")
        self.aviso.emit("Texto añadido. Elige la categoría para revisarlo.")

    def mensaje(self, msg):
        if self.actual != "inicio":
            self.aviso.emit(f'De {msg["origen"]}: {msg["cuerpo"][:120]}')
