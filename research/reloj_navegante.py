"""Espera inicial de la cabeza del navegante con el planificador de la sala 39."""
from struct import pack
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_IP
from reloj_mirador import DS, message_clock, require


def measure(ready, equipped=True, explained=False, manual=False):
    cpu, records, run, word, _ = message_clock()
    code = records[39, "LS_0212"][2][7:]
    require(code[0x1b:0x21] == bytes.fromhex("19 09 37 01 00 00"), "Mirar 311")
    if manual:
        code = records[25, "OC_0311"][2]
    cpu.mem_write(0x40000, code)
    events = []

    def w(addr, value):
        cpu.mem_write(DS+addr, pack("<H", value))

    def load(uc, *args):
        w(0x7704, 0)
        w(0x7706, 0x4000)
        uc.reg_write(UC_X86_REG_IP, 0x65a6)

    def dispatch(uc, *args):
        pc = word(0x6f5a)-1
        events.append((tick, pc))
        stop = code[pc] == 0xd8 if manual else pc in (0x1b, 0x21)
        if stop:
            uc.reg_write(UC_X86_REG_IP, 0x64d7)

    cpu.hook_add(UC_HOOK_CODE, load, begin=0x65b8, end=0x65b8)
    cpu.hook_add(UC_HOOK_CODE, dispatch, begin=0x6526, end=0x6526)
    cpu.mem_write(DS+0x6052, bytes(20))
    cpu.mem_write(DS+0x6053, bytes([2]))
    cpu.mem_write(DS+0x60b7, bytes([2]))
    cpu.mem_write(DS+0x44e3, bytes([0]))
    w(0x60cc, 212)
    w(0x6006, 0xc6 if manual else 0)
    w(0x32d2, 1)
    w(0x6008, 0)
    w(0x7756, 6)
    for bit, value in ((426, equipped), (545, explained)):
        cpu.mem_write(DS+0x4d44+bit//8, bytes([int(value) << (bit%8)]))
    for tick in range(ready+12):
        w(0x7730+273*2, ready if manual else (4 if tick < ready else 1))
        w(0x2ed0, 24)
        run(0x3e8, 0x42f)
        run(0x43a, 0x442)
        run(0x649c, 0x64d7)
        if events and (manual or events[-1][1] in (0x1b, 0x21)):
            return events
    raise AssertionError(events)

def verify():
    import json
    from reloj_mirador import ROOT
    _, records, *_ = message_clock()
    obj = records[25, "OC_0311"][2]
    lines = json.loads((ROOT / "game/dialogues/playa.json").read_bytes())["mazeDirections"]
    for value, pc in enumerate((0xd2, 0x105, 0x136, 0x168, 0x194)):
        require(measure(value, manual=True)[-1] == (0, pc), ("Mirar", value))
        text = obj[pc+2:].split(b"\0", 1)[0].decode("cp850")
        require(text == lines[value], (value, text))
    for ready in range(13):
        for equipped, explained in ((True, False), (False, False), (True, True)):
            events = measure(ready, equipped, explained)
            require(events[:2] == [(0, 0), (6, 4)], events)
            require([t for t, pc in events if pc == 5] == list(range(7, max(7, ready)+1)), events)
            end = 0x1b if equipped and not explained else 0x21
            require(events[-1] == (max(ready, 7), end), events)
    print("OK LS 212 en 39 casos y cinco respuestas de OC 311")


if __name__ == "__main__":
    verify()
