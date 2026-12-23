"""Compara el seguimiento en salas anchas con la rutina original."""
import subprocess
import sys
from struct import pack
from unicorn import Uc,UC_ARCH_X86,UC_MODE_16
from unicorn.x86_const import UC_X86_REG_CS,UC_X86_REG_DS,UC_X86_REG_SS,UC_X86_REG_IP,UC_X86_REG_SP
from analizar import ROOT,unpack
from bloques import index_disks,require

DS=0x197b0


def dock_limits(width):
    """Ejecuta LS 201 desde ambas salidas y recorre todas las X tras la primera cesión."""
    from panoramas import Script,disks
    script=Script()
    script.pan(0,0,0,width-320)
    for off,value in ((0x4f74,width//8),(0x4f78,33),(0x5be8,33),(0x7732,1)):
        script.w(off,value)
    code=disks()[33,'LS_0201'][2][7:]
    require(len(code)==0x77 and code[-1]==0xa0,'LS 201')
    result={}
    for entry,pc,first,last in ((308,0x18,160,160),(566,0x49,712,848)):
        for x in range(width):
            script.w(0x3d1c,entry)
            # Cambiar solo el stop final por una última cesión visible.
            script.install(201,code[:-1]+b'\x80')
            script.dispatch()
            require((script.read(0x6006),script.read(0x7752),script.read(0x7754))==(pc,first,last),entry)
            script.next_cycle()
            script.w(0x3d1c,x)
            script.dispatch()
            point=script.read(0x6006)
            require(point in (pc,len(code)),(entry,x,point))
            result[entry,x]=(script.read(0x7752),script.read(0x7754),entry if point==pc else 0)
    return result


def measure(pans,dock=False,wide_room=None):
    code,_=unpack((ROOT/'MONKEY/MONKEY.EXE').read_bytes())
    records=index_disks(ROOT/'MONKEY')
    cpu=Uc(UC_ARCH_X86,UC_MODE_16)
    cpu.mem_map(0,0x50000)
    cpu.mem_write(0,code)
    cpu.reg_write(UC_X86_REG_DS,DS>>4)
    cpu.reg_write(UC_X86_REG_SS,0x3000)
    def word(address,value):
        cpu.mem_write(DS+address,pack('<H',value))
    def read(address):
        return int.from_bytes(cpu.mem_read(DS+address,2),'little')
    def run(start,stop,limit=5000):
        cpu.reg_write(UC_X86_REG_CS,0)
        cpu.reg_write(UC_X86_REG_SP,0xf000)
        cpu.emu_start(start,stop,count=limit)
        return cpu.reg_read(UC_X86_REG_IP)
    def advance(left,active,x):
        word(0x21dc,left+160)
        word(0x3950,left+160)
        word(0x394a,left//8)
        word(0x728c,active)
        word(0x3d1c,x)
        require(run(0x1570,0x16fe)==0x16fe,x)
        return read(0x394a)*8,read(0x728c)%256
    require(run(0x981,0x98d)==0x98d,'arranque')
    require((read(0x1f9e),read(0x34aa))==(10,30),'umbrales')
    word(0x7752,160)
    word(0x7764,0)
    word(0x7766,0)
    rooms=((33,1008,5),) if dock else ((32,344,38),(64,496,119))
    if wide_room is not None:rooms=[(*wide_room,160)]
    for room,width,entry in rooms:
        word(0x4f74,width//8)
        word(0x7754,width-160)
        word(0x4f78,room)
        word(0x5be8,room)
        word(0x3d1c,entry)
        word(0x394a,0)
        word(0x21dc,160)
        word(0x3950,160)
        cpu.mem_write(0x3f004,pack('<H',1))
        require(run(0x865e,0x86ea)==0x86ea,'entrada')
        require(read(0x4e5f)%256==2 and read(0x4ecf)%256==1,'seguimiento')
        if dock:
            limits=dock_limits(width)
            for gate,first,last in ((0,0,688),(308,0,0),(566,552,688)):
                for left in range(first,last+1,8):
                    for active in (0,1):
                        for x in range(width):
                            low,high,remaining=limits.get((gate,x),(160,width-160,0))
                            word(0x7752,low)
                            word(0x7754,high)
                            yield (gate,left,active,x),advance(left,active,x)+(remaining,)
            return
        for left in range(0,width-319,8):
            for active in (0,1):
                for x in range(width):
                    yield (width,left,active,x),advance(left,active,x)
        print('Sala',room,'con',width,'píxeles de ancho')
    if wide_room is not None:return
    script=records[64,'LS_0200'][2][7:]
    word(0x6f5c,0x4000)
    cpu.mem_write(0x40000,script)
    for pc,target in ((0x48,160),(0x8a,336),(0x189,160),(0x1ee,336)):
        require(script[pc:pc+3]==pack('<BH',0x12,target),pc)
        word(0x729b,0x12)
        word(0x6f5a,pc+1)
        word(0x21dc,496-target)
        word(0x394a,(336-target)//8)
        require(run(0x85f8,0x860d)==0x860d,pc)
        frames=[]
        for i in range(1,23):
            require(run(0x1570,0x16fe)==0x16fe,i)
            require(read(0x394a)==(i if target==336 else 22-i),(pc,i))
            frames.extend([(8*read(0x394a),0)]*3)
        frames.append((target-160,1))
        pans.append(((496,336-target,2,target-160),frames))
    print('Cuatro barridos de 22 franjas en LS 200')

def compare_wide(exe):
    """Prueba el componente con límites completos, sin cortes de cámara del guion."""
    total = 0
    batch = []
    def check():
        data = ''.join('%d %d %d %d\n' % inputs for inputs, _ in batch)
        rows = subprocess.check_output([exe], input=data, text=True).splitlines()
        require(len(rows) == len(batch), len(rows))
        for (inputs, expected), row in zip(batch, rows):
            require(tuple(map(int, row.split())) == expected, (inputs, expected, row))
        batch.clear()
    from seleccion_dos import room_sizes
    for room,width,_ in room_sizes():
        if width<=320:
            continue
        for case in measure([], wide_room=(room,width)):
            batch.append(case)
            total += 1
            if len(batch) == 50000:
                check()
    if batch:
        check()
    print('Coinciden', total, 'estados con límites completos de cámara')


if __name__=='__main__':
    if sys.argv[1:2]==['--anchas']:
        compare_wide(sys.argv[2])
        sys.exit()
    if sys.argv[1:2]==['--muelle']:
        cases=list(measure([],dock=True))
        data=''.join('%d %d %d %d\n'%inputs for inputs,_ in cases)
        rows=subprocess.check_output([sys.argv[2],'--camara-muelle'],input=data,text=True).splitlines()
        require(len(rows)==len(cases),len(rows))
        for (inputs,expected),row in zip(cases,rows):
            require(tuple(map(int,row.split()))==expected,(inputs,expected,row))
        print('Coinciden',len(rows),'estados del muelle')
        sys.exit()
    pans=[]
    cases=list(measure(pans))
    if len(sys.argv)>1:
        data=''.join('%d %d %d %d\n'%inputs for inputs,_ in cases)
        data+=''.join('%d %d %d %d\n'%inputs for inputs,_ in pans)
        rows=subprocess.check_output([sys.argv[1]],input=data,text=True).splitlines()
        expected_pans=[row for _,frames in pans for row in frames]
        require(len(rows)==len(cases)+len(expected_pans),len(rows))
        require([tuple(map(int,row.split())) for row in rows[len(cases):]]==expected_pans,'barridos')
        for (inputs,expected),row in zip(cases,rows):
            require(tuple(map(int,row.split()))==expected,(inputs,expected,row))
        print('Coinciden',len(cases),'estados y',len(expected_pans),'pasos de barrido con C++')
