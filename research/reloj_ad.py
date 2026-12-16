"""Compara el reloj deducido del controlador con la síntesis actual, sin alterar los MIDI."""
from pathlib import Path
import json,sys
from efectos import source,root
from controlador_ad import verify

verify(0x129a2,'mov dx, 0x37e0')
verify(0x129a5,'mov ax, 0x2508')
verify(0x129ba,'mov ax, 0x9d9')
verify(0x129bd,'out 0x40, al')
verify(0x129c1,'out 0x40, al')
verify(0x12f7d,'mov byte ptr [0x3d1], 0x1a')
verify(0x12adf,'mov word ptr [0xa], 0x28')
verify(0x12df1,'mov al, byte ptr [0x3cf]')
verify(0x12df4,'add word ptr [0xc], ax')
verify(0x12e03,'sub word ptr [0xc], 0x100')
verify(0x12e1e,'dec word ptr [0xa]')
verify(0x12f4b,'jmp 0x12e43')
verify(0x12f60,'shr ax, 1')
verify(0x12f66,'inc ax')
verify(0x131cb,'mov word ptr [0x172], 4')
# Frecuencia nominal de referencia del PC. No es una medición de la copia en ejecución.
irq=1193182/0x9d9

def timeline(data):
    pos=147
    when=elapsed=events=0
    ticks={0:0}
    while data[pos]!=255:
        assert data[pos]>>4 in (8,9)
        events+=1
        pos+=3
        delay=data[pos]
        pos+=1
        if delay>=128:
            delay=(delay-128)*128+data[pos]
            pos+=1
        when+=delay
        if delay:elapsed+=max(1,delay//2)
        ticks[when]=elapsed
    assert data[pos:pos+2]==b'\xff\x2f'
    return events,ticks

def interrupts(count,tempo):
    return (count*256+tempo-1)//tempo

rows=[]
for path in sorted((root/'src/salas').glob('*/LE/*/SO_????')):
    data=source(path)
    if data[2]!=128:continue
    song=json.loads((root/'assets/music'/(path.name[3:]+'.json')).read_bytes())
    events,ticks=timeline(data)
    assert max(ticks)==song['length'] and events==2*len(song['notes'])
    assert all(t in ticks and t+duration in ticks for t,duration,*_ in song['notes'])
    assert not any(data[5:7]) and song['tempoByte']==data[3]
    assert song['loop']==(data[4]==0)
    tempo=data[3]
    total=ticks[song['length']]
    rows.append(dict(partitura=int(path.name[3:]),tempo=tempo,intervalos=total,
                     espera_inicial_ms=round(1000*interrupts(40,tempo)/irq),
                     primer_pase_ms=round(1000*interrupts(40+total,tempo)/irq),
                     periodo_ms=round(1000*total*256/tempo/irq) if song['loop'] else None,
                     motor_026_ms=round(1000*song['length']/song['ticksPerSecond'])))
assert len(rows)==20
report=Path(__file__).with_suffix('.json')
result=json.dumps(sorted(rows,key=lambda row:row['partitura']),indent=2)+'\n'
if '--check' in sys.argv:assert report.read_text('utf8')==result
else:report.write_text(result,encoding='utf8')
print(len(rows),'partituras analizadas con el reloj nominal')
