"""R37, R39 y R159. Comprobar destinos dentro del intérprete de la copia.

No se ejecutan los cuerpos lanzados. Se inspecciona la petición en 6BAE,
la ranura en 6C96 y los argumentos antes de cederle el control. Las
escrituras de los guiones se ejecutan en memoria, fuera de una partida.
"""
from collections import Counter, defaultdict
from struct import pack
import re

from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_SP, UC_X86_REG_SI

from bloques import root, children, require
from cursor_dos import Panel, DS
from fuentes_comercio import source


# Puntos que leen un controlador global, seguidos de la llamada al despachador.
CALLBACKS = {27: [(0x16e0,0x16f3),(0x178b,0x17a2)], 28: [(0x36ea,0x36fa)],
             29: [(0x374d,0x375d)], 30: [(0x3768,0x3778)], 31: [(0x37cb,0x37db)],
             32: [(0xa8a7,0xa8b9)], 33: [(0xabd8,0xabeb)], 34: [(0x6d7f,0x6d91)],
             35: [(0x84f7,0x850a)], 36: [(0x8554,0x8567)]}
SELECTORS = {(10,'SC_0002',0x127):116, (33,'SC_0047',0x35):192,
             (80,'OC_0843',0x7c):242, (80,'OC_0843',0xc4):242,
             (88,'SC_0070',0x84):0x4001}


class Calls(Panel):
    def __init__(self):
        super().__init__()
        self.byte(0x6000,0)
        data = (root/'MONKEY/000.LFL').read_bytes()
        count = next(b for _,k,b in children(data,0) if k == b'0S')[6]
        self.byte(0x4e00,count)
        self.put(0x44fa,0xd000)
        self.put(0x2ecc,0xd400)
        self.cpu.mem_write(DS+0xd000,bytes([1])*(4*count))
        self.cpu.mem_write(DS+0x6052,bytes(20))
        self.var(1,1)
        self.var(8,12)
        self.requests = []

        def observe(cpu, *args):
            sp = cpu.reg_read(UC_X86_REG_SP)
            self.requests.append((self.word(sp)-3,self.word(sp+4)))

        self.cpu.hook_add(UC_HOOK_CODE,observe,begin=0x6bae,end=0x6bae)

    def byte(self,at,v):
        self.cpu.mem_write(DS+at,bytes([v]))

    def launch(self,room,code,pc):
        self.cpu.mem_write(0x40000,source(self.blocks,room,code))
        self.current = room,code
        self.cpu.mem_write(DS+0x6f5a,pack('<HH',pc,0x4000))
        return self.dispatch(0x64fe,0x7705)

    def dispatch(self,entry,site):
        old = len(self.requests)
        self.run(entry,0x6c96)
        slot = self.cpu.reg_read(UC_X86_REG_SI)
        n = self.word(0x60ca+2*slot)
        args = tuple(self.word(0x6240+34*slot+2*i) for i in range(4))
        require(self.requests[old:]==[(site,n)], ('petición',hex(site),self.requests[old:]))
        self.byte(0x6052+slot,0)
        return n,args

    def params(self,*args):
        self.byte(0x6000,0)
        self.cpu.mem_write(DS+0x6240,pack('<17H',*args,*([0]*(17-len(args)))))


def binary(m):
    # No requiere que cada byte de la imagen sea una instrucción. Retener
    # también candidatos en datos y comprobar el contexto de cada uno.
    image = bytes(m.cpu.mem_read(0,0x197b0))
    near = {i for i,b in enumerate(image[:65536]) if b in (0xe8,0xe9) and
            (i+3+int.from_bytes(image[i+1:i+3],'little'))%65536==0x6bae}
    far = {i for i,b in enumerate(image) if b in (0x9a,0xea) and
           (int.from_bytes(image[i+1:i+3],'little')+16*int.from_bytes(image[i+3:i+5],'little'))==0x6bae}
    expected = {p for sites in CALLBACKS.values() for _,p in sites}|{0x39a,0x7705,0x778d}
    require(near==expected and not far and all(image[p-1:p+1]==b'\x0e\xe8' for p in near),
            ('llamadas directas',near,far))
    require(image[0x394:0x398]==b'\xb8\x01\x00\x50','arranque de SC 1')
    # Controles positivos. Verificar que todas las rutas de entrada
    # aceptarían los tres números si se los proporcionara la memoria.
    for variable,sites in CALLBACKS.items():
        for entry,site in sites:
            for n in (10,13,202):
                m.var(variable,n)
                require(m.dispatch(entry,site)[0]==n,('testigo',variable,n))
            m.var(variable,0)
    print(len(near),'llamadas directas a 6BAE. Once leen controladores en las variables 27–36.')


def listings():
    result = {}
    for path in (root/'src/salas').rglob('*.sc'):
        room = int(next(p.name[3:] for p in path.parents if p.name.startswith('LF_')))
        result[room,path.stem] = {int(l[:4],16):l[6:] for l in path.read_text('latin1').splitlines()[2:]
                                  if re.match('^[A-F0-9]{4}: ',l)}
    return result


