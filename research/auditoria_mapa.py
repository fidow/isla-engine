"""Clics de LF 2 a 6 y retorno del claro. Véase auditoria_isla.md."""
from functools import lru_cache
from struct import pack, unpack
import subprocess
import sys
from auditoria_escena_isla import Scene, load_objects
from bloques import children, root, require
from capas_marcha import atlas
from marcha_pueblo import disks
from puntero_isla import startup, selected
from seleccion_dos import SeleccionDOS
from sonda_cuevas import project


def run(exe,mode,cases):
    data=''.join(mode+' '+' '.join(map(str,row))+'\n' for row in cases)
    rows=subprocess.check_output([exe],input=data,text=True).splitlines()
    require(len(rows)==len(cases),('muestras',mode,len(rows)))
    for case,row in zip(cases,rows,strict=True):
        yield case, tuple(map(int,row.split()))


# Clases 24 ya aplicadas según los EN de los siete sectores a pie.
ENABLED={(2,0):{24,25,26,27,32},(3,0):{34,35,36,41,44}, (3,1):{37},
         (4,0):{47,48,50,52,59,61},(4,1):{49,51},(5,0):{42,63,64,68,69},(6,0):{70,77,78}}
@lru_cache(None)
def selector(room,sector=0):
    s=SeleccionDOS(room)
    for num in s.ids:
        s.clase(num,24,num not in ENABLED[room,sector])
    return s

def locked(room,upper):
    return {2:range(9,13),3:list(range(25,38))+list(range(0,19) if upper else range(19,25)),
            4:list(range(19,22))+list(range(12,19) if upper else range(0,12)),
            5:range(7,15),6:range(11,20)}[room]

def complete(s,room,sector,tx,ty):
    # Se conserva el cuerpo de SC 114 o 115 y se concatena la marcha de
    # SC 33 o SC 2. La entrada a la sala de destino se comprueba por separado.
    blocks=disks()
    raw=next(chunk for _,tag,chunk in children((root/'MONKEY/000.LFL').read_bytes(),0) if tag==b'0O')
    obj=selector(room,sector).hit(tx,ty)
    cmd=blocks[10,'SC_0033'][2][6:]
    if obj:
        bits=raw[8+4*obj:11+4*obj]
        speed=blocks[10,'SC_0114'][2][6:][5:0x1b]
        s.cpu.mem_write(s.ds+0x228a+3*obj,bits)
        # SC 33, 0033–0046. Con clase 138 el destino es el píxel pulsado.
        if bits[1]&2:
            code=speed+cmd[0x33:0x47]+b'\x00'
        else:
            load_objects(s,room)
            slot=1 if s.active().get(43,(0,))[0]==4 else 4
            s.word(0x6240+34*slot+6,1)
            s.word(0x6240+34*slot+8,obj)
            code=speed+blocks[10,'SC_0002'][2][6+0x2d9:6+0x2e2]+b'\x00'
    else:
        speed=blocks[10,'SC_0115'][2][6:][5:12]
        code=speed+cmd[0x62:0x69]+b'\x00'
    s.word(0x7730+2*20,tx)
    s.word(0x7730+2*21,ty)
    s.script[33]=0x4800
    s.cpu.mem_write(0x48000,code)
    slot=1 if s.active().get(43,(0,))[0]==4 else 4
    s.slot(slot,33)
    s.word(0x6240+34*slot+4,obj)
    return obj,code

WALKS=[
(2,0,(151,126),[(117,118),(151,96),(105,101),(135,135),(28,28),(176,4),(156,152),(188,144)]),
(3,0,(111,165),[(85,114),(174,127),(124,176),(120,60),(316,172),(288,196),(316,124)]),
(3,1,(212,78),[(277,71),(316,40)]),
(4,0,(161,181),[(218,179),(172,152),(4,184),(304,128),(128,196),(116,128),(224,160)]),
(4,1,(151,10),[(109,104),(244,92),(4,120),(152,4)]),
(5,0,(150,119),[(178,101),(267,100),(12,156),(28,160),(32,164),(132,120),(232,96)]),
(6,0,(153,77),[(196,53),(74,53),(268,152),(192,196),(116,52)])]



