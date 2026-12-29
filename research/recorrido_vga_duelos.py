"""Desplazamiento y selección en los menús de esgrima de la copia local.

La partida inicial solo recibe entradas reales. Cada variante de control
parte de una instantánea del menú para contrastar la misma situación.
"""
from argparse import ArgumentParser
import json
import subprocess
from pathlib import Path

if __package__:
    from . import ruta_vga_inicio, ruta_vga_pueblo
    from .partida_vga import Partida
else:
    import ruta_vga_inicio
    import ruta_vga_pueblo
    from partida_vga import Partida


def capturar(g):
    """Recorre una partida continua y conserva menús reales para bifurcar las pruebas."""
    pendientes = {'breve', 'ataque', 'respuesta', 'carla'}
    def localizar(g):
        if g.frame % 7 or g.room not in (44, 49) or not ruta_vga_pueblo._menú_listo(g):
            return
        ataque = 77 in ruta_vga_pueblo._guiones(g)
        n = g.var(307 if ataque else 308)
        if g.var(237 if ataque else 238):
            return
        if n == 6:
            nombre = 'breve'
        elif n >= 8:
            nombre = 'carla' if g.room == 44 else 'ataque' if ataque else 'respuesta'
        else:
            return
        if nombre in pendientes:
            g.snapshot(nombre)
            pendientes.remove(nombre)
            print(nombre, g.frame, g.room, n, flush=True)

    g.observers.append(localizar)
    try:
        ruta_vga_pueblo.jugar(g)
        if pendientes:
            raise RuntimeError(('Menús no alcanzados', sorted(pendientes)))
    finally:
        g.observers.remove(localizar)


def verificar(ok, datos):
    if not ok:
        raise AssertionError(datos)


def contrastar(g, nombre):
    def restaurar():
        g.restore(nombre).step(30)
        verificar(ruta_vga_pueblo._menú_listo(g), g.status())

    restaurar()
    ataque = 77 in ruta_vga_pueblo._guiones(g)
    n = g.var(307 if ataque else 308)
    offset = 237 if ataque else 238
    otro = 238 if ataque else 237
    fijo = g.var(otro)
    opciones = [g.var(309 + i) for i in range(n)]
    máximo = n - 6
    inicio = g.frame
    verificar(máximo >= 0 and not g.var(offset), (nombre, n, g.status()))
    paneles = []
    pruebas = []

    def panel(etiqueta):
        g.move(303, 82).step(40)
        g.capture(nombre + '-' + etiqueta)
        imagen = g.a.rgb()
        huella = original = 14695981039346656037
        texto = flechas = 0
        for y in range(144, 200):
            for x in range(320):
                r, verde, b = imagen.getpixel((x, y))
                rgb = (r << 16) | (verde << 8) | b
                if rgb:
                    if x < 16:
                        flechas += 1
                    else:
                        texto += 1
                huella = ((huella ^ (rgb & 0xfcfcfc)) * 1099511628211) & ((1 << 64) - 1)
                original = ((original ^ rgb) * 1099511628211) & ((1 << 64) - 1)
        paneles.append([g.var(offset), str(huella), texto, flechas, str(original)])

    panel('arriba')

    def acción(entrada, esperado):
        verbos = []
        antes = g.var(offset)
        inicio_accion = g.frame

        def observar(g):
            verbo = g.var(193)
            if verbo and (not verbos or verbos[-1][1] != verbo):
                verbos.append([g.frame - inicio_accion, verbo])

        g.observers.append(observar)
        try:
            if isinstance(entrada, str):
                g.key(entrada, after=44)
            else:
                g.click(*entrada, after=44)
            if esperado >= 120:
                g.wait(lambda: bool(verbos), 1800, 2).step(26)
            elif esperado:
                g.wait(lambda: ruta_vga_pueblo._menú_listo(g), 500, 2)
        finally:
            g.observers.remove(observar)
        después = g.var(offset)
        verificar([v for _, v in verbos] == ([esperado] if esperado else []),
                  (nombre, entrada, esperado, verbos, g.status()))
        verificar(después == antes + {109: -1, 110: 1}.get(esperado, 0)
                  and g.var(otro) == fijo, (nombre, entrada, antes, después, g.status()))
        dato = dict(input=entrada, before=antes, after=después, verbs=verbos)
        if esperado >= 120:
            dato['selected'] = g.var(239 if ataque else 240)
            verificar(dato['selected'] == opciones[antes + esperado - 120], (nombre, opciones, dato))
        else:
            filas = [g.var(166 + i) for i in range(6)]
            verificar(filas == opciones[después:después+6] and ruta_vga_pueblo._menú_listo(g),
                      (nombre, entrada, filas, opciones, g.status()))
        pruebas.append(dato)

    for tecla in ('7', '8', 'q', (0, 145)):
        acción(tecla, 0)
    if máximo:
        acción('a', 110)
        panel('medio')
        for entrada in ('7', '8', (8, 144), (8, 169), (8, 171), (8, 196), (16, 193), (318, 198)):
            acción(entrada, 0)
        acción((0, 145), 109)
        acción((0, 172), 110)
        acción((15, 168), 109)
        acción((15, 195), 110)
        acción('q', 109)
        for _ in range(máximo):
            acción('a', 110)
        panel('abajo')
    acción('a', 0)
    acción((15, 195), 0)
    for _ in range(máximo):
        acción('q', 109)

    for entrada, orden in ([(str(i+1), 120+i) for i in range(6)] +
                           [((16, 145), 120), ((16, 192), 125)]):
        restaurar()
        if máximo:
            acción('a', 110)
        acción(entrada, orden)
    return dict(name=nombre, frame=inicio, room=44 if nombre == 'carla' else 49,
                script=77 if ataque else 76, variable=offset, options=opciones, panels=paneles, tests=pruebas)


