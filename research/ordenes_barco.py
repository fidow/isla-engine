"""Sondas de SC 2, 4, 8, 18 y 19 y de los objetos de inventario del barco.

Carga los bloques desde los discos de la copia local. Ejecuta las órdenes con
el despachador DOS. En cada ensayo se indica qué entradas se han fijado.
"""
from itertools import product
from struct import pack
import json
import re
from PIL import Image

from bloques import children
from reloj_mirador import ROOT, DS, message_clock, require
from seleccion_dos import SeleccionDOS


class Machine:
    def __init__(self):
        self.cpu, self.records, self.run, self.word, _ = message_clock(draw=True)
        self.directory, = [b for _, k, b in children((ROOT/'MONKEY/000.LFL').read_bytes(), 0)
                           if k == b'0O']
        # La primera ranura invoca cada bloque con sus propios argumentos.
        self.byte(0x6000, 1)
        self.cpu.mem_write(DS+0x228a, b''.join(self.directory[8+4*i:11+4*i] for i in range(1000)))
        self.cpu.mem_write(DS+0x456a, self.directory[11::4])

    def byte(self, at, n=None):
        if n is not None:
            self.cpu.mem_write(DS+at, bytes([n]))
        return self.cpu.mem_read(DS+at, 1)[0]

    def value(self, at, n=None):
        if n is not None:
            self.cpu.mem_write(DS+at, pack('<H', n))
        return self.word(at)

    def var(self, i, n=None):
        return self.value(0x7730+i*2, n)

    def local(self, i, n=None):
        return self.value(0x6262+i*2, n)

    def load(self, room, name):
        raw = self.records[room, name][2]
        prefix = 0 if name.startswith('OC_') else 7 if name.startswith('LS_') else 6
        self.cpu.mem_write(0x40000, raw[prefix:])

    def step(self, pc):
        self.cpu.mem_write(DS+0x6f5a, pack('<HH', pc, 0x4000))
        self.run(0x64fe, 0x652a)
        return self.word(0x6f5a)

    def until(self, pc, stops, skip=None, limit=1200):
        skip = skip or {}
        for _ in range(limit):
            if pc in stops:
                return pc
            pc = skip[pc] if pc in skip else self.step(pc)
        raise AssertionError(('sin salida', hex(pc)))

    def sentence(self, pc):
        self.byte(0x5470, 0)
        self.step(pc)
        require(self.byte(0x5470) == 1, hex(pc))
        return self.byte(0x5345), self.word(0x3d80), self.word(0x3daa)

    def click(self, first, second=0, event=2):
        # SC 8 se ejecuta en su propio bloque. SC 4 recoge su resultado
        # en 03D0. Omitir el repintado SC 12 y la cancelación de la cola.
        self.load(10, 'SC_0008')
        self.local(0, first)
        self.until(0, {0x22})
        self.load(10, 'SC_0004')
        for i, n in enumerate((8, first, second, 0), 107):
            self.var(i, n)
        self.local(0, event)
        self.local(6, int(event == 1))
        stop = self.until(0x3be, {0x451, 0x4a4, 0x42b, 0x444},
                          {0x3ca:0x3d0, 0x40e:0x411, 0x446:0x451})
        return self.var(110), self.sentence(stop) if stop == 0x451 else None

    def route(self, first, second, owner1, owner2, verb=True):
        # Desde el resultado de getVerbEntryPoint. Parar al decidir el
        # destino, antes de mover, hablar o encolar una recogida automática.
        self.load(10, 'SC_0002')
        for obj, owner in ((first,owner1), (second,owner2)):
            self.byte(0x456a+obj, owner)
        for i, n in enumerate((8, first, second, 1, 0)):
            self.local(i, n)
        self.var(0, int(verb))
        pc = self.until(0x171, {0x1d4,0x1b3,0x18b,0x1d9,0x230,0x258,0x272,0x2bb,0x2c8,0x2d9,0x2e2})
        return pc, self.local(4)


