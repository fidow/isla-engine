"""Traza el recorrido entre el vestíbulo, el muelle y el fondo del mar."""
from pathlib import Path
import json,re,struct,sys
from bloques import children, index_disks, require

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from editor.caminos import nearest, route_from
src=root/'src/salas'
texts=json.loads((root/'research/textos.json').read_text('utf8'))
def read(room,name,*checks):
    folder=next(src.rglob(f'LF_{room:04}'))
    path=(folder if name.startswith('SC') else folder/'RO')/(name+'.sc')
    code=path.read_text('latin1')
    pos=0
    for part in checks:
        if part not in code[pos:]:raise ValueError((path,part))
        pos=code.index(part,pos)+len(part)
    return code

def check_dock_walkers():
    folder=root/'MONKEY'
    records=index_disks(folder)
    h=bytes.fromhex
    def body(room,name):
        _,_,block=records[room,name]
        return block[7 if name.startswith('LS_') else 6:]

    # Local[0] es el actor. Los dos arranques con F,R llevan los mismos objetos.
    opening=h('6a19 01b501 014201 ff')
    closing=h('6a1a 01b501 014201 ff')
    place=h('ad004021 8e0040')
    remove=h('ad004000')
    wait=h('ae810040')
    route=body(33,'LS_0200')
    require(route[:0x09]==h('16014001 a801404000'),'LS 200 sorteo')
    # Puerta a arco. Si ya está abierta, el salto a 0030 evita ambas llamadas.
    require(route[0x09:0x30]==h('0fb501002100')+opening+h('80')+place+h('b501 8080')+
            closing+h('180900'),'LS 200 salida por la puerta')
    require(route[0x30:0x49]==place+h('b501 b60040b401')+wait+remove+h('183800'),
            'LS 200 llegada al arco')
    # Arco a puerta. Se comprueba el estado al llegar, no al empezar a caminar.
    require(route[0x49:0x61]==place+h('b401 b60040b501')+wait+h('0fb501001c00'),
            'LS 200 llegada a la puerta')
    require(route[0x61:]==opening+h('8080')+remove+h('80')+closing+h('180400')+remove+h('a0'),
            'LS 200 entrada por la puerta')

    dock=json.loads((root/'game/rooms/0033.json').read_bytes())
    bar=json.loads((root/'game/rooms/0028.json').read_bytes())
    for room,scene,obj,point in [(33,dock,436,[1022,113]),(33,dock,437,[715,130]),(28,bar,322,[67,122])]:
        oc=records[room,f'OC_{obj:04}'][2]
        target=next(o for o in scene['objects'] if o['id']==obj)
        require(list(struct.unpack_from('<hh',oc,13))==target['approach']==point,('llegada',obj))
        if room==33:
            expected=[1020,113] if obj==436 else [715,132]
            require(nearest(dock['areas'],point)[1]==expected,('zona transitable',obj))
    for start,goal,end in [([715,132],[1022,113],[1020,113]),([1020,113],[715,130],[715,132])]:
        path=route_from(dock,start,goal)
        require(path['path'][-1]==end and len(path['areas'])==4,('ruta muelle',start,goal))

    # En classOfIs, 6 y 11 sin el bit alto comprueban ausencia de clase.
    # 437 permite abrir. 322 acompaña el cambio en ambos sentidos.
    directory,=[b for _,kind,b in children((folder/'000.LFL').read_bytes(),0) if kind==b'0O']
    for obj in (437,322):
        require(directory[8+4*obj:12+4*obj]==h('0000000f'),('clases y estado inicial',obj))
    require(body(10,'SC_0025')[0x0a:0x3a]==h(
        '8f0040005500 9d0040010600ff2100 40010200ff 87004001 a801400d00 '
        '9d0140010b00ff0400 87014001 1c02 c0 182b00'),'SC 25 abrir 437 y 322, sonido 2')
    require(body(10,'SC_0026')[0x0a:]==h(
        '8f0040011e00 40010200ff 87004000 a801400d00 9d0140010b00ff0400 '
        '87014000 1c03 c0 a0'),'SC 26 cerrar 437 y 322, sonido 3')

    # El número de guion de SC 47 pertenece a la sala activa. El 200 de la
    # calle alta no arranca el 200 del muelle. LS 203 solo precarga recursos.
    require(body(33,'SC_0047')[0x2f:0x3c]==h('0a2e810340ff eac000810340ff'),'SC 47 Var[192]')
    for room,local,assign,call,stop in [(34,200,0x69,0x92,7),(35,208,0xfa,0xff,0x24)]:
        en=body(room,'EN')
        require(en[assign:assign+5]==h('1ac000')+struct.pack('<H',local) and
                en[call:call+2]==h('2a2f') and body(room,'EX')[stop:stop+5]==h('622f0a30ff'),
                ('SC 47 y 48',room))
    require(body(33,'LS_0203')==h('0c0b12 0c0312')+
            b''.join(bytes((12,9,n,12,1,n)) for n in (46,50,51,52,53,54,47,48))+h('a0'),
            'LS 203 precarga')
    print('LF 33, LS 200 verificado. Puerta (715,132), arco (1020,113). '
          'SC 25 y 26 sincronizan 437 y 322 si hay que abrir.')

