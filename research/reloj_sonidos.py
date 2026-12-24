"""Fuegos, retrato y ambientes. Planificador y trajes de la copia local.

Los tiempos se expresan en pasos de 30 Hz con Var[19] = 6. Se sustituyen la
carga del disco y las llamadas a dispositivos. Las pausas, bucles, sorteos,
cambios de ranura y disparos del traje se ejecutan en el código original.
"""
from struct import pack
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_IP, UC_X86_REG_AX, UC_X86_REG_SP
from reloj_mirador import DS, message_clock, require
from marcha import prepare
from capas_marcha import costume
from reloj_barco import timeline
from reloj_isla import Clock


def trace(room, entry, steps, skips, card=3, param=0, seed=(0xa943de35,0x37a9ed27),
          *, video=13, start=0, music=None, stop=None, variables=None):
    """Registra las instrucciones omitidas con sus cinco primeras variables locales."""
    cpu,recs,run,word,_=message_clock()
    events,marks=[],[]
    cpu.mem_map(0x50000,0x20000)
    def w(at,v):
        cpu.mem_write(DS+at,pack('<H',v))
    def slot():
        return word(0x6000)&255
    def load(uc,*_):
        index=slot()
        script=word(0x60ca+2*index)
        data=recs[room,('LS_' if script>=200 else 'SC_')+f'{script:04}'][2][7 if script>=200 else 6:]
        w(0x7704,0)
        w(0x7706,0x4000+0x200*index)
        uc.mem_write(0x40000+0x2000*index,data)
        uc.reg_write(UC_X86_REG_IP,0x65a6)
    def dispatch(uc,*_):
        script=word(0x60ca+2*slot())
        pc=word(0x6f5a)-1
        if (script,pc)==stop:
            marks.append((tick,script,pc))
            uc.reg_write(UC_X86_REG_IP,0x64d7)
        elif pc in skips.get(script,{}):
            base=0x6262+34*(slot()-1)
            local=[word(base+2*i) for i in range(5)]
            marks.append((tick,script,pc,*local))
            w(0x6f5a,skips[script][pc])
            uc.reg_write(UC_X86_REG_IP,0x652a)
    def sound(uc,*_):
        events.append((tick,uc.reg_read(UC_X86_REG_AX)))
    cpu.hook_add(UC_HOOK_CODE,load,begin=0x65b8,end=0x65b8)
    cpu.hook_add(UC_HOOK_CODE,dispatch,begin=0x6526,end=0x6526)
    cpu.hook_add(UC_HOOK_CODE,sound,begin=0x8148,end=0x8148)
    cpu.mem_write(0x8148,b'\xcb')
    cpu.mem_write(DS+0x6052,bytes(20))
    cpu.mem_write(DS+0x6053,b'\2')
    cpu.mem_write(DS+0x60b7,b'\2')
    cpu.mem_write(DS+0x606a,bytes(4))
    cpu.mem_write(DS+0x44e3,b'\0')
    cpu.mem_write(DS+0x544c,pack('<I',seed[0]))
    cpu.mem_write(DS+0x5564,pack('<I',seed[1]))
    w(0x60cc,entry)
    w(0x6006,start)
    w(0x6008,0)
    w(0x6262,param)
    w(0x7756,6)
    w(0x7730+2*48,card)
    w(0x7730+2*49,video)
    for number,value in (variables or {}).items():
        w(0x7730+2*number,value)
    elapsed=0
    for _ in range(steps):
        tick=(elapsed+1)//2
        if music:
            marker,running=music(elapsed)
            w(0x7730+2*14,marker)
            w(0x7730,int(running))
        run(0x649c,0x64d7)
        if marks and marks[-1][1:3]==stop:
            break
        interval=word(0x7756)
        elapsed+=interval
        w(0x2ed0,interval*4)
        run(0x3e8,0x423)
    return events,marks


