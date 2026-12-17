"""Compara los Palette de modo 4 con los guiones, trajes originales y celdas del atlas."""
from collections import Counter
import json
import re
import struct
from PIL import Image

from bloques import children, index_disks, read_block, require, root, transform
from vestuario import extract


def costume(number,records,directory):
    room,offset=struct.unpack_from('<BI',directory,8+5*number)
    disk=records[room,'EN'][0]
    data=(root/f'MONKEY/DISK{disk:02}.LEC').read_bytes().translate(transform)
    _,fo=read_block(data,6)
    tag,lf=read_block(data,dict(struct.iter_unpack('<BI',fo[7:]))[room])
    require(tag==b'LF' and int.from_bytes(lf[6:8],'little')==room,room)
    tag,co=read_block(lf[8:],offset)
    file=root/f'src/salas/DISK_{disk:04}/LE/LF_{room:04}/CO_{number:04}'
    require(tag==b'CO' and co==file.read_bytes(),file)
    palette,cells,_,_=extract(file)
    meta=json.loads((root/f'assets/animations/{number:04}.json').read_bytes())
    require(meta['palette']==palette and len(cells)==len(meta['frames']),number)
    # Las zonas de relleno del atlas no cuentan como píxeles transparentes del traje.
    counts=Counter()
    with Image.open(root/f'assets/sprites/{number:04}.png') as sheet:
        require(sheet.mode=='P',number)
        for i,sprite,coords in cells.values():
            frame=meta['frames'][i]
            x,y=frame['u'],frame['v']
            require(all(frame[k]==v for k,v in coords.items()),(number,i))
            require(sprite.size==(frame['w'],frame['h']) and
                    sprite.tobytes()==sheet.crop((x,y,x+frame['w'],y+frame['h'])).tobytes(),(number,i))
            counts.update(sprite.tobytes())
    return palette,counts


def actor_op(actor):
    return bytes.fromhex('93 01 00') if actor=='VAR_EGO' else bytes([0x13,int(actor)])


def assigned_costume(listing,actor,data):
    # Estos casos asignan el traje en el mismo bloque lineal, antes de los Palette.
    matches=re.findall(r'^([0-9A-F]+): ActorOps\('+actor+r',\[(Init\(\),)?Costume\((\d+)\)',listing,re.M)
    require(matches,actor)
    address,init,number=matches[-1]
    op=actor_op(actor)+(b'\x0a' if init else b'')+bytes([1,int(number)])
    require(data.startswith(op,int(address,16)),(address,actor,number))
    return int(number)


def main():
    records=index_disks(root/'MONKEY')
    directory,=[b for _,kind,b in children((root/'MONKEY/000.LFL').read_bytes(),0) if kind==b'0C']
    test=bytes.fromhex('48 31 00 04 00')
    # Las posiciones de LS se cuentan después del identificador local.
    binary={(room,name,m.start()) for (room,name),(_,_,block) in records.items()
            for m in re.finditer(test,block[7 if name.startswith('LS_') else 6:])}
    listed=set()
    changes=[]
    costumes={}
    for path in sorted((root/'src/salas').rglob('*.sc')):
        text=path.read_text('utf8')
        for match in re.finditer(r'^([0-9A-F]+): unless \(VAR_VIDEOMODE == 4\) goto ([0-9A-F]+);$',text,re.M):
            room=int(next(p.name[3:] for p in path.parents if p.name.startswith('LF_')))
            name=path.stem
            disk,_,block=records[room,name]
            require(f'DISK_{disk:04}' in path.parts,path)
            data=block[7 if name.startswith('LS_') else 6:]
            start,end=(int(v,16) for v in match.groups())
            listed.add((room,name,start))
            require(data.startswith(test+struct.pack('<h',end-start-7),start),(path,start))
            body=text[match.end():].split('\n'+match[2]+':',1)[0].strip()
            if 'Palette(' not in body:
                require(not re.match(rb'(?:\x13.|\x93..)\x0d',data[start+7:end],re.S),(path,start))
                continue
            cursor=start+7
            for line in body.splitlines():
                op=re.fullmatch(r'([0-9A-F]+): ActorOps\((VAR_EGO|\d+),\[Palette\((\d+),(\d+)\)\]\);',line)
                require(op,(path,line))
                actor=op[2]
                slot,color=int(op[3]),int(op[4])
                command=actor_op(actor)+bytes([0x0d,slot,color,0xff])
                require(int(op[1],16)==cursor and data.startswith(command,cursor),(path,line))
                number=assigned_costume(text[:match.start()],actor,data)
                if number not in costumes:
                    costumes[number]=costume(number,records,directory)
                palette,counts=costumes[number]
                require(0<=slot<16 and 0<=color<16,(path,line))
                changes.append((room,name,start))
                note=' (transparente)' if slot==0 else ''
                print(f'LF {room:02} {name} {cursor:04X} actor {actor} CO {number:03} '
                      f'índice {slot}, color {palette[slot]} -> {color}, {counts[slot]} píxeles{note}')
                cursor+=len(command)
            require(cursor==end,(path,start,end))
    require(listed==binary and len(listed)==216,'condiciones de modo 4')
    require(len(changes)==29 and len(set(changes))==23 and len(costumes)==8,'cambios de paleta')
    print(f'{len(listed)} condiciones, {len(set(changes))} con Palette, {len(changes)} órdenes, '
          f'{len({c[:2] for c in changes})} guiones y {len(costumes)} trajes cotejados.')


if __name__=='__main__':
    main()
