"""Edita la respuesta del bar en una copia y revisa sus dos páginas en recursos.hpp."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading

from playwright.sync_api import expect, sync_playwright

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from editor.servidor import server


def select_response(page):
    page.wait_for_selector('#p0')
    page.select_option('#book','respuestas')
    page.locator('#list').get_by_text('barSleep',exact=True).click()
    expect(page.locator('#key')).to_have_text('barSleep')
    expect(page.locator('#scene')).to_have_value('0028')
    page.wait_for_function("back.complete && back.naturalWidth>=320 && back.src.endsWith('/0028.png')")


with tempfile.TemporaryDirectory() as name:
    temp=Path(name)
    for folder in ('assets','game'):
        shutil.copytree(root/folder,temp/folder)
    (temp/'tools').mkdir()
    for module in ('ramas.py','recursos.py','validar_inicio.py'):
        shutil.copyfile(root/'tools'/module,temp/'tools'/module)

    book=temp/'game/dialogues/respuestas.json'
    original=book.read_bytes()
    expected=json.loads(original)
    pages=['¡Está dormido!', 'Será mejor que lo deje descansar.']
    with server(0,book.parent,temp/'copias') as http,sync_playwright() as pw:
        thread=threading.Thread(target=http.serve_forever)
        thread.start()
        try:
            browser=pw.chromium.launch()
            page=browser.new_page(viewport={'width':1220,'height':870})
            errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(http.origin)
            select_response(page)
            expect(page.locator('#p0')).to_have_value(expected['barSleep'][0])
            page.fill('#p0',pages[0])
            if len(expected['barSleep'])==1:
                page.click('#add')
                expect(page.locator('#save')).to_be_disabled()
            page.fill('#p1',pages[1])
            with page.expect_response('**/save') as saved:
                page.click('#save')
            assert saved.value.ok,saved.value.text()
            expect(page.locator('#status')).to_contain_text('Guardado.')
            expected['barSleep']=pages
            assert json.loads(book.read_bytes())==expected
            assert next(http.backups.glob('respuestas-*.json')).read_bytes()==original

            page.reload()
            select_response(page)
            expect(page.locator('#pages textarea')).to_have_count(2)
            for i,text in enumerate(pages):
                expect(page.locator(f'#p{i}')).to_have_value(text)
            expect(page.locator('#save')).to_be_disabled()
            revision=page.request.get(http.origin+'/book/respuestas').json()['revision']
            for key,marker in [('streetSquawk','{graznido}'),('coinsMany','{saldo}'),('coinsOne',None)]:
                page.locator('#list').get_by_text(key,exact=True).click()
                expect(page.locator('#add')).to_be_disabled()
                text=expected[key][0]
                invalid=[[text,text]]
                if marker:
                    invalid.append([text.replace(marker,'')])
                    page.fill('#p0',invalid[-1][0])
                    expect(page.locator('#save')).to_be_disabled()
                    page.fill('#p0',text)
                for bad in invalid:
                    request=dict(book='respuestas',key=key,pages=bad,revision=revision)
                    response=page.request.post(http.origin+'/save',headers={'Origin':http.origin},data=request)
                    assert response.status==400,(key,response.status)
            assert json.loads(book.read_bytes())==expected
            assert not errors,errors
            browser.close()
        finally:
            http.shutdown()
            thread.join()

    subprocess.run([sys.executable,'-B','tools/recursos.py','recursos.hpp'],cwd=temp,check=True)
    output=(temp/'recursos.hpp').read_text('utf8')
    replies=output.split('namespace replies {',1)[1].split('};}',1)[0]
    literals=','.join('U'+json.dumps(text,ensure_ascii=False) for text in pages)
    assert '{"barSleep",{'+literals+'}},' in replies
    print('OK barSleep, fondo 0028 y dos páginas en el editor y en recursos.hpp')
