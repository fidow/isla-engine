"""Crea dos capas y edita la posición y la conversación de un actor en una sala temporal."""
import json
from pathlib import Path
import shutil
import sys
import tempfile
import threading

from PIL import Image
from playwright.sync_api import expect, sync_playwright

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from editor.servidor import server

def send(page,button,path):
    with page.expect_response('**/'+path) as saved:
        page.click(button)
    assert saved.value.ok,saved.value.text()
    page.wait_for_selector('#animationEditor:not([inert])')

def costume(page,action):
    page.wait_for_selector('#animationEditor:not([inert])')
    page.select_option('#costume','0075')
    expect(page.locator('#path')).to_contain_text('0075.json')
    page.select_option('#action',action)
    page.select_option('#layer','0')
    page.locator('#timeline button').first.click()

def create_track(page,layer):
    page.click('#newTrack')
    page.fill('#pose','40')
    page.select_option('#facing','1')
    page.select_option('#newLayer',layer)
    send(page,'#createTrack','create-track')
    expect(page.locator('#trackDialog')).to_be_hidden()
    expect(page.locator('#action')).to_have_value('161')
    expect(page.locator('#layer')).to_have_value(layer)
    expect(page.locator('#timeline button')).to_have_count(1)

def open_room(page,number):
    if not page.locator('#placements').evaluate('d=>d.open'):
        page.click('#placements summary')
    page.select_option('#actorRoom',number)
    scene=page.locator('#scene')
    expect(scene).to_be_visible()
    page.wait_for_function("""()=>{const c=document.querySelector('#scene');
        return c.width===320 && c.height===144 && c.getContext('2d').getImageData(10,10,1,1).data[3]===255;
    }""")
    return scene

def check_dialogue(page,dialogue):
    expect(page.locator('#actorTalk')).to_be_checked()
    expect(page.locator('#actorName')).to_have_value(dialogue['name'])
    expect(page.locator('#actorGreeting')).to_have_value(dialogue['greeting'])
    for field in ('question','answer'):
        inputs=page.locator('#actorChoices .'+field)
        expect(inputs).to_have_count(len(dialogue['choices']))
        for i,choice in enumerate(dialogue['choices']):
            expect(inputs.nth(i)).to_have_value(choice[field])
    for i,choice in enumerate(dialogue['choices']):
        row=page.locator('#actorChoices .talkPair').nth(i)
        for field in ('topic','nextTopic'):
            expect(row.locator('.'+field)).to_have_value(choice.get(field,''))
        if 'rule' not in choice:
            expect(row.locator('.ruleEnabled')).not_to_be_checked()
            continue
        expect(row.locator('.ruleEnabled')).to_be_checked()
        for field,value in choice['rule'].items():
            if field=='extra':continue
            expected=str(value).lower() if isinstance(value,bool) else value
            expect(row.locator('.rule'+field.capitalize())).to_have_value(expected)
        conditions=choice['rule'].get('extra',[])
        extras=row.locator('.extraCondition')
        expect(extras).to_have_count(len(conditions))
        if conditions:expect(row.locator('.ruleMode')).to_be_visible()
        else:expect(row.locator('.ruleMode')).to_be_hidden()
        for j,condition in enumerate(conditions):
            expect(extras.nth(j).locator('.extraRequired')).to_have_value(condition['required'])
            expect(extras.nth(j).locator('.extraExpected')).to_have_value(str(condition['expected']).lower())

