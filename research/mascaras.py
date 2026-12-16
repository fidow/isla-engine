from pathlib import Path
from struct import unpack_from
from PIL import Image
import json

root=Path(__file__).resolve().parents[1]
def planes(d,w,h):
    offset=int.from_bytes(d[:4],'little')
    while offset and offset+2<=len(d):
        size=unpack_from('<H',d,offset)[0]
        if not size:break
        assert offset+size<=len(d)
        pixels=bytearray(w*h//8)
        for col in range(w//8):
            idx=unpack_from('<H',d,offset+2+col*2)[0]
            if not idx:continue
            i=offset+idx
            strip=bytearray()
            while len(strip)<h:
                op=d[i]
                i+=1
                n=op&127
                assert n
                if op&128:
                    strip.extend([d[i]]*n)
                    i+=1
                else:
                    strip.extend(d[i:i+n])
                    i+=n
            assert len(strip)==h and i<=offset+size
            pixels[col::w//8]=strip
        yield Image.frombytes('1',(w,h),bytes(pixels))
        offset+=size
def main():
    out=root/'assets/masks'
    out.mkdir(exist_ok=True,parents=True)
    total=0
    for p in (root/'src/salas').glob('*/LE/*/RO/BM'):
        room=p.parent.parent.name[3:]
        path=root/f'game/rooms/{room}.json'
        meta=json.loads(path.read_text('utf8'))
        meta['masks']=[]
        for i,mask in enumerate(planes(p.read_bytes()[6:],meta['width'],meta['height']),1):
            name=f'{room}-{i}.png'
            mask.save(out/name)
            meta['masks'].append(name)
            total+=1
        meta['scaling']=[list(s) for s in __import__('struct').iter_unpack('<4h',p.with_name('SA').read_bytes()[6:])]
        path.write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(total,'máscaras')
if __name__=='__main__':main()
