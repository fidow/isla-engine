"""Mide las dos partidas y, por separado, las entradas guiadas al laberinto."""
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


def cave_catalog():
    pieces = json.loads((ROOT / 'game/rooms/laberinto.json').read_text(encoding='utf-8'))
    west, east = {}, {}
    for number, piece in enumerate(pieces, 1):
        # Las piezas añadidas en el editor declaran su lado explícitamente.
        side = piece.get('east', number >= 11 if number <= 18 else None)
        group = piece['group']
        if type(side) is not bool or type(group) is not int or group not in range(3):
            raise ValueError(f'Pieza de laberinto inválida {number}')
        doors = [obj for obj, x, y in piece['layers'] if 507 <= obj <= 510]
        if len(doors) != len(set(doors)) or any((d in (508, 510)) != side for d in doors):
            raise ValueError(f'Puerta repetida o en el lado incorrecto de la pieza {number}')
        (east if side else west)[number] = group, doors
    catalog = {}
    for left, (a, first) in west.items():
        for right, (b, second) in east.items():
            # Catacombs::enter vuelve a sortear si solo quedan las tres fijas.
            if a != b or not (first or second):
                continue
            # La puerta 538 es otra entrada posible. Los pasos 905/906 solo
            # pueden ser destinos, y una puerta debe estar en la mitad visible.
            for visible in (first, second + [538]):
                for entry in visible:
                    catalog[left, right, entry] = set(visible)
    if not catalog:
        raise ValueError('No hay entradas válidas al laberinto')
    return catalog


def parse_caves(output, catalog):
    results = {}
    for line in output.splitlines():
        if not line.lstrip().startswith('CAVE'):
            continue
        if not re.fullmatch(r'CAVE(?: (?:0|[1-9][0-9]*)){5}', line):
            raise ValueError(f'Formato de prueba de cueva inválido en {line}')
        left, right, entry, target, progress = map(int, line.split()[1:])
        case = left, right, entry
        if case not in catalog:
            raise ValueError(f'Entrada de cueva desconocida {case}')
        if case in results:
            raise ValueError(f'Entrada de cueva repetida {case}')
        crossing = target in (905, 906)
        if not crossing and target not in catalog[case]:
            raise ValueError(f'Destino de cueva inválido en {line}')
        if progress != int(not crossing):
            raise ValueError(f'Progreso de cueva incorrecto en {line}')
        results[case] = target, progress
    missing = sorted(catalog.keys() - results.keys())
    if missing:
        raise ValueError(f'Faltan {len(missing)} entradas de cueva, primera {missing[0]}')
    return results


def parse_guides(output, routes):
    """Registra las pistas leídas durante la partida, aparte de los casos preparados."""
    result, samples = {}, []
    for line in output.splitlines():
        if line.startswith('PISTA '):
            if not re.fullmatch(r'PISTA [0-9]+ [0-3] [01]', line):
                raise ValueError(f'Formato de pista inválido en {line}')
            tick, side, query = map(int, line.split()[1:])
            if samples and tick <= samples[-1][0]:
                raise ValueError(f'Pista fuera de orden en {line}')
            samples.append((tick, side, query))
        elif line.startswith('OK regreso con '):
            ending = line.removeprefix('OK regreso con ')
            events = routes[ending]
            if not samples or any(next((room for t, room in reversed(events) if t <= tick), None) != 39
                                  for tick, _, _ in samples):
                raise ValueError(f'Faltan pistas o se leyeron fuera del laberinto con {ending}')
            result[ending] = samples
            samples = []
    if samples or tuple(result) != ENDINGS:
        raise ValueError('Faltan las dos series de pistas')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('executable', type=Path, help='Ejecutable nativo prueba_recorrido')
    parser.add_argument('--web', type=Path, help='Carpeta web con prueba_recorrido.js y .wasm')
    parser.add_argument('--json', type=Path, help='Guardar ubicaciones, trazas y pruebas de cuevas')
    parser.add_argument('--ega', action='store_true', help='Hacer las dos partidas con tramado EGA')
    args = parser.parse_args()
    names = locations()
    command = [args.executable.resolve()]
    if args.ega:command.append('--ega')
    output = subprocess.check_output(command, encoding='utf-8')
    if ('VIDEO EGA' in output.splitlines()) != args.ega:
        raise ValueError('El ejecutable no confirmó el modo de vídeo')
    routes = parse(output, names)
    guides = parse_guides(output, routes)
    catalog = cave_catalog()
    caves = parse_caves(output, catalog)
    if args.web:
        from recorrido_web import run
        web_output = '\n'.join(run(args.web.resolve(), ega=args.ega))
        web = parse(web_output, names)
        web_caves = parse_caves(web_output, catalog)
        if parse_guides(web_output, web) != guides:
            raise ValueError('Difieren las pistas leídas en nativo y web')
        for ending, events in routes.items():
            if events != web[ending]:
                raise ValueError(f'Difieren los ciclos o las ubicaciones del regreso con {ending}')
        for case, result in caves.items():
            if result != web_caves[case]:
                raise ValueError(f'Difieren nativo y web en la entrada {case}, {result} frente a {web_caves[case]}')
        print('Coinciden las ubicaciones, los ciclos y las pruebas de cuevas en nativo y web.')
    visited, edges = set(), set()
    for ending, events in routes.items():
        samples = guides[ending]
        vertical = [sum(side == direction for _, side, _ in samples) for direction in (2, 3)]
        print(f'Pistas con {ending} · {vertical[0]} de frente, {vertical[1]} de espaldas, '
              f'{sum(query for _, _, query in samples)} consultas al inventario')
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
    pairs = len({(left, right) for left, right, entry in catalog})
    crossings = sum(progress == 0 for target, progress in caves.values())
    print(f'Prueba independiente de cuevas · {pairs} pares con puerta móvil, '
          f'{len(caves)}/{len(catalog)} entradas, {crossings} cruces y {len(caves)-crossings} puertas')
    if args.json:
        data = dict(locations=names, routes=routes, web_compared=bool(args.web),
                    forest_connections=len(paths), forest_missing=missing,
                    guides=dict(columns=['tick', 'side', 'query'], cases=guides),
                    caves=dict(pairs=pairs, entries=len(caves), crossings=crossings,
                               doors=len(caves)-crossings,
                               columns=['left', 'right', 'entry', 'target', 'progress'],
                               cases=[[*case, *caves[case]] for case in sorted(caves)]))
        args.json.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
