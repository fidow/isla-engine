"""Importador offline de los trajes VGA. La compilación solo lee PNG y JSON."""
import json
from pathlib import Path
from struct import unpack_from
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'assets'

def extract(path):
    d=path.read_bytes()
    assert d[4:6]==b'CO' and d[7]&127==88
    palette=list(d[8:24])
    seq,*tables=unpack_from('<17H',d,24)
    def u16(p): return unpack_from('<H',d,p)[0]
    cells={}
    actions={}
    for idx,at in enumerate(unpack_from(f'<{d[6]+1}H',d,58)):
        if not at: continue
        mask=u16(at)
        at+=2
        layers={}
        for layer,table in enumerate(tables):
            if not (mask & (0x8000>>layer)): continue
            start=u16(at)
            at+=2
            if start==65535:
                layers[layer]=None
                continue
            count=(d[at]&127)+1
            loop=not bool(d[at]&128)
            at+=1
            keys=[]
            for cmd in d[seq+start:seq+start+count]:
                if cmd>=120:
                    keys.append({120:'control120',121:'pause',122:'resume',123:'counter'}.get(cmd,f'control{cmd}'))
                    continue
                pos=u16(table+2*cmd)
                if pos not in cells:
                    width,height,x,y,dx,dy=unpack_from('<HHhhhh',d,pos)
                    assert 0<width<=1024 and 0<height<=512,(path,idx,layer,cmd,pos,width,height)
                    p=pos+12
                    pixels=bytearray()
                    while len(pixels)<width*height:
                        value=d[p]
                        p+=1
                        n=value&15
                        if not n:
                            n=d[p]
                            p+=1
                        pixels.extend([value>>4]*n)
                    assert len(pixels)==width*height,(path,pos,len(pixels),width*height)
                    image=Image.frombytes('P',(height,width),bytes(pixels)).transpose(Image.Transpose.TRANSPOSE)
                    cells[pos]=(len(cells),image,dict(x=x,y=y,dx=dx,dy=dy))
                keys.append(cells[pos][0])
            layers[layer]=dict(loop=loop,frames=keys)
        actions[idx]=layers
    return palette,cells,actions,bool(d[7]&128)

def export():
    for name in ['sprites','animations','backgrounds','palettes','objects']:
        (ASSETS/name).mkdir(exist_ok=True,parents=True)
    total=0
    for folder in (ROOT/'src/salas').glob('*/LE/*/RO'):
        key=folder.parent.name[3:]
        colors=bytes.fromhex((folder/'PA.rgb').read_text('ascii'))
        (ASSETS/'palettes'/f'{key}.json').write_text(json.dumps([colors[i:i+3].hex() for i in range(0,len(colors),3)],indent=1))
        if (folder/'BM.png').exists():
            (ASSETS/'backgrounds'/f'{key}.png').write_bytes((folder/'BM.png').read_bytes())
        for png in folder.glob('OI_*.png'):
            (ASSETS/'objects'/f'{key}-{png.name[3:]}').write_bytes(png.read_bytes())
    for path in sorted((ROOT/'src/salas').glob('*/LE/*/CO_????')):
        key=path.name[3:]
        pal,cells,actions,mirror=extract(path)
        colors=bytes.fromhex((path.parent/'RO/PA.rgb').read_text('ascii'))
        x=y=row=0
        meta=[]
        for idx,img,cell in cells.values():
            if x+img.width>512:
                x=0
                y+=row
                row=0
            meta.append(dict(**cell,u=x,v=y,w=img.width,h=img.height))
            x+=img.width
            row=max(row,img.height)
        sheet=Image.new('P',(max(m['u']+m['w'] for m in meta),y+row))
        sheet.putpalette(b''.join(colors[i*3:i*3+3] for i in pal))
        for idx,img,cell in cells.values():
            sheet.paste(img,(meta[idx]['u'],meta[idx]['v']))
        sheet.save(ASSETS/'sprites'/f'{key}.png',transparency=0)
        data=dict(palette=pal,mirrorFlag=mirror,frames=meta,actions=actions)
        (ASSETS/'animations'/f'{key}.json').write_text(json.dumps(data,indent=2))
        total+=len(cells)
    print(total,'celdas')
if __name__=='__main__':export()
