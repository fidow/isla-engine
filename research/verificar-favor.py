"""Contrasta los textos editables del favor con los guiones extraídos del disco 8."""
import ast
import json
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
base = root/'src/salas/DISK_0008/LE/LF_0025/RO'
book = json.loads((root/'game/dialogues/playa.json').read_text('utf8'))
cpp = ''.join((root/'game/cinematics'/name).read_text('utf8') for name in ('favor.hpp','aldea.hpp'))
cpp += (root/'game/dialogues/favor.json').read_text('utf8')
pages_checked = options = 0
for script, suffix in [('LS_0213',''), ('LS_0216','Again'), ('OC_0310','Look')]:
    for line in (base/(script+'.sc')).read_text('utf8').splitlines():
        if 'Text(' not in line:
            continue
        pages = [ast.literal_eval('b'+v).decode('cp850').replace(chr(15),'™').replace('^','…')
                 for v in re.findall('"[^"]*"',line)]
        if not ''.join(pages).strip():
            continue
        if pages_checked < 7:
            assert pages == [book['villageFavor'][pages_checked]], line
        else:
            key = suffix + line[:4]
            assert book['favor'+key] == pages and key+'"' in cpp, key
        pages_checked += len(pages)
        options += 'VerbOps' in line
assert (pages_checked, options) == (105, 28)
print(f'OK {pages_checked} páginas incluidas {options} opciones')

def verify_script(number,*instructions):
    script=(base/f'LS_{number:04}.sc').read_text('utf8')
    for instruction in instructions:
        assert instruction in script,(number,instruction)

verify_script(200,'00AC: unless (Var[101] == 6)','00B3: unless (Bit[513])',
              '00B8: startScript(217,[]);','00BE: startScript(214,[]);')
verify_script(213,'018E: goto 18B3;','0387: goto 0134;',
              *(f'walkActorTo({actor},0,141);' for actor in (5,3,4)),
              '18DC: VAR_RESULT = getActorX(4);','18E1: unless (VAR_RESULT < 160)',
              *(f'putActorInRoom({actor},0);' for actor in (5,3,4)))
verify_script(214,'panCameraTo(400);','walkActorTo(VAR_EGO,437,136);',
              'walkActorTo(5,380,135);','walkActorTo(4,355,138);','walkActorTo(3,330,140);')
verify_script(215,'((2 + <VAR_RESULT = getRandomNr(3)>) * 60)','Local[0] = getRandomNr(2);')
verify_script(217,'setClass(310,[24]);','putActor(5,380,140);','startScript(215,[],F);')
print('OK condiciones de regreso, posiciones, retirada y selección de gestos')

# SC 101 tiene dos impresiones en blanco para limpiar la pantalla.
catalog=json.loads((root/'research/textos.json').read_bytes())
pages=[page.replace('^','…') for group in catalog['025:SC#0101'] for page in group if page.strip()]
assert pages==book['villageGuide'] and len(pages)==21
delivery=(base.parent/'SC_0101.sc').read_text('utf8')
for instruction in ('000C: setOwnerOf(860,0);','01A4: loadRoom(86);',
                    '03BB: unless (!Bit[450])','03C0: unless (Bit[512])',
                    '04FD: pickupObject(311);','0504: pickupObject(312);'):
    assert instruction in delivery,instruction
print('OK 21 páginas de la entrega y condiciones de la pista')

overrides=re.findall(r'^([0-9A-F]+): beginOverride\(\);\s+[0-9A-F]+: goto ([0-9A-F]+);',delivery,re.M)
assert overrides==[('0013','0172'),('019B','024F'),('0254','04B0')],overrides
for instruction in ('017F: walkActorToActor(VAR_EGO,5,25);','018E: animateCostume(VAR_EGO,18);',
                    '0202: WaitForMessage();','0204: delay(120);','04B8: endOverride();',
                    '04C3: walkActorTo(5,0,138);','04E6: unless (VAR_RESULT < Var[140])'):
    assert instruction in delivery,instruction
print('OK tres destinos de salto, marcha final y pausa del collar')
