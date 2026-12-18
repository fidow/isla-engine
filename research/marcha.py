"""Compara la orden de marcha y cada ciclo del muelle con MONKEY.EXE."""
from pasos import Original,ROOT,require
from struct import pack
from unicorn.x86_const import UC_X86_REG_SP,UC_X86_REG_SI,UC_X86_REG_DI
import subprocess,sys

def walk(x,tx,face,y=121,ty=121,direct=False,setup=None,*,room=83,zone=None,arrival=255):
    o=prepare(x,y,face,room,zone,direct)
    paint=setup(o) if setup else None
    return order(o,tx,ty,paint,arrival)

def prepare(x,y,face,room,zone,direct=False):
    o=Original()
    c=o.cpu
    def w(addr,v):c.mem_write(o.DS+addr,pack('<H',v&65535))
    def byte(addr,v):c.mem_write(o.DS+addr,bytes([v]))
    def read(addr):return c.mem_read(o.DS+addr,1)[0]
    bx=next((ROOT/'src/salas').glob(f'*/LE/LF_{room:04}/RO/BX')).read_bytes()
    c.mem_write(0x42000,bx[6:])
    w(0x2fce,0x5100)
    w(0x5100,0)
    w(0x5102,0x4200)
    w(0x4f78,room)
    w(0x5be8,room)
    w(0x3d1c,x)
    w(0x3d90,y)
    if direct:
        # Reproducir las dos altas de clase de Stan en el actor de la sonda.
        script=(ROOT/'src/salas/DISK_0002/LE/LF_0083/RO/LS_0200.sc').read_text('latin1')
        require('009F: setClass(3,[150,148]);' in script,'clases de Stan')
        for action in (150,148):
            c.reg_write(UC_X86_REG_SI,1)
            c.reg_write(UC_X86_REG_DI,action)
            o.run(0x9a58,0x9aa9)
        require(read(0x228f)==0x28,'clases activas')
    w(0x38c4,255)
    byte(0x4e25,face)
    for i,base in enumerate((0x1d86,0x6158,0x7250,0x44d6,0x728e),1):byte(base+1,i)
    if zone is None:
        require(room==83,room)
        zone=1 if x<100 else 0 if x>200 else 2
    byte(0x4f55,zone)
    byte(0x3109,zone)
    c.reg_write(UC_X86_REG_SP,0xf000)
    return o

def begin_order(o,tx,ty,arrival=255):
    # Reutilizar la posición y la zona que dejó la última orden.
    c=o.cpu
    c.mem_write(o.DS+0x2e92,bytes([1]))
    c.mem_write(o.DS+0x2283,bytes([arrival]))
    c.mem_write(o.DS+0x563c,pack('<h',tx))
    c.mem_write(o.DS+0x59e4,pack('<h',ty))
    c.reg_write(UC_X86_REG_SP,0xf000)
    # BE3E vuelve directamente cuando la orden solo requiere girar.
    c.mem_write(0x3f000,pack('<HH',0x7000,0))
    o.run(0xbd0c,0x7000,limit=50000)

def order(o,tx,ty,paint=None,arrival=255):
    begin_order(o,tx,ty,arrival)
    return advance(o,paint)

def advance(o,paint=None):
    c=o.cpu
    def read(addr):return c.mem_read(o.DS+addr,1)[0]
    out=[]
    for i in range(512):
        c.reg_write(UC_X86_REG_SP,0xf000)
        o.run(0xb81c,0xb83d,limit=50000)
        out.append((o.read(0x3d1a),o.read(0x3d8e),read(0x4e25),read(0x4f55),read(0x4dcf)))
        if paint:out[-1]+=(paint(),)
        if not read(0x4dcf):break
    require(out[-1][4]==0,'marcha sin terminar')
    return out

def cases():
    for x,tx,y,direct in [(0,143,121,0),(168,158,121,1),(158,80,121,1),
                          (80,120,121,1),(120,128,121,1),(128,-25,121,1),
                          (345,168,121,0),(-25,118,120,0),(-25,93,121,0),
                          (80,120,121,0),(158,80,121,0),(0,345,121,0),
                          (345,-25,121,0)]:
        for facing in range(4):yield x,y,tx,121,facing,direct

def compare(exe):
    rows=list(cases())
    data=''.join(' '.join(map(str,row))+'\n' for row in rows)
    result=subprocess.run([exe,'--muelle'],input=data,text=True,capture_output=True,check=True)
    total=0
    for row,line in zip(rows,result.stdout.splitlines(),strict=True):
        x,y,tx,ty,face,direct=row
        frames=walk(x,tx,face,y,ty,direct)
        if direct:require(all(f[3]==255 for f in frames),'zona libre')
        if x==80 and tx==120:
            require([f[0] for f in frames]==([87,95,103,111,119,120] if direct else [87,95,107,115,120]),'cruce en X 100')
        values=list(map(int,line.split()))
        expected=[r[:3] for r in frames]
        actual=[tuple(values[i:i+3]) for i in range(0,len(values),3)]
        require(actual==expected,(row,actual,expected))
        total+=len(frames)
    print(len(rows),'marchas y',total,'ciclos de posición y orientación idénticos')

if __name__=='__main__':compare(sys.argv[1])
