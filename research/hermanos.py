"""Mide la zona de actorFromPos al entregar un objeto en la carpa."""
from struct import pack,unpack_from
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_AX,UC_X86_REG_IP,UC_X86_REG_SP
from pasos import Original,require
from capas_marcha import atlas

def measure(actor,x,face,first,spoken):
    o=Original()
    c=o.cpu
    raw,_=atlas(27)
    c.mem_write(0x46000,raw)
    c.mem_write(o.DS+0x5200+27*4,pack('<HH',0,0x4600))
    c.mem_write(o.DS+0x6910,bytes([255])*128)
    c.mem_write(o.DS+0x209a,bytes(320))
    for base,value in ((0x5278,0x5200),(0x51f0,1<<actor),(0x3d1c,x),(0x3d90,138),
                       (0x6230,x-64),(0x64e8,138),(0x32d0,0),(0x3b9c,144),(0x394a,8)):
        c.mem_write(o.DS+base,pack('<H',value))
    for base,value in ((0x3d35,27),(0x4e25,face),(0x7713,1),(0x2284,255),(0x2e90,255),
                       (0x2e97,255),(0x36a5,0)):
        c.mem_write(o.DS+base,bytes([value]))
    for action in [first,first+2]+([first+3,first+4] if spoken else []):
        c.reg_write(UC_X86_REG_SP,0xf000)
        c.mem_write(0x3f004,pack('<H',action*4+face))
        o.run(0xd80a,0xd928)
    # Tras registrar las franjas y los extremos se omite la escritura en vídeo.
    def skip(cpu,addr,size,target):
        cpu.reg_write(UC_X86_REG_IP,target)
    for addr,target in ((0xe567,0xe5e6),(0xe1c1,0xe1cf)):
        c.hook_add(UC_HOOK_CODE,skip,target,begin=addr,end=addr)
    c.reg_write(UC_X86_REG_SP,0xf000)
    o.run(0xdaa6,0xdaef)
    masks=unpack_from('<160H',c.mem_read(o.DS+0x209a,320))
    return masks,c.mem_read(o.DS+0x2e97,1)[0],c.mem_read(o.DS+0x36a5,1)[0]

def check():
    o=Original()
    c=o.cpu
    masks=[0]*160
    for actor,x,face,first in ((3,212,1,1),(4,283,0,6)):
        row,top,bottom=measure(actor,x,face,first,False)
        require((row,top,bottom)==measure(actor,x,face,first,True),actor)
        masks=[a|b for a,b in zip(masks,row)]
        c.mem_write(o.DS+0x228c+3*actor,bytes(1))
        c.mem_write(o.DS+0x2e96+actor,bytes([top]))
        c.mem_write(o.DS+0x36a4+actor,bytes([bottom]))
    for i in range(13):
        c.mem_write(o.DS+0x51ee+2*i,pack('<H',1<<i))
    c.mem_write(o.DS+0x209a,pack('<160H',*masks))
    counts={0:0,3:0,4:0}
    for y in range(144):
        for x in range(64,384):
            c.mem_write(0x3f000,pack('<HHhh',0x7000,0,x,y))
            c.reg_write(UC_X86_REG_SP,0xf000)
            o.run(0x4924,0x7000)
            actor=c.reg_read(UC_X86_REG_AX)
            expected=0
            if 93<=y<=138:
                if 200<=x<=223:expected=3
                if 272<=x<=295:expected=4
            require(actor==expected,(x,y,actor,expected))
            counts[actor]+=1
    print('LS 200, puntos por actor',counts)

if __name__=='__main__':
    check()
