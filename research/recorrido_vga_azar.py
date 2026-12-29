"""Contrasta SC 156, las banderas del claro y las dos luces de las 20 salas del bosque.

La captura solo usa clics y lecturas. El motor recibe los dos registros previos
a EN, la posición de reposo y el orden de arranque, nunca el destino sorteado.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
CICLOS = 180
RUTA = (215, 203, 202, 205, 217, 209, 217, 205, 213, 220, 210, 214,
        208, 219, 207, 211, 204, 212, 204, 211, 216, 201, 206)


def muestra(g):
    """Una ranura de LS 201 y una de LS 202 por actor, ordenadas por identificador."""
    slots = g.slots()
    sc = next((flag for n, flag, typ, script, pc in slots if script == 156 and n == 2), 0)
    if g.room == 52:
        # El nibble alto es el estado de cada objeto.
        return (*g.rng, *(g.b(0x456a + obj) >> 4 for obj in range(624, 630))), sc, g.var(100)
    info = {}
    for n, flag, typ, script, pc in slots:
        if typ == 2 and script in (201, 202):
            base = 0x6240 + 34 * n
            info[g.w(base), script] = base, pc
    estado = list(g.rng)
    for i in (3, 4):
        if (i, 201) not in info or (i, 202) not in info:
            break
        a = g.actor(i)
        base = info[i, 201][0]
        pc = info[i, 202][1]
        # Los PC son los de la cesión. El salto a 0018 también puede
        # conservar el traje invisible. Distinguirlo por el traje real.
        if a["suit"] == 0:
            fase = 0
        elif a["suit"] != 114:
            fase = -1
        elif 24 <= pc <= 29:
            fase = 1
        elif pc == 60:
            fase = 2
        elif 71 <= pc <= 75:
            fase = 3
        elif pc == 86:
            fase = 4
        else:
            fase = -1
        estado.extend((a["x"], a["y"], g.w(base+6), g.w(base+8), g.w(base+12), g.w(base+10), fase))
    return tuple(estado), sc, g.var(100)


def siguiente(estado):
    def avanzar(palabra, n):
        for _ in range(n):
            bit = ((palabra >> 29) ^ (palabra >> 30)) & 1
            palabra = ((palabra << 1) | bit) & 0xFFFFFFFF
        return palabra
    return avanzar(estado[0], 8), avanzar(estado[1], 13)


def nativo(motor, caso):
    datos = (caso["sala"], CICLOS, *caso["semilla"], *caso["heroe"], int(caso["oc"]))
    texto = subprocess.check_output(
        [motor, "--azar-melee"], text=True, input=" ".join(map(str, datos)) + "\n")
    filas = []
    for ciclo, linea in enumerate(texto.splitlines()):
        t, *estado = map(int, linea.replace("@FLAGS", "").split())
        if t != ciclo:
            raise AssertionError((datos, ciclo, t))
        if caso["sala"] == 52:
            # La estructura serializada de Isla conserva dos fases de cuatro estados.
            if t == 0:
                continue
            fases = estado[2:6:2]
            if len(fases) != 2:
                raise AssertionError((datos, linea))
            estado = estado[:2] + [int(i == (0, 1, 2, 1)[fase]) for fase in fases for i in range(3)]
        filas.append((ciclo, tuple(estado)))
    if len(filas) != CICLOS + int(caso["sala"] != 52):
        raise AssertionError((datos, len(filas)))
    return filas


def firma(filas):
    return sha256(json.dumps(filas, separators=(",", ":")).encode()).hexdigest()


def contrastar(motor, caso, observaciones):
    idx = -1
    semilla = caso["semilla"]
    muestras = []
    sc156 = 0
    ciclos_brillo = [0]*5
    for t, esperado in nativo(motor, caso):
        if t:
            estado = siguiente(semilla)
        else:
            estado = semilla
            for _ in range(12 + int(caso["oc"])):
                estado = siguiente(estado)
            if estado != esperado[:2]:
                raise AssertionError(("sorteos iniciales", caso, estado, esperado))
        sc = t > 0 or caso["oc"]
        var100 = ((sum(estado) & 65535) * 233) >> 16
        # Un fotograma del núcleo puede interrumpir una escritura de 32 bits
        # o quedar entre dos ranuras. Exigir todos los campos simultáneamente
        # y un avance estricto entre ciclos consecutivos del motor.
        limite = 240 if t <= 1 else 18
        for i in range(idx+1, min(len(observaciones), idx+limite+1)):
            frame, actual, ranura, variable = observaciones[i]
            if actual == esperado and ranura == 2 and (not sc or variable == var100):
                idx = i
                break
        else:
            raise AssertionError((caso, t, esperado, var100, observaciones[idx+1:idx+4]))
        if caso["sala"] != 52:
            for luz in (8, 15):
                ciclos_brillo[actual[luz]] += 1
        sc156 += int(sc)
        semilla = actual[:2]
        muestras.append((t, actual))
    caso.update(ciclos=len(muestras), sc156=sc156, primero=muestras[0][1], ultimo=muestras[-1][1],
                sha256=firma(muestras))
    if caso["sala"] != 52:
        caso["fases"] = ciclos_brillo


def observar(g, motor, origen, sala, clic):
    traza = []
    oc = 201 <= g.room <= 220

    def guardar(partida):
        if partida.room == sala:
            traza.append((partida.frame, *muestra(partida)))

    g.observers.append(guardar)
    try:
        g.click(*clic).wait(lambda: g.room == sala, 1900).step(1580)
    finally:
        g.observers.remove(guardar)
    if g.room != sala or g.actor(1)["moving"]:
        raise AssertionError(g.status())
    caso = dict(origen=origen, sala=sala, clic=clic, semilla=traza[0][1][:2], heroe=g.hero, oc=oc)
    contrastar(motor, caso, traza)
    print(origen, sala, caso["semilla"], caso["ciclos"], caso["sha256"][:12], flush=True)
    return caso


def capturar(opt):
    if __package__:
        from .partida_vga import Partida
    else:
        from partida_vga import Partida
    salas = json.loads((ROOT / "game/rooms/bosque.json").read_bytes())
    casos = []
    opt.salida.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=opt.salida.parent) as tmp:
        with Partida(files=opt.discos, out=Path(tmp)) as g:
            def restaurar(path):
                shutil.copyfile(path, Path(tmp) / "inicio.estado")
                g.restore("inicio")
            for carpeta in opt.mapas:
                for sala, clic in ((218, (70, 87)), (52, (135, 86))):
                    restaurar(carpeta / "mapa.estado")
                    if g.room != 85:
                        raise AssertionError(g.status())
                    casos.append(observar(g, opt.motor, carpeta.name, sala, clic))
            restaurar(opt.tesoro / "tesoro218.estado")
            if g.room != 218 or 449 not in g.inventory:
                raise AssertionError(g.status())
            for destino in RUTA:
                actual = salas[str(g.room)]
                camino = next(k for k, v in actual["paths"].items() if v["room"] == destino)
                if camino == "fondo":
                    x = next(o["x"] for o in actual["layers"] if o["object"] == 666)
                    clic = (x + 24, 40)
                else:
                    clic = (8 if camino == "izquierda" else 308, 72)
                casos.append(observar(g, opt.motor, opt.tesoro.name, destino, clic))
    return casos


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("motor", type=Path, help="Ejecutable de tests/isla.cpp")
    parser.add_argument("--mapas", type=Path, nargs="+", help="Carpetas que contienen mapa.estado")
    parser.add_argument("--tesoro", type=Path, help="Carpeta con tesoro218.estado y mapa comprado")
    parser.add_argument("--discos", type=Path, default=ROOT / "MONKEY")
    parser.add_argument("--salida", type=Path, default=ROOT / "build/recorrido_vga_azar.json")
    parser.add_argument("--repetir", type=Path, help="Comparar el motor con las firmas ya medidas")
    opt = parser.parse_args()
    opt.motor = opt.motor.resolve()
    if opt.repetir:
        referencia = json.loads(opt.repetir.read_bytes())
        casos = referencia["casos"]
        for caso in casos:
            filas = nativo(opt.motor, caso)
            if (firma(filas) != caso["sha256"] or len(filas) != caso["ciclos"]
                    or list(filas[0][1]) != caso["primero"] or list(filas[-1][1]) != caso["ultimo"]):
                raise AssertionError(("firma distinta", caso))
    elif opt.mapas and opt.tesoro:
        casos = capturar(opt)
    else:
        parser.error("Indicar --mapas y --tesoro o bien --repetir")
    if set(c["sala"] for c in casos) != {52, *range(201, 221)}:
        raise AssertionError("Faltan salas")
    totales = dict(entradas=len(casos), ciclos=sum(c["ciclos"] for c in casos),
                   sc156=sum(c["sc156"] for c in casos))
    if opt.repetir:
        if totales != referencia["totales"]:
            raise AssertionError((totales, referencia["totales"]))
    else:
        filas = ",\n".join("    " + json.dumps(c, ensure_ascii=False) for c in casos)
        texto = '{\n  "totales": ' + json.dumps(totales) + ',\n  "casos": [\n' + filas + '\n  ]\n}\n'
        opt.salida.write_bytes(texto.encode("utf-8"))
    print("OK", totales)


if __name__ == "__main__":
    main()
