"""Coteja fondo, objeto 723, cambios de tinta y los seis textos del retrato."""
import subprocess
import sys
from unicorn.x86_const import UC_X86_REG_SS, UC_X86_REG_SP
from bloques import children, require, root
from cartela_vga import CaptionVGA, DS
from planos_vga import unpack_pixels
from ritmo_melee import Scheduler
from seleccion_dos import SeleccionDOS


def background(records, mode):
    blocks = {tag:data for pos,tag,data in children(SeleccionDOS(62).room,6)}
    palette = blocks[b'PA'][8:]
    image = bytearray(unpack_pixels(blocks[b'BM'][6:], 320,144))
    eyes = unpack_pixels(blocks[b'OI'][8:],88,80)
    s = Scheduler()
    c = s.cpu
    c.mem_write(DS+0x4b8c, bytes(range(16)))
    s.word(0x7730+2*49, mode)
    s.run(records[62,'EN'][2][6:], 0, 0x38)
    table = c.mem_read(DS+0x4b8c,16)
    changed = {i:x for i,x in enumerate(table) if i!=x}
    require(changed == ({8:4,6:5,2:3,10:15} if mode else {}), changed)
    require(s.number(0x7742) == 11, 'lights')
    c.reg_write(UC_X86_REG_SS,DS>>4)
    s.word(0x227e,144)
    s.word(0x5106,0x3100)
    s.word(0x2004,0x4000)
    s.word(0x6f58,0)
    translated = bytes(table) + bytes(range(16,256))
    frames = []
    for open_eyes in (False, True):
        if open_eyes:
            for j in range(80):
                offset = 320*(j+40)+184
                image[offset:offset+88] = eyes[88*j:88*(j+1)]
        # El fondo y la pieza se descomprimen sin el importador. El motor DOS
        # resuelve los cambios de índice y la copia iluminada de las 40 tiras.
        c.mem_write(0x31000, bytes(image.translate(translated)))
        c.mem_write(0x40000, bytes(46080))
        for x in range(0,320,8):
            s.word(0x5104,x)
            s.word(0x2002,x)
            c.reg_write(UC_X86_REG_SP,0xf000)
            s.vm.run(0x4891,0x48a4)
        buf = c.mem_read(0x40000,46080)
        require(buf == image.translate(translated), ('iluminación',mode,open_eyes))
        frames.append(b''.join(palette[k*3:k*3+3] for k in buf))
    return frames, palette


def samples():
    vga = CaptionVGA()
    vga.cpu.mem_write(0x48006, (root/'MONKEY/901.LFL').read_bytes()[21:])
    vga.cpu.mem_write(DS+0x563f,b'\1')
    orders = [(58,0x20,0x67),(58,0x90,0xcc),(61,0x2f,0x56)]
    for mode in [0,4]:
        frames,palette = background(vga.records, mode)
        for stage in (0,3):
            yield (0,stage,6,mode),0,frames[int(stage==3)]
        for branch,(script,first,second) in enumerate(orders):
            code = vga.records[61,f'SC_{script:04}'][2][6:]
            for stage,pc in enumerate((first,second),1):
                require(code[pc:pc+10] == bytes.fromhex('14ff010a00f00008000f'), hex(pc))
                raw = code[pc+10:].split(b'\0')[0]
                for speed in range(10):
                    rows,timer,ink = vga.draw(raw,240,8,10,center=True,increment=9-speed)
                    pixels = bytearray(frames[stage-1])
                    for point,index in ink.items():
                        pixels[point*3:point*3+3] = palette[3*index:3*index+3]
                    yield (branch,stage,speed,mode),3*((timer+5)//6),bytes(pixels)


def compare(program):
    cases = list(samples())
    data = ''.join(f'62 {branch} {stage} {speed} 0 0 0 {mode}\n'
                   for (branch,stage,speed,mode),t,image in cases)
    rows = subprocess.run([program],input=data,text=True,capture_output=True,check=True)
    for (test,t,image),row in zip(cases,rows.stdout.splitlines(),strict=True):
        time,hexdata = row.split()
        require(int(time)==t, (test,t,time))
        actual = bytes.fromhex(hexdata)
        if actual!=image:
            errors = [(i//3%320, i//3//320, a,b) for i,(a,b) in enumerate(zip(image,actual)) if a!=b]
            raise ValueError((test,len(errors),errors[:3]))
    print(len(cases), 'estados y', len(cases)*46080, 'píxeles RGB de la sala 62 coincidentes.')


if __name__ == '__main__':
    compare(sys.argv[1])
