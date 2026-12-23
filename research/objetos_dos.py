"""Compara los recortes RGB de prueba_escenas con los discos y el dibujante VGA."""
from functools import lru_cache
from struct import pack, unpack_from
import subprocess
import sys
from unicorn.x86_const import UC_X86_REG_BX, UC_X86_REG_SP, UC_X86_REG_SS
from bloques import children, index_disks, require, root
from capas_marcha import atlas, prepare_costume
from marcha import prepare
from planos_vga import unpack_pixels
from ritmo_melee import Scheduler
from seleccion_dos import SeleccionDOS


class Sprite:
    """Un actor en una página limpia de 320×144. Las capas se componen después."""
    def __init__(self, room, suit, x, y, face, *, camera=0, mask=None, scale=255):
        self.actor = o = prepare(x,y,face,room,0)
        self.face = face
        self.left = camera
        c = o.cpu
        c.mem_map(0x50000,0x20000)
        prepare_costume(o,suit,face)
        def word(offset,value):
            c.mem_write(o.DS+offset,pack('<H',value))
        raw = atlas(suit)[0]
        self.empty = next(n for n in range(255,0,-1) if n not in raw[8:24])
        # Se omite la lista de zonas a repintar. El ejecutable decide qué
        # celdas dibujar y escribe los índices con sus rutinas de vídeo.
        c.mem_write(0xe4c6,b'\xcb')
        word(0x3b9c,144)
        word(0x6f70,0x5000)
        word(0x6f90,0x6000)
        word(0x6f2a,5760)
        word(0x7742,11)
        word(0x394a,camera//8)
        word(0x38c4,scale)
        c.mem_write(o.DS+0x557a,bytes([255])*16)
        c.mem_write(o.DS+0x1d77,bytes([int(mask is not None)]))
        if mask is not None:
            c.mem_write(0x60006+5760+camera//8,mask)

    def pose(self, action):
        o = self.actor
        o.cpu.reg_write(UC_X86_REG_SP,0xf000)
        o.cpu.mem_write(0x3f004,pack('<H',action*4+self.face))
        o.run(0xd80a,0xd928)

    def draw(self):
        o = self.actor
        c = o.cpu
        base = 0x50006+self.left
        c.mem_write(base,bytes([self.empty])*(320*144))
        c.mem_write(o.DS+0x2e92,b'\x01')
        c.mem_write(o.DS+0x7713,b'\x01')
        c.reg_write(UC_X86_REG_BX,1)
        c.reg_write(UC_X86_REG_SP,0xf000)
        c.reg_write(UC_X86_REG_SS,o.DS>>4)
        o.run(0xb8d1,0xb96f,limit=3000000)
        c.reg_write(UC_X86_REG_SS,0x3000)
        return bytes(c.mem_read(base,320*144))


@lru_cache(None)
def cut(room,obj):
    data = list(children(SeleccionDOS(room).room,6))
    def block(type_,id_=None):
        return next(body for _,tag,body in data if tag==type_ and
                    (id_ is None or unpack_from('<H',body,6)[0]==id_))
    width,height = unpack_from('<HH',block(b'HD'),6)
    bg = unpack_pixels(block(b'BM')[6:],width,height)
    oc = block(b'OC',obj)
    x,y,w,h = oc[9]*8,oc[10]*8,oc[11]*8,oc[17]&248
    tile = unpack_pixels(block(b'OI',obj)[8:],w,h)
    rect = bytes(bg[(y+i//w)*width+x+i%w] for i in range(w*h))
    palette = block(b'PA')[8:]
    return (x,y,w,h),rect,tile,tuple(palette[i:i+3] for i in range(0,len(palette),3))


def timings():
    disk = index_disks(root/'MONKEY')
    s = Scheduler()
    # Las órdenes gráficas y de sonido se registran en su punto de despacho.
    crash = disk[53,'LS_0203'][2][7:]
    require(crash[0x3e:0x45]==bytes.fromhex('05e403ff00ff00') and
            crash[0x52:0x54]==bytes.fromhex('1c22') and
            crash[0x66:0x6d]==bytes.fromhex('057503ff00ff00'), 'LS 203')
    require(s.run(crash,0x3e,0x66,{0x3e:0x45,0x52:0x54})==31,'885')
    require((0x52,13,78) in s.events,'sonido 34')
    dress = disk[45,'LS_0200'][2][7:]
    skip = {0x6e8:0x6eb,0x6fa:0x6fd,0x71b:0x71e,0x726:0x72d,0x72d:0x730}
    require(dress[0x726:0x72d]==bytes.fromhex('05c703ff00ff00'),'967')
    require(s.run(dress,0x6e8,0x734,skip)==78,'texto')
    poses = {tick:dress[pc+2] for pc,tick,_ in s.events if pc in skip and dress[pc:pc+2]==b'\x11\x02'}
    require(poses=={0:6,22:7,59:8,67:9} and (0x726,67,402) in s.events,poses)
    return poses


def composite(room,obj,camera,tile_visible,sprites=()):
    (x,y,w,h),background,tile,colors = cut(room,obj)
    pixels = bytearray(tile if tile_visible else background)
    for sprite,frame in sprites:
        for i in range(w*h):
            color = frame[(y+i//w)*320+x+i%w-camera]
            if color!=sprite.empty:
                pixels[i] = color
    return b''.join(colors[p] for p in pixels)


def crops(exe):
    outputs = {}
    for line in subprocess.check_output([exe,'--rgb'],text=True).splitlines():
        room,obj,step,camera,pixels = line.split()
        key = int(room),int(obj),int(step)
        require(key not in outputs,key)
        outputs[key] = int(camera),bytes.fromhex(pixels)
    return outputs


def difference(a,b):
    require(len(a)==len(b),(len(a),len(b)))
    return sum(a[i:i+3]!=b[i:i+3] for i in range(0,len(a),3))


def bar():
    from planos_dos import decode, ROOM
    from marcha import order
    vm = SeleccionDOS(28)
    ro = list(children(vm.room,6))
    pos = next(p for p,t,_ in ro if t==b'BM')
    pal = next(b[8:] for p,t,b in ro if t==b'PA')
    bx = next(b[6:] for p,t,b in ro if t==b'BX')
    bits, = decode(vm,ROOM+pos+6,640,144,1)
    right = b''.join(bits[i+40:i+80] for i in range(0,len(bits),80))
    for guest,suit,x,y in [(3,24,440,132),(6,37,428,125)]:
        for feet in (110,y,140):
            # Las dos igualdades fuerzan Y a una altura no transitable.
            # Se conserva el plano de la proyección de esa posición.
            actor = prepare(x,110,2,28,7)
            zone = order(actor,x,feet)[-1][3] if feet!=110 else 7
            plane = bx[17+20*zone]
            hero = Sprite(28,1,x,feet,2,camera=320,mask=right if plane else None)
            other = Sprite(28,suit,x,y,2,camera=320)
            if guest==6:other.pose(7)
            actor.cpu.mem_write(actor.DS+0x5be8,bytes(28 if i in (1,guest) else 0 for i in range(1,13)))
            actor.cpu.mem_write(actor.DS+0x3d90,pack('<12H',*(feet if i==1 else y for i in range(1,13))))
            actor.cpu.reg_write(UC_X86_REG_SP,0xf000)
            actor.run(0xb83e,0xb8b4,limit=10000)
            ids = unpack_from('<2H',actor.cpu.mem_read(actor.DS+0x5018,4))
            pixels = bytearray(320*144*3)
            for aid in ids:
                sprite = hero if aid==1 else other
                for i,color in enumerate(sprite.draw()):
                    if color!=sprite.empty:pixels[i*3:i*3+3] = pal[color*3:color*3+3]
            yield (28,guest,feet),bytes(pixels)


def office():
    from despacho_dos import fixture,ls
    # Cámara 128, primera tirada desde los registros fijados al iniciar
    # la prueba de LS 219. Se inyecta el instante justo antes de LS 203.
    s = fixture((0xa943de35,0x37a9ed27))
    s.run(ls(219),0x4c,0x94,{0x77:0x8a,0x8d:0x90})
    hide = next(t for pc,t,_ in s.events if pc==0x8d)
    actors = [Sprite(53,num,280,116,2,camera=128) for num in (122,121)]
    for a in actors:a.pose(6)
    burst = Sprite(53,89,(s.local(1)+288)%65536,201-s.local(2),2,camera=128)
    burst.pose(8)
    for t in range(31):
        frames = [(a,a.draw()) for a in actors]
        if t<hide:frames.append((burst,burst.draw()))
        yield (53,996,t*3),composite(53,996,128,True,frames)
    hero = Sprite(53,1,318,135,2,camera=128)
    yield (53,885,93),composite(53,885,128,True,[(hero,hero.draw())])


def altar(poses):
    actors = [Sprite(45,num,x,y,d) for num,x,y,d in ((11,140,105,2),(1,110,132,1),(32,178,132,1))]
    for t in range(79):
        if t in poses:actors[0].pose(poses[t])
        frames = [(s,s.draw()) for s in actors]
        crop = composite(45,967,0,t>=67,frames)
        yield (45,967,t*3),crop
        if t in (66,77):yield (45,967,t*3+2),crop
    # Tras Esc Guybrush se sitúa delante del novio. El vestido permanece.
    actors = [Sprite(45,1,136,132,1),Sprite(45,32,178,132,0)]
    yield (45,967,264),composite(45,967,0,True,[(a,a.draw()) for a in actors])


def chase(exe):
    from marcha import order
    from marcha_pueblo import machine
    path = {}
    for line in subprocess.check_output([exe,'--chase'],text=True).splitlines():
        t,stage,x,y,face,xx,yy,facing = map(int,line.split())
        path[t] = stage,(x,y,face),(xx,yy,facing)
    s = Scheduler()
    script = index_disks(root/'MONKEY')[45,'LS_0200'][2][7:]
    require(s.run(script,0x7a5,0x7a9)==s.run(script,0x7d8,0x7dc)==11,'pausas')
    require(script[0x7b9:0x7c3]==bytes.fromhex('1302060a080a040c04ff'), 'ritmo')
    samples = 0
    for start,column,x,y,face,tx,ty,speed,length in [
            (33,1,110,132,1,100,105,(8,2),14),
            (75,2,140,105,2,340,105,(12,4),17),
            (160,1,100,105,1,136,132,(8,2),14),
            (203,2,220,124,1,340,105,(8,2),20)]:
        vm,_=machine(45,x,y,1,face)
        for offset,n in zip((0x4fc2,0x4ffe),speed):
            vm.cpu.mem_write(vm.DS+offset,pack('<H',n))
        expected=order(vm,tx,ty)
        require(len(expected)==length,(start,length))
        for i,frame in enumerate(expected,1):
            t=start+3*i
            actual=path[t][column]
            # Tras el último paso del jugador LS 200 lo vuelve a orientar.
            wanted=frame[:3] if column==2 or i<length else (*frame[:2],1)
            require(actual==wanted,(t,actual,wanted))
            samples+=1
    print(f'Sala 45. {samples} ciclos de marcha y giro en cuatro recorridos hasta salir del altar.')


def verify(exe):
    outputs = crops(exe)
    for group in (bar(),office(),altar(timings()),(((41,n,t),composite(41,n,0,t)) for n in (331,333,378) for t in (0,1))):
        count=total=0
        for key,expected in group:
            camera,pixels=outputs.pop(key)
            diff=difference(pixels,expected)
            require(not diff,(key,camera,diff))
            count+=1
            total+=len(pixels)//3
        print(f'Sala {key[0]}. {count} recortes y {total} píxeles RGB idénticos.')
    require(not outputs,list(outputs))
    chase(exe)


if __name__=='__main__':
    verify(sys.argv[1])
