"""Compara el recorrido del motor con una traza ya capturada por partida_web.py."""
import argparse
from itertools import groupby, zip_longest
import json
from pathlib import Path
import subprocess


def require(expression, message):
    if not expression:
        raise ValueError(message)


def sequence(values):
    return [key for key, _ in groupby(values)]


def compare(label, reference, current):
    for i, (a, b) in enumerate(zip_longest(reference,current),1):
        require(a == b, f'{label} [{i}], observado {a}, motor {b}')
    require(reference, f'{label}, sin observaciones')
    return len(reference)


def position(q):
    return (*q['actors'][0][2:5],q['cam'])


def load(path):
    if path.is_dir():
        path = path / 'traza.jsonl'
    with path.open(encoding='utf-8') as stream:
        events = [json.loads(row) for row in stream]
    require(events[0]['type']=='start' and events[-1]['type']=='done', 'Traza incompleta')
    images = [q for q in events if q['type']=='frame']
    for i,q in enumerate(images,1):
        require(q['frame']==i and 'image' in q, f'Salta el repintado {i}')
        if events[0]['frames'] and q['room'] != 90:
            png = path.parent / f'vga-{i:05d}.png'
            with png.open('rb') as src:
                require(src.read(24)[16:] == bytes.fromhex('00000140000000c8'),str(png))
    require(len(images)==events[-1]['frame'], 'Faltan repintados')
    late = [q for q in events if q['type']=='late']
    # Un cambio de sala a mitad de ciclo puede registrar dos lecturas del mismo
    # reloj. La primera ya ha liberado el control de la sala saliente.
    latest = [q for i,q in enumerate(late)
              if i+1 == len(late) or q['tick'] != late[i+1]['tick']]
    marks = {q['name']:q for q in events if q['type']=='mark'}
    return events,images,latest,marks


