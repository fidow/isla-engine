"""SC 129. Cerveza, repetición y disparo del traje 115 en el astillero."""
import subprocess
import sys
from balbuceo import Clock, DS, prepare, pixels, require
from reloj_sonidos import fireframes


def trace129(inc=3):
    c=Clock()
    prepare(c)
    c.segments.clear()
    c.events.clear()
    c.cpu.mem_write(DS+0x6052,bytes(20))
    c.add(78,129,1,0x32)
    setup=c.records[10,'SC_0001'][2][6:]
    code=c.records[78,'SC_0129'][2][6:]
    require(setup[0x48a:0x48f]==bytes.fromhex('1a 4c 00 64 00'),'Var[76]')
    require(code[0x60:0x6a]==bytes.fromhex('bc 4c 00 13 09 01 73 05 14 ff'),'paro y traje 115')
    # El planificador conserva las dos pasadas y el bit 537. Se miden los
    # cambios de pose sin dibujar, y luego se ejecutan en el traje de disco.
    # El cartel entre pasadas se mide por separado en cartelas_pueblo.py.
    c.cpu.mem_write(0x40000+8191,b'\x80')
    c.byte(0x4d44+537//8,0)
    c.write(0x777a,inc)
    c.write(0x3d1a+18,243)
    c.write(0x3d8e+18,104)
    for a in (0x21dc,0x3950,0x30d2): c.write(a,280)
    actions={0x32:0x3c,0x3c:0x40,0x45:0x49,0x4d:0x51,0x54:0x58,0x60:0x63,
             0x63:0x6a,0x6a:0x6d,0x78:0x7c,0x86:0x8a,0x93:0x96,0xca:0xcd,
             0xe5:0xe8,0x110:0x113,0x118:0x13b,0x13f:0x144,0x14f:0x152,0x155:8191}
    def visit(n,pc,base):
        if pc in actions:c.jump(actions[pc])
    c.on_instruction=visit
    frames=[]
    for cycle in range(460):
        c.time=3*cycle
        if cycle:
            c.write(0x2ed0,24)
            c.run(0x3e8,0x42f)
            c.run(0x43a,0x442)
        c.cpu.mem_write(0x50006,b'\xfe'*46080)
        c.run(0x649c,0x64d7)
        if c.events[-1][2]==8191:break
        c.run(0xa2cc,0xa5c6)
        if 11 in c.cpu.mem_read(0x50006,46080):
            frames.append(pixels(c,cycle*3,123,24,11))

    require(c.events[-1][2]==8191,c.events[-4:])
    starts=[t for t,_,pc in c.events if pc==0x6a]
    ends=[t for t,_,pc in c.events if pc==0x102]
    require(len(starts)==len(ends)==2 and len(frames)==8,'dos pasadas')
    require([t for t,_,pc in c.events if pc==0x60]==[81],'corte del 100')
    require(starts==[81,ends[0]+108],starts)
    require(ends=={3:[441,909],0:[408,843],9:[507,1041]}[inc],ends)
    rows=[]
    for begin,hit,end in zip([0,starts[1]],starts,ends,strict=True):
        def poses(suit,face,start,pcs,sound):
            at=[(t,code[actions[pc]-1]) for t,_,pc in c.events if start<=t<end and pc in pcs]
            require(at[0][0]==start,at)
            items=[]
            commands=[]
            for (t,pose),(next_t,_) in zip(at,at[1:]+[(end,None)],strict=True):
                count=(next_t-t)//3
                commands.append((pose,count,sound))
                items.extend([pose]*count)
            images,events=fireframes(suit,face,commands,refresh=True)
            require(events==([(end-start-123,20)] if sound else []),(at,events))
            require(all(0<=layer<3 for img in images for layer,_ in img),suit)
            return [(pose,*(dict(img).get(k,-1) for k in range(3))) for pose,img in zip(items,images,strict=True)]
        hero=poses(101,0,begin,(0x3c,0x45,0x4d,0x54,0x78,0x86),0)
        rival=poses(115,1,hit,(0x6a,0x93,0xca,0xe5),20)
        for t in range(begin,end,3):
            values=hero[(t-begin)//3]+(rival[(t-hit)//3] if t>=hit else ())
            rows.append([inc,t,*values])
    print('Incremento',inc,'pasos de voz',[r[0] for r in frames],
          'efecto 20',[t-123 for t in ends],'final',ends[-1])
    return rows,[[inc,*f] for f in frames]


def targets():
    from seleccion_dos import SeleccionDOS
    # SC 130 habilita los siete blancos. En las variantes de inventario se
    # modela la retirada de 907 con clase 24 sin ejecutar pickupObject.
    for room,target,camera in ((59,924,120),(43,939,0),(32,935,24),(83,936,0)):
        selector=SeleccionDOS(room)
        ids=(907,924,926,927) if room==59 else (target,)
        for state in range(4 if room==59 else 1):
            for obj in ids:
                inactive=bool((obj==907 and state&1) or (obj==926 and state&2))
                selector.clase(obj,24,inactive)
                if obj!=target:
                    selector.estado(obj,int(not inactive))
            hits=[selector.hit(x+camera,y) for y in range(0,144,8) for x in range(0,320,8)]
            yield [room,state,*(n if n in ids else 0 for n in hits)]


def main():
    rows=[]
    voices=[]
    for increment in (3,0,9):
        phases,text=trace129(increment)
        rows+=phases
        voices+=text
    if len(sys.argv)==2:
        output=subprocess.check_output([sys.argv[1],'--espuma'],text=True)
        def read(tag):
            return [[int(v) for v in s.split()[1:]] for s in output.splitlines() if s.startswith(tag+' ')]
        cells=0
        for actual,expected in zip(read('hit'),targets(),strict=True):
            for i,(a,b) in enumerate(zip(actual,expected,strict=True)):
                require(a==b,('selector',expected[:2],i,a,b))
            cells+=len(expected)-2
        print('Coinciden',cells,'celdas de selección del combate')
        for actual,expected in zip(read('phase'),rows,strict=True):
            require(actual==expected,(actual,expected))
        for actual,expected in zip(read('speech'),voices,strict=True):
            require(actual==expected,('texto',actual[:3],expected[:3],len(actual),len(expected)))
        print('Coinciden',len(rows),'ciclos de pose,',len(voices),'textos y',
              sum(len(r)-3 for r in voices),'píxeles con contorno')


if __name__=='__main__':
    main()
