"""Migración inicial de la tienda y del premio del tesoro. No interviene al compilar."""
import json,sys
from pathlib import Path

root=Path(__file__).resolve().parents[1]
catalog=json.loads((root/'research/textos.json').read_text('utf8'))
def export(name,groups):
    result={}
    for source,labels in groups.items():
        phrases=catalog[source]
        for label,pages in zip(labels.split(),phrases,strict=True):
            if label=='-':
                assert all(not p.strip() for p in pages)
                continue
            assert label not in result and all(p.strip() for p in pages)
            result[label]=pages
    if name=='tienda':
        for key,index in [('mintOffer',6),('mintYes',83),('mintSale',84),('mintPoor',86)]:
            result[key]=catalog['030:LS#0211'][index]
    path=root/f'game/dialogues/{name}.json'
    if '--check' in sys.argv:
        actual=json.loads(path.read_text('utf8'))
        assert actual.keys()==result.keys(),actual.keys()^result.keys()
        if name=='tienda':
            room=next((root/'src/salas').rglob('LF_0030/RO'))
            arrival=(room/'EN.sc').read_text('utf8')
            greeting=(room/'LS_0200.sc').read_text('utf8')
            bell=(room/'LS_0207.sc').read_text('utf8')
            assert 'getRandomNr(3)' in arrival and 'isScriptRunning(64)' in arrival
            assert 'delay(60)' in greeting and 'Bit[326] = 0;' in greeting
            assert 'unless (Bit[324])' in greeting and 'unless (Var[246])' in greeting
            sequence=['stopScript(64)','startSound(21)','delay(60)','putActor(11,80,126)',
                      'delay(30)','beginOverride()','Bit[454] = 1','walkActorTo(11,289,135)',
                      'unless (Bit[326])','putActor(11,289,135)','Bit[326] = 0','startScript(211,[])']
            offsets=[bell.index(instruction) for instruction in sequence]
            assert offsets==sorted(offsets)
            for key,source in [('030:LS#0200',greeting),('030:LS#0207',bell)]:
                for index,label in enumerate(groups[key].split()):
                    if label!='-':assert actual[label]==catalog[key][index],label
            exitScript=(room/'LS_0204.sc').read_text('utf8')
            for instruction in ['putActor(11,335,175)','walkActorTo(11,215,156)',
                                'isScriptRunning(64)','stopScript(64)','Var[246]++',
                                'walkActorTo(11,300,143)','walkActorToObject(VAR_EGO,408)',
                                'walkActorTo(11,289,135)','startScript(211,[])']:
                assert instruction in exitScript,instruction
            for count in range(1,7):
                assert f'unless (Var[246] == {count})' in exitScript
            assert 'unless (Var[246] > 1)' in exitScript
            for key in (groups['030:LS#0204']+' '+groups['030:LS#0210']+' '+groups['030:LS#0212']).split():
                assert actual[key]==result[key],key
    else:
        with path.open('x',encoding='utf8') as file:
            json.dump(result,file,ensure_ascii=False,indent=2)
            file.write('\n')
    print(name,len(result))

export('tienda',{
    '030:LS#0200':'whereGone goneAgain warning repeatWarning watching welcome',
    '030:LS#0202':'surprise anotherSurprise',
    '030:LS#0204':'''search caughtAgain keelhaul cheap heart funny comeHere aha thief repeatThief payNow paySingle payBoth''',
    '030:LS#0206':'whatAbout keep price decline',
    '030:LS#0207':'neverFails youAgain masterSays -',
    '030:LS#0210':'returnSword returnShovel refuse purpose fool retort cash',
    '030:LS#0211':'''ask sword shovel master practice credit mint spray file browse justBrowse
        swordAgain swordPrice swordBuy swordBroke swordDecline swordDeal swordPraise expected waste
        shovelAgain shovelPrice - shovelBuy shovelBroke shovelDecline shovelDeal - putBack afford
        goodFight rejected askAgain trick please backSoon wait weasel suspicion annoyed
        swordMaster onlyMe well walkThere again onceMore beBack dontTouch watchingYou tricks
        cantBelieve estimate handsOff fedUp boredEyes bored
        really job yesJob noJob agreed - letsSee pirate waiter acrobat cleaner unemployed
        smelly - queen spitting - brothers realJob - cleanBoat honest noCredit - - thanks findJob
        ofCourse takeOne - notFree laugh nailFile yes limes nails metal ah whatElse boutique lick whatever okay home -''',
    '030:LS#0212':'sale hurry steal faster buy museum time comeOn think shelter asleep help bargain',
    '030:LS#0213':'ugly mother',
    '030:OC#0402':'swordLabel dogs cruel',
    '030:OC#0403':'safeLabel - safeProof safeFail locked closed',
    '030:OC#0404':'handleLabel stayAway hands',
    '030:OC#0409':'mintLabel refreshing',
    '030:OC#0410':'shovelLabel',
    '030:OC#0411':'creditLabel',
    '030:OC#0412':'ring leaveBell',
})
export('tesoro',{
    '064:LS#0200':'quick later bottom wow shirt size refill muchLater -',
    '064:OC#0729':'inscription tooSmall',
})
