"""R123. Regalos de Stan en Mêlée, en el barco y en Isla Mono.

Se parte de las marcas de partida_completa_vga con --estados. La cámara,
las entradas y las esperas pertenecen a la partida. Se leen las ranuras y
el directorio antes y después de cada uso, sin editar la memoria.
"""
import argparse
import json
from pathlib import Path
import struct

from bloques import root
from partida_vga import Partida
from ruta_vga_isla import Isla
from ruta_vga_otis import mapa, objeto, pueblo
from ruta_vga_stan import _astillero, _salir


def directorio(g):
    return [v for v in struct.unpack("<80H", g.read(0x34C4, 160)) if v]


def estado(g):
    return dict(cuadro=g.frame, sala=g.room, etapa=g.var(276), cuenta=g.var(277),
                duenio=g.b(0x456A + 683) & 15, filas=g.inventory,
                directorio=directorio(g), poseidos=g.owned())


def paginas(cadena):
    return (cadena.replace("\xa0\x01", "\n").replace("\x0f", "™")
            .replace("^", "…").replace(chr(96), '"').split("\xa0\x03"))


def lineas(archivo):
    return json.loads((root / "game" / "dialogues" / (archivo + ".json")).read_bytes())


def comprobar(s, contador, ranuras):
    assert s["cuenta"] == contador, s
    assert s["duenio"] == (1 if contador else 15), s
    assert s["directorio"].count(683) == ranuras, s
    assert s["poseidos"].count(683) == (ranuras if contador else 0), s
    assert s["poseidos"].count(800) == 1, s


def visitar(g):
    _astillero(g)
    _salir(g, 5)
    assert g.room == 85, g.status()
    return estado(g)


def quemar(g, n):
    viaje = {"inicial": estado(g)}
    comprobar(viaje["inicial"], n, n)
    pueblo(g)
    for _ in range(6):
        if g.camera >= 510:
            break
        g.click(305, 138, after=420)
    if not g.b(0x456A + 437) >> 4:
        g.world(715, 105, True, after=350)
    g.world(715, 105, after=640)
    g.click(312, 64, after=800)
    assert g.room == 28 and g.camera == 320, g.status()
    g.key("u", after=25)
    objeto(g, 800)
    g.step(25)
    viaje["brujula"] = paginas(g.speech)
    assert viaje["brujula"] == lineas("astillero")["compassHere"], viaje
    g.step(475)
    g.key("u", after=25)
    objeto(g, 683)
    antes = estado(g)
    cambios = []

    def observar(p):
        t = p.var(277), p.actor(1)["pose"], p.speech, p.b(0x456A + 683) & 15
        if not cambios or cambios[-1][1] != t:
            cambios.append((p.frame, t))

    g.observers.append(observar)
    try:
        g.click(205, 68, after=1200)
    finally:
        g.observers.remove(observar)
    viaje["cambios"] = cambios
    assert any(paginas(t[2]) == lineas("astillero")["burnCard"] for _, t in cambios), cambios
    assert any(t[1] == 10 for _, t in cambios), cambios
    assert list(dict.fromkeys(t[3] for _, t in cambios)) == [1, 0, 15], cambios
    viaje["chimenea"] = estado(g)
    comprobar(viaje["chimenea"], 0, n-1)
    original = antes["directorio"].copy()
    original.remove(683)
    assert viaje["chimenea"]["directorio"] == original, viaje
    assert 683 not in g.inventory, viaje
    g.click(4, 64, after=770)
    g.click(51, 85, after=620)
    mapa(g)
    nuevas = []
    for k in range(1, 7 if n == 5 else 3):
        s = visitar(g)
        nuevas.append(s)
        copias = min(k, 5)
        comprobar(s, copias, n-1+copias)
        assert s["directorio"] == original + [683]*copias, s
        assert s["filas"] == s["poseidos"][-6:], s
    viaje["nuevas"] = nuevas
    print("Chimenea", n, "tarjetas al regresar", [s["poseidos"].count(683) for s in nuevas], flush=True)
    return viaje


