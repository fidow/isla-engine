"""Cruza los sorteos del claro con los saludos de SC 165."""
from struct import pack
import subprocess
import sys
from reloj_mirador import DS, message_clock, require


def map_waits():
    cpu, records, run, word, _ = message_clock()
    script = records[2, 'LS_0200'][2][7:]
    require(script[0x38:0x3b] == bytes.fromhex('2b 02 40'), 'delayVariable')
    cpu.mem_write(0x40000, script)
    cpu.mem_write(DS+0x7756, pack('<H', 6))
    for delay in range(40, 71):
        cpu.mem_write(DS+0x6052, bytes(20))
        cpu.mem_write(DS+0x6053, bytes([2]))
        cpu.mem_write(DS+0x6000, bytes([1]))
        cpu.mem_write(DS+0x6266, pack('<H', delay))
        cpu.mem_write(DS+0x6f5a, pack('<HH', 0x38, 0x4000))
        run(0x64fe, 0x652a)
        require(word(0x606a) == delay and word(0x6053) == 1, delay)
        for cycle in range(1, 14):
            cpu.mem_write(DS+0x2ed0, pack('<H', 24))
            run(0x3e8, 0x423)
            if word(0x6053) == 2:
                break
        require(cycle == delay//6+1, (delay, cycle))


def samples():
    cpu, records, run, word, _ = message_clock()
    run(0xe4a, 0xe62)
    entrance = records[21, 'EN'][2][6:]
    grove = records[21, 'LS_0200'][2][7:]
    greeting = records[20, 'SC_0165'][2][6:]
    objects = sorted((int(key[3:]), data) for (room, key), (_, _, data) in records.items()
                     if room in (12, 40, 69) and key.startswith('OC_') and b'\x0a\xa5\xff' in data)
    require(len(objects) == 22, len(objects))

    def execute(script, pc):
        cpu.mem_write(0x40000, script)
        cpu.mem_write(DS+0x6f5a, pack('<HH', pc, 0x4000))
        run(0x64fe, 0x652a)
        return word(0x6f5a)

    counter = 0x7730+2*355
    for initial in (0, 1, 6, 7, 8, 9, 32767, 32768, 65535):
        for obj, code in objects:
            pc = execute(entrance, 0x2f)
            variant = int(execute(entrance, pc) == 0x38)
            pc = 0
            for _ in range(8):
                if pc in (0x23, 0x41, 0x47, 0x69):
                    break
                pc = execute(grove, pc)
            action = {0x23: 0, 0x41: 244, 0x47: 245, 0x69: 201}[pc]
            cpu.mem_write(DS+counter, pack('<H', initial))
            if obj == 62:
                require(execute(code, 0x4f) == 0x54, obj)
            execute(greeting, 0)
            pc = execute(greeting, 0x15)
            for _ in range(7):
                if greeting[pc] == 0xd8:
                    break
                pc = execute(greeting, pc)
            choice = (0x98, 0xdf, 0x103, 0x151, 0x196, 0x1b5, 0x1c).index(pc)
            execute(greeting, 0x1dd)
            state = tuple(int.from_bytes(cpu.mem_read(DS+a, 4), 'little') for a in (0x544c, 0x5564))
            yield obj, initial, variant, action, choice, word(counter), *state


def compare(exe):
    map_waits()
    rows = subprocess.check_output([exe, '--azar-isla'], text=True).splitlines()
    for expected, line in zip(samples(), rows, strict=True):
        require(expected == tuple(map(int, line.split())), (expected, line))
    print('OK 31 esperas y', len(rows), 'secuencias del claro y los 22 saludos de SC 165')


if __name__ == '__main__':
    compare(sys.argv[1])
