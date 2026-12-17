"""Vincula activaciones de efectos AD con escenas y objetos de la copia local."""
from pathlib import Path
import csv,json,re,sys

base=Path(__file__).resolve().parent
root=base.parent
events={
    (10,'SC_0025'):{2:'Abrir una puerta o un armario'},
    (10,'SC_0026'):{3:'Cerrar una puerta o un armario'},
    (11,'LS_0200'):{44:'Antes y después de LS 202',45:'Lanzamiento de la roca',43:'Primer impacto con ajuste 4'},
    (11,'LS_0207'):{43:'Primer impacto en el barco',46:'Impacto posterior'},
    (15,'SC_0044'):{32:'Inicio de la explosión hasta el cambio de plano',42:'Explosión en la presa'},
    (19,'LS_0251'):{30:'Mecha encendida',29:'Disparo del cañón'},
    (30,'LS_0201'):{7:'Giro de la caja fuerte'},
    (30,'LS_0202'):{5:'Reinicio de la combinación',6:'Apertura de la caja'},
    (30,'LS_0207'):{21:'Campanilla del tendero'},
    (41,'LS_0201'):{67:'Ambiente intermitente de la cocina'},
    (41,'LS_0202'):{69:'Tablón bajo la gaviota'},
    (41,'LS_0212'):{70:'Fases del vuelo de la gaviota'},
    (41,'LS_0215'):{48:'Vertido de grog del barril en una jarra o en el jarrón'},
    (31,'SC_0067'):{47:'Corrosión de las cerraduras',2:'Apertura de la celda de la rata'},
    (48,'LS_0203'):{10:'Deslizamiento por el cable',12:'Llegada al otro extremo'},
    (48,'LS_0204'):{9:'Pasos de la subida al poste'},
    (53,'LS_0203'):{34:'Impacto durante el primer robo del despacho'},
    (53,'LS_0208'):{11:'Preludio del efecto 34 en la variante 6 del despacho'},
    (53,'LS_0210'):{34:'Sacudida al pulsar el botón rojo'},
    (53,'LS_0215'):{34:'Rotura de la ventana al escapar con el ídolo'},
    (37,'LS_0201'):{4:'Mecanismo de la jaula',7:'Palanca',6:'Puerta de la jaula'},
    (58,'LS_0205'):{35:'Movimiento del cartel',36:'Giro del cartel'},
    (58,'LS_0203'):{37:'Fin del giro'},
    (58,'LS_0204'):{37:'Fin del giro inverso'},
    (14,'OC_0176'):{31:'Ingrediente en la olla'},
    (14,'SC_0105'):{28:'Nube en la cocina'},
    (25,'SC_0107'):{22:'Búsqueda con la cabeza del navegante'},
    (61,'SC_0061'):{2:'Apertura de 722 tras conversar con Carla',3:'Cierre de 722 tras la conversación'},
    (61,'SC_0136'):{2:'Apertura de 722 tras mostrar la carta',3:'Cierre de 722 tras la entrega directa'},
    (78,'SC_0134'):{20:'Explosión sobre el mapa y primera explosión del cielo',
                    17:'Segunda explosión del cielo',19:'Tercera explosión del cielo'},
    (78,'SC_0159'):{n:'Fuego artificial visible o fuera de plano' for n in range(17,21)},
}
with (base/'cobertura.csv').open(encoding='utf8') as file:
    rows={(int(r['sala_de_archivo']),r['bloque']):r for r in csv.DictReader(file)}

def source(key):
    return (root/rows[key]['origen']).read_text('latin1')

# LS 208 elige un efecto en Local[2]. La variante 6 toca además el 11 directamente.
office=(53,'LS_0208')
script=source(office)
variants={}
branch=None
for line in script.splitlines():
    test=re.search(r'unless \(Local\[0\] == (\d+)\)',line)
    if test:branch=int(test[1])
    value=re.match(r'([\dA-F]+): Local\[2\] = (\d+);',line)
    if value:
        assert branch is not None and branch not in variants
        variants[branch]=(int(value[2]),value[1])
assert sorted(variants)==list(range(9))
assert [variants[i][0] for i in range(9)]==[24,25,13,8,33,34,34,26,27]
assert 'unless (Local[0] > 6)' in script
for effect,_ in variants.values():
    events[office][effect]='Ruido aleatorio del despacho'
