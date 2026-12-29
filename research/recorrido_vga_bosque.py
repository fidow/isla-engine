"""Contrasta LF 58 con la copia VGA mediante clics, teclas y lecturas.

Se considera la sala completa (320 x 144). La mochila se verifica aparte.
Se puede repetir el contraste con las huellas conservadas sin la copia VGA.
"""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

import numpy as np

from recorrido_vga_azar import RUTA, muestra

ROOT = Path(__file__).resolve().parents[1]
SALAS = json.loads((ROOT / "game/rooms/bosque.json").read_bytes())
VERBOS = "ocsywptgunflr"  # r representa el botón derecho


def huella(imagen):
    return sha256(imagen.astype("<u4", copy=False).tobytes()).hexdigest()


def imagen(g):
    rgb = np.asarray(g.a.rgb(), dtype=np.uint8)[:144, :, :3] >> 2
    return ((rgb[:, :, 0].astype(np.uint32) << 12) |
            (rgb[:, :, 1].astype(np.uint32) << 6) | rgb[:, :, 2])


def datos(g):
    actor = g.actor(1)
    zona = actor["box"] if 201 <= g.room <= 220 else -1
    return [g.room, actor["x"], actor["y"], actor["face"], zona, int(670 in g.inventory),
            g.bit(546), g.bit(499), g.var(113), g.bit(401), g.var(107)]


def luces(g):
    fila = muestra(g)[0]
    return [fila[2], fila[3], fila[8], fila[9], fila[10], fila[15]]


def estado_luces(g):
    return [*luces(g), g.actor(3)["face"], g.actor(4)["face"]]


def toma(cuadro, estado, previo):
    return [cuadro, *estado[:6], previo[0] if previo[2] else -1, previo[3] if previo[5] else -1,
            *previo[6:]]


