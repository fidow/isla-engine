"""Órdenes de entrega de LS 202 y 203 tras girarse los dos actores."""
from struct import pack
import subprocess
import sys
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_IP
from reloj_mirador import DS, message_clock, require


def feed(item, initial):
    cpu, records, run, word, _ = message_clock()
    scripts = {n: records[21, f'LS_{n:04}'][2][7:] for n in (202, 203)}
    poses = [0, 8]
    follow = initial > 0
    refused = done = False

    def current():
        slot = word(0x6000) & 255
        return word(0x60ca+2*slot), 0x6240+34*slot

    def load(uc, *_):
        n, _ = current()
        cpu.mem_write(DS+0x7704, pack('<HH', 0, 0x4000+0x100*(n-202)))
        uc.reg_write(UC_X86_REG_IP, 0x65a6)

    def dispatch(uc, *_):
        nonlocal follow, refused, done
        n, local = current()
        pc = word(0x6f5a)-1
        code = scripts[n]
        op = code[pc]
        if (n, pc) in ((202, 0x6b), (203, 0x4b)):
            refused = n == 202
            done = True
            uc.reg_write(UC_X86_REG_IP, 0x64d7)
            return
        if op in (0x11, 0x91):
            end = pc + (3 if op == 0x11 else 4)
            pose = code[end-1]
            poses[int(op == 0x11)] = 0 if pose == 3 else pose
        elif n == 203 and pc == 0:
            # Verificar los cambios de dueño sin cargar el inventario de DOS.
            require(word(local) == item, (item, word(local)))
            require(code[2:10] == bytes.fromhex('a9 00 40 00 a9 00 40 0e'), 'entrega')
            end = 10
        elif n == 203 and pc == 0x47:
            require(code[pc:pc+3] == bytes.fromhex('2a 2b ff'), 'SC 43')
            follow = True
            end = 0x4a
        else:
            return
        cpu.mem_write(DS+0x6f5a, pack('<H', end))
        uc.reg_write(UC_X86_REG_IP, 0x652a)

    cpu.hook_add(UC_HOOK_CODE, load, begin=0x65b8, end=0x65b8)
    cpu.hook_add(UC_HOOK_CODE, dispatch, begin=0x6526, end=0x6526)
    for n, code in scripts.items():
        cpu.mem_write(0x40000+0x1000*(n-202), code)
    cpu.mem_write(DS+0x6052, bytes(20))
    for addr in (0x6053, 0x60b7):
        cpu.mem_write(DS+addr, bytes([2]))
    for addr, value in ((0x60cc, 202), (0x6006, 0x10), (0x6008, 0), (0x7756, 6),
                        (0x6262, item), (0x7732, 1), (0x7850, initial)):
        cpu.mem_write(DS+addr, pack('<H', value))
    for cycle in range(40):
        run(0x649c, 0x64d7)
        yield item, cycle, *poses, word(0x7850), int(follow), int(refused), int(done)
        if done:
            return
    raise ValueError(item)


def compare(exe):
    rows = subprocess.check_output([exe, '--alimentar'], text=True).splitlines()
    expected = list(feed(800, 0))
    for fed, item in enumerate((299, 273, 298, 274, 275)):
        expected.extend(feed(item, fed))
    require(len(expected) == 184, len(expected))
    for frame, line in zip(expected, rows, strict=True):
        result = tuple(map(int, line.split()))
        # El rechazo termina en print, antes de reactivar el paseo del mono.
        if frame[6]:
            require(frame[:3]+frame[4:] == result[:3]+result[4:], (frame, result))
        else:
            require(frame == result, (frame, result))
    print('OK 184 muestras de LS 202 y 203, brújula y cinco plátanos')


if __name__ == '__main__':
    compare(sys.argv[1])
