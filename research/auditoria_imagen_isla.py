"""SC 154 y SC 41 con dibujo VGA real. Contrasta índices de paleta, sin fondo ni máscara."""
import sys
import re
import subprocess
from auditoria_escena_isla import Scene
from marcha_pueblo import disks
from capas_marcha import atlas
from struct import pack,unpack
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_IP,UC_X86_REG_BX,UC_X86_REG_SS
from bloques import require

def scope(room=11,angle=4):
    code=disks()[16,'SC_0154'][2][6:]
    s=Scene(room,{154:code})
    facing=int(room==11 or angle<=3)
    s.actor(1,(204,103) if room==11 else (262,111),facing,(8,2),24)
    raw,cells=atlas(100)
    require(254 not in raw[8:24],100)
    s.cpu.mem_write(0x46000,raw)
    s.word(0x5278,0x5200)
    s.cpu.mem_write(s.ds+0x5200+100*4,pack('<HH',0,0x4600))
    s.cpu.mem_write(s.ds+0x6910,bytes([255])*128)
    s.word(0x38c4,140 if room==11 else 255)
    s.word(0x7730+2*241,angle)
    s.slot(3,154,0x5e)
    s.word(0x6240+34*3,int(room==16 and angle in (3,4,5)))
    s.cpu.mem_map(0x50000,0x20000)
    s.cpu.mem_write(0xe4c6,b'\xcb')
    for offset,value in [(0x3b9c,144),(0x6f70,0x5000),(0x6f90,0x6000),(0x6f2a,5760),(0x7742,11)]:
        s.word(offset,value)
    s.cpu.mem_write(s.ds+0x557a,bytes([255])*16)
    blank=bytes([254])*(320*144)
    frame=[]
    def record(c,*_):
        frame.append((s.read(0x3247,1),cells[s.read(0x555c)][0]))
    s.cpu.hook_add(UC_HOOK_CODE,record,begin=0xde47,end=0xde47)

    # La fase de texto se excluye por igual en las dos ejecuciones.
    def command(c,*_):
        pc=s.read(0x6f5a)-1
        if pc==0x9e:
            s.word(0x6f5a,0x380)
            c.reg_write(UC_X86_REG_IP,0x652a)
        if pc==0x3ad:
            c.reg_write(UC_X86_REG_IP,0x64d7)
    s.cpu.hook_add(UC_HOOK_CODE,command,begin=0x6526,end=0x6526)
    for i in range(90):
        s.word(0x2ed0,24)
        s.run(0x3e8,0x423)
        s.run(0x649c,0x64d7)
        if s.read(0x6f5a)==0x3ae:return
        s.byte(0x2e92,1)
        s.byte(0x7713,1)
        frame.clear()
        s.cpu.mem_write(0x50006,blank)
        s.cpu.reg_write(UC_X86_REG_BX,1)
        s.cpu.reg_write(UC_X86_REG_SS,s.ds>>4)
        s.run(0xb8d1,0xb96f)
        s.cpu.reg_write(UC_X86_REG_SS,0x3000)
        data=bytes(s.cpu.mem_read(0x50006,len(blank)))

        pixels={m.start():data[m.start()] for m in re.finditer(rb'[^\xfe]',data)}
        yield i,s.read(0x7673,1),frame[:],s.read(0x2284,1),pixels
    raise AssertionError('No termina SC 154')


