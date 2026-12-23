"""Órdenes, clases y botones de SC 4, SC 12 y SC 23 en la copia local."""
import json
from itertools import combinations
from struct import pack
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_AX, UC_X86_REG_IP, UC_X86_REG_SP

from analizar import ROOT
from bloques import children, require
from reloj_mirador import DS, message_clock
from seleccion_dos import SeleccionDOS


class Panel:
    def __init__(self):
        self.cpu,self.blocks,self.run,self.word,_=message_clock()
        # Inicializar la tabla de franjas, las 24 clases y el propietario de cada objeto.
        self.run(0x874,0x889)
        data=(ROOT/'MONKEY/000.LFL').read_bytes()
        directory=next(b for _,k,b in children(data,0) if k==b'0O')
        for obj in range(1000):
            p=8+4*obj
            self.cpu.mem_write(DS+0x228a+3*obj,directory[p:p+3])
            self.cpu.mem_write(DS+0x456a+obj,directory[p+3:p+4])
        # Para medir las tintas de VerbOps se omiten la reserva del texto
        # y la operación de vídeo. El intérprete analiza los argumentos.
        def skip(cpu,address,size,goal):
            cpu.reg_write(UC_X86_REG_IP,goal)
        for start,end in ((0x9563,0x95d9),(0x90ed,0x9104)):
            self.cpu.hook_add(UC_HOOK_CODE,skip,end,begin=start,end=start)
        self.cpu.mem_write(DS+0x769c,bytes(range(30))+bytes([100]))
        self.current=None

    def put(self,addr,value):
        self.cpu.mem_write(DS+addr,pack('<H',value&65535))

    def var(self,k,value=None):
        addr=0x7730+2*k
        if value is not None:
            self.put(addr,value)
        return self.word(addr)

    def script(self,room,name,pc,end=()):
        key=room,name
        if key!=self.current:
            block=self.blocks[key][2]
            skip=7 if name.startswith('LS_') else 0 if name.startswith('OC_') else 6
            self.cpu.mem_write(0x40000,block[skip:])
            self.current=key
        self.cpu.mem_write(DS+0x6f5a,pack('<HH',pc,0x4000))
        for _ in range(240):
            self.run(0x64fe,0x652a)
            pc=self.word(0x6f5a)
            if not end or pc in end:
                return pc
        raise ValueError((key,pc,end))

    def color(self,slot=30):
        return self.cpu.mem_read(DS+0x3dc6+slot,1)[0]

    def actor(self,x,y):
        self.cpu.reg_write(UC_X86_REG_SP,0xf000)
        self.cpu.mem_write(DS+0xf000,pack('<HHHH',0x4444,0,x,y))
        self.run(0x4924,0x4444)
        return self.cpu.reg_read(UC_X86_REG_AX)

    def target(self,room,verb,obj):
        self.var(4,room)
        self.var(107,verb)
        self.var(110,132 if verb==3 else 0)
        self.put(0x6240,obj)
        self.script(10,'SC_0023',0x3f,(0xc0,))
        return self.word(0x6240)


