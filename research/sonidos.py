"""Vincula activaciones de efectos AD con escenas y objetos de la copia local."""
from pathlib import Path
import csv,json,re,sys

base=Path(__file__).resolve().parent
root=base.parent
events={
    (10,'SC_0025'):{2:'Abrir una puerta o un armario'},
    (10,'SC_0026'):{3:'Cerrar una puerta o un armario'},
    (30,'LS_0201'):{7:'Giro de la caja fuerte'},
    (30,'LS_0202'):{5:'Reinicio de la combinación',6:'Apertura de la caja'},
    (30,'LS_0207'):{21:'Campanilla del tendero'},
    (41,'LS_0201'):{67:'Ambiente intermitente de la cocina'},
    (41,'LS_0202'):{69:'Tablón bajo la gaviota'},
    (41,'LS_0212'):{70:'Fases del vuelo de la gaviota'},
    (41,'LS_0215'):{48:'Vertido de grog del barril en una jarra o en el jarrón'},
    (31,'SC_0067'):{47:'Apertura de las celdas'},
    (48,'LS_0203'):{10:'Deslizamiento por el cable',12:'Llegada al otro extremo'},
    (37,'LS_0201'):{4:'Mecanismo de la jaula',7:'Palanca',6:'Puerta de la jaula'},
    (58,'LS_0205'):{35:'Movimiento del cartel',36:'Giro del cartel'},
    (58,'LS_0203'):{37:'Fin del giro'},
    (58,'LS_0204'):{37:'Fin del giro inverso'},
    (14,'OC_0176'):{31:'Ingrediente en la olla'},
    (14,'SC_0105'):{28:'Nube en la cocina'},
    (25,'SC_0107'):{22:'Búsqueda con la cabeza del navegante'},
}
with (base/'cobertura.csv').open(encoding='utf8') as file:
    rows={(int(r['sala_de_archivo']),r['bloque']):r for r in csv.DictReader(file)}
linked=set()
triggers=[]
for key,entries in events.items():
    text=(root/rows[key]['origen']).read_text('latin1')
    for effect,description in entries.items():
        starts=re.findall(rf'^([\dA-F]+): startSound\({effect}\);',text,re.M)
        stops=re.findall(rf'^([\dA-F]+): stopSound\({effect}\);',text,re.M)
        assert starts,(key,effect)
        asset=f'assets/sounds/{effect:04d}.json'
        data=json.loads((root/asset).read_text('utf8'))
        assert data['voices']
        linked.add(effect)
        triggers.append(dict(sala=key[0],bloque=key[1],accion=description,recurso=asset,
                             inicios=starts,paradas_locales=stops))
used={int(s) for s in re.findall(r'sounds::effect(\d+)',(root/'game/rooms/costa.hpp').read_text('utf8'))}
assert used==linked,(used-linked,linked-used)
report=base/'sonidos.json'
encoded=json.dumps(triggers,ensure_ascii=False,indent=2)+'\n'
if '--check' in sys.argv:assert report.read_text('utf8')==encoded
else:report.write_text(encoded,encoding='utf8')
print(len(linked),'efectos referenciados en',len(events),'bloques de',len({r for r,b in events}),'salas')
