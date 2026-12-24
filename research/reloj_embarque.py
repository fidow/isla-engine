"""Mide las 49 páginas del muelle de la sala 83 a las diez velocidades."""
import json
from pathlib import Path
from struct import pack
import subprocess
import sys
from unicorn.x86_const import UC_X86_REG_DI
from reloj_mirador import DS, ROOT, require, message_clock


def groups():
    # Coordenada del hablante al mostrar la página. Los rótulos usan el centro
    # de SC 7. Las ocho respuestas seleccionables se miden sobre Guybrush.
    for x,keys in [
        (168,'welcome offers noDeal'),(158,'course beauty'),
        (160,'elegant floating moment'),
        (158,'changedMind keep refund sell deal right bye luck enjoy leaving'),
        (80,'manual'),(120,'gift'),(128,'stans'),(143,'warranty'),
        (168,'otis'),(143,'friend liar join tillie'),(168,'stop help opportunity'),
        (143,'money'),(118,'pay'),(143,'attitude carla store cow'),
        (118,'retort warning junk berth'),(93,'boy luggage'),
        (118,'happening'),(168,'whereShip'),(93,'whereCrew'),(143,'hard')
    ]:
        for key in keys.split():yield x,key


def measure():
    cpu,records,run,word,glyphs=message_clock(face=2)
    script=records[83,'LS_0200'][2][7:]
    book=json.loads((ROOT/'game/dialogues/zarpar.json').read_bytes())
    require((word(0x5108),word(0x536c))==(160,8),'centro y altura de SC 7')
    for offset,units in ((0xdf,120),(0x2be,180),(0x2d1,120),(0x307,60),(0x4cf,30)):
        require(script[offset:offset+4]==bytes([0x2e])+units.to_bytes(3,'little'),hex(offset))
    requests=[]
    expected=[]
    breaks=set()
    for level in range(10):
        cpu.mem_write(DS+0x777a,pack('<H',9-level))
        cursor=0
        for x,key in groups():
            requests.append(f'{key} {x} {level}\n')
            for page,text in enumerate(book[key]):
                raw=text.encode('cp850')
                pc=script.index(raw,cursor)
                cursor=pc+len(raw)
                last=page==len(book[key])-1
                stop=b'\0' if last else b'\xff\x03'
                require(script.startswith(stop,cursor),(key,page))
                cpu.mem_write(DS+0x5108,pack('<H',x))
                run(0xa353,0xa36e)
                cpu.mem_write(DS+0x3e92,pack('<H',word(0x5108)))
                cpu.mem_write(DS+0x3246,b'\1')
                cpu.mem_write(DS+0x6156,b'\0')
                cpu.mem_write(DS+0x2fd2,raw+stop+b'\0')
                glyphs.clear()
                run(0xa422,0xa4f2)
                wrapped=bytes(cpu.mem_read(DS+0x2fd2,len(raw)))
                require(wrapped.replace(b'\r',b' ')==raw and glyphs==wrapped.replace(b'\r',b''),(pc,key))
                if b'\r' in wrapped:breaks.add((key,page))
                count=0
                while word(0x5978)>0:
                    cpu.reg_write(UC_X86_REG_DI,6)
                    run(0x423,0x42f)
                    count+=1
                    require(count<300,(level,key,page))
                expected.append(((level,key,page),(count*3,*map(len,wrapped.split(b'\r')))))
    require(len(expected)==490 and len(breaks)==12,'páginas y saltos de línea')
    return ''.join(requests),expected


def compare(exe):
    data,rows=measure()
    result=subprocess.run([exe,'--texto-muelle'],input=data,text=True,capture_output=True,check=True)
    for (case,expected),line in zip(rows,result.stdout.splitlines(),strict=True):
        actual=tuple(map(int,line.split()))
        require(actual==expected,(case,actual,expected))
    print(len(rows),'contadores con sus saltos de línea idénticos a DOS')


if __name__=='__main__':compare(sys.argv[1])
