"""Coteja OC 87, LF 7 y LS 204, LF 19 con las rutinas de la edición local.

Se ejecutan por separado las esperas, las animaciones, la marcha, la cámara
y el sorteo. Se fijan los mensajes externos para comparar las mismas fases.
"""
from struct import pack,unpack
import subprocess
import sys
from capas_marcha import costume
from marcha import prepare,order
from ordenes_barco import Machine
from reloj_barco import animation,timeline
from reloj_mirador import DS,message_clock,require


def chest():
    # 003F animateCostume(10), 0045 pickupObject, 004A walkActorTo.
    # Tras WaitForActor, 0055 gira al frente y 005B lanza la pose 11.
    for a,b,skip,times in [(0x3f,0x4a,{0x3f:0x43,0x45:0x48},[0,6,12]),
                           (0x55,0x67,{0x55:0x59,0x5b:0x5f},[0,6,30])]:
        marks=timeline(7,'OC_0087',a,b,keep=skip,skip=skip)
        require([t for _,t,*_ in marks]==times, marks)
    vm=prepare(268,130,1,7,0)
    paint=costume(vm,67,1)
    walk=order(vm,156,123,paint)
    require(len(walk)==14 and walk[-1][:3]==(156,123,0),walk)
    grab=animation(67,1,[(10,4)])[0]
    drop=animation(67,2,[(3,2),(11,8)])[0]
    frames=[(268,130,1,cell[0][1]) for cell in grab]
    frames.extend((x,y,face,layer[0][1]) for x,y,face,_,_,(_,layer) in walk)
    frames.extend((156,123,2,cell[0][1]) for cell in drop)
    print('OC 87 · 4 ciclos de recogida, 14 de marcha, 10 de giro y entrega')
    return [(3*i,*row) for i,row in enumerate(frames)]


def camera():
    cpu,records,run,word,_=message_clock()

    def put(address,v):
        cpu.mem_write(DS+address,pack('<H',v))

    def dispatch(pc):
        put(0x6f5a,pc)
        put(0x6f5c,0x4000)
        run(0x64fe,0x652a)
        return word(0x6f5a)

    run(0x981,0x98d)
    code=records[19,'LS_0204'][2][7:]
    cpu.mem_write(0x40000,code)
    for k,v in ((0x7752,160),(0x7754,640),(0x7764,0),(0x7766,0),(0x4f74,100),
                (0x4f78,19),(0x5be8,19),(0x3d1c,114),(0x3d90,125),
                (0x394a,0),(0x21dc,160),(0x3950,160),(0x7734,160),(0x7732,1)):
        put(k,v)
    for start,wait in ((0x31,0x34),(0xe0,0xe2)):
        require(dispatch(start)==wait and dispatch(wait)==wait,hex(start))
        out=[]
        for _ in range(20):
            run(0x1570,0x16fe)
            x=word(0x394a)*8
            put(0x7734,x+160)
            out.append(x)
            pc=dispatch(wait)
            require(pc in (wait,wait+2),hex(pc))
            if pc>wait:break
        yield out


def crew():
    pan,back=camera()
    require(pan==list(range(8,105,8)) and back==list(range(96,-1,-8)),(pan,back))
    lead=timeline(19,'LS_0204',0x2b,0x31,skip={0x2b:0x2e})
    require(lead[-1][1]==9,lead)
    skip={k:k+3 for k in (0x5c,0x63,0x6a,0x71,0x78)}
    marks=timeline(19,'LS_0204',0x58,0x7d,keep=skip,skip=skip)
    times=[t for _,t,*_ in marks]
    require(times==[24,42,105,111,135,141],marks)
    # Ocho ciclos observados antes de avanzar las dos páginas de la silla.
    view=[0]*3+pan+[104]*(times[-1]//3+8)+back
    cases={69:[(10,51),(11,12),(9,8),(11,13)],
           71:[(3,30),(10,23),(11,31)],70:[(3,24),(10,37),(11,23)]}
    columns=[]
    for number,poses in cases.items():
        frames=animation(number,2,poses)[0]
        columns.append([tuple(dict(layer)[i] for i in (3,4,5)) for layer in frames])
    print('LS 204 · 13 posiciones de ida y 13 de vuelta, gestos y pausas',times)
    return [(3*i,x,*a,*b,*c) for i,(x,a,b,c) in enumerate(zip(view,*columns,strict=True))]


def uses():
    vm=Machine()
    require(vm.click(267)==(0,(8,267,0)),'usar sin otro objeto')
    for obj,room,pc,expected in [(95,8,0x70,0x95),(88,7,0x29,0xc0),(0,19,0,0xf5)]:
        if obj:
            require(vm.click(obj,267)==(130,(8,obj,267)),obj)
            vm.load(room,f'OC_{obj:04}')
            vm.var(7,obj)
            vm.local(0,267)
            if obj==95:pc=vm.step(pc)
            require(vm.sentence(pc)==(8,267,obj),obj)
        require(vm.route(267,obj,15,1 if obj else 0)==(0x2d9,267),obj)
        vm.load(19,'OC_0267')
        vm.local(0,obj)
        require(vm.until(0x89,{0x95,0xc0,0xf5})==expected,obj)
    print('OC 267 · ramas de Usar con cuerda, tinta y sin complemento')


def replies():
    cpu,records,run,word,_=message_clock()
    code=records[19,'LS_0204'][2][7:]
    cpu.mem_write(0x40000,code)
    for address,seed in ((0x544c,0xa943de35),(0x5564,0x37a9ed27)):
        cpu.mem_write(DS+address,pack('<I',seed))
    def state(address):
        return unpack('<I',cpu.mem_read(DS+address,4))[0]
    out=[]
    for _ in range(128):
        for pc in (0x111,0x115):
            cpu.mem_write(DS+0x6f5a,pack('<HH',pc,0x4000))
            run(0x64fe,0x652a)
        reply=word(0x7730)==1
        require(word(0x6f5a)==(0x11c if reply else 0x132),hex(word(0x6f5a)))
        out.append((state(0x544c),state(0x5564),int(reply)))
    print('LS 204 · 128 repeticiones con semilla fijada,',sum(x[2] for x in out),'réplicas')
    return out


if __name__=='__main__':
    uses()
    for opt,rows in [('--baul',chest()),('--motin',crew()+replies())]:
        if len(sys.argv)>1:
            raw=subprocess.check_output([sys.argv[1],opt])
            actual=[tuple(map(int,line.split())) for line in raw.splitlines()]
            for i,(a,b) in enumerate(zip(rows,actual,strict=True)):
                require(a==b,(opt,i,a,b))
            print(opt,len(rows),'muestras coincidentes')
