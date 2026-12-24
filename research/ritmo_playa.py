"""LS 201 de LF 20. Contrasta los datos de tests/debug.cpp con reloj y traje originales."""
import subprocess
import sys
from struct import unpack_from
from bloques import children, read_block, root
from capas_marcha import atlas
from marcha_pueblo import disks
from salida_agua import local_room
from reloj_barco import animation, require, timeline


def main():
    # EN asigna el traje 72, orienta al frente y selecciona la pose 6.
    # LS 201 selecciona la pose 7, cede y retoma el traje de marcha.
    directory,=[b for _,k,b in children((root/'MONKEY/000.LFL').read_bytes(),0) if k==b'0C']
    room,offset=unpack_from('<BI',directory,8+5*72)
    require(room==20 and read_block(local_room(7,room),offset)==(b'CO',atlas(72)[0]),'CO 72')
    en=disks()[20,'EN'][2][6:]
    action=disks()[20,'LS_0201'][2][7:]
    require(en[0x92:0xa5]==bytes.fromhex(
            '93 01 00 01 48 ff 91 01 00 fa 91 01 00 06 1a 20 00 c9 00'),'EN')
    require(action[9:13]==bytes.fromhex('91 01 00 07'),'pose 7')
    require(action[0x21:0x2c]==bytes.fromhex('93 01 00 01 01 ff 1a 20 00 04 00'),'control')
    elapsed=timeline(20,'LS_0201',0xd,0x21,keep=range(0xd,0x21))
    require([(pc,t) for pc,t,*_ in elapsed]==[(0xd+i,3*i) for i in range(21)],elapsed)
    print('LF 20. Pose 7 en el paso 0, traje 1 y verbos en el paso',elapsed[-1][1])
    layers,sounds=animation(72,2,[(6,20),(7,20)])
    require(not sounds,sounds)
    expected=[]
    for phase in range(2):
        for tick in range(60):
            cells=dict(layers[phase*20+tick//3])
            expected.append((tick,6+phase,cells[0],cells.get(1,-1)))
    output=subprocess.check_output([sys.argv[1],'--ritmo-playa'],text=True)
    actual=[tuple(map(int,row.split())) for row in output.splitlines()]
    for i,(wanted,got) in enumerate(zip(expected,actual,strict=True)):
        require(wanted==got,(i,wanted,got))
    print('CO 72. Coinciden pose y dos capas durante',len(actual),'pasos')


if __name__=='__main__':
    main()
