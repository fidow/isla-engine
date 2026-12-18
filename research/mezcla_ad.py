"""Ensaya el arranque, la sustitución y la parada de recursos AD en el controlador DOS."""
from struct import pack,unpack_from
import subprocess
import sys
from audio_ad import BASE,CS,numbers
from analizar import ROOT,unpack
from bloques import require
from indice_audio import resources,ad
from unicorn import Uc,UC_ARCH_X86,UC_MODE_16
from unicorn.x86_const import UC_X86_REG_CS,UC_X86_REG_IP,UC_X86_REG_SP,UC_X86_REG_SS

class Driver:
    def __init__(self):
        cpu=self.cpu=Uc(UC_ARCH_X86,UC_MODE_16)
        cpu.mem_map(0,0x60000)
        code,_=unpack((ROOT/'MONKEY/MONKEY.EXE').read_bytes())
        cpu.mem_write(0,code)
        cpu.reg_write(UC_X86_REG_SS,0x3000)
        cpu.mem_write(BASE+0x162,pack('<H',0x197b))
        cpu.mem_write(BASE+0x3a1,pack('<HH',1,1))
        self.start=bytes(cpu.mem_read(BASE,0x5b0))
        for number in numbers():
            data=ad(resources()[number])
            block=pack('<I2s',len(data)+6,b'AD')+data
            require(len(block)<65536,number)
            require(len(block)<768 and number*768+len(block)<=65536,number)
            offset,segment=number*768,0x4000
            cpu.mem_write(0x40000+offset,block)
            cpu.mem_write(0x197b0+0x656c+4*number,pack('<HH',offset,segment))
    def load_score(self,number):
        data=ad(resources()[number])
        require(data[2]==128 and len(data)+6<=65536,number)
        self.cpu.mem_write(0x50000,pack('<I2s',len(data)+6,b'AD')+data)
        self.cpu.mem_write(0x197b0+0x656c+4*number,pack('<HH',0,0x5000))
    def reset(self):
        self.cpu.mem_write(BASE,self.start)
        self.cpu.mem_write(0x197b0+0x5b18,bytes(119))
    def run(self,start,stop,arg=0):
        c=self.cpu
        c.reg_write(UC_X86_REG_CS,CS)
        c.reg_write(UC_X86_REG_SP,0xf000)
        c.mem_write(0x3f004,pack('<H',arg))
        c.emu_start(start,stop,count=50000)
        require(c.reg_read(UC_X86_REG_IP)+16*CS==stop,(hex(start),hex(c.reg_read(UC_X86_REG_IP))))
    def play(self,n):
        self.run(0x12afd,0x12c30,4*n)
    def stop(self,n):
        self.run(0x12c31,0x12cab,n)
    def active(self):
        state=self.cpu.mem_read(BASE+0x176,0x6a)
        return {unpack_from('<H',state,0x58+g)[0]//4 for g in (0,6,12) if any(state[g:g+6])}
    def phase(self):
        return int.from_bytes(self.cpu.mem_read(BASE+0x172,2),'little')
    def music(self):
        return int.from_bytes(self.cpu.mem_read(BASE,2),'little')!=0
    def irq(self):
        self.run(0x131bc,0x1320d)

def pairs(driver,ids):
    for a in ids:
        for b in ids:
            driver.reset()
            driver.play(a)
            for _ in range(5):driver.irq()
            require(driver.active()=={a},('inicio',a))
            driver.play(b)
            require(driver.phase()==3,('divisor',a,b))
            latest=driver.active()
            # Una repetición con el mismo ID debe reiniciar la primera voz.
            accepted=b in latest
            if a==b:
                group=ad(resources()[a])[1]
                accepted=driver.cpu.mem_read(BASE+0x176+6*group,1)==b'\x01'
            driver.stop(a)
            yield a,b,''.join(str(int(x)) for x in (accepted,a in latest,b in latest,b in driver.active()))

def music(driver,ids,score):
    driver.load_score(score)
    for n in ids:
        driver.reset()
        driver.play(n)
        for _ in range(4):driver.irq()
        driver.play(score)
        require(driver.music() and not driver.active(),('entra música',n))
        driver.play(n)
        require(driver.music() and not driver.active(),('rechazo',n))
        driver.stop(score)
        require(not driver.music() and not driver.active(),('fin música',n))
        driver.play(n)
        require(driver.active()=={n},('nueva orden',n))

if __name__=='__main__':
    driver=Driver()
    ids=numbers()
    scores=[n for n,raw in resources().items() if raw[4:6]==b'SO' and ad(raw)[2]==128]
    require(len(scores)==20,'partituras')
    for score in scores:music(driver,ids,score)
    print(len(scores),'partituras y',len(ids),'efectos')
    check=subprocess.check_output([sys.argv[1],'--pairs'],text=True).splitlines() if len(sys.argv)>1 else None
    if check is not None:require(len(check)==len(ids)**2,'parejas')
    from collections import Counter
    counts=Counter()
    for i,(a,b,states) in enumerate(pairs(driver,ids)):
        if check is not None:require(check[i]==states,(a,b,states,check[i]))
        counts[states]+=1
    print(sum(counts.values()),'parejas',dict(counts))