def order_matrix(m):
    # Variar independientemente los atributos de los dos objetos elegidos.
    # Son estados de ensayo, no necesariamente alcanzables en la historia.
    n = 0
    exits = set()
    for a, b, owner1, owner2, verb in product(range(8), range(8), (1,15), (1,15), (False,True)):
        for obj, flags in ((108,a), (176,b)):
            m.byte(0x228a+3*obj, (flags & 3) << 6)
            m.byte(0x228b+3*obj, (flags & 4) >> 1)
        pc, target = m.route(108, 176, owner1, owner2, verb)
        if not verb:
            want = 0x18b if a&2 else 0x1d9 if owner1 != 15 else 0x1b3 if a&4 else 0x1d4
        elif owner1 == 15 and a&1:
            want = 0x230
        elif owner2 == 15 and b&1:
            want = 0x258
        elif owner1 == owner2 == 15:
            want = 0x272
        elif owner1 == owner2 == 1:
            want = 0x2e2
        else:
            flags = a if owner1 == 15 else b
            want = 0x2bb if flags&2 else 0x2c8 if flags&4 else 0x2d9
            require(target == (108 if owner1 == 15 else 176), target)
        require(pc == want, (a, b, owner1, owner2, verb, pc, want))
        exits.add(pc)
        n += 1
    print('SC 2 ·', n, 'combinaciones sintéticas de Usar y', len(exits), 'salidas', sorted(map(hex, exits)))