check_dock_walkers()
for room,door,entry in ((38,494,862),(85,872,862),(35,458,863)):
    read(room,f'OC_{door:04}','Var[195] >= 3','Var[276] = 3','!Bit[449]','Var[276] = 2',
         f'loadRoomWithEgo({entry},83,-1,-1)')
read(83,'EN','Var[276] == 2','startScript(203,[])')
read(83,'LS_0202','Bit[449] = 1','Costume(97)','putActor(10,75,58)','animateCostume(10,6)',
     'Local[0] = 255','Local[0] -= 1','Local[1] -= 1','Local[1] < -15')
read(83,'LS_0203','startScript(202,[])','walkActorTo(VAR_EGO,70,121)','isScriptRunning(202)',
     'Var[276] == 5','Var[193] == 120','Var[193] == 123','Var[276] == 5','pickupObject(940)','Bit[304] = 1')
read(83,'OC_0940','Costume(68)','animateCostume(VAR_EGO,6)','printEgo','printEgo','printEgo',
     'animateCostume(VAR_EGO,7)','Costume(1)')
read(53,'OC_0633','getObjectOwner(884)','startScript(217,[])')
read(53,'LS_0217','startScript(141,[])','Var[193] == 120','Var[193] == 121',
     'Var[193] == 122','Var[193] == 123','setOwnerOf(884,0)','Var[276] = 1',
     'loadRoomWithEgo(862,83,-1,-1)')
read(83,'EN','Var[276] == 1','startScript(62,[])','Var[276] == 4','startScript(201,[])',
     'Var[276] == 5','startScript(203,[])')
read(83,'SC_0062','putActorInRoom(VAR_EGO,42)','putActor(VAR_EGO,150,130)','actorFollowCamera(VAR_EGO)')
read(42,'EN','Costume(38)','VAR_VERB_SCRIPT = 204','Var[163] = 128',
     'Costume(39)','Elevation(15)','putActor(11,128,144)','VAR_MACHINE_SPEED > 0',
     'startScript(202,[],F)','startScript(207,[5],F)','VAR_MACHINE_SPEED == 2',
     'Costume(64)','animateCostume(8,250)','putActor(8,220,120)',
     'startScript(206,[3],F,R)','startScript(206,[4],F,R)','startScript(201,[],F)',
     'startScript(205,[],F)','startScript(209,[],F)','setBoxFlags(0,128)')
read(42,'LS_0202','Local[0] = 587','drawObject(Local[0],255,255)','breakHere()',
     'Local[0]++','Local[0] > 591','goto 0000')
