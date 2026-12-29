"""Graba y verifica los recorridos VGA de Isla con marcas reproducibles."""
from argparse import ArgumentParser
from collections import Counter
from itertools import permutations
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / 'research' / 'fidelidad'
ROUTES = {'herman': 'Herman', 'tripulacion': 'la tripulación'}
FIRST = {'herman': 'COM', 'tripulacion': 'OMC'}
ORDERS = tuple(''.join(x) for x in permutations('CMO'))
CONTROLS = {'click', 'key', 'cursor', 'skip'}


def read(path):
    with Path(path).open(encoding='utf-8') as stream:
        for line in stream:
            yield json.loads(line)


def inputs(path, *, cursor=True, saves=True):
    """Entradas para un controlador externo en orden de aplicación."""
    for e in read(path):
        kind = e['type']
        if kind in CONTROLS and (cursor or kind != 'cursor'):
            yield e
        elif saves and kind in ('save', 'load') and e['apply']:
            yield e


def commands(path, destination):
    """Reconstruye un flujo de control sin posiciones, azar ni inventarios inyectados."""
    with destination.open('w', encoding='ascii', newline='\n') as stream:
        for e in read(path):
            for tick, _ in e['draws']:
                print(tick, 'draw', 0, 0, 0, file=stream)
            kind = e['type']
            a = b = c = 0
            if kind == 'key':
                a = ord(e['key'])
            elif kind in ('click', 'cursor'):
                a, b = e['x'], e['y']
                c = int(e.get('button') == 'right')
            elif kind in ('save', 'load'):
                a, b = int(e['apply']), int(e['ok'])
            print(e['tick'], kind, a, b, c, file=stream)


def ensure(ok, data):
    if not ok:
        raise ValueError(data)


def normalize_duels(visits):
    """Individualiza las visitas consecutivas a Carla tras los duelos del mapa."""
    rooms = [r for t, r in visits]
    for i in range(len(rooms)-4):
        if rooms[i:i+5] != [43, 60, 43, 85, 61]:
            continue
        j = i + 5
        while rooms[j:j+2] == [85, 61]:
            j += 2
        if rooms[j:j+1] == [85]:
            return visits[:i+5]+visits[j:], (j-i-3)//2
    return visits, 0


def early_chicken(archive, order):
    """Traslada la visita a la tienda de vudú al final de la inmersión.

    El archivo 1.3.3 con Meathook primero ya sigue ese itinerario. En las
    demás rutas validamos el tramo antiguo exacto y generamos el esperado
    completo. Los pasos de las visitas añadidas carecen de referencia.
    """
    if order.startswith('M'):
        return archive
    carla = [38, 85, 61, 272, 85]
    otis = [28, 41, 28, 33, 35, 34, 31]
    street = [35, 29, 35, 33, 38, 85]
    if order.startswith('O'):
        previous = otis + [272, 34, 35, 29, 35, 33, 38, 85]
        added = street + [33]
        omit = (len(otis) + 3, 2)
    elif order == 'COM':
        previous = carla + [33] + otis + [34, 35, 29, 35, 33, 38, 85]
        added = street[:4]
        omit = (len(carla) + len(otis) + 3, 2)
    else:
        ensure(order == 'CMO', ('orden de reclutamiento', order))
        previous = carla + [33] + street
        added = street[:4]
        omit = (len(carla), 1 + len(street))
    rooms = [r for t, r in archive]
    pattern = [53, 33] + previous
    starts = [i + 2 for i in range(len(rooms)) if rooms[i:i+len(pattern)] == pattern]
    ensure(len(starts) == 1, (order, 'tramo de la tienda de vudú en el archivo'))
    i = starts[0]
    j, count = i + omit[0], omit[1]
    return archive[:i] + [[None, room] for room in added] + archive[i:j] + archive[j+count:]


