"""Cronometra la entrega de LS 208 a LS 206 y el giro de LS 207."""
from struct import pack
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_IP
from reloj_mirador import DS, ROOT, message_clock, require


def measure(duration, parent=2, success=True, face=2, offset=(-24,0), near=False):
    cpu, records, run, word, _ = message_clock()
    for n, segment in ((206,0x4000),(208,0x4100),(207,0x4200)):
        cpu.mem_write(segment*16, records[39, f"LS_{n:04}"][2][7:])
    events=[]
    def w(addr,value):
        cpu.mem_write(DS+addr,pack("<H",value))
    def b(addr,value):
        cpu.mem_write(DS+addr,bytes([value]))
    def current():
        return word(0x6000)&255
    def load(uc,*args):
        slot=current()
        n=word(0x60ca+2*slot)
        require(n in (206,207,208),(slot,n))
        w(0x7704,0)
        w(0x7706,{206:0x4000,207:0x4200,208:0x4100}[n])
        uc.reg_write(UC_X86_REG_IP,0x65a6)
    def dispatch(uc,*args):
        slot=current()
        n=word(0x60ca+2*slot)
        pc=word(0x6f5a)-1
        events.append((tick,slot,n,hex(pc)))
        # Fijar la marcha del actor 9 y ejecutar la espera y getDist reales.
        if n==208 and pc==0:
            w(0x6f5a,0x46)
            uc.reg_write(UC_X86_REG_IP,0x652a)
        # Fijar las posiciones de 10 y 11. Conservar las tres cesiones,
        # faceActor, la marcha del giro y la lectura de la orientación.
        if n==207 and pc==0x14:
            if near:
                # Aislar el umbral de 008A con una distancia de 25.
                w(0x7730,25)
                w(0x6f5a,0x8a)
            else:
                w(0x6f5a,0xa3)
            uc.reg_write(UC_X86_REG_IP,0x652a)
        if (n==206 and pc==0x164) or (n==207 and pc==0xb1):
            uc.reg_write(UC_X86_REG_IP,0x64d7)
    cpu.hook_add(UC_HOOK_CODE,load,begin=0x65b8,end=0x65b8)
    cpu.hook_add(UC_HOOK_CODE,dispatch,begin=0x6526,end=0x6526)
    cpu.mem_write(DS+0x6052,bytes(20))
    if parent==2:
        b(0x6053,2)
        b(0x60b7,2)
        w(0x60cc,207)
        w(0x6006,0)
        w(0x6008,0)
    b(0x6052+parent,2)
    b(0x60b6+parent,2)
    b(0x44e3,0)
    w(0x60ca+parent*2,206)
    w(0x6002+4*parent,0x142)
    w(0x6004+4*parent,0)
    w(0x6240+34*parent,509 if near else 538)
    w(0x32d2,1)
    w(0x7756,6)
    b(0x4e00,200)
    w(0x7740,13)
    b(0x4f78,39)
    for i in (8,9):
        b(0x5be7+i,39)
        w(0x3d1a+2*i,100 if i==8 else (107 if success else 108))
        w(0x3d8e+2*i,53)
    w(0x7732,1)
    for i in (10,11):
        b(0x5be7+i,39)
        w(0x3d1a+2*i,100 if i==10 else 100+offset[0])
        w(0x3d8e+2*i,53 if i==10 else 53+offset[1])
        w(0x4fe2+2*i,24)
        b(0x4e24+i,face)
    cpu.mem_write(0x44000, next((ROOT/'src/salas').glob('*/LE/LF_0039/RO/BX')).read_bytes()[6:])
    w(0x2fce,0x5100)
    w(0x5100,0)
    w(0x5102,0x4400)
    b(0x4f55+9,0)
    for tick in range(duration+12):
        b(0x4dce+9,int(tick<duration))
        w(0x2ed0,24)
        run(0x3e8,0x42f)
        run(0x43a,0x442)
        run(0x649c,0x64d7)
        if word(0x4dce+10)&255:
            b(0x4dce+9,0)
            run(0xb81c,0xb83d)
        if events[-1][-1] in ("0x164","0xb1") or (parent!=2 and events[-1][-1]=="0x167"):break
    return events,word(0x7730+163*2),word(0x7730+273*2)


def verify():
    count = 0
    for duration in range(2, 6):
        for parent in (1, 2, 3):
            events, target, _ = measure(duration, parent, False)
            require(not target and events[-1] == (duration + int(parent != 3), parent, 206, "0x164"),
                    ("rechazo", events))
            count += 1
        events, target, result = measure(duration, near=True)
        require(target == 509 and result == 3 and events[-1] == (duration+2, 1, 207, "0xb1"), events)
        count += 1
        for face in range(4):
            for direction, offset in enumerate(((-24,0), (24,0), (0,6), (0,-6))):
                events, target, result = measure(duration, face=face, offset=offset)
                require(target == 538 and result == direction, (face, offset, target, result))
                require((duration, 3, 208, "0x64") in events, events)
                require((duration+1, 2, 206, "0x15c") in events, events)
                require((duration+2, 1, 207, "0xb") in events, events)
                require((duration+5, 1, 207, "0xa6") in events, events)
                turns = 0 if face == direction else 2 if face//2 == direction//2 else 1
                require(events[-1] == (duration+6+turns, 1, 207, "0xb1"), events)
                count += 1
    print(f"OK {count} secuencias de entrega y giro de LS 206, 207 y 208")


if __name__ == "__main__":
    verify()