fish=read(42,'LS_0206','Costume(61)','StandAnimNr(1)','getRandomNr(200)','getRandomNr(200)',
          '90 +','getRandomNr(20)','getRandomNr(167)','- 90','/ 30','goto 0041',
          'Local[2] -= 10','getRandomNr(20)','Local[2] = 70','Local[2] = 120',
          'getRandomNr(6)','animateCostume(Local[0],3)','animateCostume(Local[0],249)',
          'animateCostume(Local[0],248)','animateCostume(Local[0],4)','animateCostume(Local[0],2)',
          'Local[5] + 4','WalkSpeed(Var[100],2)','WalkSpeed(Local[5],2)','WaitForActor(Local[0])')
assert fish.count('getRandomNr(167)')==3
read(42,'LS_0207','4 +','getRandomNr(4)','Costume(62)','WalkSpeed(Local[2],2)',
     '65 +','getRandomNr(20)','0 - 50','walkActorTo(Local[0],370,Local[1])',
     'putActor(Local[0],370,Local[1])','Local[2] = 3','getRandomNr(1)',
     'Local[2] > 7','WaitForActor(Local[0])','getRandomNr(3)','* 60','goto 0024')

# Comprobar la geometría del agua y las capas que existen para cada orientación.
water=json.loads((root/'game/rooms/0042.json').read_text('utf8'))
tiles={obj['id']:(obj['x'],obj['y'],obj['width'],obj['height']) for obj in water['objects']}
assert all(tiles[i]==(0,40,320,8) for i in range(587,592))
def actions(number):
    return json.loads((root/f'assets/animations/{number:04d}.json').read_text('utf8'))['actions']
single,school,weed=map(actions,(61,62,64))
for direction in (0,1):
    for pose,frames in ((3,[6,7,4]),(4,[4,7,6])):
        turn=single[str(4*pose+direction)]['0']
        assert not turn['loop'] and turn['frames']==frames
    for pose in range(2,8):
        layers=school[str(4*pose+direction)]
        visible=[int(i) for i,t in layers.items() if t and t['frames']!=['resume']]
        assert visible==([] if (pose,direction)==(7,0) else [pose-2])
assert weed['6']['0']['frames']==[0,1,2,1,2,3,4,3,2,3,2,1]
assert all(weed[key]['0'] is None for key in ('4','5','7'))

# Los puntos de aproximación son dos enteros de 16 bits en la cabecera OC.
for obj in water['objects']:
    if obj['id'] not in (585,586,*range(944,951)):continue
    header=bytes.fromhex(read(42,f"OC_{obj['id']:04}").splitlines()[0].removeprefix('header '))
    assert obj['approach']==[int.from_bytes(header[i:i+2],'little') for i in (13,15)]
read(42,'LS_0204','Local[0] == 2','findObject(VAR_VIRT_MOUSE_X,VAR_VIRT_MOUSE_Y)',
     'Var[163] = getActorX(Local[3])','Var[107] == 10','Var[163] = VAR_VIRT_MOUSE_X',
     'isScriptRunning(201)','startScript(201,[],F)','chainScript(4,[Local[0],Local[1],Local[2]])')
read(42,'LS_0201','getActorX(VAR_EGO)','Var[163] < Local[0]','VAR_RESULT == 0',
     'Local[0] -= 6','Var[163] > Local[0]','VAR_RESULT == 1','Local[0] += 6',
     'Local[0] -= 128','Local[0] / 7','Local[0] < 0','animateCostume(11,248)',
     'animateCostume(11,249)','Local[1] += 1','Local[1] = 8','animateCostume(11,Local[1])')
rope=actions(39)
for pose in range(1,9):
    for direction in (0,1):
        assert rope[str(4*pose+direction)]['1']['frames']==[pose-1]