def verify(path, *, measure=False):
    """Contrasta las dos rutas y los órdenes con las transiciones archivadas."""
    path = Path(path)
    transitions, loads, crew = [], [], ''
    counts = Counter()
    end = last = start = saved = None
    tick = draws = 0
    mask = 0
    for i, e in enumerate(read(path)):
        kind = e['type']
        before, after = e['before'], e['after']
        ensure(e['v'] == 1 and e['seq'] == i and e['tick'] >= tick and not end, (path, i, kind))
        for at, checksum in e['draws']:
            ensure(tick <= at <= e['tick'] and checksum.isdigit(), (path, i, 'dibujo'))
            tick = at
            draws += 1
        tick = e['tick']
        ensure(after['tick'] == tick, (path, i, 'paso posterior'))
        ensure(before['tick'] in ((tick-1, tick) if kind == 'room' else (tick,)), (path, i, 'paso previo'))
        for state in (before, after):
            ensure(1 <= state['verb'] <= 13 and 'x' in state['hero'] and 'y' in state['hero'], (path, i, 'orden'))
            ensure(len(state['rng']['script']) == 2, (path, i, 'azar'))
        if last and kind != 'room' and last['tick'] == tick and not e['draws']:
            ensure(last == before, (path, i, 'estado discontinuo'))
        if kind == 'start':
            ensure(i == 0 and tick == 0 and after['room'] == 38, (path, 'inicio'))
            start = e
        elif kind == 'room':
            ensure(before['room'] == transitions[-1][1] and after['room'] != before['room'], (path, i, 'transición'))
        elif kind == 'save':
            ensure(before == after, (path, i, 'guardado con efectos'))
            saved = (e['save_id'], e['apply']) if e['ok'] else None
        elif kind == 'load':
            ensure(e['ok'] and saved == (e['save_id'], e['apply']), (path, i, 'carga sin guardado'))
            saved = None
            if e['apply']:
                loads.append([tick, after['room']])
            else:
                ensure(before == after, (path, i, 'copia de prueba con efectos'))
        elif kind in ('click', 'cursor'):
            ensure(0 <= e['x'] < 320 and 0 <= e['y'] < 200, (path, i, 'coordenadas'))
            ensure(e['world_x'] == before['camera']+e['x'], (path, i, 'cámara'))
        elif kind == 'end':
            end = e
        else:
            ensure(kind in ('key', 'skip'), (path, i, kind))
        if kind in ('start', 'room'):
            transitions.append([tick, after['room']])
        if after['crew'] != mask:
            change = after['crew'] ^ mask
            ensure(change in (1, 2, 4) and after['crew'] > mask, (path, i, 'recluta'))
            crew += {1: 'C', 2: 'M', 4: 'O'}[change]
            mask = after['crew']
        counts[kind] += 1
        last = after
    ensure(start and end and last['room'] == 159, (path, 'falta completar el recorrido'))
    route, order, reloads = start['route'], start['order'], start['reloads']
    ensure(all(start[k] == end[k] for k in ('route', 'order', 'reloads')), (path, 'cabecera'))
    ensure(crew == order and len(loads) == 3*int(reloads), (path, crew, order, loads))
    default = not reloads and order == FIRST[route]
    name = 'rutas' if default else 'tripulaciones'
    archive = ARCHIVE / (name+'-1.3.3.json')
    reference = json.loads(archive.read_text(encoding='utf-8'))
    if not default:
        reference = reference['orders'][order]
    expected = reference['routes'][ROUTES[route]]
    archived, old_visits = normalize_duels(expected)
    aligned, visits = normalize_duels(transitions)
    if not measure or old_visits == visits:
        archived, aligned = expected, transitions
    else:
        ensure(old_visits and visits, (path, 'falta el duelo con Carla'))
    if measure:
        archived = early_chicken(archived, order)
    ensure([r for t, r in archived] == [r for t, r in aligned], (path, 'salas distintas del archivo'))
    changes = [[i, r, a, b] for i, ((a, r), (b, _)) in enumerate(zip(archived, aligned))
               if a is not None and a != b]
    if not measure:
        ensure(not changes, (path, 'diferencia de paso', changes[:3]))
    with path.open('rb') as raw:
        digest = hashlib.sha256()
        for chunk in iter(lambda: raw.read(1024*1024), b''):
            digest.update(chunk)
    return dict(file=path.name, sha256=digest.hexdigest(), route=route, order=order, reloads=reloads,
                load_points=loads, ticks=tick,
                locations=len(transitions), inputs=sum(counts[c] for c in CONTROLS), events=dict(counts),
                draws=draws, archive=archive.name, changed_ticks=changes,
                archive_duels=old_visits, duels=visits, room_ticks=transitions)


def validate_frames(folder, requested, indexed):
    for stem in requested:
        rgb = (folder/(stem+'.rgb')).read_bytes()
        ensure(len(rgb) == 320*200*3, ('RGB', stem))
        if indexed:
            indices = (folder/(stem+'.idx')).read_bytes()
            palette = (folder/(stem+'.pal')).read_bytes()
            ensure(len(indices) == 320*200 and len(palette) == 256*3, ('índices', stem))
            colors = [palette[i:i+3] for i in range(0, 768, 3)]
            ensure(rgb == b''.join(colors[i] for i in indices), ('color', stem))


