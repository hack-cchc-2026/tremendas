import sys, tempfile, time, socket
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from agentes.lanzar import Cliente,VENTANAS,QApplication,Inicio,Acceso
from servidor import almacen,usuarios
from servidor.main import Bus,Manejador
import comun.cliente as transporte
app=QApplication([])
def esperar(f):
    for _ in range(500):
        app.processEvents()
        if f():return
        time.sleep(.01)
    raise AssertionError("Tiempo agotado")
with tempfile.TemporaryDirectory() as tmp, socket.socket() as s:
    almacen.RUTA=Path(tmp)/'test.db'
    bus=Bus()
    s.bind(('127.0.0.1',0))
    s.listen()
    transporte.PUERTO=s.getsockname()[1]
    s.settimeout(4)
    c=Cliente('F')
    v=VENTANAS['F']('F',c)
    acceso=Acceso('F')
    login=Inicio('F')
    login.ingresar.connect(acceso.ingresar)
    login.guardar.connect(acceso.guardar)
    acceso.solicitar.connect(c.enviar)
    acceso.error.connect(login.estado.setText)
    acceso.cambiar.connect(login.mostrar_cambio)
    acceso.aceptado.connect(v.show)
    c.senal_acceso.connect(acceso.respuesta)
    try:
        c.start()
        Manejador(s.accept()[0],bus).start()
        login.bloquear(False)
        login.clave.setText("1234")
        login.entrar.click()
        esperar(lambda:login.pila.currentIndex()==1)
        assert not bus.conex and not v.isVisible()
        login.nueva.setText("prueba-local-789")
        login.confirmar.click()
        assert login.estado.text()
        login.repetir.setText(login.nueva.text())
        login.confirmar.click()
        esperar(v.isVisible)
        v.rol.setCurrentIndex(0)
        v.correo.setText("ejemplo@test.invalid")
        v.ident.setText("lu")
        v.boton.click()
        esperar(lambda:"creada" in v.estado.text())
        print('OK alta desde F')
        for autor,correo,ident in [('E1','otro@test.invalid','E2'),('F','ejemplo@test.invalid','E2'),('F','otro@test.invalid','LU')]:
            try:usuarios.crear(autor,dict(rol="E",correo=correo,identificador=ident))
            except ValueError:continue
            raise AssertionError(autor)
        assert not usuarios.autenticar("lu","1234")
        assert usuarios.autenticar("lu","1234","ejemplo-local-456")
        Bus()
        assert usuarios.autenticar("LU","ejemplo-local-456") == "A"
        try:usuarios.autenticar("lu","1234")
        except ValueError:pass
        else:raise AssertionError()
        print("OK permisos, duplicados, cambio y reingreso")
    finally:
        c.desconectar()
        c.wait()
