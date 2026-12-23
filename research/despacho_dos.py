"""Relojes, sorteos, cámara y órdenes de los robos en el vestíbulo."""
from struct import pack
import subprocess
import sys
from unicorn.x86_const import UC_X86_REG_SP
from bloques import index_disks, require, root
from pasos import Original
from ritmo_melee import Scheduler


def camera(initial,target):
    # La orden 12 recibe el centro. El dibujante expone el borde izquierdo.
    vm = Original()
    cpu = vm.cpu
    def word(address,value):
        cpu.mem_write(vm.DS+address,pack('<H',value))
    def read(address):
        return int.from_bytes(cpu.mem_read(vm.DS+address,2),'little')
    def run(start,stop):
        cpu.reg_write(UC_X86_REG_SP,0xf000)
        vm.run(start,stop,limit=5000)
    run(0x981,0x98d)
    for k,v in ((0x7752,160),(0x7764,0),(0x7766,0),(0x4f74,80),(0x7754,480),
                (0x4f78,53),(0x5be8,53),(0x394a,initial//8),(0x21dc,160+initial),
                (0x3950,160+initial),(0x729b,0x12),(0x6f5a,0),(0x6f5c,0x4000)):
        word(k,v)
    cpu.mem_write(0x40000,pack('<H',target))
    run(0x85f8,0x860d)
    frames = []
    for _ in range(50):
        run(0x1570,0x16fe)
        x = read(0x394a)*8
        if frames and frames[-1]==x:
            return frames
        frames.append(x)
    raise AssertionError((initial,target,frames))


def fixture(seed):
    s = Scheduler()
    for address,value in zip((0x544c,0x5564),seed):
        s.cpu.mem_write(s.vm.DS+address,pack('<I',value))
    return s


def ls(n):
    return records[53,f'LS_{n:04}'][2][7:]


records = index_disks(root/'MONKEY')


def references():
    # Aislar el reloj de las llamadas al controlador de audio. Para LS 208
    # presentar los efectos no repetitivos como finalizados en la primera consulta.
    vm = Scheduler()
    modes = set()
    for i in range(96):
        seeds = ((0xa943de35+i*0x3c6ef35f)&0xffffffff,(0x37a9ed27+i*0x1b5b13af)&0xffffffff)
        for script,arg in [(207,128),(208,0),(218,2),(218,3),(219,128)]:
            for address,value in zip((0x544c,0x5564),seeds):
                vm.cpu.mem_write(vm.vm.DS+address,pack('<I',value))
            vm.word(0x7734,arg+160)
            if script==207:
                end = vm.run(ls(207),0x37,0xa4,{0x88:0x9b,0x9e:0xa1})
                hide = next(t for pc,t,_ in vm.events if pc==0x9e)
                values = [vm.local(2),vm.local(0),201-vm.local(1),3*hide,3*(end-hide)]
            elif script==219:
                end = vm.run(ls(219),0x4c,0x94,{0x77:0x8a,0x8d:0x90})
                hide = next(t for pc,t,_ in vm.events if pc==0x8d)
                values = [8,vm.local(1),201-vm.local(2),3*hide,3*(end-hide)]
            elif script==218:
                end = vm.run(ls(218),0xb,0x63,{0x2a:0x2d,0x47:0x4a,0x5a:0x5f},
                             {0:8,1:892,2:131 if arg==3 else 0,3:930 if arg==3 else 0})
                values = [3*t for pc,t,_ in vm.events if pc in (0x2a,0x47,0x5a,0x63)]
                require(len(values)==arg+1,(arg,values))
            else:
                end = vm.run(ls(208),0,0xd0,{0x65:0x67,0x9e:0xa1,0xb8:0xbb,0xbf:0xc9})
                choice = vm.local(0)
                modes.add(choice)
                values = [0,11] if choice==6 else []
                sound = next(t for pc,t,_ in vm.events if pc==0x9e)
                last = next(t for pc,t,_ in vm.events if pc==0xc9)
                values.extend((3*sound,vm.local(2),3*last,0,3*(end-last)))
            yield (script,*seeds,arg),[*values,vm.number(0x544c,4),vm.number(0x5564,4)]
    require(modes==set(range(9)),modes)
    pause = vm.run(ls(220),0,4)
    require(pause==vm.run(ls(220),0xc,0x10)==vm.run(ls(220),0x13,0x17)==11,'LS 220')
    for initial,target in ((8,240),(80,290),(144,360),(200,440),(280,480),
                           (144,320),(160,370),(208,420),(256,480)):
        pans = camera(initial,target)
        yield (220,initial,0,pans[-1]),[*pans,3*(3*pause+len(pans)),initial,0]


def actor_paths(exe):
    from marcha import prepare,order
    from marcha_pueblo import machine
    actual = {}
    milestones = {}
    for line in subprocess.check_output([exe,'--robberies'],text=True).splitlines():
        if line.startswith('path '):
            cue,x,y,d = map(int,line.split()[1:])
            actual.setdefault(cue,[]).append((x,y,d))
        if line.startswith('room 0 '):
            cue,t,camera,noisy = map(int,line.split()[2:6])
            milestones[cue]=t,camera,noisy
    total=0
    for cue,x,y,zone,face,tx,ty,aim in (
            (0,170,97,-1,1,211,94,255),
            (2,25,131,-1,2,96,128,255),
            (6,96,128,1,2,170,94,1),
            (8,169,98,-1,1,211,94,255),
            (12,211,94,-1,1,170,94,255),
            (13,170,97,1,0,206,104,255),
            (16,205,104,2,3,170,94,255),
            (17,169,98,-1,0,211,94,255),
            (40,318,135,3,2,413,102,3),
            (43,414,103,14,3,318,135,255)):
        if zone<0:
            vm=prepare(x,y,face,53,0,True)
        else:
            vm,_=machine(53,x,y,zone,face)
            if cue>=40:vm.cpu.mem_write(0x42000+1+20*15+17,bytes([128]))
        points=order(vm,tx,ty,arrival=aim)
        for i,(wanted,current) in enumerate(zip(points,actual[cue]),1):
            # Al terminar el tramo, la siguiente orden coloca al actor en
            # el suelo o le hace girar antes de la presentación de pantalla.
            if i==len(points) and cue in (12,13):continue
            require(wanted[:3]==current,(cue,i,wanted[:3],current))
            total+=1
        require(len(points)==len(actual[cue]),(cue,len(points),len(actual[cue])))
    require(milestones[10]==(327,8,1) and milestones[11]==(453,8,1),'ruidos')
    print(total,'posiciones con orientación en diez marchas del vestíbulo.')


def check(exe):
    actor_paths(exe)
    rows = list(references())
    lines = subprocess.run([exe,'--dispatch'],input=''.join(' '.join(map(str,row))+'\n' for row,_ in rows),
                           capture_output=True,text=True,check=True).stdout.splitlines()
    for (row,expected),line in zip(rows,lines,strict=True):
        actual = list(map(int,line.split()))
        require(expected==actual,(row,expected,actual))
    print(len(rows),'ejecuciones de LS 207, 208, 218, 219 y 220. Nueve ruidos, dos clases de orden y nueve barridos.')
    vm = Scheduler()
    require(vm.run(ls(215),0x3b,0x60,{0x41:0x44,0x57:0x5a})==35,'ventana')
    require([t for pc,t,_ in vm.events if pc in (0x41,0x57)]==[6,29],'poses de ventana')
    require(vm.run(ls(213),0x81,0x8e)==13,'regreso a la oficina')
    require(vm.run(ls(210),0xf1,0xf5)==4,'temblor del botón')
    for n,start,end,cycles in [(210,0x31,0x35,31),(210,0x77,0x7b,21),(210,0x1dd,0x1e1,21),
                               (210,0x1f7,0x1fb,4),(211,0x5a,0x5e,6),(211,0x123,0x127,11),
                               (211,0x187,0x18b,21),(214,0xd,0xf,2),(214,0x21,0x23,2)]:
        require(vm.run(ls(n),start,end)==cycles,(n,start,cycles))
    print('LS 210–215. La marca dura 6 ciclos, el salto cambia de pose en 29 y termina en 35.')


if __name__=='__main__':
    check(sys.argv[1])
