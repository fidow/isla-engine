"""Coteja marcha, desplazamiento de cámara y píxeles VGA del actor en un mismo ciclo."""
from functools import lru_cache
import re
from struct import pack, unpack_from
import subprocess
import sys
from unicorn.x86_const import UC_X86_REG_BX, UC_X86_REG_SP, UC_X86_REG_SS
from bloques import children, read_block, require, root
from camara_actor import measure
from capas_marcha import atlas
from marcha import begin_order
from marcha_pueblo import floor, machine
from salida_agua import local_room
from mascaras import planes
from seleccion_dos import SeleccionDOS


@lru_cache(None)
def resources(room):
    blocks={tag:data for _,tag,data in children(SeleccionDOS(room).room,6)}
    width,height=unpack_from('<HH',blocks[b'HD'],6)
    require(height==144,room)
    zones=next((root/'src/salas').glob(f'*/LE/LF_{room:04}/RO/BX'))
    require(blocks[b'BX']==zones.read_bytes(),('malla',room))
    scales=b''.join(pack('<4H',*row) for row in floor(room)[0]['scaling'])
    require(blocks[b'SA'][6:]==scales,('escala',room))
    return width,blocks[b'BX'][6:],next(planes(blocks[b'BM'][6:],width,height))


def pulley():
    width,_,_=resources(48)
    require(width==320,width)
    total=0
    for (_,_,_,x),(left,_) in measure(False,wide_room=(48,width)):
        require(left==0,('polea',x,left))
        total+=1
    require(total==640,total)
    print('Sala 48. Cámara fija en las',total,'consultas de 1570')


def trips():
    for room,a,b in (
            (33,(9,76,0),(990,113,12)),
            (33,(9,76,0),(346,133,8)),
            (33,(346,133,8),(715,132,9)),
            (34,(413,110,5),(767,130,9)),
            (34,(463,79,6),(671,120,11)),
            (34,(83,47,0),(229,98,4)),
            (35,(133,82,12),(437,108,20)),
            (35,(48,130,4),(467,130,5)),
            (35,(160,88,0),(388,107,19))):
        yield room,*a,1,*b[:2]
        yield room,*b,0,*a[:2]


def reference(room,x,y,zone,face,tx,ty):
    width,bx,mask=resources(room)
    vm,dispatch=machine(room,x,y,zone,face)
    c,ds=vm.cpu,vm.DS
    c.mem_map(0x50000,0x20000)
    def w(off,value):
        c.mem_write(ds+off,pack('<H',value))
    def byte(off):
        return c.mem_read(ds+off,1)[0]
    def call(pc,end,limit=50000):
        c.reg_write(UC_X86_REG_SP,0xf000)
        vm.run(pc,end,limit=limit)

    c.mem_write(ds+0x1d77,bx[17+zone*20:18+zone*20])
    c.mem_write(0xe4c6,b'\xcb')  # Omitir el registro de rectángulos pendientes.
    w(0x3b9c,144)
    w(0x6f70,0x5000)
    w(0x6f90,0x6000)
    w(0x6f2a,5760)
    w(0x7742,11)
    c.mem_write(ds+0x557a,bytes([255])*16)
    blank=bytes([254])*(320*144)
    # Seguimiento libre después de las entradas. No se cruza el arco de la 34.
    low=368 if room==34 and x>=320 else 0
    high=0 if room==34 and x<320 else width-320
    left=min(high,max(low,x//8*8-160))
    call(0x981,0x98d)
    for off,value in ((0x4f74,width//8),(0x7752,low+160),(0x7754,high+160),
                      (0x7764,0),(0x7766,0),(0x394a,left//8),
                      (0x21dc,left+160),(0x3950,left+160)):
        w(off,value)
    c.mem_write(0x3f004,pack('<H',1))
    call(0x865e,0x86ea)
    require(byte(0x4e5f)==2 and byte(0x4ecf)==1,'seguimiento')
    begin_order(vm,tx,ty)
    idle=0
    for _ in range(512):
        if room==33:dispatch()
        call(0xb81c,0xb83d)
        w(0x30d2,vm.read(0x21da))
        call(0x1570,0x16fe)
        left=vm.read(0x3948)*8
        c.mem_write(0x50006+left,blank)
        c.mem_write(0x60006+5760+left//8,mask.crop((left,0,left+320,144)).tobytes())
        w(0x2e92,1)
        # Se limpia cada fotograma. DAB3 consulta la marca de redibujo del actor 1.
        c.mem_write(ds+0x7713,b'\x01')
        c.reg_write(UC_X86_REG_BX,1)
        c.reg_write(UC_X86_REG_SS,ds>>4)
        call(0xb8d1,0xb96f,3000000)
        c.reg_write(UC_X86_REG_SS,0x3000)
        frame=bytes(c.mem_read(0x50006+left,len(blank)))
        pixels={m.start():frame[m.start()] for m in re.finditer(rb'[^\xfe]',frame)}
        moving=int(bool(byte(0x4dcf)))
        yield (vm.read(0x3d1a),vm.read(0x3d8e),byte(0x4e25),byte(0x4f55),
               moving,left,vm.read(0x2282),byte(0x7708)),pixels
        if not moving:
            idle+=1
            if idle==17:return
    raise AssertionError((room,x,y,tx,ty))


def compare(exe):
    directory,=[b for _,k,b in children((root/'MONKEY/000.LFL').read_bytes(),0) if k==b'0C']
    room,offset=unpack_from('<BI',directory,8+5)
    require(room==38 and read_block(local_room(1,room),offset)==(b'CO',atlas(1)[0]),'CO 1')
    require(254 not in atlas(1)[0][8:24],'índice de fondo')
    pulley()
    results={}
    for trip in trips():
        rows=subprocess.check_output([exe],input=' '.join(map(str,trip))+'\n',text=True)
        counts=results.setdefault(trip[0],[0,0,0,0])
        counts[0]+=1
        previous=None
        for cycle,(sample,line) in enumerate(zip(reference(*trip),rows.splitlines(),strict=True),1):
            values=iter(map(int,line.split()))
            actual=tuple(next(values) for _ in range(8))
            pixels=dict(zip(values,values,strict=True))
            expected,visible=sample
            require(actual==expected,(trip,cycle,expected,actual))
            if pixels!=visible:
                delta=sorted(pixels.items()^visible.items())
                raise AssertionError((trip,cycle,expected,len(visible),len(pixels),delta[:6]))
            counts[1]+=1
            counts[2]+=previous is not None and previous!=actual[5]
            counts[3]+=len(pixels)
            previous=actual[5]
    print('Sala y [rutas, ciclos, cambios de franja, píxeles]',results)


if __name__=='__main__':
    compare(sys.argv[1])
