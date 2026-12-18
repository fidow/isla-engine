"""Comprueba el alcance de SC 2 y los umbrales de LS 207 y 208."""
from struct import pack
from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
from unicorn.x86_const import UC_X86_REG_AX, UC_X86_REG_BP, UC_X86_REG_IP
from unicorn.x86_const import UC_X86_REG_SI, UC_X86_REG_DI, UC_X86_REG_SP
from dispatch import ROOT, inspect

handlers, image = inspect()
assert handlers[0x34] == 0x7f5a
# AC42 obtiene el punto de uso y llama a CAE2 antes de devolver sus coordenadas.
assert image[0xac56:0xac63] == bytes.fromhex("ff b7 52 40 ff b7 c6 3f 90 0e e8 7f 1e")
rooms = ROOT / "src/salas"
sc = (rooms / "DISK_0001/LE/LF_0010/SC_0002.sc").read_text("utf8").splitlines()
assert "02D3: goto 0316;" in sc
assert "02E2: VAR_RESULT = getDist(Local[3],Local[4]);" in sc
assert "02E9: unless (VAR_RESULT > 16) goto 0316;" in sc
ls = (rooms / "DISK_0006/LE/LF_0039/RO/LS_0208.sc").read_text("utf8").splitlines()
assert "0049: VAR_RESULT = getDist(8,9);" in ls
assert "0050: unless (VAR_RESULT < 8) goto 005F;" in ls

# Aislar el cálculo después de que ABF4 resuelva ambas posiciones.
cpu = Uc(UC_ARCH_X86, UC_MODE_16)
cpu.mem_map(0, 0x10000)
cpu.mem_write(0x7112, image[0x7112:0x7136])
cpu.reg_write(UC_X86_REG_BP, 0x9000)
cpu.mem_write(0x563c, pack("<H", 320))
cpu.mem_write(0x9000 - 6, pack("<H", 80))
# Probar las clases de LS 208 con el código que escribe los bits y con
# la primera bifurcación de CAE2, sin sustituir el cálculo de las zonas.
assert handlers[0x5d] == 0x9a26
assert "000A: setClass(8,[150,148]);" in ls and "001E: setClass(9,[22,148]);" in ls
assert image[0x81ed:0x81f0] == bytes.fromhex("e8 52 2a")
assert image[0x81b2:0x81b5] == bytes.fromhex("e8 8d 2a")
cpu.mem_write(0x8e2, image[0x197b0+0x8e2:0x197b0+0x8f2])
cpu.mem_write(0x9a58, image[0x9a58:0x9aa9])
cpu.mem_write(0xcae2, image[0xcae2:0xcb16])
for actor, flag, branch in [(8, 150, 0xcb03), (9, 22, 0xcb16)]:
    for value in (150, flag, 148):
        cpu.reg_write(UC_X86_REG_SI, actor)
        cpu.reg_write(UC_X86_REG_DI, value)
        cpu.emu_start(0x9a58, 0x9aa9, count=32)
        assert cpu.reg_read(UC_X86_REG_IP) == 0x9aa9
    cpu.mem_write(0x2e92, bytes([actor]))
    cpu.reg_write(UC_X86_REG_SP, 0xf000)
    cpu.emu_start(0xcae2, branch, count=14)
    assert cpu.reg_read(UC_X86_REG_IP) == branch
cpu.reg_write(UC_X86_REG_BP, 0x9000)
accepted = changed = 0
for dx in range(-32, 33):
    for dy in range(-32, 33):
        cpu.mem_write(0x9000 - 12, pack("<H", 320 + dx))
        cpu.mem_write(0x9000 - 4, pack("<H", 80 + dy))
        cpu.emu_start(0x7112, 0x7136, count=24)
        assert cpu.reg_read(UC_X86_REG_IP) == 0x7136
        distance = cpu.reg_read(UC_X86_REG_AX)
        assert distance == max(abs(dx), abs(dy)), (dx, dy, distance)
        accepted += distance <= 16
        changed += distance <= 16 and dx*dx + dy*dy > 256
print(f"OK 4225 posiciones, {accepted} dentro del alcance, {changed} recuperadas")
