"""Compara el texto VGA de los actores con la fuente editable y su máscara."""
import argparse
import json
import subprocess
from struct import pack

from PIL import Image

from reloj_mirador import DS, ROOT, message_clock, pages, require


def samples(records):
    for x, _, line, _ in pages(records[38, 'LS_0203'][2][7:]):
        yield x, 106, 0, 7 if x == 107 else 15, line
    dock = json.loads((ROOT / 'game/dialogues/muelle.json').read_bytes())
    for key, messages in dock.items():
        if key.startswith('poster'):
            for line in messages:
                for x, y in ((100, 76), (268, 132), (303, 106), (400, 132)):
                    yield x, y, 144, 15, line.encode('cp850')

    vendor = json.loads((ROOT / 'game/dialogues/vendedor.json').read_bytes())
    for messages in vendor.values():
        for line in messages:
            yield 323, 117, 160, 12, line.replace('\n', '\r').replace('™', '\x0f').encode('cp850')


def reference(cases=samples):
    cpu, records, run, word, _ = message_clock(draw=True)
    cpu.mem_map(0x50000, 0x20000)

    def w(k, v):
        cpu.mem_write(DS + k, pack('<H', v & 65535))

    # La fuente ya está cargada. Omitir la selección de pantalla y el aviso
    # de región sucia. Conservar el dibujo y la escritura de la máscara.
    cpu.mem_write(0xacb2, b'\xeb\x27')
    cpu.mem_write(0xe4c6, b'\xcb')
    w(0x3b9c, 144)
    w(0x6f70, 0x5000)
    w(0x6f90, 0x6000)
    w(0x1ff6, 1)
    w(0x7762, 1)
    run(0xa4e, 0xa54)
    for x, y, camera, ink, raw in cases(records):
        w(0x3d1c, x)
        w(0x3d90, y)
        w(0x21dc, camera + 160)
        run(0xa309, 0xa36e)
        w(0x3e92, word(0x5108))
        w(0x3e9e, word(0x536c))
        cpu.mem_write(DS + 0x3246, b'\1')
        cpu.mem_write(DS + 0x6156, b'\0')
        cpu.mem_write(DS + 0x38bc, bytes([ink]))
        script = raw.replace(b'\r', b'\xff\x01')
        if b'\r' in raw:
            require(script in records[35, 'LS_0218'][2], 'salto de la oferta del mapa')
        cpu.mem_write(DS + 0x2fd2, script + b'\0')
        cpu.mem_write(0x50006, bytes([254]) * 46080)
        cpu.mem_write(0x60006, bytes(5760))
        run(0xa422, 0xa4f2)
        buf = cpu.mem_read(0x50006, 46080)
        pixels = {i: c for i, c in enumerate(buf) if c != 254}
        mask = bytearray(5760)
        for i in pixels:
            mask[i // 8] |= 128 >> (i % 8)
        require(mask == cpu.mem_read(0x60006, 5760), ('máscara', raw))
        lines = bytes(cpu.mem_read(DS + 0x2fd2, len(script))).replace(b'\xff\x01', b'\r').decode('cp850').split('\r')
        yield x, y, camera, ink, raw, lines, pixels


def main():
    glyphs = json.loads((ROOT / 'assets/fonts/1.json').read_bytes())['glyphs']
    atlas = Image.open(ROOT / 'assets/fonts/1.png').convert('RGBA').getchannel('A')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('motor', nargs='?', help='Ejecutable de prueba marcha_sala')
    args = parser.parse_args()
    inputs, frames = [], []
    total = count = rows = 0
    for x, y, camera, ink, raw, lines, pixels in reference():
        center = max(80, min(x - camera, 240))
        top = max(1, y - 80)
        limit = 2 * min(center, 318 - center) - 1
        wrapped = []
        for paragraph in raw.decode('cp850').split('\r'):
            line, *tokens = paragraph.split(' ')
            for token in tokens:
                candidate = line + ' ' + token
                if line and sum(glyphs[c]['w'] for c in candidate) > limit:
                    wrapped.append(line)
                    line = token
                else:
                    line = candidate
            wrapped.append(line)
        require(wrapped == lines, (limit, wrapped, lines))
        expected = {}
        for line in lines:
            left = center - (1 + sum(glyphs[c]['w'] for c in line)) // 2
            for c in line:
                g = glyphs[c]
                for dy in range(g['h']):
                    for dx in range(g['w']):
                        if atlas.getpixel((g['u'] + dx, g['v'] + dy)):
                            expected[(top + dy + g['y']) * 320 + left + dx + g['x']] = ink
                left += g['w']
            top += 8
        require(expected == pixels, (raw, lines, len(expected), len(pixels), min(expected), min(pixels)))
        codes = list(map(ord, raw.decode('cp850').replace('\r', '\n').replace(chr(15), '™')))
        inputs.append(' '.join(map(str, (x, y, camera, ink, len(codes), *codes))))
        frames.append(pixels)
        total += len(pixels)
        rows += len(lines)
        count += 1
    if args.motor:
        result = subprocess.run([args.motor, '--texto'], input='\n'.join(inputs)+'\n',
                                capture_output=True, text=True, check=True)
        for case, frame, line in zip(inputs, frames, result.stdout.splitlines(), strict=True):
            data = iter(map(int, line.split()))
            actual = dict(zip(data, data, strict=True))
            require(actual == frame, (case, len(actual), len(frame)))
        print('C++ coincide con DOS')
    print(f'{count} mensajes, {rows} líneas, {total} píxeles VGA y sus máscaras')


if __name__ == '__main__':
    main()
