"""Importa metadatos de salas, objetos, rutas y tipografías a ficheros editables."""
from pathlib import Path
from struct import unpack_from
import json,re
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
def save(p,data):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def fonts():
    out=ROOT/'assets/fonts'
    for font in range(1,5):
        d=(ROOT/f'MONKEY/90{font}.LFL').read_bytes()[21:]
        bits,h,num=unpack_from('<BBH',d)
        glyphs={}
        atlas=Image.new('P',(512,512))
        atlas.putpalette(bytes([0,0,0,255,255,255,112,112,112,20,20,20]))
        for c,off in enumerate(unpack_from(f'<{num}I',d,4)):
            if not off:continue
            w,r,x,y=unpack_from('<BBbb',d,off)
            assert w<=32 and r<=32 and off+4+(w*r*bits+7)//8<=len(d)
            u,v=c%16*32,c//16*32
            for i in range(w*r):
                idx=i*bits
                value=d[off+4+idx//8]>>(8-bits-idx%8)
                atlas.putpixel((u+i%w,v+i//w),value&((1<<bits)-1))
            glyphs[bytes([c]).decode('cp850')]=dict(u=u,v=v,w=w,h=r,x=x,y=y)
        save(out/f'{font}.json',dict(height=h,glyphs=glyphs))
        atlas.save(out/f'{font}.png',transparency=0)

def rooms():
    count=0
    for line in (ROOT/'src/salas.txt').read_text('utf8').splitlines():
        ident,name,rel=line.split(' ')
        home=ROOT/'src'/rel
        room=home/'RO'
        w,h,_=unpack_from('<HHH',(room/'HD').read_bytes(),6)
        raw=(room/'BX').read_bytes()
        areas=[]
        for i in range(raw[6]):
            *points,depth,flags,scale=unpack_from('<8hBBH',raw,7+20*i)
            areas.append(dict(corners=list(zip(points[::2],points[1::2])),depth=depth,flags=flags,scale=scale))
        routes=[]
        matrix=raw[7+20*len(areas):]
        for row in matrix.split(b'\xff'):
            if not row:continue
            assert len(row)%3==0,(home,row)
            routes.append([list(row[k:k+3]) for k in range(0,len(row),3)])
        objects=[]
        for p in sorted(room.glob('OC_*.sc')):
            header=bytes.fromhex(p.read_text('utf8').splitlines()[0][7:])
            label=header[header[18]:].split(b'\0')[0].decode('cp850')
            verbs=[]
            pos=19
            while header[pos]:
                verbs.append(header[pos])
                pos+=3
            objects.append(dict(id=int(p.name[3:7]),name=label,x=header[9]*8,y=(header[10]&127)*8,
                width=header[11]*8,height=header[17]&248,parent=header[12],
                approach=list(unpack_from('<hh',header,13)),facing=header[17]&3,verbs=verbs))
        count+=len(objects)
        links=[]
        for p in sorted(room.glob('*.sc')):
            for m in re.finditer(r'\bloadRoom(WithEgo)?\(([^)]+)\)',p.read_text('utf8')):
                args=m[2].split(',')
                destination=args[1 if m[1] else 0]
                if destination.isdecimal():
                    links.append(dict(source=p.stem,room=int(destination),via=args[0] if m[1] else None))
        save(ROOT/f'game/rooms/{ident[3:]}.json',dict(name=name,width=w,height=h,areas=areas,
            routes=routes,objects=objects,transitions=links))
    print(count,'objetos')
if __name__=='__main__':
    fonts()
    rooms()
