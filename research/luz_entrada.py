"""Compara el barrido completo en VGA y la expansión de pares EGA del motor."""
from collections import Counter
import json
import re
from struct import pack
import subprocess
import sys
from PIL import Image

from barridos import capture
from bloques import children, require, root
from dac_vga import palettes
from ega import extract
from planos_vga import unpack_pixels
from reloj_mirador import DS, message_clock
from seleccion_dos import _resources, room_sizes


def scenes():
    _, _, rooms = _resources()
    originals = dict(palettes())
    ega = extract()
    pairs = json.loads((root/'assets/ega.json').read_bytes())
    for n,width,h in sorted(room_sizes()):
        if not h:
            continue
        key = f'{n:04d}'
        raw = next(data[6:] for _,kind,data in children(rooms[n],6) if kind==b'BM')
        original = unpack_pixels(raw,width,h)
        with Image.open(root/f'assets/backgrounds/{key}.png') as png:
            require(png.mode=='P' and png.size==(width,h),key)
            image = png.tobytes()
        rgb = bytes.fromhex(''.join(json.loads((root/f'assets/palettes/{key}.json').read_bytes())))
        for x in sorted(set(range(0,width-319,320))|{width-320}):
            def strip(src):
                return b''.join(src[i:i+320] for i in range(x,width*h,width))
            reference = capture(128,h,strip(original))
            data = bytes([h])+rgb+bytes.fromhex(pairs[key])+strip(image)
            yield n,x,h,reference,originals[key],bytes.fromhex(ega[key]),data


def display(exe):
    inks = [bytes.fromhex(code)[::-1]+b'\xff' for code in (
        '000000','0000aa','00aa00','00aaaa','aa0000','aa00aa','aa5500','aaaaaa',
        '555555','5555ff','55ff55','55ffff','ff5555','ff55ff','ffff55','ffffff')]
    six = bytes(value>>2 for value in range(256))
    backgrounds = set()
    count = pixels = 0
    for n,x,h,frame,pa,sp,data in scenes():
        # Enteros ARGB de la prueba leídos en little-endian. Se compara cada
        # componente VGA en la resolución de seis bits escrita en 03C9.
        output = subprocess.check_output([exe],input=data)
        length = len(frame)*4
        require(len(output)==length*3,(n,x,h))
        for channel in range(3):
            dac = frame.translate(pa[channel::3])
            require(dac.translate(six)==output[2-channel:length:4].translate(six),(n,x,channel))
        for parity in range(2):
            order = [(pair&15,pair>>4) if parity else (pair>>4,pair&15) for pair in sp]
            table = [inks[a]+inks[b] for a,b in order]
            for offset in range(320*parity,len(frame),640):
                row = b''.join(table[k] for k in frame[offset:offset+320])
                pos = length + offset*8
                require(row==output[pos:pos+len(row)],(n,x,offset))
        count += 1
        pixels += len(frame)
        backgrounds.add(n)
    print(len(backgrounds),'fondos,',count,'vistas,',pixels,'píxeles VGA y',2*pixels,'puntos EGA')


def entries():
    cpu,records,run,word,_ = message_clock()
    def write(address,value):
        cpu.mem_write(DS+address,pack('<H',value))
    def dispatch(pc):
        cpu.mem_write(DS+0x6f5a,pack('<HH',pc,0x4000))
        run(0x64fe,0x652a)
    for room,block,pc in ((10,'SC_0005',0),(1,'EN',0x62),(20,'EN',0xd0),(62,'EN',0x34)):
        cpu.mem_write(0x40000,records[room,block][2][6:])
        for old in range(16):
            write(0x7742,old)
            dispatch(pc)
            require(word(0x7742)==11,(room,pc,old))
    print('64 restablecimientos a luz 11 desde SC 5 y EN 1, 20 y 62')

    changed = Counter()
    for listing in (root/'src/salas').rglob('*.sc'):
        code = listing.read_text('latin1')
        if 'SetPalColor(' not in code:
            continue
        room = int(next(p.name[3:] for p in listing.parents if p.name.startswith('LF_')))
        raw = records[room,listing.stem][2][7 if listing.stem.startswith('LS_') else 6:]
        cpu.mem_write(0x40000,raw)
        # Valores centinela de variables y locales. Se ensaya el manejador
        # de cada instrucción sin inferir por ello la secuencia de llamadas.
        for pc,source,target in re.findall(r'([A-F0-9]+): SetPalColor\(([^,]+),([^)]+)\)',code):
            for value in (0,15,196,255):
                mapping = {'Local[0]':value,'Local[1]':(value+8)&255,'Var[100]':(197-value)&255}
                for key,at in zip(mapping,(0x6240,0x6242,0x7730+200),strict=True):
                    write(at,mapping[key])
                a,b = int(mapping.get(source,source)),int(mapping.get(target,target))
                run(0xf322,0xf339)
                write(0x2098,0)
                dispatch(int(pc,16))
                expected = list(range(256))
                expected[b] = a
                require(cpu.mem_read(DS+0x36b2,512)==pack('<256H',*expected),(room,listing.stem,pc,value))
                require(word(0x2098)&2,(room,pc))
            changed[room]+=1
    require(sum(changed.values())==64,changed)
    print('64 SetPalColor con cuatro valores cada uno',sorted(changed.items()))


if __name__ == '__main__':
    entries()
    display(sys.argv[1])
