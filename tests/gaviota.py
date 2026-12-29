"""Comprueba la llegada, los cinco vuelos, la captura y el tablón en Chromium."""
from color_vga import vga_bytes
import json
from pathlib import Path
from time import monotonic
from tipografia import speech_pattern
from playwright.sync_api import sync_playwright
from lienzo_320 import preserve_canvas, snapshot

root=Path(__file__).resolve().parents[1]
white=tuple(vga_bytes(json.loads((root/'assets/palettes/0041.json').read_bytes())[15]))

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':960,'height':750})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    preserve_canvas(page)
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#save:enabled',timeout=60000)
    canvas=page.locator('canvas')
    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
    def save():
        page.click('#save')
        return page.evaluate("localStorage.getItem('isla.coast.save')").split()
    def fields(data):
        return data[:next((i for i,v in enumerate(data) if v in ('@BUBBLE','GULL','@MELEELIST','@MELEEORDER')),len(data))]
    def frame():
        return snapshot(canvas)
    def load(data):
        page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(data)+'\n')
        page.click('#load')
        page.wait_for_timeout(350)
        assert save()[2:5]==data[2:5]
    page.wait_for_timeout(500)
    page.keyboard.press('v')
    state=save()
    assert state[2]=='38'
    state[2:5]=['41','51','129']
    state[7]=state[-1]='1'
    load(state)
    assert 'GULL' not in save()
    # La puerta queda fuera del recorte. Al acercarse Guybrush aparece la gaviota.
    area=(230,96,274,127)
    empty=frame().crop(area)
    page.keyboard.press('o')
    click(211,90)
    limit=monotonic()+8
    while monotonic()<limit:
        page.wait_for_timeout(200)
        first=save()
        if 'GULL' in first and fields(first)[-6]=='1':break
    assert 'GULL' in first and fields(first)[-6:-4]==['1','0'],first
    page.wait_for_timeout(950)
    perched=frame()
    perched.save(root/'build'/'gaviota-llegada.png')
    before=list(empty.getdata())
    def bird_pixels(scene):
        return sum(a!=b for a,b in zip(before,scene.crop(area).getdata()))
    assert bird_pixels(perched)>20
    load(first)
    assert 'GULL' in save() and bird_pixels(frame())>20,'La gaviota repitió la llegada al cargar'
    click(294,131)
    limit=monotonic()+7
    while monotonic()<limit:
        page.wait_for_timeout(200)
        if save()[3:5]==['294','131']:break
    else:raise AssertionError(('sin llegar al tablón',errors))
    for i,expected in enumerate([1,2,3,4,2]):
        click(301,134)
        page.wait_for_timeout(330)
        frame().save(root/'build'/f'gaviota-{i}.png')
        limit=monotonic()+14
        while monotonic()<limit:
            data=save()
            if fields(data)[-5]==str(expected):break
            page.wait_for_timeout(160)
        assert 'GULL' not in data and fields(data)[-5]==str(expected),(expected,data[-12:],errors)
        page.wait_for_timeout(700)
        if expected in (3,4):load(data)
    click(301,134)
    page.wait_for_timeout(220)
    page.keyboard.press('p')
    click(239,131)
    page.wait_for_timeout(10000)
    frame().save(root/'build'/'gaviota-salida.png')
    result=save()
    order=result.index('@MELEEORDER')
    assert result[order:order+3]==['@MELEEORDER','1','378'],result
    assert fields(result)[-10]=='1' and fields(result)[-5]=='2',(result[-12:],errors)
    # Los pies quedan en (294,131). A309 limita el centro a 240 y
    # calcula la altura de voz restando 80 a la posición del actor.
    letters=speech_pattern('El tablón está enganchado.',240,51)
    click(301,134)
    limit=monotonic()+7
    while monotonic()<limit:
        scene=frame()
        pixels=scene.load()
        if all(pixels[p]==(white if c==1 else (0,0,0)) for p,c in letters.items()):
            scene.save(root/'build'/'gaviota-tablon.png')
            break
    else:
        scene.save(root/'build'/'gaviota-tablon-error.png')
        raise AssertionError(('sin aviso de tablón enganchado',errors))
    page.keyboard.press('Escape')
    page.wait_for_timeout(300)
    stuck=save()
    assert stuck[2:5]==['41','294','131'] and fields(stuck)[-10]=='1' and fields(stuck)[-5]=='2',stuck
    assert not errors,errors
    browser.close()
    print('OK llegada, recarga, vuelos 0,1,2,3,4,2, pescado y tablón enganchado')
