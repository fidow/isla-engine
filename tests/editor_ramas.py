"""Edición y compilación del favor en un directorio temporal."""
import copy,json,shutil,sys,tempfile,threading,subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from editor.servidor import server
from ramas import validate,GraphError

def rejected(graph,book,update,expected):
    test=copy.deepcopy(graph)
    update(test)
    try:validate(test,book)
    except GraphError as e:
        assert expected in str(e),e
    else:raise AssertionError(expected)

with tempfile.TemporaryDirectory() as name,sync_playwright() as pw:
    temp=Path(name)
    for folder in ('game','assets'):
        shutil.copytree(root/folder,temp/folder)
    (temp/'tools').mkdir()
    for module in ('ramas.py','recursos.py','validar_inicio.py'):
        shutil.copyfile(root/'tools'/module,temp/'tools'/module)
    folder=temp/'game/dialogues'
    path=folder/'favor.json'
    old=path.read_bytes()
    book=json.loads((folder/'playa.json').read_bytes())
    graph=json.loads(old)
    assert validate(graph,book)['branches']==28
    rejected(graph,book,lambda g:g['Inicio'][0].update(next='Inicio'),'indefinidamente')
    rejected(graph,book,lambda g:g['Pócima'][0].update(mark=32),'incompatibles')
    rejected(graph,book,lambda g:g['Petición'][1].update(require=0),'5 opciones')
    rejected(graph,book,lambda g:g['Inicio'][1].update(require=32),'inaccesible')
    rejected(graph,book,lambda g:g['Inicio'][0].update(require=1),'promesa')
    with server(0,folder,temp/'backups') as http:
        threading.Thread(target=http.serve_forever,daemon=True).start()
        browser=pw.chromium.launch()
        page=browser.new_page(viewport={'width':1200,'height':810})
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.set_default_timeout(10000)
        page.goto(http.origin)
        page.click('a[href="/ramas"]')
        page.wait_for_selector('#choices button')
        assert page.is_hidden('#removeTopic')
        page.click('#check')
        page.wait_for_selector('#feedback:has-text("28 ramas")')
        page.click('#choices button')
        assert 'manejar un barco' in page.inner_text('#choices')
        page.check('#lost')
        page.click('#choices button')
        assert 'Necesito un barco' in page.inner_text('#choices')
        page.locator('#choices button').nth(2).click()
        page.locator('#choices button').last.click()
        page.click('#choices button')
        page.click('#choices button')
        assert 'Quiero dinero' not in page.inner_text('#choices')
        page.click('#restart')
        page.fill('#name','Puerto')
        page.click('#create')
        page.fill('#label','Volvamos a la pregunta')
        page.fill('#replies textarea','De acuerdo.')
        page.select_option('#next','Petición')
        page.click('#save')
        page.wait_for_selector('#feedback:has-text("inaccesible")')
        assert path.read_bytes()==old
        page.select_option('#topic','Inicio')
        page.click('#add')
        page.fill('#label','¿Hay algún puerto?')
        page.fill('#replies textarea','En la otra costa.')
        page.select_option('#next','Puerto')
        page.click('#up')
        assert page.locator('#options button').nth(1).get_attribute('class')=='active'
        page.click('#down')
        page.click('#settings summary')
        page.get_by_label('Condición de Barco perdido',exact=True).select_option('require')
        page.get_by_label('Recordar Dinero',exact=True).check()
        assert page.locator('#choices button').count()==3
        page.uncheck('#lost')
        assert page.locator('#choices button').count()==2
        page.check('#lost')
        page.locator('#choices button').last.click()
        assert 'En la otra costa.' in page.inner_text('#speech')
        page.click('#choices button')
        assert 'Quiero dinero' not in page.inner_text('#choices')
        page.keyboard.press('Control+s')
        page.wait_for_selector('#feedback:has-text("Guardado")')
        assert next((temp/'backups').glob('favor-*.json')).read_bytes()==old
        page.reload()
        page.wait_for_selector('#choices button')
        page.select_option('#topic','Puerto')
        assert page.input_value('#label')=='Volvamos a la pregunta'
        page.set_viewport_size({'width':375,'height':760})
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.fill('#label','Otra frase')
        path.write_bytes(path.read_bytes()+b' ')
        page.click('#save')
        page.wait_for_selector('#feedback:has-text("archivo cambió")')
        assert not errors,errors
        browser.close()
        http.shutdown()
    subprocess.run([sys.executable,'tools/recursos.py','recursos.hpp'],cwd=temp,check=True)
    header=(temp/'recursos.hpp').read_text('utf8')
    assert '{U"¿Hay algún puerto?",8,256,0,2,{{5,U"En la otra costa."}}}' in header
    assert '{U"Volvamos a la pregunta",1,0,0,0,' in header
    print('OK creación, condiciones, memoria, vista móvil, copia, conflicto y C++')
