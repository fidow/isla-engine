"""Coteja SC 57, 117, 118, 127, 129, 134, 167, 168 y LS 200 de la sala 64."""
import json
from struct import pack
import subprocess
import sys
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_SI

from cartela_vga import CaptionVGA, DS, ROOT
from reloj_mirador import require
from texto_actores import reference


def delay(units):
    return 3*(units//6+1)


def spoken(units):
    return 3*((units+5)//6+1)


def frame(vga, face):
    vga.w(0x6f92+4*face, 0)
    vga.w(0x6f94+4*face, 0x4800)
    vga.cpu.mem_write(0x48006, (ROOT/f'MONKEY/90{face}.LFL').read_bytes()[21:])
    vga.cpu.mem_write(DS+0x563f, bytes([face]))


def credits():
    """Ejecuta cada print(254) desde el despacho. Conserva el formato de la impresión anterior."""
    v = CaptionVGA()
    cpu = v.cpu
    code = v.records[89, 'SC_0127'][2][6:]
    cpu.mem_write(0x40000, code)
    cpu.reg_write(UC_X86_REG_SI, 1)
    v.run(0x9fd, 0xa29)
    cards = json.loads((ROOT/'game/creditos.json').read_bytes())
    listing = next((ROOT/'src/salas').rglob('SC_0127.sc'))
    i = n = 0
    for line in listing.read_text('latin1').splitlines():
        if ': print' not in line and ': InitCharset' not in line:
            continue
        pc = int(line[:4], 16)
        if 0x14 < pc < 0x7e:
            continue
        if 'InitCharset' in line:
            face = int(line.split('(')[1][0])
            require(code[pc+2] == face, (pc, face))
            v.w(0x742c, face)
            frame(v, face)
            continue
        require(code[pc:pc+2] == b'\x14\xfe', hex(pc))
        cpu.mem_write(0x50006, bytes([254])*64000)
        cpu.mem_write(DS+0x6f5a, pack('<HH', pc, 0x4000))
        v.run(0x64fe, 0x652a)
        pixels = {j:k for j,k in enumerate(cpu.mem_read(0x50006,64000)) if k != 254}
        if not pixels:
            continue
        card = cards[i]
        start = code.index(15, pc)+1
        raw = code[start:code.index(0,start)]
        y, ink, label = card['lines'][n]
        require([v.word(0x536e),v.word(0x4dea),raw] == [y,ink,label.replace('™','\x0f').encode('cp850')], hex(pc))
        yield 127, i, delay(card['ticks']*2), pixels
        n += 1
        if n == len(card['lines']):
            n = 0
            i += 1
    require(i == len(cards) and not n, (i,n))


def clean():
    v = CaptionVGA()
    # La pantalla nueva no conserva ni restaura una región de texto anterior.
    def fresh(cpu, *_):
        cpu.mem_write(DS+0x3246, b'\0')
    v.cpu.hook_add(UC_HOOK_CODE, fresh, begin=0xa422, end=0xa422)
    v.cpu.mem_write(0xa624, b'\xcb')
    return v


def captions():
    v = clean()
    for room, number, offsets, x, y, ink in (
        (43,57,(0x140b,0x147e),10,10,15), (64,200,(0x54,0x192),160,8,10),
        (70,167,(0x1e,),5,5,10), (25,168,(0x16,),5,5,12),
        (78,129,(0x118,),160,120,15), (78,134,(0x56,),160,160,15)):
        local = room == 64
        code = v.records[room,('LS' if local else 'SC')+f'_{number:04d}'][2][6+local:]
        for index, pc in enumerate(offsets):
            require(code[pc:pc+2] == b'\x14\xff', hex(pc))
            at = code.index(15,pc+2)+1
            if ink == 15:
                at = code.index(15,at)+1
            raw = code[at:code.index(0,at)]
            v.w(0x536c,y)
            lines, units, pixels = v.draw(raw,x,y,ink,center=x==160)
            time = delay(20) if number==129 else delay(30) if number==134 else spoken(units)
            print(number, index, list(map(len,lines)), time, 'pasos')
            yield number, index, time, pixels
    for face in (1,4):
        frame(v,face)
        v.w(0x536c,5)
        _,_,pixels = v.draw(b'^',5,5,15)
        cell = json.loads((ROOT/f'assets/fonts/{face}.json').read_bytes())['glyphs']['^']
        yield face, 0, cell['w']+cell['x'], pixels


def ship(number):
    name = 'barco' if number == 117 else 'escondrijo'
    v = clean()
    code = v.records[38,f'SC_{number:04d}'][2][6:]
    script = next((ROOT/'src/salas').rglob(f'SC_{number:04d}.sc')).read_text('latin1')
    data = json.loads((ROOT/'game/dialogues'/f'{name}.json').read_bytes())
    turns = []
    for line in script.splitlines():
        if ': print(' in line and 'Text(' in line and 'Text(" ")' not in line:
            pc = int(line[:4], 16)
            at = code.index(15,pc)+1
            text = code[at:code.index(0,at)].removesuffix(b'\xff\x02')
            turns.append((pc,code[pc+1],text.split(b'\xff\x03')))
    for (pc, actor, texts), item in zip(turns,data,strict=True):
        pages = [s.decode('cp850').replace(chr(15),'™') for s in texts]
        require(pages==item['pages'] and actor==item['actor'],(number,pc))
    tick = delay(60 if number==117 else 120)
    for i, (x,y,right) in enumerate(((5,5,319),(20,60 if number==117 else 40,300))):
        raw = turns[i][2][0]
        v.w(0x536c,y)
        lines, _, pixels = v.draw(raw,x,y,11,right=right)
        print(number,i,list(map(len,lines)),tick,'inicio')
        yield number,i,tick,pixels
        tick += delay(120)+3+(delay(60) if number==118 else 0) if not i else delay(480)
    yield turns[2:]


def verify(exe):
    v = clean()
    rows = iter(subprocess.check_output([exe],text=True).splitlines())
    totals = {}
    failed = []
    def read():
        source,turn,clock,x,y,*items = map(int,next(rows).split())
        return source,turn,clock,x,y,dict(divmod(p,256) for p in items)
    def check(actual,expected):
        number,index,tick,pixels = expected
        a,i,t,_,_,drawing = actual
        group = totals.setdefault(number,[0,0])
        group[0] += 1
        group[1] += len(pixels)
        if (a,i,t)!=(number,index,tick) or drawing!=pixels:
            failed.append(((a,i,t),(number,index,tick),len(drawing),len(pixels),
                           min(drawing,default=-1),min(pixels,default=-1)))
    for expected in credits():
        check(read(),expected)
    for expected in captions():
        check(read(),expected)
    frame(v, 2)
    v.w(0x7762, 255)
    v.w(0x1ff6, 1)
    v.run(0xa4e, 0xa54)
    for number in (117,118):
        sequence = ship(number)
        check(read(),next(sequence))
        check(read(),next(sequence))
        turns = next(sequence)
        pages = [(i,actor,text) for i,(_,actor,texts) in enumerate(turns,2) for text in texts]
        actual = [read() for _ in pages]
        def cases(_):
            for (_,actor,text),(_,_,_,x,y,_) in zip(pages,actual,strict=True):
                yield x,y,0,11 if actor==9 else 3,text
        # Los dos rótulos del río se dibujan con la 4. Antes de que los
        # actores hablen, los dos guiones restauran la fuente de voz.
        code = v.records[38,f'SC_{number:04d}'][2][6:]
        require(0 < code.find(b'\x2c\x0d\x04') < code.find(b'\x2c\x0d\x02') < turns[0][0],
                ('InitCharset del camarote', number))
        checks = 0
        for n, (row, (i, actor, text), sample) in enumerate(zip(
                actual, pages, reference(cases, face=2), strict=True)):
            x, y, _, color, _, lines, pixels = sample
            if (number, i) == (117, 15):
                require(code[0x513:0x51b] == bytes.fromhex('14090079001e000f') and
                        (x, y-80) == (121, 30), 'posición explícita de LeChuck')
            check(row,(number,i,row[2],pixels))
            # Entre páginas de la misma intervención no se intercalan
            # marchas ni órdenes nuevas. El contador procede de A422.
            if n+1 < len(pages) and pages[n+1][0] == i:
                v.w(0x536c, max(1, y-80))
                v.w(0x4ec2, 0xffff)
                wrapped, units, _ = v.draw(text, max(80, min(x, 240)), max(1, y-80), color, center=True)
                require(lines == wrapped and actual[n+1][2]-row[2] == spoken(units),
                        ('pausa entre páginas', number, i, n))
                checks += 1
        require(checks == (18 if number == 117 else 10), ('intervalos comprobados', number))
        print(number, checks, 'intervalos entre páginas')
        end = read()
        require(end[:2]==(number,-1),end[:2])
        print(number,'primer diálogo',actual[0][2],'fin',end[2])
    require(next(rows,None) is None,'datos sobrantes')
    print('[muestras, píxeles VGA]',totals,'fallos',len(failed))
    require(not failed,failed[:12])


if __name__ == '__main__':
    verify(sys.argv[1])
