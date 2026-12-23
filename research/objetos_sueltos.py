"""Coteja con la copia local los 23 OI que faltaban en la tabla de planos.

Solo investigación. Se prepara el RO real y se ejecutan órdenes concretas,
la copia de estados y los dos recorridos de dibujo. No arranca una partida.
"""
from collections import Counter
from functools import lru_cache
import json
from pathlib import Path
import re
from struct import pack, unpack_from
import sys

from PIL import Image
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import (UC_X86_REG_AX, UC_X86_REG_DX, UC_X86_REG_IP,
                               UC_X86_REG_SP, UC_X86_REG_SS)

from bloques import children, index_disks, require, root
from planos_vga import masks, unpack_pixels
from seleccion_dos import SeleccionDOS


@lru_cache(None)
def disks():
    return index_disks(root / "MONKEY")


def script(room, name):
    block = disks()[room, name][2]
    start = {b"OC": 0, b"LS": 7, b"SC": 6, b"EN": 6, b"EX": 6}[block[4:6]]
    return block[start:]


class Room(SeleccionDOS):
    def __init__(self, number, camera=0):
        super().__init__(number)
        self.number = number
        self.camera = camera
        self.cpu.mem_write(self.ds + 0x2e92, b"\1")
        self.cpu.mem_write(self.ds + 0x4f72, b"\0")
        self.put(0x7732, 1)
        blocks = {tag: body for _, tag, body in children(self.room, 6)}
        self.colors = blocks[b"PA"][8:]
        self.width, self.height = unpack_from("<HH", blocks[b"HD"], 6)
        require(camera % 8 == 0 and 0 <= camera <= self.width - 320, number)
        bm = blocks[b"BM"][6:]
        self.back = [self.crop(unpack_pixels(bm, self.width, self.height), 1)]
        self.back.extend(self.crop(data, 8) for data in masks(bm, self.width, self.height))
        self.back = tuple(self.back)

    def crop(self, data, stride):
        w, step = 320 // stride, self.width // stride
        return b"".join(data[i:i+w] for i in range(self.camera // stride, len(data), step))

    def put(self, offset, value):
        self.cpu.mem_write(self.ds + offset, pack("<H", value))

    def byte(self, offset):
        return self.cpu.mem_read(self.ds + offset, 1)[0]

    def word(self, offset):
        return int.from_bytes(self.cpu.mem_read(self.ds + offset, 2), "little")

    def state(self, obj):
        return self.byte(0x456a + obj)

    def pos(self, obj):
        slot = self.ids.index(obj) + 1
        return self.byte(0x3ead + slot) * 8, self.byte(0x3ef3 + slot) * 8

    def dispatch(self, code, pc, end=0x652a):
        self.cpu.mem_write(0x70000, code)
        self.cpu.mem_write(self.ds + 0x6f5a, pack("<HH", pc, 0x7000))
        self.cpu.reg_write(UC_X86_REG_SP, 0xf000)
        self._run(0x64fe, end, 50000)
        return self.word(0x6f5a)

    def pickup(self, name, pc, obj):
        code = script(self.number, name)
        require(code[pc:pc+3] == pack("<BH", 0x50, obj), ("pickupObject", name, pc))
        # Destino de la copia de OC en vez de pedir memoria al gestor DOS.
        # 79E8 conserva la copia, el propietario, el estado y la invalidación.
        slot = next(i for i in range(1,80) if not self.word(0x34c4 + 2*i))
        target = 0x6500 + 0x40*(slot-1)
        require(target < 0x6fc0 and len(script(self.number, f"OC_{obj:04}")) <= 1024,
                ("espacio de inventario",obj))
        def allocate(cpu, *_):
            cpu.reg_write(UC_X86_REG_AX, 0)
            cpu.reg_write(UC_X86_REG_DX, target)
            cpu.reg_write(UC_X86_REG_IP, 0x7a25)

        hook = self.cpu.hook_add(UC_HOOK_CODE, allocate, begin=0x7a22, end=0x7a22)
        try:
            # Hasta la notificación de inventario. No ejecutar el panel de verbos.
            after = self.dispatch(code, pc, 0x7ad5)
        finally:
            self.cpu.hook_del(hook)
        require(after == pc+3 and self.state(obj) == 0x11 and self.byte(0x5114) == 1,
                ("estado tras recoger", obj))
        require(self.cpu.mem_read(target*16+5,1)[0] == slot and self.word(0x34c4 + 2*slot) == obj,
                ("casilla de inventario", obj))
        return after

    def draw(self, queued=False):
        """Devuelve los índices visibles y los planos de profundidad de una página."""
        self.cpu.reg_write(UC_X86_REG_SP, 0xf000)
        self._run(0x48fc, 0x4922, 5000)
        # Rutinas VGA. La descompresión de franjas usa SS como segmento de datos.
        cpu = self.cpu
        cpu.reg_write(UC_X86_REG_SP, 0xf000)
        cpu.reg_write(UC_X86_REG_SS, self.ds >> 4)
        left = self.camera // 8
        for offset, value in ((0x32ce, 0), (0x3ba0, 0x100), (0x32d0, 0),
                              (0x394a, left), (0x4cd6, left+39),
                              (0x4cb8, len(self.back)), (0x6f6e, 0), (0x6f70, 0x8000),
                              (0x6f8e, 0), (0x6f90, 0x9000), (0x6f2a, 0), (0x6f2c, 8000)):
            self.put(offset, value)
        addresses = (0x80006+self.camera, 0x90006+left, 0x90006+8000+left)
        require(len(self.back) <= len(addresses), self.number)
        for address, data in zip(addresses, self.back):
            cpu.mem_write(address, data)
        self.orders = []

        def observe(cpu, *_):
            self.orders.append(self.ids[self.byte(0x3455)-1])

        hook = cpu.hook_add(UC_HOOK_CODE, observe, begin=0x4afc, end=0x4afc)
        try:
            start, end = (0x4aca, 0x4af9) if queued else (0x4a5a, 0x4ac7)
            self._run(start, end, 6000000)
        finally:
            cpu.hook_del(hook)
            cpu.reg_write(UC_X86_REG_SS, 0x3000)
        return tuple(bytes(cpu.mem_read(addr, len(buf))) for addr, buf in zip(addresses, self.back))

# (sala, 0O, píxeles VGA distintos, bits de máscara distintos).
# El contraste fuerza cada estado 1 por separado para medir el efecto
# potencial. Las pruebas siguientes distinguen los estados alcanzables.
CASES = {
    80: (7, "0200800f", 64, 0),
    91: (7, "0000800f", 64, 0),
    92: (7, "0000800f", 64, 0),
    904: (7, "0200800f", 64, 0),
    108: (8, "0200000f", 48, 64),
    **{n: (10, "0000000f", 512, 167) for n in range(117,122)},
    175: (14, "0100800f", 0, 0),
    951: (14, "0200000f", 0, 0),
    282: (21, "0000800f", 3274, 178),
    439: (33, "0000800f", 3072, 0),
    666: (58, "0000000f", 0, 3840),
    667: (58, "0000000f", 0, 3840),
    668: (58, "0000000f", 0, 3456),
    669: (58, "0000000f", 0, 2304),
    800: (59, "0000000f", 64, 0),
    754: (72, "0000000f", 2304, 1088),
    759: (72, "0100000f", 225, 0),
    783: (75, "2200000f", 64, 0),
    791: (75, "0000800f", 113, 574),
}
RESTORED = {91, 904, 759}


def inventory():
    # La misma ruta de exportación que usa el juego. No se escribe la cabecera.
    sys.path.insert(0, str(root/"tools"))
    import recursos
    emitted, woods = set(), {}
    bitmap, emit = recursos.bitmap, getattr(recursos, "emit", None)

    def observe(name, path, *args, **kwargs):
        if path.startswith("objects/"):
            emitted.add(tuple(map(int, Path(path).stem.split("-"))))
        bitmap(name, path, *args, **kwargs)

    def capture(line):
        if "map<int,Clearing> clearings=" in line:
            for n, body in re.findall(r"\{(\d+),\{&scene\d+b?,(.*?)\},\{\{", line):
                woods[int(n)] = [tuple(map(int, row)) for row in
                                 re.findall(r"tile(\d+),\{(\d+),(\d+)\}", body)]

    try:
        recursos.bitmap, recursos.emit = observe, capture
        recursos.export()
    finally:
        recursos.bitmap, recursos.emit = bitmap, emit
        sys.path.pop(0)
    original = {(r, int(name[3:])) for (r, name), (_, _, buf) in disks().items()
                if name.startswith("OI_") and len(buf)>8}
    assets = {tuple(map(int,p.stem.split("-"))) for p in (root/"assets/objects").glob("*.png")}
    require(original == assets and len(original) == 606, original ^ assets)
    excluded = {item for item in original if item[0] == 90}
    expected = {(r, n) for n, (r, *_) in CASES.items() if n not in RESTORED}
    require(len(excluded) == 18 and not (excluded & emitted), "OI de la sala 90")
    require(original - excluded - expected == emitted,
            ("vínculos de OI cambiados", (original - excluded - expected) ^ emitted))
    require(set(woods) == set(range(201,221)) | {1207,1209}, sorted(woods))
    print("OI de disco", len(original), "vinculados", len(emitted),
          "sala 90", len(excluded), "sin vínculo", len(expected))
    return woods


def compose(vm, layers):
    """Superponer los PNG y sus máscaras locales como Screen::tile."""
    size = 320, vm.height
    images = [Image.frombytes("P" if i == 0 else "1", size, data)
              for i, data in enumerate(vm.back)]
    for obj, x, y in layers:
        key = f"{vm.number:04}-{obj:04}"
        for i, image in enumerate(images):
            name = f"object-masks/{key}-{i}.png" if i else f"objects/{key}.png"
            with Image.open(root/"assets"/name) as tile:
                image.paste(tile, (x-vm.camera, y))
    return tuple(image.tobytes() for image in images)


def difference(before, after):
    return (sum(a != b for a,b in zip(before[0], after[0])),
            sum((a^b).bit_count() for x,y in zip(before[1:], after[1:]) for a,b in zip(x,y)))


def forced():
    directory = next(buf for _, tag, buf in children((root/"MONKEY/000.LFL").read_bytes(),0)
                     if tag==b"0O")
    for obj, (r, entry, pixels, bits) in CASES.items():
        vm = Room(r, 320 if r == 33 else 0)
        require(directory[8+4*obj:12+4*obj].hex() == entry and vm.state(obj) == 15,
                ("0O", r, obj))
        oc = script(r, f"OC_{obj:04}")
        item = next(o for o in json.loads((root/f"game/rooms/{r:04}.json").read_bytes())["objects"]
                    if o["id"] == obj)
        x, y = vm.pos(obj)
        require((x,y,oc[11]*8,oc[17]&248) == (item["x"],item["y"],item["width"],item["height"]),
                ("OC", r, obj))
        before = vm.draw()
        require(obj not in vm.orders, ("activación al cargar", obj))
        existing = [(n,*vm.pos(n)) for n in vm.orders]
        require(before == compose(vm,existing), ("página inicial", obj))
        vm.estado(obj,1)
        after = vm.draw()
        require(obj in vm.orders and after == compose(vm,[(n,*vm.pos(n)) for n in vm.orders]),
                ("estado 1", obj))
        require(difference(before,after) == (pixels,bits), (obj,difference(before,after)))
        print(f"{r:02}/{obj:03}   {entry}   ({x},{y})   {pixels} píxeles   {bits} bits")


def traces():
    for (number, name), (disk, _, raw) in sorted(disks().items()):
        if name.startswith("OI_"):
            continue
        base = root / f"src/salas/DISK_{disk:04}/LE/LF_{number:04}"
        p = (base if name.startswith("SC_") else base/"RO") / (name+".sc")
        code = script(number, name)
        if not code and number == 88:
            continue
        lines = p.read_text("utf8").splitlines()
        require(raw.startswith(bytes.fromhex(lines[0][7:])), p)
        for line in lines[2:]:
            m = re.match(r"^([\dA-F]{4}): (drawObject|setState|pickupObject)\(([^,)]+)", line)
            if not m:
                continue
            pc = int(m[1],16)
            literal = m[3].isdigit()
            obj = int(m[3]) if literal else m[3]
            yield number, name, pc, code[pc:pc+7], m[2], obj


def pickup_tests():
    counts = Counter()
    seen = Counter()
    displays = Counter()
    for r, name, pc, code, op, obj in traces():
        direct = isinstance(obj, int)
        opcode = {"drawObject": 5, "setState": 7, "pickupObject": 0x50}[op]
        require(code[0] == opcode + (0 if direct else 128), (r, name, pc, op))
        counts[direct] += 1
        if not direct:
            continue
        require(unpack_from("<H",code,1)[0] == obj, (name, pc, obj))
        if obj not in CASES:
            continue
        if op == "drawObject":
            require((r,name) == (58,"EN"), (r,name,pc,obj))
            displays[obj] += 1
            continue
        if op == "setState":
            require(code[3] == 0 and obj in {80,92,108,439,666,667,668,669,783,800},
                    (r,name,pc,obj))
            continue
        if r == 10 and name == "SC_0001":
            continue  # Arranques por capítulo. Las pruebas usan el origen jugable.
        require(CASES[obj][0] == r, (obj,r))
        seen[obj] += 1
        vm = Room(r)
        before = vm.draw()
        after = vm.pickup(name, pc, obj)
        if code[3] in (0x07,0x29):
            vm.dispatch(script(r,name),after)  # setState o setOwnerOf contiguo
        state = 0x1e if obj==175 else 0x11 if obj in (91,904,951,759) else 1
        require(vm.state(obj) == state, (r,name,pc,obj,state))
        page = vm.draw()
        require((obj in vm.orders) == (state >= 16), (obj, vm.orders))
        expected = compose(vm, [(obj,*vm.pos(obj))]) if obj in RESTORED else before
        require(page == expected, ("resultado de recoger",obj))
        if obj in RESTORED:
            require(difference(before,page) == CASES[obj][2:], ("cambio visible",obj))
            colors = vm.colors
            changed = sum(colors[x*3:x*3+3] != colors[y*3:y*3+3]
                          for x,y in zip(before[0],page[0]))
            require(changed == CASES[obj][2], ("RGB",obj))
    require(counts == {True:986,False:103}, counts)
    require(displays == {666:16,667:3,668:18,669:16}, displays)
    require(seen == {80:1,91:1,92:1,108:1,175:2,759:1,783:1,800:2,904:1,951:1}, seen)
    # Las dos extracciones de OC 83 comparten posición e imagen.
    vm = Room(7)
    vm.pickup("OC_0083",0xaf,91)
    paper = vm.draw()
    vm.pickup("OC_0083",0xdf,904)
    require(vm.draw() == paper and vm.orders == [904,91], ("cofre",vm.orders))
    print("986 órdenes literales y 103 con variable. 12 recogidas y el par de OC 83.")


def other_scenes():
    empty = (117,118,119,120,121,282,439,791)
    for obj in empty:
        r = CASES[obj][0]
        oc = script(r, f"OC_{obj:04}")
        require(len(oc) == 21 and oc[18:] == b"\x14\0\0", ("OC sin verbo ni nombre",obj))
    vm = Room(10)
    require(vm.dispatch(script(10,"SC_0149"),0x190) == 0x197, "SC 149, título")
    expected = compose(vm, [(113,48,24)])
    for queue in (True,False):
        require(vm.draw(queue) == expected and vm.orders == [113], ("título",vm.orders))
    require(vm.dispatch(script(10,"EX"),5) == 9, "EX 10")
    require(vm.draw() == vm.back and not vm.orders, "salida del título")

    for seed, variant in ((1,False),(3,True)):
        vm = Room(21)
        vm.cpu.mem_write(vm.ds + 0x544c,pack("<I",seed))
        vm.cpu.mem_write(vm.ds + 0x5564,pack("<I",seed+1))
        en = script(21,"EN")
        pc = 0x2f
        for _ in range(4):
            pc = vm.dispatch(en,pc)
            if pc == 0x43:
                break
        require(pc == 0x43 and vm.word(0x7730) == int(variant), ("sorteo",seed))
        expected = compose(vm, [(281,88,0)]) if variant else vm.back
        require(vm.state(282)==15 and vm.draw()==expected and vm.orders==([281] if variant else []),
                ("claro",seed,vm.orders))
    vm = Room(33,320)
    for state in range(16):
        vm.estado(439,state)
        vm.dispatch(script(33,"EN"),0x1a)
        require(vm.state(439)==15 and vm.draw()==vm.back, ("muelle",state))

    oc = script(72,"OC_0754")
    require(oc[19:29] == bytes.fromhex("0124000224000a250000") and oc[0x24]==0,
            "OC 754, Abrir y Cerrar")
    require(oc[0x25:0x2d] == bytes.fromhex("2421034dffffffff"), "OC 754, salida")
    hull = script(75,"LS_0201")
    require(tuple(unpack_from("<H",hull,o+1)[0] for o in range(0,0x40,8)) ==
            (785,788,786,789,787,790,786,789), "LS 201, luces")
    # El segundo efecto calcula el objeto como getRandomNr(2) + 777.
    require(script(75,"LS_0202")[4:0x11] == bytes.fromhex("ac0040061600000201090302ff"),
            "LS 202, intervalo 777–779")
    print("Título 113, dos variantes del claro, dieciséis entradas al muelle, puerta y luces.")


def forest(woods):
    en = script(58,"EN")
    draws = Counter()
    for alias, layers in sorted(woods.items()):
        r = alias % 1000
        alt = alias >= 1000
        vm = Room(58)
        vm.put(0x7738,r)
        vm.put(0x7730+2*101,212 if alt else 218)
        vm.cpu.mem_write(vm.ds + 0x4d44 + 546//8,bytes([int(alt) << (546%8)]))
        pc = 0x65
        for _ in range(256):
            if pc == 0x979:
                break
            if pc == 0x4ce:
                pc = 0x4d7  # Precarga de sonido
            elif pc == 0x757:
                pc = 0x789  # Paleta de las flores y comienzo de SC 8
            elif en[pc] == 0x30:
                pc += 4  # setBoxFlags sin efecto en el dibujo de objetos
            else:
                require(en[pc] in (5,7,0x5d,0x48,0x18,0xa8), ("EN 58",alias,hex(pc)))
                pc = vm.dispatch(en,pc)
        require(pc == 0x979, ("final de dibujo",alias))
        expected = compose(vm,layers)
        for queue in (True,False):
            page = vm.draw(queue)
            require(page == expected, ("bosque",alias,queue,difference(page,expected)))
            if queue:
                draws.update(n for n in vm.orders if 666 <= n <= 669)
                require([(n,*vm.pos(n)) for n in vm.orders if n<666] == layers,
                        ("capas emitidas",alias,vm.orders,layers))
    require(draws == {666:16,667:2,668:19,669:17}, draws)
    print("Bosque con",len(woods),"configuraciones y dos recorridos de dibujo.",draws)


if __name__ == "__main__":
    layers = inventory()
    forced()
    pickup_tests()
    other_scenes()
    forest(layers)
