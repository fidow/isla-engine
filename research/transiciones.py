"""Contrasta SC 6 y 7 y todas las referencias literales a las variables 101 y 113."""
import re
import struct
from bloques import index_disks, require, root


def main():
    records = index_disks(root/'MONKEY')

    def body(room,name):
        block = records[room,name][2]
        return block[0 if name.startswith('OC_') else 7 if name.startswith('LS_') else 6:]

    h = bytes.fromhex
    start = body(10,'SC_0001')
    require(start[0x614:0x623]==h('1a1c000500 1a1d000600 1a1e000700'),'SC 1 entradas y salida')
    require(start[0x7ae:0x7b3]==h('1a6f000a00'),'SC 1 orden inicial')
    require(body(10,'SC_0005')==h('700b0000 a0'),'SC 5')
    require(body(10,'SC_0006')==h('0a0bff 0a0cff 9a71002600 19fe a0'),'SC 6')
    require(body(10,'SC_0007')==h(
        '9a65000400 1a3600b0ff 14ff010f00a00008000407ff a8b6001800 fab6000302ff '
        '48650101000600 fab6000304ff 1ab6000000 a0'),'SC 7')
    require(body(10,'SC_0011')==h(
        '9a6b006f00 1a6c000000 1a6d000000 1a6e000000 1ab400ffff a0'),'SC 11')
    require(body(10,'SC_0012')==h(
        '486b0064000b00 7a64022000030306ff 6200 a86c001e00 '
        '7a6402ff056b0020ff066c0020ff056e0020ff066d0000030306ff 181600 '
        '7a6402ff056b0020ff056e0020ff066d0000030306ff 48650101000500 7a640304ff a0'),'SC 12')
    hover = body(10,'SC_0023')
    require(hover[0x110:0x128]==h('a8b6001300 fab6000302ff 48650101000600 fab6000304ff')
            and hover[0x142:0x147]==h('9ab600b500'),'SC 23')
    require(body(42,'LS_0205')[0x15b:0x16b]==h(
        '1a6f000100 0a0bff 0a0cff 1a2000d300'),'LF 42 cambia la orden por defecto')

    # Valores de comparación por orden de aparición. La primera condición de LF 25 es !=.
    expected = {
        (25,'EN',101):[27], (25,'LS_0200',101):[6,27],
        (28,'LS_0205',101):[41], (29,'LS_0200',101):[35],
        (33,'EN',101):[38,96,83,83], (34,'EN',101):[36,38],
        (35,'EN',101):[34,33,29], (48,'EN',101):[37],
        (58,'EN',101):[212], (61,'EN',101):[85,209], (65,'EN',101):[12],
        (77,'EN',101):[70], (85,'EN',101):[61,64], (58,'EN',113):[669,668]
    }
    found = {}
    writes = set()
    for (room,name),(disk,_,block) in records.items():
        if name.startswith('OI_') or len(block)==6:
            continue
        path = root/f'src/salas/DISK_{disk:04}/LE/LF_{room:04}'
        if not name.startswith('SC_'):
            path /= 'RO'
        for line in (path/(name+'.sc')).read_text('latin1').splitlines():
            if 'Var[101]' not in line and 'Var[113]' not in line:
                continue
            if (room,name) in ((10,'SC_0006'),(10,'SC_0007')):
                writes.add((name,line))
                continue
            match = re.fullmatch(r'([0-9A-F]+): unless \(Var\[(101|113)\] (==|!=) (\d+)\) goto ([0-9A-F]+);',line)
            require(match,(room,name,line))
            pc,var,op,value,dest = match.groups()
            pc,var,value = int(pc,16),int(var),int(value)
            require((op=='!=')==((room,name)==(25,'EN')),line)
            raw = struct.pack('<BHHh',0x48 if op=='==' else 8,var,value,int(dest,16)-pc-7)
            require(body(room,name)[pc:pc+7]==raw,(room,name,line))
            found.setdefault((room,name,var),[]).append(value)
    require(writes=={('SC_0006','0006: Var[113] = VAR_WALKTO_OBJ;'),
                     ('SC_0007','0000: Var[101] = VAR_ROOM;')},writes)
    require(found==expected,found)
    require(body(85,'OC_0866')[0x1d:0x25]==h('249c02daffffffff'),'entrada 668 en 218')
    forest = body(58,'EN')
    require(forest[0x43c:0x46a]==h(
        '486500d4001500 5d9a02019800ff 5d9d02019800ff 30010500 180f00 '
        '5d9c02019800ff 30010000 30011c00 180f05'),'origen 212')
    def walk(x):
        return b''.join(struct.pack('<BHHH',0x9e,1,x,y) for y in (98,110,120))
    require(forest[0x979:]==h('80 4871009d021500')+walk(27)+h('4871009c021500')+walk(294)+h('00'),
            'EN 58 tras ceder el turno')
    print('SC 1, 5, 6, 7, 11, 12 y 23 verificados. 22 comparaciones de origen y 2 de acceso.')


if __name__ == '__main__':
    main()
