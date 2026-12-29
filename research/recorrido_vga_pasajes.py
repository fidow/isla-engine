"""Clics físicos sobre el puente, el gimnasio y el tesoro en la edición VGA."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
VERBOS = "ocsywptgunflr"
NUMEROS = (1, 2, 6, 7, 10, 11, 13, 3, 8, 9, 4, 5)
OBJETOS = [
    ("antes_excavar", 724, 254, 65), ("antes_excavar", 725, 313, 69), ("antes_excavar", 726, 256, 110),
    ("tesoro64", 727, 119, 50), ("puerta", 592, 135, 73), ("puerta", 593, 95, 139),
    ("puerta", 594, 57, 99), ("puerta", 595, 310, 40), ("puente", 635, 8, 90),
    ("puente", 636, 211, 60), ("puente", 637, 135, 99),
]


def huella(imagen):
    return sha256(imagen.astype("<u4", copy=False).tobytes()).hexdigest()


def imagen(g):
    rgb = np.asarray(g.a.rgb(), dtype=np.uint8)[:144, :, :3] >> 2
    return ((rgb[:, :, 0].astype(np.uint32) << 12) |
            (rgb[:, :, 1].astype(np.uint32) << 6) | rgb[:, :, 2])


def estado(g):
    a = g.actor(1)
    x = a["x"] if a["x"] < 32768 else a["x"]-65536
    return [g.room, x, a["y"], a["face"], g.camera, g.var(194), g.var(107), g.var(108)]


def ordenes(inicio):
    if inicio == "puente":
        return ["i 57 90"]
    if inicio == "puerta":
        return ["i 43 640"]
    pasos = ["i 64 200"]
    if inicio != "tesoro64":
        pasos.append("c 300 110 240")
    if inicio in ("usar_pala", "tesoro"):
        pasos += ["k u 1", "b 410 1"]
    if inicio == "tesoro":
        pasos.append("w 392 110 1800")
    return pasos


def ficha(g, nombre, pasos, *, foto=False, **extra):
    item = dict(id=nombre, cuadro=g.frame, pasos=pasos, estado=estado(g))
    if foto:
        item["vista"] = huella(imagen(g))
    item.update(extra)
    return item


def probar_verbos(g):
    casos = []
    for inicio, objeto, x, y in OBJETOS:
        for tecla in VERBOS:
            g.restore(inicio)
            comandos = ordenes(inicio)
            sala = g.room
            if tecla != "r":
                g.key(tecla, after=29)
                comandos.append(f"k {tecla} 1")
            g.click(x, y, tecla == "r").move(90, 180)
            comandos.append(f"{'r' if tecla == 'r' else 'c'} {x} {y} -1")
            texto = ""
            for _ in range(165):
                if g.room != sala:
                    g.step(240)
                    break
                # LS 203 puede interrumpir una respuesta de OC 635. Tomar
                # la primera frase en cuanto aparece, aunque dure un ciclo.
                if g.var(3) and g.speech.strip() and "NADIE PASARA" not in g.speech:
                    texto = g.speech.split("\x03")[0].strip().replace(chr(96), '"').replace("\x0f", "™")
                    g.step(3)
                    break
                g.step(3 if objeto == 635 else 4)
            casos.append(ficha(g, f"{objeto}-{tecla}", comandos, texto=texto))
    return casos


def giro(g, actor):
    # La capa 3 del traje 22 avanza de una a once y vuelve a una.
    # Medir en qué cuadros cambian las celdas y esperar a su presentación.
    base = 0x6910 + (actor-1)*130 + 6
    tomas = {}
    cambios = []
    previo = g.w(base) & 32767
    for _ in range(100):
        g.step()
        ahora = g.w(base) & 32767
        if previo == ahora:
            continue
        previo = ahora
        cambios.append([g.frame, ahora])
        g.step(4)
        if ahora not in range(1, 12):
            raise AssertionError((g.frame, ahora))
        tomas[ahora] = huella(imagen(g))
        if len(cambios) > 11:
            break
    if len(tomas) != 11:
        raise AssertionError(cambios)
    return dict(celdas=[tomas[i] for i in range(1, 12)], cuadros=cambios)


def leer_capas(g):
    # Copiar las 16 pistas de esta aparición en el trazador aislado.
    from capas_marcha import costume
    from marcha import prepare

    filas = {}
    for i in (1, 3):
        actor = g.actor(i)
        vm = prepare(actor["x"], actor["y"], actor["face"], g.room, 0)
        dibujar = costume(vm, actor["suit"], actor["face"])
        vm.cpu.mem_write(vm.DS+0x6910, g.read(0x6910 + (i-1)*130, 128))
        filas[str(actor["suit"])] = dibujar()[1]
    return filas


def tesoro(g):
    from ruta_vga_pueblo import _encontrar

    casos = []
    for nombre in ("tesoro64", "antes_excavar", "usar_pala", "tesoro"):
        g.restore(nombre).move(90, 180).step(40)
        casos.append(ficha(g, nombre, ordenes(nombre), foto=True, premio=g.bit(86)))
    for objeto in (402, 410):
        g.restore("antes_excavar")
        g.key("u", after=29).click(256, 110, after=79)
        if (g.var(107), g.var(108)) != (8, 726):
            raise AssertionError(g.status())
        comandos = ordenes("antes_excavar")+["k u 1", "c 256 110 60"]
        inicial = g.var(195)
        g.click(*_encontrar(g, objeto)).move(90, 180)
        if objeto == 410:
            g.wait(lambda: g.bit(86) and g.control[1] and not g.actor(1)["moving"], 20000, 7).step(120)
            if 729 not in g.inventory or g.var(195) != inicial+1:
                raise AssertionError(g.status())
            casos.append(ficha(g, "X-pala", comandos+["b 410 1800"], foto=True, premio=g.bit(86)))
        else:
            g.wait(lambda: bool(g.speech.strip()), 800).step(18)
            casos.append(ficha(g, "X-espada", comandos+["b 402 -1"], texto=g.speech.strip(), premio=g.bit(86)))
    return casos


def entrenar(g):
    from ruta_vga_pueblo import _viajar, _elegir, _encontrar, _diálogo, _respuestas

    casos = []
    g.restore("compras")
    _viajar(g, 271, 104, 57)
    g.move(90, 180).step(40)
    g.wait(lambda: not g.var(3), 900).step(30)
    g.snapshot("puente")
    pasos = ordenes("puente")
    casos.append(ficha(g, "puente", pasos, foto=True))
    g.key("g", after=21).click(*_encontrar(g, 378), after=26)
    if (g.var(107), g.var(108)) != (3, 378):
        raise AssertionError(g.status())
    pasos = pasos + ["k g 1", "b 378 1"]
    casos.append(ficha(g, "dar-arenque", pasos))
    g.click(135, 99).move(90, 180)
    pasos = pasos + ["c 135 99 0"]
    for pose in range(6, 15):
        g.wait(lambda: g.actor(5)["pose"] == pose, 1200, 1)
        if pose == 6:
            # La entrega dibuja la primera celda y reanuda el traje en la
            # misma cesión. Capturar las dos presentaciones por separado.
            g.step(2)
            casos.append(ficha(g, "duende-6-inicio", pasos+["p 6 0"], foto=True))
            g.step(2)
            casos.append(ficha(g, "duende-6", pasos+["p 6 3"], foto=True))
        else:
            g.step(4)
            casos.append(ficha(g, f"duende-{pose}", pasos+[f"p {pose} 0"], foto=True))
    g.wait(lambda: g.room == 85 and g.control == (1, 1), 4200, 7).step(40)
    if 378 in g.inventory:
        raise AssertionError("El duende no cobró el arenque")
    casos.append(ficha(g, "peaje", pasos+["t 750"], pago=1))
    _viajar(g, 271, 104, 43)
    g.move(90, 180).step(380)
    g.snapshot("puerta")
    pasos = ordenes("puerta")
    casos.append(ficha(g, "puerta", pasos, foto=True))
    g.click(135, 73, True, after=770)
    _diálogo(g)
    pasos = pasos + ["r 135 73 7000"]
    for n, tecla in enumerate("11111124"):
        g.move(90, 180).step(17)
        if n < 6:
            item = ficha(g, f"umbral-{n}", pasos, giro=giro(g, 3))
        else:
            item = ficha(g, f"pregunta-{n-5}", pasos, foto=True, capas=leer_capas(g))
        casos.append(item)
        _elegir(g, tecla, 28000)
        pasos = pasos + [f"k {tecla} 7000"]
    g.move(90, 180).step(17)
    if g.room != 43 or not g.bit(19) or _respuestas(g) != [2, 8]:
        raise AssertionError(g.status())
    casos.append(ficha(g, "leccion", pasos, foto=True))
    return casos


def capturar(opt, carpeta):
    from partida_vga import Partida

    for nombre in ("tesoro64", "antes_excavar", "usar_pala", "tesoro", "compras"):
        origen = opt.partida/(nombre+".estado")
        shutil.copyfile(origen, carpeta/origen.name)
    with Partida(files=opt.discos, out=carpeta) as g:
        casos = tesoro(g)
        casos.extend(entrenar(g))
        casos.extend(probar_verbos(g))
    return casos


def comparar(motor, casos, archivo):
    errores = []

    def comprobar(nombre, campo, valor, esperado):
        if valor != esperado:
            errores.append((nombre, campo, valor, esperado))

    with subprocess.Popen([motor, archivo], text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proceso:
        def ejecutar(paso):
            print(paso, file=proceso.stdin, flush=True)
            salida = proceso.stdout.readline()
            if not salida:
                raise RuntimeError((paso, proceso.poll()))
            valores = list(map(int, salida.split()))
            return valores[:17], "".join(chr(c) for c in valores[17:])

        def pantalla():
            pix = np.fromfile(archivo, dtype="<u4")
            if len(pix) != 320 * 144:
                raise ValueError(archivo)
            return huella((((pix >> 18) & 63) << 12) | (((pix >> 10) & 63) << 6) | ((pix >> 2) & 63))

        for caso in casos:
            nombre = caso["id"]
            for paso in caso["pasos"]:
                v, texto = ejecutar(paso)
            dato = [*v[:5], v[7], NUMEROS[v[16]], max(v[15], 0)]
            comprobar(nombre, "estado", dato, caso["estado"])
            if "texto" in caso:
                comprobar(nombre, "texto", texto, caso["texto"])
            if "premio" in caso:
                comprobar(nombre, "camiseta", v[6], caso["premio"])
            if "pago" in caso:
                comprobar(nombre, "peaje", v[5], caso["pago"])
            if "vista" in caso:
                comprobar(nombre, "píxeles", pantalla(), caso["vista"])
            if "giro" in caso:
                muestras = caso["giro"]["cuadros"]
                # Dos pasadas enteras, dejando libre la fase inicial.
                lapso = muestras[-1][0] - muestras[0][0]
                if (len(muestras) != 12 or not 75 <= lapso <= 82
                        or any(b[1] != a[1] % 11 + 1 for a, b in zip(muestras, muestras[1:]))
                        or len(caso["giro"]["celdas"]) != 11):
                    errores.append((nombre, "periodo VGA", lapso))
                ciclo = [p for p in caso["giro"]["celdas"] for _ in range(3)]
                salida = []
                for _ in range(2*len(ciclo)):
                    ejecutar("t 1")
                    salida.append(pantalla())
                if not any((ciclo[k:] + ciclo[:k])*2 == salida for k in range(len(ciclo))):
                    errores.append((nombre, "puro", [h[:6] for h in ciclo[::3]], [h[:6] for h in salida[:len(ciclo):3]]))
        proceso.stdin.close()
        if proceso.wait():
            raise RuntimeError(proceso.returncode)
    if errores:
        raise AssertionError((len(errores), errores[:16]))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("motor", type=Path)
    insumo = parser.add_mutually_exclusive_group(required=True)
    insumo.add_argument("--repetir", type=Path, help="Usar el JSON con las medidas directas")
    insumo.add_argument("--partida", type=Path, help="Carpeta de instantáneas de H-CMO-continua-f")
    parser.add_argument("--discos", type=Path, default=ROOT/"MONKEY")
    parser.add_argument("--salida", type=Path, default=ROOT/"build/recorrido_vga_pasajes.json")
    opt = parser.parse_args()
    opt.salida.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=opt.salida.parent) as tmp:
        carpeta = Path(tmp)
        if opt.repetir:
            casos = json.loads(opt.repetir.read_bytes())
        else:
            casos = capturar(opt, carpeta)
        nombres = [c["id"] for c in casos]
        objetivos = {f"{o}-{k}" for _, o, _, _ in OBJETOS for k in VERBOS}
        vistas = {"tesoro64", "antes_excavar", "usar_pala", "tesoro", "X-pala",
                  "puente", "duende-6-inicio", "puerta", "pregunta-1", "pregunta-2", "leccion"}
        vistas.update(f"duende-{n}" for n in range(6, 15))
        giros = {f"umbral-{i}" for i in range(6)}
        controles = objetivos | vistas | giros | {"dar-arenque", "peaje", "X-espada"}
        if (len(nombres) != len(controles) or set(nombres) != controles
                or {c["id"] for c in casos if "vista" in c} != vistas
                or {c["id"] for c in casos if "giro" in c} != giros
                or not all("texto" in c for c in casos if c["id"] in objetivos)):
            raise AssertionError(nombres)
        comparar(opt.motor.resolve(), casos, carpeta/"sala.rgb")
        if not opt.repetir:
            lineas = [json.dumps(c, ensure_ascii=False, separators=(",", ":")) for c in casos]
            opt.salida.write_bytes(("[\n  "+",\n  ".join(lineas)+"\n]\n").encode("utf-8"))
        print(len(casos), "controles", len(OBJETOS)*len(VERBOS), "órdenes",
              sum("vista" in c for c in casos), "vistas", sum("giro" in c for c in casos), "ciclos del puro")


if __name__ == "__main__":
    main()
