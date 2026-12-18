"""Cronometra la entrega de LS 208 a LS 206 y el giro de LS 207."""
from struct import pack
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_IP
from reloj_mirador import DS, ROOT, message_clock, require


def measure(duration, parent=2, success=True, face=2, offset=(-24,0), near=False, crossing=None):
    cpu, records, run, word, _ = message_clock()
    segments = {n: 0x4000+0x80*(n-200) for n in (200,201,202,203,206,207,208,209)}
    for n, segment in segments.items():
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
        require(n in segments,(slot,n))
        w(0x7704,0)
        w(0x7706,segments[n])
        uc.reg_write(UC_X86_REG_IP,0x65a6)
    def dispatch(uc,*args):
        slot=current()
        n=word(0x60ca+2*slot)
        pc=word(0x6f5a)-1
        events.append((tick,slot,n,hex(pc)))
        if crossing is not None:
            # Mantener ambas comprobaciones del lado sin redibujar la pieza.
            jump = {(200,0xa): 0x60e, (201,0xa): 0x5d0, (206,5): 0x142}
            if n==206 and pc==5:
                w(0x6240+34*slot, 510 if right else 509)
                b(0x4d44+172//8, int(right) << (172%8))
            if (n,pc) in jump:
                w(0x6f5a,jump[n,pc])
                uc.reg_write(UC_X86_REG_IP,0x652a)
                return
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
        if (n==206 and pc==0x164) or (n==207 and pc==0xb1 and tick>=finish):
            uc.reg_write(UC_X86_REG_IP,0x64d7)
    cpu.hook_add(UC_HOOK_CODE,load,begin=0x65b8,end=0x65b8)
    cpu.hook_add(UC_HOOK_CODE,dispatch,begin=0x6526,end=0x6526)
    cpu.mem_write(DS+0x6052,bytes(20))
    if crossing is not None:
        right, gaps, passage = crossing
        parent = 1
        w(0x3d1a+2,336 if right else 304)
        w(0x6240+34*parent,336 if right else 304)
        guide = 2+gaps
        b(0x6052+guide,2)
        b(0x60b6+guide,2)
        w(0x60ca+2*guide,207)
        w(0x6002+4*guide,0xb1)
        w(0x6004+4*guide,0)
        b(0x4d44+172//8, 0 if right else 1 << (172%8))
        previous = passage or (509 if right else 510)
        w(0x7730+163*2,previous)
        w(0x6240+34*guide,previous)
        w(0x3950,480 if right else 160)
    elif parent==2:
        b(0x6053,2)
        b(0x60b7,2)
        w(0x60cc,207)
        w(0x6006,0)
        w(0x6008,0)
    b(0x6052+parent,2)
    b(0x60b6+parent,2)
    b(0x44e3,0)
    w(0x60ca+parent*2,202 if crossing is not None else 206)
    w(0x6002+4*parent,(0x91 if right else 0x5e) if crossing is not None else 0x142)
    w(0x6004+4*parent,0)
    if crossing is None:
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
    cpu.mem_write(0x46000, next((ROOT/'src/salas').glob('*/LE/LF_0039/RO/BX')).read_bytes()[6:])
    w(0x2fce,0x5100)
    w(0x5100,0)
    w(0x5102,0x4600)
    b(0x4f55+9,0)
    start = 40 if crossing and not passage else 0
    finish = 41 if crossing and passage else start+duration
    for tick in range(max(start,finish)+duration+12):
        if crossing:
            x = 160 + 8*(min(40,tick) if right else max(0,40-tick))
            w(0x21dc,x)
            w(0x7734,x)
            w(0x394a,(x-160)//8)
        b(0x4dce+9,int(tick<start+duration))
        w(0x2ed0,24)
        run(0x3e8,0x42f)
        run(0x43a,0x442)
        run(0x649c,0x64d7)
        if word(0x4dce+10)&255:
            b(0x4dce+9,0)
            run(0xb81c,0xb83d)
        last = events[-1][-1]
        if last == "0x164" or (last=="0xb1" and tick>=finish):
            break
        if crossing is None and parent!=2 and last=="0x167":
            break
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


def verify_crossings():
    count = 0
    for right in (False, True):
        for passage in (0, 905, 906):
            for gaps in range(5):
                for near in (False, True):
                    events, target, result = measure(3, near=near, crossing=(right, gaps, passage))

                    def times(n, pc):
                        return [t for t, _, script, ip in events if script == n and ip == hex(pc)]

                    start = 0 if passage else 40
                    read = start + 4 + int(gaps < (2 if passage else 3))
                    require(times(209, 0) == [0], events)
                    require(times(200 if right else 201, 0) == [40], events)
                    require(times(206, 0) == times(208, 0) == [start], events)
                    require(times(206, 0x15c) == [start+4], events)
                    require(times(207, 0xb) == [read], events)
                    require(times(207, 0x97 if near else 0xad) == [read+(0 if near else 5)], events)
                    require(target == (510 if right else 509) and result == (3 if near else 0), events)
                    count += 1
    print(f"OK {count} cruces con LS 202, 209, 203, 200/201, 206, 208 y 207")


if __name__ == "__main__":
    verify()
    verify_crossings()
