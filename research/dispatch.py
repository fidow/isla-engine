"""Índice estático de las 256 funciones del intérprete."""
from analizar import ROOT, OUT, unpack
from struct import unpack_from
import csv
import capstone
def inspect():
    image,m=unpack((ROOT/'MONKEY/MONKEY.EXE').read_bytes())
    # DI inicial es el segmento de datos. En el bucle BX recibe el opcode * 4.
    assert image[0x14b85:0x14b88]==bytes.fromhex('bf 7b 19')
    assert image[0x6526:0x652a]==bytes.fromhex('ff 9f a2 0b')
    table=0x197b0+0xba2
    handlers={}
    for op in range(256):
        pos=table+4*op
        assert pos+2 in m['relocations']
        off,seg=unpack_from('<HH',image,pos)
        addr=seg*16+off
        assert addr<len(image)
        handlers[op]=addr
    return handlers,image
if __name__=='__main__':
    handlers,image=inspect()
    OUT.mkdir(exist_ok=True,parents=True)
    with (ROOT/'research/dispatch.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['opcode','image_offset'])
        writer.writerows((f'{op:02X}',f'{p:05X}') for op,p in handlers.items())
    md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_16)
    with (OUT/'handlers.asm').open('w') as f:
        for addr in sorted(set(handlers.values())|{0x64fc,0x64d8,0x64e4}):
            f.write(f'\n; 0x{addr:05X} — primer tramo\n'.replace('—','-'))
            for i in md.disasm(image[addr:addr+512],addr):
                f.write(f'{i.address:05X} {i.bytes.hex():16} {i.mnemonic} {i.op_str}\n')
                if i.mnemonic.startswith('ret'):break
    print(len(set(handlers.values())),'rutinas distintas')
