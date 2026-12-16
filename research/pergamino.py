"""Coteja capturas con la composición deducida de EN 84 y el atlas extraído."""
import json,re,sys
from pathlib import Path
from PIL import Image

root=Path(__file__).resolve().parents[1]
script=(root/'src/salas/DISK_0005/LE/LF_0084/RO/EN.sc').read_text('ascii')
assert 'InitCharset(1)' in script and 'Center(),Color(0)' in script
glyphs=json.loads((root/'assets/fonts/1.json').read_text('utf8'))['glyphs']
alpha=Image.open(root/'assets/fonts/1.png').convert('RGBA').getchannel('A')
background=Image.open(root/'assets/backgrounds/0084.png').convert('RGB')
rows=re.findall(r'print\(254,\[(Left\(\),)?Pos\((\d+),(\d+)\),Text\("([^"]*)"\)',script)
assert len(rows)==19
ink=set()
for left,x,y,encoded in rows:
    text=re.sub(r'\\x([A-F0-9]{2})',lambda m:bytes([int(m[1],16)]).decode('cp850'),encoded)
    x,y=int(x),int(y)
    # Para anchuras impares se redondea el origen hacia abajo. EN da el centro,
    # pero no distingue los dos redondeos. Falta comparar la rasterización DOS.
    if not left:x=(2*x-sum(glyphs[c]['w'] for c in text))//2
    for ch in text:
        g=glyphs[ch]
        for j in range(g['h']):
            for i in range(g['w']):
                if alpha.getpixel((g['u']+i,g['v']+j)):
                    ink.add((x+i+g['x'],y+j+g['y']))
        x+=g['w']
for name in sys.argv[1:] or ['editor-receta','barco-receta']:
    frame=Image.open(root/'build'/f'{name}.png').convert('RGB')
    w,h=frame.size
    assert (w,h) in ((320,200),(640,400)),frame.size
    wrong=[]
    for y in range(h):
        for x in range(w):
            p=x*320//w,y*200//h
            expected=(0,0,0) if p in ink else background.getpixel(p)
            if frame.getpixel((x,y))!=expected:wrong.append((x,y))
    print(name,len(ink),'píxeles de texto en 320x200, diferencias',len(wrong),'de',w*h)
    assert not wrong,wrong[:8]
