"""Compara el recorrido de C++ con los bucles de altura recuperados de LS 205."""
from pathlib import Path
import csv,re,sys

root=Path(__file__).resolve().parents[1]
def expected():
    script,=(root/'src/salas').glob('DISK_*/LE/LF_0011/RO/LS_0205.sc')
    lines=dict(re.findall(r'^([0-9A-F]{4}): (.+)$',script.read_text('latin1'),re.M))
    def number(offset,pattern):
        match=re.fullmatch(pattern,lines[offset])
        if not match:raise ValueError((offset,lines[offset]))
        return int(match[1])
    def wait(offset):
        duration=number(offset,r'delay\((\d+)\);')
        assert duration%2==0
        return duration//2
    def limit(offset):
        return number(offset,r'unless \(Local\[0\] > (\d+)\) goto \w+;')
    def start(offset):
        return number(offset,r'Local\[0\] = (\d+);')
    x,y=map(int,re.fullmatch(r'walkActorTo\(VAR_EGO,(\d+),(\d+)\);',lines['0005']).groups())
    trace=[]
    def hold(n):
        trace.extend([(x,y,0)]*n)
    hold(limit('0026')-start('0016')+1+wait('0035')+wait('003D'))
    for dy in range(start('004D'),limit('0062')+1):
        y+=dy
        hold(1)
    hold(wait('0070')+limit('0084')-start('0074')+1+wait('008B'))
    for _ in range(start('008F'),limit('00A4')+1):
        y-=number('0094',r'Local\[1\] \+= (\d+);')
        hold(1)
    for dy in range(start('00AB'),0,-1):
        y-=dy
        x=number('00BC',r'Exprmode Var\[100\] = \((\d+) \+ Local\[0\]\);')+dy
        hold(1)
    for dy in range(start('00E0'),limit('0107')+1):
        y+=dy
        x=number('00F1',r'Exprmode Var\[100\] = \((\d+) - Local\[0\]\);')-dy
        hold(1)
    hold(wait('010E')+sum(lines[k]=='breakHere();' for k in ('0125','0126')))
    trace.append((x,y,1))
    return [(t,*sample) for t,sample in enumerate(trace,1)]

if __name__=='__main__':
    source=Path(sys.argv[1]) if len(sys.argv)>1 else root/'build/34-peak.csv'
    with source.open() as f:
        samples=[tuple(map(int,row)) for row in csv.reader(f)]
    for found,target in zip(samples,expected(),strict=True):
        if found!=target:raise ValueError((found,target))
    print(len(samples),'pasos verificados. Final',samples[-1])
