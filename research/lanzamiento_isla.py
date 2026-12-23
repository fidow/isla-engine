"""Contrasta LS 200, 201 y 202 hasta la decisión del impacto de los siete ángulos."""
import sys
import subprocess
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_IP
from reloj_mirador import DS,message_clock,require
from struct import pack
def shot(aim):
    cpu,records,run,word,_=message_clock()
    scripts={n: records[11,f'LS_{n:04}'][2][7:] for n in (200,201,202)}
    for n,code in scripts.items():
        cpu.mem_write(0x40000+0x1000*(n-200),code)
    def write(addr,value):
        cpu.mem_write(DS+addr,pack('<H',value&65535))
    def current():
        slot=word(0x6000)&255
        return word(0x60ca+2*slot),0x6240+34*slot
    def load(uc,*_):
        n,_=current()
        write(0x7704,0)
        write(0x7706,0x4000+0x100*(n-200))
        uc.reg_write(UC_X86_REG_IP,0x65a6)
    events=[]
    done=False
    def dispatch(uc,*_):
        nonlocal done
        n,local=current()
        pc=word(0x6f5a)-1
        skip={(200,0x19):0x1b,(200,0x2c):0x2e,(200,0x32):0x34,
              (201,0):0x1b,(201,0x4f):0x5b,(201,0x90):0x93,
              (202,0):0x21,(202,0x36):0x3c,(202,0x53):0x59}
        if n==200 and pc==0xd9:
            done=True
            events.append((aim,tick,0,0,0,0))
            uc.reg_write(UC_X86_REG_IP,0x64d7)
        elif (n,pc) in skip:
            if n==200:
                events.append((aim,tick,scripts[n][pc+1],0,0,0))
            elif n==202 and pc:
                events.append((aim,tick,n,210,65536-word(local+2),255))
            elif n==201 and pc==0x4f:
                events.append((aim,tick,n,word(local+16),word(local+18),word(local+20)))
            write(0x6f5a,skip[n,pc])
            uc.reg_write(UC_X86_REG_IP,0x652a)
    cpu.hook_add(UC_HOOK_CODE,load,begin=0x65b8,end=0x65b8)
    cpu.hook_add(UC_HOOK_CODE,dispatch,begin=0x6526,end=0x6526)
    cpu.mem_write(DS+0x6052,bytes(20))
    for a in (0x6053,0x60b7):
        cpu.mem_write(DS+a,b'\2')
    for a,v in ((0x60cc,200),(0x6006,0x15),(0x6008,0),(0x7756,6),(0x7732,1),(0x7730+241*2,aim)):
        write(a,v)
    for tick in range(0,400,3):
        if tick:
            write(0x2ed0,24)
            run(0x3e8,0x423)
        run(0x649c,0x64d7)
        if done:
            return events
    raise ValueError((aim,events))

if __name__ == '__main__':
    data = subprocess.check_output([sys.argv[1],'--roca'],text=True).splitlines()
    expected = [e for aim in range(1,8) for e in shot(aim)]
    for event,line in zip(expected,data,strict=True):
        label,*values = line.split()
        require(label=='roca' and tuple(map(int,values))==event,(event,line))
    print('OK',len(data),'órdenes de roca, audio y llegada', [e[1] for e in expected if not e[2]])