timer=read(42,'LS_0205','UserputOff()','doSentence(STOP)','Local[0] > 3',
           'animateCostume(VAR_EGO,250)','animateCostume(VAR_EGO,5)','breakHere()',
           'animateCostume(VAR_EGO,9)','Var[111] = 1','VAR_VERB_SCRIPT = 211','UserputOn()',
           'Local[0] = 1','Local[0] > 23','Local[0] = 22','Local[0] < 13','Local[0] = 14',
           'Local[0] > 23','goto 018F')
delays=[int(x) for x in re.findall(r'delay\((\d+)\)',timer)]
assert delays==[28800,3600,1800,900,900]
assert re.findall(r'Palette\((\d+,\d+)\)',timer)==[
    '12,11','4,1','12,3','12,9','12,3','12,11','12,3','12,9','4,2','12,10']
assert timer.split('007B:',1)[1].split('00A3:',1)[0].count('breakHere()')==12
assert re.findall(r'VerbOps\((\d+),\[Text\(.+?\),SetXY\((\d+,\d+)\)',timer)==[
    ('1','2,153'),('2','2,162'),('6','2,171'),('10','68,153'),('11','68,162'),('13','68,171')]
read(42,'LS_0211','startScript(11,[])','startScript(12,[])','Local[0] == 1','Local[1] >= 1',
     'Local[1] <= 13','Var[107] = Local[1]','VerbOps(100,[Color(11)])','Local[1] == 13',
     'Color(15),Center(),Pos(160,70)','delay(60)','startScript(11,[])','startScript(12,[])')
read(42,'OC_0586','getObjectOwner(586)','VAR_RESULT == 15','startScript(203,[])')
read(42,'LS_0203','stopScript(205)','setBoxFlags(0,0)','stopScript(209)',
     'isScriptRunning(208)','unless (VAR_RESULT) goto 0016','startScript(210,[])',
     'stopScript(201)','pickupObject(586)',
     'walkActorToObject(VAR_EGO,585)','startScript(200,[])')
read(42,'LS_0209','delay(5400)','startScript(208,[])','stopObjectCode()')
walkers=read(42,'LS_0208','startScript(46,[6])','startScript(46,[7])',
             'ActorOps(6,[Scale(255)])','ActorOps(7,[Scale(255)])','Local[0] = (0 - 25)',
             'putActor(6,Local[0],26)','putActor(7,355,26)','walkActorTo(6,170,26)',
             'walkActorTo(7,190,26)','WaitForActor(6)','WaitForActor(7)',
             '0191: print(255','WaitForMessage()','delay(180)','01DF: print(255',
             'WaitForMessage()','startScript(210,[])')
goodbye=read(42,'LS_0210','stopScript(208)','getActorMoving(6)','unless (!Var[100]) goto 0033',
             '0033: Exprmode Var[100] = (0 - 25)','getActorX(6)','VAR_RESULT > 30',
             'walkActorTo(6,355,26)','walkActorTo(7,Var[100],26)',
             'walkActorTo(7,355,26)','walkActorTo(6,Var[100],26)')
for code,block,colors,pages in [
    (walkers,'042:LS#0208',[13,11]*4+[13,13],[1,1,2,1,1,1,1,1,3,1]),
    (goodbye,'042:LS#0210',[13,11],[1,1])]:
    assert [int(n) for n in re.findall(r'print\(255,\[Color\((\d+)\)',code)]==colors
    assert code.count('WaitForMessage()')==len(colors)
    assert [len(entry) for entry in texts[block]]==pages
read(42,'LS_0200','isScriptRunning(201)','startScript(68,[2])','Var[195] < 3',
     'Var[276] = 4','Var[276] = 5','putActorInRoom(VAR_EGO,83)','putActor(VAR_EGO,300,121)')
read(10,'SC_0068','Var[195] += 1','Bit[83 + Local[0]] = 1','Var[197 + Local[0]] = 2')
read(10,'SC_0001','VAR_EXIT_SCRIPT = 7;')
read(10,'SC_0007','Var[101] = VAR_ROOM;')
for door,x in ((862,308),(863,566)):
    read(83,f'OC_{door:04}','!Bit[453]','putActorInRoom(VAR_EGO,33)',
         f'putActor(VAR_EGO,{x},132)','actorFollowCamera(VAR_EGO)')
