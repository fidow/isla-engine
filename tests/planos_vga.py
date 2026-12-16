"""Prueba las tiras, la orientación y los límites sin leer archivos DOS en el juego."""
from pathlib import Path
import struct,sys,tempfile
from PIL import Image

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'research'))
from planos_vga import compare,masks,unpack_pixels

def block(strip):
    return struct.pack('<II',8+len(strip),8)+strip

def encode_bits(bits):
    return int(bits[::-1],2).to_bytes((len(bits)+7)//8,'little')

raw=bytes(range(16))
assert unpack_pixels(block(b'\1'+raw),8,2)==raw
# Empieza en 8, repite, baja, invierte el sentido, sube, introduce un 2.
bits=encode_bits('0'+'110'+'111'+'110'+'10'+'0100'+'0'*10)
expected=bytes([8,8,7,8,9]+[2]*11)
assert unpack_pixels(block(bytes([24,8])+bits),8,2)==expected
assert unpack_pixels(block(bytes([14,8])+bits),8,2)==expected[::2]+expected[1::2]
planes=struct.pack('<I',4)+bytes([9,0,4,0,0x82,0x80,2,1,2,4,0,0,0,0,0])
assert list(masks(planes,8,4))==[bytes([128,128,1,2]),bytes(4)]
short=struct.pack('<I',4)+bytes([5,0,4,0,130])
assert list(masks(short,8,2,allow_missing=True))==[['????????','????????']]
for malformed in [short,short[:-1],short[:-1]+bytes([0]),short[:-1]+bytes([131])]:
    try:list(masks(malformed,8,2))
    except (ValueError,IndexError):pass
    else:raise AssertionError('Se aceptó una máscara truncada o inválida')
with tempfile.TemporaryDirectory() as name:
    path=Path(name)/'test.png'
    Image.frombytes('1',(8,2),bytes([0,2])).save(path)
    try:compare(path,'1',(8,2),bytes(2))
    except ValueError as exc:assert '(6, 1)' in str(exc)
    else:raise AssertionError('Se aceptó un bit incorrecto')
print('OK tiras, planos, máscaras truncadas y localización de píxeles')
