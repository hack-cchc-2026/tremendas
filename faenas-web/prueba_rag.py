from unittest.mock import patch
import json
import diagnostico as d
import rag

def simulate(data,caption,rows=[]):
    def model(prompt,photo=None,**kw):
        if photo:return caption
        assert "criterios preventivos recuperados" in prompt
        return json.dumps(dict(problema="Prueba",origen="Art. 999",medida="Verificar",cierre="Pendiente"))
    with patch.object(d.ambiente,"ollama",side_effect=model):
        result=d.analyze(data,rows,b"image")
    assert "999" not in str(result)
    return result
r=simulate({"senal":"cover","nota":"Transporte de escombros en contenedores"},"truck with debris",[dict(source=9,quote="El transporte de escombros debe hacerse cubierto.")])
assert len(r["sources"])==2 and "192 ter" in str(r) and "sección 9" in r["ref"]
assert not simulate({"senal":"none"},"truck with bricks")["sources"]
assert "art. 33" in str(simulate({"senal":"roof"},"drums"))
assert rag.recuperar({"extracto":"Entrega a gestor autorizado"},False)[0]==["gestor"]
assert not rag.recuperar({"extracto":"Acopio de escombros"},False)[0]
print("OK")
