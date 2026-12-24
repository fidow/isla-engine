"""Fuentes de los bocadillos, las opciones y los textos especiales de la copia local.

Ejecutar desde la raíz con python -B research/fuentes_comercio.py. Se miden
los glifos a la entrada de ACAA. El argumento opcional es el binario de
prueba de tests/marcha_sala.cpp para cotejar los píxeles. Las posiciones y las selecciones de diálogo
son de prueba y no se ejecutan los recorridos entre esas instrucciones.
"""
import re
import subprocess
import sys
from collections import Counter
from struct import pack
from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_DS,UC_X86_REG_SS,UC_X86_REG_SP,UC_X86_REG_IP,UC_X86_REG_CS,UC_X86_REG_BP,UC_X86_REG_SI,UC_X86_REG_AX,UC_X86_REG_DX
from analizar import ROOT,unpack
from bloques import index_disks,require

DS=0x197b0

def source(blocks,room,code):
    data=blocks[room,code][2]
    skip=7 if code.startswith('LS_') else 0 if code.startswith('OC_') else 6
    return data[skip:]

def literal_fonts(blocks):
    # Localizar las instrucciones por los listados y comprobar sus tres
    # bytes en disco. No se presupone que todas las ramas sean alcanzables.
    sites=Counter()
    for path in (ROOT/'src/salas').rglob('*.sc'):
        script=path.read_text('latin1')
        if 'InitCharset(' not in script:continue
        room=int(next(q[3:] for q in path.parts if q.startswith('LF_')))
        raw=source(blocks,room,path.stem)
        for line in script.splitlines():
            if 'InitCharset(' not in line:continue
            call=re.fullmatch(r'([A-F0-9]+): InitCharset\((\d+)\);',line)
            require(call is not None, (path,line))
            pc=int(call[1],16)
            n=int(call[2])
            require(raw[pc:pc+3]==bytes([0x2c,13,n]),(path,pc,n))
            sites[n]+=1
    require(sites=={1:8,2:36,3:1,4:21},sites)
    print('InitCharset en disco',dict(sorted(sites.items())))