read(33,'EN','setState(439,0)','Var[195] < 3','Var[101] == 38','startScript(203,[])',
     'Var[101] == 96','startScript(203,[])','Var[101] == 83','startScript(203,[])',
     'Var[101] == 83','startScript(201,[])','startScript(202,[],F)')
read(33,'LS_0201','VAR_RESULT == 308','RoomScroll(0,160)','VAR_RESULT < 160',
     'VAR_RESULT > 308','RoomScroll(712,848)','VAR_RESULT < 566','VAR_RESULT > 726',
     'RoomScroll(0,848)')
read(83,'LS_0201','0415: printEgo','0428: startScript(140,[])','042B: WaitForMessage()')
read(83,'LS_0203','044E: goto 0703','05A6: unless (Var[276] == 5) goto 0703',
     '05B4: startScript(140,[],F)','05BB: printEgo','0703: unless (VAR_OVERRIDE)',
     '070D: unless (Var[276] == 5)','isSoundRunning(Var[97])','071E: startSound(Var[97])')
read(83,'SC_0140','startSound(Var[96])','isSoundRunning(Var[96])','goto 0003','startSound(Var[97])')
read(33,'EX','stopScript(140)','stopSound(Var[96])','stopSound(Var[97])','Resource.unlockScript(140)')
read(83,'LS_0203','Var[193] == 120','Var[193] == 121','Var[193] == 122','Var[193] == 123','pickupObject(940)')
if '--comparar' in sys.argv:
    expected={}
    def match(block,keys):
        for key,pages in zip(keys.split(),texts[block],strict=True):
            if key!='_':expected[key]=pages
    match('033:OC#0438','posterRescue posterLove posterChuck posterPirate posterElection _')
    match('083:ON#0940','letter')
    match('083:OC#0940','address warning signature _')
    match('053:LS#0217','where safe friends blocking leave depth happy dip surrender oops')
    match('083:SC#0062','end trouble plans interfere goodbye _ lucky')
    match('042:LS#0203','replace')
    match('042:LS#0200','tied')
    match('042:LS#0205','air float swell rot fish see hint')
    match('042:LS#0208',' '.join(f'pierTalk{i}' for i in range(10)))
    match('042:LS#0210','pierBye0 pierBye1')
    match('042:LS#0211','phone')
    match('083:LS#0201','easy pants leaders alive governor speak finish rescue me like odd citizen nobody care cared ohGovernor ohThreepwood ohElaine ohGuybrush sweet sugar lovely handsome kiss no what here ashamed feelings promise lied house ok trials but hurry _')
    match('083:LS#0203','_ noise confused watch kidnapped who ship alone gone _ asleep destination why crew guard difficult hideout luck forgot note take risk love realize vow _')
    for item in (586,*range(944,951)):match(f'042:OC#{item:04}',f'look{item}')
    actual=json.loads((root/'game/dialogues/muelle.json').read_text('utf8'))
    assert expected==actual,sorted(k for k in expected.keys()|actual.keys() if expected.get(k)!=actual.get(k))
    print(len(expected),'intervenciones verificadas')
data={'departure':texts['053:LS#0217'],'dock':texts['083:SC#0062'],
      'idol':texts['042:OC#0586'],'stairs':texts['042:LS#0200'],'delays':delays}
out=root/'research/muelle.json'
if '--check' in sys.argv:
    assert data==json.loads(out.read_text('utf8'))
else:
    with out.open('x',encoding='utf8') as file:
        json.dump(data,file,ensure_ascii=False,indent=2)
        file.write('\n')
print('Salas 53, 83, 42, 83 y 33. Temporizador de',sum(delays),'unidades.')
