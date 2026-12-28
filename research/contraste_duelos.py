"""Contrasta los guiones simultáneos del claro, el casco, la carta y Mirar."""
from struct import pack
from subprocess import run
from sys import argv

from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_AX, UC_X86_REG_IP

from ritmo_melee import ROOT, Scheduler, index_disks, require


def banderines(disk, programa):
    # EN 52 fija el orden de las cinco tareas. Se inyectan posiciones para
    # cruzar ambos umbrales de cámara, la barrera y el cambio de velocidad.
    require(disk[52, 'EN'][2][6 + 0x52:] == bytes.fromhex(
        '2acaff 2ac9ff 2acbff 6ac8017002ff 6ac8017302ff 00'), 'orden de arranque en EN 52')
    tareas = [(disk[52, f'LS_{n:04}'][2][7:], 0, args)
              for n, args in ((202, {}), (201, {}), (203, {}),
                              (200, {0: 624}), (200, {0: 627}))]
    saltar = {1: {0x18: 0x1c, 0x1c: 0x1e},
              2: {0x0d: 0x10, 0x1d: 0x20, 0x20: 0x27},
              3: {}, 4: {0x1b: 0x22, 0x3d: 0x44}, 5: {0x1b: 0x22, 0x3d: 0x44}}
    semilla = (0xa943de35, 0x37a9ed27)
    s = Scheduler()
    for direccion, valor in zip((0x544c, 0x5564), semilla):
        s.cpu.mem_write(s.vm.DS + direccion, pack('<I', valor))
    for direccion in (0x4f78, 0x5be8):
        s.word(direccion, 52)
    s.word(0x7740, 12)
    entradas = ((7, 217), (8, 229), (7, 228), (6, 201), (4, 185),
                (4, 177), (6, 200), (7, 215), (8, 230), (7, 221))
    cuadros, muestras, sorteos, barreras, camara = [0, 0], [], [], [], []
    ciclos = 180

    def observar(s, pc):
        tarea = s.number(0x6000, 1)
        s.skip = saltar[tarea]
        if s.tick > len(muestras):
            muestras.append((*cuadros, s.number(0x544c, 4), s.number(0x5564, 4)))
        if s.tick >= ciclos:
            s.stop = pc
            return
        zona, x = entradas[s.tick % len(entradas)]
        if tarea == 1:
            s.word(0x3d1c, x)
            s.cpu.mem_write(s.vm.DS + 0x4f55, bytes([zona]))
            if pc == 0x1c:
                barreras.append(s.tick)
        elif tarea == 2 and pc in (0x0d, 0x1d):
            camara.append((s.tick, pc))
        elif tarea == 3 and pc in (0x16, 0x2a):
            require((s.number(0x4fc2), s.number(0x4ffe)) ==
                    ((8, 2) if zona <= 7 else (16, 8)), ('paso', s.tick, zona))
        elif tarea in (4, 5):
            if pc in (0x1b, 0x3d):
                cuadros[tarea - 4] = s.local(1 if pc == 0x1b else 3)
            elif pc in (0x30, 0x52):
                sorteos.append((s.tick, s.local(0)))

    s.run(tareas[0][0], 0, None, callback=observar, parallel=tareas[1:])
    require(barreras == list(range(3, ciclos, 10)), barreras)
    require(camara == [(t + k, pc) for t in range(0, ciclos, 10)
                       for k, pc in ((1, 13), (3, 29), (8, 13), (9, 29))], camara)
    require(len(sorteos) == 120 and sorteos == sorted(sorteos), sorteos)
    salida = run([programa], input=f'52 0 0 0 0 0 0 {ciclos}\n',
                 text=True, capture_output=True, check=True).stdout.splitlines()
    require(len(salida) == len(muestras) == ciclos, 'muestras de banderines')
    pasos = (0, 1, 2, 1)
    for t, linea in enumerate(salida):
        if t:
            i, _, j, _, a, b = map(int, linea.split()[2:])
            esperado = (624 + pasos[i], 627 + pasos[j], a, b)
        else:
            esperado = (624, 627, *semilla)
        require(muestras[t] == esperado, (t, muestras[t], esperado))
    juntos = len(sorteos) - len({t for t, _ in sorteos})
    print('Sala 52. Cinco guiones,', ciclos, 'ciclos,', len(sorteos),
          'sorteos,', juntos, 'pares,', len(camara), 'órdenes de cámara,',
          len(barreras), 'cancelaciones. Cuadros y registros coincidentes.')


