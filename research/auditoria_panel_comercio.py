"""R39 y R47. Verbo, tinta y selección de los dos paneles de SC 22."""
from argparse import ArgumentParser
import json
from pathlib import Path
import subprocess

from bloques import require, root
from partida_vga import Partida


VERBOS = (1, 2, 6, 7, 10, 11, 13, 3, 8, 9, 4, 5)
LORO = (18, 19, 20, 28, 22, 23, 24, 25, 26, 27, 21, 29)


def fila(g, nombre, tecla):
    x, y = g.hero
    mx, my = g.status()["mouse"]
    return f"{nombre} {g.room} {g.camera} {x} {y} {mx} {my} {tecla} {g.b(0x456a+401)>>4}"


def muestras(g, orden, cueva):
    filas = []
    imágenes = {}

    def capturar(nombre, tecla):
        # La primera bandera puede bajar al actualizar el cursor. Dar tiempo
        # a que termine el refresco antes de leer la franja de órdenes.
        g.wait(lambda: g.control == (1, 1), 18)
        g.dump("panel_" + nombre)
        filas.append(fila(g, nombre, tecla))
        # La primera línea del inventario comienza en 152. No se cuenta el
        # pie del panel de Isla situado debajo de los verbos a partir de 189.
        corte = g.a.rgb().convert("RGB").crop((0, 144, 320, 189))
        imágenes[nombre] = {p: (r << 16 | v << 8 | b) & 0xFCFCFC
                            for p, (r, v, b) in enumerate(corte.getdata(), 144*320)
                            if (p < 152*320 or p % 320 < 150) and r+v+b}

    def apuntar(nombre, x, y, tecla="-"):
        if tecla != "-":
            g.key(tecla, after=30)
        g.move(x, y).step(55)
        capturar(nombre, tecla)

    def emitir(nombre, objeto, x, y):
        apuntar(nombre, x, y)
        require(g.var(108) == objeto, ("objeto", nombre, g.status()))
        g.key("l", after=31)
        capturar("mirar_" + nombre, "l")
        g.click(x, y, after=34)
        require(g.var(107) == 10 and g.actor(1)["moving"], ("marcha", nombre, g.status()))
        capturar("orden_" + nombre, "l")
        normal = imágenes["mirar_" + nombre]
        enviada = imágenes["orden_" + nombre]
        require(normal.keys() == enviada.keys() and normal != enviada, ("tinta", nombre))

    g.restore("muelle")
    apuntar("muelle", 25, 40)
    apuntar("mirar_muelle", 25, 40, "l")
    apuntar("ir_muelle", 25, 40, "w")
    emitir("poster", 438, 268-g.camera, 95)
    g.restore("andar3")
    apuntar("bar", 715-g.camera, 105)
    g.restore("cocina")
    apuntar("cocina", 35, 47)
    apuntar("cacerola", 111, 115)
    apuntar("carne", 80, 100)
    apuntar("coger_carne", 80, 100, "p")
    apuntar("coger_cacerola", 111, 115, "p")

    g.restore("ventas_puerta")
    apuntar("tienda", 670-g.camera, 107)
    espera = json.loads(g.path("ventas_medidas.json").read_bytes())["espera"]
    g.restore("ventas_puerta").step(espera).world(670, 107, after=380)
    require(g.room == 30 and g.var(101) == 34 and g.var(113) == 401, ("entrada", g.status()))
    apuntar("llegada", 190, 107)
    apuntar("pala", 144, 64)
    apuntar("espada", 232, 96)
    apuntar("tendero", 290, 110)
    apuntar("coger_pala", 144, 64, "p")
    apuntar("usar_espada", 232, 96, "u")
    apuntar("puerta", 75, 109, "w")
    require((g.var(182), g.b(0x3dc6+2)) == (2, 14), ("sugerencia de cerrar", g.status()))
    cambios = []
    inicio = g.frame

    def observar(p):
        datos = (p.room, p.var(101), p.var(107), p.var(108), p.var(113),
                 p.var(182), *p.read(0x3dc6, 3))
        if not cambios or datos != cambios[-1][1]:
            cambios.append((p.frame-inicio, datos))

    g.observers.append(observar)
    try:
        g.click(75, 109, after=410)
    finally:
        g.observers.remove(observar)
    require(g.room == 34 and g.var(101) == 30 and g.var(113) == 446 and
            any(r[5] == 0 and r[-1] == 2 for f, r in cambios) and
            g.var(182) == 1 and g.b(0x3dc6+1) == 14, ("regreso", cambios))
    print("Cierre y reapertura de las sugerencias", cambios)
    apuntar("regreso", 75, 109)
    g.restore(f"ruta_{orden}_meathook_loro")
    apuntar("loro", 30, 40)
    apuntar("tocar", 30, 40, "g")
    apuntar("tocar_loro", 215, 80, "g")
    if cueva:
        g.restore("isla_setas")
        require(g.var(357) == 1, ("SC 171", g.status()))
        apuntar("setas", 25, 40)
        g.click(6, 118, after=334)
        emitir("cabeza", 731, 59-g.camera, 20)
    return filas, imágenes, cambios


