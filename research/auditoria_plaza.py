"""Nariz del santuario. Compara los guiones, dos actores y los trajes 1 y 74."""
import sys
import subprocess
from marcha import begin_order
from auditoria_escena_isla import Scene,load_objects
from marcha_pueblo import disks
from capas_marcha import atlas
from struct import pack
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_IP
from bloques import require

def copy(ape,face,goal,wait):
    scripts={n:disks()[12,f'LS_{n:04}'][2][7:] for n in (205,202,203,204)}
    scripts[43]=disks()[21,'SC_0043'][2][6:]
    s=Scene(12,scripts,range(9,13))
    load_objects(s,12)
    s.actor(1,(677,109),2,(8,2),24)
    s.actor(2,ape,face,(8,2),24)
    s.word(0x7734,624)
    s.word(0x7730+2*144,5)
    s.cpu.mem_map(0x50000,0x20000)
    s.word(0x5278,0x5200)
    s.cpu.mem_write(s.ds+0x6910,bytes([255])*128)
    for num,seg in [(6,0x5000),(74,0x5400),(1,0x5600)]:
        raw,_=atlas(num)
        s.cpu.mem_write(seg*16,raw)
        s.cpu.mem_write(s.ds+0x5200+num*4,pack('<HH',0,seg))
    cells=[]
    def record(c,*_):
        num=s.read(0x3d34+s.read(0x2e92,1),1)
        offset=s.read(0x555c)
        cells.append((s.read(0x3247,1),atlas(num)[1][offset][0]))
    s.cpu.hook_add(UC_HOOK_CODE,record,begin=0xde47,end=0xde47)
    # Tras elegir la celda se omite su escritura en vídeo.
    s.cpu.mem_write(0xde47,bytes.fromhex('31c089ec5dcb'))
    s.byte(0x3d35,1)
    s.byte(0x3d36,6)
    pose=tiles=0
    nose=149
    done=False
    def dispatch(cpu,*_):
        nonlocal pose,tiles,nose,done
        i=s.read(0x6000,1)
        n=s.read(0x60ca+2*i)
        pc=s.read(0x6f5a)-1

        # Cámara ya centrada. Omitir reajustes de cámara, cancelación de
        # la frase de entrada y operaciones gráficas de los objetos.
        end={(205,0x45):0x4c,(202,0x1c):0x23,
             (202,0x55):0x58,
             (204,0x18):0x1f,(204,0x43):0x4a,
             (203,5):7,(203,0x38):0x3f,(203,0x40):0x47,(203,0x48):0x50,(203,0x5c):0x5f}.get((n,pc))
        if n==205:
            if pc in (0x35,0x3e,0x55):pose=scripts[n][pc+2]
            if pc==0x45:nose=148
        elif n==202:
            if pc==0x1c:tiles=s.read(0x6240+34*i)
            if pc==0x49:done=pose==9
        elif n==204:
            if pc==0x18:nose=148
            if pc==0x43:nose=149
        elif n==203:
            if pc==0x38:tiles=146
            if pc==0x40:tiles=145
            if pc==0x48:tiles=0
        if end:
            s.word(0x6f5a,end)
            cpu.reg_write(UC_X86_REG_IP,0x652a)
    s.cpu.hook_add(UC_HOOK_CODE,dispatch,begin=0x6526,end=0x6526)
    s.slot(1,43)
    s.slot(2,204)
    after=0
    for i in range(200):
        # El ciclo que devuelve el control tras el cierre de LS 203
        # consume 7 u 8 unidades en las partidas completas de LF 12.
        s.word(0x2ed0,28 if i==wait+6 else 24)
        s.run(0x3e8,0x423)
        s.run(0x649c,0x64d7)

        # Estado de los guiones en la frontera entre dos ciclos, antes
        # de que B81C dé el primer paso del siguiente tramo.
        state=s.pose(1)[:3]+s.pose(2)[:3]+(pose,tiles,nose,int(done))
        # En la partida, el clic llega tras la consulta de LS 202 y
        # antes del primer paso de B81C. Ver auditoria_explanada.py.
        if i==wait:
            begin_order(s.vm,*goal)
        s.run(0xb81c,0xb83d)
        cell=-1
        if i<wait or pose:
            n=1 if i<wait else 2
            s.byte(0x2e92,n)
            # La escena real conserva la pose cuando el sprite permanece
            # quieto. Pedir la misma celda cada ciclo para cotejarla.
            s.byte(0x7712+n,1)
            cells.clear()
            s.run(0xdaa6,0xdaef)
            require(len(cells)==1 and cells[0][0]==0,('capas',i,cells))
            cell=cells[0][1]
        yield state+(cell,)
        if done:
            after+=1
            if after==15:return
    raise AssertionError('No termina LS 202')

def compare(exe,cases):
    raw=''.join(' '.join(map(str,case))+'\n' for case in cases)
    rows=subprocess.check_output([exe],text=True,input=raw).splitlines()
    good=samples=images=0
    controls=[]
    for case,row in zip(cases,rows,strict=True):
        x,y,a,tx,ty,w=case
        exp=list(copy((x,y),a,(tx,ty),w))
        vals=iter(map(int,row.split()))
        got=list(zip(*[vals]*11,strict=True))
        for i,(before,after) in enumerate(zip(exp,got,strict=True)):
            require(before==after,('nariz',case,i,before,after))
        good+=1
        samples+=len(exp)
        controls.append(len(exp)-15-w)
        images+=sum(v[-1]>=0 for v in exp)
    print(f'Explanada. {good} salidas, {samples} ciclos, {images} celdas, '
          f'control tras {min(controls)} a {max(controls)} ciclos.')


if __name__=="__main__":
    starts=[(610,132),(540,132),(665,123),(675,112),(701,126),(714,134),(673,108),(167,126)]
    exits=[(735,132,8),(630,134,5),(702,115,13),(520,118,12)]
    cases=[(x,y,a,tx,ty,w) for x,y in starts for a in range(4) for tx,ty,w in exits]
    compare(sys.argv[1],cases)
