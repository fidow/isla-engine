"""Localiza los bloques por su estructura en la copia de referencia. Sin ejecución de scripts."""
import csv
import hashlib
import io
import json
from pathlib import Path
import struct
import sys

root=Path(__file__).resolve().parents[1]
DATA='datos verificados'
STOP='solo fin verificado'
EMPTY='cabecera sin cuerpo'
CONTROL='con instrucciones'
CACHE='solo gestión de recursos'
transform=bytes(n^0x69 for n in range(256))

def require(ok,where):
    if not ok:
        raise ValueError(f'Bloque inconsistente en {where}')

def read_block(data,offset):
    require(0<=offset<=len(data)-6,offset)
    length,tag=struct.unpack_from('<I2s',data,offset)
    require(6<=length<=len(data)-offset,(tag,offset,length))
    return tag,data[offset:offset+length]

def children(data,start):
    while start<len(data):
        tag,block=read_block(data,start)
        yield start,tag,block
        start+=len(block)

def index_disks(folder):
    # La tabla FO da posiciones absolutas de LF. El índice 0S da posiciones
    # de SC relativas al primer byte después del número de sala de LF.
    rooms={}
    for disk in range(1,9):
        data=(folder/f'DISK{disk:02}.LEC').read_bytes().translate(transform)
        require(read_block(data,0)==(b'LE',data),disk)
        blocks=children(data,6)
        _,tag,table=next(blocks)
        require(tag==b'FO' and len(table)>=7 and len(table)==7+5*table[6],disk)
        offsets=set(struct.iter_unpack('<BI',table[7:]))
        require(len(offsets)==table[6],disk)
        for pos,tag,room in blocks:
            number=int.from_bytes(room[6:8],'little')
            require(tag==b'LF' and (number,pos) in offsets and number not in rooms,(disk,pos))
            offsets.remove((number,pos))
            rooms[number]=(disk,pos+8,room[8:])
        require(not offsets,(disk,offsets))

    records={}
    def add(key,disk,offset,body):
        require(key not in records,key)
        records[key]=(disk,offset,body)

    for number,(disk,pos,room) in rooms.items():
        tag,ro=read_block(room,0)
        require(tag==b'RO',number)
        for relative,kind,body in children(ro,6):
            if kind in (b'EN',b'EX'):
                name=kind.decode()
            elif kind in (b'OC',b'OI',b'LS'):
                end=7 if kind==b'LS' else 8
                require(len(body)>=end,(number,relative))
                name=f"{kind.decode()}_{int.from_bytes(body[6:end],'little'):04}"
            else:
                continue
            add((number,name),disk,pos+relative,body)

    tables=[b for _,tag,b in children((folder/'000.LFL').read_bytes(),0) if tag==b'0S']
    require(len(tables)==1,'0S')
    table=tables[0]
    require(len(table)==8+5*int.from_bytes(table[6:8],'little'),'0S')
    for index,(number,relative) in enumerate(struct.iter_unpack('<BI',table[8:])):
        if not number:
            require(not relative,index)
            continue
        disk,pos,room=rooms[number]
        kind,body=read_block(room,relative)
        require(kind==b'SC',(number,index))
        add((number,f'SC_{index:04}'),disk,pos+relative,body)
    return records

def parse_header(header, number):
    if (len(header)<21 or header[4:6]!=b'OC' or int.from_bytes(header[:4],'little')!=len(header)
        or int.from_bytes(header[6:8],'little')!=number or header[18:20]!=b'\x14\x00'
        or header[-1]!=0 or b'\x00' in header[20:-1]):
        raise ValueError(f'Cabecera inesperada en el objeto {number}')
    return dict(id=number,name=header[20:-1].decode('cp850'),x=header[9]*8,y=(header[10]&127)*8,
                width=header[11]*8,height=header[17]&248,parent=header[12],
                approach=list(struct.unpack_from('<hh',header,13)),facing=header[17]&3,verbs=[])

def cache_ops(payload):
    """Solo secuencias lineales de órdenes de recurso con argumento inmediato."""
    names={1:'loadScript',2:'loadSound',3:'loadCostume',9:'lockScript',
           10:'lockSound',11:'lockCostume',13:'unlockScript',14:'unlockSound',
           15:'unlockCostume',16:'unlockRoom'}
    if len(payload)<4 or len(payload)%3!=1 or payload[-1] not in (0,160):
        return []
    ops=[]
    for offset in range(0,len(payload)-1,3):
        opcode,action,number=payload[offset:offset+3]
        if opcode!=12 or action not in names:
            return []
        ops.append((names[action],number))
    return ops

