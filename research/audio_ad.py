"""Traza las escrituras AdLib de la edición DOS en los puertos 388h y 389h."""
from struct import pack
from unicorn import Uc,UC_ARCH_X86,UC_MODE_16,UC_HOOK_INSN,UC_HOOK_MEM_READ
from unicorn.x86_const import (UC_X86_INS_OUT,UC_X86_REG_CS,UC_X86_REG_DS,UC_X86_REG_ES,
                              UC_X86_REG_DI,UC_X86_REG_IP,UC_X86_REG_SP,UC_X86_REG_SS)
from analizar import ROOT,unpack
from bloques import require
from indice_audio import resources,ad

BASE=0x19200
CS=0xf55
def trace(number,count,reads=None):
    cpu=Uc(UC_ARCH_X86,UC_MODE_16)
    cpu.mem_map(0,0x50000)
    code,_=unpack((ROOT/'MONKEY/MONKEY.EXE').read_bytes())
    cpu.mem_write(0,code)
    data=ad(resources()[number])
    cpu.mem_write(0x40000,pack('<I2s',len(data)+6,b'AD')+data)
    def word(address,value):
        cpu.mem_write(BASE+address,pack('<H',value))
    def run(start,stop):
        cpu.reg_write(UC_X86_REG_CS,CS)
        cpu.reg_write(UC_X86_REG_SP,0xf000)
        cpu.emu_start(start,stop,count=50000)
        require(cpu.reg_read(UC_X86_REG_IP)+16*CS==stop,hex(start))
    cpu.reg_write(UC_X86_REG_SS,0x3000)
    cpu.reg_write(UC_X86_REG_DS,BASE//16)
    cpu.reg_write(UC_X86_REG_ES,0x4000)
    cpu.reg_write(UC_X86_REG_DI,4*number)
    word(0x162,0x197b)
    word(0x168,number)
    cpu.mem_write(0x197b0+0x656c+4*number,pack('<HH',0,0x4000))
    word(0x3a1,1)
    word(0x3a3,1)
    registers=bytearray(256)
    strikes=set()
    address=None
    def output(cpu,port,size,value,user):
        nonlocal address
        if port==0x388:address=value
        elif port==0x389:
            require(address is not None,port)
            if 0xb0<=address<=0xb8 and value&32:strikes.add(address-0xb0)
            registers[address]=value
            address=None
    cpu.hook_add(UC_HOOK_INSN,output,None,1,0,UC_X86_INS_OUT)
    if reads is not None:
        def record(uc,access,at,size,value,user):
            reads.update(range(at-0x40006,at-0x40006+size))
        cpu.hook_add(UC_HOOK_MEM_READ,record,None,0x40006,0x40006+len(data)-1)
    run(0x12b52,0x12c2a)
    for tick in range(count):
        strikes.clear()
        for _ in range(4):run(0x131bc,0x1320d)
        yield bytes(registers),strikes,tuple(cpu.mem_read(BASE+0x176,18)[::2])

def snapshots(number,reads=None):
    first=3*ad(resources()[number])[1]
    for r,strikes,states in trace(number,1200,reads):
        voices=[]
        for i in range(first,first+3):
            if states[i]==0:
                voices.append('-')
                continue
            mod=(i//3)*8+i%3
            carrier=mod+3
            voices.append('%d,%d,%d,%d,%d,%d,%d,%d,%d'%(states[i],r[160+i],r[176+i],(r[192+i]>>1)&7,
                    63-(r[64+carrier]&63),r[32+carrier]&15,63-(r[64+mod]&63),r[32+mod]&15,int(i in strikes)))
        yield ' '+' '.join(voices)
        if not any(states):break

def numbers():
    return [int(p.stem) for p in sorted((ROOT/'assets/sounds').glob('*.json'))]

def instruments(data,reads):
    # La orden 01 ocupa 15 bytes. Contrastar las lecturas del controlador
    # con los 14 primeros y el último, conservado como «extra» en el JSON.
    from efectos import decode
    at,total=2,0
    for voice in decode(data)['voices']:
        for seg in voice['segments']:
            require(all(i in reads for i in range(at,at+14)),('instrumento',at))
            require(at+14 not in reads and data[at+14]==seg['extra']==0,('extra',at+14))
            at+=15+11*len(seg['changes'])
            total+=1
        at+=int(voice['loop'])+1
    require(at==len(data),'longitud de instrumentos')
    return total

def compare(binary):
    import subprocess
    output=subprocess.check_output([binary,'--trace'],text=True).split('end\n')
    ids=numbers()
    require(len(ids)==70 and len(output)==len(ids)+1 and not output[-1],'banco de efectos')
    total=patches=0
    records=resources()
    truncated=[]
    for number,record in zip(ids,output):
        rows=record.splitlines()
        reads=set()
        expected=list(snapshots(number,reads))
        patches+=instruments(ad(records[number]),reads)
        require(len(expected)==len(rows),(number,len(expected),len(rows)))
        for tick,(actual,original) in enumerate(zip(rows,expected),1):
            require(actual==original,(number,tick,actual,original))
        total+=len(rows)
        if rows[-1]!=' - - -':truncated.append(number)
        if number in (10,12,21):
            print(number,len(rows),'actualizaciones',round(len(rows)*2521*4000/1193182,2),'ms')
    print(patches,'instrumentos con bytes 0–13 leídos y extra cero sin leer')
    print(len(ids),'efectos,',total,'actualizaciones. Continúan tras 1200:',truncated)

if __name__=='__main__':
    import sys
    if len(sys.argv)==2:compare(sys.argv[1])
    else:
        for number in (10,12):
            for tick,row in enumerate(snapshots(number),1):print(number,tick,row)
