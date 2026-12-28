"""LS 204 de LF 34. Dos pulsaciones de Escape durante la reserva del arco."""
from struct import pack
import subprocess
import sys
from unicorn.x86_const import UC_X86_REG_AX
from cartelas_pueblo import clean, frame
from reloj_pueblo import Clock, DS, require


class Reservation(Clock):
    def __init__(self, vga):
        super().__init__(34, 'LS_0204')
        self.vga = vga
        self.end = {(204, 0x982)}
        # SC 1 asigna la tecla 27 y el guion 4. La conversación no está
        # anidada dentro de ningún cutscene. LS 204 instala su propio salto.
        self.cpu.mem_write(0x40000, self.records[10, 'SC_0001'][2][6:])
        for pc in (0x41, 0x62d):
            self.cpu.mem_write(DS+0x6f5a, pack('<HH', pc, 0x4000))
            self.run(0x64fe, 0x652a)
        require((self.word(0x7760), self.word(0x7770)) == (27, 4), 'inicio de SC 1')
        self.w(0x32d2, 0)
        code = self.scripts[204]
        require(code[0x14:0x19] == bytes.fromhex('58 01 18 33 09'), 'salto de 0016')
        require(code[0x97e:0x989] == bytes.fromhex('2c 01 2c 03 9e 01 00 df 01 6f 00'),
                'cursor, entrada y destino (479,111)')

    def dispatch(self, uc, *args):
        if self.word(0x6f5c) == 0x4000:  # Asignaciones de SC 1.
            return
        pc = self.word(0x6f5a)-1
        code = self.scripts[204]
        if code[pc] in (0x2c, 0x9a, 0x48, 0xa8) or code[pc:pc+2] == b'\xae\x02':
            self.events.append((self.tick, 204, pc))
            return  # Entrada y cursor, asignaciones, saltos y esperas originales.
        if code[pc] == 0x14:
            require(code[pc:pc+3] == b'\x14\x08\x0f', ('encargado', pc))
            raw = code[pc+3:code.index(0, pc+3)]
            self.vga.w(0x536c, 30)
            self.vga.w(0x4ec2, 0xffff)
            _, units, _ = self.vga.draw(raw, 80, 30, 11, center=True)
            self.w(0x5978, units)
            self.cpu.mem_write(DS+0x4ddd, b'\1')
            self.w(0x7736, 255)
        super().dispatch(uc, *args)

    def escape(self, first):
        target = self.word(0x4cbe)
        require(target == (0x16 if first else 0) and self.word(0x4cc0) == 0, 'destino de Escape')
        previous = (self.word(0x6006), self.word(0x5978))
        self.cpu.reg_write(UC_X86_REG_AX, 27)
        self.run(0x11aa, 0x1202 if first else 0x1236)
        require(self.word(0x4cbe) == self.word(0x4cc0) == 0 and self.word(0x773a) == 1,
                'salto consumido')
        if first:
            require(self.word(0x6006) == 0x16, 'retorno a la instrucción de salto')
        else:
            require(previous == (self.word(0x6006), self.word(0x5978)), 'segundo Escape')

    def sample(self, chosen, repeat):
        self.cycle()
        require(self.at(204, 0x8f) == [0] and self.word(0x7770) == 14, 'saludo')
        if chosen:
            # La opción 122 ya se ha elegido y pronunciado. Reanudar en la
            # condición de 0945 y dejar visible un ciclo la despedida natural.
            self.w(0x7730+193*2, 122)
            self.w(0x6006, 0x945)
            self.cycle()
            self.cycle()
            require(self.at(204, 0x94c) == [1] and self.word(0x5978) == 84, 'opción 122')
        self.escape(True)
        start = self.tick+1
        for elapsed in range(17):
            if elapsed and elapsed == repeat:
                self.escape(False)
            self.cycle()
            left = 3*((self.word(0x5978)+5)//6)
            yield (int(chosen), repeat, 3*elapsed, left, int(not self.done))
        require(self.at(204, 0x94c) == ([1, start] if chosen else [start]), 'impresiones')
        require(self.done and self.word(0x7770) == 4, 'restauración del guion de entrada')
        for pc in (0x973, 0x978, 0x97e, 0x980, 0x982):
            require(self.at(204, pc) == [start+16], ('devolución del control', hex(pc)))


def main():
    vga = clean()
    frame(vga, 2)
    vga.w(0x7762, 255)
    vga.w(0x1ff6, 1)
    vga.run(0xa4e, 0xa54)
    rows = []
    for chosen in (False, True):
        for repeat in range(17):
            branch = list(Reservation(vga).sample(chosen, repeat))
            if not repeat:
                baseline = [r[2:] for r in branch]
            require([r[2:] for r in branch] == baseline, ('cambio al repetir Escape', chosen, repeat))
            rows.extend(branch)
    print('LS 204 · 2 entradas · 16 repeticiones por entrada y sus controles · 45 pasos de texto y 48 hasta caminar')
    if len(sys.argv)>1:
        output = subprocess.check_output([sys.argv[1], '--reserva'], text=True)
        actual = [tuple(map(int, row.split())) for row in output.splitlines()]
        require(actual == rows, 'estado, texto restante y devolución del control')
        print('DOS e Isla coinciden en', len(rows), 'muestras.')


if __name__ == '__main__':
    main()