def interactions(m):
    for pole in (598, 599):
        for name, pc, target in [('LS_0204',0xd8,0x2bb), ('LS_0205',0xc8,0x2d9)]:
            m.load(48, name)
            m.local(0, pole)
            require(m.step(pc) == pc+7, (name,pole))
            require(m.route(391, pole, 1, 15) == (target,pole), (name,pole))
    print('LS 204/205 → SC 2 · 598 y 599 sin marcha arriba y con marcha al bajar')
    # EN y EX cambian las preposiciones de cuatro objetos en la cocina.
    for i, obj in enumerate((409,449,721,729)):
        m.load(14, 'EN')
        m.step(0x1d+7*i)
        require(m.click(obj) == (130,None), ('cocina',obj))
        m.load(14, 'EX')
        m.step(16*i)
        require(m.click(obj) == (0,(8,obj,0)), ('salida',obj))
    for event in (1,2):
        require(m.click(179,event=event) == (0,(8,179,0)), 'fuego primero')
        require(m.click(670,event=event) == (130,None), 'pétalo primero')
        require(m.click(670,179,event) == (130,(8,670,179)), 'pétalo y fuego')
    for target in (176,179):
        require(m.click(670,target) == (130,(8,670,target)), ('pétalo',target))
        require(m.route(670,target,1,15) == (0x2d9,target), ('marcha',target))
        m.load(58,'OC_0670')
        m.local(0,target)
        require(m.until(0x54,{0x5b,0x6b,0x7b,0x86}) == 0x86, 'OC 670 → SC 3')
    require(m.click(176) == (130,None), 'cacerola primero')
    require(m.click(176,670) == (130,(8,176,670)), 'cacerola con pétalo')
    m.load(14,'OC_0179')
    m.local(0,670)
    require(m.until(0x4b,{0xd9,0xe3}) == 0xd9, 'OC 179 forzado')
    print('SC 4/8 · fuego sin preposición, pétalo → SC 3, cacerola → OC 176')
    for obj in (260,264):
        require(m.click(obj) == (130,None), ('falta complemento',obj))
        require(m.click(obj,951) == (130,(8,obj,951)), ('masa encendida',obj))
    require(m.click(265) == (0,(8,265,0)), 'boquilla')
    m.load(19,'OC_0264')
    for target,pc in ((95,0xa7),(951,0xa7),(105,0x72),(0,0xc3)):
        m.local(0,target)
        require(m.until(0x66,{0xa7,0x72,0xc3}) == pc, ('cañón',target))
    m.load(19,'OC_0260')
    m.local(0,951)
    require(m.step(0x20) == 0x27, 'encender la mecha')
    print('SC 4/8 · 260 y 264 esperan complemento, 265 se ejecuta, 260 + 951 llega a LS 251')
    for room, obj, pc in ((7,88,0x29), (8,108,0x32)):
        for target in (176,179,260,264,265,267,95,602,194,301,328,334,843,826,835,779):
            require(m.click(obj,target) == (130,(8,obj,target)), (obj,target))
            m.load(room,f'OC_{obj:04}')
            m.var(7,obj)
            m.local(0,target)
            require(m.sentence(pc) == (8,target,obj), (obj,target))
        print(f'OC {obj} · 16 pares representativos cambian el orden de los objetos')
    for target in (95,321,842,582,317,738,846,843):
        require(m.route(88,target,1,15) == (0x258,0), ('recoger',target))
    for target in (191,192):
        require(m.route(88,target,1,15) == (0x2d9,target), ('marcha',target))
        m.load(15,f'OC_{target:04}')
        m.local(0,88)
        require(m.step(0x1d) == 0x3d, ('rechazo',target))
    m.load(27,'OC_0321')
    m.local(0,88)
    require(m.until(0x36,{0x3d,0x6c,0x9b,0xf3}) == 0xf3, 'recoge-plátanos')
    m.load(15,'OC_0163')
    m.var(7,163)
    m.local(0,88)
    require(m.until(0x156,{0x1fb,0x235}) == 0x235, 'piedra sin identificar')
    m.step(0x4d)
    require(m.until(0x156,{0x1fb,0x235}) == 0x1fb, 'piedra de mechero')
    require(m.route(88,194,1,15) == (0x2bb,194), 'sol a distancia')
    m.load(15,'OC_0194')
    m.var(7,194)
    m.local(0,88)
    require(m.step(0x2a) == 0x2f and m.sentence(0x2f) == (8,88,194), 'sol y tinta')
    # SC 2 protege frente a la alternancia infinita de dos objetos. Se
    # prueban las cinco entradas con el historial reiniciado en cada caso.
    for pair in ((88,194),(108,95)):
        for i in (102,103,104):
            m.var(i,0)
        m.load(10,'SC_0002')
        for i in range(5):
            m.local(0,8)
            m.local(1,pair[i%2])
            m.local(2,pair[1-i%2])
            require(m.until(0,{0x22,0x3a}) == (0x22 if i==4 else 0x3a), ('alternancia',pair,i))
    print('SC 2 · recogida previa, presa, recoge-plátanos, dos estados de piedra, sol y límite de reenvío')


def controls(m):
    # Tres verbos extremos de la tabla y un guion ordinario en otra ranura.
    m.cpu.mem_write(DS+0x769d, bytes([8,128,129]))
    m.byte(0x6054,2)
    m.byte(0x622e,1)
    m.byte(0x4fde,1)
    for stack in [(i,) for i in range(4)] + list(product(range(4), repeat=2)):
        depth = hidden = 0
        for enter, mode in [(True, k) for k in stack]+[(False, k) for k in reversed(stack)]:
            m.load(10,'SC_0018' if enter else 'SC_0019')
            m.local(0, mode)
            # Omitir doSentence(STOP), las dos llamadas de limpieza y el
            # seguimiento físico de cámara. Registrar si se pidieron.
            path = []
            pc = 0
            end = 0x54 if enter else 0x3f
            skip = {0x10:0x18} if enter else {0x2d:0x35, 0x3c:end}
            while pc != end:
                path.append(pc)
                pc = skip[pc] if pc in skip else m.step(pc)
            depth += 1 if enter else -1
            if mode in (1,3):
                hidden = 2 if enter else 0
            require(m.var(351) == depth and m.byte(0x611c) == depth, ('profundidad',stack,path))
            require(m.byte(0x6054) == (130 if depth else 2), ('congelado',stack))
            require(m.byte(0x622e) == m.byte(0x4fde) == (1-depth)%256, ('entrada',stack))
            require(tuple(m.cpu.mem_read(DS+0x5213,3)) == (hidden,hidden,0), ('verbos',stack))
            require(((0x10 if enter else 0x2d) in path) == (mode != 2), ('limpieza',path))
            if not enter:
                require((0x3c in path) == (mode in (0,1)), ('cámara',path))
    print('SC 18/19 · 4 modos y 16 anidamientos de dos niveles, grupo 2 compartido')