def casco(disk):
    # LS 210 se ejecuta en aislamiento. No inventa una entrada desde LS 207.
    codigo = disk[51, 'LS_0210'][2][7:]
    require(codigo[0x0c:0x10] == bytes.fromhex('91 0100 06') and
            codigo[0x15:0x19] == bytes.fromhex('91 0100 07'), 'poses de LS 210')
    for actor in (3, 4):
        for objeto in (331, 333, 378):
            s = Scheduler()
            direccion = 0x4d44 + 103 // 8
            s.cpu.mem_write(s.vm.DS + direccion, b'\x00')
            # Se omiten corte, poses y dibujo. Se ejecutan las esperas, las
            # bifurcaciones y la escritura del bit 103.
            s.run(codigo, 0, 0x3f, {7: 0xc, 0xc: 0x10, 0x15: 0x19,
                                   0x23: 0x24, 0x27: 0x3f}, {0: objeto, 2: actor})
            pasos = [(pc, t) for pc, t, _ in s.events if pc in (0xc, 0x15, 0x1e, 0x27)]
            require(pasos == ([(0xc, 0), (0x15, 5), (0x1e, 10)] if objeto == 333
                              else [(0x27, 0)]), (actor, objeto, pasos))
            require(s.number(direccion, 1) == (128 if objeto == 333 else 0), 'bit 103')
    print('LS 210 aislado. Dos destinatarios, tres objetos. Poses 6 y 7 en 0 y 5,',
          'bit 103 en 10. Rechazo inmediato en 0027.')


def carta(disk):
    # La misma instalación rige tanto la lectura como la vuelta a la pose de
    # reposo. Se fijan orientación y traje. El reloj excluye el desplazamiento.
    codigo = disk[61, 'SC_0136'][2][6:]
    for fijo in (0, 1):
        for giro in (0, 1):
            s = Scheduler()
            s.word(0x7730 + 51*2, fijo)

            def actor(s, pc):
                if pc in (0x4b, 0x5c, 0xfe):
                    s.word(0x7730, {0x4b: giro, 0x5c: 1, 0xfe: 68}[pc])

            antes = s.run(codigo, 0x41, 0xaf,
                          {0x4b: 0x50, 0x57: 0x5b, 0x5c: 0x61, 0x68: 0x6e,
                           0x6e: 0x72, 0x94: 0x9a, 0x9a: 0x9d, 0x9d: 0xa0,
                           0xa3: 0xa7, 0xa7: 0xac, 0xac: 0xaf}, callback=actor)
            ruta = [pc for pc, _, _ in s.events if pc in (0x6e, 0x8f, 0x94, 0xa3, 0xa7)]
            require(ruta == ([0x6e, 0x94] if fijo else [0xa3, 0xa7]), ruta)
            require(antes == (20 + giro if fijo else 0), (fijo, giro, antes))
            despues = s.run(codigo, 0xf4, 0x12c,
                            {0xfe: 0x103, 0x10b: 0x10f, 0x113: 0x119, 0x128: 0x12c},
                            callback=actor)
            ruta = [pc for pc, _, _ in s.events if pc in (0x10b, 0x113, 0x11c, 0x128)]
            require(ruta == ([0x10b, 0x113] if fijo else [0x128]), ruta)
            require(despues == (5 if fijo else 0), (fijo, giro, despues))
    print('SC 136. Sin instalación 00A3/00A7 y 0128. Con instalación 006E/0094',
          'y 010B/0113. Veinte ciclos de lectura, uno opcional de giro y cinco de salida.')