def cache_plan(payload):
    """Reconoce órdenes lineales o dos guardas que saltan al mismo terminador."""
    start=0
    lines=[]
    if len(payload)>=18 and payload[:3]==bytes.fromhex('68 00 00'):
        # isScriptRunning escribe VAR_RESULT. Ambas guardas deben saltar al fin.
        script=payload[3]
        end=len(payload)-1
        lines.append(f'0000: VAR_RESULT = isScriptRunning({script});')
        for offset,var,label in ((4,0,'VAR_RESULT'),(9,51,'VAR_FIXEDDISK')):
            opcode,operand,skip=struct.unpack_from('<BHh',payload,offset)
            if opcode!=0xa8 or operand!=var or offset+5+skip!=end:
                return None
            lines.append(f'{offset:04X}: unless ({label}) goto {end:04X};')
        start=14
    ops=cache_ops(payload[start:])
    if not ops:
        return None
    lines.extend(f'{start+i*3:04X}: Resource.{action}({n});' for i,(action,n) in enumerate(ops))
    stop='halt' if payload[-1]==0 else 'stopObjectCode'
    lines.append(f'{len(payload)-1:04X}: {stop}();')
    return lines,ops,payload[3] if start else None

def classify(name,body,text):
    rows=text.splitlines()
    require(len(rows)>=3 and rows[0].startswith('header ') and rows[1].startswith('# '),name)
    header=bytes.fromhex(rows[0][7:])
    kind=name[:2]
    length=struct.unpack_from('<I',body)[0]
    require(length==len(body) and body[4:6]==kind.encode() and body.startswith(header),name)
    if kind=='OC':
        require(body[6:8]==struct.pack('<H',int(name[3:])),name)
        end=length
    else:
        require(len(header)==(7 if kind=='LS' else 6),name)
        if kind=='LS':
            require(header[6]==int(name[3:]),name)
        end=length-len(header)
    require(rows[-1]==f'{end:04X}:',name)
    if kind=='OC' and len(header)==length:
        require(len(rows)==3,name)
        parse_header(header,int(name[3:]))
        return DATA
    require(len(rows)>3 and any(line.strip() for line in rows[2:-1]),name)
    if kind!='OC' and end==1:
        expected={0:'0000: halt();',160:'0000: stopObjectCode();'}
        require(len(rows)==4 and rows[2]==expected.get(body[-1]),name)
        return STOP
    plan=cache_plan(body[len(header):]) if kind!='OC' else None
    if plan:
        lines,_,_=plan
        require(rows[2:-1]==lines,name)
        return CACHE
    return CONTROL

def audit(base=root):
    records=index_disks(base/'MONKEY')
    scripts={int(name[3:]) for _,name in records if name.startswith('SC_')}
    rooms={}
    evidence=io.StringIO()
    writer=csv.writer(evidence,lineterminator='\n')
    writer.writerow(['sala','bloque','disco','offset','bytes','contenido','sha256_original'])
    inventory={}
    for (number,name),(disk,pos,body) in sorted(records.items()):
        folder=base/f'src/salas/DISK_{disk:04}/LE/LF_{number:04}'
        if not name.startswith('SC'):
            folder=folder/'RO'
        if name.startswith('OI'):
            require((folder/name).read_bytes()==body,(number,name))
            continue
        if len(body)==6:
            require(number==88 and name in ('EN','EX') and (folder/name).read_bytes()==body,name)
            result=EMPTY
        else:
            path=folder/(name+'.sc')
            result=classify(name,body,path.read_text('utf8'))
            if result==CACHE:
                _,ops,guard=cache_plan(body[7 if name.startswith('LS') else 6:])
                if guard is not None:
                    require(guard in scripts,(number,name,guard))
                for action,n in ops:
                    folders={'Costume':['assets/animations'],'Room':['game/rooms'],
                             'Sound':['assets/sounds','assets/music']}
                    if action.endswith('Script'):
                        require(n in scripts,(number,name,action,n))
                    else:
                        paths=next(paths for suffix,paths in folders.items() if action.endswith(suffix))
                        require(any((base/p/f'{n:04}.json').is_file() for p in paths),(number,name,action,n))
            if result==DATA:
                if number not in rooms:
                    scene=json.loads((base/f'game/rooms/{number:04}.json').read_bytes())
                    rooms[number]={obj['id']:obj for obj in scene['objects']}
                    require(len(rooms[number])==len(scene['objects']),number)
                obj=parse_header(body,int(name[3:]))
                current=rooms[number].get(obj['id'],{})
                require(all(current.get(k)==v for k,v in obj.items()),(number,name))
                require((number,'OI'+name[2:]) in records,(number,name))
            inventory[number,name]=(path,result)
        writer.writerow([number,name,disk,pos,len(body),result,hashlib.sha256(body).hexdigest()])
    require(len(inventory)==1649 and len(records)==1651+939,'total de registros')
    return inventory,evidence.getvalue()

def report(check):
    inventory,csv_text=audit()
    path=root/'research/bloques.csv'
    if check:
        require(path.read_text('utf8')==csv_text,path)
    else:
        path.write_text(csv_text,encoding='utf8',newline='')
    return inventory

if __name__=='__main__':
    from collections import Counter
    print(Counter(result for _,result in report('--check' in sys.argv).values()))
