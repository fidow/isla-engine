"""Prueba la API de colores de modo 4 sin escribir en los datos del juego."""
from base64 import b64decode
from hashlib import sha256
from http.client import HTTPConnection
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
from threading import Thread
from unittest.mock import patch

from PIL import Image

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from editor.servidor import server


def check_colors(http,target):
    def request(path,data=None,status=200,origin=http.origin):
        # HTTPConnection conserva los segmentos «..» para que los valide el servidor.
        connection=HTTPConnection(*http.server_address,timeout=10)
        try:
            if data is None:
                connection.request('GET',path)
            else:
                headers={'Origin':origin,'Content-Type':'application/json'}
                connection.request('POST',path,json.dumps(data),headers)
            response=connection.getresponse()
            body=json.loads(response.read())
            assert response.status==status,(path,data,response.status,body.get('error'))
            if status in (400,409,500):assert body['error']
            return body
        finally:
            connection.close()

    rooms=request('/colors')['rooms']
    names={r['id']:r['name'] for r in rooms}
    backgrounds={p.stem for p in (http.assets/'backgrounds').glob('*.png')}
    assert set(names)==backgrounds|{'0215'} and len(names)==len(rooms)
    assert all(isinstance(name,str) and name.strip() for name in names.values())
    assert names['0038']==json.loads((http.rooms/'0038.json').read_bytes())['name']
    expected=json.loads(target.read_bytes())

    def read(room):
        data=request('/colors/'+room)
        assert set(data)=={'id','name','revision','palette','width','height','pixels','pairs','inherited'}
        assert data['id']==room and data['name']==names[room]
        assert data['revision']==sha256(target.read_bytes()).hexdigest()
        assert data['pairs']==expected.get(room,[])
        assert data['inherited']==(expected['0058'] if room=='0215' else [])
        source='0058' if room=='0215' else room
        palette=json.loads((http.assets/f'palettes/{source}.json').read_bytes())
        if room=='0215':palette[196:198]=palette[176:178]
        assert data['palette']==palette
        with Image.open(http.assets/f'backgrounds/{source}.png') as image:
            assert (data['width'],data['height'])==image.size
            assert b64decode(data['pixels'],validate=True)==image.tobytes()
        return data['revision']

    original=target.read_bytes()
    initial=sha256(original).hexdigest()
    for room in names:read(room)
    save='/save-colors'
    valid=dict(id='0038',revision=initial,pairs=[[0,15],[15,0],[0,8]])
    request(save,valid,403,origin='https://example.invalid')
    request(save,dict(valid,path='../otros.json'),400)
    request(save,dict(id='0038',revision=initial),400)
    for bad in ('38','0038.json','9999','../0038','0038/../0058','%2e%2e%2f0038',r'..\0038'):
        request('/colors/'+bad,status=404)
        request(save,dict(valid,id=bad),400)
    for bad in (38,True,None,'００３８'):
        request(save,dict(valid,id=bad),400)
    for bad in (None,{},'03',[[1]],[[1,2,3]],[1,2],[[1,2],[3,2]],
                [[-1,0]],[[0,-1]],[[16,1]],[[1,16]],[[True,2]],[[2,False]],
                [['1',2]],[[2,'1']],[[1.0,2]],[[1,2.0]]):
        request(save,dict(valid,pairs=bad),400)
    assert target.read_bytes()==original

    def update(data):
        before=target.read_bytes()
        result=request(save,data)
        backup=http.backups/f"colores_modo4-{data['revision']}.json"
        assert backup.read_bytes()==before
        expected[data['id']]=data['pairs']
        assert json.loads(target.read_bytes())==expected
        assert result['revision']!=data['revision']
        assert result['revision']==read(data['id'])
        return result['revision']

    revision=update(valid)
    current=target.read_bytes()
    request(save,dict(valid,pairs=[]),409)
    assert target.read_bytes()==current

    # Un fallo al sustituir el archivo no debe truncar ni dejar un temporal.
    files=set(target.parent.iterdir())
    change=dict(id='0058',revision=revision,pairs=[[0,4],[12,7]])
    with patch('os.replace',side_effect=PermissionError):
        request(save,change,500)
    assert target.read_bytes()==current and set(target.parent.iterdir())==files

    revision=update(change)
    read('0215')  # El destino 4 heredado admite una sustitución local.
    revision=update(dict(id='0215',revision=revision,pairs=[[1,4],[3,1]]))
    read('0058')
    revision=update(dict(id='0215',revision=revision,pairs=[]))
    revision=update(dict(id='0058',revision=revision,pairs=[]))
    read('0215')
    update(dict(id='0001',revision=revision,pairs=[[15-i,i] for i in range(16)]))
    read('0038')


with TemporaryDirectory() as name:
    temp=Path(name)
    folder=temp/'game/dialogues'
    folder.mkdir(parents=True)
    target=folder.parent/'colores_modo4.json'
    shutil.copyfile(root/'game'/target.name,target)
    (temp/'game/rooms').mkdir()
    shutil.copyfile(root/'game/rooms/0038.json',temp/'game/rooms/0038.json')
    for subdir in ('backgrounds','palettes'):
        shutil.copytree(root/'assets'/subdir,temp/'assets'/subdir)
    with server(0,folder,temp/'backups') as http:
        thread=Thread(target=http.serve_forever)
        thread.start()
        try:
            check_colors(http,target)
        finally:
            http.shutdown()
            thread.join()
    print('OK colores de modo 4, fondos, herencia de 0215, validación, copias y conflictos')
