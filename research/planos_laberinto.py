"""Construye una referencia de oclusión por combinación de la sala 39."""
import hashlib,json,sys
from PIL import Image,ImageChops
from laberinto import catalogue,root

def compose():
    ref=catalogue()
    masks=root/'assets/object-masks'
    with Image.open(root/'assets/masks/0039-1.png') as image:
        base=image.copy()
    rows={}
    for group in ref['pairs']:
        for west,east in group:
            replacement=base.copy()
            union=base.copy()
            for piece in (west,east):
                for obj,x,y in ref['variants'][piece]['layers']:
                    with Image.open(masks/f'0039-{obj:04}-1.png') as mask:
                        if mask.mode!='1':raise ValueError(obj)
                        replacement.paste(mask,(x,y))
                        union.paste(mask,(x,y),mask)
            if replacement.tobytes()!=union.tobytes():
                raise ValueError(f'La estrategia de solapamiento cambia el resultado en {west}-{east}')
            diff=ImageChops.logical_xor(base,replacement)
            rows[f'{west}-{east}']=dict(cambios=sum(diff.histogram()[1:]),
                sha256=hashlib.sha256(replacement.tobytes()).hexdigest())
    return rows

if __name__=='__main__':
    rows=compose()
    path=root/'research/planos-laberinto.json'
    data=json.dumps(rows,indent=2)+'\n'
    if '--check' in sys.argv:
        if path.read_text('utf8')!=data:raise SystemExit('Cambió la composición de una o más variantes')
    else:path.write_text(data,'utf8')
    counts=[row['cambios'] for row in rows.values()]
    print(len(rows),'variantes, diferencias con el fondo entre',min(counts),'y',max(counts))