def dialog(ref, game):
    pages = []
    for a,b in zip(ref,ref[1:]):
        if b['voice'] in (1,2) and (b['voice']!=a['voice'] or b['msg']>a['msg']):
            pages.append((b['voice'],3*((b['msg']+5)//6)))
    native = [(b[11],b[12]) for a,b in zip(game,game[1:]) if b[13] > a[13]]
    require(len(pages)==25,'Se esperaban 25 páginas')
    compare('Páginas y contadores de lectura nominales', pages,native)
    voices = sequence(q['voice'] if q['voice'] in (1,2) else 0 for q in ref)
    compare('Voces y silencios',voices,sequence(q[11] for q in game))
    compare('Giros del vigía',sequence(q['actors'][1][4] for q in ref),sequence(q[9] for q in game))
    poses = []
    for pose in (7,8):
        old = sum(q['actors'][0][5]==pose for q in ref)
        new = sum(q[7]==pose for q in game)
        require(old==6 and new==18, f'Duración de la pose {pose}')
        poses.append((pose,old,new))
    return dict(pages=len(pages),turns=sum(bool(i) for i in voices),poses=poses)


def prologue(late, binary):
    # PC de SC 149 después de imprimir cada cartel, incluidos los tres textos
    # alternativos de 02C3, que confluyen en 03B9.
    labels = (0x12d,0x15a,0x205,0x26d,0x3b9,0x430,0x4b7,0x55a,0x5ba,
              0x628,0x674,0x6ea,0x7a3,0x861,0x90a,0x98e,0xa16)
    seen = {}
    for q in late:
        if q['room']!=10:
            continue
        for _,script,_,pc,_ in q['slots']:
            if script==149 and pc in labels and q['rect'][0]>=0:
                seen.setdefault(pc,q)
    require(tuple(seen)==labels,'Faltan cartelas o su orden cambió')
    args = [str(binary.resolve()),'--prologo']
    native = [tuple(map(int,row.split())) for row in subprocess.check_output(args,text=True).splitlines()]
    require(len(native)==len(labels)+1 and native[-1][1]==-1,'Prólogo incompleto')
    compare('Orden y fila de las cartelas',
            [(i,q['rect'][1]) for i,q in enumerate(seen.values())],
            [(i,y) for _,i,y in native[:-1]])
    compare('Cámara del prólogo',sequence(q['cam'] for q in late if q['room']==10),[320,0])
    markers = [q['vars']['14'] for q in seen.values()]
    # Mismo reloj de AD usado por research/reloj_prologo.py, en pasos a 30 Hz.
    expected = [tick*1193182//(30*2521)*193//256//120 for tick,_,_ in native[:-1]]
    return dict(cards=len(labels),steps=native[-1][0],marker_delta=[a-b for a,b in zip(markers,expected)])


def compare_route(game, late, full):
    results = {}
    for room in ([38,96,33,28] if full else [33,28]):
        ref = [q for q in late if q['room']==room]
        native = [q for q in game if q[3]==room]
        require(ref and native, f'Falta la sala {room}')
        # En la cartela el actor no se dibuja y no se toma su posición como prueba.
        stats = dict(cycles=len(ref),steps=len(native))
        if room!=96:
            stats['positions'] = compare(f'Sala {room}, X Y orientación cámara',
                                         sequence(position(q) for q in ref),
                                         sequence((*q[4:7],q[10]) for q in native))
        compare(f'Sala {room}, control',sequence(q['userput'] for q in ref),
                sequence(q[15] for q in native))
        if room==38:
            stats.update(dialog(ref,native))
        if room==33:
            compare('Apertura de la puerta',sequence((q['door']>>4)&1 for q in ref),
                    sequence(q[14] for q in native))
            stats['arrival'] = next(i+1 for i,q in enumerate(ref)
                                    if position(q)[:2]==(346,133))
            native_cycles = native[::3][:stats['arrival']]
            compare('Pasos del primer paseo del muelle',
                    [position(q) for q in ref[:stats['arrival']]],
                    [(*q[4:7],q[10]) for q in native_cycles])
        if room==28:
            pan = [q for q in native if q[1]==9]
            stats['step180'] = pan[179][10]
            stats['end'] = next(q[2] for q in pan if q[10]==320)
        results[room] = stats
    return results

def metrics(events,images,late,marks):
    meta = events[0]
    summary = dict(route=meta['route'],cycles=meta['cycles'],fast=meta['fast'],
                   repaints=len(images),sampled_cycles=len(late))
    starts = [(q['room'],q['ms']) for q in events if q['type']=='cycle']
    entries = [(n,next(stream)[1]) for n,stream in groupby(starts,lambda v:v[0])]
    summary['room_ms'] = {a:d-b for (a,b),(_,d) in zip(entries,entries[1:]) if a in (10,38,96,33,79)}
    if 'barrido-fin' in marks:
        require(position(marks['barrido-fin'])==(330,137,2,320), 'El barrido no terminó')
        click = next(q['ms'] for q in reversed(events) if q['type']=='event' and
                     q.get('down') and 'button' in q and q['ms'] < marks['barrido-6s']['ms'])
        summary['pan'] = dict(first_ms=next(q['ms']-click for q in images
                                             if q['ms']>=click and q['cam']==8),
                              at_6s=marks['barrido-6s']['cam'],
                              last_ms=next(q['ms']-click for q in images
                                           if q['ms']>=click and q['cam']==320))
    if meta['route']=='guardar':
        pre,post = marks['guardado'],marks['restaurado']
        require(position(pre)==position(post)==(66,126,1,0),'Posición tras F5')
        require(post['room']==28 and post['userput']==1 and post['door']==pre['door'],'Control tras F5')
        summary['restored'] = position(post)
    if meta['route']=='retrato':
        changes = [q for q in events if q['type']=='blocks' and q['room']==79 and (q['first'] or q['last'])]
        require(changes and marks['retrato']['effect']==128,'No se midió la disolución')
        start = changes[0]
        end = next(q for q in events if q['type']=='end' and q['ms']>start['ms'])
        require(marks['regreso']['room']==28 and marks['regreso']['effect']==129,'No regresó al bar')
        require(not any(q['type']=='blocks' and q['ms']>end['ms'] for q in events),'Otra disolución al salir')
        summary['dissolve'] = dict(ms=end['ms']-start['ms'],frames=end['frame']-start['frame'])
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('trazas',type=Path,nargs='+')
    parser.add_argument('--motor',type=Path,help='Ejecutable local compilado con partida_web.cpp')
    args = parser.parse_args()
    game = None
    if args.motor:
        lines = subprocess.check_output([str(args.motor.resolve())],text=True).splitlines()
        game = [tuple(map(int,line.split())) for line in lines]
    for path in args.trazas:
        log,frames,late,marks = load(path)
        result = metrics(log,frames,late,marks)
        if game and result['route']=='barrido':
            result['motor'] = compare_route(game,late,not result['fast'])
            if not result['fast']:
                result['motor'][10] = prologue(late,args.motor)
        print(json.dumps(result,ensure_ascii=False))


if __name__ == '__main__':
    main()