def replay(executable, path, frame_args):
    start = next(read(path))
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        cmd, result = Path(tmp)/'inputs.tsv', Path(tmp)/'replay.jsonl'
        commands(path, cmd)
        run(executable, start['route'], start['order'], start['reloads'], result,
            frame_args + ['--entrada', str(cmd)])
        with path.open('rb') as original, result.open('rb') as repeated:
            n = 0
            while True:
                a, b = original.readline(), repeated.readline()
                ensure(a == b, (path, 'divergencia en reproducción', n))
                if not a:
                    break
                n += 1
    print('Reproducción idéntica', path.name, n, 'eventos', flush=True)


def run(executable, route, order, reloads, destination, extra):
    command = [str(executable.resolve()), '--ruta', route, '--orden', order, '--salida', str(destination)]
    if not reloads:
        command.append('--sin-recargas')
    command.extend(extra)
    result = subprocess.run(command, capture_output=True)
    if result.returncode:
        raise RuntimeError(f'{command} ({result.returncode})\n'+
                           (result.stdout[-600:]+result.stderr[-1100:]).decode('utf-8', 'replace'))
    return result.stdout.decode('utf-8')


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('executable', type=Path)
    parser.add_argument('--ruta', choices=(*ROUTES, 'ambas'), default='ambas')
    parser.add_argument('--orden', choices=(*ORDERS, 'todos'))
    parser.add_argument('--sin-recargas', action='store_true')
    parser.add_argument('--dir', type=Path, default=ROOT/'build/recorrido-vga')
    parser.add_argument('--resumen', type=Path)
    parser.add_argument('--medir', action='store_true',
                        help='Medir desfases y reintentos de Carla respecto a 1.3.3')
    parser.add_argument('--entrada', type=Path, help='Reproducir y comparar un JSONL existente')
    parser.add_argument('--validar-matriz', action='store_true',
                        help='Reproducir los 24 archivos ya grabados en --dir')
    parser.add_argument('--fotogramas', type=Path)
    parser.add_argument('--indices', action='store_true')
    for key in ('tick', 'seq', 'previo'):
        parser.add_argument('--'+key, type=int, action='append', default=[])
    args = parser.parse_args()
    routes = tuple(ROUTES) if args.ruta == 'ambas' else (args.ruta,)
    orders = ORDERS if args.orden == 'todos' else (args.orden,)
    selected = []
    for key, prefix in (('tick', 'tick'), ('seq', 'after'), ('previo', 'before')):
        for index in getattr(args, key):
            selected.append(('--'+key, str(index), f'{prefix}-{index}'))
    if (selected or args.indices) and not args.fotogramas:
        parser.error('Especifica --fotogramas para elegir la carpeta de imágenes')
    if selected and not args.entrada and len(routes)*len(orders) != 1:
        parser.error('Selecciona una sola ruta y un solo orden para capturar imágenes')
    extra = []
    if selected:
        extra = ['--fotogramas', str(args.fotogramas)]
        for flag, index, _ in selected:
            extra.extend((flag, index))
        if args.indices:
            extra.append('--indices')
    results = []
    if args.validar_matriz:
        if args.entrada or selected or args.orden or args.sin_recargas or args.ruta != 'ambas':
            parser.error('--validar-matriz usa las dos rutas y los seis órdenes ya grabados en --dir')
        for route in ROUTES:
            for order in ORDERS:
                for suffix in ('continua', 'recargas'):
                    path = args.dir/f'{route}-{order}-{suffix}.jsonl'
                    result = verify(path, measure=args.medir)
                    ensure((result['route'], result['order'], result['reloads']) ==
                           (route, order, suffix == 'recargas'), (path, 'nombre incorrecto'))
                    replay(args.executable, path, [])
                    results.append(dict(result, identical_replay=True))
    elif args.entrada:
        result = verify(args.entrada, measure=args.medir)
        replay(args.executable, args.entrada, extra)
        results.append(dict(result, identical_replay=True))
    else:
        args.dir.mkdir(exist_ok=True, parents=True)
        for order in orders:
            for route in routes:
                reloads = bool(order and not args.sin_recargas)
                chosen = order or FIRST[route]
                suffix = 'recargas' if reloads else 'continua'
                path = args.dir/f'{route}-{chosen}-{suffix}.jsonl'
                log = run(args.executable, route, chosen, reloads, path, extra)
                path.with_suffix('.log').write_text(log, encoding='utf-8')
                result = verify(path, measure=args.medir)
                results.append(result)
                print(path.name, result['inputs'], 'entradas,', result['locations'], 'ubicaciones,',
                      len(result['changed_ticks']), 'diferencias de paso', flush=True)
    if selected:
        validate_frames(args.fotogramas, [t[2] for t in selected], args.indices)
    if args.resumen:
        args.resumen.write_text(json.dumps(results, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
