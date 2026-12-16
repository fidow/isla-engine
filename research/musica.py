"""Importador offline para música AD de esta edición. Los originales son sólo lectura."""
from collections import defaultdict,deque
from pathlib import Path
import json,struct
root=Path(__file__).resolve().parents[1]
def vlq(n):
    encoded=[n&127]
    while n>127:
        n>>=7
        encoded.insert(0,(n&127)|128)
    return bytes(encoded)
def instrument(raw):
    def operator(d):
        return dict(characteristics=d[0],level=d[1],attackDecay=d[2],sustainRelease=d[3],wave=d[4])
    return dict(pitch=list(raw[:2]),feedback=raw[2],modulator=operator(raw[3:8]),
                carrier=operator(raw[8:13]),extra=list(raw[13:]))
def extract(data):
    assert data[2]==128
    tempo=data[3]
    count=data[10]
    patches=[instrument(data[i:i+16]) for i in range(19,147,16)]
    channels=list(data[11:19])
    # La unidad temporal queda separada de los eventos originales para calibrarla.
    rate=round(tempo*3.2)
    division=192
    midi=bytearray(b'\0\xff\x51\x03'+round(1e6*division/rate).to_bytes(3,'big'))
    active=defaultdict(deque)
    cursor=147
    previous=timestamp=0
    notes=[]
    while data[cursor]!=255:
        status,key,velocity=data[cursor:cursor+3]
        assert status>>4 in (8,9) and key<128 and velocity<128
        channel=status&15
        midi+=vlq(timestamp-previous)+data[cursor:cursor+3]
        previous=timestamp
        cursor+=3
        held=active[channel,key]
        if status>>4==9 and velocity:
            held.append(len(notes))
            notes.append([timestamp,0,channel,key,velocity])
        else:
            index=held.popleft()
            notes[index][1]=timestamp-notes[index][0]
        delta=0
        while True:
            byte=data[cursor]
            cursor+=1
            delta=delta*128+(byte&127)
            if byte<128:break
        timestamp+=delta
    assert data[cursor:cursor+2]==b'\xff\x2f' and not any(active.values())
    midi+=vlq(timestamp-previous)+b'\xff\x2f\0'
    score=dict(ticksPerSecond=rate,tempoByte=tempo,loop=not bool(data[4]),length=timestamp,
               channels=channels,channelCount=count,instruments=patches,
               columns=['start','duration','channel','key','velocity'],notes=notes)
    return score,struct.pack('>4sIHHH4sI',b'MThd',6,0,1,division,b'MTrk',len(midi))+midi
def main():
    out=root/'assets/music'
    out.mkdir(exist_ok=True,parents=True)
    total=tracks=0
    for p in (root/'src/salas').glob('*/LE/*/SO_????'):
        data=p.read_bytes()
        offset=6+struct.unpack_from('<I',data,6)[0]
        length,tag=struct.unpack_from('<I2s',data,offset)
        assert tag==b'AD'
        payload=data[offset+6:offset+length]
        if payload[2]!=128:continue
        score,midi=extract(payload)
        notes=score.pop('notes')
        header=json.dumps(score,indent=2)[:-1].rstrip()
        txt=header+',\n  "notes": [\n    '+',\n    '.join(map(json.dumps,notes))+'\n  ]\n}\n'
        (out/(p.name[3:]+'.json')).write_text(txt,encoding='utf8')
        (out/(p.name[3:]+'.mid')).write_bytes(midi)
        total+=len(notes)
        tracks+=1
    print(tracks,'scores',total,'notes')
if __name__=='__main__':main()
