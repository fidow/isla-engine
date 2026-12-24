"""Coteja los nombres del mapa y la conversación de los viajeros con los guiones españoles."""
import ast
import csv
import json
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
with (root/'research/cobertura.csv').open(encoding='utf8') as file:
    files = {(int(row['sala_de_archivo']),row['bloque']):root/row['origen']
             for row in csv.DictReader(file)}
lines = json.loads((root/'game/dialogues/esgrima.json').read_bytes())

def compare(room, block, marker, keys):
    script = files[room, block].read_text('utf8')
    entries = [line for line in script.splitlines() if marker in line]
    assert len(entries)==len(keys), (room,block,len(entries))
    for key, entry in zip(keys,entries):
        pages = [ast.literal_eval('b'+quoted).decode('cp850')
                 for quoted in re.findall(r'"[^"]*"',entry)]
        assert pages==lines[key], (key,entry[:4],pages,lines[key])
    print(room,block,len(keys),'intervenciones verificadas')
    return script

def ordered(block,*tokens):
    script=files[85,block].read_text('utf8')
    pos=0
    for token in tokens:
        pos=script.index(token,pos)+len(token)

ordered('EN','startSound(Var[89])','startScript(24,[])','Var[354] = VAR_EGO','delay(120)','Var[354] = 0')
ordered('EX','Var[354] = 0','Costume(1),WalkSpeed(8,2)','stopScript(24)','SetScreen(0,144)',
        'putActorInRoom(8,0)','putActorInRoom(9,0)','putActorInRoom(10,0)','stopSound(Var[89])')
ordered('SC_0111','loadRoom(49)','startScript(70,','putActorInRoom(VAR_EGO,85)','actorFollowCamera(VAR_EGO)')
route = compare(85,'LS_0202','Name(',['dirty','smelly','bloody','ugly'])
talk = compare(49,'LS_0200','Text(',[
    'gutter','risk','leaveRoad','important','night','speech','roads','challenge','coins','sorry',
    'hope','pirateTalk','tired','spare','mints','obvious','liar','never','apprentice','lastCoin'])
assert re.findall(r'Local\[3\] = (\d+);',route)==['868','866','867','865']
assert re.findall(r'Local\[4\] = (\d+);',route)==['0','868','866','867','865','871']
assert re.findall(r'Palette\(4,(\d+)\)',route)==['3','9','12','14']
for condition in ('Bit[19]','Var[194] < 2','VAR_RESULT != 1','Bit[420]'):
    assert f'unless ({condition})' in talk
assert '02B0: VAR_RESULT = getObjectOwner(409);' in talk
assert '0545: startObject(497,250,[2,0]);' in talk
assert '((Var[194] + Local[0]) - Local[1])' in files[38,'OC_0497'].read_text('utf8')
print('Destinos, colores y préstamo de dos doblones verificados')


def original():
    """Ejecuta los destinos de las ramas sin dibujar menús ni iniciar otras salas."""
    from itertools import product
    from struct import pack
    from bloques import index_disks, require
    from ritmo_melee import Scheduler

    records = index_disks(root/'MONKEY')
    dialog = records[49,'LS_0200'][2][7:]
    entrance = records[85,'EN'][2][6:]
    prisoner = records[31,'OC_0418'][2]
    purse = records[38,'OC_0497'][2]
    s = Scheduler()

    def bit(n, value):
        address = 0x4d44 + n//8
        mask = 1 << (n%8)
        old = s.number(address,1)
        s.cpu.mem_write(s.vm.DS+address,bytes([old|mask if value else old & ~mask]))

    def variable(n, value):
        s.word(0x7730+2*n,value)

    def reached(pc):
        return any(addr == pc for addr,tick,elapsed in s.events)

    # Despachar la consulta de propietario real. Las dos órdenes VerbOps se
    # registran antes de omitir el acceso a la interfaz.
    for trained,balance,has in product((False,True),range(4),(False,True)):
        bit(19,trained)
        variable(194,balance)
        s.cpu.mem_write(s.vm.DS+0x456a+409,bytes([1 if has else 15]))
        s.run(dialog,0x23c,0x314,{0x250:0x292,0x2cb:0x300})
        case = (trained,balance,has)
        require(reached(0x250)==trained, ('desafío',case))
        require(reached(0x2cb)==(not trained and balance<2 and not has), ('pedir dinero',case))
    print('LS 200. 16 condiciones de inventario, saldo y entrenamiento.')

    # Ejecutar la activación del bit en la cárcel. Se omiten los mensajes y
    # se reproduce aparte la orden 250 de OC 497 hasta elegir el nuevo nombre.
    for address,seed in ((0x544c,0xa943de35),(0x5564,0x37a9ed27)):
        s.cpu.mem_write(s.vm.DS+address,pack('<I',seed))
    skip = {0x4e1:0x4fc, 0x503:0x52c, 0x52e:0x543, 0x545:0x550,
            0x573:0x5b9, 0x5c3:0x600, 0x60a:0x65c, 0x666:0x6d9}
    alternatives = {0x573,0x5c3,0x60a,0x666}
    seen = set()
    require(dialog[0x545:0x550]==bytes.fromhex('37 f101 fa 01 0200 01 0000 ff'), 'OC 497, 250')
    require(bytes.fromhex('fa 6a00') in purse[:0x1d], 'entrada de OC 497')
    for unlocked,balance in product((False,True),(0,1)):
        bit(420,False)
        if unlocked:
            s.run(prisoner,0x30,0x35)
        variable(194,balance)
        variable(193,126)
        variable(3,0)
        for _ in range(1 if unlocked else 32):
            s.run(dialog,0x4da,0x6e7,skip)
            require(reached(0x503)==reached(0x52e)==reached(0x545)==unlocked, 'préstamo')
            replies = {pc for pc in alternatives if reached(pc)}
            require(len(replies)==int(not unlocked), 'negativa')
            seen.update(replies)
            if unlocked:
                s.run(purse,0x6a,0xbf,local={0:2,1:0})
            require(s.number(0x7730+388)==balance+(2 if unlocked else 0), 'saldo')
    require(seen==alternatives, 'cuatro excusas')
    print('OC 418, LS 200 y OC 497. Dos préstamos, 64 negativas y las cuatro excusas.')

    # El identificador de la ranura determina isScriptRunning(64). Omitir el
    # lanzamiento de los viajeros después de registrar sus tres llamadas.
    for trained,guide,visits,trials in product((0,1),(0,1),(2,3),range(4)):
        bit(19,trained)
        variable(289,visits)
        variable(195,trials)
        variable(39,0)

        def slot(s,pc):
            if pc==0xd8:
                s.word(0x60cc,64 if guide else 1)

        s.run(entrance,0xd8,0x113,{0xf9:0xff,0x104:0x10a,0x10a:0x110},callback=slot)
        count = sum(reached(pc) for pc in (0xf9,0x104,0x10a))
        expected = 0 if guide or visits<3 or trials==3 else 3 if trained else 1
        require(count==expected, ('viajeros',trained,guide,visits,trials))
        require(s.number(0x7730+2*289)==visits+1, 'contador de visitas')
    print('EN 85. 32 combinaciones de visitas, pruebas, seguimiento y entrenamiento.')


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--original', action='store_true', help='Ejecutar las ramas de la copia local con Unicorn')
    if parser.parse_args().original:
        original()
