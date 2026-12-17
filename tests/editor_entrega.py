"""Guarda, valida y retira una entrega en una conversación de una sala temporal."""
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


def exercise(page,origin,temp):
    headers={'Origin':origin}
    revision=page.request.get(origin+'/room/0038').json()['revision']
    create=page.request.post(origin+'/create-room',headers=headers,
        data=dict(room='0038',revision=revision,title='Mirador con entrega'))
    assert create.ok,create.text()
    number=create.json()['id']
    target=temp/'game/rooms'/f'{number}.json'
    page.goto(origin+'/animaciones')
    save=page.locator('#saveActors')
    error=page.locator('#talkError')
    row=page.locator('#actorChoices .talkPair')
    give=row.locator('.give')

    def suit(key):
        page.wait_for_selector('#animationEditor:not([inert])')
        page.select_option('#costume',key)
        expect(page.locator('#path')).to_contain_text(key+'.json')
        page.select_option('#action','9')

    def open_room():
        if not page.locator('#placements').evaluate('d=>d.open'):
            page.click('#placements summary')
        page.select_option('#actorRoom',number)
        expect(page.locator('#composition:not([inert]) #scene')).to_be_visible()

    def persist(choice):
        with page.expect_response('**/save-actors') as response:
            save.click()
        assert response.value.ok,response.value.text()
        actor=json.loads(target.read_bytes())['actors'][0]
        assert actor['costume']=='0001' and actor['dialogue']['choices']==[choice],actor
        page.reload()
        open_room()
        for field in ('question','answer','give'):
            expect(row.locator('.'+field)).to_have_value(choice.get(field,''))
        expect(row.locator('.ruleChange')).to_have_value(choice.get('rule',{}).get('change',''))
        expect(save).to_be_disabled()

    suit('0075')
    open_room()
    page.click('#addActor')
    page.check('#actorTalk')
    page.fill('#actorName','Inés')
    page.fill('#actorGreeting','Hola.')
    page.click('#addChoice')
    choice=dict(question='¿Quieres esta llave?',answer='Gracias.',give='llave_1')
    for field,text in choice.items():
        row.locator('.'+field).fill(text)
    expect(save).to_be_disabled()
    expect(error).to_contain_text('40 y 41')
    suit('0001')
    page.click('#replaceActor')
    expect(give).to_have_value(choice['give'])
    expect(save).to_be_enabled()
    invalid=('3llaves','Llave','con espacio','a'*25)
    for value in invalid:
        give.fill(value)
        expect(save).to_be_disabled()
        expect(error).not_to_be_empty()
    give.fill(choice['give'])
    persist(choice)
    expect(page.locator('#choiceRuleNames option[value="llave_1"]')).to_have_count(1)
    row.locator('.ruleEnabled').check()
    row.locator('.ruleChange').fill(choice['give'])
    expect(save).to_be_disabled()
    expect(error).to_contain_text('llave_1')
    row.locator('.ruleChange').fill('abierta')
    choice['rule']=dict(required='',expected=True,change='abierta',value=True)
    persist(choice)

    # Las mismas restricciones deben aplicarse al guardar sin pasar por la interfaz.
    raw=target.read_bytes()
    revision=page.request.get(origin+'/room/'+number).json()['revision']
    for key,value in [('0075','llave_1')]+[('0001',v) for v in (*invalid,None,False,'','abierta')]:
        actors=json.loads(raw)['actors']
        actors[0]['costume']=key
        actors[0]['dialogue']['choices'][0]['give']=value
        result=page.request.post(origin+'/save-actors',headers=headers,
            data=dict(room=number,revision=revision,actors=actors))
        assert result.status==400,(key,value,result.text())
        assert target.read_bytes()==raw

    give.fill('')
    del choice['give']
    persist(choice)


with tempfile.TemporaryDirectory() as name,sync_playwright() as pw:
    temp=Path(name)
    for folder in ('assets','game'):
        shutil.copytree(root/folder,temp/folder)
    with server(0,temp/'game/dialogues',temp/'copies') as http:
        thread=threading.Thread(target=http.serve_forever,daemon=True)
        thread.start()
        browser=pw.chromium.launch()
        try:
            page=browser.new_page()
            page.set_default_timeout(8000)
            errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            exercise(page,http.origin,temp)
            assert not errors,errors
            print('OK entrega, traje, validación de reglas, persistencia y retirada')
        finally:
            browser.close()
            http.shutdown()
            thread.join()