def mirar(disk):
    # LS 200 remite Mirar a SC 4, que envía la frase a SC 2. La sala está
    # iluminada, los objetos pertenecen al protagonista y la distancia es 0.
    local = disk[51, 'LS_0200'][2][7:]
    interfaz = disk[10, 'SC_0004'][2][6:]
    frase = disk[10, 'SC_0002'][2][6:]
    # Se enlazan los tres despachos por separado. Comprobar el destino y
    # los parámetros de cada transferencia antes de alimentar la siguiente.
    require(disk[51, 'LS_0207'][2][7+0xdac:7+0xdb1] == bytes.fromhex('1a2000c800'),
            'instalación de LS 200')
    require(local[0x128:0x134] == bytes.fromhex('4204810040810140810240ff'), 'SC 4')
    require(interfaz[0x451:0x458] == bytes.fromhex('f96b006c006d00'), 'orden de SC 4')
    require(frase[0x39a:0x3a6] == bytes.fromhex('f701400040810240810040ff'), 'objeto de SC 2')
    s = Scheduler()

    def buscar(cpu, addr, size, data):
        s.word(0x38dc, 0)
        s.word(0x38de, 0x4f00)
        cpu.reg_write(UC_X86_REG_AX, 1)
        cpu.reg_write(UC_X86_REG_IP, 0xaa69)

    def estado(s, pc):
        if pc == 0x171:
            require(s.number(0x7730) == offset, ('entrada', objeto))
        if pc in (0x282, 0x2a4, 0x2e9):
            s.word(0x7730, int(pc != 0x2e9))

    s.cpu.hook_add(UC_HOOK_CODE, buscar, begin=0xaa56, end=0xaa56)
    s.word(0x34ba, 0)
    s.word(0x34bc, 0)
    objetos = ((331, 41, 0x46), (333, 41, 0x39), (378, 41, 0xdf), (391, 29, 0x34),
               (402, 30, 0x2d), (410, 30, 0x2b), (411, 30, 0x31), (472, 35, 0x20),
               (497, 38, 0x2e), (630, 53, 0x2d), (670, 58, 0x33), (721, 44, 0x30),
               (729, 64, 0x26))
    for objeto, sala, offset in objetos:
        cuerpo = disk[sala, f'OC_{objeto:04}'][2]
        s.cpu.mem_write(0x4f000, cuerpo)
        for i in range(6):
            args = {0: 1, 1: 101 + i, 2: 1}
            # Ir a termina sin seleccionar. Dar espera al segundo objeto.
            # Solo Mirar envía la frase desde este primer clic.
            for verbo, fin, elegido, espera in ((10, 0x36c, 0, 0), (3, 0x4a4, objeto, 132),
                                                (9, 0x451, objeto, 0)):
                for var, valor in ((107, verbo), (108, 0), (109, 0), (110, 0), (134+i, objeto)):
                    s.word(0x7730 + 2*var, valor)
                s.run(local, 0, 0x128, local=args)
                s.run(interfaz, 0, fin, {0x40e: 0x411, 0x446: 0x448, 0x44f: 0x451}, args)
                orden = [s.number(0x7730 + 2*var) for var in (107, 108, 109, 110)]
                require(orden == [verbo, elegido, 0, espera], ('frase', i, objeto, orden))
                if verbo == 9:
                    s.run(frase, 0x16a, 0x39a, {0x27d: 0x282, 0x29f: 0x2a4, 0x2e2: 0x2e9},
                          {0: orden[0], 1: orden[1], 2: orden[2], 3: 1}, estado)
                    require(s.number(0x7730) == 0, ('distancia', objeto))
    for saldo in (1, 2):
        s.word(0x7730 + 2*194, saldo)
        s.run(disk[38, 'OC_0497'][2], 0x2e, 0x35 if saldo == 1 else 0x4b)
    print('Ir a, Dar y Mirar en la carpa. Seis ranuras por', len(objetos),
          'objetos. Mirar alcanza SC 4 → SC 2 → OC. Las dos ramas del saldo.')