def walks(exe):
    cases=[]
    for room,sect,start,ends in WALKS:
        s=Scene(room,{},locked(room,sect))
        s.actor(1,start,2)
        x,y=s.pose(1)[:2]
        s.actor(2,(x-3,y),1)
        for goal in ends:
            for angle in (-1,1):
                cases.append((room,sect,x,y,*s.pose(2)[:2],angle,0,*goal,300))
    count=good=0
    edges=set()
    for case,data in run(exe,'M',cases):
        room,sect,x,y,mx,my,angle,wait,tx,ty,n=case
        s=Scene(room,{43:disks()[21,'SC_0043'][2][6:]},locked(room,sect))
        s.actor(1,(x,y),2)
        if angle>=0:
            s.actor(2,(mx,my),angle)
            s.word(0x7730+2*144,5)
            s.slot(5,43)
        obj,cmd=complete(s,room,sect,tx,ty)
        require(cmd,(room,(tx,ty),obj))
        rows=iter(data)
        for i,row in enumerate(zip(*[rows]*8,strict=True),1):
            s.step()
            hero=s.pose(1)
            monkey=s.pose(2)
            if (i==1 and row[1]!=obj) or (row[0]==room and row[2:5]!=hero[:3]) or row[0]!=room and hero[3] and obj!=44 or (
                row[0]==room and angle>=0 and row[5:8]!=monkey[:3]):
                raise AssertionError(('marcha',case,obj,i,hero,monkey,row))
            count+=1
            if row[0]!=room:
                if obj==44:
                    require(max(abs(hero[0]-119),abs(hero[1]-57))<=2 and row[0]==80, ('fuerte',hero,row))
                if obj in (24,25,34,35,36,37,47,48,49,50,51,63,68,70):
                    edges.add(obj)
                    alias={50:49,68:63}.get(obj,obj)
                    oc=disks()[room,f'OC_{alias:04}'][2]
                    new=unpack('<H',oc[27:29])[0]
                    dx=unpack('<h',oc[30:32])[0]
                    dy=unpack('<h',oc[33:35])[0]
                    nxt=Scene(new,{},locked(new,obj in (37,49,70)))
                    def crossing(p):return project(nxt.vm,p[0]+dx,p[1]+dy)[:2]
                    if (row[0]!=new or row[2:4]!=crossing(hero) or
                        angle>=0 and row[5:7]!=crossing(monkey)):
                        raise AssertionError(('cruce',obj,row,crossing(hero),crossing(monkey)))
                good+=1
                break
        else:
            require(obj in (0,59) and not hero[3], ('no llegó',case,hero))
            good+=1
    require(len(edges)==14,edges)
    print(f'Mapas. {good} rutas, {count} ciclos y {len(edges)} cruces distintos.')


def depart(target=280, wait=0, hero=(178,106), monkey=(214,106),fed=1):
    blocks=disks()
    s=Scene(21,{43:blocks[21,'SC_0043'][2][6:],2:blocks[10,'SC_0002'][2][6:6+0x2e2]+b'\x80'},[])
    s.actor(1,hero,1,(8,2),24)
    s.actor(2,monkey,0,(8,2),24)
    load_objects(s,21)
    s.word(0x7730+2*144,fed)
    # El seguimiento ocupa una ranura posterior a la orden de marcha.
    # LS 203 arranca el guion en el penúltimo ciclo de la entrega.
    s.slot(5,43)
    s.step()
    s.step()
    for i in range(wait):
        s.step()
    s.slot(4,2,0x2d9)
    s.word(0x6240+34*4+6,1)
    s.word(0x6240+34*4+8,target)
    for i in range(120):
        s.step()
        yield s
        if not s.pose(1)[3]:return
    raise AssertionError('No se alcanza la salida del claro')


