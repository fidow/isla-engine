"""Comprueba en una copia el editor de Herman y las páginas de limpieza protegidas."""
import json
from pathlib import Path
import shutil
import sys
import tempfile
import threading

from playwright.sync_api import expect, sync_playwright

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from editor.servidor import server


def check_herman(page,http,book):
    original=book.read_bytes()
    expected=json.loads(original)
    protected=[key for key,lines in expected.items() if lines==[' ']]
    assert len(expected)==108 and len(protected)==11 and 'herman0010' in protected

    def scene(room):
        expect(page.locator('#scene')).to_have_value(room)
        page.wait_for_function("room=>back.complete && back.naturalWidth>0 && back.src.endsWith('/'+room+'.png')",arg=room)

    def open_book():
        page.wait_for_selector('#p0')
        page.select_option('#book','herman')
        expect(page.locator('#key')).to_have_text('herman0050')
        scene('0011')
        assert set(page.locator('#list .key').all_text_contents())==set(expected)

    def choose(key):
        page.locator('#list').get_by_text(key,exact=True).click()
        expect(page.locator('#key')).to_have_text(key)
        expect(page.locator('#add')).to_be_disabled()
        expect(page.locator('#pages button:enabled')).to_have_count(0)
        expect(page.locator('#save')).to_be_disabled()
        expect(page.locator('#pages textarea')).to_have_count(len(expected[key]))
        for i,text in enumerate(expected[key]):
            expect(page.locator(f'#p{i}')).to_have_value(text)

    def reject(key,pages):
        request=dict(book='herman',key=key,pages=pages,revision=revision)
        response=page.request.post(http.origin+'/save',headers={'Origin':http.origin},data=request)
        assert response.status==400,(key,pages,response.status)

    page.goto(http.origin)
    open_book()
    revision=page.request.get(http.origin+'/book/herman').json()['revision']
    for key in protected:
        choose(key)
        expect(page.locator('#p0')).to_have_js_property('readOnly',True)
        reject(key,['Texto en lugar del borrado'])
    key='herman0073'
    reject(key,['Falta una página.'])
    reject(key,[*expected[key],'Sobra una página.'])
    assert book.read_bytes()==original

    for cue,room in [('herman00D7','0040'),('herman0155','0012'),
                     ('herman0486','0080'),('herman025B','0020')]:
        choose(cue)
        scene(room)
    page.select_option('#scene','0038')
    scene('0038')
    expect(page.locator('#save')).to_be_disabled()

    choose(key)
    pages=['¡Veinte años viendo lo mismo!', 'Y todavía encuentro algo nuevo.']
    for i,text in enumerate(pages):
        expect(page.locator(f'#p{i}')).to_be_editable()
        page.fill(f'#p{i}',text)
    with page.expect_response('**/save') as saved:
        page.click('#save')
    assert saved.value.ok,saved.value.text()
    expect(page.locator('#status')).to_contain_text('Guardado.')
    expected[key]=pages
    assert json.loads(book.read_bytes())==expected
    assert next(http.backups.glob('herman-*.json')).read_bytes()==original
    page.reload()
    open_book()
    choose(key)
    choose('herman0010')
    expect(page.locator('#p0')).to_have_js_property('readOnly',True)


with tempfile.TemporaryDirectory() as name,sync_playwright() as pw:
    temp=Path(name)
    folder=temp/'game/dialogues'
    folder.mkdir(parents=True)
    for file in ('herman.json','taberna.json'):
        shutil.copyfile(root/'game/dialogues'/file,folder/file)
    with server(0,folder,temp/'copias') as http:
        thread=threading.Thread(target=http.serve_forever)
        thread.start()
        try:
            browser=pw.chromium.launch()
            page=browser.new_page(viewport={'width':1220,'height':870})
            errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.set_default_timeout(6000)
            check_herman(page,http,folder/'herman.json')
            assert not errors,errors
            browser.close()
        finally:
            http.shutdown()
            thread.join()
    print('OK Herman, 108 entradas, 11 limpiezas protegidas, fondos y edición de dos páginas')
