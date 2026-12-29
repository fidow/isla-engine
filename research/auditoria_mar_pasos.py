"""Trayectos del barco fantasma y de la isla desde la partida íntegra.

Primero se ejecuta el grupo tierra de auditoria_mar_vivo.py. Esta sonda conserva
la entrada física y el último estado de cada ciclo de VAR[11]. No escribe memoria.
"""
import argparse
import json
from pathlib import Path
import subprocess

from partida_vga import Partida
from ruta_vga_mar import _mochila

ROOT = Path(__file__).resolve().parents[1]
# Estado, segundo objeto de Usar tinta (0 para caminar), x de sala, y.
CASOS = [
    ("isla_playa", 272, 224, 12),
    ("isla_cinco_platanos", 300, 40, 70),
    ("isla_promesa", 310, 350, 104),
    ("mar_previo_isla_fuerte", 572, 200, 20),
    ("mar_previo_isla_presa", 584, 160, 124),
    ("mar_previo_isla_tres_platanos", 18, 125, 113),
    ("mar_previo_isla_este", 18, 125, 113),
    ("mar_previo_isla_fuga", 18, 125, 113),
    ("isla_playa", 0, 284, 122),
    ("isla_playa", 0, 470, 113),
    ("isla_fuerte", 0, 145, 131),
    ("isla_mechero", 0, 163, 138),
    ("isla_terraza", 0, 196, 120),
    ("isla_palmera", 0, 164, 121),
    ("isla_encierro", 0, 151, 131),
    ("isla_idolo", 0, 150, 125),
    ("permiso", 0, 65, 106),
    ("permiso", 0, 110, 84),
    ("permiso", 0, 114, 84),
    ("permiso", 0, 83, 125),
    ("permiso", 0, 98, 132),
    ("cubierta_fantasma", 0, 338, 121),
    ("camarote_fantasma", 0, 147, 125),
    ("literas", 0, 134, 106),
    ("pluma", 0, 113, 93),
    ("mar_previo_isla_fuerte", 0, 193, 132),
    ("mar_previo_isla_tres_platanos", 0, 185, 121),
    ("mar_previo_isla_este", 0, 188, 121),
    ("mar_previo_isla_fuga", 0, 140, 111),
    ("isla_cinco_platanos", 0, 168, 132),
    ("permiso", 0, 211, 77),
    ("rata", 0, 192, 130),
    ("rata", 0, 270, 114),
    ("jarra", 0, 160, 109),
    ("raiz", 0, 146, 103),
    ("engrasada", 0, 229, 126),
    ("desembarco", 0, 110, 96),
    ("isla_playa", 0, 352, 116),
    ("isla_idolo", 0, 305, 138),
    ("isla_palmera", 0, 270, 120),
    ("isla_mechero", 0, 222, 125),
    ("mar_previo_celda", 0, 160, 124),
    ("isla_promesa", 0, 324, 127),
    ("isla_promesa", 0, 499, 125),
    ("engrasada", -995, 464, 88),
    ("isla_promesa", 0, 248, 137),
    ("mar_pueblo_0", 0, 328, 137),
    ("mar_pueblo_1", 0, 176, 137),
]


def capturar(g, indice, datos):
    nombre, destino, x, y = datos
    if nombre == "mar_pueblo_0":
        from ruta_vga_isla import Isla
        norte = Isla(g, g.snapshot)
        g.restore("isla_barca")
        norte.paso(145, 116, 2, tecla="u", mundo=True)
        for etapa in ((302, 2, 5), (61, 3, 6), (266, 157, 132), (100, 40, 6, True)):
            norte.paso(*etapa)
        norte.paso(116, 51, 25, espera=390)
    elif nombre == "mar_previo_celda":
        g.restore("engrasada")
        g.key("o").world(430, 86, after=340)
        g.world(430, 86, after=360)
        if g.room != 71:
            raise RuntimeError(("entrada en 71", g.room, g.hero))
    else:
        g.restore(nombre)
    if destino > 0:
        _mochila(g, "u", 88)
    elif destino < 0:
        g.key("l")
    g.move(x - g.camera, y).step(20)
    if destino > 0 and [g.var(i) for i in range(107, 111)] != [8, 88, destino, 130]:
        raise RuntimeError((nombre, "preposición", destino))
    if destino < 0 and g.var(108) != -destino:
        raise RuntimeError((nombre, "mirar", destino))
    entrada = [indice, g.room, *g.hero, g.actor(1)["face"], g.camera,
               destino, x, y, int(destino == 584)]
    cuadros = []
    inicio = g.frame

    def enunciado(g):
        texto = g.speech.strip()
        return "" if g.room == 71 and texto and set(texto) == {"z"} else texto

    def comparar(g):
        a = g.actor(1)
        estado = [g.frame - inicio, g.var(11), g.room, *g.hero, a["face"], g.camera,
                  a["box"], a["moving"], a["pose"], int(bool(enunciado(g)))]
        if not cuadros or estado[1:] != cuadros[-1][1:]:
            cuadros.append(estado)

    comparar(g)
    g.observers.append(comparar)
    try:
        g.world(x, y, after=5)
        reposo = 0
        for _ in range(1100):
            if g.room != entrada[1] or enunciado(g):
                break
            reposo = 0 if g.actor(1)["moving"] else reposo + 1
            if reposo >= 145:
                break
            g.step()
        else:
            raise RuntimeError((nombre, "no termina el trayecto"))
    finally:
        g.observers.remove(comparar)
    texto = enunciado(g)
    salida = [g.room, *g.hero, g.camera]
    if g.room == entrada[1] == 72 and texto:
        # LS 201 imprime antes de continuar la marcha. Para esta comparación
        # interesa el último estado del ciclo de la frase, como en el resto.
        instante = g.var(11)
        for _ in range(40):
            if g.var(11) != instante:
                break
            comparar(g)
            salida = [g.room, *g.hero, g.camera]
            g.step()
        else:
            raise RuntimeError("El reloj se detuvo durante la primera frase")
    if g.room != entrada[1]:
        g.step(95)
        salida = [g.room, *g.hero, g.camera]
    if nombre == "mar_pueblo_0":
        g.snapshot("mar_pueblo_1")
    return dict(name=nombre, inputs=entrada, records=cuadros,
                salida=salida, voz=texto)


