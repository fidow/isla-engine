"""Pruebas diferenciales en calles y muelle con los bloques españoles de la copia local."""
from struct import pack, unpack_from
import subprocess
import sys
from unicorn.x86_const import UC_X86_REG_AX, UC_X86_REG_SP, UC_X86_REG_BP, UC_X86_REG_DI
from bloques import root, children, parse_header
from marcha_pueblo import disks, floor, frames, machine
from pasos import Original, require


class Script:
    """Despachador del juego con una sola ranura y ciclos de seis unidades."""
    def __init__(self,x=160,y=88,area=0):
        self.vm,self.dispatch=machine(35,x,y,area,2)
        self.cpu=self.vm.cpu
        self.w(0x7740,13)
        self.vm.run(0x981,0x98d)

    def w(self,off,n):
        self.cpu.mem_write(self.vm.DS+off,pack('<H',n))

    def read(self,off):
        return int.from_bytes(self.cpu.mem_read(self.vm.DS+off,2),'little')

    def call(self,pc,arg=0):
        self.cpu.reg_write(UC_X86_REG_SP,0xf000)
        self.cpu.mem_write(0x3f000,pack('<HHH',0x7000,0,arg))
        self.vm.run(pc,0x7000,limit=50000)
        return self.cpu.reg_read(UC_X86_REG_AX)

    def next_cycle(self):
        self.w(0x7756,6)
        self.w(0x2ed0,24)
        self.cpu.reg_write(UC_X86_REG_SP,0xf000)
        self.vm.run(0x3e8,0x423)

    def install(self,n,code):
        self.cpu.mem_write(self.vm.DS+0x6053,b'\x02')
        self.cpu.mem_write(self.vm.DS+0x60b7,b'\x02')
        self.w(0x60cc,n)
        self.w(0x6006,0)
        self.w(0x6008,0)
        self.cpu.mem_write(0x40000,code)

    def pan(self,start,left,first,last):
        for addr,n in ((0x4f74,100 if last>160 or first==last else 60),(0x728c,0),
                       (0x7752,160+first),(0x7754,160+last),(0x7764,0),(0x7766,0),
                       (0x4e5f,3),(0x21dc,start+160),(0x3950,left+160),(0x394a,start//8),
                       (0x3d1c,start+160)):
            self.w(addr,n)


def access(n):
    arch=n in (202,204)
    script=Script(437 if arch else 160,108 if arch else 88,20 if arch else 0)
    original=disks()[35,f'LS_{n:04d}'][2][7:]
    require(original[-1]==0xa0,n)
    # Actor uno y pose de marcha dos. Cambiar solo el stop final por una
    # última cesión distinguible para inspeccionar el fin de las pendientes.
    code=pack('<BHHBHH',0x1a,0x4000,1,0x1a,361,2)+original[:-1]+b'\x80'
    script.install(n,code)
    for i in range(45):
        script.dispatch()
        if script.read(0x6006)==len(code):
            return
        script.cpu.reg_write(UC_X86_REG_SP,0xf000)
        script.vm.run(0xb81c,0xb83d,limit=50000)
        yield script.read(0x3d1c),script.read(0x3d90),script.read(0x38c4)
        script.next_cycle()
    raise AssertionError(n)


def object_at(room,n):
    return next(o for o in floor(room)[0]['objects'] if o['id']==n)['approach']


def passage(start,door):
    script=Script()
    script.pan(start,start,0,160)
    original=disks()[35,'LS_0207'][2][7:]
    require(original[0x5f:0x68]==bytes.fromhex('920440 2e1e0000 ae03'),207)
    # Se suministran la abscisa del objeto y la posición inicial. Desde 0041
    # se ejecutan sin modificar el umbral, panCameraTo, delay y WaitForCamera.
    x=object_at(35,door)[0]
    code=pack('<BHHBHH',0x1a,0x4004,x,0x1a,2,start+160)+original[0x41:0x68]+b'\x80'
    script.install(207,code)
    # Las tres cesiones de origen y las dos del destino se cuentan en el guion.
    require(original[0x2c]==original[0x6e]==original[0x7b]==128 and original[0x34:0x36]==b'\x80\x80',207)
    yield from ((start,1),(start,2),(start,2))
    for _ in range(24):
        script.dispatch()
        script.call(0x1570)
        left=script.read(0x394a)*8
        if script.read(0x6006)==len(code):
            yield left,19
            yield left,20
            return
        yield left,4
        script.next_cycle()
    raise AssertionError((start,door))


def arch(west,start):
    script=Script()
    script.pan(start,0 if west else 368,0 if west else 368,0 if west else 480)
    script.w(0x4f78,34)
    script.w(0x5be8,34)
    script.w(0x4f74,100)
    code=disks()[34,'OC_0445' if west else 'OC_0444'][2]
    pc=0x42 if west else 0x47
    require(code[pc:pc+10]==pack('<BH',0x12,160 if west else 528)+bytes.fromhex('ae810100 d20100'),pc)
    movement=frames(34,413,110,5,0,229,98) if west else frames(34,233,98,4,1,397,108)
    for i in range(70):
        script.w(0x3d1c,movement[min(i,len(movement)-1)][0])
        if i==len(movement):
            script.cpu.reg_write(UC_X86_REG_SP,0xf000)
            script.cpu.mem_write(0x3f004,pack('<H',1))
            script.vm.run(0x865e,0x86ea)
        script.call(0x1570)
        yield script.read(0x394a)*8,int(i+1<len(movement))


def rotations(high,avoid):
    """El orden se deduce de los guiones. Los valores salen de E64 y no de otra rutina C++."""
    script=Script()
    script.call(0xe4a)
    def draw(maximum):
        return script.call(0xe64,maximum)
    def delay():
        return 3+30*(6+draw(3) if high else 10+draw(6))
    def choice():
        while True:
            value=draw(5)
            if value!=1 or not avoid:return value
    def state(off):
        return unpack_from('<I',script.cpu.mem_read(script.vm.DS+off,4))[0]
    wait=delay()
    for _ in range(200):
        variant,shirt,trousers=draw(4),draw(14),draw(3)
        hair=draw(16) if variant else 0
        following=None
        if high:
            a=choice()
            if a>=4:following=delay()
            b=choice()
            while b==a:b=choice()
        else:
            a=453+draw(5)
            b=452+draw(6)
            while b==a:b=452+draw(6)
            a+=int(a>456)
            b+=int(b>456)
        following=following or delay()
        yield wait,a,b,variant,shirt,trousers,hair,state(0x544c),state(0x5564)
        wait=following


def reset_dock():
    directory=next(b for _,t,b in children((root/'MONKEY/000.LFL').read_bytes(),0) if t==b'0O')
    obj=parse_header(disks()[33,'OC_0439'][2],439)
    require(obj==next(o for o in floor(33)[0]['objects'] if o['id']==439),obj)
    require(directory[8+439*4:12+439*4]==bytes.fromhex('0000800f'),439)
    code=disks()[33,'EN'][2][6+0x1a:6+0x1e]
    require(code==bytes.fromhex('07b70100'),439)
    s=Script()
    s.w(0x4f78,33)
    offset=s.vm.DS+0x456a+439
    for state in range(16):
        s.cpu.mem_write(offset,bytes([state*16+15]))
        s.install(207,code+b'\x80')
        s.dispatch()
        require(s.cpu.mem_read(offset,1)[0]==15,('439',state))
    print('439, EN 001A borra los 16 estados conservando al dueño 15')


def entry(door):
    vm,_=machine(34,0,0,0,0)
    cpu=vm.cpu
    obj=next(o for o in floor(34)[0]['objects'] if o['id']==door)
    for off,value in ((0x2268,0),(0x3fc8,obj['approach'][0]),(0x4054,obj['approach'][1])):
        cpu.mem_write(vm.DS+off,pack('<H',value))
    for off,value in ((0x4f55,255),(0x3109,255),(0x6233,1),(0x2ecf,1),(0x40df,obj['facing'])):
        cpu.mem_write(vm.DS+off,bytes([value]))
    cpu.reg_write(UC_X86_REG_BP,0xf000)
    cpu.reg_write(UC_X86_REG_SP,0xeff6)
    cpu.mem_write(0x3effa,pack('<hHH',-1,door,0))
    cpu.reg_write(UC_X86_REG_DI,65535)
    vm.run(0x7bba,0x7c29,limit=50000)
    return vm.read(0x3d1a),vm.read(0x3d8e),cpu.mem_read(vm.DS+0x4f55,1)[0]


def cases():
    for door in range(440,448):yield 'E',door,0
    for start in range(184,409,8):
        for opened in range(2):yield 'O',start,opened
    for high,avoid in ((0,0),(1,0),(1,1)):yield 'T',high,avoid
    for i in range(1,5):yield 'A',i,0
    for start in range(0,161,8):
        for door in range(453,457):yield 'P',start,door
    yield 'B',0,0
    for start in range(368,481,8):yield 'B',1,start
    for n in range(2):yield 'D',n,0
    for i in range(6):
        for j in range(6):
            if i!=j:yield 'H',i,j
    for i in (452,453,454,455,456,458,459):
        for j in (452,453,454,455,456,458,459):
            if i==j:continue
            yield 'W',i,j
            if i!=452:yield 'L',i,j


def expected(group,a,b,row):
    if group=='E':return [entry(a)]
    if group=='O':return [(96*32,)]
    if group=='T':return rotations(a,b)
    if group=='P':return passage(a,b)
    if group=='A':return access(201+a)
    if group=='B':return arch(a,b)
    x,y,zone,face=row[:4]
    del row[:4]
    upper=((376,110),(584,74),(771,130),(463,79),(544,101),(671,120))
    if group=='H':
        room,goal,speed=34,upper[b],(12,4)
    elif group=='D':
        room,goal,speed=33,object_at(33,436 if a else 437),(8,2)
    else:
        room,goal,speed=35,object_at(35,b),(8,2)
    return (step[:5] for step in frames(room,x,y,zone,face,*goal,speed))


def verify(exe):
    reset_dock()
    queries=list(cases())
    data=''.join('%s %d %d\n'%q for q in queries)
    rows=subprocess.check_output([exe],input=data,text=True).splitlines()
    errors=[]
    totals={}
    for q,line in zip(queries,rows,strict=True):
        row=list(map(int,line.split()))
        reference=list(expected(*q,row))
        width=len(reference[0])
        actual=[tuple(row[i:i+width]) for i in range(0,len(row),width)]
        if actual!=reference:
            n=next((i for i,(l,r) in enumerate(zip(reference,actual)) if l!=r),min(len(reference),len(actual)))
            errors.append((q,n,reference[n:n+1],actual[n:n+1],len(reference),len(actual)))
        if q[0] in ('A','D') or (q[0]=='B' and q[2] in (0,368)):
            print(q,len(reference),'ciclos',reference[0],reference[-1])
        total=totals.setdefault(q[0],[0,0])
        total[0]+=1
        total[1]+=len(reference)
    print('[casos, muestras]',totals,'desajustes',len(errors))
    require(not errors,errors[:8])


if __name__=='__main__':
    verify(sys.argv[1])
