"""Vincula acciones de sala con sus viajes a través de delegaciones locales."""
from collections import Counter,deque
from functools import lru_cache
import json,re,sys
from objetos import base,load
from conexiones import reachable,export

def analyse():
    data=load()
    blocks={k:dict(re.findall(r'^([\dA-F]{4}):[ \t]*(.*)$',s,re.M)) for k,s in data.items()}
    objects={o['objeto']:o for o in json.loads((base/'objetos.json').read_text('utf8'))['objetos']}
    exits={(r['archivo'],r['bloque'],r['posicion']):r for r in export() if r['tipo']=='viaje'}
    @lru_cache(None)
    def inspect(room,block,entry):
        lines=blocks[room,block]
        # Los bloques locales se ejecutan desde su primera instrucción.
        if not lines:return []
        seen=reachable(lines,entry or next(iter(lines)))
        links=[]
        for pc,command in lines.items():
            if pc not in seen:continue
            if (room,block,pc) in exits:
                links.append((pc,None,None))
                continue
            local=re.fullmatch(r'(?:startScript|chainScript)\((2\d\d),\[.*\](?:,[FR])*\);',command)
            if local:
                name=f'LS_{int(local[1]):04}'
                if (room,name) in blocks:links.append((pc,name,None))
            obj=re.fullmatch(r'startObject\((\d+),(\d+),\[.*\]\);',command)
            if obj:
                oid,verb=map(int,obj.groups())
                target=objects.get(oid)
                if target and target['sala']==room:
                    for a in target['acciones']:
                        if a['id_verbo']==verb:links.append((pc,f'OC_{oid:04}',a['entrada']))
        return links

    routes=[]
    for oid,o in objects.items():
        room=o['sala']
        for action in o['acciones']:
            queue=deque([(f'OC_{oid:04}',action['entrada'],[])])
            seen=set()
            while queue:
                block,entry,trail=queue.popleft()
                if (block,entry) in seen:continue
                seen.add((block,entry))
                for pc,target,address in inspect(room,block,entry):
                    path=trail+[f'{block}@{pc}']
                    if target:
                        queue.append((target,address,path))
                        continue
                    dest=exits[room,block,pc]
                    routes.append(dict(archivo=room,objeto=oid,nombre=o['nombre'],verbo=action['id_verbo'],
                        accion=action['verbo'],ruta=path,destino=dest['destino'],entrada=dest['entrada'],
                        caminar=dest['caminar']))
    def inverse(r):
        if not isinstance(r['destino'],int):return False
        return any(s['archivo']==r['destino'] and s['objeto']==r['entrada'] and
                   s['destino']==r['archivo'] and s['entrada']==r['objeto'] for s in routes)
    for r in routes:r['retorno_por_la_misma_entrada']=inverse(r)
    counts=Counter(len(r['ruta']) for r in routes)
    return dict(resumen=dict(acciones_con_viaje=len({(r['objeto'],r['verbo']) for r in routes}),
        rutas=len(routes),directas=counts[1],delegadas=len(routes)-counts[1],
        con_retorno=sum(r['retorno_por_la_misma_entrada'] for r in routes)),rutas=routes)

if __name__=='__main__':
    data=analyse()
    path=base/'rutas.json'
    contents=json.dumps(data,ensure_ascii=False,indent=2)+'\n'
    if '--check' in sys.argv:
        if path.read_text('utf8')!=contents:raise SystemExit('Las rutas han cambiado')
    else:path.write_text(contents,'utf8')
    print(data['resumen'])
