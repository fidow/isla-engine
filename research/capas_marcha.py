"""Compara los índices y capas de los cinco trajes en las marchas de la sala 83."""
from functools import lru_cache
from struct import pack,unpack_from
import subprocess,sys
from unicorn.x86_const import UC_X86_REG_SP
from marcha import ROOT,cases,require,walk
from vestuario import extract
from unicorn import UC_HOOK_CODE
@lru_cache(None)
def atlas(number):
    p=next((ROOT/'src/salas').rglob(f'CO_{number:04}'))
    _,cells,_,_=extract(p)
    return p.read_bytes(),cells

def prepare_costume(o,number,face):
    c=o.cpu
    raw,cells=atlas(number)
    c.mem_write(0x46000,raw)
    # La entrada 30 de una tabla en 5200 cae sobre el propio puntero 5278.
    table=0xe000 if number==30 else 0x5200
    c.mem_write(o.DS+0x5278,pack('<H',table))
    c.mem_write(o.DS+table+number*4,pack('<HH',0,0x4600))
    c.mem_write(o.DS+0x3d35,bytes([number]))
    c.mem_write(o.DS+0x6910,bytes([255])*128)
    for action in (1,3):
        c.reg_write(UC_X86_REG_SP,0xf000)
        c.mem_write(0x3f004,pack('<H',action*4+face))
        o.run(0xd80a,0xd928)
    return cells

def costume(o,number,face):
    cells=prepare_costume(o,number,face)
    c=o.cpu
    frames=[]
    def draw(cpu,addr,size,user):
        offset=unpack_from('<H',cpu.mem_read(o.DS+0x555c,2))[0]
        frames.append((cpu.mem_read(o.DS+0x3247,1)[0],cells[offset][0]))
    c.hook_add(UC_HOOK_CODE,draw,begin=0xde47,end=0xde47)
    # Regresar tras elegir cada celda, antes de escribir en vídeo.
    c.mem_write(0xde47,bytes.fromhex('31c089ec5dcb'))
    def paint():
        frames.clear()
        c.reg_write(UC_X86_REG_SP,0xf000)
        c.mem_write(o.DS+0x2e92,b'\x01')
        o.run(0xdaa6,0xdaef)
        return c.mem_read(o.DS+0x7673,1)[0],tuple(frames)
    return paint

def reference(row):
    x,y,tx,ty,face,direct,number=row
    frames=walk(x,tx,face,y,ty,direct,lambda o:costume(o,number,face))
    result=[]
    for i,frame in enumerate(frames):
        action,cells=frame[5]
        require(action==(3 if i==len(frames)-1 else 2),(row,i,action))
        require(cells,(row,i,'sin celdas'))
        result.append((frame[:3],cells))
    return result

def samples():
    for row in cases():
        x,y,tx,ty,face,direct=row
        number=21 if direct else 13 if x==345 else 25 if y==120 else 2 if x==-25 else 1
        yield (*row,number)

def compare(exe,option='--capas-muelle',cases_fn=samples,expected_fn=reference):
    rows=list(cases_fn())
    data=''.join(' '.join(map(str,row))+'\n' for row in rows)
    result=subprocess.run([exe,option],input=data,text=True,capture_output=True,check=True)
    total=count=0
    for row,line in zip(rows,result.stdout.splitlines(),strict=True):
        expected=expected_fn(row)
        values=iter(map(int,line.split()))
        for i,(position,cells) in enumerate(expected):
            at=next(values),next(values),next(values)
            drawn=[]
            for layer in values:
                if layer==-1:break
                drawn.append((layer,next(values)))
            else:raise AssertionError((row,i,'fin de ciclo'))
            require((at,tuple(drawn))==(position,cells),(row,i,at,position,drawn,cells))
            total+=1
            count+=len(drawn)
        require(next(values,None) is None,(row,'ciclos adicionales'))
    print(len(rows),'marchas,',total,'ciclos y',count,'celdas idénticas a DOS')

if __name__=='__main__':compare(sys.argv[1])
