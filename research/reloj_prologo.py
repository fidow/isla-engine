"""Mide el prólogo VGA con la planificación de la edición local y el reloj AD."""
from pathlib import Path
from argparse import ArgumentParser
from subprocess import check_output
import json
from prologo import listado
from reloj_sonidos import trace, require, DS
from cartela_vga import CaptionVGA

ROOT = Path(__file__).resolve().parents[1]


def music(units):
    # La sonda de partituras registra el cierre del 110 al pulso 32706.
    pulses = units * 1193182 // (60 * 2521) * 193 // 256
    return pulses // 120, pulses < 32706


def schedule(video):
    code = listado(149)
    pcs = [int(x, 16) for x in code]
    # Se conserva el flujo de control y se omiten las operaciones de vídeo.
    # En 0A21 se sustituye isSoundRunning por la medida del tema 110.
    skip = {pc: end for pc, end in zip(pcs, pcs[1:])
            if code[f"{pc:04X}"].startswith(("print(", "InitCharset(", "drawObject("))}
    skip.update({0x51: 0x56, 0x7f: 0x84, 0xed: 0xf0, 0xa21: 0xa26})
    skips = {149: skip, 204: {0xa: 0xe}, 203: {8: 0x3c, 0x4e: 0x66}, 202: {0x14: 0x3b, 0x57: 0x5e}}
    _, events = trace(10, 149, 1010, skips, video=video, start=0x20, music=music, stop=(149, 0xa2b))
    times = {pc: t for t, script, pc, *_ in events if script == 149}
    require([times[x] for x in (0x51, 0xed, 0x190, 0xa2b)] == [81, 280, 616, 2752], times)
    starts = [(t, x) for t, script, pc, x, *_ in events[:-1] if script == 203 and pc == 8]
    require(starts == [(133, 354), (138, 374), (141, 389), (143, 393), (148, 415), (156, 446),
                       (163, 478), (173, 511), (176, 529), (186, 561), (193, 591)], starts)
    ends = [(t, x) for t, script, pc, x, *_ in events[:-1] if script == 203 and pc == 0x4e]
    require(ends == [(t + 45, x) for t, x in starts], ends)
    clouds = [(t, x) for t, script, pc, actor, _, _, x, *_ in events[:-1]
              if script == 202 and pc == 0x57 and actor == 7]
    check = [(t, 123 - (t-280)//9) for t in range(280, 2752, 9)] if video != 4 else []
    require(clouds == [(t, x & 65535) for t, x in check], (len(clouds), clouds[:2], clouds[-2:]))
    cards = json.loads((ROOT/'game/dialogues/prologo.json').read_bytes())['cards']
    begin = [times[int(card['offset'], 16)] for card in cards]
    finish = [times[i] for i in (0x134, 0x15a, 0x205, 0x26d, 0x3b9, 0x430, 0x4b7, 0x55a,
                                 0x5e6, 0x654, 0x674, 0x6ea, 0x7cf, 0x88d, 0x936, 0x98e, 0xa16)]
    print('Modo', video, 'cartelas', list(zip(begin, finish)), 'fin', times[0xa2b])
    return list(zip(begin, finish))


def captions():
    vga = CaptionVGA()
    # Cada tarjeta comienza en una pantalla limpia. A4B7 alinea su primer
    # glifo al origen. Saltar la restauración de la región anterior en A624.
    from unicorn import UC_HOOK_CODE
    def fresh(cpu, *_):
        cpu.mem_write(DS+0x3246, b'\0')
    vga.cpu.hook_add(UC_HOOK_CODE, fresh, begin=0xa422, end=0xa422)
    vga.cpu.mem_write(0xa624, b'\xcb')
    cards = json.loads((ROOT/'game/dialogues/prologo.json').read_bytes())['cards']
    script = vga.records[10,'SC_0149'][2][6:]
    for card in cards:
        font = card['font']
        vga.w(0x6f96 + 4*(font-1), 0)
        vga.w(0x6f98 + 4*(font-1), 0x4800)
        vga.cpu.mem_write(0x48006, (ROOT/f'MONKEY/90{font}.LFL').read_bytes()[21:])
        vga.cpu.mem_write(DS+0x563f, bytes([font]))
        offsets = (0x2c3,0x316,0x369) if card['offset']=='02C3' else (int(card['offset'],16),)
        for offset, text in zip(offsets, card['variants'], strict=True):
            at = script.index(b'\x0f',offset)+1
            raw = script[at:script.index(0,at)]
            require(raw.removesuffix(b'\xff\x02').replace(b'\xff\x01',b'\n').decode('cp850')==text,offset)
            vga.w(0x536c,card['y'])
            _, _, pixels = vga.draw(raw, 160, card['y'], card['ink'], center=True)
            yield 'texto', pixels
    aerial = vga.records[78,'SC_0134'][2][6:]
    vga.w(0x536c, 160)
    _, _, pixels = vga.draw(aerial[0x61:0x6b], 160, 160, 15, center=True)
    yield 'blimp', pixels
    vga.w(0x6f9a,0)
    vga.w(0x6f9c,0x4800)
    vga.cpu.mem_write(0x48006,(ROOT/'MONKEY/902.LFL').read_bytes()[21:])
    vga.cpu.mem_write(DS+0x563f,b'\x02')
    for room, offset in ((43,0x20),(59,0x34),(32,0x41),(83,0x41)):
        x = int.from_bytes(aerial[offset+3:offset+5],'little')
        y = int.from_bytes(aerial[offset+8:offset+10],'little')
        raw = aerial[0x8e:0x94]
        require(raw==b'KABOOM',(raw,x,y))
        vga.w(0x536c,y)
        _, _, pixels = vga.draw(raw,x,y,11,center=True)
        yield 'boom '+str(room), pixels


def backdrops():
    from objetos_dos import Sprite, cut
    from bloques import children
    from seleccion_dos import SeleccionDOS
    from planos_vga import masks, unpack_pixels
    data = list(children(SeleccionDOS(10).room, 6))
    bg = next(body for _, tag, body in data if tag == b'BM')[6:]
    bm = unpack_pixels(bg, 640, 200)
    plane = next(masks(bg, 640, 200))
    (x, y, width, height), _, tile, colors = cut(10, 113)
    oi = next(body for _, tag, body in data if tag == b'OI' and body[6:8] == b'q\0')[8:]
    patch = next(masks(oi, width, height))
    for tick in (81, 280, 343, 615, 616, 850, 1444, 2146, 2647):
        camera = 320 if tick == 81 else 0
        frame = bytearray().join(bm[i+camera:i+camera+320] for i in range(0, len(bm), 640))
        mask = bytearray().join(plane[i:i+40] for i in range(0, len(plane), 80))
        if tick >= 616:
            for j in range(height):
                p = (y+j)*320+x
                frame[p:p+width] = tile[j*width:(j+1)*width]
                mask[p//8:(p+width)//8] = patch[j*width//8:(j+1)*width//8]
        if tick >= 280:
            for n in range(3):
                left = 123 + 120*n - (tick-280)//9
                cloud = Sprite(10, 59, left, 84, 2, mask=bytes(mask[:5760]))
                cloud.pose(4+n)
                for i, index in enumerate(cloud.draw()):
                    if index != cloud.empty:
                        frame[i] = index
        yield tick, b''.join(colors[index] for index in frame)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--comparar', type=Path, help='Ejecutable nativo de tests/isla.cpp')
    args = parser.parse_args()
    rows = []
    if args.comparar:
        rows = check_output([args.comparar, '--prologo-vga'], text=True).splitlines()
    for mode in (13, 4):
        times = schedule(mode)
        if args.comparar:
            row = rows.pop(0).split()
            require(row[:2] == ['reloj', str(mode)], row[:2])
            require(list(map(int, row[2:])) == [t for pair in times for t in pair]+[2752], mode)
    amount = count = 0
    for name, pixels in captions():
        if args.comparar:
            label = name.split()
            row = rows.pop(0).split()
            require(row[:len(label)] == label, name)
            actual = {int(i)//256: int(i)%256 for i in row[len(label):]}
            diff = sum(actual.get(i) != pixels.get(i) for i in set(pixels)|set(actual))
            require(not diff, (name, count, diff))
        if name == 'texto':
            amount += len(pixels)
            count += 1
        elif name == 'blimp':
            print('SC 134, Blimp-Cam', len(pixels), 'píxeles.')
        else:
            require(len(pixels) == 385, name)
    require(count == 19, 'variantes SC 149')
    print(count, 'textos en fuentes 2 y 4,', amount, 'píxeles. SC 134, 4 pruebas de 385 píxeles.')
    total = 0
    for tick, expected in backdrops():
        if args.comparar:
            label, step, raw = rows.pop(0).split()
            require(label == 'fondo' and int(step) == tick, tick)
            actual = bytes.fromhex(raw)
            require(len(actual) == len(expected), tick)
            diff = sum(actual[i:i+3] != expected[i:i+3] for i in range(0, len(actual), 3))
            require(not diff, (tick, diff))
        total += len(expected)//3
    require(not rows, 'salidas adicionales')
    print('9 fotogramas de fondo,', total, 'píxeles RGB.',
          'Sin diferencias con el motor.' if args.comparar else 'Solo copia local.')


if __name__ == '__main__':
    main()
