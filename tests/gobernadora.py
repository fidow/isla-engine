"""Sala 23. Cinco excusas, parpadeo de Elaine y regreso al vestíbulo."""
from pathlib import Path
from time import monotonic
import io
import json
from PIL import Image
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
assets=root/'assets'
lines=json.loads((root/'game/dialogues/gobernadora.json').read_bytes())
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
font=Image.open(assets/'fonts/1.png')
palette=[int(c,16) for c in json.loads((assets/'palettes/0023.json').read_bytes())]
echoes=['giftEcho','loanEcho','museumEcho','leadersEcho','walkEcho']

def letters(text,x,y):
    for ch in text:
        g=glyphs[ch]
        for j in range(g['h']):
            for i in range(g['w']):
                if font.getpixel((g['u']+i,g['v']+j)):
                    yield x+g['x']+i,y+g['y']+j
        x+=g['w']

def speech(key):
    text=lines[key][0]
    # SC 116 centra en (80,8). A422 sustituye el espacio del salto por CR.
    points=[]
    y=8
    while text:
        end=len(text)
        while sum(glyphs[ch]['w'] for ch in text[:end])>159:
            end=text.rindex(' ',0,end)
        row=text[:end]
        width=sum(glyphs[ch]['w'] for ch in row)
        points.extend(letters(row,80-(width+1)//2,y))
        y+=8
        text=text[end+1:]
    return points

eyes=[]
for n in (954,955,956):
    with Image.open(assets/f'objects/0023-{n:04}.png') as tile:
        assert tile.size==(80,16)
        eyes.append([palette[p] for p in tile.getdata()])

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':800})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.add_init_script("""
        const get=HTMLCanvasElement.prototype.getContext;
        HTMLCanvasElement.prototype.getContext=function(type,options){
            if(type.includes('webgl'))options={...options,preserveDrawingBuffer:true};
            return get.call(this,type,options);
        };
    """)
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_function("!document.querySelector('#save').disabled")
    canvas=page.locator('canvas')
    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
    def save(room):
        page.click('#save')
        record=page.evaluate("localStorage.getItem('isla.coast.save')")
        assert record and record.split()[2]==str(room),record
        return record
    def snap(name):
        canvas.screenshot(path=root/'build'/f'{name}.png')
    page.wait_for_timeout(500)
    page.keyboard.press('v')
    # Arrancar con posiciones de exploración verificadas por pueblo.cpp.
    state=save(38).split()
    def press(key,delay=350):
        page.keyboard.press(key)
        page.wait_for_timeout(delay)
    # ISLA 13 inmediatamente después del robo, antes de implementar el encuentro.
    assert state[1]=='23'
    # La excusa aún sin elegir (-1) precede a las diez banderas de la cárcel.
    # Las extensiones opcionales del guardado pueden variar la longitud del final.
    assert state.count('-1')==1
    excuse=state.index('-1')
    cell=excuse+1
    state[cell:cell+10]='1111010101'
    state[cell+10]=state[cell+12]='1'
    state[1]='13'
    # ISLA 13 no tenía los bloques desde el guiso hasta la excusa inclusive.
    del state[state.index('000000000000')-1:cell]
    state[2:5]=['53','460','121']
    page.evaluate("record=>localStorage.setItem('isla.coast.save',record)",' '.join(state)+'\n')
    page.click('#load')
    page.wait_for_timeout(700)
    snap('meeting-start')
    def image():
        return Image.open(io.BytesIO(canvas.screenshot())).convert('RGB').resize((320,200),Image.Resampling.NEAREST)
    def menu(count):
        labels=[list(letters(str(i+1),1,199-9*(count-i))) for i in range(count)]
        until=monotonic()+18
        while monotonic()<until:
            im=image()
            if all(all(im.getpixel(p) in ((87,255,255),(255,255,87)) for p in row) for row in labels):
                return
            click(100,50)
            page.wait_for_timeout(125)
        raise AssertionError(('sin opciones',count,errors))
    menu(4)
    snap('meeting-explanations')
    click(130,185)
    page.wait_for_timeout(500)
    snap('meeting-choice')
    for _ in range(80):
        im=image()
        # El fondo del retrato es rojo en la esquina superior derecha del pelo.
        if im.getpixel((182,55))[0]>135 and im.getpixel((182,55))[1]<75:break
        click(100,50)
        page.wait_for_timeout(200)
    else:raise AssertionError(('sin primer plano',errors))
    snap('meeting-portrait')
    for i in range(3):
        menu(4)
        snap('meeting-round-'+str(i))
        press(str(i+1))
    for _ in range(90):
        click(100,48)
        page.wait_for_timeout(150)
        page.click('#save')
        record=page.evaluate("localStorage.getItem('isla.coast.save')").split()
        if record[1]=='23':break
    else:raise AssertionError(('sin regreso',errors))
    assert record[excuse]=='2' and record[cell+9]=='1' and record[2]=='53',record
    page.reload()
    page.wait_for_function("!document.querySelector('#load').disabled")
    page.click('#load')
    page.wait_for_timeout(600)
    assert save(53).split()==record
    snap('meeting-back')
    # LS 200 empieza al avanzar "Gobernadora Elaine Marley.". Registrar los
    # ojos en el navegador para no perder poses de 100 ms entre capturas PNG.
    def watch_echo(key):
        canvas.evaluate("""(src,[eyes,intro,echo,ink])=>{
            const buffer=document.createElement('canvas');
            buffer.width=320;
            buffer.height=200;
            const ctx=buffer.getContext('2d',{willReadFrequently:true});
            ctx.imageSmoothingEnabled=false;
            const watch=window.portrait={ready:false,poses:[],echoTime:null};
            let start;
            src.addEventListener('pointerdown',()=>{start=performance.now()}, {once:true});
            const timer=setInterval(()=>{
                ctx.drawImage(src,0,0,320,200);
                const data=ctx.getImageData(0,0,320,72).data;
                const pixel=i=>data[4*i]*65536+data[4*i+1]*256+data[4*i+2];
                const says=points=>points.every(([x,y])=>pixel(y*320+x)===ink);
                const pose=eyes.findIndex(tile=>tile.every((c,i)=>
                    pixel((56+Math.floor(i/80))*320+72+i%80)===c));
                if(start===undefined){
                    watch.ready=pose===0&&says(intro);
                    return;
                }
                if(pose>=0&&watch.poses.at(-1)!==954+pose)watch.poses.push(954+pose);
                if(says(echo)){
                    watch.echoTime=performance.now()-start;
                    clearInterval(timer);
                }
            },12);
        }""",[eyes,speech('governor'),speech(key),palette[13]])
        page.wait_for_function('window.portrait.ready',timeout=4000)
        click(100,50)
        page.wait_for_function('window.portrait.echoTime!==null',timeout=6000)
        result=page.evaluate('window.portrait')
        # 33 pasos a 30 Hz, con dos pasos de tolerancia al muestrear SDL.
        assert result['echoTime']>=1000*31/30,(key,result)
        return result['poses']

    sequences=[]
    for branch,key in enumerate(echoes):
        # LS 212, 03C0. La explicación del robo se guarda entre las pruebas
        # de espada y tesoro, justo antes de los doce campos de cocina.
        candidate=state.copy()
        candidate[-14]='1' if branch==3 else '0'
        page.evaluate("record=>localStorage.setItem('isla.coast.save',record)",' '.join(candidate)+'\n')
        page.click('#load')
        # La notificación de carga ocupa la misma franja que el diálogo durante 2400 ms.
        page.wait_for_timeout(2600)
        press('Escape')
        menu(4)
        press(str(min(branch+1,4)))
        press('Escape')
        sequences.append(watch_echo(key))
        snap('meeting-echo-'+str(branch))
        press('Escape')
        press('Escape')
        result=save(53).split()
        assert result[excuse]==str(branch) and result[3:5]==['365','131'],result
    assert [954,955,956,955,954] in sequences,sequences
    assert not errors,errors
    browser.close()
    print('OK parpadeo de Elaine, cinco excusas y regreso al vestíbulo')
