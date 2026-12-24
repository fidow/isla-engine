"""Voces de la taberna. Comparar con prueba_taberna --voces y la copia local."""
import argparse
from collections import Counter
from pathlib import Path
from struct import pack
import subprocess

from reloj_barco import timeline
from reloj_mirador import DS, ROOT, message_clock, require


def offsets(code, marker):
    pc = code.find(marker)
    while pc >= 0:
        yield pc
        pc = code.find(marker, pc + len(marker))


def decode(data):
    return data.decode('cp850').replace('\x0f', '™')


class Voices:
    def __init__(self):
        self.cpu, self.records, self.run, self.word, _ = message_clock(draw=True)
        self.cpu.mem_map(0x50000, 0x20000)
        # SC 17, InitCharset(2). Mantener la fuente ya cargada al dibujar
        # y omitir la notificación de área sucia, como en texto_actores.py.
        self.cpu.mem_write(DS + 0x6f9a, pack('<HH', 0, 0x4c00))
        self.cpu.mem_write(0x4c006, (ROOT / 'MONKEY/902.LFL').read_bytes()[21:])
        self.dispatch(self.script(10, 'SC_0017'), 0x151)
        require(self.word(0x742a) == 2, 'fuente de diálogo')
        self.cpu.mem_write(0xacb2, b'\xeb\x27')
        self.cpu.mem_write(0xe4c6, b'\xcb')
        self.w(0x3b9c, 144)
        self.w(0x6f70, 0x5000)
        self.w(0x6f90, 0x6000)
        self.w(0x1ff6, 1)
        self.w(0x7732, 1)
        self.run(0xa4e, 0xa54)
        self.base = bytes(self.cpu.mem_read(DS, 65536))
        self.regs = self.cpu.context_save()

    def w(self, address, value):
        self.cpu.mem_write(DS + address, pack('<H', value))

    def b(self, address, value):
        self.cpu.mem_write(DS + address, bytes([value]))

    def script(self, room, name):
        start = {'SC': 6, 'LS': 7, 'OC': 0}[name[:2]]
        return self.records[room, name][2][start:]

    def dispatch(self, code, pc):
        self.cpu.mem_write(0x40000, code)
        self.cpu.mem_write(DS + 0x6f5a, pack('<HH', pc, 0x4000))
        self.run(0x64fe, 0x652a)
        return self.word(0x6f5a)

    def clear(self):
        # El fondo se ha sustituido por el índice libre 254. La restauración
        # del rectángulo anterior no debe introducir píxeles de la otra página.
        self.w(0x4ec2, 65535)
        self.cpu.mem_write(0x50006, b'\xfe' * 46080)
        self.cpu.mem_write(0x60006, bytes(5760))

    def reset(self, room, hero=(0, 0), camera=0):
        self.cpu.context_restore(self.regs)
        self.cpu.mem_write(DS, self.base)
        self.w(0x7740, room)
        self.b(0x4f78, room)
        self.b(0x2e92, 1)
        for n, x, y, ink in ((3, 440, 132, 14), (1, *hero, 15)):
            self.b(0x5be7 + n, room)
            self.w(0x3d1a + 2*n, x)
            self.w(0x3d8e + 2*n, y)
            self.b(0x5359 + n, ink)
        for addr in (0x21dc, 0x3950, 0x30d2):
            self.w(addr, camera + 160)
        self.clear()

    def choice(self, text):
        # Copiar el rótulo original de VerbOps en la ranura de un verbo
        # habilitado. SC 14, 00F7 lee Local[1] y ejecuta printEgo(getVerb).
        self.b(0x769c + 1, 121)
        for addr in (0x2012, 0x5212):
            self.b(addr + 1, 0)
        self.cpu.mem_write(DS + 0x6fee + 4, pack('<HH', 0, 0x4100))
        self.cpu.mem_write(0x41006, text + b'\0')
        self.b(0x6000, 1)
        self.w(0x6242 + 34, 121)
        require(self.dispatch(self.script(10, 'SC_0014'), 0xf7) == 0xfe, 'SC 14')

    def frame(self):
        pixels = {i: c for i, c in enumerate(self.cpu.mem_read(0x50006, 46080)) if c != 254}
        mask = bytearray(5760)
        for i in pixels:
            mask[i // 8] |= 128 >> (i % 8)
        require(pixels and mask == self.cpu.mem_read(0x60006, 5760), 'máscara de voz')
        return pixels

    def pages(self, raw):
        for i, line in enumerate(raw.split(b'\xff\x03')):
            if i:
                # Continuar el mensaje por la ruta de A2CC cuando el reloj
                # llega a cero. DS:6156 conserva el índice del próximo glifo.
                require(self.word(0x4ddd) & 255 == 255, 'continuación')
                self.clear()
                self.w(0x5978, 0)
                self.cpu.ctl_remove_cache(0xa2cc, 0xa5d0)
                self.run(0xa2cc, 0xa4f2)
            steps = 3 * ((self.word(0x5978) + 5) // 6)
            yield decode(line), (steps, steps, self.frame())


def interviews(vm):
    for source, room in ((88, 79), (89, 81), (90, 82), (222, 28)):
        dog = source == 222
        code = vm.script(room, f'LS_{source:04}' if dog else f'SC_{source:04}')
        for player, marker in ((True, b'\xe4\0\x02'), (False, b'\x14\xff\x0f' if dog else b'\x14\xff\x01')):
            for pc in offsets(code, marker):
                if player:
                    require(code[pc - 6:pc] == b'\xfa\x64\0\x45\0\0', ('VerbOps', source, pc))
                elif not dog and code[pc + 3] == 15:
                    continue  # Restablecer el estilo al salir del retrato.
                index = pc + (3 if player or dog else 10)
                require(player or code[index - 1] == 15, ('texto', source, pc))
                raw = code[index:code.index(0, index)]
                if not raw.strip():
                    continue
                camera = 80 if dog and pc >= 0xec else 0
                vm.reset(room, camera=camera)
                vm.dispatch(code, 0 if dog else 0x28)
                if dog and pc >= 0xec:
                    vm.dispatch(code, 0xe4)
                if player:
                    vm.choice(raw)
                else:
                    require(vm.dispatch(code, pc) == index + len(raw) + 1, (source, pc))
                for line, values in vm.pages(raw):
                    if source == 88 and pc == 0x603:
                        # SC 88 pregunta por el verbo 123, pero el menú
                        # anterior solo puede registrar 120, 121, 122 y 124.
                        ids = {119 + code[p + 7] for p in offsets(code[:0x3b0], b'\xac\x64\0\x01\x78\0\x01')}
                        require(ids == {120, 121, 122, 124} and code[0x5fc:0x601] == b'\x48\xc1\0\x7b\0', ids)
                        print('SC 88, 0603. Sin opción 123, solo se mide el original.', values[0], 'pasos.')
                        continue
                    yield (source, int(player), camera, line), values


def chants(vm):
    code = vm.script(28, 'LS_0220')
    for pcs, clear, end in (((0x5f8, 0x61a, 0x641), 0x667, 0x674),
                            ((0x892, 0x8b9, 0x8d4), 0x8e7, 0x8f7),
                            ((0xfad, 0xfc3, 0xfdb), 0xff4, 0x1004)):
        vm.reset(28, (475, 138), 320)
        vm.dispatch(code, 0x10)
        for pc in pcs:
            resume = vm.dispatch(code, pc)
        frame = vm.frame()
        require(set(frame.values()) == {0, 9, 14, 13}, ('colores del coro', pcs))
        # El guion borra la frase con un espacio antes de la última cesión.
        require(code[clear:clear + 5] == b'\x14\xff\x0f \0', ('borrado', clear))
        skip = {clear: clear + 5}
        if end == 0x674:
            skip[0x66d] = 0x670
            events = timeline(28, 'LS_0220', resume, end, keep=[clear], skip=skip)
            period = events[-1][1]
        else:
            # El brindis y la risa ejecutan tres iteraciones con Local[2].
            skip[pcs[0]] = resume
            events = timeline(28, 'LS_0220', pcs[0] - 5, end, keep=skip, skip=skip)
            require([e[1] for e in events] == [0, 9, 12, 21, 24, 33, 36], events)
            period = events[2][1]
        label = decode(code[code.index(15, pcs[-1]) + 1:resume - 1].lstrip())
        visible = next(t for pc, t, *_ in events if pc == clear)
        yield (220, 0, 320, label), (period, visible, frame)


def gifts(vm):
    for source, pc, start, hero, camera in ((350, 0x30, 0x3a, (285, 135), 0),
                                            (350, 0x45, 0x47, (285, 135), 0),
                                            (332, 0x84, 0x87, (475, 138), 320)):
        vm.reset(28, hero, camera)
        code = vm.script(28, f'OC_{source:04}')
        stop = vm.dispatch(code, pc)
        require(code[start-1] == 15 and code[stop-1] == 0, (source, pc))
        for line, values in vm.pages(code[start:stop-1]):
            yield (source, int(pc == 0x45), camera, line), values


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('taberna', type=Path, nargs='?')
    args = parser.parse_args()
    expected = {}
    vm = Voices()
    for block in (interviews, chants, gifts):
        for key, values in block(vm):
            require(expected.setdefault(key, values) == values, ('duplicado', key))
    if args.taberna:
        rows = subprocess.check_output([str(args.taberna.resolve()), '--voces']).splitlines()
        seen = set()
        for row in rows:
            source, player, x, y, camera, duration, visible, length, *tail = map(int, row.split())
            key = source, player, camera, ''.join(map(chr, tail[:length]))
            if source in (350, 332):
                require((x, y, camera) == ((285, 135, 0) if source == 350 else (475, 138, 320)), key)
            require(key in expected and key not in seen, ('clave', key))
            seen.add(key)
            frame = dict(zip(tail[length::2], tail[length+1::2]))
            t, v, pixels = expected[key]
            require((t, v) == (duration, visible), ('plazo', key, t, v, duration, visible))
            require(frame == pixels, ('tinta', key, len(frame), len(pixels)))
        require(seen == set(expected), ('faltan páginas', set(expected) - seen))
        print('Coinciden los índices, las posiciones, los contornos y los plazos.')
    print('Mensajes por bloque', dict(Counter(k[0] for k in expected)))
    print(len(expected), 'mensajes y', sum(len(p) for _, _, p in expected.values()), 'píxeles.')


if __name__ == '__main__':
    main()
