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
    file=root/f'game/dialogues/{name}.json'
    if '--check' in sys.argv:
        assert json.loads(file.read_text('utf8')).keys()==result.keys()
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