class Fonts:
    def __init__(self):
        raw,_=unpack((ROOT/'MONKEY/MONKEY.EXE').read_bytes())
        self.blocks=index_disks(ROOT/'MONKEY')
        c=self.cpu=Uc(UC_ARCH_X86,UC_MODE_16)
        c.mem_map(0,0x90000)
        c.mem_write(0,raw)
        c.reg_write(UC_X86_REG_DS,DS>>4)
        c.reg_write(UC_X86_REG_SS,DS>>4)
        self.draw=False
        # Dos superficies VGA y la máscara. Mantener la salida de ACAA,
        # omitiendo solo la selección de superficie y el aviso de región.
        c.mem_map(0x90000,0x30000)
        c.mem_write(0xacb2,b'\xeb\x27')
        c.mem_write(0xe4c6,b'\xcb')
        self.put(0x6f70,0x9000)
        self.put(0x6f90,0xa000)
        self.put(0x6f80,0xb000)
        self.put(0x4ec2,65535)
        c.mem_write(DS+0x3ba0,b'\1')
        c.mem_write(0xb0006,bytes([254])*(320*144))
        self.frames=[]
        self.faces=[]
        # Las cuatro fuentes permanecen residentes. InitCharset elige la activa.
        for face in range(1,5):
            seg=0x4000+face*0x1000
            self.put(0x6f92+4*face,0)
            self.put(0x6f94+4*face,seg)
            c.mem_write(seg*16+6,(ROOT/f'MONKEY/90{face}.LFL').read_bytes()[21:])
        def skip(cpu,addr,size,goal):
            cpu.reg_write(UC_X86_REG_IP,goal)
        def glyph(cpu,addr,size,data):
            self.faces.append((self.word(0x7762),self.byte(0x563f)))
            if not self.draw:cpu.reg_write(UC_X86_REG_IP,0x65a6)
        c.hook_add(UC_HOOK_CODE,glyph,None,begin=0xacaa,end=0xacaa)
        # Un búfer para cada prueba de VerbOps. Se omiten el gestor de
        # memoria, la limpieza del rectángulo y el resaltado bajo el cursor.
        def reserve(cpu,addr,size,data):
            cpu.reg_write(UC_X86_REG_AX,0)
            cpu.reg_write(UC_X86_REG_DX,0x4800)
            cpu.reg_write(UC_X86_REG_IP,0x65a6)
        c.hook_add(UC_HOOK_CODE,reserve,None,begin=0x5778,end=0x5778)
        for start,end in ((0x56dc,0x65a6),(0xb6ac,0x65a6),(0xb75e,0x65a6)):
            c.hook_add(UC_HOOK_CODE,skip,end,begin=start,end=start)
        self.run(0x8bf,0x8cb)
        c.reg_write(UC_X86_REG_SI,0)
        self.run(0x9fd,0xa29)
        for actor in range(1,13):
            c.mem_write(DS+0xf000,pack('<4H',0x4444,0,actor,1))
            self.run(0xa62,0x4444)
            require(self.byte(0x3db4+actor)==0,'inicializar actor')
        self.put(0x7732,1)
        self.put(0x7740,12)
        self.put(0x3b9c,144)
        for addr in (0x3950,0x21dc,0x30d2):self.put(addr,160)
        for pc in (0x5b,0x655,0x65a):
            self.op(10,'SC_0001',pc)
        self.op(10,'SC_0007',5)
        self.op(10,'SC_0007',0xa)
        require(self.word(0x742a)==2,'SC 1')
        c.mem_write(DS+0x769c,bytes(32))
        self.put(0x6240,5)
        c.mem_write(DS+0x6000,b'\0')
        self.op(10,'SC_0017',0,0x172)
        c.mem_write(DS+0x6000,b'\xff')
        self.rows()

    def rows(self):
        require(self.word(0x742a)==2,'restaurar la fuente tras SC 17')
        for i in range(1,10):
            require((self.byte(0x769c+i),self.byte(0x5980+i))==(119+i,1),('opción',i))

    def put(self,addr,value):
        self.cpu.mem_write(DS+addr,pack('<H',value&65535))

    def byte(self,addr):
        return self.cpu.mem_read(DS+addr,1)[0]

    def word(self,addr):
        return int.from_bytes(self.cpu.mem_read(DS+addr,2),'little')

    def run(self,start,end):
        c=self.cpu
        c.reg_write(UC_X86_REG_CS,0)
        c.reg_write(UC_X86_REG_BP,0xf100)
        c.reg_write(UC_X86_REG_SP,0xf000)
        try:
            c.emu_start(start,end,count=500000)
        finally:
            here=c.reg_read(UC_X86_REG_IP)
            require(here==end,('ejecución',hex(start),hex(here),hex(self.word(0x6f5a))))

    def op(self,room,code,pc,until=None):
        self.cpu.mem_write(0x40000,source(self.blocks,room,code))
        self.cpu.mem_write(DS+0x6f5a,pack('<HH',pc,0x4000))
        for _ in range(200):
            self.run(0x64fe,0x652a)
            if until is None or self.word(0x6f5a)==until:return
        raise RuntimeError((room,code,pc,until))

    def configure(self,room,actor):
        self.op(10,'SC_0007',0xa)
        ink,setup={
            (30,11):(13,[(200,7)]),
            (35,3):(12,[(200,0),(200,11)]),
            (59,3):(13,[(201,0)]),
            (35,10):(10,[(216,0x12),(216,0x55d)]),
            (37,8):(12,[(203,0),(203,11)]),
            (28,3):(14,[(204,0x5a),(220,0x10),(221,0x16),(220,0x2f)])}[room,actor]
        self.cpu.mem_write(DS+0x5be7+actor,b'\0')
        for local,where in setup:
            self.op(room,f'LS_{local:04}',where)
        require(not self.byte(0x3db4+actor),'fuente de actor')
        # Omitir las poses de boca sin modificar TalkColor ni la fuente.
        self.cpu.mem_write(DS+0x3d34+actor,b'\0')
        return ink

    def measure(self,room,code,pc,face,actor=None):
        self.faces.clear()
        self.op(room,code,pc)
        faces={n for _,n in self.faces}
        require(faces=={face},(room,code,hex(pc),faces))
        if actor is not None and actor<128:
            require({a for a,_ in self.faces}=={actor},('hablante',actor))
        return len(self.faces)

    def speech(self,room,code,pc,actor,face=2,x=160,y=122):
        self.cpu.mem_write(DS+0x4f78,bytes([room,room]))
        self.put(0x7738,room)
        if actor<128:
            self.cpu.mem_write(DS+0x5be7+actor,bytes([room]))
            self.put(0x3d1a+actor*2,x)
            self.put(0x3d8e+actor*2,y)
        return self.measure(room,code,pc,face,actor)

    def raster(self,room,code,pc,actor,x=160,y=122):
        self.draw=True
        self.put(0x4ec2,65535)
        self.cpu.mem_write(0x90006,bytes([254])*(320*144))
        self.cpu.mem_write(0xa0006,bytes(40*144))
        n=self.speech(room,code,pc,actor,x=x,y=y)
        self.draw=False
        frame={i:c for i,c in enumerate(self.cpu.mem_read(0x90006,320*144)) if c!=254}
        mask=bytearray(40*144)
        for i in frame:mask[i//8]|=128>>(i%8)
        require(mask==self.cpu.mem_read(0xa0006,len(mask)),('máscara',room,code,pc))
        return n,frame

    def choice(self,room,code,pc,face=1,row=0):
        for k,v in ((100,120+row),(228,145+row*8),(229,49+row)):
            self.put(0x7730+2*k,v)
        return self.measure(room,code,pc,face)



def compare(motor,frames):
    inputs=[]
    for x,y,camera,ink,raw,_ in frames:
        codes=list(map(ord,raw.decode('cp850')))
        inputs.append(' '.join(map(str,(x,y,camera,ink,len(codes),*codes))))
    result=subprocess.run([motor,'--texto'],input='\n'.join(inputs)+'\n',
                          text=True,capture_output=True,check=True)
    for case,data in zip(frames,result.stdout.splitlines(),strict=True):
        values=iter(map(int,data.split()))
        actual=dict(zip(values,values,strict=True))
        require(actual==case[-1],('píxeles C++',case[:4],len(actual),len(case[-1])))
    print('Coinciden las siete impresiones VGA de actores y sus contornos en C++')


def check(motor=None):
    p=Fonts()
    literal_fonts(p.blocks)
    # Frase del interlocutor, opción de la lista y respuesta del protagonista.
    # Cada instrucción se elige por separado, sin atribuirles una rama común.
    for room,code,pc,actor,verb,reply,counts in [
        (30,'LS_0211',0x2d,11,0x68,0x404,(13,28,34)),
        (35,'LS_0218',0x5c,3,0x130,0x674,(35,20,44)),
        (59,'SC_0056',0x2d,3,0x571,0x227b,(8,37,8)),
        (35,'LS_0216',0x565,10,0x41,0x1aa7,(38,55,49)),
        (37,'SC_0060',0x46,8,0x426,0xfd,(5,30,3)),
        (28,'LS_0220',0x35,3,0x2ef,None,(57,24,None))]:
        ink=p.configure(room,actor)
        a=p.speech(room,code,pc,actor)
        require(p.byte(0x34c1)==ink,('color',room,actor))
        at={(35,10):(110,40),(28,3):(140,40)}.get((room,actor),(160,42))
        require((p.word(0x5108),p.word(0x536c))==at,('posición',room,actor))
        b=p.choice(room,code,verb)
        c=p.speech(room,code,reply,1) if reply is not None else None
        require((a,b,c)==counts,(room,code,a,b,c))
        print(room,code,'glifos en voz 2, opción 1 y respuesta 2',a,b,c)

    # Repetir las páginas de checkTradeSpeech y otra altura de la manija.
    # El temporizador no cuenta los espacios sustituidos por cambios de fila.
    for room,code,pc,actor,x,y,camera,count,breaks in [
        (30,'LS_0212',0x147,11,289,135,0,26,1),(30,'LS_0207',0xdd,11,289,135,0,58,2),
        (35,'LS_0218',0x3af,3,323,117,80,43,1),(59,'SC_0056',0x12a,3,325,118,0,33,1),
        (37,'LS_0207',0x79,8,200,139,160,28,1),(37,'LS_0205',0xbb,8,260,139,160,33,1),
        (37,'LS_0205',0xbb,8,299,130,160,34,0)]:
        ink=p.configure(room,actor)
        for addr in (0x3950,0x21dc,0x30d2):
            p.put(addr,160+camera)
        n,frame=p.raster(room,code,pc,actor,x,y)
        require(n==count and p.word(0x5978)==60+3*n,(room,code,pc,n))
        require((p.word(0x5108),p.word(0x536c))==(min(240,max(80,x-camera)),y-80),'pies')
        require(p.byte(0x34c1)==ink,('color',room,actor))
        final=bytes(p.cpu.mem_read(DS+0x2fd2,n+breaks))
        require(final.count(13)==breaks,'saltos')
        raw=source(p.blocks,room,code)[pc+3:pc+3+len(final)]
        require(final.replace(b'\r',b' ')==raw,'texto sin dividir')
        p.frames.append((x,y,camera,ink,raw,frame))
        print(room,code,f'{pc:04X}','glifos',n,'contador',p.word(0x5978),'píxeles',len(frame))
    for addr in (0x3950,0x21dc,0x30d2):
        p.put(addr,160)
    if motor:compare(motor,p.frames)

    # Los tres Print(255, " ") del salto de Stan deben borrar la tinta
    # anterior aun cuando el contador de mensaje conserve un espacio.
    for pc,next_pc in [(0xfa,0xff),(0x493,0x498),(0x3e6c,0x3e71)]:
        p.configure(59,3)
        n,ink=p.raster(59,'SC_0056',0x2d,3)
        require(n==8 and len(ink)==382,'saludo antes del borrado')
        p.draw=True
        p.speech(59,'SC_0056',pc,255)
        p.draw=False
        require((p.word(0x6f5a),p.word(0x5978))==(next_pc,63),('espacio',pc))
        require(p.cpu.mem_read(0x90006,46080)==bytes([254])*46080 and
                not any(p.cpu.mem_read(0xa0006,5760)),('borrado de tinta y máscara',pc))
    print('SC 56, los tres espacios borran los 382 píxeles y la máscara del saludo')

    # Los comentarios con posición explícita no usan los pies del actor.
    sys.path.insert(0,str(ROOT/'tests'))
    from tipografia import speech_pattern,speech_width
    extra=0
    p.cpu.mem_write(DS+0x6000,b'\0')
    p.put(0x7730+2*140,197)
    p.put(0x7730+2*141,59)
    for room,code,pc,x,y,center,ink in [
        (59,'LS_0200',0x12,153,52,0,4),(59,'LS_0200',0x30,131,65,0,12),
        (59,'LS_0200',0x4e,171,70,0,4),(37,'LS_0205',0x2a,210,67,1,10),
        (35,'LS_0201',0x39,152,70,1,10),
        (37,'SC_0060',0x12de,197,59,1,7),(37,'SC_0060',0x184d,197,59,1,7)]:
        p.op(10,'SC_0007',0xa)
        if code.startswith('LS_'):
            p.put(0x7734,268 if room==59 else 320)
            p.op(room,code,pc-11)
        n,frame=p.raster(room,code,pc,255)
        text=bytes(p.cpu.mem_read(DS+0x2fd2,n)).decode('cp850')
        rx=x if center else x+(speech_width(text)+1)//2
        expected={j*320+i:ink if c==1 else 0 for (i,j),c in speech_pattern(text,rx,y).items()}
        require(frame==expected,('plantilla',room,code,pc))
        extra+=len(frame)
        require((p.word(0x5108),p.word(0x536c),p.byte(0x4f66),p.byte(0x34c1))==
                (x,y,center,ink),(room,code,pc))
    p.cpu.mem_write(DS+0x6000,b'\xff')
    print('Máquina, loros y calavera en fuente 2, posiciones y colores verificados',extra,'píxeles')
    # Control positivo. Solo esta prueba fuerza una excepción de actor.
    p.cpu.mem_write(DS+0x3db4+11,b'\3')
    require(p.speech(30,'LS_0211',0x2d,11,3)==13,'excepción de actor')
    p.cpu.mem_write(DS+0x3db4+11,b'\0')
    p.op(51,'LS_0207',0xf6e)
    p.op(51,'LS_0207',0xf74)
    p.op(51,'LS_0207',0xf7c)
    require(p.choice(51,'LS_0207',0xf98,3)==28,'carpa 120')
    require(p.choice(51,'LS_0207',0xfe6,3,1)>0,'carpa 121')
    p.op(51,'LS_0207',0x102b)
    require(p.speech(30,'LS_0211',0x2d,11)==13,'retorno a la fuente 2')
    p.op(10,'SC_0017',0x1fe,0x2b5)
    p.rows()
    require(p.choice(30,'LS_0211',0x68)==28,'opciones con flechas')
    p.op(10,'SC_0022',0)
    require(p.choice(10,'SC_0022',3)==5,'verbo Abrir')
    p.op(10,'SC_0022',0x33a)
    print('Carpa 3, opciones de SC 17 y panel de SC 22 en 1, vuelta a 2')

    # El actor 254 imprime directamente. El 255 usa el gestor de mensajes.
    for room,code,init,pc,actor,face in [
        (36,'LS_0201',0xca,0xcd,254,1),(84,'EN',0x22,0x2b,254,1),
        (63,'EN',0x22,0x25,254,1),(89,'SC_0127',0xbf,0xc2,254,1),
        (53,'LS_0210',0x272,0x275,255,4),(43,'SC_0057',0x1407,0x140b,255,4),
        (64,'LS_0200',0x51,0x54,255,4),(10,'SC_0149',0x105,0x108,255,4),
        (38,'SC_0117',0xb,0x13,255,4),(78,'SC_0129',0x110,0x118,255,4),
        (89,'SC_0127',0x7e,0x81,254,4),(14,'SC_0105',0x11d,0x120,255,4),
        (97,'SC_0119',0x10,0x29,255,4),(70,'SC_0167',0x1b,0x1e,255,4),
        (25,'SC_0168',0xf,0x16,255,4)]:
        p.op(room,code,init)
        n=p.speech(room,code,pc,actor,face)
        print(room,code,f'{pc:04X}','fuente',face,'glifos',n)


if __name__=='__main__':
    check(sys.argv[1] if len(sys.argv)>1 else None)
