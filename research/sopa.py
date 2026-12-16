from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
texts=json.loads((root/'research/textos.json').read_text('utf8'))
mapping={
 '008:OC#0094':'firstBarrel moreBarrel enoughBarrel barrels',
 '014:OC#0176':'dirty pot done noRecipe drop taste enough mint cinnamonSoup discard fibre coins compass keepLeaflet hot rejectPan keepMap',
 '014:SC#0105':'wowSoup dizzy faint courseSoup days _',
 '014:LS#0201':'_ unwell',
 '014:LS#0202':'sleep1 sleep2 sleep3 sleep4 sleep5',
 '019:LS#0206':'land',
 '019:OC#0268':'far bargain'
}
lines={key:pages for source,keys in mapping.items() for key,pages in zip(keys.split(),texts[source],strict=True) if key!='_'}
lines["days"]=[lines["days"][0].removesuffix("{continuar}")]

import re
assert lines==json.loads((root/'game/dialogues/sopa.json').read_text('utf8'))
def read(room,name):
    return (root/f'src/salas/DISK_0005/LE/LF_{room:04}/{name}.sc').read_text('latin1')
pot=read(14,'RO/OC_0176')
assert pot.index('Var[259] >= 8')<pot.index('!Bit[531]')<pot.index('setClass(176,[146])')
assigned={int(bit):int(item) for item,bit in re.findall(
    r'unless \(Local\[0\] == (\d+)\) goto [0-9A-F]+;\s+[0-9A-F]+: Bit\[(\d+)\] = 1;',pot)}
assert sorted(assigned)==list(range(427,435))
logic=(root/'game/puzzles/sopa.hpp').read_text('utf8')
ids=re.search(r'objects\[\]=\{([^}]+)\}',logic)[1]
assert [assigned[n] for n in sorted(assigned)]==list(map(int,ids.split(',')))
total=next(line for line in pot.splitlines() if 'Exprmode Var[259]' in line)
assert sorted(map(int,re.findall(r'Bit\[(\d+)\]',total)))==sorted(assigned)
assert 'unless (Var[259] == 8)' in pot and '0477: startScript(105,[])' in pot
scene=read(14,'SC_0105')
palette=read(14,'SC_0147')
assert re.findall(r'SetPalColor\((.*)\);',palette)==[
    'Var[100],Var[100]','Local[1],Var[100]','Local[1],Local[0]']
assert palette.count('Var[100] > 255')==2
frames=scene.split('beginOverride()')[0].split('breakHere();')[:-1]
assert [re.findall(r'startScript\(147,\[(.*?)\]',frame) for frame in frames]==[
    ['254,2','0,0'],['254,10','0,2'],['254,15','0,10'],['254,2','0,0'],['255'],[],[],[]]
assert 'startScript(200,[],F)' in read(14,'RO/EN')
assert re.findall(r'drawObject\((\d+),',read(14,'RO/LS_0200'))==['177','179','178','180']
assert re.findall(r'loadRoom\((\d+)\)',scene)==['0','87','0','14']
assert re.findall(r'Scale\((\d+)\)',scene)==['0','32','64','96','128','160','192','255']
assert '023A: loadRoom(14)' in scene
assert 'Var[258] = 1' in scene and 'VAR_VERB_SCRIPT = 201' in scene and 'startScript(202,[])' in scene
assert 'stopScript(202)' in read(14,'RO/LS_0201')
assert 'getRandomNr(15)' in read(14,'RO/LS_0202')
deck=read(19,'RO/EN')
assert deck.index('Var[258] == 1')<deck.index('startScript(206,[])')<deck.index('Var[258] = 2')
assert 'walkActorTo(1,326,121)' in read(19,'RO/LS_0206')
print('Ocho indicadores, transición, despertar, avistamiento y',len(lines),'entradas contrastados')
