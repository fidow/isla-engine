"""R159. Despachar EN 59 y los guiones locales que inicia, hasta la negociación."""
from itertools import product
from struct import pack

from bloques import index_disks, root, require
from capas_marcha import atlas
from ritmo_melee import Scheduler


class Entrance(Scheduler):
    def __init__(self, disk):
        super().__init__()
        self.disk = disk

    def load(self, cpu, *args):
        slot = self.number(0x6000,1)
        script = self.number(0x60ca+2*slot)
        if script >= 200:
            cpu.mem_write(0x40000+slot*0x2000, self.disk[59,f'LS_{script:04}'][2][7:])
        super().load(cpu,*args)

    def visit(self, inside, bought, late, rank):
        def byte(at, value):
            self.cpu.mem_write(self.vm.DS+at, bytes([value]))

        self.word(0x7738,59)
        self.word(0x4f78,59)
        self.word(0x7730+2*195,rank)
        self.word(0x7730+2*49,13)
        for k,value in ((51,bought),(453,late)):
            byte(0x4d44+k//8, int(value) << (k%8))
        byte(0x5be7+3,59 if inside else 0)
        for obj in [675,682,*range(684,690)]:
            byte(0x456a+obj,15)
        self.cpu.mem_write(self.vm.DS+0x544c,pack('<I',0xa943de35))
        self.cpu.mem_write(self.vm.DS+0x5564,pack('<I',0x37a9ed27))
        bx = next((root/'src/salas').glob('*/LE/LF_0059/RO/BX'))
        self.cpu.mem_write(0x48000,bx.read_bytes()[6:])
        self.word(0x2fce,0x5100)
        self.word(0x5102,0x4800)
        self.cpu.mem_write(0x49000,atlas(21)[0])
        self.word(0x5278,0x5200)
        self.word(0x5202+4*21,0x4900)
        self.cpu.mem_write(self.vm.DS+0x6910,bytes([255])*128)
        events = []

        def observe(s,pc):
            slot = s.number(0x6000,1)
            script = s.number(0x60ca+2*slot)
            events.append((script,pc))
            # Registrar la elección sin dibujar las banderas. Detener el
            # seguimiento de la negociación justo antes de llamar a SC 56.
            s.skip = {205:{0x92:0x99},201:{0x3c:0x3f}}.get(script,{})

        tick = self.run(self.disk[59,'EN'][2][6:],0,0x54,callback=observe)
        intro = not (inside or bought) and rank >= 3
        require(tick == 0 and events.count((205,0x92)) == 3, ('banderines',events))
        require((201,0x3c) in events if intro else (201,0) not in events, (inside,bought,rank))
        require(not any(n == 202 for n,pc in events), 'LS 202')
        require(not any(self.number(0x456a+i,1)>>4 for i in range(684,690)), 'luces')
        require(self.number(0x456a+682,1)>>4 == intro, ('puerta',inside,bought,rank))
        require(self.number(0x456a+675,1)>>4 == late, ('barco',late))
        return int(intro)


def check():
    disk = index_disks(root/'MONKEY')
    cases = list(product((False,True),(False,True),(False,True),(0,2,3,4)))
    openings = sum(Entrance(disk).visit(*case) for case in cases)
    print('EN 59.',len(cases),'entradas con LS 205,',openings,'aperturas por LS 201 y ninguna LS 202.')


if __name__ == '__main__':
    check()
