"""R113. Tocar el tendero al saludar, intentar salir debiendo ambos objetos y pagar.

El original parte de la visita al pueblo de ruta_vga_pueblo. La sonda C++
prepara los dos objetos sin pagar en el mismo estado económico y de diálogo.
La semilla se iguala justo antes del sorteo de LS 211 y no al entrar en sala.
"""
from argparse import ArgumentParser
from pathlib import Path
from struct import pack
import json
import subprocess

from bloques import require, root
from cursor_dos import Panel, DS
from partida_vga import Partida
from ruta_vga_pueblo import hasta_tienda


def claves(g):
    return [i for i in range(10) if g.bit(384+i)]


def dinero(g):
    return [g.var(194), g.bit(98), g.bit(99)]


def presente(g, número):
    return any(s[3] == número and s[2] == 2 for s in g.slots())


def entrar(g):
    require(g.room == 34, ("calle alta", g.status()))
    if not g.b(0x456A+446) >> 4:
        g.key("o", after=25).world(670, 107, hold=12, after=500)
        g.wait(lambda: g.b(0x456A+446) >> 4, 850, 7).step(70)
    require(g.room == 34, ("puerta", g.status()))
    g.snapshot("ventas_puerta")
    # La reclamación y el saludo necesitan una visita con el tendero dentro.
    # Si justo salió, entrar más tarde desde la misma puerta, sin alterar el azar.
    for espera in range(0, 301, 15):
        g.restore("ventas_puerta").step(espera)
        g.world(670, 107)
        g.wait(lambda: g.room == 30 and g.control == (1, 1), 900, 2)
        if g.b(0x5be7+11) == 30 and presente(g, 200):
            print("Espera ante la puerta", espera)
            return espera
    raise AssertionError(("Tendero ausente", g.status()))


def saludo(g):
    inicio = g.frame
    hitos = {}

    def observar(p):
        if p.speech and p.var(32) == 4:
            hitos.setdefault("saludo", p.frame-inicio)
        if p.speech and p.var(32) == 14:
            if "Hola" in p.speech:
                hitos.setdefault("orden", p.frame-inicio)
            else:
                hitos.setdefault("pregunta", p.frame-inicio)
        if claves(p) == [2, 5] and p.control[1]:
            hitos.setdefault("menú", p.frame-inicio)

    g.observers.append(observar)
    try:
        g.click(290, 110, True, after=800)
    finally:
        g.observers.remove(observar)
    require(list(hitos) == ["saludo", "orden", "pregunta", "menú"], ("saludo", hitos, g.status()))
    print("Clic previo al saludo, fotogramas hasta cada evento", hitos)
    return hitos


def ventas(g):
    g.world(670, 107, after=502)
    require(g.room == 30 and g.b(0x5be7+11) == 30, ("visita", g.status()))
    g.key("p", after=25).click(144, 64, after=800)
    g.key("p", after=25).click(232, 96, after=760)
    require(410 in g.inventory and 402 in g.inventory, ("dos objetos", g.status()))
    escenas = {}
    cambios = []
    pagos = []
    inicio = g.frame

    def observar(p):
        if not pagos or dinero(p) != pagos[-1][1]:
            pagos.append([p.frame-inicio, dinero(p), p.speech, p.control[1]])
        activos = [(n, estado) for i, estado, clase, n, pc in p.slots()
                   if clase == 2 and n in (156, 204, 211)]
        if not cambios or cambios[-1][1] != activos:
            cambios.append([p.frame-inicio, activos])

    def tomar(nombre, opciones):
        require(claves(g) == opciones and g.control[1], (nombre, claves(g), g.status()))
        g.dump("ventas_" + nombre)
        panel = g.a.rgb().convert("RGB").crop((0, 144, 320, 200))
        pixeles = {p+144*320: r << 16 | v << 8 | b
                   for p, (r, v, b) in enumerate(panel.getdata()) if r+v+b}
        escenas[nombre] = ([*g.hero, *dinero(g)], pixeles)

    g.observers.append(observar)
    try:
        g.click(72, 105, after=970)
        tomar("deuda", [0, 1, 2, 5])
        g.click(310, 146, after=95).move(72, 105).step(21)
        require(not g.speech and claves(g) == [0, 1, 2, 5], ("fuera del texto", g.status()))
        g.key("2", after=660).key("2", after=1400).key("1", after=1500)
        tomar("pala", [0, 2, 5])
        g.key("1", after=660).key("1", after=1010)
        tomar("espada", [2, 5])
        g.snapshot("ventas_espada")
        g.move(28, 146).step(60)
        tomar("resalte", [2, 5])
    finally:
        g.observers.remove(observar)
    require(any((156, 130) in a and any(n == 204 for n, _ in a) for f, a in cambios),
            ("LS 204", cambios))
    require(any((156, 130) in a and any(n == 211 for n, _ in a) for f, a in cambios),
            ("LS 211", cambios))
    print("Reclamación y pagos", pagos)
    return escenas, cambios, pagos


def semilla(panel, muestras, final, resultado):
    # Un fotograma puede terminar entre las dos escrituras del generador
    # o tras el sorteo pero antes de congelar el guion 156. Anclar en dos
    # lecturas estables anteriores y validar los dos registros de llegada.
    for i in range(len(muestras)-1, 0, -1):
        anterior = muestras[i]
        if anterior == final or anterior != muestras[i-1]:
            continue
        for extra in range(6):
            for addr, valor in zip((0x544C, 0x5564), anterior):
                panel.cpu.mem_write(DS+addr, pack("<I", valor))
            panel.script(30, "LS_0211", 0x1DBA)
            actual = tuple(int.from_bytes(panel.cpu.mem_read(DS+a, 4), "little")
                           for a in (0x544C, 0x5564))
            if actual == final:
                require(panel.var(100) == resultado, ("sorteo", panel.var(100), resultado))
                return anterior, extra
            anterior = actual
    raise AssertionError(("semilla", muestras, final, resultado))