def actors():
    p=Panel()
    cpu=p.cpu
    x,y=178,94
    p.var(20,x)
    p.var(21,y)
    strip=0x209a+2*(x//8)
    for i in range(1,13):
        require(p.word(0x51ee+2*i)==1<<i,('máscara',i))
        cpu.mem_write(DS+0x2e96+i,bytes([93]))
        cpu.mem_write(DS+0x36a4+i,bytes([138]))
    for a,b in combinations(range(1,13),2):
        p.put(strip,(1<<a)|(1<<b))
        require(all(p.actor(x,y)==a for x in range(176,184) for y in (93,138)),('solape',a,b))
        require(all(p.actor(u,v)==0 for u,v in [(175,y),(184,y),(x,92),(x,139)]),'límites')
        cpu.mem_write(DS+0x228c+a*3,b'\x80')
        require(p.actor(x,y)==b,('oculto',a,b))
        cpu.mem_write(DS+0x228c+a*3,b'\0')
        cpu.mem_write(DS+0x2e96+a,bytes([95]))
        require(p.actor(x,y)==b,('altura',a,b))
        cpu.mem_write(DS+0x2e96+a,bytes([93]))
    # SC 23 busca el actor solo cuando la primera selección no tiene la clase.
    p.put(strip,(1<<3)|(1<<4))
    p.script(51,'LS_0204',0x4c)
    p.script(51,'LS_0204',0x53)
    require([p.target(51,3,k) for k in (0,410,408)]==[3,3,408],'orden de destino')
    cpu.mem_write(DS+0x228c+3*3,b'\x80')
    require(p.target(51,3,0)==4,'segundo hermano')
    p.put(strip,(1<<1)|(1<<4))
    require(p.actor(x,y)==1 and p.target(51,3,0)==0,'primer actor sin clase de entrega')
    p.put(strip,1<<2)
    require(p.target(21,9,0)==2 and p.target(20,9,0)==0,'mono')
    print('4924 y SC 23, 66 pares de actores, ocultación, bordes y prioridad de entrega')


def classes():
    p=Panel()
    def pair(room,obj):
        return p.target(room,3,obj),p.target(room,13,obj)
    require(pair(28,332)==(332,332),'piratas')
    p.script(28,'EN',0x47)
    require(pair(28,332)==(0,332),'cocinero')
    p.script(28,'SC_0059',0x8a1)
    require(pair(28,332)==(0,0),'fin de las preguntas')
    require(pair(25,972)==(972,0) and pair(25,310)==(310,310),'aldea')
    p.script(21,'EN',0x67)
    require(pair(21,2)==(2,0),'entregar al mono')
    p.script(21,'EX',0x15)
    require(pair(20,2)==(0,0),'salir del claro')
    for room,ls,pc in [(12,209,0x31),(1,200,0x38),(11,206,0x44),(40,202,0x38),(80,202,0x51)]:
        p.script(room,f'LS_{ls:04}',pc)
        require(pair(room,7)==(7,7),('Herman',room))
        p.script(20,'SC_0094',0)
        require(pair(20,7)==(0,0),'fin de la visita')
    p.script(70,'LS_0201',0)
    require(pair(70,923)==(0,923),'fantasma')
    s=SeleccionDOS(25)
    for obj,ls,pc,x in [(972,204,0xa,432),(310,217,6,328)]:
        require(s.hit(x,80)!=obj,('oculto',obj))
        p.script(25,f'LS_{ls:04}',pc)
        addr=DS+0x228a+3*obj
        s.cpu.mem_write(addr,bytes(p.cpu.mem_read(addr,3)))
        require(all(s.hit(i,j)==obj for i in range(x,x+72,8) for j in range(80,136,8)),('selección',obj))
        s.clase(obj,24,True)
    print('Clases de 332, 972, 310, mono, cinco visitas de Herman y fantasma. Dos áreas de 63 casillas')


def advice():
    p=Panel()
    p.var(181,0)
    p.script(37,'LS_0201',0x13)
    p.script(37,'OC_0486',0x39,(0x4f,))
    require(p.var(181)==1,'abrir la jaula')
    p.script(37,'LS_0201',0x5cf)
    p.script(37,'SC_0049',0x10b)
    p.script(37,'OC_0486',0x39,(0x4f,))
    require(p.var(181)==18,'burlar al loro')
    p.script(10,'SC_0017',0x1a4,(0x1cc,))
    def visible():
        return [i for i in range(1,30) if p.cpu.mem_read(DS+0x38e4+i,1)[0]]
    require(visible()==list(range(18,30)),'panel especial')
    p.script(10,'SC_0023',0x137,(0x142,))
    require(p.color(18)==14,'resaltado')
    p.script(37,'LS_0208',0,(0x28,))
    require(visible()==list(range(1,14)),'reponer verbos')
    for state in [0,1]:
        p.var(181,0)
        p.cpu.mem_write(DS+0x456a+713,bytes([15+(state<<4)]))
        p.script(60,'OC_0713',0x4a,(0x55,))
        require(p.var(181)==1-state,('sugerencia 713',state))
        require(p.script(60,'OC_0713',0x3b)==(0x41 if state else 0x49),'salida 592')
    print('OC 486, abrir 1 y burlar 18 en tinta 14. Doce verbos restaurados. OC 713 en ambos estados')


def ink():
    p=Panel()
    for alt in (0,1):
        p.script(65,'SC_0171' if alt else 'SC_0172',0)
        require(p.var(357)==alt,'tinta alternativa')
        for obj in (0,410):
            p.var(107,3)
            p.var(108,obj)
            p.var(109,408)
            p.var(110,132 if obj else 0)
            p.script(10,'SC_0012',0,(0x57,))
            require(p.color()==(4 if alt else 3),('frase en reposo',alt,obj))
            if obj:
                p.script(10,'SC_0004',0x482,(0x4a1,))
                require(p.color()==(12 if alt else 11),('orden enviada',alt))
            p.var(182,3)
            p.script(10,'SC_0023',0x110,(0x128,))
            require(p.color(3)==(4 if alt else 2),'restaurar la sugerencia anterior')
    print('SC 12 y SC 4, título 3/11 o 4/12. SC 23 restaura los verbos con 2 o 4')


def activate():
    p=Panel()
    for flag in (0,1):
        p.cpu.mem_write(DS+0x4d44+547//8,bytes([flag<<(547%8)]))
        for button in (1,2):
            for verb,first,link in [(10,0,0),(10,410,0),(3,410,132),(8,410,0)]:
                p.put(0x6244,button)
                p.var(107,verb)
                p.var(108,first)
                p.var(110,link)
                p.var(181,9)
                p.script(10,'SC_0004',0,(0x34,))
                use_hint=(first and verb==10) if flag else (button==2 and not link)
                require(p.var(107)==(9 if use_hint else verb),'clic y sugerencia')
    p.put(0x6240,1)
    p.var(107,10)
    for slot,stop in [(0,0x302),(100,0x30b),(101,0x36c)]:
        p.put(0x6242,slot)
        require(p.script(10,'SC_0004',0x2f6,(0x302,0x30b,0x36c,0x387))==stop,'clic sin orden')
    p.var(107,13)
    p.var(108,7)
    require(p.script(10,'SC_0004',0x387,(0x395,0x3be))==0x395,'hablar a Herman')
    p.put(0x6240,2)
    p.var(111,10)
    for verb,obj,link,dest,stop in [(0,0,0,0,0x470),(10,410,0,0,0x446),(3,410,132,0,0x4a4),
                                   (3,410,132,408,0x446),(9,410,0,0,0x446),(9,0,0,0,0x482)]:
        for i,val in enumerate([verb,obj,dest,link],107):
            p.var(i,val)
        p.put(0x624c,0)
        p.script(10,'SC_0004',0x3e6,(0x40e,))
        require(p.var(107)==(verb or 10),'verbo por omisión')
        end=p.script(10,'SC_0004',0x411,(0x444,0x446,0x470,0x482,0x4a4))
        require(end==stop,('enviar orden',verb,obj,link,dest,end))
    p.cpu.mem_write(DS+0x456a+410,b'\1')
    p.var(107,10)
    p.var(108,410)
    require(p.script(10,'SC_0004',0x411,(0x444,0x446))==0x444,'no caminar al inventario')
    prep=json.loads((ROOT/'game/objects/preposiciones.json').read_text('utf8'))
    for obj in range(1000):
        p.put(0x6240,obj)
        p.script(10,'SC_0008',0,(0x22,))
        require(p.var(105)==prep.get(str(obj),0),('enlace',obj,p.var(105)))
    print('SC 4, clics, omisión, destino y envío de orden. SC 8, 1.000 identificadores')


def scroll():
    p=Panel()
    items=[410,402,497,411,683,800,860,861,859]
    p.var(1,1)
    p.cpu.mem_write(DS+0x34c4,pack('<9H',*items))
    p.cpu.mem_write(DS+0x769c+31,bytes(range(101,109)))
    for obj in items:
        p.cpu.mem_write(DS+0x456a+obj,b'\1')
    def refresh():
        p.cpu.mem_write(DS+0x6240,bytes(26))
        p.script(10,'SC_0009',0,(0x109,))
        left=p.var(118)
        require([p.var(i) for i in range(134,140)]==items[left:left+6],('filas',left))
    # Recorrer las seis filas tanto como primer objeto como segundo.
    p.var(118,0)
    refresh()
    for slot,item in enumerate(items[:6],101):
        for second in (False,True):
            p.var(107,3)
            p.var(108,683 if second else 0)
            p.var(109,0)
            p.var(110,132 if second else 0)
            p.put(0x6240,1)
            p.put(0x6242,slot)
            p.script(10,'SC_0004',0x2f6,(0x40e,))
            require(p.var(108+second)==item and p.var(110)==132,('Dar',slot,second))
    for verb,item,link in [(3,410,132),(8,683,129)]:
        expected=[verb,item,0,link]
        for k,v in enumerate(expected,107):
            p.var(k,v)
        for key,left in [(108,1),(108,2),(108,3),(108,3),(107,2),(107,1),(107,0),(107,0)]:
            p.put(0x6240,1)
            p.put(0x6242,key)
            p.script(10,'SC_0004',0x2f6,(0x319,0x328))
            refresh()
            require(p.var(118)==left and [p.var(i) for i in range(107,111)]==expected,'conservar orden')
    for verb in (1,2,3,4,5,6,7,8,9,10,11,13,*range(18,30)):
        p.put(0x6240,1)
        p.put(0x6242,verb)
        p.script(10,'SC_0004',0x2f6,(0x387,))
        require([p.var(i) for i in range(107,111)]==[verb,0,0,0] and p.var(180)==65535,'nuevo verbo')
    print('SC 4 y SC 9, 12 selecciones, 16 pasos de inventario y 24 botones')


if __name__=='__main__':
    actors()
    classes()
    advice()
    ink()
    activate()
    scroll()
