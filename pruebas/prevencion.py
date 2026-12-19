"""Consulta persistente por obra, controles de acceso y datos demo."""
import tempfile,sqlite3,json
from pathlib import Path
from servidor import almacen,plan,prevencion
from demo_escenarios import sembrar

def main():
    anterior=almacen.RUTA
    try:
        with tempfile.TemporaryDirectory() as tmp:
            almacen.RUTA=Path(tmp)/"demo.db"
            plan.iniciar()
            with sqlite3.connect(almacen.RUTA) as db:
                sembrar(db)
            a=prevencion.consultar("A",2)
            assert len(a["filas"])==5
            assert all(x["etapa"] in {"B6","B7","B8","B10"} for x in a["filas"])
            assert all(x["fuente"].startswith("Demo") for x in a["filas"])
            assert not any("descripcion" in x for x in a["filas"])
            for ident in ("D","B1","E1","C"):
                try:prevencion.consultar(ident,2)
                except ValueError:pass
                else:raise AssertionError("Acceso indebido")
            plan.registrar_objeto("D","C",dict(tipo="EvaluacionSeguridad",etapa="B7",gravedad="Grave",costo_estimado=4))
            assert len(prevencion.consultar("A",2)["filas"])==5
            plan.registrar_objeto("D","A",dict(tipo="EvaluacionSeguridad",etapa="B7",gravedad="Grave",costo_estimado=7,descripcion="Dato privado"))
            b=prevencion.consultar("A",2)
            assert len(b["filas"])==6 and b["filas"][0]["costo"]==7
            assert "Dato privado" not in json.dumps(b)
            assert len(prevencion.consultar("A",1)["filas"])==2
    finally:
        almacen.RUTA=anterior
    print("OK: persistencia, filtro por obra, origen,destino, privacidad y permisos")
if __name__=="__main__":
    main()
