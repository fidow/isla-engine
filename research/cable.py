"""Coteja el movimiento, las capas y las órdenes de sonido de LS 203. Solo investigación."""
import json
from PIL import Image
from vestuario import extract
from struct import iter_unpack, pack, unpack_from
from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, UC_HOOK_CODE
from unicorn.x86_const import (UC_X86_REG_CS, UC_X86_REG_DS, UC_X86_REG_IP,
                              UC_X86_REG_SP, UC_X86_REG_SS)
from analizar import ROOT, unpack
from bloques import children, index_disks, read_block, require, transform

DS=0x197b0
BASE=0x40000

def crossing(reverse):
    code,_=unpack((ROOT/'MONKEY/MONKEY.EXE').read_bytes())
    script=index_disks(ROOT/'MONKEY')[48,'LS_0203'][2][7:]
    cpu=Uc(UC_ARCH_X86,UC_MODE_16)
    cpu.mem_map(0,0x50000)
    cpu.mem_write(0,code)
    cpu.reg_write(UC_X86_REG_DS,DS>>4)
    cpu.reg_write(UC_X86_REG_SS,0x3000)
    def word(offset,value):
        cpu.mem_write(DS+offset,pack('<H',value))
    def read(offset,n=2):
        return int.from_bytes(cpu.mem_read(DS+offset,n),'little')
    def run(start,stop,expected=None):
        cpu.reg_write(UC_X86_REG_CS,0)
        cpu.reg_write(UC_X86_REG_SP,0xf000)
        cpu.emu_start(start,stop,count=50000)
        actual=cpu.reg_read(UC_X86_REG_IP)
        require(actual==(expected or stop),(hex(start),hex(actual)))
    def load(cpu,addr,size,user):
        word(0x7704,0)
        word(0x7706,BASE>>4)
        cpu.reg_write(UC_X86_REG_IP,0x65a6)
    cpu.hook_add(UC_HOOK_CODE,load,begin=0x65b8,end=0x65b8)
    disk=(ROOT/'MONKEY/DISK05.LEC').read_bytes().translate(transform)
    _,fo=read_block(disk,6)
    _,lf=read_block(disk,dict(iter_unpack('<BI',fo[7:]))[48])
    _,ro=read_block(lf,8)
    blocks={tag:data for _,tag,data in children(ro,6)}
    cpu.mem_write(0x42000,blocks[b'BX'][6:])
    word(0x2fce,0x5100)
    word(0x5100,0)
    word(0x5102,0x4200)
    word(0x4f78,48)
    word(0x5be8,48)
    # Tabla SA. Entrar justo después de la reserva de memoria de DD3A.
    a,low,b,high=unpack_from('<4H',blocks[b'SA'],6)
    from unicorn.x86_const import UC_X86_REG_BP, UC_X86_REG_AX, UC_X86_REG_DX
    cpu.reg_write(UC_X86_REG_BP,0xe000)
    cpu.reg_write(UC_X86_REG_AX,6)
    cpu.reg_write(UC_X86_REG_DX,0x4400)
    cpu.mem_write(0x3e008,pack('<4H',low,a,high,b))
    run(0xdd57,0xdda1)
    word(0x6fb4,0x4400)
    word(0x7732,1)
    # Locales de las ramas de LS 203 y banderas del cable.
    coords=(153,43,248,21) if reverse else (248,21,153,43)
    for i,v in enumerate(coords):word(0x6264+i*2,v)
    for i in range(10,16):cpu.mem_write(0x42000+1+i*20+17,bytes([6 if reverse else 5]))
    word(0x6270,250 if reverse else 251)
    # El traje está disponible en memoria, igual que después de la precarga.
    co35,co=(data for _,kind,data in children(lf,8) if kind==b'CO')
    cpu.mem_write(0x46000,co)
    cpu.mem_write(0x48000,co35)
    word(0x5200+35*4,0)
    word(0x5202+35*4,0x4800)
    word(0x5278,0x5200)
    word(0x5200+36*4,0)
    word(0x5202+36*4,0x4600)
    for i,base in enumerate((0x1d86,0x6158,0x7250,0x44d6,0x728e),1):
        cpu.mem_write(DS+base+1,bytes([i]))
    cpu.mem_write(DS+0x6910,bytes([255])*128)
    # Relacionar punteros a celdas con los índices de los atlas editables.
    costumes={}
    for number in (35,36):
        path=ROOT/f'src/salas/DISK_0005/LE/LF_0048/CO_{number:04}'
        require(path.read_bytes()==(co35 if number==35 else co),('CO',number))
        palette,cells,_,_=extract(path)
        data=json.loads((ROOT/f'assets/animations/{number:04}.json').read_bytes())
        require(data['palette']==palette and len(data['frames'])==len(cells),number)
        with Image.open(ROOT/f'assets/sprites/{number:04}.png') as sheet:
            for index,image,meta in cells.values():
                item=data['frames'][index]
                u,v=item['u'],item['v']
                require(all(item[key]==value for key,value in meta.items()),(number,index,'origen'))
                require((item['w'],item['h'])==image.size and
                        sheet.crop((u,v,u+item['w'],v+item['h'])).tobytes()==image.tobytes(),
                        (number,index,'píxeles'))
        costumes[number]=(cells,data)
    # Interceptar el dibujo de cada celda, conservando el avance de las capas.
    frames=[]
    def draw(cpu,addr,size,user):
        bp=cpu.reg_read(UC_X86_REG_BP)
        y,x=unpack_from('<hh',cpu.mem_read(0x30000+bp-10,4))
        frames.append((read(0x3247,1),read(0x555c),x,y))
    cpu.hook_add(UC_HOOK_CODE,draw,begin=0xde47,end=0xde47)
    # Retornar tras calcular las coordenadas, antes de escribir en vídeo.
    cpu.mem_write(0xde47,bytes.fromhex('31c089ec5dcb'))
    def paint(number,pose,age):
        frames.clear()
        cpu.mem_write(DS+0x2e92,bytes([1]))
        run(0xdaa6,0xdaef)
        direction=2 if reverse else 3
        require((read(0x3d35,1),read(0x4e25,1),read(0x7673,1))==
                (number,direction,pose),('pose',number,pose,age))
        cells,data=costumes[number]
        layers=data['actions'][str(pose*4+direction)]
        expected=[]
        dx=dy=0
        for layer,track in sorted(layers.items()):
            if not track:continue
            series=track['frames']
            index=series[age%len(series) if track['loop'] else min(age,len(series)-1)]
            c=data['frames'][index]
            expected.append((int(layer),index,c['x']+dx,c['y']+dy))
            dx+=c['dx']
            dy-=c['dy']
        actual=[(layer,cells[offset][0],x,y) for layer,offset,x,y in frames]
        # El dibujante conserva la imagen de enganche tras agotar el contador.
        if number==35 and age>=6:
            require(not actual and not read(0x7713,1),'enganche inmóvil')
        else:
            require(actual==expected,(number,pose,age,actual,expected))
    events=[]
    def sound(cpu,addr,size,user):
        sp=cpu.reg_read(UC_X86_REG_SP)
        events.append((len(samples),'start' if addr==0x8148 else 'stop',
                       int.from_bytes(cpu.mem_read(0x30000+sp+4,2),'little')))
    for target in (0x8148,0xf550+0x7c92):
        cpu.hook_add(UC_HOOK_CODE,sound,begin=target,end=target)
        cpu.mem_write(target,bytes([0xcb]))
    cpu.mem_write(BASE,script)
    cpu.mem_write(DS+0x6052,bytes(20))
    cpu.mem_write(DS+0x6053,bytes([2]))
    cpu.mem_write(DS+0x60b7,bytes([2]))
    word(0x60cc,203)
    word(0x6006,0xaf)
    word(0x6008,0)
    cpu.mem_write(DS+0x606a,bytes(4))
    def reached(cpu,addr,size,user):
        if read(0x6f5a)==0xf4:cpu.emu_stop()
    cpu.hook_add(UC_HOOK_CODE,reached,begin=0x64fe,end=0x64fe)
    samples=[]
    run(0x649c,0x64d7)
    word(0x7756,6)
    for step in range(11):
        paint(35,8,step)
        word(0x2ed0,24)
        run(0x3e8,0x423)
        run(0x649c,0x64d7)
    require((read(0x4fc2),read(0x4ffe))==(16,4),'velocidad')
    for cycle in range(100):
        require(read(0x6006)==0xe0,'WaitForActor')
        run(0xb81c,0xb83d)
        x,y,zone=read(0x3d1c),read(0x3d90),read(0x4f55,1)
        scale=read(0x38c4)
        if scale==32768:scale=cpu.mem_read(0x44006+y,1)[0]
        done=not read(0x4dcf,1)
        paint(36,3 if done else 2,0 if done else cycle)
        samples.append((x,y,zone,scale))
        run(0x649c,0x64d7)
        if done:
            require(read(0x6006)==0xf0 and (x,y)==coords[2:],'fin del cruce')
            expected=[(0,'start',10),(len(samples),'stop',10)]
            if not reverse:expected.append((len(samples),'start',12))
            require(events==expected,events)
            for pause in range(5):
                run(0xb81c,0xb83d)
                paint(36,3,pause+1)
                run(0x649c,0x64d7,0x64fe if pause==4 else None)
            return samples
    raise AssertionError('No se llegó al extremo')

if __name__=='__main__':
    import re
    test=(ROOT/'tests/pueblo.cpp').read_text('utf8')
    data=test.split('// research/cable.py,')[1].split('};')[0]
    expected=[tuple(map(int,row)) for row in re.findall(r'\{(\d+),(\d+),(\d+),(\d+)\}',data)]
    require(len(expected)==75,'muestras del ensayo nativo')
    for reverse in (False,True):
        rows=crossing(reverse)
        require(rows==(expected[35:] if reverse else expected[:35]),'diferencia en el trayecto')
        print('Vuelta' if reverse else 'Ida',len(rows),rows[-1],len(rows)+16,'ciclos de animación y órdenes de sonido OK')
