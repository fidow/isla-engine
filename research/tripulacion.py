"""Contrasta las dos rutas de Carla y la escena de salida. Sólo para investigación."""
from pathlib import Path
import json,re,sys

root=Path(__file__).resolve().parents[1]
src=root/'src/salas'
def script(room,name,*steps):
    folder=next(src.rglob(f'LF_{room:04}'))
    path=(folder if name.startswith('SC') else folder/'RO')/(name+'.sc')
    code=path.read_text('latin1')
    pos=0
    for part in steps:
        pos=code.index(part,pos)+len(part)
    return code

script(61,'EN','Bit[89]','putActorInRoom(5,0)','setClass(720,[152])')
script(61,'OC_0720','startScript(113,[])','startScript(136,[Local[0]])')
script(61,'SC_0061','!Bit[304]','Bit[304]','Var[193] == 122','Bit[89] = 1',
       'Costume(68)','walkActorTo(5,153,118)','isScriptRunning(136)','walkActorToObject(5,722)')
script(61,'SC_0136','Local[0] == 940','loadRoom(44)','Costume(68)','walkActorTo(5,153,118)',
       'isScriptRunning(136)','walkActorToObject(5,722)','Bit[89] = 1')
script(61,'OC_0719','Bit[88] + Bit[89]','Bit[76]','!Bit[447]','Bit[447] = 1',
       'startScript(118,[866,85])','loadRoomWithEgo(866,85,-1,-1)')
cabin=script(38,'SC_0118','loadRoom(70)','loadRoom(72)','Costume(23)','Costume(54)',
             'Costume(96)','animateCostume(9,8)','animateCostume(9,6)','animateCostume(9,7)',
             'Costume(32)','walkActorTo(6,340,116)','loadRoomWithEgo(Local[0],Local[1],-1,-1)')
print('Dos rutas de reclutamiento y salida por el objeto 719.')
if '--comparar' in sys.argv:
    def data(name):return json.loads((root/name).read_text('utf8'))
    texts=data('research/textos.json')
    carla=data('game/dialogues/carla.json')
    count=0
    for block,labels in [
        ('061:SC#0061','already what leave good rematch friends abducted go laugh _ away ridiculous whatIsIt ohNo ugly rescue crew dock _ goodAgain'),
        ('061:SC#0136','show shock terrible sailing join meet _ reject')]:
        for name,pages in zip(labels.split(),texts[block],strict=True):
            if name=='_':continue
            assert carla[name]==pages,(name,pages)
            count+=1
    actors=map(int,re.findall(r'print\((\d+),',cabin))
    turns=[{'actor':a,'pages':p} for a,p in zip(actors,texts['038:SC#0118'],strict=True) if p!=[' ']]
    assert turns[0]['pages'][0].endswith('{continuar}')
    turns[0]['pages'][0]=turns[0]['pages'][0].removesuffix('{continuar}')
    assert data('game/dialogues/escondrijo.json')==turns
    print(count,'intervenciones de Carla y',len(turns),'del escondrijo verificadas.')
