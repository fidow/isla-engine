"""Contrasta el origen acumulado de las capas de los trajes con DDFC."""
from struct import pack, unpack_from
import json
from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
from unicorn.x86_const import (UC_X86_REG_BP, UC_X86_REG_DS,
                              UC_X86_REG_IP, UC_X86_REG_SP, UC_X86_REG_SS)
from analizar import ROOT, unpack
from bloques import require
from vestuario import extract

DS=0x197b0

def verify():
    code,_=unpack((ROOT/'MONKEY/MONKEY.EXE').read_bytes())
    cpu=Uc(UC_ARCH_X86,UC_MODE_16)
    cpu.mem_map(0,0x50000)
    cpu.mem_write(0,code)
    cpu.reg_write(UC_X86_REG_DS,DS>>4)
    cpu.reg_write(UC_X86_REG_SS,0x3000)
    files={p.name[3:]:p for p in (ROOT/'src/salas').glob('*/LE/*/CO_????')}
    total=cells=changing=0
    affected={}
    for path in sorted((ROOT/'assets/animations').glob('*.json')):
        key=path.stem
        data=json.loads(path.read_bytes())
        raw=files[key].read_bytes()
        cpu.mem_write(0x40000,raw)
        total+=1
        for offset,(idx,_,_) in extract(files[key])[1].items():
            c=data['frames'][idx]
            # Incluir desplazamientos de entrada de signos opuestos.
            cpu.mem_write(DS+0x4f44,pack('<h',-9))
            cpu.mem_write(DS+0x4f4c,pack('<h',7))
            cpu.mem_write(DS+0x555c,pack('<HH',offset,0x4000))
            cpu.reg_write(UC_X86_REG_SP,0xf000)
            cpu.emu_start(0xddfc,0xde47,count=64)
            require(cpu.reg_read(UC_X86_REG_IP)==0xde47,key)
            bp=cpu.reg_read(UC_X86_REG_BP)
            y,x=unpack_from('<hh',cpu.mem_read(0x30000+bp-10,4))
            after=tuple(unpack_from('<h',cpu.mem_read(DS+a,2))[0] for a in (0x4f44,0x4f4c))
            require((x,y)==(c['x']-9,c['y']+7) and after==(c['dx']-9,7-c['dy']),(key,idx))
            cells+=1
            changing+=int(after!=(-9,7))
        # Candidatos estáticos. Una acción también puede heredar capas de otra.
        for action,layers in data['actions'].items():
            active=sorted((int(layer),track) for layer,track in layers.items() if track)
            if any(data['frames'][i]['dx'] or data['frames'][i]['dy']
                   for _,track in active[:-1] for i in track['frames'] if isinstance(i,int)):
                affected.setdefault(key,[]).append(action)
    print(total,'trajes,',cells,'celdas,',changing,'con desplazamiento')
    print(sum(map(len,affected.values())),'acciones candidatas en',len(affected),'trajes',*affected)

if __name__=='__main__':
    verify()
