"""Extrae las reacciones de la sala 39 sin incorporar guiones al juego."""
import json,re,sys
from pathlib import Path
from laberinto import catalogue,objects,root

source=root/'src/salas/DISK_0006/LE/LF_0039/RO'

def message(line):
    raw=re.search(r'printEgo\(\[Text\("(.*)"\)\]\)',line)[1]
    return re.sub(r'\\x([A-Fa-f0-9]{2})',lambda m:bytes.fromhex(m[1]).decode('cp850'),raw)

def responses():
    script=(source/'LS_0210.sc').read_text('utf8').splitlines()
    assert 'Local[0] != Var[169]' in script[2] and 'Var[290]++' in script[4]
    lines={}
    unreachable=[]
    for i,line in enumerate(script):
        test=re.search(r'Var\[290\] == (\d+)',line)
        if not test:continue
        count=int(test[1])
        assert 'goto 03D1;' in script[i+2]
        row=dict(offset=script[i+1][:4],text=message(script[i+1]))
        if count in lines:unreachable.append(dict(count=count,**row))
        else:lines[count]=row
    assert list(lines)==list(range(1,26))
    assert [(item['count'],item['offset']) for item in unreachable]==[(18,'023E')]
    last=next(line for line in script if line.startswith('038F:'))
    assert sum('printEgo' in s for s in script)==len(lines)+len(unreachable)+1
    return dict(steps=list(lines.values()),fallback=message(last),unreachable=unreachable)

def details():
    result={}
    for path in sorted(source.glob('OC_*.sc')):
        script=path.read_text('utf8')
        shared='startScript(210,[VAR_ME])' in script
        if not shared and 'Odio las setas.' not in script:continue
        number=int(path.stem[3:])
        header=bytes.fromhex(script.splitlines()[0][7:])
        assert header[19:31:3]==bytes([9,10,90,255])
        entries={int(line[:4],16):line for line in script.splitlines()[2:]}
        look,walk,default,other=[entries[int.from_bytes(header[i:i+2],'little')] for i in (20,23,26,29)]
        assert 'Var[181] = 9' in default and 'halt()' in walk
        assert ('startScript(210' in look)==shared
        result[number]=dict(name=objects[number]['name'],look='LS210' if shared else message(look),
                            other=message(other),placements=[])
    for piece,d in catalogue()['variants'].items():
        for number,x,y in d['layers']:
            if number not in result:continue
            dx,dy=objects[number]['approach']
            result[number]['placements'].append(dict(piece=piece,origin=[x,y],approach=[x+dx,y+dy],
                                                          walkToCursor=number in d["class138"]))
    assert len(result)==15 and all(item['placements'] for item in result.values())
    assert sum(item['look']=='LS210' for item in result.values())==13
    assert {(i,p['piece']) for i,o in result.items() for p in o['placements'] if p['walkToCursor']}=={
        (526,7),(528,5),(529,16),(531,11)}
    return result

if __name__=='__main__':
    data=dict(objects=details(),reactions=responses())
    output=root/'research/detalles-laberinto.json'
    text=json.dumps(data,ensure_ascii=False,indent=2)+'\n'
    if '--check' in sys.argv:
        assert output.read_text('utf8')==text
    else:output.write_text(text,'utf8')
    print(len(data['objects']),'objetos,',sum(len(o['placements']) for o in data['objects'].values()),
          'posiciones, 25 pasos, una respuesta final y una rama inaccesible')