def foto(g, total):
    """Los insectos cambian entre tomas. La mediana debe ser mayoría por píxel."""
    inicio = datos(g)
    cuadros, actores = [], []
    for _ in range(total):
        g.step(8)
        cola = []
        for _ in range(7):
            g.step()
            cola.append(estado_luces(g))
        # Evitar muestrear mientras se dibuja un cuadro con la pose anterior.
        for _ in range(48):
            estado = cola[-1]
            for _ in range(3):
                g.step()
                cola.append(estado_luces(g))
            if estado == cola[-1] and 0 <= estado[2] <= 4 and 0 <= estado[5] <= 4:
                break
        else:
            raise AssertionError(("Luces", g.status()))
        if inicio != datos(g) or g.actor(1)["moving"]:
            raise AssertionError(("Reposo", inicio, datos(g)))
        cuadros.append(imagen(g))
        # La primera pasada sobre una franja puede preceder al redibujado
        # del personaje. Conservar también la X y el sentido de cada luz un ciclo antes.
        previo = cola[-8]
        actores.append(toma(g.frame, estado, previo))
    datos_rgb = np.stack(cuadros)
    mediana = np.partition(datos_rgb, total//2, axis=0)[total//2]
    minimo = int(np.count_nonzero(datos_rgb == mediana, axis=0).min())
    if minimo <= total//2:
        raise AssertionError(("No hay mayoría", minimo, inicio))
    return dict(base=huella(mediana), minimo=minimo, luces=actores, serie=huella(datos_rgb))


def pulsar(g, tecla, x, y):
    if tecla not in ("r", "-"):
        g.key(tecla, after=29)
    g.click(x, y, tecla == "r").move(90, 180)


def entrada(g, previa):
    return [previa, g.room, g.var(113), int(449 in g.inventory), g.bit(546),
            int(670 in g.inventory), g.bit(499), g.bit(401)]


def salida(g, destino):
    sala = SALAS[str(g.room)]
    camino = next(k for k, v in sala["paths"].items() if v["room"] == destino)
    if camino == "fondo":
        x = next(o["x"] for o in sala["layers"] if o["object"] == 666)
        return x + 24, 40
    return (8 if camino == "izquierda" else 308), 72


def vista(g, numero, inicio, acciones, total=13):
    return dict(id=numero, inicio=inicio, acciones=acciones, dato=datos(g), **foto(g, total))


def traslado(g, destino):
    x, y = salida(g, destino)
    pulsar(g, "-", x, y)
    g.wait(lambda: g.room == destino, 1900).step(178)
    if g.actor(1)["moving"]:
        raise AssertionError(("Llegada", g.status()))
    return ["c", "-", x, y]


def base(g, fuente, carpeta):
    shutil.copyfile(fuente / "tesoro218.estado", carpeta / "tesoro.estado")
    g.restore("tesoro").step(145)
    if g.room != 218 or 449 not in g.inventory or not g.bit(546):
        raise AssertionError("Se necesita tesoro218.estado con mapa y puente de 209 abierto")
    casos, entradas = [], {}
    for i, destino in enumerate((218, *RUTA)):
        anterior = 85 if not i else g.room
        if i:
            traslado(g, destino)
        if destino in entradas:
            continue
        g.move(90, 180).step(22)
        inicio = entradas[destino] = entrada(g, anterior)
        g.snapshot(str(destino))
        casos.append(vista(g, f"{destino}-entrada", inicio, []))
        x = 89 if g.hero[0] > 160 else 215
        pulsar(g, "-", x, 111)
        g.step(660)
        if g.room != destino:
            raise AssertionError(("Paseo", destino, g.status()))
        casos.append(vista(g, f"{destino}-paseo", inicio, [["c", "-", x, 111]]))
        g.restore(str(destino))
    if len(entradas) != 20:
        raise AssertionError(entradas)
    return casos, entradas


def cruzar(g, entradas):
    casos = []
    for origen in range(201, 221):
        for v in SALAS[str(origen)]["paths"].values():
            destino = v["room"]
            if (origen, destino) == (207, 212):
                continue  # La orilla oriental solo se alcanza desde 212.
            g.restore(str(origen))
            orden = traslado(g, destino)
            nombre = f"{origen}-salida-{destino}"
            if 201 <= destino <= 220:
                casos.append(vista(g, nombre, entradas[origen], [orden], 7))
            else:
                casos.append(dict(id=nombre, inicio=entradas[origen], acciones=[orden], dato=datos(g)))
            if (origen, destino) == (212, 207):
                lado = entrada(g, origen)
                orden = traslado(g, 212)
                casos.append(vista(g, "207-salida-212", lado, [orden], 7))
        for obj in SALAS[str(origen)]["layers"]:
            if obj["object"] == 667:
                destino = SALAS[str(origen)]["paths"]["fondo"]["room"]
                g.restore(str(origen))
                x = obj["x"] + 24
                pulsar(g, "-", x, 40)
                g.wait(lambda: g.room == destino, 1900).step(178)
                casos.append(vista(g, f"{origen}-alias-{destino}", entradas[origen], [["c", "-", x, 40]], 7))
    return casos


def frase(g):
    # La orden de espera de OC 660 divide dos páginas en un único mensaje.
    return g.speech.split("\x03", 1)[0].strip().replace("`", '"')


def texto(g):
    # Se comprueba la primera fila completa, con sus márgenes y posición.
    y = max(1, g.hero[1] - 80)
    cuadros = []
    for _ in range(5):
        g.step(4)
        cuadros.append(imagen(g)[y:y+8])
    return [y, huella(np.partition(np.stack(cuadros), 2, axis=0)[2])]


def respuesta(g, nombre, inicio, tecla, x, y, anteriores=None):
    pulsar(g, tecla, x, y)
    acciones = [*(anteriores or []), ["c", tecla, x, y]]
    caso = dict(id=nombre, inicio=inicio, acciones=acciones)
    for _ in range(116):
        if g.speech.strip() and g.room == inicio[1]:
            g.step(17)
            caso["texto"] = frase(g)
            caso["fila"] = texto(g)
            break
        if g.room != inicio[1]:
            g.step(178)
            break
        g.step(6)
    caso["dato"] = datos(g)
    return caso


def probar_verbos(g, entradas):
    casos = []
    for sala in range(201, 221):
        for obj in SALAS[str(sala)]["layers"]:
            n = obj["object"]
            if not (656 <= n <= 663):
                continue
            x, y = obj["x"] + 24, obj["y"] + 16
            for tecla in VERBOS:
                g.restore(str(sala))
                caso = respuesta(g, f"{sala}-oc-{n}-{tecla}", entradas[sala], tecla, x, y)
                casos.append(caso)
                if sala == 215 and tecla == "p":
                    casos.append(respuesta(g, "215-petalo-repetido", entradas[sala], tecla, x, y, caso["acciones"]))
    for sala, n, x, y in ((218, 666, 144, 40), (218, 667, 248, 40),
                          (215, 668, 308, 72), (215, 669, 8, 72)):
        for tecla in VERBOS:
            g.restore(str(sala))
            casos.append(respuesta(g, f"{sala}-oc-{n}-{tecla}", entradas[sala], tecla, x, y))
    return casos


def puente_y_raiz(g, entradas):
    casos = []
    g.restore("209")
    cerrar = [["c", "n", 184, 112]]
    pulsar(g, "n", 184, 112)
    g.step(680)
    if g.bit(546):
        raise AssertionError(g.status())
    casos.append(vista(g, "209-puente-cerrado", entradas[209], cerrar))
    g.snapshot("cerrado")
    pulsar(g, "-", 308, 72)
    g.step(650)
    casos.append(vista(g, "209-paso-bloqueado", entradas[209], cerrar + [["c", "-", 308, 72]]))
    for k in "nsyu":
        g.restore("cerrado")
        pulsar(g, k, 184, 112)
        g.step(640)
        if not g.bit(546):
            raise AssertionError((k, g.status()))
        casos.append(vista(g, "209-puente-abierto-"+k, entradas[209], cerrar + [["c", k, 184, 112]], 7))

    g.restore("204")
    pulsar(g, "l", 56, 120)
    g.step(1370)
    acciones = [["c", "l", 56, 120], ["t", 1800]]
    anterior = None
    for num in (22, 36, 114):
        pc = next(s[4] for s in g.slots() if s[3] == 660)
        if g.control[1] or pc == anterior or g.speech.strip():
            raise AssertionError(("Disco", num, g.status()))
        marco = imagen(g)[80:92]
        g.step(270)
        if not np.array_equal(imagen(g)[80:92], marco) or g.control[1]:
            raise AssertionError(("Disco inestable", num))
        casos.append(dict(id=f"204-disco-{num}", inicio=entradas[204], acciones=list(acciones),
                          dato=datos(g), banda=huella(marco), pc=pc))
        anterior = pc
        if num == 22:
            g.key("a", after=58)
            acciones.append(["k", "a"])
        else:
            g.click(140, 72, num == 36, after=58)
            acciones.append(["c", "r" if num == 36 else "-", 140, 72])
    g.wait(lambda: g.control[1] and not g.speech.strip(), 1800, 7).step(60)
    if not g.bit(499):
        raise AssertionError(g.status())
    acciones.append(["t", 500])
    casos.append(respuesta(g, "204-segunda-mirada", entradas[204], "l", 56, 120, acciones))
    return casos


def sin_mapa(g, fuente, carpeta):
    shutil.copyfile(fuente / "mapa.estado", carpeta / "premapa.estado")
    g.restore("premapa").click(70, 87).wait(lambda: g.room == 218, 1900).step(290)
    traslado(g, 215)
    if 449 in g.inventory or g.bit(401):
        raise AssertionError("El mapa aún no debe estar comprado ni el camino ya explorado")
    inicio = entrada(g, 218)
    g.snapshot("sinmapa")
    casos = []
    for tecla, x, y in (("-", 256, 40), ("-", 8, 72), ("l", 256, 40), ("p", 8, 72)):
        g.restore("sinmapa")
        casos.append(respuesta(g, f"215-sin-mapa-{x}-{tecla}", inicio, tecla, x, y))
    return casos


def retornos(g, entradas):
    casos = []
    for origen, intermedia, x, y in ((201, 64, 119, 50), (209, 61, 8, 110), (218, 85, 70, 87)):
        g.restore(str(origen))
        orden = traslado(g, intermedia)
        pulsar(g, "-", x, y)
        if intermedia == 85:
            g.wait(lambda: g.room == 218, 1500).step(225)
        else:
            g.wait(lambda: g.room == 85 and g.var(113) == 866 and not g.control[1], 1500)
            g.wait(lambda: g.control == (1, 1) and not g.actor(1)["moving"], 1800)
        if g.control != (1, 1) or g.actor(1)["moving"]:
            raise AssertionError(("Retorno", g.status()))
        casos.append(dict(id=f"{origen}-retorno-{g.room}", inicio=entradas[origen],
                          acciones=[orden, ["c", "-", x, y]], dato=datos(g)))
    return casos


def girar_cartel(g, entradas):
    casos = []
    for origen, nombre, prefijo in (("209", "cerrar", []), ("cerrado", "abrir", [["c", "n", 184, 112]])):
        g.restore(origen)
        pulsar(g, "n", 184, 112)
        g.wait(lambda: g.b(0x456A + 661) >> 4 == 1, 650).step(15)
        objetos = [g.b(0x456A + n) >> 4 for n in (502, 661, 662)]
        if g.control[1] or objetos[1:] != [1, 0]:
            raise AssertionError(("Cartel", g.status()))
        estado = datos(g)
        # En esta fase los guiones ya cambiaron el bit, pero la orden
        # de dibujar 502 llega después. Isla representa el estado visible.
        estado[6] = 1 - objetos[0]
        if estado[6] == g.bit(546):
            raise AssertionError(("Puente", estado))
        cuadro = imagen(g)[96:128, 160:208]
        casos.append(dict(id="209-giro-" + nombre, inicio=entradas[209],
                          acciones=prefijo + [["s", "n", 184, 112]], dato=estado,
                          objetos=objetos, bit546=g.bit(546), giro=huella(cuadro)))
    return casos


def comparar(motor, casos, archivo):
    fondos, resultados = {}, {}
    errores = []

    def contrastar(nombre, campo, recibido, esperado):
        if recibido != esperado:
            errores.append((nombre, campo, recibido, esperado))

    with subprocess.Popen([motor, archivo], text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proceso:
        def ejecutar(orden):
            print(*orden, file=proceso.stdin, flush=True)
            salida = proceso.stdout.readline()
            if not salida:
                raise RuntimeError(("Motor", proceso.poll(), orden))
            valores = [int(x) for x in salida.split()]
            return valores[:11], "".join(chr(c) for c in valores[12:])

        def pantalla():
            pix = np.fromfile(archivo, dtype="<u4")
            rgb = (((pix >> 18) & 63) << 12) | (((pix >> 10) & 63) << 6) | ((pix >> 2) & 63)
            return rgb.reshape((-1, 144, 320))

        for caso in casos:
            nombre = caso["id"]
            dato, mensaje = ejecutar(["i", *caso["inicio"]])
            for orden in caso["acciones"]:
                dato, mensaje = ejecutar(orden)
            contrastar(nombre, "estado", dato, caso["dato"])
            if "banda" not in caso:
                contrastar(nombre, "texto", mensaje, caso.get("texto", ""))
            fotos = pantalla()
            if "giro" in caso:
                contrastar(nombre, "giro", huella(fotos[0, 96:128, 160:208]), caso["giro"])
            if "banda" in caso:
                contrastar(nombre, "banda", huella(fotos[0, 80:92]), caso["banda"])
            if "fila" in caso:
                y, firma = caso["fila"]
                contrastar(nombre, "fila", huella(fotos[0, y:y+8]), firma)
            if "base" not in caso:
                continue
            contrastar(nombre, "base", huella(fotos[0]), caso["base"])
            if nombre.endswith(("-entrada", "-paseo")):
                sala = dato[0]
                actor = fotos[0] != fotos[1]
                if nombre.endswith("-entrada"):
                    fondos[sala] = (fotos[0], fotos[1], actor)
                else:
                    primera, fondo, silueta = fondos.pop(sala)
                    contrastar(nombre, "fondo", huella(fotos[1]), huella(fondo))
                    contrastar(nombre, "zona invisible", int((silueta & actor).sum()), 0)
                    combinado = np.where(silueta, fotos[0], primera)
                    contrastar(nombre, "fondo reconstruido", huella(combinado), huella(fondo))
                    resultados[str(sala)] = dict(fondo=huella(fondo),
                        personaje=[int(silueta.sum()), int(actor.sum())])
            if "cruce" in caso:
                _, *estados = caso["cruce"]["luces"]
                ejecutar(["f", *estados])
                contrastar(nombre, "cruce", huella(pantalla()[0]), caso["cruce"]["firma"])
            visibles = []
            for t, *estados in caso["luces"]:
                ejecutar(["f", *estados])
                visibles.append(pantalla()[0])
            contrastar(nombre, "luces", huella(np.stack(visibles)), caso["serie"])
        proceso.stdin.close()
        if proceso.wait():
            raise RuntimeError(("Motor", proceso.returncode))
    if errores:
        raise AssertionError((len(errores), errores[:16]))
    if set(resultados) != set(SALAS):
        raise AssertionError("El contraste debe cubrir las 20 salas")
    return resultados


def cruces(g, casos):
    # Dos celdas que llegan desde la franja derecha, una girada y otra frontal.
    # El desplazamiento cuenta desde el final de la última orden en esta toma.
    for nombre, demora in (("209-paso-bloqueado", 1158), ("220-paseo", 6390)):
        caso = next(c for c in casos if c["id"] == nombre)
        g.restore(str(caso["dato"][0]))
        for _, tecla, x, y in caso["acciones"]:
            pulsar(g, tecla, x, y)
            g.step(660)
        g.step(demora-7)
        previo = estado_luces(g)
        g.step(7)
        if datos(g) != caso["dato"]:
            raise AssertionError((nombre, datos(g)))
        caso["cruce"] = dict(luces=toma(g.frame, estado_luces(g), previo), firma=huella(imagen(g)))


def capturar(opt, carpeta):
    from partida_vga import Partida

    with Partida(files=opt.discos, out=carpeta) as g:
        casos, entradas = base(g, opt.tesoro, carpeta)
        casos.extend(cruzar(g, entradas))
        casos.extend(puente_y_raiz(g, entradas))
        casos.extend(girar_cartel(g, entradas))
        casos.extend(retornos(g, entradas))
        casos.extend(sin_mapa(g, opt.inicio, carpeta))
        casos.extend(probar_verbos(g, entradas))
        cruces(g, casos)
    return casos


def resumen(casos):
    return dict(casos=len(casos), salidas=sum("-salida-" in c["id"] for c in casos),
                alias=sum("-alias-" in c["id"] for c in casos),
                verbos=sum("-oc-" in c["id"] for c in casos),
                vistas=sum("base" in c for c in casos),
                cruces=sum("cruce" in c for c in casos),
                cuadros=sum(len(c.get("luces", [])) for c in casos),
                retornos=sum("-retorno-" in c["id"] for c in casos), giros=sum("giro" in c for c in casos),
                filas=sum("fila" in c for c in casos), bandas=sum("banda" in c for c in casos))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("motor", type=Path, help="Ejecutable de research/recorrido_vga_bosque.cpp")
    parser.add_argument("--inicio", type=Path, help="Carpeta con mapa.estado anterior a la compra")
    parser.add_argument("--tesoro", type=Path, help="Carpeta con tesoro218.estado tras abrir el barranco")
    parser.add_argument("--repetir", type=Path, help="Contrastar huellas ya medidas, sin la copia original")
    parser.add_argument("--discos", type=Path, default=ROOT / "MONKEY")
    parser.add_argument("--salida", type=Path, default=ROOT / "build/recorrido_vga_bosque.json")
    opt = parser.parse_args()
    if not opt.repetir and not (opt.inicio and opt.tesoro):
        parser.error("Se necesitan --inicio y --tesoro, o --repetir")
    opt.salida.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=opt.salida.parent) as tmp:
        carpeta = Path(tmp)
        if opt.repetir:
            esperado = json.loads(opt.repetir.read_bytes())
            casos = esperado["casos"]
        else:
            casos = capturar(opt, carpeta)
        totales = resumen(casos)
        if totales["salidas"] != 47 or totales["alias"] != 2 or totales["verbos"] != 182:
            raise AssertionError(totales)
        if len(set(caso["id"] for caso in casos)) != len(casos):
            raise AssertionError("Caso duplicado")
        fondos = comparar(opt.motor.resolve(), casos, carpeta / "sala.rgb")
        if opt.repetir:
            if esperado["salas"] != fondos or esperado["totales"] != totales:
                raise AssertionError("Han cambiado las vistas o el número de casos")
        else:
            def volcar(obj):
                return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
            filas = ",\n    ".join(volcar(c) for c in casos)
            texto = ('{\n  "totales": ' + volcar(totales) + ',\n  "salas": ' + volcar(fondos)
                     + ',\n  "casos": [\n    ' + filas + '\n  ]\n}\n')
            opt.salida.write_bytes(texto.encode("utf-8"))
        print("LF 58", totales)


if __name__ == "__main__":
    main()
