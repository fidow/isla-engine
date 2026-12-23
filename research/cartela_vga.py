"""Dibuja cartelas de la fuente 4 con las rutinas VGA de la copia local."""
from struct import pack
from reloj_mirador import DS, ROOT, message_clock, require


class CaptionVGA:
    """Pantalla limpia con tinta 254 para distinguir los píxeles transparentes."""

    def __init__(self):
        self.cpu, self.records, self.run, self.word, _ = message_clock(draw=True)
        self.cpu.mem_map(0x50000, 0x20000)
        # Como en texto_actores.py, ya están seleccionadas la pantalla y la
        # fuente. Omitir solo su búsqueda y el aviso de rectángulo sucio.
        self.cpu.mem_write(0xacb2, b'\xeb\x27')
        self.cpu.mem_write(0xe4c6, b'\xcb')
        self.w(0x3b9c, 200)
        self.w(0x6f70, 0x5000)
        self.w(0x6f90, 0x6000)
        self.w(0x6fa2, 0)
        self.w(0x6fa4, 0x4800)
        self.cpu.mem_write(0x48006, (ROOT/'MONKEY/904.LFL').read_bytes()[21:])
        self.cpu.mem_write(DS+0x563f, b'\4')
        self.cpu.mem_write(DS+0x2f02, b'\0')

    def w(self, at, value):
        self.cpu.mem_write(DS+at, pack('<H', value))

    def draw(self, raw, x, y, ink, right=319, center=False, increment=3):
        """Recibe el texto CP850 sin terminador y devuelve líneas, contador y píxeles."""
        require(len(raw) < 255 and b'\0' not in raw and 0 <= ink < 254, raw)
        c = self.cpu
        c.mem_write(DS+0x3246, b'\1')
        c.mem_write(DS+0x6156, b'\0')
        c.mem_write(DS+0x4ed4, bytes([center]))
        c.mem_write(DS+0x38bc, bytes([ink]))
        c.mem_write(DS+0x2fd2, raw+b'\0')
        for at, val in ((0x3e92,x), (0x44d4,right), (0x3d18,x), (0x3d8a,y),
                        (0x3e9e,y), (0x4de2,x), (0x5108,x), (0x777a,increment)):
            self.w(at, val)
        c.mem_write(0x50006, bytes([254])*64000)
        c.mem_write(0x60006, bytes(8000))
        self.run(0xa422, 0xa4f2)
        lines = c.mem_read(DS+0x2fd2, len(raw)).decode('cp850').split('\r')
        pixels = {i: k for i, k in enumerate(c.mem_read(0x50006, 64000)) if k != 254}
        return lines, self.word(0x5978), pixels
