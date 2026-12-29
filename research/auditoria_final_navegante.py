"""SC 137 con la entrada real en el acantilado y el guardado automático.

Las dos rutas inician SC 137 en 00AC. Se omiten el diálogo y el dibujo
del retrato tras guardar los pies y el estado de la mano. EX 86, EN 70,
la cámara, el ajuste del suelo, las esperas, los cambios de traje y la
congelación de guiones se ejecutan en la copia del usuario.
"""
from auditoria_final_camara import Scene
from contraste_final_navegante import actor, bit, costume, DS, require


class Return(Scene):
    def __init__(self, held, face, slot, feet, granted):
        super().__init__(actors=True, exits=True)
        self.add(25,137,slot,0xac)
        self.add(90,156,2,5)
        self.bank(25,107)
        self.bank(10,7)
        self.write(0x776c,7)
        self.bank(25,108)
        self.common()
        for n in (9,17,18,19,23):
            self.bank(10,n)
        self.bank(65,171)
        self.bank(70,200)
        self.bank(70,203)
        self.preload(70)
        x, y, zone = feet
        actor(self,face,zone,92 if held else 1)
        self.write(0x3d1c,x)
        self.write(0x3d90,y)
        self.write(0x2fce,0x8000)
        self.start_view(70,320)
        self.granted = granted
        self.origin = None
        bit(self,426,held)
        self.byte(0x456a+312,1)
        self.byte(0x456a+783,15)
        for var, value in ((35,18),(36,19),(32,4),(351,0)):
            self.write(0x7730+2*var,value)

    def visit(self, n, pc, _):
        if n == 137:
            if pc == 0x13c:
                self.start_view(86,320)
                self.segments[999] = 0x9e00
                self.cpu.mem_write(0x9e001,self.records[86,'EX'][2][6:])
                self.write(0x4f7a,1)
                self.write(0x4f7c,0)
                return 0x155
            if pc == 0x156:
                self.origin = self.time
                return 0xc00 if self.granted else 0xc0a
            return {0xde:0x120,0xc1c:0xc26,0xc51:8191}.get(pc)
        if n == 999:
            return {1:7,13:17}.get(pc)  # EX 86 sin la pantalla ni el fundido
        if (n,pc) in ((107,0xfe),(108,0x5a)):
            # Los datos se precargan antes de ActorOps.
            suit = 92 if n == 107 else 1
            self.cpu.mem_write(0x46000,costume(suit))
            self.write(0x5200+4*suit,0)
            self.write(0x5202+4*suit,0x4600)
        # Omitir sonido, recursos, capas de lava y composición de la interfaz.
        if n == 998:
            return {0x2c:0x32,0xe7:0xf3}.get(pc)
        if n == 171:
            return {0xa:0x10,0x1f:0x27,0x31:0x44}.get(pc)
        if n == 203 and pc == 0x10:
            return 0x17
        if n == 9 and pc == 0:
            return 0x109
        if n == 23 and pc == 0:
            return 0x158

    def watch(self, feet, held, face):
        frozen = []
        for t in range(60):
            self.step()
            camera = self.camera()
            if self.origin is not None and t > self.origin:
                require(camera == (160,160,0), camera)
                if self.cpu.mem_read(DS+0x6054,1)[0] == 130:
                    frozen.append(3*(t-self.origin))
            if self.cpu.mem_read(DS+0x4dcf,1)[0]:
                self.byte(0x2e92,1)
                self.run(0xb81c,0xb83d)
            if self.events[-1][2] == 8191 or (t,137,0xc4f) in self.trace:
                break
        require(self.origin is not None, self.trace[-8:])
        def steps(n, pc):
            return [3*(t-self.origin) for t,num,pos in self.trace if (num,pos)==(n,pc)]
        require(steps(137,0xc00) == ([0] if self.granted else []), 'permiso')
        require(steps(137,0xc0a) == [0] and steps(998,0)==[3], 'entrada')
        restricted = feet[2] in (8,9,12)
        require(steps(200,0) == ([] if restricted and not held else [12]), 'LS 200')
        if restricted:
            expected = 54 if held else 24
            require(steps(108,0)==[45 if held else 21] and not steps(108,0x55), feet)
        else:
            expected = ((57,60,63,63) if held else (60,63,63,63))[face]
            stow = expected-(12 if held else 15)
            require(steps(108,0) == ([45] if held else [45,expected-3]), steps(108,0))
            require(steps(108,0x55)==[stow] and steps(108,0x5a)==[stow+3], stow)
        end = (45 if held else 0) if restricted else stow+3
        require(frozen==list(range(12,end,3)), ('SC 156', frozen, end))
        require(steps(137,0xc42)==steps(137,0xc4f)==[expected], (feet,held,face,steps(137,0xc4f)))
        require(steps(17,0)==[0,expected], 'restauración de verbos')
        require(self.word(0x7770)==4 and self.word(0x7730+351*2)==0, 'control')
        def read(addr):
            return self.cpu.mem_read(DS+addr,1)[0]
        require((self.word(0x3d1c),self.word(0x3d90),read(0x4f55))==feet, feet)
        require(read(0x4e25) == (face if restricted else int(face!=0)), 'orientación')
        keep = held and restricted
        require(read(0x3d35)==(92 if keep else 1), 'traje al volver')
        require(bool(read(0x4d44+426//8)&(1<<(426%8)))==keep, 'bit 426')
        return expected


def check():
    count = 0
    for feet in ((110,96,5),(114,111,5),(72,78,8),(143,119,9),(156,113,12)):
        for held in (True,False):
            results = set()
            for granted, slot in ((True,1),(False,3),(True,4),(False,8)):
                cases = [Return(held,face,slot,feet,granted).watch(feet,held,face)
                         for face in range(4)]
                count += len(cases)
                results.add(tuple(cases))
            require(len(results)==1, results)
            print(feet, 'en mano' if held else 'libre', results.pop())
    print(count, 'regresos a LF 70 con cámara, posición, orientación, traje, bit 426, SC 156 y control')


if __name__ == '__main__':
    check()