def birds(stage,count,hero,origin):
    scripts={n:bytearray(disks()[2,f'SC_{n:04}'][2][6:]) for n in (41,38,39,37)}
    data=disks()[2,'SC_0096'][2][6:]
    # Solo se omiten los nombres. Se conserva la orden de traje y escala previa.
    for n,pc,end in [(38,0x14,0x1e),(39,0x24,0x2e),(37,0x22,0x2c),(37,0x1e1,0x1ea)]:
        require(scripts[n][pc]==0xf,(n,pc))
        scripts[n][pc:pc+4]=pack('<BBh',255,0x18,end-pc-4)
    s=Scene(2,{n:bytes(d) for n,d in scripts.items()},range(9,13))
    s.actor(1,hero,2)
    require(s.pose(1)[:2]==hero,hero)
    s.cpu.mem_map(0x50000,0x40000)
    s.word(0x5278,0x5200)
    s.cpu.mem_write(s.ds+0x6910,bytes([255])*128)
    for num,seg in [(5,0x7000),(17,0x8000)]:
        raw,_=atlas(num)
        require(254 not in raw[8:24],num)
        s.cpu.mem_write(seg*16,raw)
        s.cpu.mem_write(s.ds+0x5200+num*4,pack('<HH',0,seg))
    s.word(0x7730+145*2,stage)
    s.cpu.mem_write(0xe4c6,b'\xcb')
    for offset,value in [(0x3b9c,200),(0x6f70,0x5000),(0x6f90,0x6000),(0x6f2a,8000),(0x7742,11)]:
        s.word(offset,value)
    s.cpu.mem_write(s.ds+0x557a,bytes([255])*16)
    blank=bytes([254])*(320*200)
    def command(c,*_):
        slot=s.read(0x6000,1)
        n=s.read(0x60ca+2*slot)
        pc=s.read(0x6f5a)-1
        # Se omite la gestión de caché. GetStringChar usa el byte escrito por SC 96.
        skip={(39,0):6,(39,0x85):0x88,(41,0x69):0x6f}.get((n,pc))
        if n==37 and pc in (0xbe,0xee):
            base=0x6240+34*slot
            index=s.read(base+10)
            code=0xd0+5*(index+64*(pc==0xbe))
            require(data[code+3]==index,(code,index))
            s.word(base+8,data[code+4])
            skip=pc+7
        if skip:
            s.word(0x6f5a,skip)
            c.reg_write(UC_X86_REG_IP,0x652a)
    s.cpu.hook_add(UC_HOOK_CODE,command,begin=0x6526,end=0x6526)
    s.slot(3,41)
    for i in range(count):
        s.step()
        if origin:s.word(0x2084,200-origin)
        s.run(0xb83e,0xb8b4)
        ints=unpack('<3H',s.cpu.mem_read(s.ds+0x5018,6))
        frame=[]
        s.cpu.mem_write(0x50006,blank)
        for n in (3,4):
            if s.read(0x5be7+n,1)!=2:continue
            s.byte(0x2e92,n)
            s.byte(0x7712+n,1)
            s.cpu.reg_write(UC_X86_REG_BX,n)
            s.cpu.reg_write(UC_X86_REG_SS,s.ds>>4)
            s.run(0xb8d1,0xb96f)
            s.cpu.reg_write(UC_X86_REG_SS,0x3000)
            x,y,f,_=s.pose(n)
            y-=s.read(0x207e+2*n)
            frame.append((n,(x+32768)%65536-32768,(y+32768)%65536-32768,f,s.read(0x7672+n,1),s.read(0x2284,1),s.read(0x3d34+n,1)))

        buf=bytes(s.cpu.mem_read(0x50006,len(blank)))
        pixels={m.start():buf[m.start()] for m in re.finditer(rb'[^\xfe]',buf)}
        yield i,frame,ints,pixels


def compare_scope(exe):
    n=p=0
    for room in (11,16):
        for angle in range(1,8):
            out=subprocess.check_output([exe],input=f'{room} {angle}\n',text=True).splitlines()
            frames=list(scope(room,angle))
            require(len(out)==len(frames)==(34 if room==16 and angle not in (3,4,5) else 50),(room,angle,len(out),len(frames)))
            for line,(i,action,cells,scale,pixels) in zip(out,frames):
                row=list(map(int,line.split()))
                game=dict(zip(row[::2],row[1::2]))
                require(pixels==game,("catalejo",room,angle,i,action,cells,scale,len(pixels),len(game)))
                n+=1
                p+=len(pixels)
    print(f'Catalejo. {n} ciclos, {p} píxeles de actor')


def compare_birds(exe):
    n=p=active=0
    centers=[(160,100),(14,127),(312,115),(178,185),(258,14)]
    cases=[(stage,count,x,y,0) for x,y in centers for stage,count in [(1,270),(2,105)]]
    cases+=[(1,1,160,100,k) for k in (228,229,230)]
    for stage,count,x,y,origin in cases:
        args=f'{stage} {count} {x} {y} {origin}'
        rows=subprocess.check_output([exe],input=args+'\n',text=True).splitlines()
        for line,(i,frame,ids,pixels) in zip(rows,birds(stage,count,(x,y),origin),strict=True):
            raw=list(map(int,line.split()))
            game=dict(zip(raw[12::2],raw[13::2],strict=True))
            require(ids[:len(frame)+1]==(1,)+tuple(b[0] for b in frame),('orden',args,i,ids,frame))
            # SC 38 deja el actor fuera de pantalla al terminar. El motor lo
            # omite entre pasadas. Se coteja la imagen completa en los dos casos.
            for j in range(2):
                v,xp,yp,pose,scale,suit=raw[j*6:j*6+6]
                if v:
                    expected=(j+3,xp,yp,2,pose,scale,suit)
                    require(expected in frame,('estado ave',args,i,frame,expected))
                    active+=1
            require(pixels==game,('aves',args,i,frame,len(pixels),len(game)))
            if origin:
                require(len(pixels)=={228:38,229:31,230:0}[origin],('límite',origin,len(pixels)))
            n+=1
            p+=len(pixels)
    print(f'Aves. {n} ciclos, {active} estados activos, {p} píxeles de actor.')


if __name__=="__main__":
    compare_scope(sys.argv[1])
    compare_birds(sys.argv[1])
