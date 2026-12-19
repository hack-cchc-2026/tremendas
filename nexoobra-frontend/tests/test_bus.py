"""Integration smoke test of the desktop message bus, without PyQt or real data."""
import socket
import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from comun import protocolo as proto
from servidor import almacen
from servidor.main import Bus, Manejador


class TestBus(unittest.TestCase):
    def setUp(self):
        self.bus = Bus()
        self.clients = []
        self.threads = []
        self.tmp = tempfile.TemporaryDirectory()
        original = almacen.RUTA
        almacen.RUTA = Path(self.tmp.name) / "test.db"
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(setattr, almacen, "RUTA", original)
        self.addCleanup(self.close_connections)

    def close_connections(self):
        for sock in self.clients:
            sock.close()
        for thread in self.threads:
            thread.join(timeout=2)

    def receive(self, client, expected):
        # Registration broadcasts asynchronous connection updates.
        for _ in range(12):
            msg = proto.recibir(client)
            if msg.get("tipo") == expected:
                return msg
            self.assertEqual(msg.get("tipo"), "CONECTADOS", msg)
        self.fail("Missing response: " + expected)

    def connect(self, ident):
        server, client = socket.socketpair()
        client.settimeout(2)
        self.clients.append(client)
        handler = Manejador(server, self.bus)
        self.threads.append(handler)
        handler.start()
        proto.enviar(client, {"tipo": "REGISTRO", "origen": ident})
        self.receive(client, "OK")
        return client

    def test_worker_prevention_director_and_rejection(self):
        director = self.connect("A")
        prevention = self.connect("D")
        worker = self.connect("E1")
        proto.enviar(worker, {"tipo": "SENAL", "destino": "D",
                              "cuerpo": "Reporte ficticio"})
        incoming = self.receive(prevention, "SENAL")
        self.assertEqual(incoming["origen"], "E1")
        self.assertEqual(incoming["cuerpo"], "Reporte ficticio")
        proto.enviar(worker, {"tipo": "SENAL", "destino": "A", "cuerpo": "no autorizado"})
        self.assertIn("No puedes", self.receive(worker, "ERROR")["cuerpo"])
        proto.enviar(prevention, {"tipo": "SENAL", "destino": "A",
                                  "cuerpo": "Caso ficticio pendiente de revisión"})
        self.assertEqual(self.receive(director, "SENAL")["origen"], "D")

    def test_sqlite_reports_scoped_to_author(self):
        planner = self.connect("B1")
        cost = self.connect("C")
        proto.enviar(planner, {"tipo": "GUARDAR_INFORME",
                               "titulo": "Avance de prueba", "contenido": "Dato ficticio"})
        saved = self.receive(planner, "INFORMES")
        self.assertTrue(saved["guardado"])
        self.assertEqual(saved["lista"][0]["autor"], "B1")
        proto.enviar(cost, {"tipo": "LISTAR_INFORMES"})
        self.assertEqual(self.receive(cost, "INFORMES")["lista"], [])
        proto.enviar(planner, {"tipo": "LISTAR_INFORMES"})
        self.assertEqual(self.receive(planner, "INFORMES")["lista"][0]["titulo"],
                         "Avance de prueba")


if __name__ == "__main__":
    unittest.main()