def comparar(motor, casos):
    """El binario expresa los clics en VGA y usa y=-1 para los códigos de tecla."""
    listas = ''.join(' '.join(map(str, [len(c['options']), *c['options']])) + '\n' for c in casos)
    salida = subprocess.run([str(motor.resolve()), '--menus-duelo', '--listas'],
                            input=listas.encode('ascii'), check=True, stdout=subprocess.PIPE)
    actuales = []
    paneles = []
    for línea in salida.stdout.decode('utf-8').splitlines():
        if línea.startswith('MENU '):
            _, nombre, *valores = línea.split()
            actuales.append((nombre, *map(int, valores)))
        if línea.startswith('PANEL '):
            _, nombre, posición, huella, texto, flechas, original = línea.split()
            paneles.append([nombre, int(posición), huella, int(texto), int(flechas), original])
    esperados = []
    for caso in casos:
        for orden in caso['tests']:
            entrada = orden['input']
            x, y = (ord(entrada), -1) if isinstance(entrada, str) else entrada
            verbo = orden['verbs'][0][1] if orden['verbs'] else 0
            esperados.append((caso['name'], x, y, orden['before'], orden['after'], verbo, orden.get('selected', 0)))
    verificar(len(actuales) == len(esperados), ('Número de entradas', len(actuales), len(esperados)))
    for i, (actual, esperado) in enumerate(zip(actuales, esperados)):
        verificar(actual == esperado, (i, actual, esperado))
    referencia = [[caso['name'], *panel] for caso in casos for panel in caso['panels']]
    verificar(len(paneles) == len(referencia), ('Número de paneles', len(paneles), len(referencia)))
    for panel, esperado in zip(paneles, referencia):
        verificar(panel[:-1] == esperado[:-1], ('Panel distinto en seis bits', panel, esperado))
    rgb = sum(a[-1] == b[-1] for a, b in zip(paneles, referencia))
    return dict(actions=len(actuales), panels_dac=len(paneles), panels_rgb_before_presentation=rgb)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--salida', type=Path, default=Path('build/menus-vga'))
    parser.add_argument('--reutilizar', action='store_true', help='Usar las cuatro instantáneas de la ejecución anterior')
    parser.add_argument('--motor', type=Path, help='Binario de tests/pueblo.cpp con --menus-duelo')
    args = parser.parse_args()
    with Partida(out=args.salida) as g:
        if not args.reutilizar:
            ruta_vga_inicio.jugar(g, lambda nombre: None)
            capturar(g)
        casos = [contrastar(g, n) for n in ('breve', 'ataque', 'respuesta', 'carla')]
        resumen = dict(core=g.digest, config=g.config, cases=casos)
        if args.motor:
            resumen['compared'] = comparar(args.motor, casos)
            print('Comparación con Isla', resumen['compared'])
        g.path('menus.json').write_text(json.dumps(resumen, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
        for c in casos:
            print(c['name'], c['script'], len(c['options']), 'opciones,', len(c['tests']), 'acciones')


if __name__ == '__main__':
    main()
