"""Verifica LS 207 y los dos cálculos x86 usados por la cabeza del navegante."""
from hashlib import sha256
from pathlib import Path
import capstone
from dispatch import inspect

root = Path(__file__).resolve().parents[1]
handlers, image = inspect()
assert sha256(image).hexdigest() == 'fffaeb90c2d36379f3303fa478532f70956adfcd1955b58db54c93f3d0ceeea5'
md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_16)

def check(offset, *instructions):
    decoded = list(md.disasm(image[offset:offset+256], offset, count=len(instructions)))
    actual = [f'{i.mnemonic} {i.op_str}'.strip() for i in decoded]
    assert actual == list(instructions), (hex(offset), actual)

assert handlers[0x34] == 0x7f5a and handlers[9] == 0x89a6
check(0x7f79, 'call 0x70a0')
# Los valores absolutos de ambos ejes se comparan al final de getDist.
check(0x712e, 'cmp word ptr [bp - 8], ax', 'jle 0x7136', 'mov ax, word ptr [bp - 8]')
check(0xa95, 'mov word ptr [bx + 0x4fe2], 0x18')
check(0x89f3, 'mov byte ptr [si + 0x534c], 1', 'jmp 0x89ff', 'mov byte ptr [si + 0x534c], 0')
check(0x8a16, 'sar ax, 1', 'cmp ax, cx', 'jle 0x8a31')
check(0x8a1c, 'mov ax, word ptr [0x59e4]', 'cmp word ptr [bp - 4], ax',
      'jle 0x8a2c', 'mov byte ptr [si + 0x534c], 3')
check(0x8a2c, 'mov byte ptr [si + 0x534c], 2')

source = root/'src/salas/DISK_0006/LE/LF_0039/RO/LS_0207.sc'
lines = source.read_text('utf8').splitlines()
assert 'WalkSpeed(8,2)' in next(s for s in lines if s.startswith('0028:'))
for address, door in zip(('0058','0062','006C','0076'), (509,510,507,508)):
    assert any(s.startswith(f'{address}: unless (Var[163] == {door})') for s in lines)
start = lines.index('0083: VAR_RESULT = getDist(VAR_EGO,Var[163]);')
assert lines[start+1] == '008A: unless (VAR_RESULT > 25) goto 0097;'
assert lines[start+4:start+10] == [
    '0097: Var[273] = 3;', '009C: goto 00B1;',
    '009F: walkActorToObject(11,Var[163]);',
    '00A3: breakHere();', '00A4: breakHere();', '00A5: breakHere();']
assert lines[start+10] == '00A6: faceActor(10,11);'
print('OK LS 207, getDist y faceActor en la imagen DOS de 16 bits')