def compound_rule(page,dialogue):
    row=page.locator('#actorChoices .talkPair').last
    add=row.locator('.addCondition')
    extras=row.locator('.extraCondition')
    save=page.locator('#saveActors')
    conditions=[]
    for i in range(7):
        add.click()
        expect(save).to_be_disabled()
        field=extras.last.locator('.extraRequired')
        if i==1:
            for name in ('llave','marca_0','no vale'):
                field.fill(name)
                expect(save).to_be_disabled()
                expect(page.locator('#talkError')).not_to_be_empty()
        name=f'marca_{i}'
        field.fill(name)
        expected=i%2==0
        extras.last.locator('.extraExpected').select_option(str(expected).lower())
        conditions.append(dict(required=name,expected=expected))
        expect(save).to_be_enabled()
    expect(add).to_be_disabled()
    row.locator('.ruleMode').select_option('all')
    row.locator('.ruleRequired').fill('')
    expect(save).to_be_disabled()
    row.locator('.ruleRequired').fill('llave')
    row.locator('.ruleExpected').select_option('false')
    dialogue['choices'][-1]['rule'].update(mode='all',extra=conditions)
    check_dialogue(page,dialogue)

def reject_invalid_choices(page,origin,target):
    raw=target.read_bytes()
    revision=page.request.get(origin+'/room/'+target.stem).json()['revision']
    actors=json.loads(raw)['actors']
    dialogue=actors[0]['dialogue']
    choices=dialogue['choices']
    choice=choices[-1]
    rule=choice['rule']
    def reject(invalid):
        dialogue['choices']=invalid
        result=page.request.post(origin+'/save-actors',headers={'Origin':origin},
            data=dict(room=target.stem,revision=revision,actors=actors))
        assert result.status==400,(invalid,result.text())
        assert target.read_bytes()==raw
    for invalid in (None,{},dict(rule,extra='x'),dict(rule,required='Llave'),
                    dict(rule,change='a'*25),dict(rule,change='abierta-1'),
                    dict(rule,expected=1),dict(rule,value='false'),
                    dict(rule,required='',expected=False),dict(rule,change='',value=False),
                    dict(required='',expected=True,change='',value=True)):
        reject([*choices[:-1],dict(choice,rule=invalid)])
    extra=dict(required='mapa',expected=False)
    for fields in (dict(mode='all'),dict(extra=[extra]),dict(mode='none',extra=[extra]),
                   dict(mode='any',extra=[]),dict(mode='all',extra=[None]),
                   dict(mode='any',extra=[dict(extra,required='llave')]),
                   dict(mode='all',extra=[extra,dict(extra,expected=True)]),
                   dict(mode='all',extra=[dict(extra,expected=0)]),
                   dict(mode='any',extra=[dict(extra,required='')]),
                   dict(mode='all',extra=[dict(extra,value=True)]),
                   dict(mode='any',extra=[extra],required='',expected=True),
                   dict(mode='all',extra=[dict(extra,required=f'n{i}') for i in range(8)])):
        reject([*choices[:-1],dict(choice,rule=dict(rule,**fields))])
    base=dict(question='¿Algo más?',answer='Nada más.')
    for fields in (dict(topic='fin'),dict(topic='Sin espacio'),dict(topic='a'*25),
                   dict(nextTopic='perdido'),dict(nextTopic=5),dict(topic='isla',nextTopic='isla')):
        reject([base,dict(base,**fields)])
    reject([dict(base,topic='mar')])
    reject([dict(base,question=f'Pregunta {i}') for i in range(25)])

def check_topics(page,dialogue):
    choices=dialogue['choices']
    rows=page.locator('#actorChoices .talkPair')
    expect(rows.first.locator('.moveUp')).to_be_disabled()
    expect(rows.last.locator('.moveDown')).to_be_disabled()
    # La última pregunta usa una regla. Al moverla deben viajar también el tema y el destino.
    rows.last.locator('.moveUp').click()
    choices[-2],choices[-1]=choices[-1],choices[-2]
    check_dialogue(page,dialogue)
    rows.nth(-2).locator('.moveDown').click()
    choices[-2],choices[-1]=choices[-1],choices[-2]
    for field,value,restore in (('topic','fin','velero'),('nextTopic','desconocido','fin')):
        rows.last.locator('.'+field).fill(value)
        expect(page.locator('#saveActors')).to_be_disabled()
        expect(page.locator('#talkError')).not_to_be_empty()
        rows.last.locator('.'+field).fill(restore)
    rows.first.locator('.nextTopic').fill('')
    expect(page.locator('#saveActors')).to_be_disabled()  # Tema velero inaccesible.
    rows.first.locator('.nextTopic').fill('velero')
    expect(page.locator('#saveActors')).to_be_enabled()