cleanup=source((53,'LS_0209'))

spark=json.loads((root/'assets/animations/0113.json').read_bytes())['actions']
for pose in range(6,10):
    for direction in (0,1):
        sequence=spark[str(pose*4+direction)]['0']['frames']
        assert sequence.count('control120')==(0 if pose==6 else 1)
        if pose!=6:assert sequence[:2]==['counter','control120']

linked=set()
triggers=[]
for key,entries in events.items():
    text=source(key)
    for effect,description in entries.items():
        details={}
        operand=str(effect)
        if key==office and effect!=11:
            operand=r'Local\[2\]'
            details['asignaciones']=[dict(variante=i,origen=addr) for i,(sound,addr) in variants.items() if sound==effect]
        if key==(78,'SC_0159'):
            operand=r'Local\[4\]'
            assert '0050: Exprmode Local[4] = (17 + <VAR_RESULT = getRandomNr(3)>)' in text
            assert '005D: ActorOps(12,[Sound(Local[4])])' in text
            details.update(asignacion='005D',traje=113,poses=[7,8,9],capa=0,control=120,
                           inicio_directo='solo fuera de plano')
        starts=re.findall(rf'^([\dA-F]+): startSound\({operand}\);',text,re.M)
        stops=re.findall(rf'^([\dA-F]+): stopSound\({operand}\);',text,re.M)
        if key==office:
            if effect not in (26,27):stops=[]
            else:assert stops
            if effect in (11,26,27):
                details['paradas_LS_0209']=re.findall(rf'^([\dA-F]+): stopSound\({effect}\);',cleanup,re.M)
                assert details['paradas_LS_0209']
        if key==(31,'SC_0067') and effect==47:
            assert starts==['0135','037A'] and stops==['0146','038B']
            for start,stop in zip(starts,stops):
                first,last=int(start,16),int(stop,16)
                for pos in (*range(first-5,first),*range(first+2,last)):
                    assert f'{pos:04X}: breakHere();' in text
                assert last-first-2==15
            details.update(cesiones_antes=5,cesiones_durante=15)
        if key==(78,'SC_0134'):
            addr,pose={20:('010B',7),17:('0139',9),19:('0155',8)}[effect]
            assert re.search(rf'^{addr}: ActorOps\(12,.*Sound\({effect}\)',text,re.M)
            assert f'animateCostume(12,{pose})' in text
            assert starts==(['0095'] if effect==20 else [])
            details.update(asignacion=addr,traje=113,pose=pose,capa=0,control=120)
        elif key==(48,'LS_0204') and effect==9:
            # El evento procede del traje. ActorOps solo asigna el recurso al actor.
            assert not starts and '0061: ActorOps(VAR_EGO,[Costume(35),Sound(9)])' in text
            animation=json.loads((root/'assets/animations/0035.json').read_text('utf8'))
            frames=animation['actions']['27']['3']['frames']
            steps=[]
            visible=0
            for frame in frames:
                if frame=='control120':steps.append(visible+1)
                elif isinstance(frame,int):visible+=1
            assert steps==[3,7] and visible==8
            details.update(asignacion='0061',traje=35,pose=6,capa=3,control=120,
                           fotogramas_por_tramo=steps,tramos=3)
        else:
            assert starts,(key,effect)
        asset=f'assets/sounds/{effect:04d}.json'
        data=json.loads((root/asset).read_text('utf8'))
        assert data['voices']
        linked.add(effect)
        triggers.append(dict(sala=key[0],bloque=key[1],accion=description,recurso=asset,
                             inicios=starts,paradas_locales=stops,**details))
sources=('game/rooms/costa.hpp','game/rooms/carla.hpp','game/rooms/carcel.hpp','game/cinematics/ruidos.hpp','game/cinematics/despacho.hpp','game/cinematics/idolo.hpp','game/cinematics/fuegos.hpp')
used={int(s) for path in sources for s in re.findall(r'sounds::effect(\d+)',(root/path).read_text('utf8'))}
assert used==linked,(used-linked,linked-used)
report=base/'sonidos.json'
encoded=json.dumps(triggers,ensure_ascii=False,indent=2)+'\n'
if '--check' in sys.argv:assert report.read_text('utf8')==encoded
else:report.write_text(encoded,encoding='utf8')
print(len(linked),'efectos referenciados en',len(events),'bloques de',len({r for r,b in events}),'salas')
