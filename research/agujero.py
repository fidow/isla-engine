"""Compara el área del agujero con las capas y el dibujante VGA de DOS."""
import subprocess
import sys
from struct import pack

from PIL import Image
from unicorn.x86_const import (UC_X86_REG_BX, UC_X86_REG_DI, UC_X86_REG_SI,
                              UC_X86_REG_SP, UC_X86_REG_SS)

from bloques import require, transform
from capas_marcha import prepare_costume
from marcha import ROOT, prepare
from mascaras import planes
from planos_vga import unpack_pixels
from reloj_tesoro import measure
from texto_actores import reference as text_reference


# PC de la frase, siguiente orden y ciclos anteriores sin texto. En 011B
# se intercalan cinco cesiones antes de levantar la camiseta en 0120.
SPEECH = ((0xe, 0x35, 1), (0x9f, 0xc4, 1), (0xcc, 0xd7, 1), (0xde, 0xf4, 1),
          (0xf4, 0x120, 6), (0x134, 0x176, 1))


def spoken_lines(records):
    script = records[64, 'LS_0200'][2][7:]
    for start, _, _ in SPEECH:
        require(script[start:start+2] == b'\xd8\x0f', hex(start))
        x, y = (392, 108) if start == 0xe else (395, 140)
        yield x, y, 176, 15, script[start+2:script.index(0,start+2)]


def scenery():
    folder = ROOT/'src/salas/DISK_0005/LE/LF_0064/RO'
    disk = (ROOT/'MONKEY/DISK05.LEC').read_bytes().translate(transform)

    def decode(name, w, h):
        raw = (folder/name).read_bytes()
        require(raw in disk, name)
        data = raw[6 if name == 'BM' else 8:]
        return Image.frombytes('P', (w, h), unpack_pixels(data, w, h)), next(planes(data, w, h))

    bg, mask = decode('BM', 496, 144)
    palette = bytes.fromhex((folder/'PA.rgb').read_text('ascii'))
    bg.putpalette(palette)
    yield bg.copy(), mask.copy()
    for name, x, y, w, h in [('OI_0730', 352, 88, 96, 56), ('OI_0728', 360, 104, 72, 40)]:
        tile, plane = decode(name, w, h)
        if name == 'OI_0728':
            for image, patch in [(bg, tile), (mask, plane)]:
                require(image.crop((x,y,x+w,y+h)).tobytes() == patch.tobytes(), name)
        bg.paste(tile, (x, y))
        mask.paste(plane, (x, y))
    yield bg, mask


