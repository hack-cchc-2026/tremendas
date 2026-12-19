import tempfile
import unittest
from pathlib import Path
from servidor import rcd


class RCDTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.original = rcd.RUTA
        rcd.RUTA = Path(self.tmp.name) / "test.db"

    def tearDown(self):
        rcd.RUTA = self.original
        self.tmp.cleanup()

    def test_flujo(self):
        conf = rcd.gestionar("A",dict(tipo="RCD",accion="configurar",comuna="Santiago",tipo_edificacion="Altura",
            superficie=1000,aplica="Exigida",plan="",municipal="Aplica",permiso=""))
        self.assertEqual(conf["resumen"]["estimado"],260)
        self.assertTrue(any("plan" in a for a in conf["resumen"]["alertas"]))
        lote = rcd.gestionar("E1",dict(accion="registrar",etapa="B1",material="Hormigón",
                                      clase=rcd.CLASES[0],volumen=10,masa_kg=12001))
        ident = lote["filas"][0]["id"]
        self.assertEqual(rcd.gestionar("E2",{})["filas"],[])
        self.assertTrue(any("RETC" in a for a in rcd.gestionar("A",{})["resumen"]["alertas"]))
        with self.assertRaises(ValueError):
            rcd.gestionar("D",dict(accion="revisar",id=ident,clase=rcd.CLASES[0],masa_kg=12001,
                                  destino=rcd.DESTINOS[3]))
        r=rcd.gestionar("D",dict(accion="revisar",id=ident,clase=rcd.CLASES[0],masa_kg=12001,
                                  destino=rcd.DESTINOS[2],gestor="Gestor demo",
                                  autorizacion="DEMO",comprobante="Folio demo"))
        self.assertEqual(r["resumen"]["valorizado_m3"],10)
        rcd.gestionar("C",dict(accion="costear",id=ident,costo_clp=35000,justificacion="Retiro"))
        self.assertEqual(rcd.gestionar("A",{})["resumen"]["costo_clp"],35000)
        self.assertNotIn("costo_clp",rcd.gestionar("E1",{})["filas"][0])
        with self.assertRaises(ValueError):
            rcd.gestionar("E1",dict(accion="costear",id=ident,costo_clp=1,justificacion="x"))

    def test_configuracion_con_mensaje_tcp(self):
        solicitud = dict(tipo="RCD", accion="configurar", comuna="Santiago",
                         tipo_edificacion="Extensión", superficie=1000,
                         aplica="No exigida", plan="", municipal="No aplica", permiso="")
        r = rcd.gestionar("A", solicitud)
        self.assertEqual(r["tipo"], "RCD")
        self.assertEqual(r["config"]["tipo"], "Extensión")
        self.assertEqual(r["resumen"]["estimado"], 210)
        self.assertEqual(rcd.gestionar("A", {"tipo": "RCD"})["config"]["tipo"], "Extensión")
        with self.assertRaises(ValueError):
            rcd.gestionar("B1", solicitud)

    def test_umbral_y_masa_pendiente(self):
        rcd.gestionar("B1",dict(accion="registrar",material="Madera",clase=rcd.CLASES[0],volumen=2,masa_kg=12000))
        a=rcd.gestionar("A",{})["resumen"]["alertas"]
        self.assertFalse(any("RETC" in x for x in a))
        rcd.gestionar("B1",dict(accion="registrar",material="Desconocido",clase="Por clasificar",volumen=2))
        self.assertTrue(any("incompletos" in x for x in rcd.gestionar("D",{})["resumen"]["alertas"]))
        rcd.gestionar("D",dict(accion="registrar",etapa="B1",material="Residuo clasificado",
                              clase="Tóxico agudo",volumen=.1,masa_kg=13))
        self.assertTrue(any("DS 148" in x for x in rcd.gestionar("A",{})["resumen"]["alertas"]))


if __name__ == "__main__":
    unittest.main()
