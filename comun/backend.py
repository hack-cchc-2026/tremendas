from PyQt6.QtCore import QObject, pyqtSignal
from comun.permisos import puede


class Backend(QObject):
    navegar = pyqtSignal(str)
    aviso = pyqtSignal(str)
    registrar = pyqtSignal(str)
    conexion = pyqtSignal(list, str, bool)
    enviar = pyqtSignal(str, str, dict)
    limpiar = pyqtSignal()
    solicitar = pyqtSignal(dict)

    def __init__(self, ident):
        super().__init__()
        self.id = ident
        self.destinos = []

    def iniciar(self):
        self.volver()

    def volver(self):
        self.navegar.emit("panel")

    def conectados(self, lista):
        self.destinos = [x for x in lista if puede(self.id, x)]
        estado = "Conectados: " + ", ".join(lista)
        if not self.destinos:
            estado = "En línea · Esperando destinatarios disponibles"
        self.conexion.emit(self.destinos, estado, True)

    def desconectado(self):
        self.destinos = []
        self.volver()
        self.conexion.emit([], "Sin conexión · Revisa el servidor y vuelve a abrir la ventana", False)

    def mensaje(self, msg):
        texto = f'De {msg["origen"]}: {msg["cuerpo"]}'
        self.registrar.emit(f'[{msg["hora"]}] {texto}')
        self.aviso.emit(texto)

    def comunicar(self, destino, detalle):
        if destino not in self.destinos:
            self.aviso.emit("Selecciona un destinatario disponible.")
            return
        if self.id == "A" and not detalle.strip():
            self.aviso.emit("Escribe una directiva.")
            return
        cuerpo = " · ".join(filter(None, [self.resumen(), detalle.strip()]))
        reporte = self.reporte(cuerpo, destino)
        self.enviar.emit(destino, cuerpo, reporte.datos())
        self.registrar.emit(f"Para {destino}: {cuerpo}")
        self.limpiar.emit()


class BackendInformes(Backend):
    borrador = pyqtSignal(str, str)
    nota = pyqtSignal(str)
    habilitar = pyqtSignal(bool)
    historial = pyqtSignal(list, bool, bool)
    detalle = pyqtSignal(str)
    pestana = pyqtSignal(int)

    def __init__(self, ident):
        super().__init__(ident)
        self.pagina = 0
        self.filas = []

    def abrir_informes(self, texto, observacion):
        self.pestana.emit(0)
        self.preparar(texto, observacion)
        self.navegar.emit("informes")

    def contenido(self):
        return self.resumen()

    def preparar(self, texto, observacion):
        if not texto.strip():
            cuerpo = "\n\n".join(filter(None, [self.contenido(), observacion.strip()]))
            self.borrador.emit(f"{self.titulo} · {self.id}", cuerpo)
        self.nota.emit("El historial se guarda por identificador de agente.")

    def cambiar(self, indice, texto, observacion):
        if indice == 1:
            self.consultar(0)
        else:
            self.preparar(texto, observacion)

    def guardar_informe(self, titulo, texto):
        if not titulo.strip() or not texto.strip() or len(texto.strip()) > 4000:
            self.nota.emit("Completa el título y el contenido (máximo 4000 caracteres).")
            return
        self.habilitar.emit(False)
        self.nota.emit("Guardando…")
        self.solicitar.emit(dict(tipo="GUARDAR_INFORME", titulo=titulo.strip(), contenido=texto.strip()))

    def consultar(self, pagina):
        self.solicitar.emit(dict(tipo="LISTAR_INFORMES", pagina=pagina))

    def anterior(self):
        self.consultar(max(0, self.pagina - 1))

    def siguiente(self):
        self.consultar(self.pagina + 1)

    def recibir_informes(self, msg):
        self.habilitar.emit(True)
        if "error" in msg:
            self.nota.emit(msg["error"])
            return
        self.filas = msg["lista"]
        self.pagina = msg["pagina"]
        self.historial.emit([f'{f["fecha"]} · {f["titulo"]}' for f in self.filas],
                            self.pagina > 0, msg["mas"])
        if msg["guardado"]:
            self.borrador.emit("", "")
            self.pestana.emit(1)
            self.nota.emit("Informe guardado en el servidor.")
        else:
            self.nota.emit(f"Página {self.pagina + 1}" if self.filas else "Aún no hay informes.")

    def ver(self, indice):
        if 0 <= indice < len(self.filas):
            f = self.filas[indice]
            self.detalle.emit(f'{f["titulo"]}\n{f["autor"]} · {f["fecha"]}\n\n{f["contenido"]}')