def fireframes(number, face, commands, *, refresh=False):
    vm=prepare(100,100,face,19,0)
    cpu=vm.cpu
    paint=costume(vm,number,face)
    cpu.mem_write(DS+0x51e0,bytes(13))
    frames,sounds=[],[]
    def emit(uc,*_):
        sp=uc.reg_read(UC_X86_REG_SP)
        sounds.append((3*len(frames),int.from_bytes(uc.mem_read(0x30000+sp+4,2),'little')))
    cpu.hook_add(UC_HOOK_CODE,emit,begin=0x8148,end=0x8148)
    cpu.mem_write(0x8148,b'\xcb')
    for pose,cycles,sound in commands:
        cpu.mem_write(DS+0x44c8,bytes([sound]))
        cpu.mem_write(0x3f004,pack('<H',pose*4+face))
        cpu.reg_write(UC_X86_REG_SP,0xf000)
        cpu.mem_write(DS+0x7713,b'\1')
        vm.run(0xd80a,0xd928)
        for _ in range(cycles):
            # Una pose quieta conserva la imagen sin redibujar. Si se piden
            # celdas por ciclo, forzar solo el indicador de repintado.
            if refresh:
                cpu.mem_write(DS+0x7713,b'\1')
            layers=paint()[1]
            cpu.reg_write(UC_X86_REG_SP,0xf000)
            vm.run(0xbc60,0xbcac)
            frames.append(layers)
    return frames,sounds


def schedule(room, name, start, stop, skip, expected, keep=()):
    marks=timeline(room,name,start,stop,keep=(*skip,*keep),skip=skip)
    ticks=[t for _,t,*_ in marks]
    require(ticks==expected,(room,name,ticks))
    print(room,name,hex(start),ticks)


def sky():
    schedule(78,'SC_0134',0x4d,0xe3,
             {0x4e:0x51,0x56:0x6c,0x70:0x75,0x80:0x97,0x9b:0xc3,0xce:0xd4},
             [3,3,21,24,42,45,63,66,84,87,120,*range(123,160,3),192],(0xdf,))
    schedule(78,'SC_0134',0xf7,0x17c,
             {0xfb:0x11c,0x11c:0x11f,0x126:0x129,0x133:0x147,0x14f:0x163,0x16e:0x171,0x175:0x178},
             [18,18,39,69,93,126,144,297])
    # La capa vacía también ocupa un ciclo. El primer dibujo y la señal
    # de cambio de pose son dos eventos distintos en el traje 113.
    frames,sounds=fireframes(113,1,[(6,7,20),(7,10,20),(9,8,17),(8,11,19)])
    cells=[dict(f).get(0) for f in frames]
    require(cells==[None,*range(5),None,None,*range(5,13),None,None,*range(22,28),
                    None,None,*range(13,22),None],cells)
    sounds=[(18+t,s) for t,s in sounds]
    require(sounds==[(39,20),(69,17),(93,19)],sounds)
    print('CO 113, 8148',sounds,'celdas',cells)
    # Omitir las escrituras sobre el actor, conservar los sorteos y la
    # orden directa de sonido que ejecuta la variante fuera de plano.
    skip={159:{0x29:0x32,0x2f:0x32,0x3b:0x50,0x47:0x50,0x5d:0x63,0x68:0x76,0x81:0x84}}
    expected=[(0,153,48,7,20),(69,234,7,9,17),(135,76,34,8,19),(198,261,48,8,19),(258,213,4,7,19)]
    for offscreen in (0,1):
        events,marks=trace(78,160,100,skip,param=offscreen)
        shots=[(t,x,y,pose,sound) for t,_,pc,_,x,y,pose,sound in marks if pc==0x5d]
        require(shots==expected,shots)
        require([t for t,_,pc,*_ in marks if pc==0x2f]==[135,198],marks)
        require([t for t,_,pc,*_ in marks if pc==0x47]==[198,258],marks)
        require([t for t,_,pc,*_ in marks if pc==0x81]==([] if offscreen else [33,102,168,231,291]),marks)
        require(events==([(s[0],s[-1]) for s in expected] if offscreen else []),events)
        print('SC 160/159',offscreen,shots,'órdenes directas',events)