def regresos(g):
    g.restore("fin_consulta")
    primeras = [estado(g)]
    comprobar(primeras[0], 1, 1)
    for numero in range(2, 7):
        primeras.append(visitar(g))
        comprobar(primeras[-1], min(numero, 5), min(numero, 5))
        if numero in (2, 6):
            g.snapshot(f"regalos_{numero}")
    visitas = {}
    for n, partida in [(1, "fin_consulta"), (2, "regalos_2"), (5, "regalos_6")]:
        g.restore(partida)
        visitas[n] = quemar(g, n)
    return {"visitas": primeras, "chimenea": visitas}


def destinos(g):
    stan, barco, aldea = map(lineas, ["astillero", "zarpar", "playa"])
    titulos = {683: stan["readCard"], 800: stan["compassIsland"]}
    for i in range(3):
        titulos[859+i] = barco[f"leaflet{i+1}"]
    resultados = []
    for marca in ("camarote", "isla_playa", "isla_ofrenda", "isla_promesa"):
        for identificador, texto in titulos.items():
            g.restore(marca)
            isla = Isla(g, lambda nombre: None)
            historial = []
            antes = estado(g)
            assert identificador in antes["poseidos"], antes

            def observar(p):
                t = p.speech, p.var(107), p.var(108), p.control, p.room
                if not historial or historial[-1][1] != t:
                    historial.append((p.frame, t))

            g.observers.append(observar)
            try:
                if marca in ("camarote", "isla_playa"):
                    isla.objeto(identificador, "l" if identificador == 683 else "u", solo=True)
                    g.step(650)
                elif marca == "isla_ofrenda":
                    isla.objeto(identificador, "g")
                    g.world(445, 116, after=1800)
                    isla.libre(27)
                else:
                    isla.objeto(identificador, "g")
                    g.world(355, 116, after=385)
                    isla.libre(25)

            finally:
                g.observers.remove(observar)
            despues = estado(g)
            mensajes = []
            for _, t in historial:
                if t[0].strip() and (not mensajes or mensajes[-1] != t[0]):
                    mensajes.append(t[0])
            leido = [p for texto_original in mensajes for p in paginas(texto_original)]
            resultados.append(dict(marca=marca, objeto=identificador, antes=antes,
                                   despues=despues, historial=historial, paginas=leido))
            if marca == "isla_ofrenda":
                clave = "villageRejectGuide" if identificador == 860 else "villageReject"
                assert leido[0] in aldea[clave], resultados[-1]
            elif marca == "isla_promesa":
                clave = {860: "villageGuide", 800: "villageRejectCompass"}.get(
                    identificador, "villageRejectEnough")
                # La ruta ya ha entrado en la sala 69 a por el ídolo.
                # SC 101 omite las seis indicaciones finales en ese caso.
                esperado = aldea[clave][:15] if identificador == 860 else aldea[clave]
                assert leido == esperado, (marca, identificador, leido)
            else:
                assert leido == texto, (marca, identificador, leido)
            if marca == "isla_promesa" and identificador == 860:
                assert 860 not in g.owned() and {311, 312} <= set(g.owned()), despues
            else:
                assert despues["poseidos"] == antes["poseidos"], (antes, despues)
            print(marca, identificador, len(leido), "páginas", despues["sala"], flush=True)
    return resultados


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, default=root / "build" / "partidas")
    parser.add_argument("--solo", choices=["chimenea", "destinos"])
    args = parser.parse_args()
    informe = {}
    with Partida(files=root / "MONKEY", out=args.salida) as g:
        if args.solo != "destinos":
            informe.update(regresos(g))
        if args.solo != "chimenea":
            informe["destinos"] = destinos(g)
    nombre = "regalos_stan" + (f"_{args.solo}" if args.solo else "") + ".json"
    (args.salida / nombre).write_text(
        json.dumps(informe, ensure_ascii=False, indent=2), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
