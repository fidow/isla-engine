"""Selección en el mapa y orden de las dos aves por el suelo original."""
from struct import pack, unpack
from subprocess import check_output
import sys
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_AX, UC_X86_REG_IP, UC_X86_REG_SP
from pasos import Original, require
from capas_marcha import atlas


def startup(suit):
    # La rutina usada también en hermanos.py marca las franjas antes de dibujar.
    vm = Original()
    cpu = vm.cpu
    raw,_ = atlas(suit)
    cpu.mem_write(0x46000,raw)
    cpu.mem_write(vm.DS+0x5200+suit*4,pack('<HH',0,0x4600))
    cpu.mem_write(vm.DS+0x6910,bytes([255])*128)
    for addr,value in ((0x5278,0x5200),(0x51f0,2),(0x3d90,100),(0x64e8,100),
                       (0x32d0,0),(0x3b9c,200),(0x394a,0)):
        cpu.mem_write(vm.DS+addr,pack('<H',value))
    for addr,value in ((0x3d35,suit),(0x7713,1),(0x2284,255),(0x2e90,255),(0x228f,0)):
        cpu.mem_write(vm.DS+addr,bytes([value]))

    def skip(c,addr,size,target):
        c.reg_write(UC_X86_REG_IP,target)
    for addr,target in ((0xe567,0xe5e6),(0xe1c1,0xe1cf)):
        cpu.hook_add(UC_HOOK_CODE,skip,target,begin=addr,end=addr)
    return vm


def selected(vm,face,pose,x):
    cpu = vm.cpu
    cpu.mem_write(vm.DS+0x209a,bytes(320))
    for addr,value in ((0x3d1c,x),(0x6230,x)):
        cpu.mem_write(vm.DS+addr,pack('<H',value))
    for addr,value in ((0x4e25,face),(0x2e97,255),(0x36a5,0)):
        cpu.mem_write(vm.DS+addr,bytes([value]))
    for action in (1,pose):
        cpu.reg_write(UC_X86_REG_SP,0xf000)
        cpu.mem_write(0x3f004,pack('<H',4*action+face))
        vm.run(0xd80a,0xd928)
    cpu.reg_write(UC_X86_REG_SP,0xf000)
    vm.run(0xdaa6,0xdaef)
    for y in range(95,104):
        mask = 0
        for bit in range(32):
            cpu.mem_write(0x3f000,pack('<HHhh',0x7000,0,144+bit,y))
            cpu.reg_write(UC_X86_REG_SP,0xf000)
            vm.run(0x4924,0x7000)
            actor=cpu.reg_read(UC_X86_REG_AX)
            require(actor in (0,1),actor)
            mask|=actor<<bit
        yield y,mask


def samples():
    for suit in (3,4,73,5,17):
        flying = suit in (5,17)
        for face in ([2] if flying else range(4)):
            for pose in ([27] if flying else (2,3)):
                vm = startup(suit)
                for x in range(160,168):
                    for y,mask in selected(vm,face,pose,x):
                        yield suit,face,pose,x,y,mask


def order():
    # SC 37, 38 y 39 sitúan a los dos actores en Y=200 y cambian la elevación.
    vm = Original()
    cpu = vm.cpu
    cpu.mem_write(vm.DS+0x4f78,b'\2')
    for actors in ({3:200,4:200},{1:120,3:200,4:200},{1:120,2:121,3:200,4:200}):
        cpu.mem_write(vm.DS+0x5be8,bytes(2 if i in actors else 0 for i in range(1,13)))
        cpu.mem_write(vm.DS+0x3d90,pack('<12h',*(actors.get(i,0) for i in range(1,13))))
        cpu.reg_write(UC_X86_REG_SP,0xf000)
        vm.run(0xb83e,0xb8b4,limit=10000)
        n = len(actors)
        ids = unpack(f'<{n}H',cpu.mem_read(vm.DS+0x5018,2*n))
        print('B83E',ids)
        require(ids[-2:]==(3,4),ids)


if __name__ == '__main__':
    order()
    data=check_output([sys.argv[1],'--cursor'],text=True).splitlines()
    for expected,line in zip(samples(),data,strict=True):
        label,*values=line.split()
        require(label=='cursor' and expected==tuple(map(int,values)),(expected,line))
    print('OK',len(data)*32,'puntos del mapa')