def portrait():
    schedule(89,'SC_0135',0x15,0x3c,
             {0x19:0x20,0x21:0x28,0x2c:0x33,0x34:0x38},[33,36,48,51,69])
    schedule(89,'SC_0135',0x137,0x15a,
             {0x13b:0x142,0x143:0x14a,0x14e:0x155,0x156:0x15a},[33,36,48,51,51])
    schedule(89,'SC_0135',0x15c,0x183,
             {0x160:0x167,0x168:0x16f,0x173:0x17a,0x17b:0x17f},[33,36,48,51,84])
    schedule(89,'SC_0135',0x33d,0x360,
             {0x341:0x348,0x349:0x350,0x354:0x35b,0x35c:0x360},[18,21,33,36,36])
    for a,b,n in [(0x661,0x662,3),(0x6a0,0x6a4,63),(0x713,0x717,33),(0x753,0x757,33)]:
        schedule(89,'SC_0135',a,b,{},[n])
    _,marks=trace(89,202,60,{200:{0x18:0x2a,0x2b:0x3d,0x47:0x59},201:{0:0x12}})
    palette=[(t,base if pc==0x18 else high if pc==0x2b else 15 if pc==0x47 else 0)
             for t,_,pc,base,high,*_ in marks]
    require(palette==[(0,2),(3,10),(6,15),(21,0),(39,3),(42,11),(45,15),(60,0),
                      (93,3),(96,11),(105,0),(135,3),(138,11),(141,15),(147,0),(177,2)],palette)
    print('LS 200/201/202, restauración = 0',palette)


def other_sounds():
    timer=Clock()
    for room,obj,delta in [(29,381,0),(30,401,0x14)]:
        spans=[timer.measure(room,-obj,pc+delta,n) for pc,n in ((0x39,1),(0x3e,2),(0x49,1),(0x63,2))]
        require(spans==[3,6,3,6],(room,spans))
        print('Puerta',obj,'duraciones',spans,'apertura a +9 y cierre a +6')
    require(timer.data(10,25)[0x34:0x36]==bytes([0x1c,2]),'SC 25')
    require(timer.data(10,26)[0x2b:0x2d]==bytes([0x1c,3]),'SC 26')
    require(timer.measure(29,200,0x1d,-60)==33,'entrada de AD 115')

    # SC 44. Las dos órdenes salen en el mismo ciclo antes de los escombros.
    effects, marks = trace(15, 44, 21, {44: {0x5d:0x63, 0x6a:0x7f, 0x78:0x7f,
                                            0x8a:0xae, 0xb4:0xec}}, start=0x40, stop=(44, 0xec))
    require(effects == [(0, 32), (0, 42)] and marks[-1] == (48, 44, 0xec), (marks, effects))
    require(Clock().data(15, 44)[0xec:0xee] == bytes([0x3c, 32]), 'stopSound(32)')
    print('SC 44', effects, 'paro de 32', marks[-1][0])
    for card, expected in ((3, 70), (0, 71)):
        events, _ = trace(41, 212, 1, {}, card=card)
        require(events == [(0, expected)], events)
        print('Sala 41 LS 212, tarjeta', card, events)
        for begin,end,ticks in [(0x10,0x19,[0]), (0x16f,0x189,[6,12,18,24,30])]:
            effects,marks=trace(35,215,15,{},card=card,start=begin,stop=(215,end))
            require(effects==([(t,68) for t in ticks] if card==0 else []),effects)
            require(marks[-1]==(ticks[-1],215,end),marks)
            print('Sala 35 LS 215, tarjeta', card, effects)


