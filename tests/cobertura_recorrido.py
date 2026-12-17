"""Mide los estados Location observados en las dos partidas completas."""
import argparse
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
ENDINGS = ('Herman', 'la tripulación')


def forest_map():
    return json.loads((ROOT / 'game/rooms/bosque.json').read_text(encoding='utf-8'))


def locations():
    source = (ROOT / 'game/rooms/isla.hpp').read_text(encoding='utf-8')
    body = re.search(r'enum class Location\s*\{([^}]+)\}', source)[1]
    result = {}
    for entry in body.strip().rstrip(',').split(','):
        name, number = entry.strip().split('=')
        number = int(number)
        if number in result:
            raise ValueError(f'Location duplicada {number}')
        result[number] = name.strip()
    # El bosque usa conversiones dinámicas a Location. ForkTrail ya está
    # declarado en el enum y se cuenta una sola vez.
    for room in forest_map():
        result.setdefault(int(room), f'Bosque {room}')
    return result


def parse(output, names):
    routes, events = {}, []
    for line in output.splitlines():
        if line.startswith('LOCATION '):
            _, tick, room = line.split()
            tick, room = int(tick), int(room)
            if room not in names:
                raise ValueError(f'Ubicación desconocida {room}')
            if not events and (tick != 0 or names[room] != 'Lookout'):
                raise ValueError('Falta el inicio en el mirador')
            if events and (tick < events[-1][0] or room == events[-1][1]):
                raise ValueError(f'Traza inconsistente en {line}')
            events.append((tick, room))
        elif line.startswith('OK regreso con '):
            ending = line.removeprefix('OK regreso con ')
            if not events or ending in routes:
                raise ValueError(f'Final sin recorrido o duplicado {ending}')
            routes[ending] = events
            events = []
    if events or tuple(routes) != ENDINGS:
        raise ValueError('Se requieren los dos recorridos completos')
    return routes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('executable', type=Path, help='Ejecutable nativo prueba_recorrido')
    parser.add_argument('--web', type=Path, help='Carpeta web con prueba_recorrido.js y .wasm')
    parser.add_argument('--json', type=Path, help='Guardar catálogo y trazas [ciclo, ubicación]')
    args = parser.parse_args()
    names = locations()
    output = subprocess.check_output([args.executable.resolve()], encoding='utf-8')
    routes = parse(output, names)
    if args.web:
        from recorrido_web import run
        web = parse('\n'.join(run(args.web.resolve())), names)
        for ending, events in routes.items():
            if events != web[ending]:
                raise ValueError(f'Difieren los ciclos o las ubicaciones del regreso con {ending}')
        print('Coinciden los cambios de ubicación y sus ciclos en nativo y web.')
    visited, edges = set(), set()
    for ending, events in routes.items():
        rooms = [room for tick, room in events]
        visited.update(rooms)
        edges.update(zip(rooms, rooms[1:]))
        print(f'Regreso con {ending} · {len(set(rooms))} ubicaciones y {len(rooms)-1} cambios')
    print(f'Ubicaciones distintas · {len(visited)}/{len(names)} ({len(visited)/len(names):.2%})')
    print(f'Pares dirigidos distintos · {len(edges)}')
    print('Sin visitar ·', ', '.join(f'{names[i]} ({i})' for i in sorted(names.keys()-visited)) or 'ninguna')
    # Cada par dirigido del bosque identifica una única salida en este mapa.
    # Si el editor añade dos caminos paralelos, la visita no distingue cuál se usó.
    paths = {}
    for origin, clearing in forest_map().items():
        for direction, path in clearing['paths'].items():
            pair = int(origin), path['room']
            paths.setdefault(pair, []).append(direction)
    missing = sorted(paths.keys()-edges)
    print(f'Conexiones dirigidas del bosque · {len(paths)-len(missing)}/{len(paths)}')
    for pair in missing:
        print(f'Pendiente {pair[0]} → {pair[1]} ({", ".join(paths[pair])})')
    if args.json:
        data = dict(locations=names, routes=routes, web_compared=bool(args.web),
                    forest_connections=len(paths), forest_missing=missing)
        args.json.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