def switch(s,x0,y0,early=False):
    blocks=disks()
    s.word(0x7730+2*140,x0);s.word(0x7730+2*141,y0)
    # OC 280 delega en 279. Ejecutar su traslado sin gastar un ciclo
    # adicional de SC 43, exactamente hasta actorFollowCamera.
    require(blocks[21,'OC_0280'][2][0x1e:0x23]==bytes.fromhex('37 17 01 0a ff'),'OC 280')
    s.byte(0x6052+5,0)
    s.script[279]=0x4600
    s.cpu.mem_write(0x46000,blocks[21,'OC_0279'][2][:0x37]+bytes(1))
    s.slot(4,279,0x1e)
    s.run(0x649c,0x64d7)
    s.byte(0x6052+5,2)
    require(s.pose(1)[:2]==(x0,y0) and s.pose(2)[:2]==(x0-3,y0), "OC 279")
    # Sustituir solo la carga de sala. Se conserva el PC, los locales de
    # SC 43, la dirección de cada actor y los dos registros de azar.
    s.room=2
    s.word(0x4f78,2);s.word(0x7738,2)
    s.cpu.mem_write(0x42000,next((root/'src/salas').glob('*/LE/LF_0002/RO/BX')).read_bytes()[6:])
    for area in range(9,13):
        s.cpu.mem_write(0x42001+20*area+17,b'\x80')
    for actor in (1,2):
        x,y,f,v=s.pose(actor)
        s.actor(actor,(x,y),f)
    s.byte(0x6052+4,0)
    for num,seg in [(202,0x4400),(200,0x4500),(300,0x4700)]:
        s.script[num]=seg
        code=blocks[2,'EN'][2][6:6+0x7b]+blocks[2,'EN'][2][6+0xdf:6+0xe5]+bytes(1) if num==300 else blocks[2,f'LS_{num:04}'][2][7:]
        s.cpu.mem_write(seg*16,code)
    s.word(0x5278,0x5200)
    s.cpu.mem_write(s.ds+0x6910,bytes([255])*128)
    for num,seg in [(73,0x4900),(3,0x4c00)]:
        raw,_=atlas(num)
        s.cpu.mem_write(seg*16,raw)
        s.cpu.mem_write(s.ds+0x5200+num*4,pack('<HH',0,seg))
    if early:
        # Otro plátano en la misma visita. SC 43 queda en 4, LS 202
        # arranca en 5. Se reservan las dos ranuras bajas hasta la marcha.
        s.slot(4,43,int(s.active()[43][1],16))
        s.cpu.mem_write(s.ds+0x6240+34*4,bytes(s.cpu.mem_read(s.ds+0x6240+34*5,34)))
        s.byte(0x6052+5,0)
        for i in (1,2):
            s.slot(i,156)
            s.byte(0x6052+i,1)
            s.word(0x6066+4*i,60000)
    s.slot(3,300,0x5b)


def exits(exe):
    cases=[]
    for door in (279,280):
        for fed in range(1,5):
            for delay in (0,1):
                for wait,goal in ((200,(117,118)),(5,(117,118)),(10,(105,101)),(19,(133,124))):
                    cases.append((door,fed,151,126,delay,wait,*goal,130,fed-1,0))
                    if fed>1:
                        cases.append((door,fed,149,125,delay,wait,*goal,130,fed-1,1))
    steps=total=good=ended=0
    for case,row in run(exe,'S',cases):
        door,fed,x,y,delay,wait,tx,ty,count,draws,early=case
        data=iter(row)
        seq=depart(door,delay,fed=fed)
        for idx,s in enumerate(seq,1):
            value=tuple(next(data) for _ in range(6))
            expected=s.pose(1)[:3]+s.pose(2)[:3]
            if not s.pose(1)[3]:expected=(x,y)+expected[2:]
            require(value==expected,('claro',case,idx,expected,value))
            steps+=1
        switch(s,x,y,early)
        for _ in range(draws):s.draw()
        for i in range(count):
            if i==wait:
                require(complete(s,2,0,tx,ty)[0]==0,('objetivo',tx,ty))
            s.step()
            active=s.active()
            expected=s.pose(1)[:3]+s.pose(2)[:3]+(int(43 in active),)+s.rng()
            value=tuple(next(data) for _ in range(9))
            require(value==expected,('salida',case,i,expected,value,active))
            total+=1
        require(next(data,None) is None,'fin del caso')
        good+=1
        if 43 not in active:ended+=1
    require(ended==50,ended)
    print(f'Claro. {good} salidas, {steps} ciclos en el claro y {total} en el mapa, {ended} finales de SC 43.')