def sign():
    # En la variante 209, la ranura de LS 203/204 precede a la de LS 205.
    # Se sustituye la consulta de música, las paradas y el dibujo, pero
    # no el salto que elige Var[163] ni las consultas de isScriptRunning.
    cue=Clock().data(58,205)
    require(cue[:5]==bytes.fromhex('fc 00 00 5d 00') and
            cue[0x17:0x20]==bytes.fromhex('bc a3 00 3c 23 3c 24 3c 25') and
            cue[0x3d:0x3f]==bytes.fromhex('3c 24'),'consulta y paradas del cartel')
    require(cue[0x20:0x27]==bytes.fromhex('05 95 02 14 00 0c 00') and
            cue[0x2d:0x34]==bytes.fromhex('05 96 02 14 00 0c 00'),'imágenes 661 y 662')
    for parent,next_pc,end in [(203,0x28,0x31),(204,0x2b,0x34)]:
        skips={parent:{0x24:next_pc},205:{0:5,0x17:0x20,0x20:0x27,0x2d:0x34,0x3d:0x3f}}
        for running in (False,True):
            orders,entries=trace(58,parent,36,skips,start=0x17,stop=(parent,end),
                                 music=lambda t:(0,running),variables={86:109,93:114})
            require(orders==[(0,35),(18,35),(21,36),(66,37),(84,114 if running else 109)],orders)
            marks=[m[:3] for m in entries]
            require(marks==[(0,205,0),(0,205,0x17),(0,205,0x20),(18,205,0x2d),
                            (63,205,0x3d),(66,parent,0x24),(84,parent,end)],marks)
            print('Cartel 662, LS',parent,orders,'paro de 36 en',marks[4][0])


def mechanisms():
    # Las tres esperas dependen del mensaje o la caminata anterior.
    # Medir cada tramo desde el final de esa espera.
    for room,script,begin,end,skip,orders,last in [
        (37,201,0x1c8,0x23f,{0x1c9:0x1cd,0x1d1:0x1d5,0x1d7:0x20f,0x216:0x219,0x21e:0x22a},
         [(3,7),(9,7),(9,4)],66),
        (37,201,0x282,0x2d9,{0x282:0x286,0x28a:0x28e,0x293:0x2bc,0x2c1:0x2c7},
         [(0,7),(6,7),*((t,5) for t in range(15,76,3))],78),
        (37,201,0x390,0x418,{0x390:0x394,0x397:0x3eb,0x3f5:0x401},
         [(0,7),*((t,6) for t in range(3,40,3))],42),
        (51,203,0x31,0x89,{0x4e:0x55,0x5c:0x68,0x69:0x6f,0x70:0x76,
                           0x77:0x7d,0x7e:0x84,0x85:0x87},
         [(87,61),(117,62)],117),
        (30,207,0x4,0xa,{},[(0,21)],33)]:
        events,marks=trace(room,script,80,{script:skip},start=begin,stop=(script,end))
        require(events==orders and marks[-1]==(last,script,end),(room,events,marks[-1]))
        print(room,script,hex(begin),events,'fin',last)
    # La orden de mirar precede al primer movimiento en ambas ramas de SC 49.
    for count,end,top,bottom,voice,skip in (
            (6,0x86,0x3b,0x73,0x4e,{0x14:0x36,0x3b:0x41,0x4e:0x6e,0x73:0x79}),
            (13,0xfc,0xb0,0xe9,0xc3,{0x14:0xab,0xb0:0xb6,0xc3:0xe4,0xe9:0xef})):
        events,marks=trace(37,49,60,{49:skip},start=0x13,stop=(49,end))
        require(events==[(3+3*n,7) for n in range(2*count)],events)
        y=[m[3] for m in marks if m[2] in (top,bottom)]
        require(y==[100-n+(n>=count) for n in range(2*count)],y)
        require([m[0] for m in marks if m[2]==voice]==[3+3*count],marks)
        require(marks[-1]==(3+6*count,49,end),marks[-1])
        print('SC 49',events,'verticales',y,'voz',3+3*count)
    clock=Clock()
    for room,script,pc,sound in [(37,201,0x23f,4),(51,203,0x85,61)]:
        require(clock.data(room,script)[pc:pc+2]==bytes((0x3c,sound)),(room,sound))