def reference(times):
    vm = prepare(392, 108, 2, 64, 0)
    cpu = vm.cpu
    cpu.mem_map(0x50000, 0x20000)

    def word(address, value):
        cpu.mem_write(vm.DS+address, pack('<H', value))

    def classes(*numbers):
        for number in numbers:
            cpu.reg_write(UC_X86_REG_SI, 1)
            cpu.reg_write(UC_X86_REG_DI, number)
            vm.run(0x9a58, 0x9aa9)

    word(0x2e92, 1)
    prepare_costume(vm, 1, 2)
    cpu.mem_write(0xe4c6, b'\xcb')
    word(0x3b9c, 144)
    word(0x6f70, 0x5000)
    word(0x6f90, 0x6000)
    word(0x6f2a, 5760)
    word(0x7742, 11)
    cpu.mem_write(vm.DS+0x557a, bytes([255])*16)
    rooms = list(scenery())
    # La introducción no alcanza la zona de tierra. Cotejar también sus
    # píxeles y el resto de páginas con la plantilla de la prueba web.
    sys.path.append(str(ROOT/'tests'))
    from tipografia import speech_pattern
    captions = []
    for (a, b, wait), result in zip(SPEECH, text_reference(spoken_lines, face=2), strict=True):
        x, y, camera, ink, raw, _, pixels = result
        pattern = speech_pattern(raw.decode('cp850'), x-camera, y-80)
        require({j*320+i: ink if c == 1 else 0 for (i,j), c in pattern.items()} == pixels,
                ('texto del tesoro', hex(a)))
        captions.append((times[a], times[b]-wait, pixels))
    print(len(captions), 'frases,', sum(len(p) for _,_,p in captions), 'píxeles con contorno')
    poses = {times[pc]: pose for pc, pose in [(0x35,6),(0x40,2),(0x176,6),(0x181,2),
                                              (0x1ee,9),(0x1f4,8),(0x202,7)]}
    pans = {times[pc]: target for pc, target in [(0x48,0),(0x8a,176),(0x189,0),(0x1ee,176)]}
    left = goal = 176
    for cycle in range(times[0x219]):
        goal = pans.get(cycle, goal)
        left += max(-8, min(8, goal-left))
        if cycle == times[0x54]:
            classes(150, 149)
            word(0x3d1c, 395)
            word(0x3d90, 140)
        if cycle == times[0x1ee]:
            classes(22, 21)
            word(0x3d1c, 392)
            word(0x3d90, 108)
        if cycle in (times[0x35],times[0x96],times[0x176]):
            word(0x2e92, 1)
            prepare_costume(vm, 1 if cycle == times[0x96] else 43, 2)
        for action in {
                0:[4],times[0x35]-1:[5],times[0x9f]:[4], times[0xc4]-1:[5], times[0xc4]:[11], times[0xcc]:[4],
                times[0xd7]-1:[5],times[0xd7]:[3], times[0xde]:[4], times[0xf4]-1:[5], times[0xf4]:[4],
                times[0x120]-6:[5], times[0x176]-1:[5], times[0x120]:[7], times[0x128]:[8],
                times[0x134]:[3,4]}.get(cycle, []):
            cpu.reg_write(UC_X86_REG_SP, 0xf000)
            cpu.mem_write(0x3f004, pack('<H', 4*action+2))
            vm.run(0xd80a, 0xd928)
        if cycle in poses:
            word(0x2e92, 1)
            cpu.reg_write(UC_X86_REG_SP, 0xf000)
            cpu.mem_write(0x3f004, pack('<H', 4*poses[cycle]+2))
            vm.run(0xd80a, 0xd928)
        hole = times[0x54] <= cycle < times[0x1ee]
        bg, mask = rooms[hole]
        crop = (left, 0, left+320, 144)
        frame = bg.crop(crop)
        # El fondo se reconstruye cada ciclo. Solicitar también el redibujado
        # de las poses estáticas y omitir solo el aviso de región sucia.
        cpu.mem_write(vm.DS+0x7713, b"\1")
        word(0x394a, left//8)
        cpu.mem_write(0x50006+left, frame.tobytes())
        cpu.mem_write(0x60006+5760+left//8, mask.crop(crop).tobytes())
        word(0x2e92, 1)
        cpu.reg_write(UC_X86_REG_BX, 1)
        cpu.reg_write(UC_X86_REG_SP, 0xf000)
        cpu.reg_write(UC_X86_REG_SS, vm.DS>>4)
        vm.run(0xb8d1, 0xb96f, limit=3000000)
        cpu.reg_write(UC_X86_REG_SS, 0x3000)
        require(cpu.mem_read(vm.DS+0x7708, 1)[0] == int(hole), ('plano', cycle))
        frame.frombytes(bytes(cpu.mem_read(0x50006+left, 320*144)))
        for start, stop, ink in captions:
            if start <= cycle < stop:
                for index, color in ink.items():
                    frame.putpixel((index % 320, index // 320), color)
        width = max(0, min(96, left+320-352))
        area = frame.crop((352-left, 70, 352-left+width, 144)).convert('RGB')
        yield cycle, left, area


def compare(rows):
    total = visible = 0
    times = dict(measure())
    for row, (cycle, left, expected) in zip(rows, reference(times), strict=True):
        t, camera, data = row.split(' ')
        require((cycle, left) == (int(t), int(camera)), ('cámara', cycle, left, camera))
        require(len(data) == 6*expected.width*expected.height, ('tamaño', cycle))
        if not expected.width:
            continue
        visible += 1
        total += expected.width * expected.height
        rgb = bytes.fromhex(data)
        if rgb != expected.tobytes():
            actual = Image.frombytes('RGB', expected.size, rgb)
            errors = [(i%expected.width+352, i//expected.width+70, a, b)
                      for i,(a,b) in enumerate(zip(expected.getdata(),actual.getdata())) if a != b]
            raise ValueError((cycle, left, len(errors), errors[:3]))
    print(len(rows), 'ciclos,', visible, 'con el sector visible y', total, 'píxeles RGB verificados')


if __name__ == '__main__':
    compare(subprocess.check_output([sys.argv[1], '--agujero'], text=True).splitlines())
