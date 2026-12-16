"""Localiza transiciones de escena y los verbos que alcanzan cada salida."""
from collections import defaultdict
import re,json,sys
from objetos import base,load

def reachable(lines,entry):
    # Recorrer ambas ramas. Esto distingue entradas sin decidir el estado de cada puzle.
    previous=None
    following={}
    for offset in lines:
        if previous is not None:following[previous]=offset
        previous=offset
    todo=[entry]
    seen=set()
    while todo:
        pc=todo.pop()
        if pc in seen:continue
        seen.add(pc)
        line=lines[pc]
        target=re.search(r'\bgoto ([0-9A-F]{4});$',line)
        if target:todo.append(target[1])
        if line.startswith(('goto ','halt();','stopObjectCode();','stopScript(0);')):continue
        if pc in following:todo.append(following[pc])
    return seen

def export():
    objects=json.loads((base/'objetos.json').read_text('utf8'))['objetos']
    index={o['objeto']:o for o in objects}
    simple={(t['sala'],t['objeto']) for t in json.loads((base/'lotes.json').read_text('utf8'))['transiciones']}
    result=[]
    for (room,block),script in load().items():
        if 'loadRoom' not in script:continue
        lines=dict(re.findall(r'^([\dA-F]{4}):[ \t]*(.*)$',script,re.M))
        actions=defaultdict(list)
        oid=int(block[3:]) if block.startswith('OC_') else None
        if oid is not None:
            for action in index[oid]['acciones']:
                for pc in reachable(lines,action['entrada']):
                    actions[pc].append(action['verbo'] or action['id_verbo'])
        for pc,command in lines.items():
            call=re.fullmatch(r'loadRoom(WithEgo)?\(([^)]+)\);',command)
            if not call:continue
            args=[int(a) if a.lstrip('-').isdigit() else a for a in call[2].split(',')]
            source=room
            if room==58:
                guards=re.findall(r'unless \(VAR_ROOM == (\d+)\) goto',script.split(pc+':',1)[0])
                if guards:source=int(guards[-1])
            row=dict(archivo=room,origen=source,bloque=block,posicion=pc)
            if oid is not None:
                row.update(objeto=oid,nombre=index[oid]['nombre'],acciones_posibles=actions[pc])
            if call[1]:
                door,dest,x,y=args
                row.update(tipo='viaje',destino=dest,entrada=door,
                           caminar=None if (x,y)==(-1,-1) else [x,y],directo=(room,oid) in simple)
                if isinstance(door,int):
                    assert index[door]['sala']==(58 if 201<=dest<=220 else dest),row
                    row['nombre_entrada']=index[door]['nombre']
            else:
                row.update(tipo='cambio de escena',destino=args[0])
            result.append(row)
    return result

if __name__=='__main__':
    data=export()
    text=json.dumps(data,ensure_ascii=False,indent=2)+'\n'
    path=base/'conexiones.json'
    if '--check' in sys.argv:assert path.read_text('utf8')==text
    else:path.write_text(text,encoding='utf8')
    print(len(data),'llamadas,',sum('entrada' in r for r in data),'con protagonista,',
          sum(not isinstance(r['destino'],int) for r in data),'destinos dinámicos')