def documents(m):
    identity = pack('<256H', *range(256))
    for room, restore in ((63,0x1b0),(84,0x2b6)):
        m.load(room,'EN')
        m.cpu.mem_write(DS+0x36b2, identity)
        m.until(0xc,{0x21})
        require(m.cpu.mem_read(DS+0x36b2,512) == bytes(512), (room,'negro'))
        require(m.records[room,'EN'][2][6+0x21] == 0x80, (room,'cesión'))
        m.until(restore,{restore+21})
        require(m.cpu.mem_read(DS+0x36b2,512) == identity, (room,'visible'))
        m.load(room,'EX')
        m.cpu.mem_write(DS+0x36b2, bytes(512))
        m.until(0xc,{0x21})
        require(m.cpu.mem_read(DS+0x36b2,512) == identity, (room,'salida'))
        print(f'EN y EX {room} · 256 entradas negras, una cesión y dos restauraciones')
    m.load(10,'SC_0063')
    for event in (1,2,3,4):
        m.var(193,0)
        m.local(0,event)
        stop = m.until(0,{7,0x13})
        require((stop,m.var(193)) == ((7,0) if event == 4 else (0x13,1)), event)
    print('SC 63 · teclado delegado, restantes eventos incrementan 193')


def corner(scene, room, obj, verbs, feet):
    """SC 23 con el resultado de findObject. Actor situado en la llegada."""
    m = Machine()
    bx, = [b for _, tag, b in children(scene.room, 6) if tag == b'BX']
    m.cpu.mem_write(0x42000,bx[6:])
    m.value(0x2fce,0x5100)
    m.value(0x5100,0)
    m.value(0x5102,0x4200)
    m.byte(0x4f78,room)
    m.byte(0x5be8,room)
    m.value(0x3d1c,feet[0])
    m.value(0x3d90,feet[1])
    m.byte(0x6233,1)
    m.var(1,1)
    m.var(8,13)
    n = len(scene.ids)
    for at,size in ((0x3eac,1),(0x4126,2*n),(0x446d,n),(0x3fc8,2*n),(0x4054,2*n),(0x40df,n)):
        m.cpu.mem_write(DS+at,bytes(scene.cpu.mem_read(DS+at,size)))
    raw = m.records[room,f'OC_{obj:04}'][2]
    require(m.click(obj) == (130,None), ('use',obj))
    require(m.route(obj,94 if room==8 else 179,15,15)[0] == 0x272, ('dos objetos en sala',obj))
    if obj == 108:
        require(m.route(obj,95,15,15)[0] == 0x258, 'cuerda antes de usar')
    for verb, entry in verbs:
        require(pack('<BH',verb,entry) in raw[19:raw[18]], (obj,verb,entry))
        m.var(107,verb)
        m.var(110,0)
        m.var(180,0)
        m.local(0,scene.hit(3,18))
        m.load(10,'SC_0023')
        require(m.until(0x3f,{0x110,0x154}) == 0x110 and m.var(108) == obj, obj)
        m.load(10,'SC_0004')
        m.local(0,2)
        m.local(6,0)
        pc = m.until(0x3be,{0x451,0x4a4},{0x40e:0x411,0x446:0x451})
        require(pc == 0x451 and m.sentence(pc) == (verb,obj,0), ('clic',obj))
        m.load(10,'SC_0002')
        m.var(0,entry)
        for i,v in enumerate((verb,obj,0,1,0)):
            m.local(i,v)
        require(m.until(0x171,{0x2bb,0x2e2,0x2d9}) == 0x2d9, ('marcha',obj))
        require(m.step(0x2d9) == 0x2de and (m.word(0x2eea),m.word(0x2efe)) == feet, feet)
        require(m.step(0x2e2) == 0x2e9 and m.var(0) == 0, ('distancia',obj))
        require(m.until(0x2e9,{0x39a,0x2f0}) == 0x39a and m.var(7) == obj, ('despacho',obj))
    # El sufijo de pickupObject pone la clase 24. Repetir la selección.
    scene.cpu.mem_write(DS+0x3dc2,pack('<H',obj))
    scene._run(0x7ab9,0x7ac8,30)
    require(not any(scene.hit(x,y) for x in range(8) for y in range(16,24)), ('recogido',obj))
    print(f'OC {obj} · SC 23, 4 y 2 hasta 039A en {feet}. Tras recoger, 0 en los 64 puntos.')


