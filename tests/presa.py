"""Fuerte en WebAssembly. Se empuja o tira del cañón antes de recoger los dos objetos."""
from color_vga import vga_bytes
from io import BytesIO
import json
from time import monotonic
from PIL import Image
from pathlib import Path
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for verb in ('s','y'):
        page=browser.new_page(viewport={'width':960,'height':750})
        errors=[]
        page.on('pageerror',lambda e: errors.append(str(e)))
        page.goto('http://127.0.0.1:8138/')
        page.wait_for_selector('#debug:enabled',timeout=60000)
        canvas=page.locator('canvas')
        def click(x,y):
            box=canvas.bounding_box()
            canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
        def frame():
            canvas.hover(position={'x':40,'y':55})
            page.wait_for_timeout(170)
            return Image.open(BytesIO(canvas.screenshot())).convert('RGB').resize((320,200), Image.Resampling.NEAREST)
        def inventory():
            image=frame()
            return tuple(image.crop((157,y,320,y+9)).tobytes() for y in (162,171))
        page.keyboard.press('F8')
        page.wait_for_timeout(300)
        click(160,32)
        page.wait_for_timeout(250)
        page.keyboard.press('1')
        page.wait_for_timeout(550)
        before=frame()
        empty=inventory()
        page.keyboard.press(verb)
        click(202,109)
        page.wait_for_timeout(2600)
        tipped=frame()
        assert tipped.crop((180,98,220,118)).tobytes()!=before.crop((180,98,220,118)).tobytes()
        canvas.screenshot(path=root/'build'/f'canon-{verb}.png')
        page.keyboard.press('p')
        click(182,123)
        page.wait_for_timeout(1200)
        powder=inventory()
        assert powder[0]!=empty[0] and len(set(powder[0]))>1
        page.keyboard.press('p')
        click(196,132)
        page.wait_for_timeout(1100)
        both=inventory()
        assert both[0]==powder[0] and both[1]!=powder[1] and len(set(both[1]))>1
        page.click('#save')
        click(85,193)
        page.wait_for_timeout(300)
        assert inventory()!=both
        page.click('#load')
        page.wait_for_timeout(500)
        assert inventory()==both and not errors,errors
        canvas.screenshot(path=root/'build'/f'polvora-{verb}.png')
        if verb=='s':
            # Continuar desde el guardado del fuerte sin editar inventario ni variables.
            def expect_room(room,name,offset=0):
                palette=[tuple(vga_bytes(c)) for c in json.loads((root/f'assets/palettes/{room:04}.json').read_bytes())]
                with Image.open(root/f'assets/backgrounds/{room:04}.png') as data:
                    points=[(x,y,palette[data.getpixel((x+offset,y))]) for x in range(5,266,11) for y in range(12,104,9)]
                until=monotonic()+15
                while monotonic()<until:
                    shown=frame()
                    if sum(shown.getpixel((x,y))==rgb for x,y,rgb in points)>.78*len(points):
                        return shown
                shown.save(root/f'build/presa-{name}.png')
                raise AssertionError(name)
            click(311,123)
            expect_room(3,'oeste')
            click(316,123)
            expect_room(4,'centro')
            click(116,131)
            expect_room(15,'cauce')
            page.keyboard.press('Escape')
            page.keyboard.press('p')
            click(118,124)
            page.wait_for_timeout(1200)
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            rock=frame().crop((157,189,310,198))
            assert len(set(rock.getdata()))>1
            click(85,193)
            assert inventory()==both
            page.keyboard.press('u')
            click(168,165)
            click(200,114)
            deadline=monotonic()+12
            while monotonic()<deadline:
                placed=inventory()
                if placed[0]!=both[0] and placed[1]==both[1]:break
            else:raise AssertionError('No se consumió la pólvora conservando la bala')
            canvas.screenshot(path=root/'build/presa-carga.png')
            page.keyboard.press('u')
            # El objeto 163 admite un segundo objeto. La bala sola ejecuta SC 3.
            for _ in range(10):
                click(85,193)
                if frame().crop((157,189,310,198)).tobytes()==rock.tobytes():break
            else:raise AssertionError('No aparece la piedra recogida en el cauce')
            click(168,193)
            for _ in range(10):
                click(85,193)
                if inventory()==placed:break
            else:raise AssertionError('No aparece la bala de cañón')
            click(168,174)
            expect_room(4,'avenida')
            # Esperar al final de la panorámica y comprobar el nuevo cauce.
            page.wait_for_timeout(7800)
            center=expect_room(4,'regreso')
            with Image.open(root/'assets/objects/0004-0059.png') as river:
                colors=json.loads((root/'assets/palettes/0004.json').read_bytes())
                # Comparar solo los píxeles que cambian al volver el agua.
                # La etiqueta y el personaje se dibujan encima de la capa.
                with Image.open(root/'assets/backgrounds/0004.png') as dry:
                    points=[(112+x,128+y,tuple(vga_bytes(colors[river.getpixel((x,y))])))
                            for y in range(river.height) for x in range(river.width)
                            if dry.getpixel((112+x,128+y))!=river.getpixel((x,y))
                            and not (118<=112+x<=178 and 138<=128+y<=153)]
                assert len(points)>100
                # SC 38 cruza el cauce tras la panorámica. Esperar una vista libre
                # sin eximir ningún píxel de la comparación del agua.
                until=monotonic()+6
                while monotonic()<until and not all(center.getpixel((x,y))==c for x,y,c in points):
                    center=frame()
                center.save(root/'build/presa-regreso.png')
                assert all(center.getpixel((x,y))==c for x,y,c in points)
            assert not errors,errors
        page.close()
    browser.close()