@lru_cache(None)
def hit_geometry(costume,face,pose,x):
    vm=startup(costume)
    list(selected(vm,face,pose,x))
    cols=unpack('<160H',vm.cpu.mem_read(vm.DS+0x209a,320))
    top=vm.cpu.mem_read(vm.DS+0x2e97,1)[0]-100
    bot=vm.cpu.mem_read(vm.DS+0x36a5,1)[0]-100
    return cols,top,bot

def detect(hero=(151,126),monkey=(148,126),face=1,roam=True):
    s=Scene(2,{203:disks()[2,'LS_0203'][2][7:]},range(9,13))
    # Combinar las bandas de los trajes dibujadas por DOS. LS 203 consulta
    # la misma tabla al ejecutar actorFromPos y decide a quién se señala.
    masks=[0]*160
    for n,(x,y),f,c in [(1,hero,2,3),(2,monkey,face,73)]:
        s.actor(n,(x,y),f)
        require(s.pose(n)[:2]==(x,y),("posición",n,x,y))
        bands,t,b=hit_geometry(c,f,3,x)
        masks=[a|((v&2)<<(n-1)) for a,v in zip(masks,bands)]
        s.byte(0x228c+3*n,0)
        s.byte(0x2e96+n,t+y)
        s.byte(0x36a4+n,b+y)
    for n in range(13):
        s.word(0x51ee+2*n,1<<n)
    s.cpu.mem_write(s.ds+0x209a,pack('<160H',*masks))
    s.slot(3,203)
    s.byte(0x6000,3)
    s.word(0x7706,s.script[203])
    if roam:
        s.slot(1,200)
        s.byte(0x6053,1)
    def hit(x,y):
        s.word(0x7730+2*20,x)
        s.word(0x7730+2*21,y)
        s.cpu.mem_write(s.ds+0x6f5a,pack('<HH',2,0x4000))
        for _ in range(8):
            s.run(0x64fe,0x652a)
            pc=s.read(0x6f5a)
            if pc in (0x19,0x4c):
                return pc==0x19, s.read(0x6240+34*3+4)
        raise ValueError(pc)
    return hit

def hits(exe):
    cases=[(138,100,x,100,f,a) for x in (132,134,135,138,140,141,142,144) for f in range(4) for a in range(2)]
    n=0
    for (hx,hy,mx,my,f,a),row in run(exe,'C',cases):
        choose=detect((hx,hy),(mx,my),f,a)
        expect=tuple(2 if choose(x,y)[0] else 32 for y in range(96,105) for x in range(136,168))
        if row!=expect:
            raise AssertionError(("clic",(mx,my,f,a),[(i%32+136,i//32+96,w,v) for i,(w,v) in enumerate(zip(expect,row)) if w!=v][:2]))
        else:n+=len(expect)
    print(f"LS 203. {n} clics en la grieta con dos actores y los dos estados del paseo.")


if __name__=="__main__":
    for key in sys.argv[2:] or ("mapa","salida","clic"):
        {"mapa":walks,"salida":exits,"clic":hits}[key](sys.argv[1])
