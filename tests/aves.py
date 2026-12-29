"""SC 45. Compara las dos aves de la playa norte con el traje 17 en Chromium."""
from color_vga import vga_bytes, vga_image
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

assets=Path(__file__).resolve().parents[1]/'assets'
costume=json.loads((assets/'animations/0017.json').read_bytes())
palette=json.loads((assets/'palettes/0001.json').read_bytes())

def silhouette(pose,direction):
    frames=costume['actions'][str(4*pose+direction)]['0']['frames']
    assert len(set(frames))==1
    c=costume['frames'][frames[0]]
    points=[]
    with Image.open(assets/'sprites/0017.png') as sheet:
        for y in range(c['h']):
            for x in range(c['w']):
                pixel=sheet.getpixel((c['u']+x,c['v']+y))
                if pixel:
                    rgb=tuple(vga_bytes(palette[costume['palette'][pixel]]))
                    dx=c['x']+x
                    points.append((-1-dx if direction==0 else dx,c['y']+y,rgb))
    return sorted(points)

left,right=silhouette(27,0),silhouette(27,1)
rest=silhouette(28,2)
assert left!=right and all(silhouette(28,d)==rest for d in range(4))
assert all(silhouette(27,d)==rest for d in (2,3))

# LF 1 dibuja el objeto 19 sobre el cielo de la playa norte. Excluir la
# insignia de F8 y comparar solo la franja de vuelo original, y=0..32.
sky=(0,0,266,33)
with Image.open(assets/'backgrounds/0001.png') as bg, Image.open(assets/'objects/0001-0019.png') as layer:
    background=bg.convert('RGB').crop(sky)
    background.paste(layer.convert('RGB'),(56,0))
    background=vga_image(background)

def birds(frame):
    delta=ImageChops.difference(background,frame.crop(sky))
    changed=sorted((i%delta.width,i//delta.width) for i,p in enumerate(delta.getdata()) if any(p))
    if len(changed)!=4 or changed[2][0]-changed[1][0]<2:
        return []
    result=[]
    for pair in (changed[:2],changed[2:]):
        x,y=pair[0][0]+1,max(y for _,y in pair)
        shape=[(u-x,v-y,frame.getpixel((u,v))) for u,v in pair]
        if shape not in (left,right,rest):
            return []
        result.append((x,y,(left,right,rest).index(shape)))
    return result

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':800},has_touch=True)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled',timeout=60000)
    canvas=page.locator('canvas')
    page.keyboard.press('F8')
    page.wait_for_timeout(250)
    box=canvas.bounding_box()
    # Llave, 3. La llave y la barca.
    canvas.tap(position={'x':258*box['width']/320,'y':32*box['height']/200})
    page.wait_for_timeout(300)
    page.keyboard.press('3')
    canvas.hover(position={'x':box['width']/2,'y':box['height']*.75})
    tracks=[set(),set()]
    directions=set()
    # La semilla de SC 45 envía a las dos hacia la derecha al principio.
    deadline=monotonic()+12
    while monotonic()<deadline:
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            frame=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
        if frame.getpixel((271,3))!=(16,24,48):
            continue
        for i,(x,y,d) in enumerate(birds(frame)):
            tracks[i].add((x,y))
            directions.add(d)
        if all(len(track)>=3 for track in tracks) and {0,1}<=directions:
            break
    assert not errors,errors
    assert all(len(track)>=3 for track in tracks),('Aves en movimiento',tracks)
    assert {0,1}<=directions,('Orientaciones del aleteo',directions)
    browser.close()
    print('OK dos aves en movimiento y ambas orientaciones en la playa norte')