def condimentar(disk):
    # SC 8 usa las clases de la tabla 0O. Se conserva Var[110] entre los
    # clics en ambas ranuras y se comprueba la orden que recibe el objeto.
    indice = (ROOT / 'MONKEY/000.LFL').read_bytes()
    base = indice.index(bytes.fromhex('a8 0f 00 00 30 4f e8 03')) + 8
    carpa = disk[51, 'LS_0200'][2][7:]
    interfaz = disk[10, 'SC_0004'][2][6:]
    uso = disk[10, 'SC_0008'][2][6:]
    petalo = disk[58, 'OC_0670'][2]
    for comida, comienzo, nombre, retirar, reenvio in (
            (331, 0x72, 0x80, 0x96, 0x5b), (378, 0x8f, 0x96, 0xae, 0x6b)):
        objeto = disk[41, f'OC_{comida:04}'][2]
        for primero, segundo in ((comida, 670), (670, comida)):
            s = Scheduler()
            for n in (primero, segundo):
                pos = base + 4*n
                s.cpu.mem_write(s.vm.DS + 0x228a + 3*n, indice[pos:pos+3])
            for n, valor in ((107, 8), (108, 0), (109, 0), (110, 0),
                             (134, primero), (135, segundo)):
                s.word(0x7730 + 2*n, valor)
            for clic in (0, 1):
                args = {0: 1, 1: 101 + clic, 2: 1}
                s.run(carpa, 0, 0x128, local=args)
                s.run(uso, 0, 0x22, local={0: primero})
                s.run(interfaz, 0, 0x451 if clic else 0x4a4,
                      {0x3ca: 0x3d0, 0x40e: 0x411, 0x446: 0x448, 0x44f: 0x451}, args)
                orden = [s.number(0x7730 + 2*n) for n in (107, 108, 109, 110)]
                require(orden == [8, primero, segundo if clic else 0, 130], orden)
            if primero == 670:
                s.run(petalo, 0x54, reenvio, local={0: comida})
                require(petalo[reenvio:reenvio+6] == pack('<BBHH', 0x19, 8, comida, 670),
                        ('orden de OC 670', petalo[reenvio:reenvio+6].hex()))
            s.run(objeto, comienzo, retirar, {nombre: retirar}, {0: 670})
            require(any(pc == nombre for pc, _, _ in s.events), ('nombre', comida))
            require(objeto[retirar:retirar+8] == bytes.fromhex('29 9e02 00 29 9e02 0f'),
                    ('retirada de 670', objeto[retirar:retirar+8].hex()))
            if comida == 331:
                require(s.number(0x228a + 3*331, 1) & 32, 'clase 134 de la carne')
    # La orden de casco en 0120 solo es válida para el primer objeto de Usar.
    s.word(0x7730 + 2*107, 8)
    s.word(0x7730 + 2*108, 670)
    s.word(0x7730 + 2*110, 130)
    s.word(0x7730 + 2*135, 333)
    s.run(carpa, 0, 0x128, local={0: 1, 1: 102})
    require(s.number(0x7730 + 2*108) == 670, 'cacerola como segundo objeto')
    print('Usar en la carpa. OC 331 y 378 con 670 en ambos órdenes. Clase 130,',
          'cambio de nombre, retirada del pétalo y clase 134 de la carne.')


if __name__ == '__main__':
    discos = index_disks(ROOT / 'MONKEY')
    banderines(discos, argv[1])
    casco(discos)
    mirar(discos)
    condimentar(discos)
    carta(discos)
