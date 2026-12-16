"""Contrasta índices VGA y planos de oclusión con BM/OI sin usar el exportador."""
from collections import Counter
import hashlib,json,struct,sys
from pathlib import Path
from PIL import Image

root=Path(__file__).resolve().parents[1]
assets=root/'assets'
out=assets/'object-masks'

def need(condition,message):
    if not condition:raise ValueError(message)

def unpack_pixels(data,w,h):
    # Cada tira comienza en un desplazamiento de 32 bits relativo al bloque.
    offsets=struct.unpack_from(f'<{1+w//8}I',data)
    end,*offsets=offsets
    need(offsets[0]>=4+w//2 and end<=len(data),'tabla de tiras')
    pixels=bytearray(w*h)
    for col,(start,limit) in enumerate(zip(offsets,offsets[1:]+[end])):
        need(start<limit,'desplazamiento de tira')
        mode=data[start]
        if mode==1:
            block=data[start+1:start+1+8*h]
            need(len(block)==8*h and start+1+8*h<=limit,'tira sin comprimir')
        else:
            need(14<=mode<=18 or 24<=mode<=28,f'modo {mode}')
            # Leer bits del byte menos significativo al más significativo.
            n=mode%10
            bits=iter((b>>i)&1 for b in data[start+2:limit] for i in range(8))
            value=data[start+1]
            sign=-1
            block=bytearray([value])
            for _ in range(8*h-1):
                if next(bits):
                    if next(bits):
                        if next(bits):sign=-sign
                        value=(value+sign)%256
                    else:
                        value=0
                        for i in range(n):value|=next(bits)<<i
                        sign=-1
                block.append(value)
        x=col*8
        if mode<20 and mode!=1:
            for i in range(8):pixels[x+i::w]=block[h*i:h*(i+1)]
        else:
            for i in range(8):pixels[x+i::w]=block[i::8]
    return bytes(pixels)

def masks(data,w,h,*,allow_missing=False):
    start=struct.unpack_from('<I',data)[0]
    while start<len(data):
        size=struct.unpack_from('<H',data,start)[0]
        if size==0:
            need(start+2==len(data),'fin de planos')
            return
        need(size>=2+w//4 and start+size<=len(data),'tamaño de plano')
        plane=data[start:start+size]
        pixels=bytearray(w*h//8)
        missing=[]
        for column,ptr in enumerate(struct.unpack_from(f'<{w//8}H',plane,2)):
            if not ptr:continue
            need(ptr>=2+w//4,'inicio de máscara')
            row=0
            while row<h:
                flag=plane[ptr]
                ptr+=1
                run=flag&127
                need(run>0 and row+run<=h,'longitud RLE')
                # En cinco OI el último control 82 carece del byte de relleno.
                # Registrar la zona indeterminada, sin inventar sus 16 píxeles.
                if allow_missing and flag==0x82 and ptr==len(plane) and row+run==h and column==w//8-1:
                    missing.extend(range(row*(w//8)+column,h*(w//8),w//8))
                    break
                for _ in range(run):
                    pixels[row*(w//8)+column]=plane[ptr]
                    if flag<128:ptr+=1
                    row+=1
                if flag>=128:ptr+=1
        if missing:
            yield [''.join('????????' if n in missing else format(pixels[n],'08b')
                           for n in range(y*w//8,(y+1)*w//8)) for y in range(h)]
        else:yield bytes(pixels)
        start+=size

def compare(path,mode,size,expected):
    with Image.open(path) as im:
        need((im.mode,im.size)==(mode,size),f'{path}: modo o tamaño')
        actual=im.tobytes()
    if actual!=expected:
        offset=next(i for i,(a,b) in enumerate(zip(actual,expected)) if a!=b)
        x=offset if mode=='P' else offset*8+8-(actual[offset]^expected[offset]).bit_length()
        raise ValueError(f'{path}: primer píxel distinto {(x%size[0],x//size[0])}')

def audit(extract=False):
    totals=Counter()
    records=[]
    if extract:out.mkdir(exist_ok=True)
    for folder in sorted((root/'src/salas').glob('*/LE/*/RO')):
        key=folder.parent.name[3:]
        room=json.loads((root/f'game/rooms/{key}.json').read_bytes())
        palette=json.loads((assets/f'palettes/{key}.json').read_bytes())
        need(bytes.fromhex(''.join(palette))==bytes.fromhex((folder/'PA.rgb').read_text('ascii')),key+' paleta')
        totals['paletas']+=1
        for path in [folder/'BM',*sorted(folder.glob('OI_????'))]:
            raw=path.read_bytes()
            obj=path.name!='BM'
            need(struct.unpack_from('<I',raw)[0]==len(raw) and raw[4:6]==path.name[:2].encode(),str(path))
            if obj:
                number=path.name[3:]
                need(int.from_bytes(raw[6:8],'little')==int(number),str(path))
                if len(raw)==8:
                    totals['objetos_sin_imagen']+=1
                    continue
                header=bytes.fromhex((folder/f'OC_{number}.sc').read_text('utf8').splitlines()[0][7:])
                w,h=header[11]*8,header[17]&248
                image=assets/f'objects/{key}-{number}.png'
                data=raw[8:]
            else:
                w,h=struct.unpack_from('<HH',(folder/'HD').read_bytes(),6)
                need([w,h]==[room['width'],room['height']],key+' dimensiones')
                if h==0:
                    need(raw[6:]==b'\0\0' and not room['masks'],key+' sin fondo')
                    totals['salas_sin_altura']+=1
                    continue
                image=assets/f'backgrounds/{key}.png'
                data=raw[6:]
            try:
                compare(image,'P',(w,h),unpack_pixels(data,w,h))
                planes=list(masks(data,w,h,allow_missing=obj))
            except (ValueError,IndexError,StopIteration,struct.error) as error:
                raise ValueError(f'{path}: {error}') from error
            totals['objetos' if obj else 'fondos']+=1
            totals['pixeles_indexados']+=w*h
            if not obj:need(len(planes)==len(room['masks']),key+' planos')
            for index,bits in enumerate(planes,1):
                if isinstance(bits,list):
                    partial=out/f'{key}-{number}-{index}.json'
                    if extract and not partial.exists():
                        partial.write_text(json.dumps(bits,indent=2)+'\n','utf8')
                    need(json.loads(partial.read_bytes())==bits,str(partial))
                    totals['planos_incompletos']+=1
                    totals['pixeles_sin_dato']+=sum(row.count('?') for row in bits)
                    continue
                if obj:
                    png=out/f'{key}-{number}-{index}.png'
                    if extract and not png.exists():
                        Image.frombytes('1',(w,h),bits).save(png)
                else:png=assets/'masks'/room['masks'][index-1]
                compare(png,'1',(w,h),bits)
                totals['planos_objeto' if obj else 'planos_sala']+=1
                totals['pixeles_mascara']+=w*h
                totals['planos_vacios']+=int(not any(bits))
            records.append(dict(image=image.relative_to(assets).as_posix(),size=[w,h],
                                sha256=hashlib.sha256(raw).hexdigest(),
                                masks=[hashlib.sha256(b).hexdigest() if isinstance(b,bytes) else None for b in planes]))
    return dict(resumen=totals,imagenes=records)

if __name__=='__main__':
    data=audit('--extract' in sys.argv)
    report=Path(__file__).with_name('planos-vga.json')
    text=json.dumps(data,ensure_ascii=False,indent=2)+'\n'
    if '--check' in sys.argv:
        need(report.read_text('utf8')==text,'Informe desactualizado')
    else:report.write_text(text,'utf8')
    print(dict(data['resumen']))