def position(page,x,y):
    expect(page.locator('#actorX')).to_have_value(str(x))
    expect(page.locator('#actorY')).to_have_value(str(y))
    # La capa 1 conserva la celda 7 en ambos pasos. La capa 2 cubre la cabeza.
    page.wait_for_function("""({x,y,points})=>{
        const c=document.querySelector('#scene'),ctx=c.getContext('2d');
        const bytes=ctx.getImageData(0,0,c.width,c.height).data;
        const matches=points.filter(([u,v,r,g,b])=>{
            const i=4*((y+v)*c.width+x+u);
            return bytes[i]===r && bytes[i+1]===g && bytes[i+2]===b;
        });
        return matches.length>=points.length*.90;
    }""",arg={'x':x,'y':y,'points':points})

with tempfile.TemporaryDirectory() as name,sync_playwright() as pw:
    temp=Path(name)
    for folder in ('assets','game'):
        shutil.copytree(root/folder,temp/folder)
    rooms=temp/'game/rooms'
    source=rooms/'0038.json'
    old=source.read_bytes()
    suit=temp/'assets/animations/0075.json'
    original=json.loads(suit.read_bytes())
    assert '161' not in original['actions']
    cell=original['frames'][7]
    points=[]
    with Image.open(temp/'assets/sprites/0075.png') as image:
        sheet=image.convert('RGBA')
        for j in range(cell['h']):
            for i in range(cell['w']):
                r,g,b,a=sheet.getpixel((cell['u']+i,cell['v']+j))
                dx,dy=cell['x']+i,cell['y']+j
                if a==255 and -30<=dy<-10:points.append([dx,dy,r,g,b])
    assert len(points)>100

    with server(0,temp/'game/dialogues',temp/'copies') as http:
        thread=threading.Thread(target=http.serve_forever,daemon=True)
        thread.start()
        browser=pw.chromium.launch()
        errors=[]
        def editor(mobile=False):
            page=browser.new_page(viewport={'width':390,'height':844} if mobile else
                                  {'width':1280,'height':900},is_mobile=mobile,has_touch=mobile)
            page.set_default_timeout(8000)
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.on('response',lambda r:errors.append((r.status,r.url)) if r.status>=400 else None)
            return page
        try:
            page=editor()
            revision=page.request.get(http.origin+'/room/0038').json()['revision']
            result=page.request.post(http.origin+'/create-room',headers={'Origin':http.origin},
                                     data={'room':'0038','revision':revision,'title':'Mirador con visitante'})
            assert result.ok,result.text()
            number=result.json()['id']
            target=rooms/f'{number}.json'
            def actors():return json.loads(target.read_bytes()).get('actors',[])
            assert not actors()

            page.goto(http.origin+'/animaciones')
            costume(page,'9')
            expect(page.locator('#timeline button')).to_have_count(6)
            create_track(page,'0')
            assert json.loads(suit.read_bytes())['actions']['161']['0']['frames']==[7]
            page.click('#duplicate')
            page.click('#cells button[data-frame="12"]')
            send(page,'#save','save-animation')
            page.locator('#timeline button').first.click()
            create_track(page,'1')
            updated=json.loads(suit.read_bytes())
            assert updated['actions'].pop('161')=={
                '0':{'loop':True,'frames':[7,12]},'1':{'loop':True,'frames':[7]}}
            assert updated==original

            scene=open_room(page,number)
            empty=scene.evaluate('c=>c.toDataURL()')
            page.click('#addActor')
            page.fill('#actorX','160')
            page.fill('#actorY','120')
            position(page,160,120)
            assert not actors()
            send(page,'#saveActors','save-actors')
            actor={'costume':'0075','action':'161','x':160,'y':120}
            assert actors()==[actor]

            scene.scroll_into_view_if_needed()
            box=scene.bounding_box()
            def point(x,y):
                return box['x']+(x+.25)*box['width']/320,box['y']+(y+.25)*box['height']/144
            page.mouse.move(*point(160,120))
            page.mouse.down()
            page.mouse.move(*point(194,106),steps=8)
            page.mouse.up()
            position(page,194,106)
            assert actors()==[actor]
            send(page,'#saveActors','save-actors')
            actor.update(x=194,y=106)
            assert actors()==[actor]

            dialogue={'name':'Inés','greeting':'¡Bienvenido al mirador!','choices':[
                {'question':'¿Qué ves?','answer':'Un velero.','nextTopic':'velero'},
                {'question':'¿Adónde va?','answer':'Hacia el oeste.'},
                {'question':'¿Hace viento?','answer':'Una brisa suave.'},
                {'question':'¿Qué hora es?','answer':'Medianoche.'},
                {'question':'Hasta pronto.','answer':'Adiós.','nextTopic':'fin'},
                {'question':'Hablemos de otra cosa.','answer':'Claro.','topic':'velero','nextTopic':'inicio'},
                {'question':'¿Volverá?','answer':'Quizá mañana.','topic':'velero','nextTopic':'fin'}]}
            expect(page.locator('#actorTalk')).not_to_be_checked()
            page.check('#actorTalk')
            expect(page.locator('#saveActors')).to_be_disabled()
            page.fill('#actorName',dialogue['name'])
            page.fill('#actorGreeting',dialogue['greeting'])
            for choice in dialogue['choices']:
                page.click('#addChoice')
                expect(page.locator('#saveActors')).to_be_disabled()
                for field,value in choice.items():
                    page.locator('#actorChoices .'+field).last.fill(value)
            expect(page.locator('#addChoice')).to_be_enabled()
            row=page.locator('#actorChoices .talkPair').last
            row.locator('.ruleEnabled').check()
            expect(page.locator('#saveActors')).to_be_disabled()
            expect(row.locator('.ruleExpected')).to_be_disabled()
            expect(row.locator('.ruleValue')).to_be_disabled()
            row.locator('.ruleRequired').fill('2llaves')
            expect(page.locator('#saveActors')).to_be_disabled()
            row.locator('.ruleRequired').fill('llave')
            row.locator('.ruleChange').fill('con espacio')
            expect(page.locator('#saveActors')).to_be_disabled()
            row.locator('.ruleChange').fill('abierta')
            row.locator('.ruleExpected').select_option('false')
            row.locator('.ruleValue').select_option('false')
            dialogue['choices'][-1]['rule']=dict(required='llave',expected=False,change='abierta',value=False)
            check_topics(page,dialogue)
            assert actors()==[actor]
            send(page,'#saveActors','save-actors')
            assert actors()==[dict(actor,dialogue=dialogue)]
            reject_invalid_choices(page,http.origin,target)
            compound_rule(page,dialogue)
            check_topics(page,dialogue)
            send(page,'#saveActors','save-actors')
            assert actors()==[dict(actor,dialogue=dialogue)]
            for _ in range(24-len(dialogue['choices'])):
                page.click('#addChoice')
            expect(page.locator('#actorChoices .talkPair')).to_have_count(24)
            expect(page.locator('#addChoice')).to_be_disabled()
            page.click('#resetActors')

            page.reload()
            costume(page,'161')
            expect(page.locator('#timeline button')).to_have_count(2)
            page.select_option('#layer','1')
            expect(page.locator('#timeline button')).to_have_count(1)
            scene=open_room(page,number)
            position(page,194,106)
            check_dialogue(page,dialogue)
            page.locator('#actorChoices .answer').first.fill('   ')
            expect(page.locator('#saveActors')).to_be_disabled()
            page.click('#resetActors')
            check_dialogue(page,dialogue)
            row=page.locator('#actorChoices .talkPair').last
            row.locator('.ruleMode').select_option('any')
            rule=dialogue['choices'][-1]['rule']
            rule['mode']='any'
            for _ in range(5):
                row.locator('.extraCondition .removeCondition').nth(1).click()
                rule['extra'].pop(1)
            row.locator('.extraCondition .extraExpected').last.select_option('false')
            rule['extra'][-1]['expected']=False
            page.locator('#actorChoices .removeChoice').nth(1).click()
            page.locator('#actorChoices .answer').first.fill('Una goleta.')
            dialogue['choices'].pop(1)
            dialogue['choices'][0]['answer']='Una goleta.'
            send(page,'#saveActors','save-actors')
            assert actors()==[dict(actor,dialogue=dialogue)]

            mobile=editor(True)
            mobile.goto(http.origin+'/animaciones')
            costume(mobile,'161')
            small=open_room(mobile,number)
            position(mobile,194,106)
            check_dialogue(mobile,dialogue)
            assert mobile.evaluate('document.documentElement.scrollWidth<=innerWidth && innerWidth<=391')
            bounds=small.bounding_box()
            assert bounds and bounds['x']>=-1 and bounds['x']+bounds['width']<=391,bounds
            row=mobile.locator('#actorChoices .talkPair').last
            for _ in range(2):
                row.locator('.extraCondition .removeCondition').first.click()
            expect(row.locator('.ruleMode')).to_be_hidden()
            del rule['mode'],rule['extra']
            send(mobile,'#saveActors','save-actors')
            assert actors()==[dict(actor,dialogue=dialogue)]
            row.locator('.ruleRequired').fill('')
            expect(row.locator('.ruleExpected')).to_be_disabled()
            row.locator('.ruleChange').fill('velero_1')
            row.locator('.ruleValue').select_option('true')
            dialogue['choices'][-1]['rule']=dict(required='',expected=True,change='velero_1',value=True)
            row.locator('.nextTopic').fill('inicio')
            dialogue['choices'][-1]['nextTopic']='inicio'
            row.locator('.moveUp').click()
            choices=dialogue['choices']
            choices[-2],choices[-1]=choices[-1],choices[-2]
            send(mobile,'#saveActors','save-actors')
            assert actors()==[dict(actor,dialogue=dialogue)]
            mobile.close()

            page.reload()
            costume(page,'161')
            open_room(page,number)
            check_dialogue(page,dialogue)
            page.locator('#actorChoices .ruleEnabled').nth(-2).uncheck()
            del dialogue['choices'][-2]['rule']
            send(page,'#saveActors','save-actors')
            assert actors()==[dict(actor,dialogue=dialogue)]
            check_dialogue(page,dialogue)
            for _ in dialogue['choices']:
                page.locator('#actorChoices .removeChoice').first.click()
            send(page,'#saveActors','save-actors')
            assert actors()==[dict(actor,dialogue=dict(dialogue,choices=[]))]
            page.uncheck('#actorTalk')
            send(page,'#saveActors','save-actors')
            assert actors()==[actor]
            page.reload()
            costume(page,'161')
            open_room(page,number)
            position(page,194,106)
            expect(page.locator('#actorTalk')).not_to_be_checked()
            page.click('#removeActor')
            expect(page.locator('#saveActors')).to_be_enabled()
            page.wait_for_function("image=>document.querySelector('#scene').toDataURL()===image",arg=empty)
            assert actors()==[actor]
            send(page,'#saveActors','save-actors')
            assert not actors()
            assert source.read_bytes()==old and not errors,errors
            print('OK pistas, colocación, arrastre, conversación, temas, orden, reglas, persistencia, móvil y retirada')
        finally:
            browser.close()
            http.shutdown()
            thread.join()
