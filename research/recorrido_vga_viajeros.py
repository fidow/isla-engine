"""Compara la aparición, marcha y encuentro de LS 202 en el mapa de Mêlée."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
META = (868, 866, 867, 865)
FRASES = json.loads((ROOT / "game/dialogues/esgrima.json").read_bytes())
SALUDOS = [FRASES[k][0] for k in ("gutter", "risk", "leaveRoad", "important")]


def capturar(g, inicio):
    if inicio:
        # Antes de la clase aparece un solo viajero desde la cuarta visita.
        while g.var(289) <= 3:
            g.click(70, 87).wait(lambda: g.room == 218, 1800).step(390)
            if g.var(289) > 2:
                break
            g.click(308, 72).wait(lambda: g.room == 85, 1800).step(290)
    if g.room != 218:
        raise AssertionError(g.status())
    mapa, combate = [], []

    def observar(p):
        if p.room == 49:
            texto = p.speech.strip().replace("\r", " ")
            indice = SALUDOS.index(texto) if texto in SALUDOS else -1
            combate.append((p.frame, p.var(359), p.rng, indice))
            return
        if p.room != 85:
            return
        if not mapa:
            # Las direcciones anteriores de los actores 8 a 10 se conservan
            # al inicializarlos. El jugador todavía está saliendo del bosque.
            origen.update(semilla=p.rng, entrada=p.hero, anterior=max(-1, p.var(359)-2),
                          caras=[p.actor(i)["face"] for i in (8, 9, 10)])
        caminantes = {}
        for n, flag, typ, script, pc in p.slots():
            if typ == 2 and script == 202:
                base = 0x6240 + 34*n
                i = p.w(base+10)
                if i not in (8, 9, 10):
                    continue
                a = p.actor(i)
                estado = 0 if a["room"] != 85 else -1 if pc == 0x1D7 else p.w(base+6)
                caminantes[i] = (a["x"], a["y"], a["face"], estado)
        fila = (p.frame, p.rng, p.hero, tuple(caminantes[i] for i in sorted(caminantes)))
        if not mapa or mapa[-1][1:] != fila[1:]:
            mapa.append(fila)

    origen = {}
    g.observers.append(observar)
    try:
        g.click(308, 72).wait(lambda: g.room == 85, 1900)
        g.wait(lambda: g.room == 49, 9000).step(200)
    finally:
        g.observers.remove(observar)
    if not combate:
        raise AssertionError(g.status())
    origen.update(heroe=mapa[-1][2], cantidad=max(len(row[3]) for row in mapa))
    return origen, mapa, combate


def firma(filas):
    return sha256(json.dumps(filas, separators=(",", ":")).encode()).hexdigest()


def motor(ruta, caso):
    args = (*caso["semilla"], caso["cantidad"], *caso["entrada"], *caso["heroe"],
            *caso["caras"], caso["anterior"], 1200)
    salida = subprocess.check_output(
        [ruta, "--viajeros-melee"], text=True, input=" ".join(map(str, args)) + "\n")
    filas = []
    for linea in salida.splitlines():
        t, r1, r2, n, rival, *actores = map(int, linea.split())
        if len(actores) != (8*n if n else 3) or t != len(filas)+1:
            raise AssertionError(linea)
        if not n:
            return filas, (r1, r2), rival, tuple(actores)
        muestra = []
        for i in range(n):
            x, y, cara, espera, fin, zona, color, nombre = actores[8*i:8*(i+1)]
            estado = 0 if espera > 0 else -1 if espera < 0 else META[fin]
            muestra.append((x, y, cara, estado))
        filas.append(((r1, r2), tuple(muestra)))
    raise AssertionError(("Sin encuentro", caso))


def comparar(ruta, caso, mapa, combate):
    esperado, final, rival, saludo = motor(ruta, caso)
    idx = -1
    ocultos = reintentos = 0
    observados = []
    for ciclo, par in enumerate(esperado, 1):
        # La lectura puede caer durante el cambio de posición. Las dos
        # coordenadas, la orientación y los registros deben coexistir.
        for i in range(idx+1, min(len(mapa), idx+40)):
            frame, registros, heroe, viajeros = mapa[i]
            if (registros, viajeros) == par and heroe == caso["heroe"]:
                idx = i
                break
        else:
            raise AssertionError((caso, ciclo, par, mapa[idx+1:idx+4]))
        observados.append((registros, viajeros))
        ocultos += sum(v[3] == 0 for v in viajeros)
        reintentos += sum(v[3] < 0 for v in viajeros)
    if rival != combate[0][1]-2 or final != combate[0][2]:
        raise AssertionError(("Encuentro", caso, rival, final, combate[0]))
    voz = next((f for f, _, r, i in combate if (*r, i) == saludo), None)
    if voz is None:
        raise AssertionError(("Saludo", caso, saludo, next((s for s in combate if s[3] >= 0), None)))
    caso.update(ciclos=len(observados), rival=rival, entrada49=final, saludo=saludo,
                espera_vga=voz-combate[0][0], ocultos=ocultos,
                reintentos=reintentos, primero=observados[0], ultimo=observados[-1],
                sha256=firma(observados))
    print(caso["nombre"], caso["cantidad"], len(observados), rival, caso["sha256"][:12], flush=True)


def partida(opt):
    if __package__:
        from .partida_vga import Partida
    else:
        from partida_vga import Partida
    casos = []
    opt.salida.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=opt.salida.parent) as tmp:
        with Partida(files=opt.discos, out=Path(tmp)) as g:
            for carpeta in [*opt.tesoro, opt.inicio]:
                inicio = carpeta == opt.inicio
                origen = carpeta / ("mapa.estado" if inicio else "tesoro218.estado")
                shutil.copyfile(origen, Path(tmp) / "viajero.estado")
                g.restore("viajero")
                caso, mapa, combate = capturar(g, inicio)
                caso["nombre"] = carpeta.name
                comparar(opt.motor, caso, mapa, combate)
                casos.append(caso)
    return casos


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("motor", type=Path, help="Ejecutable de tests/isla.cpp")
    parser.add_argument("--inicio", type=Path, help="Carpeta con mapa.estado anterior a la clase")
    parser.add_argument("--tesoro", type=Path, nargs="+", help="Carpetas que contienen tesoro218.estado")
    parser.add_argument("--discos", type=Path, default=ROOT / "MONKEY")
    parser.add_argument("--salida", type=Path, default=ROOT / "build/recorrido_vga_viajeros.json")
    parser.add_argument("--repetir", type=Path, help="Comparar el motor con las firmas ya medidas")
    opt = parser.parse_args()
    opt.motor = opt.motor.resolve()
    if opt.repetir:
        casos = json.loads(opt.repetir.read_bytes())["casos"]
        for caso in casos:
            filas, final, rival, saludo = motor(opt.motor, caso)
            if (firma(filas) != caso["sha256"] or rival != caso["rival"]
                    or list(final) != caso["entrada49"] or list(saludo) != caso["saludo"]
                    or len(filas) != caso["ciclos"]):
                raise AssertionError(("Firma distinta", caso))
    elif opt.inicio and opt.tesoro:
        casos = partida(opt)
    else:
        parser.error("Indicar --inicio y --tesoro o bien --repetir")
    if set(c["cantidad"] for c in casos) != {1, 3}:
        raise AssertionError("Falta una variante de LS 202")
    total = dict(encuentros=len(casos), ciclos=sum(c["ciclos"] for c in casos),
                 posiciones=sum(c["ciclos"] * c["cantidad"] for c in casos),
                 ocultos=sum(c["ocultos"] for c in casos),
                 reintentos=sum(c["reintentos"] for c in casos))
    if not opt.repetir:
        filas = ",\n".join("    " + json.dumps(c, ensure_ascii=False) for c in casos)
        texto = '{\n  "totales": ' + json.dumps(total) + ',\n  "casos": [\n' + filas + '\n  ]\n}\n'
        opt.salida.write_bytes(texto.encode("utf-8"))
    print("OK", total)


if __name__ == "__main__":
    main()
