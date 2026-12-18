"""Juega los seis órdenes de reclutamiento con los dos desenlaces."""
import argparse
from itertools import permutations
import json
from pathlib import Path
import subprocess

from cobertura_recorrido import ENDINGS, cave_catalog, locations, parse, parse_caves


def check(output, order, ega):
    lines = output.splitlines()
    if lines.count('ORDEN '+order) != 1 or ('VIDEO EGA' in lines) != ega:
        raise ValueError(f'Orden o vídeo inesperado en {order}')
    names = locations()
    routes = parse(output, names)
    parse_caves(output, cave_catalog())
    saves, steps = {}, []
    for line in lines:
        if line.startswith('CREW '):
            _, cycle, recruit, members, visits = line.split()
            steps.append((int(cycle), recruit, int(members), int(visits)))
        elif line.startswith('OK regreso con '):
            ending = line.removeprefix('OK regreso con ')
            if ''.join(s[1] for s in steps) != order:
                raise ValueError((order, ending, steps))
            rooms = [names[room] for _, room in routes[ending]]
            expected = {'C': ('Master', 'Island'), 'M': ('Shore', 'Island'), 'O': ('Jail', 'HighStreet')}
            visits = [(rooms[i-1], rooms[i+1]) for i in range(1, len(rooms)-1)
                      if rooms[i] == 'Ship' and rooms[i-1] != 'Bar']
            if visits != [expected[order[0]]]:
                raise ValueError((order, ending, visits))
            previous = mask = 0
            for tick, recruit, restored, interludes in steps:
                mask |= {'C': 1, 'M': 2, 'O': 4}[recruit]
                room = next(room for t, room in reversed(routes[ending]) if t <= tick)
                if tick <= previous or mask != restored or interludes != 1 or names[room] != 'Island':
                    raise ValueError((order, ending, steps, room))
                previous = tick
            saves[ending] = steps
            steps = []
    if steps or tuple(saves) != ENDINGS:
        raise ValueError(order)
    return dict(routes=routes, saves=saves)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('executable', type=Path)
    parser.add_argument('--web', type=Path, help='Comparar también con WebAssembly en Chromium')
    parser.add_argument('--ega', action='store_true')
    parser.add_argument('--json', type=Path)
    args = parser.parse_args()
    results = {}
    for letters in permutations('CMO'):
        order = ''.join(letters)
        command = [args.executable.resolve(), '--orden', order]
        if args.ega:
            command.append('--ega')
        native = subprocess.check_output(command, encoding='utf-8')
        results[order] = check(native, order, args.ega)
        if args.web:
            from recorrido_web import run
            web = run(args.web.resolve(), ega=args.ega, order=order)
            if check('\n'.join(web), order, args.ega) != results[order]:
                raise ValueError(f'Difieren las rutas o los guardados del ejecutable nativo y la web en {order}')
        print(order, 'cambios de sala por final', *(len(r)-1 for r in results[order]['routes'].values()), flush=True)
    edges = set()
    changes = 0
    for result in results.values():
        for route in result['routes'].values():
            changes += len(route)-1
            rooms = [room for _, room in route]
            edges.update(zip(rooms, rooms[1:]))
    print(changes, 'cambios de sala y', len(edges), 'conexiones dirigidas distintas')
    if args.json:
        report = dict(ega=args.ega, web_compared=bool(args.web), orders=results)
        args.json.write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print('OK 6 órdenes, 12 partidas completas y 36 recargas')


if __name__ == '__main__':
    main()