def handlers(m, programs):
    assigned = defaultdict(set)
    saved, indirect, ranges = [], {}, []
    counts = Counter()
    for (room,name),lines in programs.items():
        for pc,line in lines.items():
            literal = re.match(r'(VAR_\w+_SCRIPT|Var\[(?:116|192|242)\]) = (.+);',line)
            if literal:
                raw = source(m.blocks,room,name)[pc:pc+5]
                var = int.from_bytes(raw[1:3],'little')
                require(var in (*CALLBACKS,116,192,242),('selector',room,name,pc))
                if literal[2].isdecimal():
                    n = int(literal[2])
                    require(raw==pack('<BHH',0x1a,var,n),('literal',room,name,pc))
                    m.script(room,name,pc)
                    require(m.var(var)==n,('escritura',room,name,pc))
                    assigned[var].add(n)
                    counts[var] += 1
                else:
                    saved.append((room,name,pc,var,literal[1],literal[2]))
            if re.match(r'(?:startScript|chainScript)\((?![0-9])',line):
                raw = source(m.blocks,room,name)[pc:pc+3]
                require(raw[0] in (0x8a,0xea),('llamada',room,name,pc))
                indirect[room,name,pc] = int.from_bytes(raw[1:3],'little')
            seq = re.match(r'setVarRange\(Var\[(\d+)\],(\d+),',line)
            if seq:
                first,count = map(int,seq.groups())
                m.script(room,name,pc)
                ranges.append(range(first,first+count))
    require(indirect==SELECTORS,indirect)
    require(len(ranges)==10 and all(not set(r).intersection((*CALLBACKS,116,192,242)) for r in ranges),
            'setVarRange')
    require(not any({10,13}&assigned[v] for v in CALLBACKS),assigned)
    require({v for v in CALLBACKS if 202 in assigned[v]}=={27,32,33},assigned)
    require(assigned[116]=={10,93,202} and assigned[192]=={200,208} and
            assigned[242]=={0,154,200},assigned)

    # Comprobar que los puntos de recuperación copian el valor que guardó
    # el mismo guion. En LF 72 el emparejamiento cruza de EN a EX.
    restores = 0
    for room,name,pc,var,target,param in saved:
        origin = 'EN' if (room,name)==(72,'EX') else name
        lines = programs[room,origin]
        prior = [(i,l) for i,l in lines.items() if re.match(r'^(?:Exprmode )?'+re.escape(param),l)]
        require(len(prior)==1 and prior[0][1]==f'{param} = {target};',('origen',room,name,prior))
        for value in sorted(assigned[var]):
            m.params()
            m.var(var,value)
            m.script(room,origin,prior[0][0])
            m.var(var,0)
            m.script(room,name,pc)
            require(m.var(var)==value,('restaurar',room,name,pc,value))
            restores += 1
    print(sum(counts.values()),'escrituras literales,',len(saved),'restauraciones,',
          restores,'pares probados y',len(ranges),'bloques de setVarRange.')
    return assigned


def dynamic(m, assigned):
    # El bloqueo y la precarga en la tabla de recursos residentes no
    # crean una ranura ni solicitan un comienzo de SC 13.
    before = len(m.requests)
    m.script(10,'SC_0001',0x581,(0x587,))
    require(m.cpu.mem_read(DS+0xd400+13,1)[0]&128 and len(m.requests)==before and
            not any(m.cpu.mem_read(DS+0x6052,20)), 'residencia de SC 13')
    destinations = set()
    for room,script,pc,n in [(85,'SC_0111',0x5b,200),(61,'SC_0113',0x36,58)]:
        m.params(0,0,0,7)
        target,args = m.launch(room,script,pc)
        require(target==70 and args[1]==n,('SC 70',target,args))
        m.params(*args)
        require(m.script(88,'SC_0070',0x7f)==0x84,'filtro SC 70')
        require(m.launch(88,'SC_0070',0x84)[0]==n,'argumento SC 70')
        destinations.add(n)
    for where,var in SELECTORS.items():
        values = assigned[var] if var!=0x4001 else destinations
        for n in sorted(values|{10,13,202}):
            m.params(3,333 if var!=0x4001 else n,4,1)
            if var!=0x4001:
                m.var(var,n)
            if var==242:
                guard = where[2]-5
                dest = m.script(*where[:2],guard)
                require(dest==(where[2] if n else guard+15),('catalejo',guard,n,dest))
                if not n:
                    continue
            target,args = m.launch(*where)
            require(target==n, ('destino',where,target,n))
            if var==116:
                require(args==(333,1,4,0),args)
        print(where[1],f'{where[2]:04X}', sorted(values), 'con filtro de cero' if var==242 else '')


def check():
    m = Calls()
    binary(m)
    assigned = handlers(m,listings())
    dynamic(m, assigned)


if __name__ == '__main__':
    check()
