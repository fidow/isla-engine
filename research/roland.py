"""Importa la rama RO a eventos editables y MIDI estándar de una pista."""
from indice_audio import root,resources
from musica import vlq
import json,struct,sys

names={8:'noteOff',9:'noteOn',11:'control',12:'program'}
codes={v:k for k,v in names.items()}
def decode(raw):
    assert raw[4:6]==b'RO' and raw[6:8]==bytes([200,0])
    events=[]
    i=8
    tick=0
    while i<len(raw):
        op=raw[i];i+=1
        if op==255:
            loop=True
            break
        if op>=240:
            wait=(op&15)*256+raw[i];i+=1
            if wait==0:
                loop=False
                break
            tick+=wait
            continue
        if op==160:
            events.append([tick,'marker'])
            continue
        kind=names[op>>4]
        n=1 if kind=='program' else 2
        data=raw[i:i+n];i+=n
        assert len(data)==n and max(data)<128
        events.append([tick,kind,op&15,*data])
    else:raise ValueError('Falta el final de la pista')
    assert i==len(raw)
    return dict(clockHz=1193182,divisor=5041,loop=loop,length=tick,
                columns=['tick','event','channel','keyOrControllerOrProgram','velocityOrValue'],events=events)

def channel(event):
    _,name,ch,*values=event
    if not 0<=ch<16 or any(not 0<=x<128 for x in values):raise ValueError(event)
    if len(values)!=(1 if name=='program' else 2):raise ValueError(event)
    return bytes([(codes[name]<<4)|ch,*values])

def render(track):
    division=240
    tempo=round(1e6*division*track['divisor']/track['clockHz'])
    body=bytearray(b'\0\xff\x51\x03'+tempo.to_bytes(3,'big'))
    payload=bytearray([200,0])
    tick=0
    for event in [*track['events'],[track['length'],'end']]:
        delta=event[0]-tick
        if not 0<=delta<3840:raise ValueError(event)
        tick=event[0]
        if delta:payload.extend([240+(delta>>8),delta&255])
        body.extend(vlq(delta))
        if event[1]=='end':
            payload.extend(b'\xff' if track['loop'] else b'\xf0\0')
            body.extend(b'\xff\x2f\0')
        elif event[1]=='marker':
            payload.append(160)
            body.extend(b'\xff\x06\x02RO')
        else:
            message=channel(event)
            payload.extend(message);body.extend(message)
    return struct.pack('<I2s',len(payload)+6,b'RO')+payload,struct.pack('>4sIHHH4sI',b'MThd',6,0,1,division,b'MTrk',len(body))+body

def main(write):
    folder=root/'assets/music/roland'
    if write:folder.mkdir(exist_ok=True,parents=True)
    total=notes=0
    for id,raw in resources().items():
        if raw[4:6]!=b'RO':continue
        score=decode(raw)
        record,midi=render(score)
        assert record==raw,id
        path=folder/f'{id:04d}.json'
        if write and not path.exists():
            lines=score.pop('events')
            text=json.dumps(score,indent=2)[:-1].rstrip()+',\n  "events": [\n    '+',\n    '.join(map(json.dumps,lines))+'\n  ]\n}\n'
            path.write_text(text,encoding='utf8')
        if write and not path.with_suffix('.mid').exists():path.with_suffix('.mid').write_bytes(midi)
        editable=json.loads(path.read_text('utf8'))
        assert render(editable)==(raw,path.with_suffix('.mid').read_bytes()),id
        notes+=sum(e[1]=='noteOn' and e[4]>0 for e in editable['events'])
        total+=1
    assert total==19
    print(total,'partituras RO,',notes,'notas')
if __name__=='__main__':main('--import' in sys.argv)
