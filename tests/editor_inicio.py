"""Comprueba el editor del prólogo y de la sala 90 con copias temporales."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading

from PIL import Image
from playwright.sync_api import expect, sync_playwright

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from editor.servidor import server


def preview(page,room,text,font,ink,y):
    """Compara tinta y contorno con Screen::paragraph para líneas centradas."""
    assets=root/'assets'
    face=json.loads((assets/f'fonts/{font}.json').read_bytes())
    palette=json.loads((assets/f'palettes/{room}.json').read_bytes())
    pixels={}
    with Image.open(assets/f'fonts/{font}.png') as atlas:
        for line in text.splitlines():
            cells=[face['glyphs'][ch] for ch in line]
            left=x=160-sum(c['w'] for c in cells)//2
            for c in cells:
                for j in range(c['h']):
                    for i in range(c['w']):
                        color=atlas.getpixel((c['u']+i,c['v']+j))
                        px,py=x+c['x']+i,y+c['y']+j
                        if color and px>=left:
                            pixels[4*(320*py+px)]=list(bytes.fromhex(palette[ink if color==1 else 0]))
                x+=c['w']
            y+=face['height']
    assert len(pixels)>20
    page.wait_for_function("""samples=>{
        const c=document.querySelector('canvas')
        if(c.width!==320||c.height!==200)return false
        const rgba=c.getContext('2d').getImageData(0,0,320,200).data
        return samples.every(([i,[r,g,b]])=>
            rgba[i]===r && rgba[i+1]===g && rgba[i+2]===b && rgba[i+3]===255)
    }""",arg=list(pixels.items()))


def check_books(page,http):
    folder=http.folder
    originals={book:(folder/f'{book}.json').read_bytes() for book in ('prologo','sala90')}
    prologue=json.loads(originals['prologo'])
    cards={c['offset']:c for c in prologue['cards']}
    history=json.loads(originals['sala90'])
    fields=('font','ink','y','ticks','music','until','fastOnly')

    def api(book):
        response=page.request.get(http.origin+'/book/'+book)
        assert response.ok
        data=response.json()
        if book=='prologo':
            assert data['lines']=={key:c['variants'] for key,c in cards.items()}
            assert data['prologue']=={key:{f:c[f] for f in fields} for key,c in cards.items()}
        else:
            assert data['lines']=={k:v for k,v in history.items() if k!='spaces'}
            assert data['spacings']==[len(text) for text in history['spaces']]
        return data

    def reject(book,key,pages):
        data=dict(book=book,key=key,pages=pages,revision=before[book]['revision'])
        response=page.request.post(http.origin+'/save',headers={'Origin':http.origin},data=data)
        assert response.status==400,(book,key,pages,response.status)
        assert (folder/f'{book}.json').read_bytes()==originals[book]

    before={book:api(book) for book in originals}
    variants=cards['02C3']['variants']
    reject('prologo','02C3',variants[:-1])
    reject('prologo','02C3',variants+['Otra variante'])
    for bad in ('A\nB\nC\nD','W'*200,'Texto 🐒'):
        reject('prologo','02C3',[bad,*variants[1:]])
    reject('sala90','spaces',['Cambio']*len(history['spaces']))
    reject('sala90','greetings',history['greetings'][:-1])
    reject('sala90','variants',history['variants']+['Otra'])
    for bad in ('Faltan cifras','XXXX al principio','XXXX XXXX','Saludo\nXXXX','W'*40+'XXXX'):
        reject('sala90','prompt',[bad])
    reject('sala90','reply',['Sin marcador'])
    reject('sala90','reply',['Dos {spaces} {spaces}'])
    reject('sala90','enter',['Primera\nSegunda'])

    def select(book,key):
        if page.input_value('#book')!=book:
            page.select_option('#book',book)
        expect(page.locator('#path')).to_contain_text(book+'.json')
        page.locator('#list').get_by_text(key,exact=True).click()
        expect(page.locator('#scene')).to_have_value('0010' if book=='prologo' else '0090')
        expect(page.locator('#add')).to_be_disabled()
        expect(page.locator('#pages button:enabled')).to_have_count(0)
        expect(page.locator('#save')).to_be_disabled()
        texts=cards[key]['variants'] if book=='prologo' else history[key]
        expect(page.locator('#pages textarea')).to_have_count(len(texts))
        for i,text in enumerate(texts):
            expect(page.locator(f'#p{i}')).to_have_value(text)

    def save(book):
        with page.expect_response('**/save') as saved:
            page.click('#save')
        assert saved.value.ok,saved.value.text()
        expect(page.locator('#status')).to_contain_text('Guardado.')
        expected=prologue if book=='prologo' else history
        assert json.loads((folder/f'{book}.json').read_bytes())==expected
        assert api(book)['revision']==saved.value.json()['revision']

    page.goto(http.origin)
    page.wait_for_selector('#p0')
    select('prologo','02C3')
    variants[1]='Una isla\nUn viaje'
    page.fill('#p1',variants[1])
    preview(page,'0010',variants[1],4,13,150)
    save('prologo')
    select('prologo','01A4')
    small=cards['01A4']['variants']
    small[0]='Una historia'
    page.fill('#p0',small[0])
    preview(page,'0010',small[0],2,5,150)
    save('prologo')
    select('sala90','prompt')
    expect(page.locator('#list .key')).to_have_count(len(history)-1)
    expect(page.locator('#list').get_by_text('spaces',exact=True)).to_have_count(0)
    for bad in ('Tu clave XXX','Tu clave XXXXX','W'*60+' XXXX'):
        page.fill('#p0',bad)
        expect(page.locator('#save')).to_be_disabled()
    history['prompt'][0]='Tu clave XXXX'
    page.fill('#p0',history['prompt'][0])
    preview(page,'0090','Tu clave 1234',4,3,140)
    save('sala90')
    select('sala90','reply')
    page.fill('#p0','Sin marcador')
    expect(page.locator('#save')).to_be_disabled()
    history['reply'][0]='Escribe {spaces} ahora'
    page.fill('#p0',history['reply'][0])
    page.wait_for_timeout(80)
    sample=page.locator('canvas').evaluate('(c)=>c.toDataURL()')
    page.select_option('#spacing',value='10')
    assert page.locator('canvas').evaluate('(c)=>c.toDataURL()')!=sample
    expect(page.locator('#p0')).to_have_value(history['reply'][0])
    save('sala90')
    page.reload()
    page.wait_for_selector('#p0')
    for book,key in [('prologo','02C3'),('prologo','01A4'),('sala90','prompt'),('sala90','reply')]:
        select(book,key)
    for book,raw in originals.items():
        backup=http.backups/f"{book}-{before[book]['revision']}.json"
        assert backup.read_bytes()==raw
    return cards,history


def check_generated(temp,cards,history):
    subprocess.run([sys.executable,'-B','tools/recursos.py','recursos.hpp'],cwd=temp,check=True)
    output=(temp/'recursos.hpp').read_text('utf8')
    def literals(lines):
        return '{'+','.join('U'+json.dumps(text,ensure_ascii=False) for text in lines)+'}'
    for offset in ('01A4','02C3'):
        c=cards[offset]
        timing=','.join(str(c[f]) for f in ('font','ink','y','ticks','music','until'))
        assert '{'+literals(c['variants'])+','+timing+'},' in output
    for key in ('prompt','reply','spaces'):
        assert '{"'+key+'",'+literals(history[key])+'},' in output


with tempfile.TemporaryDirectory() as name,sync_playwright() as pw:
    temp=Path(name)
    for folder in ('assets','game'):
        shutil.copytree(root/folder,temp/folder)
    (temp/'tools').mkdir()
    for module in ('ramas.py','recursos.py','validar_inicio.py'):
        shutil.copyfile(root/'tools'/module,temp/'tools'/module)
    with server(0,temp/'game/dialogues',temp/'copias') as http:
        thread=threading.Thread(target=http.serve_forever)
        thread.start()
        try:
            browser=pw.chromium.launch()
            page=browser.new_page(viewport={'width':1220,'height':870})
            page.set_default_timeout(6000)
            errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            cards,history=check_books(page,http)
            assert not errors,errors
            browser.close()
        finally:
            http.shutdown()
            thread.join()
    check_generated(temp,cards,history)
    print('OK prólogo y sala 90, metadatos, marcadores, vistas previas y recursos.hpp')
