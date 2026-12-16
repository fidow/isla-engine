"""Investigación estática de la copia local. No forma parte del motor."""
from pathlib import Path
from struct import unpack_from
import hashlib
import json
import re
import capstone as cs

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'build' / 'research'
SHA = "24c73dcd35ae68056789e39ac65a4af147b0aa0f96146a5b9a4cb87e06cc3ff5"

def unpack(data):
    if hashlib.sha256(data).hexdigest()!=SHA:
        raise ValueError("Esta investigación corresponde a otra edición")
    header=unpack_from('<14H',data)
    start=16*header[4]
    stub=data[start+16*header[11]:]
    ip,seg,sp,ss,size,extra,stub_length=unpack_from('<7H',stub)
    assert data[28:32]==b'LZ91' and size==header[11] and stub_length==len(stub)
    packed=data[start:start+size*16]
    pos=0
    def read(n):
        nonlocal pos
        pos+=n
        if pos>len(packed): raise ValueError('Flujo truncado')
        return int.from_bytes(packed[pos-n:pos],'little')
    bits=read(2)
    left=16
    def bit():
        nonlocal bits,left
        value=bits&1
        left-=1
        bits>>=1
        if left==0:
            bits=read(2)
            left=16
        return value
    image=bytearray()
    while True:
        if bit():
            image.append(read(1))
            continue
        if not bit():
            length=2+2*bit()+bit()
            back=256-read(1)
        else:
            pair=read(2)
            back=8192-((pair&255)|((pair&0xf800)>>3))
            length=2+((pair>>8)&7)
            if length==2:
                ext=read(1)
                if ext==0: break
                if ext==1: continue
                length=ext+1
        if back>len(image): raise ValueError('Referencia fuera del diccionario')
        for _ in range(length): image.append(image[-back])
    reloc=[]
    i=0x158
    offset=0
    while True:
        delta=stub[i]
        i+=1
        if not delta:
            delta,=unpack_from('<H',stub,i)
            i+=2
            if delta==1: break
            if delta==0:
                offset+=0xfff0
                continue
        offset+=delta
        assert offset+2<=len(image)
        reloc.append(offset)
    return bytes(image),dict(entry=seg*16+ip,cs=seg,ip=ip,ss=ss,sp=sp,
                            length=len(image),consumed=pos,relocations=reloc,
                            image_sha256=hashlib.sha256(image).hexdigest())

def analyse():
    data=(ROOT/'MONKEY/MONKEY.EXE').read_bytes()
    image,meta=unpack(data)
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'image.bin').write_bytes(image)
    (OUT/'layout.json').write_text(json.dumps(meta,indent=2))
    strings=[f'{m.start():06X}  {m[0].decode("ascii")}' for m in re.finditer(rb'[ -~]{5,}',image)]
    (OUT/'strings.txt').write_text('\n'.join(strings))
    md=cs.Cs(cs.CS_ARCH_X86,cs.CS_MODE_16)
    for name,d,start in [('entry',image,meta['entry']),('loader',data[68512:],14)]:
        instructions=md.disasm(d[start:start+512],start)
        (OUT/f'{name}.asm').write_text('\n'.join(f'{i.address:06X}  {i.mnemonic} {i.op_str}' for i in instructions))
    print({k:v if k!='relocations' else len(v) for k,v in meta.items()})
if __name__=='__main__': analyse()
