"""Voces de Mêlée. Ejecuta las órdenes print y el trazador VGA con sus guiones originales."""
from collections import Counter
import json
from struct import pack
import subprocess
import sys

from reloj_mirador import DS, ROOT, message_clock, require


class Voces:
    def __init__(self):
        self.cpu, self.records, self.run, self.word, _ = message_clock(draw=True, face=2)
        c = self.cpu
        c.mem_map(0x50000, 0x20000)
        # Ya están cargadas la fuente y la pantalla. Como en texto_actores.py
        # se omiten la búsqueda de pantalla y el aviso de rectángulo sucio.
        # D80A solo actualiza la boca del personaje.
        c.mem_write(0xacb2, b'\xeb\x27')
        c.mem_write(0xe4c6, b'\xcb')
        c.mem_write(0xd80a, b'\xcb')
        self.w(0x3b9c, 144)
        self.w(0x6f70, 0x5000)
        self.w(0x6f90, 0x6000)
        self.w(0x742a, 2)  # SC 1 y SC 22, ver fuentes_muelle.py
        self.w(0x7732, 1)
        self.w(0x779c, -80)
        self.w(0x7762, 255)
        self.w(0x4ec2, 65535)
        self.context = c.context_save()
        self.initial = bytes(c.mem_read(DS, 65536))

    def w(self, at, n):
        self.cpu.mem_write(DS+at, pack('<H', n & 65535))

    def step(self, room, script, pc, end):
        key = 'EN' if script == 'EN' else ('LS_' if script >= 200 else 'SC_') + f'{script:04}'
        code = self.records[room, key][2][7 if key.startswith('LS_') else 6:]
        self.cpu.mem_write(0x40000, code)
        self.cpu.mem_write(DS+0x6f5a, pack('<HH',pc,0x4000))
        self.run(0x64fe, end)

    def speak(self, room, script, pc, actor, x, y, camera, ink, speed=6):
        c = self.cpu
        c.context_restore(self.context)
        c.ctl_flush_tb()
        c.mem_write(DS, self.initial)
        # Coordenadas e índices de color de la escena. El guion elige entre
        # Pos fija, configuración persistente y posición efectiva de los pies.
        if actor != 255:
            self.w(0x3d1a+2*actor, x)
            self.w(0x3d8e+2*actor, y)
            c.mem_write(DS+0x5359+actor, bytes([ink]))
        self.w(0x777a, 9-speed)
        self.w(0x6246, actor)  # LS 200, receptor del objeto en Local[3]
        self.w(0x7730+2*100, 478)
        self.w(0x7730+2*268, 1)
        self.w(0x7730+2*269, 5 if room == 88 and actor == 5 else 8)
        self.w(0x7730+2*281, 2)
        if room == 57:
            self.step(57, 'EN', 0x1f, 0x652a)
        if room == 43 and 0x58b <= pc <= 0x746:
            self.step(43, 57, 0x580, 0x652a)
        self.step(room, script, pc, 0xa309)
        self.w(0x21dc, camera+160)
        raw = bytes(c.mem_read(DS+0x2fd2,255)).split(b'\0')[0]
        cursor = 0
        while True:
            c.mem_write(0x50006, b'\xfe'*46080)
            c.mem_write(0x60006, bytes(5760))
            self.w(0x4ec2, 65535)
            self.w(0x5978, 0)
            self.run(0xa309, 0xa4f2)
            center, top = self.word(0x5108), self.word(0x536c)
            here = room,script,hex(pc),cursor
            state = (self.word(0x7762), self.word(0x563f)&255, self.word(0x38bc)&255)
            require(state == (actor, 2, ink), (here, state))
            end = self.word(0x6156)&255
            more = self.word(0x4ddd)&255 == 255
            stop = b'\xff\x03' if more else b'\0'
            rendered = bytes(c.mem_read(DS+0x2fd2+cursor,end-cursor))
            require(rendered.endswith(stop), (here, rendered))
            text = raw[cursor:end-len(stop)].replace(b'\xff\x01', b'\n').decode('cp850').replace('\x0f','™')
            pixels = {i:v for i,v in enumerate(c.mem_read(0x50006,46080)) if v != 254}
            mask = bytearray(5760)
            for i in pixels:
                mask[i//8] |= 128 >> (i%8)
            require(mask == c.mem_read(0x60006,5760), ('máscara',here))
            yield text, center, top, self.word(0x5978), pixels
            if not more:
                break
            cursor = end

# Sala, guion, (actor, pies, cámara izquierda, tinta, centro y altura
# esperados), direcciones de print. Si Pos es explícito se pueden dejar
# los pies en cero. Las órdenes 140B y 147E de SC 57 son cartelas.
CASES = (
    (57, 55, (5, 135, 120, 0, 2, 160, 40), "001C 002F 0051 0344 038E 03F1 0421 0432 063B 0693 06D1 0733 0770 0788 07A8 0ABE 0ADC 0D2D 0D41"),
    (57, 203, (5, 135, 120, 0, 2, 160, 40), "0028"),
    (43, 57, (1, 136, 89, 0, 15, 136, 9), "001C 0062 1DEA"),
    (43, 57, (3, 136, 89, 0, 10, 136, 9), "00B5 00F4 010D 035B 03A3 03E3 0489 04B6 04E8 051B 08DC 0911 0954 09B0 0A16 0A34 0BD7 0C05 0C29 0C6B 0CD2 0E56 0E78 0E9B 0F28 0FC6 0FE0"),
    (43, 57, (1, 117, 91, 0, 15, 117, 11), "0370 0460 04C9 0544"),
    (43, 57, (255, 0, 0, 0, 10, 180, 10), "058B 05B9 05D2 065D 06A1 06D1 0724 0746"),
    (43, 57, (3, 200, 123, 0, 10, 200, 43), "1047 1105 112C 11EA"),
    (43, 57, (3, 210, 123, 0, 10, 210, 43), "1236 12ED"),
    (43, 57, (1, 134, 123, 0, 15, 134, 43), "1335 1372"),
    (43, 57, (3, 194, 123, 0, 10, 194, 43), "1392 142F 14BC 14E2 152A 158F 15FC 1659 16A6 16D7 1766 18E2 1913 196F 19AE 19C2 1A2D 1A6A 1BCD 1BFE 1C6E 1C7E 1CF6 1D30 1D49"),
    (51, 200, (4, 283, 138, 64, 10, 219, 58), "0056"),
    (51, 200, (3, 212, 138, 64, 13, 148, 58), "0090"),
    (51, 202, (1, 327, 121, 112, 15, 215, 41), "000F"),
    (51, 202, (255, 0, 0, 112, 15, 160, 8), "001D"),
    (51, 205, (3, 100, 110, 64, 13, 80, 30), "000C 0036 005B 0085 00B4 00DE 0107 0143 01B5 01F6 0280"),
    (51, 205, (4, 115, 110, 64, 10, 80, 30), "0022 004A 006F 009D 00CB 00F5 0117 0172 01D2 023D 024D 02A6"),
    (51, 206, (3, 0, 0, 112, 13, 80, 35), "0000 0064 00A6 00CC 00F4"),
    (51, 206, (4, 0, 0, 112, 10, 110, 35), "0028 0083 00B9 00DF 0108"),
    (51, 207, (3, 100, 110, 64, 13, 80, 30), "0024 00B5 015D 01A9 01D1"),
    (51, 207, (4, 115, 110, 64, 10, 80, 30), "006A 0115 0183 01BC 01E5"),
    (51, 207, (3, 212, 138, 64, 13, 148, 58), "03F8 045C 04CA 052C 0594 05F3 0641 0692 06E6 0734 0786 07C5 07EB 0836 0888 09D6 0A21 0B05 0C39 0C79 0CE8 0D4B 0DC3"),
    (51, 207, (4, 283, 138, 64, 10, 219, 58), "0411 04A0 0504 0568 05CB 061A 066E 06BF 0704 0764 079C 080B 0865 08B5 0C1F 0C5C 0CA5 0CCC 0D0D 0D60 0DEB"),
    (51, 207, (3, 0, 0, 112, 13, 240, 64), "0E48 0E8D 0EF3"),
    (51, 207, (4, 0, 0, 112, 10, 240, 40), "0E6A 0F08"),
    (51, 207, (3, 0, 0, 112, 13, 80, 35), "0F39 109E 110A"),
    (51, 207, (4, 0, 0, 112, 10, 110, 35), "0F48 10B7 1135"),
    (51, 207, (1, 0, 0, 112, 15, 80, 35), "1047 1077"),
    (61, 58, (255, 0, 0, 0, 10, 240, 8), "0020 0067 0090 00CC"),
    (61, 58, (1, 134, 123, 0, 15, 134, 43), "022F 0275 02A9 02DB 03D8 0720 07FB 0824"),
    (61, 58, (5, 184, 123, 0, 10, 184, 43), "0319 0358 0417 0462 04DA 053D 057C 05D7 0612 066F 06A9 06D6 0742 0803 0839 08CC 094F 09A4 09D2 09F6"),
    (61, 61, (255, 0, 0, 0, 10, 240, 8), "002F 0056"),
    (61, 61, (1, 134, 123, 0, 15, 134, 43), "009A 044A"),
    (61, 61, (5, 184, 123, 0, 10, 184, 43), "00C2 025A 02F1 0341 0522"),
    (61, 61, (5, 153, 118, 0, 10, 153, 38), "03D5 03EC 03F9 048C 04D9"),
    (61, 113, (5, 184, 123, 0, 10, 184, 43), "005E 00D0"),
    (61, 113, (5, 384, 75, 144, 10, 240, 1), "015E"),
    (61, 121, (1, 202, 137, 144, 15, 80, 57), "001D"),
    (61, 121, (11, 134, 123, 0, 13, 134, 43), "0083 00D1 017B 0244 0265 030B"),
    (61, 121, (5, 184, 123, 0, 10, 184, 43), "009E 011D 0192 029B 032E"),
    (61, 136, (5, 153, 118, 0, 10, 153, 38), "00B8 00CF 00DB 016E 01BB"),
    (61, 136, (1, 134, 123, 0, 15, 134, 43), "012C"),
    (49, 200, (8, 184, 123, 0, 12, 184, 43), "0021 0055 0097 00D1 0389 03DF 0490 052E 0573 05C3 060A 0666"),
    (49, 200, (1, 134, 123, 0, 15, 134, 43), "04E1 0503"),
    (88, 71, (1, 134, 123, 0, 15, 134, 43), "006A 00A8 00CD 00E7 0109 0130"),
    (88, 71, (8, 184, 123, 0, 12, 184, 43), "01A0 01E8"),
    (88, 71, (5, 184, 123, 0, 10, 184, 43), "0189"),
    (88, 71, (5, 216, 123, 0, 10, 216, 43), "0189"),
    (88, 71, (5, 248, 123, 0, 10, 240, 43), "0189"),
    (61, 113, (5, 216, 123, 0, 10, 216, 43), "005E 00D0"),
    (61, 113, (5, 248, 123, 0, 10, 240, 43), "005E 00D0"),
)


def dizzy():
    # LS 207 selecciona 3 para copiar los verbos y vuelve a 2 antes de la
    # respuesta. El trazador recibe las dos cadenas ya invertidas por el guion.
    from cartela_vga import CaptionVGA
    v = Voces()
    face = (ROOT/'MONKEY/903.LFL').read_bytes()
    v.cpu.mem_write(0x4a006,face[21:])
    v.cpu.mem_write(DS+0x73d9+3*16,face[6:21])
    v.w(0x6f9e,0)
    v.w(0x6fa0,0x4a00)
    v.step(51,207,0xf6e,0x652a)
    require(v.word(0x742a) == 3, 'InitCharset(3)')
    panel = CaptionVGA()
    panel.w(0x6f9e,0)
    panel.w(0x6fa0,0x4800)
    panel.cpu.mem_write(0x48006,face[21:])
    panel.cpu.mem_write(DS+0x563f,bytes([v.word(0x742a)]))
    code = v.records[51,'LS_0207'][2][7:]
    for y, pc in ((145,0xf98), (153,0xfe6)):
        require(code[pc:pc+9] == bytes.fromhex('fa6400450000e40002'), hex(pc))
        raw = code[pc+9:].split(b'\0')[0]
        for ink in (2,14):
            _, _, pixels = panel.draw(raw,0,y,ink)
            yield raw.decode('cp850'), y, ink, pixels
    v.step(51,207,0x102b,0x652a)
    require(v.word(0x742a) == 2, 'InitCharset(2)')


def index():
    table = {}
    groups = {'carla':(61,), 'esgrima':(49,61,88), 'puente':(57,), 'gimnasio':(43,), 'circo':(51,)}
    for book, rooms in groups.items():
        data = json.loads((ROOT/'game/dialogues'/f'{book}.json').read_bytes())
        for n, (key, pages) in enumerate(data.items()):
            for row, text in enumerate(pages):
                for room in rooms:
                    line = text.replace('{victorias}', '2').replace('{pago}', '478')
                    # LS 206 repite cuatro insultos de la entrada, ahora en
                    # (80,35) y (110,35). Conservar las dos series separadas.
                    series = 206 if room == 51 and key.startswith('farewell') else 0
                    table.setdefault((room,series,line),(key if room in (49,61,88) else n,row))
    return table


def verify(program):
    sys.path.insert(0,str(ROOT/'tests'))
    from tipografia import speech_pattern, speech_lines
    catalogue = index()
    inputs, frames = [], []
    counts = Counter()
    voice = Voces()
    for room, script, state, pcs in CASES:
        actor, x, y, camera, ink, expected_x, expected_y = state
        for pc in pcs.split():
            for text, center, top, timer, pixels in voice.speak(room,script,int(pc,16),*state[:5]):
                source = room,script,pc,text
                require((center,top) == (expected_x,expected_y), ('posición', source,center,top))
                rows = list(speech_lines(text, 2*min(center,318-center)))
                require(timer == 60+3*sum(map(len,rows)), ('tiempo',source,timer,rows))
                actual = {j*320+i: ink if value == 1 else 0
                          for (i,j),value in speech_pattern(text,center,top).items()}
                require(actual == pixels, ('glifos',source,len(actual),len(pixels)))
                name,row = catalogue[room,script if script==206 else 0,text]
                inputs.append(f'{room} {script} {actor} {x} {y} {camera} {ink} {name} {row}')
                frames.append((source,3*((timer+5)//6),pixels))
                counts[room] += 1
    # SC 14 lee el verbo 121 del circo. puntero.py comprueba getVerb y el
    # reloj a diez velocidades. Aquí se compara además el resultado visible.
    from texto_actores import reference
    def helmet(records):
        raw = records[51,'LS_0207'][2][7:][0xb9a+9:].split(b'\0')[0]
        yield 243,135,64,15,raw
    for x,y,camera,ink,data,lines,pixels in reference(helmet):
        require(len(lines)==2 and len(pixels)==2473, ('casco',lines,len(pixels)))
        name,row = catalogue[51,0,data.replace(b'\xfe\x08',b'\n').decode('cp850')]
        inputs.append(f'51 207 1 {x} {y} {camera} {ink} {name} {row}')
        frames.append(((51,207,'0B9A'),135,pixels))
        counts[51] += 1
    for text, y, ink, pixels in dizzy():
        name,row = catalogue[51,0,text]
        inputs.append(f'51 207 0 0 {y} 0 {ink} {name} {row}')
        frames.append(((51,207,y,ink),0,pixels))
    result = subprocess.run([program,'--voces'],input='\n'.join(inputs)+'\n',
                            capture_output=True,text=True,check=True)
    total = 0
    for (source,ticks,pixels), line in zip(frames,result.stdout.splitlines(),strict=True):
        values = iter(map(int,line.split()))
        duration = next(values)
        actual = dict(zip(values,values,strict=True))
        require(duration == ticks, ('duración en C++',source,duration,ticks))
        require(actual == pixels, ('píxeles en C++',source,len(pixels),len(actual)))
        total += len(pixels)
    print(f'{sum(counts.values())} páginas a velocidad 6, 2 opciones en 2 colores, {total} píxeles VGA.')
    print('Páginas por sala', dict(counts))


if __name__ == '__main__':
    verify(sys.argv[1])
