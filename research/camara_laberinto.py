"""Desplazamiento horizontal de la sala 39, desde LS 202 hasta la espera de LS 203."""
from struct import pack,unpack_from
from unicorn import UC_HOOK_CODE,Uc,UC_ARCH_X86,UC_MODE_16
from unicorn.x86_const import UC_X86_REG_CS,UC_X86_REG_DS,UC_X86_REG_SS,UC_X86_REG_IP,UC_X86_REG_SP
from analizar import ROOT,unpack
from bloques import index_disks,require

DS=0x197b0
def measure():
    code,_=unpack((ROOT/'MONKEY/MONKEY.EXE').read_bytes())
    records=index_disks(ROOT/'MONKEY')
    script=records[39,'LS_0202'][2][7:]
    wait=records[39,'LS_0203'][2][7:]
    init=records[10,'SC_0001'][2][6:]
    require(init[0x760:0x765]==bytes.fromhex('1a13000600'),'ritmo habitual')
    require(wait[:2]==bytes([0xae,3]),'espera de cámara')
    cpu=Uc(UC_ARCH_X86,UC_MODE_16)
    cpu.mem_map(0,0x50000)
    cpu.mem_write(0,code)
    cpu.reg_write(UC_X86_REG_DS,DS>>4)
    cpu.reg_write(UC_X86_REG_SS,0x3000)
    def word(address,value):
        cpu.mem_write(DS+address,pack('<H',value))
    def read(address):
        return int.from_bytes(cpu.mem_read(DS+address,2),'little')
    def run(start,stop,limit=5000):
        cpu.reg_write(UC_X86_REG_CS,0)
        cpu.reg_write(UC_X86_REG_SP,0xf000)
        cpu.emu_start(start,stop,count=limit)
        return cpu.reg_read(UC_X86_REG_IP)
    def opcode(number):
        address,segment=unpack_from('<HH',code,0x1a352+number*4)
        return address+16*segment
    word(0x7756,init[0x763])
    for pulses in range(25):
        word(0x2ed0,pulses)
        require((run(0x3e8,0x400,64)==0x400)==(pulses==24),pulses)
    word(0x4f74,80)
    word(0x7752,160)
    word(0x7754,480)
    word(0x7764,0)
    word(0x7766,0)
    word(0x6f5c,0x4000)
    cpu.mem_write(0x40000,script)
    cpu.mem_write(0x40100,wait)
    cpu.hook_add(UC_HOOK_CODE,lambda cpu,*_:cpu.emu_stop(),begin=0x73a1,end=0x73a1)
    for pc,start,target in ((0x78,160,480),(0x45,480,160)):
        word(0x21dc,start)
        word(0x6f5a,pc+1)
        word(0x729b,script[pc])
        require(run(opcode(script[pc]),0x860d)==0x860d and read(0x3950)==target,pc)
        positions=[]
        for cycle in range(41):
            word(0x6f5a,0x101)
            # 7314 vuelve a la orden para ceder el turno. 73A1 sale sin espera.
            ip=run(opcode(wait[0]),0x7314)
            if ip!=0x7314:
                require(ip==0x73a1 and cycle==40 and read(0x21dc)==target,('espera',cycle,hex(ip)))
                break
            require(run(0x1570,0x16fe)==0x16fe,cycle)
            positions.append(8*read(0x394a))
        expected=list(range(8,321,8) if start==160 else range(312,-1,-8))
        require(positions==expected,positions)
        print(start,target,len(positions),'ciclos de 24 pulsos',positions)
        yield positions

def compare(binary,positions):
    import subprocess
    from itertools import groupby
    lines=subprocess.check_output([binary,'guide'],text=True).splitlines()
    crossings=[row.split() for row in lines if row.startswith('cruce ')]
    counts=[0,0]
    for key,rows in groupby(crossings,key=lambda row:tuple(row[1:5])):
        side=int(key[-1])%2
        expected=[x for x in positions[side] for _ in range(3)]
        rows=list(rows)
        actual=[int(row[9]) for row in rows]
        first=next((i for i,x in enumerate(actual) if x!=320*side),len(actual))
        require(actual[first:first+120]==expected,('cámara',key))
        require(actual[first+120:]==[320*(1-side)],('fin de espera',key))
        pair=list(key[1:3])
        require(all(row[12:14]==pair for row in rows[:-1]),('sustitución prematura',key))
        last=rows[-1][12:14]
        require(last[side]!=pair[side] and last[1-side]==pair[1-side],('pieza',key))
        counts[side]+=1
    require(all(counts),counts)
    print('Cruces comprobados hacia el este y el oeste',*counts)

if __name__=='__main__':
    import sys
    positions=list(measure())
    if len(sys.argv)>1:compare(sys.argv[1],positions)
