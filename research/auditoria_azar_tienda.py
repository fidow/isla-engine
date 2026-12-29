"""R113. Comparar EN 30, LS 205 y LS 212 con el mismo estado de SC 156.

Las ramas parten de ventas_puerta.estado de auditoria_comercio_ventas.
En la copia solo se juega, se observa la sala, la caja y el reloj de LS 212.
La sonda nativa recibe los dos registros anteriores a cada bloque y calcula
los sorteos en el orden de las ranuras. No se iguala el azar entre sorteos.
"""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import subprocess

from bloques import require, root
from partida_vga import Partida


def mismo_estado(serie):
    # La interrupción de vídeo puede caer entre dos escrituras del generador.
    valor, veces = Counter(serie).most_common(1)[0]
    require(veces >= 2, ("lectura inestable", serie))
    return valor


def visitar(g):
    # LS 200 puede cerrar 446 mientras se espera delante de la tienda.
    if g.room == 34 and not g.b(0x456a+446) >> 4:
        g.key("o", after=25).world(670, 107, hold=12, after=15)
        g.wait(lambda: g.b(0x456a+446) >> 4, 850, 5).step(60)
    require(g.room == 34 and g.b(0x456a+446) >> 4, ("puerta", g.status()))
    muestras = []
    anterior = [g.var(i) for i in range(220, 224)]

    def observar(p):
        if p.room == 30 and not p.control[0]:
            entrada = p.actor(11)["room"] == 0 or any(
                t == 2 and n == 200 for _, _, t, n, _ in p.slots())
            muestras.append((p.frame, p.rng, entrada))

    g.observers.append(observar)
    try:
        g.world(670, 107, after=0)
        g.wait(lambda: g.room == 30 and g.control == (1, 1), 900)
    finally:
        g.observers.remove(observar)
    require(len(muestras) > 10, ("transición", muestras))
    inicio = mismo_estado([r for _, r, _ in muestras[:5]])
    # En una revisita SC 156 puede ejecutarse tras EN pero antes de que se
    # encienda el cursor. Tomar el primer par estable al iniciar LS 200 o
    # retirar al actor, antes del sorteo independiente de SC 156.
    final = [r for _, r, entrada in muestras if entrada and r != inicio]
    fin = next((r for r, s in zip(final, final[1:]) if r == s), None)
    require(fin is not None, ("fin de EN", muestras))
    actual = [g.var(i) for i in range(220, 224)]
    require(inicio != fin and g.bit(319) and all(1 <= i <= 4 for i in actual), ("caja", actual))
    return dict(tipo="repeat" if any(anterior) else "visit", inicio=inicio, fin=fin,
                cuadro=muestras[0][0], ausente=g.actor(11)["room"] != 30,
                código=actual, anterior=anterior)


def comentarios(g, cuadros, tarde):
    muestras = []

    def observar(p):
        for i, estado, tipo, n, pc in p.slots():
            if tipo == 2 and n == 212 and estado == 1:
                reloj = p.d(0x6066 + 4*i)
                muestras.append((p.frame, i, reloj, p.rng, p.speech))
                break

    g.observers.append(observar)
    try:
        g.step(cuadros)
    finally:
        g.observers.remove(observar)
    filas = []
    for i, antes in enumerate(muestras[:-1]):
        if antes[2] != 0 or muestras[i+1][2] < 600:
            continue
        después = muestras[i+1]
        if i+6 >= len(muestras):
            break
        require(antes[1] == después[1] == (3 if tarde else 1), ("ranuras", antes, después))
        reloj = después[2]
        previas = [r for f, s, t, r, voz in muestras[max(0, i-6):i+1] if t == 0]
        nuevas = [(r, voz) for f, s, t, r, voz in muestras[i+1:i+8] if t == reloj]
        inicio = mismo_estado(previas)
        fin, frase = mismo_estado(nuevas)
        require(600 <= reloj <= 1200 and reloj % 60 == 0 and frase,
                ("intervalo", reloj, frase))
        filas.append(dict(tipo="late" if tarde else "early", inicio=inicio, fin=fin,
                          cuadro=después[0], ranura=antes[1], espera=reloj//2+3, texto=frase))
    require(len(filas) >= 3, ("pocos comentarios", filas))
    return filas


def partida(g):
    primeras = []
    ramas = {}
    for espera in range(0, 240, 15):
        g.restore("ventas_puerta").step(espera)
        medida = visitar(g)
        medida["espera_puerta"] = espera
        primeras.append(medida)
        if medida["ausente"] not in ramas:
            ramas[medida["ausente"]] = espera
            g.snapshot("tienda_vacía" if medida["ausente"] else "tienda_atendida")
    require(len(ramas) == 2, ("faltan ramas", primeras))
    print("Visitas", len(primeras), "ausencias", sum(f["ausente"] for f in primeras), flush=True)
    g.restore("tienda_atendida")
    tempranas = comentarios(g, 9500, False)
    g.restore("tienda_atendida").step(420).click(75, 109, after=550)
    require(g.room == 34, ("salida", g.status()))
    segunda = visitar(g)
    require(segunda["anterior"] == segunda["código"], ("repetición", segunda))
    g.restore("tienda_vacía").step(420).click(268, 117, True, after=690)
    g.wait(lambda: g.actor(11)["room"] == 30 and g.control[1] and g.bit(389), 4800, 5).step(120)
    g.key("2", after=185)
    tardías = comentarios(g, 9100, True)
    return primeras + [segunda] + tempranas + tardías


def comparar(programa, filas):
    entrada = []
    for f in filas:
        valores = [f["tipo"], *f["inicio"]]
        if f["tipo"] == "repeat":
            valores.extend(f["anterior"])
        entrada.append(" ".join(map(str, valores)))
    líneas = subprocess.check_output([programa], input="\n".join(entrada)+"\n", text=True)
    for f, línea in zip(filas, líneas.splitlines(), strict=True):
        a, b, *datos = map(int, línea.split())
        require((a, b) == f["fin"], ("registros", f, a, b, datos[:2]))
        if f["tipo"] in ("repeat", "visit"):
            require(datos == [int(f["ausente"]), *f["código"]], ("visita", f, datos))
        else:
            texto = "".join(map(chr, datos[2:]))
            require((datos[1], texto) == (f["espera"], f["texto"]),
                    ("comentario", f, datos[:2], texto))
            f["selección"] = datos[0]
    print("Registros, caja, presencia, texto y espera", dict(Counter(f["tipo"] for f in filas)))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("binario", type=Path)
    parser.add_argument("--salida", type=Path, default=root / "build/partidas")
    opciones = parser.parse_args()
    with Partida(files=root / "MONKEY", out=opciones.salida) as g:
        filas = partida(g)
        g.path("azar_tienda.json").write_text(json.dumps(filas, ensure_ascii=False, indent=2), encoding="utf-8")
        comparar(opciones.binario.resolve(), filas)
        g.path("azar_tienda.json").write_text(json.dumps(filas, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
