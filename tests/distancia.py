"""Prueba las interacciones a distancia en el navegador sin modificar la partida del jugador."""
import json
from pathlib import Path
from time import monotonic

from playwright.sync_api import sync_playwright
from lienzo_320 import preserve_canvas, snapshot
from tipografia import speech_pattern

lines=json.loads((Path(__file__).resolve().parents[1]/'game/dialogues/playa.json').read_bytes())

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':800})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    preserve_canvas(page)
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled',timeout=60000)
    canvas=page.locator('canvas')
    def key(name):
        page.keyboard.press(name)
        page.wait_for_timeout(240)
    def tap(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
        page.wait_for_timeout(250)
    def frame():
        return snapshot(canvas)
    def visible(image,pattern):
        pixels=image.load()
        return all(pixels[p]==((255,255,255) if v==1 else (0,0,0)) for p,v in pattern.items())
    # Mirar el cuadro ocupa tres líneas de la fuente 2. El sol ocupa una.
    for room,tab,target,name,x,y in [(72,(192,162),(120,58),'captainRoom301',240,37),
                                     (15,(160,32),(270,18),'sunGlare',160,57)]:
        key('F8')
        tap(*tab)
        key('2')
        page.wait_for_timeout(600)
        pattern=speech_pattern(lines[name][0],x,y)
        assert not visible(frame(),pattern),room
        key('l')
        tap(*target)
        deadline=monotonic()+3
        while not visible(frame(),pattern):
            if monotonic()>=deadline:
                raise AssertionError((room,name,errors))
            page.wait_for_timeout(40)
        tap(*target)
        assert not visible(frame(),pattern),room
    # La entrada normal en el río comenta el calor hasta examinar el sol.
    key('F8')
    tap(160,32)
    key('2')
    page.wait_for_timeout(600)
    river=frame()
    heat=speech_pattern(lines['riverHeat'][0],160,57)
    def back():
        tap(162,139)
        page.wait_for_timeout(1600)
        tap(116,131)
        for i in range(90):
            f=frame()
            if f.crop((0,0,90,35)).tobytes()==river.crop((0,0,90,35)).tobytes():
                page.wait_for_timeout(220)
                f=frame()
                return visible(f,heat)
            page.wait_for_timeout(100)
        raise AssertionError('No se llegó al cauce')
    assert back()
    page.wait_for_timeout(4000)
    key('l')
    tap(270,18)
    tap(270,18)
    page.wait_for_timeout(450)
    assert not back()
    assert not errors,errors
    browser.close()
    print('OK respuestas del cuadro y el sol en Chromium')