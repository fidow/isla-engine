"""Prueba de las referencias estáticas del controlador AD. No se usa durante el juego."""
from analizar import ROOT,unpack
import capstone as cs
from struct import unpack_from

image,_=unpack((ROOT/'MONKEY/MONKEY.EXE').read_bytes())
md=cs.Cs(cs.CS_ARCH_X86,cs.CS_MODE_16)
def verify(offset,expected):
    ins=next(md.disasm(image[offset:offset+12],offset))
    actual=ins.mnemonic+' '+ins.op_str
    assert actual==expected,(hex(offset),actual,expected)

for at,command in {
    0x12b5f:'mov bl, byte ptr es:[si + 7]',0x12b6d:'mov al, byte ptr es:[si + 6]',
    0x12b84:'cmp ax, word ptr [bx + 0x1e4]',0x12b88:'jb 0x12b4f',
    0x12bf5:'cmp al, 0xff',0x12bfd:'add si, 0xf',0x12c06:'add si, 0xb',
    0x12c0b:'cmp al, 0x80',0x12c1b:'mov word ptr [bx + 0x1b8], ax',
    0x132a2:'cmp al, 0x80',0x132e7:'mov ax, word ptr [bx + 0x1b8]',
    0x132f3:'jmp 0x13223',0x1331d:'mov cx, 2',0x133a6:'add si, 5',
    0x13326:'test al, 0x80',0x1336a:'test al, 8',0x1336e:'test al, 0x10',
    0x13377:'call 0x135c9',0x135dd:'or al, 0x20',0x1338a:'test al, 0x20',
    0x133f1:'mov dl, 0x76',0x133ff:'mov dl, 8',0x1341e:'and al, 7',
    0x134ee:'test al, 0x40',0x134f2:'call 0x1377e',
    0x131a0:'mov dx, 0x388',0x131a3:'out dx, al',0x131af:'out dx, al',
    0x131c0:'mov ax, 0x1920',0x13499:'mov ax, word ptr [bx + 0x44a]',
    0x134a7:'mov ax, word ptr [bx + 0x46a]'}.items():
    verify(at,command)
base=0x1920*16
assert unpack_from('<16H',image,base+0x44a)==(1,4,6,8,10,14,18,24,36,64,100,160,240,340,600,1200)
assert unpack_from('<16H',image,base+0x46a)==tuple(n*0x1111 for n in range(16))
assert list(image[base+0x41c:base+0x423])==[160,192,64,32,64,32,0]
assert list(image[base+0x423:base+0x42a])==[255,14,63,15,63,15,0]
# Controlador de la configuración alternativa RO.
verify(0x13810,'mov ax, 0x13b1')
verify(0x138fb,'dec word ptr [3]')
verify(0x13948,'cmp al, 0xf0')
verify(0x13954,'cmp al, 0xa0')
verify(0x13972,'cmp al, 0xff')
verify(0x13976,'mov word ptr [5], 8')
verify(0x1397f,'and al, 0xf')
verify(0x139b4,'inc word ptr [8]')
verify(0x139bf,'mov dx, 0x330')
print('OK prioridad, grupos, bucles, modulación, registros y tablas AD')
