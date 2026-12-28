"""Comprueba la lista finita de ROADMAP y las evidencias del motor.

Desde la raíz, python -B research/verificar_fidelidad.py no necesita los discos.
Con --rutas y --tripulaciones también contrasta las trazas recién generadas.
"""
import argparse
from functools import lru_cache
import json
from pathlib import Path
import re
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT/'research/fidelidad'
# Párrafos de 3fa9686, línea 23 hasta la 195 y los seis epígrafes finales.
EXPECTED = set(range(23,196,2)) | set(range(197,203))
SECTIONS = re.compile(r'^## R(\d+)\s*$', re.M)
OUTCOMES = re.compile(r'^(?:(?:[-*] )?\*\*|\| )(Coincide|Corregido|Limitación|Fuera del alcance)\b',re.M)
LINKS = re.compile(r'\[[^\]\n]+\]\(([^)\n]+)\)')


def require(ok, message):
    if not ok:
        raise ValueError(message)


@lru_cache(None)
def read(path):
    return path.read_text(encoding='utf-8-sig')


@lru_cache(None)
def anchors(path):
    result = set()
    for title in re.findall(r'^#{1,6} (.+)$',read(path),re.M):
        title = LINKS.sub(lambda m:m.group(0)[1:].split('](')[0],title)
        slug = re.sub(r'[^\w -]','',title.lower()).strip().replace(' ','-')
        name = slug
        idx = 0
        while name in result:
            idx += 1
            name = f'{slug}-{idx}'
        result.add(name)
    return result


def check_links(path, source):
    count = 0
    for target in LINKS.findall(source):
        if target.startswith(('https://','http://')):
            continue
        location,_,anchor = unquote(target).partition('#')
        dest = (path.parent/location).resolve() if location else path
        require(dest.is_relative_to(ROOT) and dest.exists(), f'{path.name} → {target}')
        if anchor:
            lines = re.fullmatch(r'L(\d+)(?:-L?(\d+))?',anchor)
            if lines:
                first,last = int(lines[1]),int(lines[2] or lines[1])
                require(1<=first<=last<=len(read(dest).splitlines()), f'{path.name} → {target}')
            else:
                require(anchor in anchors(dest), f'{path.name} → {target}')
        count += 1
    return count


def inventory():
    plan = ROOT/'ROADMAP.md'
    items = {}
    seen = set()
    links = check_links(plan, read(plan))
    for label,row in re.findall(r'^\| R(\d+) \| (.+)$',read(plan),re.M):
        item = int(label)
        require(item not in items, f'R{label} repetido')
        refs = set(re.findall(r'research/fidelidad/(cierre-[\w-]+\.md)#r(\d+)\)',row))
        require(refs and all(int(n)==item for _,n in refs), f'R{label} sin ficha correspondiente')
        items[item] = {name for name,_ in refs}
    require(items.keys()==EXPECTED, f'Cambios de inventario {items.keys() ^ EXPECTED}')
    for path in sorted(FOLDER.glob('cierre-*.md')):
        data = read(path)
        links += check_links(path,data)
        segments = SECTIONS.split(data)
        require(len(segments)>1, f'Sin comprobaciones en {path}')
        for label,content in zip(segments[1::2],segments[2::2],strict=True):
            body = content.split('\n## ')[0]
            key = int(label),path.name
            require(key not in seen and path.name in items.get(key[0],set()), f'Sección sin índice o duplicada {key}')
            require(OUTCOMES.search(body) and LINKS.search(body), f'Falta resultado o evidencia en {key}')
            seen.add(key)
    require(sum(map(len,items.values()))==len(seen), 'Falta una sección en las fichas')
    print(f'{len(items)} entradas, {len(seen)} apartados y {links} enlaces locales comprobados.')


def trace(name, current):
    reference = json.loads(read(FOLDER/(name+'-1.3.3.json')))
    require(reference['web_compared'] is True, f'Falta el contraste WebAssembly en {name}')
    if current:
        require(json.loads(read(current))==reference, f'La nueva traza difiere en {name}')
    return reference


def paths(routes, crews):
    base = trace('rutas',routes)
    all_rooms = {room for events in base['routes'].values() for _,room in events}
    require(all_rooms==set(map(int,base['locations'])) and len(all_rooms)==87, 'Ubicaciones')
    pairs = {(a[1],b[1]) for events in base['routes'].values() for a,b in zip(events,events[1:])}
    require(len(pairs)==178, 'Conexiones en los dos recorridos')
    for ending,expected in [('Herman',(275,27,1)),('la tripulación',(226,16,16))]:
        route = base['routes'][ending]
        signs = base['guides']['cases'][ending]
        require(route[0]==[0,38] and route[-1][1]==159, ending)
        require((len(route)-1,len(signs),sum(s[2] for s in signs))==expected, ending)
    require(base['forest_connections']==47 and not base['forest_missing'], 'Bosque')
    caves = base['caves']
    require([caves[k] for k in ('pairs','entries','crossings','doors')]==[24,58,20,38], 'Cuevas')
    orders = trace('tripulaciones',crews)['orders']
    require(set(orders)==set('CMO COM MCO MOC OCM OMC'.split()), 'Órdenes de reclutamiento')
    changes = reloads = 0
    edges = set()
    for order,data in orders.items():
        require(set(data['routes'])==set(base['routes'])=={'Herman','la tripulación'}, order)
        for ending,events in data['routes'].items():
            points = data['saves'][ending]
            require(''.join(p[1] for p in points)==order, (ending,order))
            mask = previous = 0
            for tick,recruit,members,visits in points:
                mask |= {'C':1,'M':2,'O':4}[recruit]
                room = next(room for t,room in reversed(events) if t<=tick)
                require(previous<tick<=events[-1][0] and members==mask and visits==1 and room==85,
                        (ending,order,tick,members,visits,room))
                previous = tick
            require(events[0]==[0,38] and events[-1][1]==159, (ending,order))
            require(all(room in all_rooms for _,room in events), (ending,order))
            reloads += len(points)
            changes += len(events)-1
            edges.update((a[1],b[1]) for a,b in zip(events,events[1:]))
    require((changes,len(edges),reloads)==(3030,179,36), (changes,len(edges),reloads))
    print(f'12 partidas, {changes} cambios de sala, {len(edges)} conexiones y {reloads} recargas.')
    if routes and crews:
        print('Las dos trazas nuevas coinciden con las archivadas.')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rutas',type=Path)
    parser.add_argument('--tripulaciones',type=Path)
    args = parser.parse_args()
    inventory()
    paths(args.rutas,args.tripulaciones)
