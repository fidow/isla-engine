"""Selector de Dar en SC 2 y desvíos de la carpa, de Herman y del mono."""
from struct import pack
from unicorn.x86_const import UC_X86_REG_SP,UC_X86_REG_SI

from analizar import ROOT
from bloques import require,children
from reloj_mirador import DS
from cursor_dos import Panel
from hermanos import measure


class Give(Panel):
    def __init__(self):
        super().__init__()
        self.var(1,1)
        self.var(8,12)
        # Reunir por separado la anchura, las clases y el selector. No se
        # deduce de ello que el controlador de la sala sea el de SC 1.
        self.script(51,'LS_0207',0x119a)
        self.script(51,'LS_0204',0x5)
        self.script(51,'LS_0204',0x21)
        require(all(self.word(0x4fe2+2*k)==24 for k in (1,3,4)),'ancho inicial')
        self.script(51,'LS_0204',0x4c)
        self.script(51,'LS_0204',0x53)
        self.script(36,'EX',0x14)
        require(self.var(116)==10,'selector de EX 36')
        # La tabla de guiones residentes evita búsquedas en disco.
        data=(ROOT/'MONKEY/000.LFL').read_bytes()
        count=next(b for _,k,b in children(data,0) if k==b'0S')[6]
        self.byte(0x4e00,count)
        self.put(0x44fa,0xd000)
        self.put(0x2ecc,0xd400)
        self.cpu.mem_write(DS+0xd000,bytes([1])*(4*count))

    def byte(self,addr,value):
        self.cpu.mem_write(DS+addr,bytes([value]))

    def inventory(self,item):
        # Un objeto en el inventario del emisor con su OC de disco intacto.
        self.byte(0x456a+item,1)
        self.put(0x34c4,item)
        self.put(0x3564,0)
        self.put(0x3566,0x4300)
        origin={333:41,312:25,497:38}[item]
        self.cpu.mem_write(0x43000,self.blocks[origin,f'OC_{item:04}'][2])

    def target_script(self,room,actor,item,x):
        self.byte(0x6000,0)
        self.var(4,room)
        self.byte(0x4f78,room)
        for i,px,y in [(1,243,135),(actor,x,138)]:
            self.put(0x3d1a+2*i,px)
            self.put(0x3d8e+2*i,y)
            self.byte(0x5be7+i,room)
        self.inventory(item)
        for i,v in enumerate((3,item,actor)):
            self.put(0x6240+2*i,v)
        pc=self.script(10,'SC_0002',0x3a,(0xbe,0xc4,0x230))
        require(pc==0xbe,'acercarse al actor')
        # Continuar desde el final de la marcha con coordenadas fijas.
        pc=self.script(10,'SC_0002',0xc4,(0x13d,0xfe,0x137,0x127))
        if pc!=0x127:
            return pc
        # Despachar startScript(Var[116]) y detenerse tras copiar los
        # argumentos a la ranura de destino, antes de ejecutar el guion.
        self.run(0x64fe,0x6c96)
        slot=self.cpu.reg_read(UC_X86_REG_SI)
        script=self.word(0x60ca+2*slot)
        args=[self.word(0x6240+34*slot+2*i) for i in range(4)]
        require(args==[item,1,actor,0],('argumentos',script,args))
        if script==10:
            self.byte(0x6000,slot)
            self.script(10,'SC_0010',5,(0xf,))
            require(self.word(0x6246+34*slot)==10,'gesto por omisión')
            self.byte(0x6000,0)
        self.byte(0x6052+slot,0)
        return script


    def circus(self,actor,x,face,pose):
        # Volver a la entrada ordinaria de la carpa. El traje 27 da las
        # franjas seleccionables que consulta LS 200 en la coordenada del clic.
        strips,top,bottom=measure(actor,x,face,pose,False)
        self.cpu.mem_write(DS+0x209a,pack('<160H',*strips))
        self.byte(0x2e96+actor,top)
        self.byte(0x36a4+actor,bottom)
        self.script(51,'LS_0207',0xdac)
        for item,stop in [(333,0x39),(497,0x90)]:
            self.inventory(item)
            self.var(107,3)
            self.var(108,item)
            self.var(110,0)
            self.script(10,'SC_0004',0x3d5,(0x3e6,))
            require(self.var(110)==132,'Dar')
            self.var(20,x)
            self.var(21,110)
            self.byte(0x4fde,1)
            self.put(0x3b9c,144)
            self.put(0x3eaa,110)
            self.put(0x3d74,x-64)
            self.put(0x21da,0x8000)
            self.run(0xa8c0,0xa8b9)
            controller=self.word(self.cpu.reg_read(UC_X86_REG_SP)+2)
            require(controller==200,('controlador',controller))
            for i in range(3):
                self.put(0x6240+2*i,self.word(0x3d4c+2*i))
            pc=self.script(51,'LS_0200',0,(0x21,0xbd,0x128))
            require(pc==0x21 and self.word(0x6246)==actor,('hermano',actor,pc))
            require(self.script(51,'LS_0200',0x32)==stop,('casco',item))



def check():
    s=Give()
    for actor,x,face,pose in [(3,212,1,1),(4,283,0,6)]:
        require(s.target_script(51,actor,333,x)==10,'SC 10 preparada')
        require(s.word(0x624e)==40,'distancia de entrega')
        require(s.target_script(51,actor,333,284)==0x13d,'fuera de alcance')
        require(s.target_script(51,actor,312,x)==0xfe,'entrada de objeto')
        s.circus(actor,x,face,pose)
    print('Dos llamadas preparadas a SC 10. Clics de carpa por LS 200 para ambos hermanos.')
    for actor,room,ls,pc in [(3,36,200,0),(4,25,200,0x23)]:
        s.script(room,f'LS_{ls:04}',pc)
        require(s.target_script(room,actor,497,263)==0x137,'inicializar otro actor')
    for room,ls,selector,pc,exit_pc in [(1,200,0x15d,0x38,0x3a),(11,206,0xac,0x44,0x2f),
            (12,209,0xf,0x31,0x19),(40,202,0x8b,0x38,0x19),(80,202,0x93,0x51,0x15)]:
        local=f'LS_{ls:04}'
        # Posiciones y objeto preparados para aislar la salida de SC 2.
        s.script(room,local if room==12 else 'EN',selector)
        s.script(room,local,pc)
        require(s.target_script(room,7,497,263)==93,('Herman',room))
        s.script(20,'SC_0094',0)
        require(s.target_script(room,7,497,263)==0x137,'despedida de Herman')
        # Salir de la sala sin agotar la visita, después volver a usar el
        # actor 7 en la aldea. Init quita la antigua clase de entrega.
        s.script(room,local,pc)
        s.script(room,'EX',exit_pc)
        s.script(room,'EX',exit_pc+3)
        require(s.var(116)==10 and not s.cpu.mem_read(DS+0x5be7+7,1)[0],('salida',room))
        s.script(25,'LS_0218',0)
        require(s.target_script(25,7,497,263)==0x137,'Herman en la aldea')
    s.script(21,'EN',0x20)
    s.script(21,'EN',0x43)
    s.script(21,'EN',0x67)
    require(s.target_script(21,2,497,263)==202,'mono en el claro')
    s.script(21,'EX',0)
    s.script(21,'EX',0x15)
    require(s.var(116)==10 and s.target_script(20,2,497,263)==0x137,'salida del claro')
    print('Cinco visitas de Herman por SC 93, mono por LS 202, salidas y reinicios de actor.')


if __name__=='__main__':
    check()