def leer_vga(carpeta):
    with Partida(out=carpeta, files=ROOT / "MONKEY") as g:
        filas = []
        for i, datos in enumerate(CASOS):
            filas.append(capturar(g, i, datos))
            print(i, datos[0], filas[-1]["salida"], flush=True)
            (carpeta / "mar_pasos_fuente.json").write_text(json.dumps(filas), encoding="utf-8")
    return filas


def leer_motor(filas, exe):
    ordenes = "".join(" ".join(map(str, fila["inputs"])) + "\n" for fila in filas)
    traza = subprocess.check_output([exe.resolve()], input=ordenes, text=True)
    salida = {fila["inputs"][0]: [] for fila in filas}
    for linea in traza.splitlines():
        indice, paso, sala, x, y, cara, camara, _, voz = map(int, linea.split())
        salida[indice].append([paso, sala, x, y, cara, camara, voz])
    return salida


def sintetizar(traza, sala):
    # La orden de continuar se lee dentro del ciclo. El primer avance define
    # el ciclo 1 aunque el botón cayese justo después de leer el ratón.
    cambios = []
    evento = None
    for tiempo, habitacion, x, y, cara, camara, voz in traza:
        if habitacion != sala:
            evento = tiempo
            break
        if not cambios or [x, y, cara, camara] != cambios[-1][1:]:
            cambios.append([tiempo, x, y, cara, camara])
        if voz:
            evento = tiempo
            break
    demora = cambios[1][0] - 1 if len(cambios) > 1 else 0
    for punto in cambios[1:]:
        punto[0] -= demora
    return cambios, evento - demora if evento is not None else None, demora


def revisar(fila, motor):
    indice, sala, _, _, _, _, objeto, *_ = fila["inputs"]
    # Una pausa del núcleo puede caer entre las escrituras de X e Y del mismo
    # paso. La última muestra de VAR[11] reúne ambos ejes y la cámara del ciclo.
    ciclos = {}
    for _, reloj, habitacion, x, y, cara, camara, _, _, _, voz in fila["records"]:
        ciclos[reloj] = [habitacion, x, y, cara, camara, voz]
    copia = [[i, *estado] for i, estado in enumerate(ciclos.values())]
    nativo = [[paso / 3, *estado] for paso, *estado in motor]
    ruta, respuesta, retraso = sintetizar(copia, sala)
    prueba, accion, fase = sintetizar(nativo, sala)
    esperado = fila["salida"]
    final = [motor[-1][1], motor[-1][2], motor[-1][3], motor[-1][5]]
    reloj_ok = respuesta == accion
    return dict(caso=indice, estado=fila["name"], sala=sala, objeto=objeto,
                cambios=len(ruta) - 1, demora_entrada=retraso, fase_nativa=fase,
                vga=ruta, isla=prueba, respuesta_vga=respuesta, respuesta_isla=accion,
                llegada_vga=esperado, llegada_isla=final,
                trayectoria_ok=ruta == prueba, destino_ok=esperado == final,
                reloj_ok=reloj_ok)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, required=True)
    parser.add_argument("--exe", type=Path, required=True)
    parser.add_argument("--releer", action="store_true", help="Reutilizar los cuadros privados")
    opciones = parser.parse_args()
    carpeta = opciones.salida.resolve()
    if opciones.releer:
        filas = json.loads((carpeta / "mar_pasos_fuente.json").read_text(encoding="utf-8"))
    else:
        filas = leer_vga(carpeta)
    if len(filas) != len(CASOS):
        raise RuntimeError("Faltan trayectos de la copia")
    motor = leer_motor(filas, opciones.exe)
    resultado = [revisar(fila, motor[i]) for i, fila in enumerate(filas)]
    (carpeta / "mar_pasos.json").write_text(json.dumps(resultado, ensure_ascii=False), encoding="utf-8")
    errores = []
    for campo in ("trayectoria_ok", "destino_ok", "reloj_ok"):
        diferencias = [r["caso"] for r in resultado if not r[campo]]
        errores.extend(diferencias)
        print(campo, len(resultado) - len(diferencias), "de", len(resultado), diferencias)
    if errores:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
