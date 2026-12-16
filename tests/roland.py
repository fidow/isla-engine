"""Lee independientemente los MIDI y comprueba mensajes, marcadores, duración y balance."""
from pathlib import Path
import struct,json
from collections import Counter
from partituras import delta

base=Path(__file__).resolve().parents[1]/'assets/music/roland'

def read_track(data):
    tag,length,fmt,tracks,division,tag2,size=struct.unpack_from('>4sIHHH4sI',data)
    assert (tag,length,fmt,tracks,tag2,size)==(b'MThd',6,0,1,b'MTrk',len(data)-22)
    result=[]
    notes=Counter()
    tick=0
    tempo=None
    i=22
    while i<len(data):
        delay,i=delta(data,i)
        tick+=delay
        command=data[i];i+=1
        if command==255:
            subtype=data[i];i+=1
            count,i=delta(data,i)
            payload=data[i:i+count];i+=count
            if subtype==81:
                assert tempo is None and tick==0 and count==3
                tempo=int.from_bytes(payload,'big')
            elif subtype==6:
                assert payload==b'RO'
                result.append([tick,'marker'])
            else:
                assert subtype==47 and not count and i==len(data) and not any(notes.values())
                return result,tick,tempo/1e6/division
        else:
            kind=command>>4
            channel=command&15
            name={8:'noteOff',9:'noteOn',11:'control',12:'program'}[kind]
            n=1 if kind==12 else 2
            values=data[i:i+n];i+=n
            assert len(values)==n and max(values)<128
            if kind in (8,9):
                key=channel,values[0]
                notes[key]+=1 if kind==9 and values[1] else -1
                assert notes[key]>=0
            result.append([tick,name,channel,*values])
    raise ValueError('Falta fin de pista')

count=markers=0
for id in range(150,169):
    score=json.loads((base/f'{id:04d}.json').read_bytes())
    events,end,step=read_track((base/f'{id:04d}.mid').read_bytes())
    assert events==score['events'] and end==score['length']
    assert abs(step-score['divisor']/score['clockHz'])<3e-9
    count+=sum(e[1]=='noteOn' for e in events)
    markers+=sum(e[1]=='marker' for e in events)
assert (count,markers)==(12424,2857)
print('OK 19 MIDI,',count,'notas y',markers,'marcadores')
