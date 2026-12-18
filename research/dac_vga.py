"""Observa las escrituras VGA del ejecutable aportado sin arrancar DOS."""
import json
from struct import pack
from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, UC_HOOK_INSN
from unicorn.x86_const import (UC_X86_INS_IN, UC_X86_INS_OUT, UC_X86_REG_BP,
                               UC_X86_REG_DS, UC_X86_REG_SS, UC_X86_REG_SP, UC_X86_REG_IP)
from analizar import ROOT, unpack
from bloques import children, read_block, require, transform


def palettes():
    seen=set()
    for disk in range(1,9):
        data=(ROOT/f'MONKEY/DISK{disk:02}.LEC').read_bytes().translate(transform)
        for _,tag,lf in children(data,6):
            if tag!=b'LF' or lf[12:14]!=b'RO':continue
            key=f"{int.from_bytes(lf[6:8],'little'):04}"
            _,room=read_block(lf,8)
            for _,kind,pa in children(room,6):
                if kind!=b'PA':continue
                require(key not in seen and len(pa)==776 and pa[6:8]==pack('<H',768),key)
                seen.add(key)
                rgb=json.loads((ROOT/f'assets/palettes/{key}.json').read_bytes())
                require(bytes.fromhex(''.join(rgb))==pa[8:],key)
                yield key,pa[8:]
    require(seen=={p.stem for p in (ROOT/'assets/palettes').glob('*.json')},'inventario PA')


def verify():
    image,_=unpack((ROOT/'MONKEY/MONKEY.EXE').read_bytes())
    cpu=Uc(UC_ARCH_X86,UC_MODE_16)
    cpu.mem_map(0,0x50000)
    cpu.mem_write(0,image)
    ds,stack,base=0x197b0,0x30000,0x40000
    cpu.reg_write(UC_X86_REG_DS,ds>>4)
    cpu.reg_write(UC_X86_REG_SS,stack>>4)
    cpu.reg_write(UC_X86_REG_SP,0xf000)
    cpu.reg_write(UC_X86_REG_BP,0x8000)
    out=[]
    def write(cpu,port,size,value,user):
        out.append((port,size,value))
    def read(cpu,port,size,user):
        require((port,size)==(0x3da,1),'estado de vídeo')
        return 8  # retrazado vertical disponible
    cpu.hook_add(UC_HOOK_INSN,write,None,1,0,UC_X86_INS_OUT)
    cpu.hook_add(UC_HOOK_INSN,read,None,1,0,UC_X86_INS_IN)
    def run(start,stop):
        cpu.emu_start(start,stop,count=30000)
        require(cpu.reg_read(UC_X86_REG_IP)==stop,hex(start))

    # Entradas simuladas del detector. Sin selección forzada por el usuario.
    cpu.mem_write(ds+0x2008,bytes(2))
    for adapter,mode in [(3,14),(4,19),(5,19)]:
        cpu.mem_write(stack+0x7ffc,bytes([adapter,0,0,0]))
        run(0xf230,0xf28a)
        run(0xf0f6,0xf0fe)
        require(cpu.mem_read(ds+0x7792,2)==pack('<H',mode),adapter)

    cpu.mem_write(ds+0x2e8c,pack('<HH',0,base>>4))
    cpu.mem_write(ds+0x4f8e,bytes(2))
    identity=list(range(256))
    def check(key,raw,table,indices,flags):
        out.clear()
        cpu.mem_write(ds+0x2098,bytes([flags]))
        cpu.mem_write(ds+0x36b2,pack('<256H',*table))
        cpu.mem_write(stack+0x7ff4,pack('<HH',2,base>>4))
        cpu.mem_write(stack+0x7ffc,pack('<H',256))
        run(0xf448,0xf506)
        expected=[]
        for i in indices:
            expected.append((0x3c8,1,i))
            start=3*table[i]
            expected.extend((0x3c9,1,c>>2) for c in raw[start:start+3])
        require(out==expected,(key,flags,len(out),len(expected)))
        return len(indices)

    pairs=json.loads((ROOT/'game/colores_modo4.json').read_bytes())
    total=changes=components=0
    for key,raw in palettes():
        cpu.mem_write(base,pack('<H',len(raw))+raw)
        run(0xf322,0xf339)
        require(cpu.mem_read(ds+0x5d38,512)==pack('<256H',*identity),key)
        total+=check(key,raw,identity,identity,1)
        components+=sum(c!=round((c>>2)*255/63) for c in raw)
        # Ensayo de la actualización incremental con una tabla de prueba.
        table=identity.copy()
        for src,dst in pairs.get(key,[]):table[dst]=src
        changed=[i for i in identity if table[i]!=i]
        changes+=check(key,raw,table,changed,2)
        check(key,raw,table,[],2)
    print(f'{total//256} paletas, {total} entradas VGA, {changes} sustituciones, {components} canales distintos al normalizar')


if __name__=='__main__':
    verify()
