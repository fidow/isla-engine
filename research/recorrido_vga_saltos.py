"""Observa LS 208, LS 200 y los controladores de la carpa en la copia local."""

import argparse
import json
from pathlib import Path
import shutil
import sys
import subprocess
import tempfile

from partida_vga import Partida


def carrera(g, origen):
    resultado = dict(origen=origen, ciclos=int(g.config["cycles"]), azar=g.rng, comienzo=g.frame,
                     pasos=[], giros=[])
    def observar(g):
        a, b = g.actor(3), g.actor(4)
        xy = [a["x"], a["y"], b["x"], b["y"]]
        serie = resultado["pasos"]
        if not serie or serie[-1][2:] != xy:
            serie.append([g.frame, g.a.samples, *xy])
        faces = [g.actor(1)["face"], a["face"], b["face"], a["pose"], b["pose"]]
        if g.frame - resultado["comienzo"] < 175 and (not resultado["giros"] or resultado["giros"][-1][1:] != faces):
            resultado["giros"].append([g.frame, *faces])
        if g.var(32) == 14:
            resultado.setdefault("selección", g.frame)
            if g.control[1]:
                resultado.setdefault("retorno", g.frame)

    g.observers.append(observar)
    try:
        g.key("2", after=245)
        g.wait(lambda: g.control[1] and g.var(32) == 14, 6500, 7).step(15)
    finally:
        g.observers.remove(observar)
    serie = resultado["pasos"]
    completas = [s for s in serie if s[3] == s[5]]
    esperadas = [[100 + n * 8, 110 + n * 2, 115 + n * 12, 110 + n * 2] for n in range(15)]
    if [s[2:] for s in completas] != esperadas:
        raise AssertionError((origen, serie))
    resultado["entre_primero_y_último"] = completas[-1][0] - completas[1][0]
    resultado["pasos_desde_selección"] = [s[0] - resultado["selección"] for s in completas[1:]]
    resultado["giro"] = next(s[0] for s in resultado["giros"] if s[1] == 2)
    if not resultado["giro"] < resultado["retorno"]:
        raise AssertionError(resultado)
    return resultado


def posiciones(g, carpeta):
    shutil.copyfile(carpeta / "opcion1.estado", g.path("opcion1.estado"))
    g.restore("opcion1")
    return carrera(g, carpeta.name)


def directo(g):
    import ruta_vga_otis as pueblo
    g.dock(True)
    pueblo.mapa(g)
    g.wait(lambda: g.control == (1, 1), 700).step(110)
    g.click(135, 86, hold=11)
    g.wait(lambda: g.room == 52, 2200, 7).step(600)
    g.click(0, 118, hold=12, after=1430).click(93, 60, hold=11)
    g.wait(lambda: g.room == 51, 2000, 7).step(120)
    g.wait(lambda: g.control[1], 19600, 9).step(20)
    return carrera(g, "desde el arranque")


def controladores(g, carpeta):
    shutil.copyfile(carpeta / "circo.estado", g.path("circo.estado"))
    g.restore("circo")
    controles, encargos, activos = [], [], []

    def vigilar(g):
        v = g.var(32)
        if not controles or controles[-1][1] != v:
            controles.append([g.frame, v])
        if g.room != 51:
            return
        for _, flag, _, script, pc in g.slots():
            if flag != 2:
                continue
            if script in (200, 203, 205, 207, 208, 210) and script not in activos:
                activos.append(script)
            if script in (200, 210) and (not encargos or encargos[-1][1:] != [script, pc]):
                encargos.append([g.frame, script, pc])

    g.observers.append(vigilar)
    for tecla in "212 ":
        g.wait(lambda: g.control[1], 19600, 9).step(20)
        if tecla != " ":
            g.key(tecla, after=115)
    g.snapshot("inicio_casco")
    inicios, guiones = controles.copy(), activos.copy()
    registros = []
    for modo in ("usar", "alfredo", "bill"):
        g.restore("inicio_casco")
        controles[:] = inicios
        encargos.clear()
        activos[:] = guiones
        g.key("u" if modo == "usar" else "g", after=20)
        g.click(189, 158 + 8 * g.inventory.index(333), after=25)
        if modo != "usar":
            g.click(148 if modo == "alfredo" else 219, 105, after=355)
        else:
            g.step(355)
        g.wait(lambda: g.control[1] and not g.var(3), 5500, 7).step(30)
        if 333 in g.inventory or g.hero != (317, 122) or g.var(32) != 14:
            raise AssertionError(g.status())
        g.key("2")
        g.wait(lambda: g.room == 52 and g.control[1], 12000, 7).step(150)
        if [v for _, v in controles] != [209, 14, 200, 14, 4] or g.var(194) != 478:
            raise AssertionError((modo, controles, g.status()))
        if not {200, 203, 207, 208}.issubset(activos) or 210 in activos or not encargos:
            raise AssertionError((modo, activos, encargos))
        registros.append(dict(ruta=modo, control=controles.copy(), guiones=activos.copy(),
                              entrega=encargos.copy(), saldo=g.var(194)))
    g.observers.remove(vigilar)
    return registros


def huella(imagen, rect):
    pixeles = imagen.load()
    h = 14695981039346656037
    izq, sup, der, inf = rect
    for y in range(sup, inf):
        for x in range(izq, der):
            r, v, a = pixeles[x, y]
            rgb = r << 16 | v << 8 | a
            h = ((h ^ (rgb & 0xfcfcfc)) * 1099511628211) & ((1 << 64) - 1)
    return str(h)


