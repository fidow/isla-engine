"""Mide los plazos de los 90 bloques WA con el altavoz y el puerto C0h, y la ruta mixta WA/AD."""
from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, UC_HOOK_INSN
from unicorn.x86_const import (UC_X86_INS_IN, UC_X86_INS_OUT, UC_X86_REG_CS, UC_X86_REG_DS,
                               UC_X86_REG_ES, UC_X86_REG_IP, UC_X86_REG_SP, UC_X86_REG_SS)
from struct import pack
from analizar import ROOT, unpack
from audio_ad import CS
from bloques import require
from indice_audio import resources, chunk, ad


BASE = 0x179e0
SHARED = 0x197b0


def measure(number, code, score, mode, limit):
    psg,dual=mode==1,mode==2
    cpu = Uc(UC_ARCH_X86, UC_MODE_16)
    cpu.mem_map(0, 0x60000)
    cpu.mem_write(0, code)
    cpu.mem_write(SHARED+0x4fae, b'\0')
    cpu.mem_write(SHARED+0x5b14, b'\0')
    cpu.mem_write(SHARED+0x2286, pack('<H', int(psg)))
    cpu.mem_write(CS*16+0x1eea, pack('<H', SHARED//16))
    cpu.mem_write(SHARED+0x729c, pack('<H',0x220))
    cpu.mem_write(CS*16+0x2645, pack('<H', SHARED//16))
    cpu.mem_write(SHARED+0x656c+4*number, pack('<HH', 0, 0x5000))
    cpu.mem_write(0x50000, score)
    cpu.reg_write(UC_X86_REG_SS, 0x3000)
    cpu.reg_write(UC_X86_REG_DS, BASE//16)
    cpu.reg_write(UC_X86_REG_ES, SHARED//16)
    cpu.reg_write(UC_X86_REG_CS, CS)
    cpu.mem_write(0x3f004, pack('<H',4*number))

    def word(offset):
        return int.from_bytes(cpu.mem_read(BASE+offset,2),'little')

    def run(start, end):
        cpu.reg_write(UC_X86_REG_ES, SHARED//16)
        cpu.reg_write(UC_X86_REG_SP, 0xf000)
        cpu.emu_start(start, end, count=50000)
        require(cpu.reg_read(UC_X86_REG_IP)+16*CS==end, (number,psg,hex(start),hex(cpu.reg_read(UC_X86_REG_IP)+16*CS)))

    ports = [0,0]
    first = 0
    tick = 0

    def send(_, port, size, value, __):
        nonlocal first
        if dual:
            require(0x220<=port<=0x223,port)
            if port&1:
                ports[(port-0x220)//2]=value
            elif ports[(port-0x220)//2] in range(4) and value and not first:
                first=tick
            return
        require(size == 1 and port in ((0xc0,) if psg else (0x42,0x61)),(port,size))
        if psg:
            active = (value & 0x90)==0x90 and (value&15)<15
        else:
            active = port==0x61 and (value&3)==3
        if active and not first:
            first = tick

    cpu.hook_add(UC_HOOK_INSN, lambda *args:0, None, 1, 0, UC_X86_INS_IN)
    hook=cpu.hook_add(UC_HOOK_INSN, send, None, 1, 0, UC_X86_INS_OUT)
    if dual:
        run(0x1213c,0x12142)
    elif psg:
        run(0x11922,0x11928)
    else:
        run(0x1191b,0x11921)
    active=0x9f4 if dual else 4
    channels=0xe8e if dual else 0x48
    require(word(active)==4*number,(number,word(active)))
    pos=16 if psg or dual else 8
    song=dual and score[8]==128
    if song:
        require(word(0xa1d)==0x99,(number,'partitura'))
    for i in range(0 if song else 4):
        pointer=int.from_bytes(score[pos+i*2:pos+i*2+2],'little')
        require(word(channels+0x32*i)==int(bool(pointer)),(i,pointer,word(channels+0x32*i)))
        if pointer:
            require(word(channels+2+0x32*i)==pointer and 24<=pointer<len(score),(i,pointer))
    while word(active) and tick<limit:
        tick+=1
        if dual:
            run(0x11c43,0x11cbd)
        else:
            run(0x114bb,0x1152e)
        if tick==first:
            cpu.hook_del(hook)
    return first,tick,bool(word(active)),word(0xe67 if dual else 0x20)


def main():
    code,_=unpack((ROOT/'MONKEY/MONKEY.EXE').read_bytes())
    for address in (0x1146b,0x11bc8):
        require(code[address:address+3]==bytes.fromhex('b8 b1 13'),'divisor de WA')
    tracks={n:data for n,data in resources().items() if data[4:6]==b'SO'}
    require(len(tracks)==90,'banco de WA')
    print('Recurso | Inicio 61h | Fin 61h | Inicio C0h | Fin C0h | Inicio mixto | Fin mixto')
    print('---:|---:|---:|---:|---:|---:|---:')
    for number,data in sorted(tracks.items()):
        row=[number]
        wa=chunk(data,6,b'WA')
        song=ad(data)[2]==128
        # 1221D reconoce las partituras por la marca 80h en el byte +8.
        # Para los efectos, 1233E interpreta la segunda tabla de voces WA.
        alternate=chunk(data,6+len(wa),b'AD') if song else wa
        limit=30000 if song else 2400
        for mode,score in enumerate((wa,wa,alternate)):
            first,ticks,active,_=measure(number,code,score,mode,limit)
            row.extend([first if first else '—',('≥' if active else '')+str(ticks)])
        print(*row,sep=' | ',flush=True)


if __name__=='__main__':
    main()
