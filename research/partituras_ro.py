"""Contrasta en memoria los mensajes MPU-401 de los 19 temas RO de la copia local."""
from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, UC_HOOK_CODE, UC_HOOK_INSN
from unicorn.x86_const import (UC_X86_INS_IN, UC_X86_INS_OUT, UC_X86_REG_CS, UC_X86_REG_DS,
                               UC_X86_REG_ES, UC_X86_REG_IP, UC_X86_REG_SP, UC_X86_REG_SS)
from struct import pack
import json
from analizar import ROOT, unpack
from audio_ad import CS
from bloques import require
from indice_audio import resources
from roland import channel


BASE = 0x19790
SHARED = 0x197b0


def compare(number, code, score):
    cpu = Uc(UC_ARCH_X86, UC_MODE_16)
    cpu.mem_map(0, 0x60000)
    cpu.mem_write(0, code)
    cpu.mem_write(BASE, bytes(32))
    cpu.mem_write(BASE+10, b'\xff\xff')
    cpu.mem_write(SHARED+0x4fae, b'\0')
    cpu.mem_write(SHARED+0x5b14, b'\0')
    cpu.mem_write(CS*16+0x4246, pack('<H', SHARED//16))
    cpu.mem_write(SHARED+0x656c+4*number, pack('<HH', 0, 0x5000))
    cpu.mem_write(0x50000, score)
    cpu.reg_write(UC_X86_REG_SS, 0x3000)
    cpu.reg_write(UC_X86_REG_DS, BASE//16)
    cpu.reg_write(UC_X86_REG_ES, SHARED//16)

    def word(offset):
        return int.from_bytes(cpu.mem_read(BASE+offset,2),'little')

    def run(start, end):
        cpu.reg_write(UC_X86_REG_CS, CS)
        cpu.reg_write(UC_X86_REG_SP, 0xf000)
        cpu.mem_write(0x3f004, pack('<H',4*number))
        cpu.emu_start(start, end, count=50000)
        require(cpu.reg_read(UC_X86_REG_IP)+16*CS==end, hex(start))

    events, loops = [], []
    tick = 0

    def send(_, port, size, value, __):
        require((port,size)==(0x330,1), (port,size))
        events.append((tick,value))

    def marker(*_):
        events.append((tick,'mark'))

    def repeat(*_):
        loops.append((tick,len(events)))

    cpu.hook_add(UC_HOOK_INSN, lambda *args:0, None, 1, 0, UC_X86_INS_IN)
    cpu.hook_add(UC_HOOK_INSN, send, None, 1, 0, UC_X86_INS_OUT)
    cpu.hook_add(UC_HOOK_CODE, marker, begin=0x139b4, end=0x139b4)
    cpu.hook_add(UC_HOOK_CODE, repeat, begin=0x13976, end=0x13976)
    run(0x139c9,0x13a1d)
    require(events==[(0,b) for i in range(16) for b in (0xb0+i,123,0)],events[:48])
    events.clear()
    require(word(3)==1 and word(5)==8 and word(10)==4*number,'inicio RO')

    # Una interrupción por iteración, sin pausas y con el puerto listo.
    while word(3) and len(loops)<2:
        tick+=1
        require(tick<200000,(number,tick))
        run(0x138a6,0x13909)
    book=json.loads((ROOT/f'assets/music/roland/{number:04d}.json').read_bytes())
    require((book['clockHz'],book['divisor'])==(1193182,5041),'reloj RO')
    require(book['loop']==bool(loops),(number,loops))
    cutoff=loops[-1][1] if loops else len(events)
    actual=events[:cutoff]
    expected=[]
    for turn in range(2 if loops else 1):
        for event in book['events']:
            t=1+turn*book['length']+event[0]
            if event[1]=='marker':
                expected.append((t,'mark'))
            else:
                expected.extend((t,b) for b in channel(event))
        if loops:
            require(loops[turn]==(1+(turn+1)*book['length'],len(expected)),(number,turn,loops))
    require(tick==1+(2 if loops else 1)*book['length'],(tick,book['length']))
    require(len(actual)==len(expected),(number,len(actual),len(expected)))
    for i,(real,goal) in enumerate(zip(actual,expected)):
        require(real==goal,(number,i,real,goal))
    require(word(8)==sum(b=='mark' for _,b in events),'contador de marcas')
    markers=sum(b=='mark' for _,b in actual)
    first=next(e[0] for e in book['events'] if e[1]=='noteOn')+1
    print(number, first, book['length']+1, book['length'] if loops else 0, len(actual)-markers, markers, sep=' | ')
    return len(actual)-markers,markers


def main():
    code,_=unpack((ROOT/'MONKEY/MONKEY.EXE').read_bytes())
    require(code[0x13810:0x13813]==bytes.fromhex('b8 b1 13'),'divisor de RO')
    tracks={n:data for n,data in resources().items() if data[4:6]==b'RO'}
    require(len(tracks)==19,'partituras RO')
    print('RO | Primer ataque | Fin de la primera vuelta | Período | Bytes | Marcas')
    print('---:|---:|---:|---:|---:|---:')
    counts=[compare(n,code,data) for n,data in sorted(tracks.items())]
    print('RO',len(tracks),'temas,',sum(n for n,_ in counts),'bytes y',sum(n for _,n in counts),'marcas.')


if __name__=='__main__':
    main()
