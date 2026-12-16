"""Importador offline y comprobación reversible de los efectos AD de esta edición."""
from pathlib import Path
import json, struct, sys
from indice_audio import resources,ad
from collections import Counter

root=Path(__file__).resolve().parents[1]
fields=('characteristics','level','attackDecay','sustainRelease','wave')

def source(path):
    data=path.read_bytes()
    start=6+struct.unpack_from('<I',data,6)[0]
    length,kind=struct.unpack_from('<I2s',data,start)
    if kind!=b'AD' or length<9 or start+length>len(data):
        raise ValueError(path)
    return data[start+6:start+length]

def unpack_change(values):
    flags,a,b,c,d=values
    return dict(enabled=bool(flags&128),randomHold=bool(flags&64),timed=bool(flags&32),
                repeat=bool(flags&8),retrigger=bool(flags&16),target=flags&7,
                first=dict(time=a>>4,value=a&15),second=dict(time=b>>4,value=b&15),
                hold=c>>4,release=c&15,durationHigh=d>>4,durationLow=d&15)

def pack_change(change):
    def pair(hi,lo):
        if not (0<=hi<16 and 0<=lo<16):raise ValueError('Nibbles fuera de rango')
        return (hi<<4)|lo
    if not 0<=change['target']<8:raise ValueError('Destino')
    flags=(128*change['enabled']+64*change['randomHold']+32*change['timed']+
           8*change['repeat']+16*change['retrigger']+change['target'])
    return [flags,*(pair(change[key]['time'],change[key]['value']) for key in ('first','second')),
            pair(change['hold'],change['release']),pair(change['durationHigh'],change['durationLow'])]

def decode(data):
    # El controlador asigna tres voces a cada grupo y compara la prioridad.
    if len(data)<3 or data[2]!=1:raise ValueError('Cabecera')
    result={'priority':data[0],'group':data[1],'voices':[]}
    i=2
    while i<len(data):
        voice={'segments':[],'loop':False}
        result['voices'].append(voice)
        while data[i:i+1]==b'\x01':
            patch=data[i+1:i+15]
            if len(patch)!=14:raise ValueError('Instrumento truncado')
            segment={'pitch':list(patch[:2]),'feedback':patch[2],
                     'modulator':dict(zip(fields,patch[3:8])),
                     'carrier':dict(zip(fields,patch[8:13])),
                     'extra':patch[13],'changes':[]}
            i+=15
            while data[i:i+1]==b'\x02':
                values=data[i+1:i+11]
                if len(values)!=10:raise ValueError('Cambio truncado')
                segment['changes'].append([unpack_change(values[:5]),unpack_change(values[5:])])
                i+=11
            if not segment['changes']:raise ValueError('Instrumento sin cambio')
            voice['segments'].append(segment)
        if not voice['segments']:raise ValueError('Voz vacía')
        if data[i:i+1]==b'\x80':
            voice['loop']=True
            i+=1
        if data[i:]==b'\xff':return result
        if data[i:i+1]!=b'\xfe':raise ValueError(f'Separador en {i}')
        i+=1
    raise ValueError('Falta el final')

def encode(effect):
    out=bytearray([effect['priority'],effect['group']])
    for n,voice in enumerate(effect['voices']):
        if n:out.append(254)
        for seg in voice['segments']:
            if len(seg['pitch'])!=2:raise ValueError('Altura')
            out.extend([1,*seg['pitch'],seg['feedback']])
            for op in ('modulator','carrier'):
                out.extend(seg[op][key] for key in fields)
            out.append(seg['extra'])
            for mod in seg['changes']:
                if len(mod)!=2:raise ValueError('Cambio')
                out.extend([2,*pack_change(mod[0]),*pack_change(mod[1])])
        if voice['loop']:out.append(128)
    out.append(255)
    return bytes(out)

def check(write=False):
    target=root/'assets/sounds'
    if write:target.mkdir(exist_ok=True)
    found=set()
    counts=Counter()
    for sound,raw in resources().items():
        if raw[4:6]!=b'SO':continue
        data=ad(raw)
        if data[2]==128:continue
        output=target/f'{sound:04d}.json'
        if output in found:raise ValueError(output)
        found.add(output)
        effect=decode(data)
        if encode(effect)!=data:raise ValueError(output)
        if write and not output.exists():
            output.write_text(json.dumps(effect,indent=2)+'\n',encoding='utf8')
        if encode(json.loads(output.read_text('utf8')))!=data:raise ValueError(output)
        counts['efectos']+=1
        for voice in effect['voices']:
            counts['voces']+=1
            counts['segmentos']+=len(voice['segments'])
            counts['cambios']+=sum(len(s['changes']) for s in voice['segments'])
    assert len(found)==70 and found==set(target.glob('*.json'))
    print(dict(counts))
if __name__=='__main__':check('--import' in sys.argv)
