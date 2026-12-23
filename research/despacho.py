"""Verifica las acciones automáticas de la primera entrada en el despacho."""
from pathlib import Path
import json,re,sys

root=Path(__file__).resolve().parents[1]
folder=next((root/'src/salas').rglob('LF_0053/RO'))
texts=json.loads((root/'research/textos.json').read_text('utf8'))
def read(number):
    return (folder/f'LS_{number:04}.sc').read_text('latin1')
def name(number):
    return texts[f'053:ON#{number:04}'][0][0].rstrip('@')
def verify(number,*patterns):
    s=read(number)
    for pattern in patterns:
        assert pattern in s,(number,pattern)

verify(218,'Var[107] = Local[0]','Var[108] = Local[1]','Var[110] = Local[2]',
       'Var[109] = Local[3]','VerbOps(100,[Color(11)])','delay(30)')
verify(220,'panCameraTo(Local[0])','WaitForCamera()')
verify(204,'pickupObject(890)')
verify(214,'putActor(VAR_EGO,540,28)','startScript(26,[634])')
verify(210,'goto 042B','unless (VAR_OVERRIDE) goto 04C8','startScript(214,[])',
       'setOwnerOf(630,14)','setOwnerOf(928,0)','setBoxFlags(15,128)')
verbs={1:'abrir',6:'empujar',7:'tirar',8:'usar',9:'mirar',11:'coger',60:'hipnotizar'}
steps=[]
names={}
for line in read(210).splitlines():
    rename=re.search(r'setObjectName\((\d+),"([^"]+)"\)',line)
    if rename:
        names[int(rename[1])]=rename[2]
    action=re.search(r'startScript\(218,\[([\d,]+)\]',line)
    if action:
        verb,target,*pair=map(int,action[1].split(','))
        step=dict(origen=line[:4],verbo=verbs[verb],objeto=names.get(target,name(target)))
        if pair:
            connector,other=pair
            step['enlace']=connector
            step['destino']=names.get(other,name(other))
        steps.append(step)
assert len(steps)==17
assert [x['destino'] for x in steps if x['objeto']==name(889) and x['verbo']=='usar']==[
    'ardilla','otra ardilla','horda de ardillas','hombrecillo raro']
camera=[int(x) for x in re.findall(r'startScript\(220,\[(\d+)\]',read(210))]
assert camera==[240,290,360,440,480]
data=dict(acciones=steps,camara=camera,inventario=[name(x) for x in (892,890,891,889)],
          salida=texts['053:LS#0214'][0])
out=root/'research/despacho.json'
if '--check' in sys.argv:
    assert data==json.loads(out.read_text('utf8'))
else:
    with out.open('x',encoding='utf8') as file:
        json.dump(data,file,ensure_ascii=False,indent=2)
        file.write('\n')
if '--comparar' in sys.argv:
    # Comparación opcional. Editar las frases del juego no invalida el informe de extracción.
    lines=json.loads((root/'game/dialogues/despacho.json').read_text('utf8'))
    source=(root/'game/cinematics/despacho.hpp').read_text('utf8')
    code=source.split('int index=',1)[0]
    commands=re.findall(r'[{]Order,[0-9]+,"([A-Za-z]+)"',code)
    # La orden del botón se compone al mismo tiempo que la primera protesta.
    assert 'std::string_view(cue.text)=="red"' in source and 'buttonOrder=true' in source
    assert 'if(buttonOrder)order.draw(screen,foyer::script.at("button"))' in source
    assert commands[0]=='hypnotize'
    commands.insert(1,'button')
    assert commands[7:9]==['walkBooks','takeBook']
    assert lines['walkBooks']==['Ir a',name(631)]
    assert lines['takeBook']==['Coger',name(890)]
    for key,action in zip(commands[:7]+commands[9:],steps,strict=True):
        expected=[action['verbo'].capitalize(),action['objeto']]
        if 'destino' in action:
            expected.append({130:'con ',131:'en '}[action['enlace']]+action['destino'])
        assert lines[key]==expected,(key,expected,lines[key])
    # La orden expresa el centro. El borde de la cámara se alinea a franjas de ocho.
    edges=[int(x) for x in re.findall(r'[{]Pan,[0-9]+,"",([0-9]+)',code)]
    assert edges==[(center-160)//8*8 for center in camera], (edges,camera)
    assert lines['exit']==data['salida'] and lines['items']==data['inventario']
    for key,index in [('red',1),('description',2),('stuck',4),('moo',6),
                      ('nuts',7),('beautiful',11),('closed',13),('oops',14)]:
        assert lines[key]==texts['053:LS#0210'][index],key
    for key,block in [('fester','LS#0216'),('returnVase','LS#0206'),('need','LS#0204'),
                      ('mad','LS#0213'),('file','OC#0886'),('toolUse','OC#0892'),
                      ('manualLook','OC#0890'),('lipsLook','OC#0891'),('sprayLook','OC#0889')]:
        assert lines[key]==texts['053:'+block][0],key
    assert lines['toolLook']==texts['053:OC#0892'][1]
    print('Coinciden las órdenes, las posiciones de cámara, el inventario y los textos de la secuencia.')
print(len(steps),'acciones automáticas y',len(camera),'destinos de cámara')
