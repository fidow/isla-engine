"""Importación inicial. El juego compila el JSON editable directamente."""
from pathlib import Path
import json,sys
root=Path(__file__).resolve().parents[1]
texts=json.loads((root/'research/textos.json').read_text('utf8'))
names={
'028:LS#0220':"""alreadyKnows shown welcome swordsman thief hunter young beatMaster stealIdol findTreasure rumor boy
threat pirate fireman soWhat bother shortStaff soAgain noGrog hmm special holdBreath fine pass
three - - - which tests sword theft seeking what treasure demonstrate returnProof drink chorus - - - - dismissed -
askSword repeatSword showSword askIdol repeatIdol showIdol askGold repeatGold showGold insult recipe leave
firstSword findMaster directions trainer mocking laugh - - - practice
favor manyArms mansion governorKeeps avoid hardest breed legend locate needMap mapAnswer cross - - - -
acceptSword acceptIdol acceptGold rude mixture fuel glycol sweetener acid rum acetone dye scumm grease battery pepperoni melts - - - - alone comeBack""",
'028:LS#0222':"""roof bark sniff arf howl growl dogHello guau woof ruff snarl replyGuau replyWoof replyRuff furious dogIsland - worf aroof wuf yip replyWorf replyRoof replyYip dogMarley dogSong dogGhost -""",
'079:SC#0088':"""stranger glad thirsty yourName myName arePirate inCharge speakLeaders whereGovernor pleasure realPirate twoLeaders talkLeaders locateGovernor greatBye pardon guybrush ha likeName whoAreYou stupid offended notYet mancomb veryWell sorry strangerBye shouldTalk pointOut - marley notBefore - whyNot welcomeEverywhere visit retort careful beware lastTime - why pirateName badLuck wasChuck history askEstevan serious - purpose become adventure unsure none really adventureReply money excuse nice enjoy - cold""",
'081:SC#0089':"""staring wantNow upset introduce whatChuck tellStory whoPirate unwelcome meansChuck target drinkWhere face disturb putting - bullseye accident - aDrink mug everyone - so chuck becauseChuck chuckAgain once love did - afraid worse howDied sinister usedTo impress rid wrong - next secret tale onlyOne notHere sails stuck - well""",
'082:SC#0090':"""yes yourself hat game advert goodbye latest adventureGame screens more wait never getIt sorryAd yesAgain"""
}
names['028:LS#0214']='kitchenInside'
names['028:LS#0215']='kitchenVisible'
names['028:OC#0332']='wrongProof'
names['028:OC#0350']='- dogBone'
out={}
for key,words in names.items():
    for name,pages in zip(words.split(),texts[key],strict=True):
        if name=='-':continue
        if name=='yesAgain':out['adLabel']=texts['010:SC#0022'][36]
        assert name not in out
        out[name]=[s.replace('{continuar}','').strip() for s in pages]
target=root/'game/dialogues/taberna.json'
if '--check' in sys.argv:
    if json.loads(target.read_bytes())!=out:raise SystemExit('El diálogo editable difiere de la importación.')
else:target.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n','utf8')
