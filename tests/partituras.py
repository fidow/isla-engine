"""Verifica que los MIDI de referencia conservan las notas y el tiempo del JSON."""
import json,struct
from collections import Counter
from pathlib import Path
base=Path(__file__).resolve().parents[1]/'assets/music'

def delta(d,i):
    v=0
    for _ in range(4):
        token=d[i]
        i+=1
        v=(v<<7)|(token&127)
        if token<128:return v,i
    raise ValueError('Delta MIDI inválido')

def decode(d):
    tag,length,fmt,tracks,division,tag2,size=struct.unpack_from('>4sIHHH4sI',d)
    assert (tag,length,fmt,tracks,tag2,size)==(b'MThd',6,0,1,b'MTrk',len(d)-22)
    result=Counter()
    i=22
    time=0
    while i<len(d):
        advance,i=delta(d,i)
        time+=advance
        command=d[i]
        i+=1
        if command==255:
            kind=d[i]
            length,i=delta(d,i+1)
            if kind==81:
                tempo=int.from_bytes(d[i:i+length],'big')
                rate=round(1e6*division/tempo)
            elif kind==47:
                assert length==0 and i==len(d)
                return rate,time,result
            i+=length
        else:
            assert command>>4 in [8,9]
            key,value=d[i:i+2]
            i+=2
            result[time,command&15,key,value if command>>4==9 else 0]+=1
    raise ValueError('Falta el final de la pista')

def main():
    files=list(base.glob('*.json'))
    assert len(files)==20
    count=0
    for p in files:
        score=json.loads(p.read_text('utf8'))
        expected=Counter()
        for start,length,channel,key,velocity in score['notes']:
            expected[start,channel,key,velocity]+=1
            expected[start+length,channel,key,0]+=1
        rate,end,events=decode(p.with_suffix('.mid').read_bytes())
        assert (rate,end,events)==(score['ticksPerSecond'],score['length'],expected),p
        count+=len(score['notes'])
    print(len(files),'MIDI,',count,'notas')
if __name__=='__main__':main()
