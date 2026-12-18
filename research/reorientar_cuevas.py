"""Observa LS 207 y SC 109 al caminar y detenerse en las catacumbas."""
from struct import pack
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_IP
from reloj_mirador import DS, ROOT, message_clock, require


def measure(start, stop, near, again, end, flip=False):
    cpu, records, run, word, _ = message_clock()
    cpu.mem_write(0x40000, records[39, "LS_0207"][2][7:])
    cpu.mem_write(0x41000, records[25, "SC_0109"][2][6:])
    cpu.mem_write(0x44000, next((ROOT/"src/salas").glob("*/LE/LF_0039/RO/BX")).read_bytes()[6:])
    events, poses, states = [], [], []

    def w(addr, value):
        cpu.mem_write(DS+addr, pack("<H", value))

    def b(addr, value):
        cpu.mem_write(DS+addr, bytes([value]))

    def slot():
        return word(0x6000) & 255

    def load(uc, *args):
        w(0x7704, 0)
        w(0x7706, 0x4000 if slot()==guide else 0x4100)
        uc.reg_write(UC_X86_REG_IP, 0x65a6)

    def dispatch(uc, *args):
        pc = word(0x6f5a)-1
        events.append((tick, slot(), hex(pc)))
        # Fijar la distancia de la puerta próxima y el destino del actor 11.
        # El planificador conserva las esperas, los saltos y el giro de 10.
        if slot()==guide and pc==0x14:
            w(0x7730, 25)
            brief = again > stop and end <= stop+5
            w(0x6f5a, 0x8a if near or (brief and tick >= end) else 0xa3)
            uc.reg_write(UC_X86_REG_IP, 0x652a)
        # Registrar animateCostume sin dibujar el traje.
        if slot()==head and pc in (7, 0x27, 0x47):
            poses.append((tick, {7:12, 0x27:word(0x6240+34*head), 0x47:17}[pc]))
            w(0x6f5a, {7:0xb, 0x27:0x2c, 0x47:0x4b}[pc])
            uc.reg_write(UC_X86_REG_IP, 0x652a)

    cpu.hook_add(UC_HOOK_CODE, load, begin=0x65b8, end=0x65b8)
    cpu.hook_add(UC_HOOK_CODE, dispatch, begin=0x6526, end=0x6526)
    cpu.mem_write(DS+0x6052, bytes(20))
    guide, head = (2,1) if flip else (1,2)
    for i, n, pc in ((guide,207,0xb1), (head,109,0)):
        b(0x6052+i, 2)
        b(0x60b6+i, 2)
        w(0x60ca+2*i, n)
        w(0x6002+4*i, pc)
        w(0x6004+4*i, 0)
    b(0x44e3, 0)
    w(0x32d2, 1)
    w(0x7756, 6)
    w(0x7732, 1)
    w(0x7740, 13)
    b(0x4f78, 39)
    b(0x4e00, 200)
    b(0x4d44+426//8, 1 << (426%8))
    w(0x7730+273*2, 3)
    w(0x7730+163*2, 509)
    w(0x6240+34*guide, 509)
    for i in (10,11):
        b(0x5be7+i, 39)
        w(0x3d1a+2*i, 100 if i==10 else 76)
        w(0x3d8e+2*i, 53)
        w(0x4fe2+2*i, 24)
        b(0x4e24+i, 2)
    w(0x2fce, 0x5100)
    w(0x5100, 0)
    w(0x5102, 0x4400)
    b(0x4f55+9, 0)
    for tick in range(end+10):
        b(0x4dce+1, 2 if start<=tick<stop or again<=tick<end else 0)
        w(0x2ed0, 24)
        run(0x3e8, 0x42f)
        run(0x43a, 0x442)
        run(0x649c, 0x64d7)
        if word(0x4dce+10)&255:
            b(0x4dce+1, 0)
            run(0xb81c, 0xb83d)
        states.append(word(0x7730+273*2))
    return states, poses, events


def compare(exe):
    import subprocess
    cases = []
    for steps in (1, 2, 3, 5, 8, 13):
        stop = 2+steps
        for near in (0, 1):
            cases.append((2, stop, near, stop, stop))
        for delay in range(1, 7):
            cases.append((2, stop, 0, stop+delay, stop+delay+6))
        for delay in range(1, 5):
            for duration in range(1, 6-delay):
                cases.append((2, stop, 0, stop+delay, stop+delay+duration))
    cases = [(*case, flip) for case in cases for flip in (0, 1)]
    data = "".join(" ".join(map(str, row))+"\n" for row in cases)
    lines = subprocess.check_output([exe, "--reorientar-cuevas"], input=data, text=True)
    total = 0
    for case, line in zip(cases, lines.splitlines(), strict=True):
        actual = list(map(int, line.split()))
        states, poses, events = measure(*case)
        require(actual[::2] == states, (case, actual[::2], states))
        require(poses[0] == (0, 16) and poses[1] == (2, 17), poses)
        require(poses[-1][1] == 13+states[-1], poses)
        require(any(n == "0xcc" for _, _, n in events), case)
        _, stop, _, again, end, flip = case
        if again > stop and end <= stop+5:
            reads = [t for t, slot, pc in events if slot == 1+flip and pc == "0x14"]
            require(reads == [stop] and states[stop+5] == 0, (case, reads, states))
        # Gana la última orden cuando SC 109 emite dos en el mismo ciclo.
        changes = dict(poses)
        action = None
        for tick in range(len(states)):
            action = changes.get(tick, action)
            require(actual[2*tick+1] == action, (case, tick, actual[1::2], poses))
        total += len(states)
    print(f"OK {len(cases)//2} marchas en dos órdenes de ejecución, {total} ciclos de rumbo y pose")


if __name__ == "__main__":
    import sys
    compare(sys.argv[1])