def oferta(g, carpeta):
    shutil.copyfile(carpeta / "opcion1.estado", g.path("opcion1.estado"))
    g.restore("opcion1").move(10, 190)
    datos = dict(páginas=[])
    páginas = datos["páginas"]
    anterior = [""]
    def observar(g):
        if g.var(32) != 14:
            return
        datos.setdefault("selección", g.frame)
        if g.control[1]:
            datos.setdefault("retorno", g.frame)
        texto = g.speech.strip()
        if texto != anterior[0]:
            anterior[0] = texto
            if texto and (páginas or g.actor(3)["x"] == 212):
                páginas.append(dict(cuadro=g.frame, texto=texto))
        if páginas and g.frame - páginas[-1]["cuadro"] == 13:
            p = páginas[-1]
            p["pose"] = g.actor(1)["pose"]
            imagen = g.a.rgb()
            p["tinta"] = huella(imagen, (32, 48, 320, 82))
            p["actor"] = huella(imagen, (162, 84, 198, 139))
        if len(páginas) == 21 and not texto:
            datos.setdefault("pausa", g.frame)

    g.observers.append(observar)
    try:
        g.key("2", after=240)
        g.wait(lambda: g.control[1] and g.var(32) == 14, 6500, 7).step(35)
    finally:
        g.observers.remove(observar)
    if len(páginas) != 27 or "pausa" not in datos or "retorno" not in datos:
        raise AssertionError(datos)
    return datos


def comparar(motor, datos):
    salida = subprocess.check_output([motor, "--oferta-carpa"], text=True).splitlines()
    saltos = [list(map(int, linea.split()[1:])) for linea in salida if linea.startswith("SALTO ")]
    frases = [linea.split()[1:] for linea in salida if linea.startswith("FRASE ")]
    if len(saltos) != 14 or len(frases) != 27 or not salida[-1].startswith("OFERTA "):
        raise AssertionError(salida)
    máximos = []
    for serie in datos["posiciones"]:
        parejas = [s for s in serie["pasos"] if s[3] == s[5]][1:]
        dif = []
        for paso, muestra in zip(saltos, parejas, strict=True):
            if paso[1:] != muestra[2:]:
                raise AssertionError((paso, muestra))
            dif.append(abs(paso[0] - (muestra[0] - serie["selección"]) * 30 / 70.0863))
        máximos.append(round(max(dif), 3))
    medidas = datos["oferta"]
    for línea, página in zip(frases, medidas["páginas"], strict=True):
        n, inicio, duración, texto, actor = línea
        página["paso_isla"] = int(inicio)
        página["duración_isla"] = int(duración)
        página["texto_igual"] = texto == página["tinta"]
        página["actor_igual"] = actor == página["actor"]
    return dict(desfase_máximo_por_partida=máximos, retorno=int(salida[-1].split()[1]),
                textos=sum(p["texto_igual"] for p in medidas["páginas"]),
                poses=sum(p["actor_igual"] for p in medidas["páginas"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("salida", type=Path)
    parser.add_argument("partidas", type=Path, nargs="*")
    parser.add_argument("--perfil", choices=("2000", "2750", "4000"))
    parser.add_argument("--perfiles", action="store_true", help="Añadir los tres arranques independientes")
    parser.add_argument("--motor", type=Path, help="Ejecutable de tests/pueblo.cpp")
    parser.add_argument("--reutilizar", action="store_true", help="Comparar los datos existentes con el motor")
    parser.add_argument("--discos", type=Path, default=Path(__file__).resolve().parents[1] / "MONKEY")
    opt = parser.parse_args()
    if opt.reutilizar:
        if not opt.motor:
            parser.error("--reutilizar requiere --motor")
        datos = json.loads(opt.salida.read_text(encoding="utf-8"))
        datos["isla"] = comparar(opt.motor, datos)
        print(datos["isla"])
        opt.salida.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return
    if not opt.partidas and not opt.perfil:
        parser.error("Indica un directorio con las instantáneas de la carpa")
    opt.salida.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=opt.salida.parent) as tmp:
        if opt.perfil:
            with Partida(files=opt.discos, out=Path(tmp), config={"cycles": opt.perfil}) as g:
                datos = directo(g)
                print(opt.perfil, datos["entre_primero_y_último"], "cuadros entre primer y último salto")
        else:
            with Partida(files=opt.discos, out=Path(tmp)) as g:
                series = [posiciones(g, carpeta) for carpeta in opt.partidas]
                for s in series:
                    print(s["origen"], s["entre_primero_y_último"], "cuadros entre primer y último salto")
                trazas = controladores(g, opt.partidas[0])
                intervención = oferta(g, opt.partidas[0])
            datos = dict(posiciones=series, rutas=trazas, oferta=intervención)
            print(len(trazas), "entregas completas")
            if opt.perfiles:
                datos["perfiles"] = []
                for perfil in ("2000", "2750", "4000"):
                    path = Path(tmp) / (perfil + ".json")
                    subprocess.run([sys.executable, "-B", "-X", "utf8", __file__, path, "--perfil", perfil,
                                    "--discos", opt.discos], check=True)
                    datos["perfiles"].append(json.loads(path.read_text(encoding="utf-8")))
    if opt.motor:
        datos["isla"] = comparar(opt.motor, datos)
        print(datos["isla"])
    opt.salida.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