def finales(g):
    resultados = {}
    panel = Panel()
    for espera in range(0, 751, 15):
        g.restore("ventas_espada").step(espera)
        muestras = []
        hallado = False

        def observar(p):
            nonlocal hallado
            if hallado:
                return
            if any(s[3] == 156 and s[1] == 130 for s in p.slots()):
                hallado = True
            else:
                muestras.append(p.rng)

        g.observers.append(observar)
        try:
            g.key("2", after=68)
            g.wait(lambda: hallado and g.var(3) and g.var(100) < 5
                   and presente(g, 211) and g.speech and "mirar" not in g.speech.lower(), 1800, 1)
        finally:
            g.observers.remove(observar)
        g.step(2)
        n = g.var(100)
        if n in resultados:
            continue
        fin = g.rng
        sem, extra = semilla(panel, muestras[-18:], fin, n)
        resultados[n] = dict(espera=espera, antes=sem, después=fin, intermedios=extra,
                             páginas=g.speech.split("\xa0\x03"), fotograma=g.frame)
        if len(resultados) == 5:
            break
    require(len(resultados) == 5, ("faltan despedidas", resultados))
    return resultados


def comparar(binario, escenas, salidas, páginas_esperadas=None):
    entrada = "".join(f"{r['antes'][0]} {r['antes'][1]}\n" for r in salidas.values())
    comando = [binario] if páginas_esperadas is None else [binario, "--temas"]
    crudo = subprocess.run(comando, input=entrada, text=True, capture_output=True)
    require(crudo.returncode == 0, (binario, crudo.stderr))
    salida = crudo.stdout.splitlines()
    if páginas_esperadas is not None:
        propias = ["".join(chr(int(c)) for c in l.split()[1:]) for l in salida if l.startswith("texto ")]
        require(propias == páginas_esperadas, ("frases", propias, páginas_esperadas))
        salida = [l for l in salida if not l.startswith("texto ")]
        print("Páginas de conversación", len(propias))
    líneas = iter(salida)
    medidas = {}

    def zona(p, nombre):
        # El original dibuja el puntero físico sobre el menú.
        return nombre != "resalte" or abs(p % 320 - 28) > 10 or abs(p // 320 - 146) > 10

    for nombre, (estado, original) in escenas.items():
        caso, *nums = next(líneas).split()
        nums = iter(map(int, nums))
        estado_motor = [next(nums) for _ in range(5)]
        require((caso, estado_motor) == (nombre, estado), (nombre, caso, estado_motor, estado))
        píxeles = dict(zip(nums, nums, strict=True))
        medidos = {p: v for p, v in original.items() if zona(p, nombre)}
        propios = {p: v for p, v in píxeles.items() if zona(p, nombre)}
        require(medidos.keys() == propios.keys(),
                (caso, len(medidos), len(propios), sorted(medidos.keys() ^ propios.keys())[:10]))
        diferencia = {p for p, v in medidos.items() if v != propios[p]}
        máximo = max(abs((medidos[p] >> c & 255) - (propios[p] >> c & 255))
                     for c in (0, 8, 16) for p in medidos)
        require(all((medidos[p] ^ propios[p]) & 0xFCFCFC == 0 for p in diferencia),
                (caso, máximo, set(medidos.values()), set(propios.values())))
        medidas[nombre] = dict(estado=estado, píxeles=len(medidos), RGB_distinto=len(diferencia),
                                max_delta=máximo, original=sorted(set(medidos.values())),
                                motor=sorted(set(propios.values())))
        print(caso, medidas[nombre])
    for n, ejemplo in salidas.items():
        nombre, a, b, *caracteres = next(líneas).split()
        require(nombre == "salida" and (int(a), int(b)) == ejemplo["después"],
                ("estado tras sorteo", n, a, b, ejemplo))
        páginas, texto = [], ""
        for c in map(int, caracteres):
            if c < 0:
                páginas.append(texto)
                texto = ""
            else:
                texto += chr(c)
        require(not texto and páginas == ejemplo["páginas"], ("texto", n, páginas, ejemplo))
        print("Despedida", n, "espera", ejemplo["espera"], "páginas", len(páginas))
    require(not list(líneas), "Datos inesperados")
    return medidas


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("binario", type=Path)
    parser.add_argument("--salida", type=Path, default=root / "build/partidas")
    parser.add_argument("--desde", default="postcirco")
    parser.add_argument("--en-puerta", action="store_true")
    args = parser.parse_args()
    with Partida(files=root / "MONKEY", out=args.salida) as g:
        g.restore(args.desde)
        if not args.en_puerta:
            hasta_tienda(g)
        espera = entrar(g)
        hitos = saludo(g)
        g.restore("ventas_puerta").step(espera)
        escenas, cambios, pagos = ventas(g)
        salidas = finales(g)
        medidas = comparar(args.binario.resolve(), escenas, salidas)
        g.path("ventas_medidas.json").write_text(json.dumps(dict(
            espera=espera, saludo=hitos, cambios=cambios, pagos=pagos, despedidas=salidas, menús=medidas),
            ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
