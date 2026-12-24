"""Coteja capturas con la composición deducida de EN 84 y el atlas extraído."""
import json,re,sys
from pathlib import Path
from PIL import Image

root=Path(__file__).resolve().parents[1]
script=(root/'src/salas/DISK_0005/LE/LF_0084/RO/EN.sc').read_text('ascii')
assert 'InitCharset(1)' in script and 'Center(),Color(0)' in script
glyphs=json.loads((root/'assets/fonts/1.json').read_text('utf8'))['glyphs']
alpha=Image.open(root/'assets/fonts/1.png').convert('RGBA').getchannel('A')
background=Image.open(root/'assets/backgrounds/0084.png').convert('RGB')
rows=re.findall(r'print\(254,\[(Left\(\),)?Pos\((\d+),(\d+)\),Text\("([^"]*)"\)',script)
assert len(rows)==19
ink=set()
odd=[]
for left,x,y,encoded in rows:
    text=re.sub(r'\\x([A-F0-9]{2})',lambda m:bytes([int(m[1],16)]).decode('cp850'),encoded)
    x,y=int(x),int(y)
    if not left:
        width=sum(glyphs[c]['w'] for c in text)
        x=(2*x-width)//2
        if width%2 and text.strip():odd.append((y,width,x))
    for ch in text:
        g=glyphs[ch]
        for j in range(g['h']):
            for i in range(g['w']):
                if alpha.getpixel((g['u']+i,g['v']+j)):
                    ink.add((x+i+g['x'],y+j+g['y']))
        x+=g['w']
if '--vga' in sys.argv:
    from struct import pack
    from unicorn.x86_const import UC_X86_REG_SI
    from cartelas_pueblo import frame as set_font
    from cartela_vga import CaptionVGA,DS
    vm=CaptionVGA()
    code=vm.records[84,'EN'][2][6:]
    cpu=vm.cpu
    cpu.mem_write(0x40000,code)
    cpu.reg_write(UC_X86_REG_SI,1)
    vm.run(0x9fd,0xa29)
    vm.w(0x742c,1)
    set_font(vm,1)
    cpu.mem_write(0x50006,bytes([254])*64000)
    pc=0x25
    # Una instrucción de formato y las 19 líneas del pergamino.
    for _ in range(20):
        assert code[pc:pc+2]==b'\x14\xfe',hex(pc)
        cpu.mem_write(DS+0x6f5a,pack('<HH',pc,0x4000))
        vm.run(0x64fe,0x652a)
        pc=vm.word(0x6f5a)
    assert pc==0x2b3
    data=cpu.mem_read(0x50006,64000)
    pixels={(i%320,i//320) for i,col in enumerate(data) if col==0}
    assert set(data)=={0,254} and pixels==ink,(len(pixels),len(ink),len(pixels^ink))
    assert odd==[(25,155,82),(41,157,81),(49,175,72)],odd
    print('VGA LF 84 ·',len(pixels),'píxeles coincidentes · y, ancho y origen de las tres líneas impares',odd)
for name in (item for item in (sys.argv[1:] or ['editor-receta','barco-receta']) if item!='--vga'):
    frame=Image.open(root/'build'/f'{name}.png').convert('RGB')
    w,h=frame.size
    assert (w,h) in ((320,200),(640,400)),frame.size
    wrong=[]
    for y in range(h):
        for x in range(w):
            p=x*320//w,y*200//h
            expected=(0,0,0) if p in ink else background.getpixel(p)
            if frame.getpixel((x,y))!=expected:wrong.append((x,y))
    print(name,len(ink),'píxeles de texto en 320x200, diferencias',len(wrong),'de',w*h)
    assert not wrong,wrong[:8]