def cargo(m):
    # Bit 321, primero con la memoria de datos de la imagen recién cargada.
    m.load(8,'EN')
    require(m.step(0x38) == 0xf0 and m.byte(0x4d6c)&2 == 0, 'EN 8 inactivo')
    m.byte(0x4d6c,2)
    for _ in range(2):
        require(m.step(0x38) == 0x3d and m.step(0x3d) == 0x42 and m.byte(0x4d6c)&2,
                'EN 8 condicionado')
    print('Bit 321 · inactivo en la imagen, repetible en dos entradas con el bit inyectado')
    sources = '\n'.join(path.read_text('latin1') for path in (ROOT/'src/salas').rglob('*.sc'))
    placeholders = {7:{80:0,91:0,92:0,904:0}, 8:{108:108}, 14:{175:951,951:951}}
    for room, markers in placeholders.items():
        scene = json.loads((ROOT/f'game/rooms/{room:04}.json').read_bytes())
        hit = SeleccionDOS(room)
        for obj, expected in markers.items():
            state = m.directory[11+4*obj]
            point = next(o for o in scene['objects'] if o['id'] == obj)
            require((state,point['approach']) == (15,[0,0]), (room,obj))
            draws = re.findall(rf'(?:drawObject\w*|setState)\({obj}\b[^)]*\)', sources)
            require(all(v == f'setState({obj},0)' for v in draws), (obj,draws))
            x,y = point['x'],point['y']
            with Image.open(ROOT/f'assets/objects/{room:04}-{obj:04}.png') as art:
                require(art.size == (8,8), obj)
                colors = len(art.getcolors())
            found = {hit.hit(x+i, y+j) for i in range(8) for j in range(8)}
            require(found == {expected}, (obj,found))
            print(f'OC {obj} · ({x},{y}) · {colors} índices · estado inicial 0 · findObject {expected} en 64 puntos')
        if room == 8:
            corner(hit,8,108,((1,0x39),(2,0x4f),(9,0x8e)),(100,123))
        elif room == 14:
            corner(hit,14,951,((9,0x32),),(46,135))
    # Solo OC 176 compara explícitamente con la tinta o el vino en Local[0].
    for obj in (88,108):
        paths = [p for p in (ROOT/'src/salas').rglob('*.sc')
                 if re.search(rf'Local\[0\] (?:==|!=) {obj}\b', p.read_text('latin1'))]
        require(len(paths) == 1 and paths[0].name == 'OC_0176.sc', (obj,paths))


if __name__ == '__main__':
    machine = Machine()
    controls(machine)
    documents(machine)
    cargo(machine)
    interactions(machine)
    order_matrix(machine)
