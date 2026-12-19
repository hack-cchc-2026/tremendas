from pathlib import Path
import sys, time, socket, tempfile
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agentes.lanzar import QApplication, Cliente, VENTANAS
from servidor import almacen, usuarios
from servidor.main import Bus, Manejador
import comun.cliente as transporte
app=QApplication([])
def esperar(condicion):
    for _ in range(400):
        app.processEvents()
        if condicion():return
        time.sleep(.01)
    raise AssertionError('Tiempo agotado')
clientes=[]
with tempfile.TemporaryDirectory() as tmp, socket.socket() as s:
    almacen.RUTA=Path(tmp)/'pruebas.db'
    bus=Bus()
    s.bind(('127.0.0.1',0))
    s.listen()
    transporte.PUERTO=s.getsockname()[1]
    s.settimeout(4)
    ventanas=[]
    try:
        for ident in ('A','B1','C','D','E1'):
            usuarios.crear("F",dict(rol=ident[0],correo=ident+"@test.invalid",identificador=ident))
            c=Cliente(ident)
            v=VENTANAS[ident[0]](ident,c)
            ventanas.append(v)
            clientes.append(c)
            v.show()
            c.start()
            Manejador(s.accept()[0],bus).start()
            c.enviar(dict(tipo="REGISTRO",origen=ident,clave="1234",nueva="Prueba-local-567"))
            esperar(lambda: ident in bus.conex)
        a,b,c,d,e=ventanas
        print("OK inicio y registro")
        esperar(lambda:b.b_plan.isEnabled() and a.b_plan.isEnabled())
        a.b_plan.click()
        b.avance.setValue(41)
        esperar(lambda:a.planificacion.tabla.item(0,3).text()=='41.0 %')
        b.b_plan.click()
        p=b.planificacion
        p.fila('Muros',50)
        p.fila('Piso',80)
        p.guardar()
        esperar(lambda:a.planificacion.tabla.item(0,3).text()=='65.0 %' and b.pila.currentWidget()==b.panel)
        print('OK Gantt y metas')
        c.presupuesto.setValue(100)
        c.gasto.setValue(115)
        assert 'Exceso' in c.saldo.text() and '#b23920' in c.saldo.styleSheet()
        c.fase.setValue(2)
        assert c.gasto.value()==0
        c.fase.setValue(1)
        assert c.gasto.value()==115
        c.combo.setCurrentText('A')
        c.b_enviar.click()
        esperar(lambda:'Exceso' in a.informes['C'].text())
        clientes[-1].enviar_senal('D','B2 · riesgo')
        esperar(lambda:d.fase.value()==2)
        print('OK costos, color y seguridad')
        for v in (b,c,d):
            v.b_informes.click()
            assert v.informes.texto.toPlainText()
            v.informes.guardar.click()
            esperar(lambda:v.informes.lista.count()==1)
            assert v.informes.detalle.toPlainText()
            v.volver.click()
        print('OK informes en SQLite')
        w=e.vistas
        for tipo in ('entrada','salida'):
            getattr(w['menu'],tipo).click()
            w[tipo].confirmar.emit(tipo)
            assert e.pila.currentWidget()==w['asistencia']
            e.volver.click()
        w['menu'].navegar.emit('voz')
        w['voz'].accion.click()
        w['voz'].accion.click()
        w['voz'].siguiente.click()
        w['categorias'].elegir.emit("Riesgo")
        w['formulario'].preparar()
        assert e.pila.currentWidget()==w['revision']
        w['revision'].confirmar.emit()
        assert e.pila.currentWidget()==w['menu']
        print("OK asistencia, voz y reporte local")
    finally:
        for cli in clientes:
            cli.desconectar()
            cli.wait(1500)
        for v in ventanas:v.close()
print('VALIDADO')
