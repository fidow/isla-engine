"""Contrasta el primer plano de Elaine con los bloques físicos de la sala 23."""
from pathlib import Path
from PIL import Image
from bloques import index_disks, require


def verify():
    root = Path(__file__).resolve().parents[1]
    disks = index_disks(root / 'MONKEY')

    def body(name):
        return disks[23, name][2][6:]

    def word(value):
        return value.to_bytes(2, 'little')

    def clear(obj):
        return b'\x07' + word(obj) + b'\x00'

    def draw(obj):
        return b'\x05' + word(obj) + word(255) * 2

    objects = (943, 954, 955, 956)
    require(body('EN') == b''.join(map(clear, objects)) + b'\x00', 'entrada 23')
    for obj in objects:
        oc = body(f'OC_{obj:04}')
        bounds = (8 * oc[3], 8 * oc[4], 8 * oc[5], oc[11] & 248)
        require(bounds == ((56, 40, 96, 80) if obj == 943 else (72, 56, 80, 16)), obj)
        with Image.open(root / f'assets/objects/0023-{obj:04}.png') as image:
            require(image.size == bounds[2:], obj)

    frames = b''.join(b'\x80' + draw(i) for i in (955, 956, 955, 954))
    require(body('LS_0200') == b'\xc8' + frames + bytes.fromhex('2e 1e 00 00 a0'), 'LS 200')
    script = body('SC_0116')
    # WaitForMessage, startScript, breakHere, isScriptRunning y salto hasta el final.
    wait = bytes.fromhex('ae 02 0a c8 ff 80 68 00 00 c8 28 00 00 f6 ff')
    require(script.count(wait) == 7, 'número de parpadeos')
    for pc in (0x61, 0x1b5, 0x313, 0x51f, 0x57f, 0x5d0, 0x743):
        require(script.startswith(wait, pc - 2), hex(pc))
    require(script[0x5b0:0x5bc] == bytes.fromhex('2e 3c 00 00') + draw(943) + b'\x80', 'sonrisa')
    require(script[0x6f9:0x6ff] == clear(943) + b'\x80\x80', 'fin de sonrisa')
    print('Sala 23 verificada, cuatro imágenes, siete parpadeos y sonrisa.')


if __name__ == '__main__':
    verify()