def paneles(g, programa, orden, cueva):
    filas, imágenes, cambios = muestras(g, orden, cueva)
    líneas = subprocess.check_output([programa], text=True, input="\n".join(filas)+"\n")
    píxeles = {}
    for línea in líneas.splitlines():
        nombre, *valores = línea.split()
        it = iter(map(int, valores))
        motor = {i: color & 0xFCFCFC for i, color in zip(it, it, strict=True)}
        copia = imágenes[nombre]
        require(copia and motor == copia, (nombre, len(copia), len(motor),
                sorted(copia.items() ^ motor.items())[:6]))
        píxeles[nombre] = len(copia)
    require(píxeles.keys() == imágenes.keys(), ("faltan paneles", píxeles))
    print(len(píxeles), "paneles", sum(píxeles.values()), "píxeles")
    return dict(píxeles=píxeles, transición=cambios, entradas=filas)


def cajas(g, programa, orden, loro):
    g.restore(f"ruta_{orden}_meathook_loro" if loro else "muelle")
    g.move(30, 40).step(60)
    ids = LORO if loro else VERBOS
    # Recorrer las filas con el puntero antes de ensayar los cuatro lados.
    zonas, casos = [], []
    for i, verbo in enumerate(ids):
        x, y = (2, 48, 100)[i//4], 153+9*(i % 4)
        fin = (48, 100, 149)[i//4]
        activos = []
        for u in range(x, fin):
            g.move(u, y+4).step(15)
            letra = g.a.rgb().convert("RGB").crop((x, y, fin, y+8))
            if (255, 255, 85) in letra.getdata():
                activos.append(u)
        require(activos and activos == list(range(x, activos[-1]+1)), (verbo, activos))
        límite = activos[-1]
        zonas.append((verbo, x, y, límite-x+1))
        for u, v in ((x-1, y+4), (x, y+4), (límite, y+4), (límite+1, y+4),
                     (x+3, y-1), (x+3, y), (x+3, y+7), (x+3, y+8)):
            inicio = 4 if i == 9 else 9
            tecla = "w" if inicio == 4 else "l"
            g.key(tecla, after=29)
            require(g.var(107) == ids[inicio], ("verbo de control", i, g.status()))
            g.click(u, v, after=33)
            actual = ids.index(g.var(107))
            casos.append((fila(g, len(casos), tecla), actual if actual != inicio else -1, actual))
    líneas = subprocess.check_output([programa, "--cajas"], text=True,
                                    input="".join(f+"\n" for f, _, _ in casos))
    for línea, (datos, activo, seleccionado) in zip(líneas.splitlines(), casos, strict=True):
        nombre, clic, resultado = map(int, línea.split())
        require((clic, resultado) == (activo, seleccionado),
                ("clic", datos, activo, seleccionado, nombre, clic, resultado))
    print("Loro" if loro else "Normal", len(casos), "clics", zonas)
    return dict(zonas=zonas, casos=casos)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("binario", type=Path)
    parser.add_argument("--salida", type=Path, default=root / "build/partidas")
    parser.add_argument("--orden", default="OCM")
    parser.add_argument("--cueva", action="store_true", help="Incluir la marca isla_setas de la sala 65")
    args = parser.parse_args()
    programa = args.binario.resolve()
    with Partida(files=root / "MONKEY", out=args.salida) as g:
        datos = dict(paneles=paneles(g, programa, args.orden, args.cueva),
                     normal=cajas(g, programa, args.orden, False),
                     loro=cajas(g, programa, args.orden, True))
        g.path("panel_comercio.json").write_text(
            json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
