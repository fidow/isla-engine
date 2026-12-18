"""Ensayo aislado del arranque y de la elección de grupo en EN 39."""
import argparse
from pathlib import Path
import subprocess
from struct import pack, unpack, unpack_from
from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
from unicorn.x86_const import (UC_X86_REG_CS, UC_X86_REG_DS, UC_X86_REG_SS,
                              UC_X86_REG_SP, UC_X86_REG_IP)
from analizar import unpack as decompress
from bloques import index_disks, require

ROOT = Path(__file__).resolve().parents[1]
DS = 0x197b0
BANK = DS + 0x7730
GROUP = BANK + 2*263


def word_offset(meta, image, opcode):
    pointer = DS + 0xba2 + 4*opcode
    require(pointer+2 in meta['relocations'], 'tabla de órdenes')
    offset, segment = unpack_from('<HH', image, pointer)
    return 16*segment + offset


def verify(executable=None):
    image, meta = decompress((ROOT / 'MONKEY/MONKEY.EXE').read_bytes())
    require(meta['entry']==0x14b78 and unpack_from('<H', image, 0x14b86)[0]*16==DS, 'inicio')
    # La orden de asignación usa el lector del índice y la escritura común.
    def at(offset, pattern):
        raw=bytes.fromhex(pattern)
        require(image[offset:offset+len(raw)]==raw,hex(offset))

    at(0x14bfa,'fc bf ba1c b9 407b 2bcf 33c0 f3aa')
    at(0x371,'0e e8 1705')
    at(0x8ea,'2bc0 ba3077 b90204 8bfa 1e07 f3aa')
    at(0x6dbc,'8b5e06 d1e3 8b873077')
    at(0x6ea1,'8b4606 8b1e626f d1e3 89873077')
    require(word_offset(meta, image, 0x1a)==0x73e8, 'asignación')
    require(word_offset(meta, image, 0x16)==0x7fdc, 'sorteo')
    cpu = Uc(UC_ARCH_X86, UC_MODE_16)
    cpu.mem_map(0, 0x50000)
    cpu.mem_write(0, image)
    cpu.reg_write(UC_X86_REG_DS, DS//16)
    cpu.reg_write(UC_X86_REG_SS, DS//16)
    cpu.reg_write(UC_X86_REG_SP, 0xe000)

    def word(address):
        return unpack('<H',cpu.mem_read(address,2))[0]

    def run(start, end):
        cpu.reg_write(UC_X86_REG_CS, start>>4 if start>0xffff else 0)
        cpu.emu_start(start, end, count=50000)
        actual = cpu.reg_read(UC_X86_REG_CS)*16 + cpu.reg_read(UC_X86_REG_IP)
        require(actual==end, (hex(actual), hex(end)))

    # Relleno no nulo para descartar el cero implícito de la memoria nueva.
    cpu.mem_write(DS+0x1cb9, b'X'*(0x7b41-0x1cb9))
    run(0x14bf8, 0x14c07)
    require(cpu.mem_read(DS+0x1cb9,0x7b41-0x1cb9)==b'X'+bytes(0x7b40-0x1cba)+b'X','BSS')
    cpu.mem_write(BANK-1,b'Y'*0x404)
    run(0x08ea, 0x090c)
    require(cpu.mem_read(BANK-1,0x404)==b'Y'+bytes(0x402)+b'Y','banco')
    require(word(GROUP)==0,'grupo inicial')

    # Inicialización del generador en la imagen original con retorno de prueba.
    cpu.mem_write(DS+0xe000,pack('<HH',0x600,0))
    run(0xe4a,0x600)
    records=index_disks(ROOT/'MONKEY')
    entry=records[39,'EN'][2][6:]
    # El intérprete lee los guiones físicos completos de un segmento de prueba.
    # Cada llamada al despachador ejecuta una sola instrucción de guion.
    def execute(block, start, end, variable, draw):
        cpu.mem_write(0x40000,block)
        cpu.mem_write(DS+0x6f5a, pack('<HH',start,0x4000))
        values=[]
        for _ in range(256):
            pc=word(DS+0x6f5a)
            if pc==end:
                return values
            require(start<=pc<end and word(DS+0x6f5c)==0x4000, ('PC',pc))
            run(0x64fe,0x652a)
            if pc in draw:
                values.append(word(variable))
        raise ValueError('No terminó la selección')

    def group():
        return execute(entry,0x34,0x66,GROUP,{0x52})

    def piece(east):
        block=records[39,'LS_0201' if east else 'LS_0200'][2][7:]
        start,end=(0x1f9,0x280) if east else (0x1c8,0x24f)
        return execute(block,start,end,DS+0x6240,{start+7,start+30,start+53})

    # Cada ronda toma un grupo nuevo, las dos mitades de entrada y dos
    # sustituciones. Las instrucciones de dibujo y carga de sala no se ejecutan.
    rows=[]
    attempts=0
    for index in range(128):
        prior=word(GROUP)
        for number in (163,166,167,169):
            cpu.mem_write(BANK+2*number, b'\xff\xff')
        groups=group()
        require(word(BANK+2*100)==prior, 'grupo previo')
        require(all(word(BANK+2*n)==0 for n in (163,166,167,169)), 'reinicio de sala')
        require(groups and all(n==prior for n in groups[:-1]) and groups[-1]!=prior,
                ('grupo',index,groups))
        require(word(GROUP)==groups[-1], 'escritura del grupo')
        draws=[groups]
        for east in (False,True,False,True):
            address=BANK+2*(167 if east else 166)
            old=word(address)
            values=piece(east)
            require(values and all(n==old for n in values[:-1]) and values[-1]!=old,
                    ('pieza',index,east,values))
            require(word(address)==values[-1], 'escritura de pieza')
            draws.append(values)
        attempts+=sum(map(len,draws))
        state=[unpack('<I',cpu.mem_read(DS+i,4))[0] for i in (0x544c,0x5564)]
        rows.append([values[-1] for values in draws]+state)
        if not index:
            require(draws==[[0,2],[10],[17],[10,10,10,10,10,9],[17,18]], 'primera ronda')
    print(f'DOS aislado · Var[263] inicial 0 · {len(rows)} rondas · {attempts} sorteos')
    if executable:
        output=subprocess.check_output([str(executable.resolve()),'--sorteos-cuevas'],text=True)
        other=[list(map(int,line.split())) for line in output.splitlines()]
        require(len(other)==len(rows),'rondas de C++')
        for index,(expected,actual) in enumerate(zip(rows,other)):
            require(expected==actual,('diferencia con C++',index,expected,actual))
        print('Coinciden los cinco resultados y ambos registros en cada ronda.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--comparar', type=Path, help='Ejecutable nativo prueba_debug')
    verify(parser.parse_args().comparar)