def ships():
    # Además de los plazos, comparar las peticiones de los guiones activos
    # con las mismas semillas. En LS 200 los rótulos sí consumen sorteos.
    for room,script,cycles,skips,expected in [
        (71,201,100,{201:{4:0x12,0x1f:0x21,0x2d:0x30,0x3b:0x3d,0x4d:0x50}},
         [(18,51),(48,52),(123,51),(165,52),(252,51),(297,52)]),
        (75,202,50,{},[(t,58) for t in (24,27,36,54,63,84,105,111,117,138)]),
        (75,200,30,{200:{0:0x28,0x5c:0xec,0x7b:0xec,0x99:0xec,0xb6:0xec,0xd5:0xec},205:{0x5a:0x5d}},
         list(zip(range(0,90,6),[54,55,55,55,55,54,56,56,54,56,56,55,54,56,55]))) ]:
        events,_=trace(room,script,cycles,skips)
        require(events==expected,(room,script,events))
        print(room,script,events)
    for card in (3,4):
        events,marks=trace(8,200,20,{200:{0:14,0x53:0x61,0xa6:0xb4}},card=card)
        sounds=[65,64,64,65,63,63,64,64,64,63,65,64,64,63,65,64,65,63,64,63]
        require(events==(list(zip(range(0,60,3),sounds)) if card==3 else []),events)
        require([(row[0],row[2]) for row in marks]==[(i*3,0x53*(i%3)) for i in range(20)],marks)
        print('Bodega 8, tarjeta',card,events)
    for start,length in [(0xe,18),(0x1b,57)]:
        schedule(77,'SC_0073',start,0x2e,{},[length])
    for value in (0,1,5,6,30,99,100):
        elapsed=timeline(77,'SC_0073',0x32,0x35,param=value)[-1][1]
        require(elapsed==3*(value//6+1),(value,elapsed))
    frames,sounds=fireframes(51,1,[(6,19,0),(7,6,0)])
    cells=[dict(f).get(1) for f in frames[:19]]+[dict(f).get(2) for f in frames[19:]]
    require(cells==[*range(18,26),None,None,*range(25,17,-1),None,*range(26,32)] and not sounds,cells)
    print('CO 51',cells)
    schedule(71,'LS_0201',0,0x5f,
             {4:0x12,0x1f:0x23,0x2d:0x30,0x3b:0x3d,0x41:0x43,0x4d:0x50},
             [18,18,18,21,24,27,45,45,48,51,54,117],(0x5b,))
    schedule(75,'LS_0201',0,0x40,{i:i+7 for i in range(0,0x40,8)},list(range(0,25,3)))
    schedule(75,'LS_0202',0,4,{},[18])
    schedule(75,'LS_0203',0x1e,0x35,{0x22:0x25},[33,81])
    schedule(75,'LS_0204',0x50,0xc0,
             {0x50:0x5c,0x5d:0x6a,0x6b:0x79,0x7a:0x89,0x8a:0x9a,0x9b:0xac,0xad:0xbf},
             list(range(0,22,3)))
    schedule(75,'LS_0205',0,0x5d,{0x55:0x58,0x5a:0x5d},[0,6,6])
    timer=Clock()
    for room,script,pc,count,steps in [(73,200,0x42,10,30),(73,200,0x0a,20,60),
                                      (75,-781,0x189,-300,153),(75,-781,0x194,-30,18),
                                      (75,-781,0x19e,-30,18)]:
        require(timer.measure(room,script,pc,count)==steps,(room,script,pc))
        print(room,script,hex(pc),steps)
    h=bytes.fromhex
    require(timer.data(72,-754)[0x25:]==h('24 21 03 4d ff ff ff ff 00'),'OC 754')
    require(timer.data(77,69)[6:9]==h('0a 49 ff'),'inicio SC 73')
    require(timer.data(77,74)[6:8]==h('62 49'),'paro SC 73')
    require(timer.data(75,-781)[0x198:0x19e]==h('0a 19 01 0d 03 ff'),'llamada SC 25')
    require(timer.data(10,25)[0x34:0x36]==h('1c 02'),'apertura con efecto 2')
    require(timer.data(83,203)[0x59d:0x5bb]==h(
        '1e 02 e7 ff 79 00 ae 01 02 48 14 01 05 00 56 01 9e 01 00 a0 00 79 00 2a 8c ff ae 81 01 00'
    ),'LS 203, muelle')
    require(timer.data(83,140)==h('9c6000 80 fc00006000 280000f5ff 9c6100 a0'),'SC 140')


if __name__=='__main__':
    sky()
    portrait()
    other_sounds()
    mechanisms()
    sign()
    ships()
