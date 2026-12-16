from pathlib import Path
import json,sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'research'))
from efectos import decode,encode,check,pack_change,unpack_change

check()
for flags in range(256):
    values=[flags,0x01,0x23,0x45,0x67]
    assert pack_change(unpack_change(values))==values
for path in (root/'assets/sounds').glob('*.json'):
    data=json.loads(path.read_text('utf8'))
    raw=encode(data)
    assert decode(raw)==data
    for invalid in [raw[:-1],raw+b'\xff',raw[:6],raw[:18],raw[:2]+b'\x01\xff']:
        try:decode(invalid)
        except ValueError:pass
        else:raise AssertionError(path)
    data['voices'][0]['segments'][0]['carrier']['level']^=1
    changed=encode(data)
    assert decode(changed)==data and [i for i,(a,b) in enumerate(zip(raw,changed)) if a!=b]==[12]
print('OK edición y detección de efectos truncados')
