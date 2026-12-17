"""Migración inicial de textos del peaje y del gimnasio."""
from pathlib import Path
import json,sys,re
root=Path(__file__).resolve().parents[1]
src=json.loads((root/'research/textos.json').read_text('utf8'))
def export(name,groups):
    result={}
    for code,keys in groups.items():
        for key,pages in zip(keys.split(),src[code],strict=True):
            if key=='-':
                assert all(not p.strip() for p in pages)
                continue
            assert key not in result
            result[key]=[re.sub(r'\{continua[^}]*\}','',p).replace('{numero_194}','{saldo}') for p in pages]
    if name=='gimnasio':
        orders=src['043:SC#0139']
        assert len(orders)==5 and all(len(line)==1 for line in orders)
        result['drillOrders']=[line[0] for line in orders]
    file=root/f'game/dialogues/{name}.json'
    if '--check' in sys.argv:
        assert json.loads(file.read_text('utf8'))==result
    else:
        with file.open('x',encoding='utf8') as out:
            json.dump(result,out,ensure_ascii=False,indent=2)
            out.write('\n')
    print(name,len(result))
export('puente',{
    '057:SC#0055':'''stop toll again boast please price repeat eaten mouse leave tease trick hungry laugh pirate really insult ear bye
    yes fool dog hesitation chuckle good offer meat pan chicken threaten thirty money coin nothing forget fine want
    diapers necklace rubber album similar silly chances''',
    '057:LS#0204':'herring pass small attractive wrong distraction salty food',
    '057:OC#0637':'squirrel',
    '057:LS#0203':'none',
})
export('gimnasio',{
    '043:OC#0594':'sign -',
    '043:SC#0057':'''knock absent worm what back train best cold where cigar pardon freezing hmm forget health extinguish face uh idea
    except everyone better you laugh carla police dancing digress guts yes insist right voice no force spirit signQuestion offer more
    pay free wait chicken enough wrong coward rubber show inspect forgot refuse dead good start suggest maybe choice should
    louse wow waste yesCoach know introduce machine - - question horror attack hours improving later learned
    secret fighting anyPirate cut timing practiceNow well farmer really mother glue thinking work cow see another imagine skewer answer
    reallyAgain motherAgain glueAgain cowAgain trouble incorrect sigh valid duster understand practice feeling''',
})

def check_bridge():
    from bloques import index_disks
    records=index_disks(root/'MONKEY')
    text=json.loads((root/'game/dialogues/puente.json').read_bytes())
    # LS 202 conserva el verbo 8 para el repelente en ambos órdenes.
    use=records[57,'LS_0202'][-1][7:]
    assert use[0x0e:0x1a]==bytes.fromhex('08014079030500 1a00400300')
    assert use[0x24:0x2b]==bytes.fromhex('08024079030c00')
    obj=records[57,'OC_0637'][-1]
    assert obj[0x2e:0x5b]==bytes.fromhex('48004079032900 14050f')+text['squirrel'][0].encode('cp850')+bytes(1)
    # LS 203 espera (azar(3)+4)*60, comprueba el pago y evita interrumpir SC 55.
    warning=records[57,'LS_0203'][-1][7:]
    assert warning[:0x28]==bytes.fromhex(
        'ac0040061600000301040002013c0004ff 2b0040 1d7c02011800ff02006200 68000037 2800001400')
    assert warning[0x28:0x3c]==bytes.fromhex('14050f')+text['none'][0].encode('cp850')+bytes(1)
    give=records[57,'LS_0204'][-1][7:]
    assert give[0x2b:0x43]==bytes.fromhex(
        '110506 8080 9101000a 8080 91010003 808080808080 110507')
    assert give[0x50:0x74]==bytes.fromhex(
        '30010100 30010200 5d7c02011800ff 5d7d02019800ff 1a20000400 b601007c02 ae810100')
    assert give[0x81:0x9a]==bytes.fromhex(
        '2e1e0000 910100f6 2e3c0000 910100f7 808080 c0 377c020a ff')
    sequence=records[57,'LS_0205'][-1][7:]
    steps=(11,12,17,10,6,9,10)
    expected=b''.join(bytes([0x11,5,pose])+bytes([0x80])*count
                      for pose,count in enumerate(steps,8))
    assert sequence==expected+bytes([0xa0])
    assert records[57,'EX'][-1][6:]==bytes.fromhex('14ff00a0000800ff 2d0500 1a20000400 1a21000200 00')
    costume=json.loads((root/'assets/animations/0020.json').read_bytes())
    for pose in range(6,15):
        assert any(costume['actions'][str(pose*4+2)].values()),pose
    print('LF 57, repelente, aviso, entrega, siete gestos, 75 cesiones, salida y traje 20 verificados')

if '--check' in sys.argv:
    check_bridge()
