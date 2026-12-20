import sys
from pathlib import Path
exec(Path('prueba_campo.py').read_text(encoding='utf8').split("path=Path(")[0])
for i,path in enumerate(Path('..').glob('Demo_camion*.png')):
    r=send(path.read_bytes())
    campo.POOL.submit(lambda:None).result()
    data=state(r)
    print(path.name,data['material'],data['alert'],flush=True)
    assert data['alert'] and '192 ter' in data['message']
    parent=data['fid']
assert i==1
def panel():
    return b.get('/terreno?p=1').get_data(as_text=True)
assert 'Pendiente' in panel()
def assign(fid,action):
    return post(a,'/bandeja/1',fid=fid,action=action,task='Mostrar el borde trasero',due='2026-12-31')
assert assign(parent,'assign').status_code==200
assert 'Mostrar el borde trasero' in panel()
with patch('campo.visual',return_value=('Cubierta visible','Sin identificar','')),patch('equipo.classify',return_value=('',False)):
    for color in ('green','red'):
        buf=io.BytesIO()
        Image.new('RGB',(81,82),color).save(buf,'JPEG')
        r=send(buf.getvalue(),str(parent))
        campo.POOL.submit(lambda:None).result()
        fid=state(r)['fid']
        assert 'En revisión' in panel()
        if color=='green':
            assert assign(fid,'return').status_code==200
            assert 'En revisión' not in panel()
            assert post(a,'/bandeja/1',fid=fid,action='close',reason='vieja').status_code==409
    assert post(a,'/bandeja/1',fid=fid,action='close',reason='Validada').status_code==200
    assert 'Resuelta' in panel()
print('OK')
