"""Comprueba las cartelas de SC 149 frente al listado español de la sala 10.

Los ticks son esperas mínimas a 30 Hz. music y until son marcas absolutas
de VAR_MUSIC_TIMER para AdLib. Un cero indica que no hay espera musical.
El uso de --write regenera el fichero y reemplaza las ediciones de texto.
"""
import argparse
import ast
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SALA = ROOT / "src/salas/DISK_0001/LE/LF_0010"
SALIDA = ROOT / "game/dialogues/prologo.json"

# SC 1 asigna 110 a Var[87] salvo para la tarjeta 4, que usa 160.
# SC 149 empieza la música antes de cargar el logo para tarjetas >= 3.
# En las tarjetas < 3 la arranca después de dibujar el objeto 113.
MARCAS = {
    "AdLib": (8,12,26,61,75,88,106,121,143,155,168,200,210,217,222,228,231,247),
    "tarjeta 4": (8,12,27,62,77,90,108,123,146,158,172,204,214,221,226,233,236,252),
    "resto": (0,0,0,0,9,17,29,38,53,61,70,90,96,101,104,108,110,119),
}


def listado(n):
    texto = (SALA / f"SC_{n:04}.sc").read_text(encoding="utf-8")
    return dict(re.findall(r"^([0-9A-F]{4}): (.+)$", texto, re.M))


def verificar_ramas(sc):
    inicio = listado(1)
    assert inicio["041C"] == "unless (VAR_SOUNDCARD == 4) goto 0485;"
    assert inicio["0455"] == "Var[87] = 160;"
    assert inicio["04B7"] == "Var[87] = 110;"
    assert sc["0016"] == "unless (VAR_SOUNDCARD >= 3) goto 0020;"
    assert sc["0197"] == "unless (VAR_SOUNDCARD < 3) goto 01A1;"
    assert sc["001D"] == sc["019E"] == "startSound(Var[87]);"
    assert sc["00B0"] == "startScript(204,[]);"
    assert sc["00BD"] == "delay(60);"
    assert sc["00ED"] == "setCameraAt(160);"
    assert sc["00F0"] == "unless (VAR_MACHINE_SPEED != 0) goto 0105;"
    assert sc["00F7"] == "unless (VAR_VIDEOMODE != 4) goto 0105;"
    assert sc["00FE"] == "startScript(202,[]);"
    assert sc["0101"] == "delay(120);"
    assert sc["012D"] == "unless (VAR_MACHINE_SPEED != 0) goto 015A;"
    assert sc["0190"] == "drawObject(113,255,255);"
    assert sc["02A3"] == "Exprmode Var[100] = (3 - 1);"
    assert sc["02AE"] == "Exprmode Var[100] = (<VAR_RESULT = getRandomNr(Var[100])> + 1);"
    for i, (pos, destino) in enumerate(zip(("02BC","030F","0362"), ("030F","0362","03B5")), 1):
        assert sc[pos] == f"unless (Var[100] == {i}) goto {destino};"
    assert sc["0081"] == "goto 0A2B;"
    assert sc["0A21"] == "VAR_RESULT = isSoundRunning(Var[87]);"
    assert sc["0A26"] == "unless (!VAR_RESULT) goto 0A20;"
    assert sc["0A2E"] == "stopSound(Var[87]);"
    ramas = [int(x[1]) for op in sc.values() if (x := re.search(r"VAR_SOUNDCARD == (\d+)", op))]
    assert ramas == [3,4] * len(MARCAS["AdLib"])
    marcas = [int(x[1]) for op in sc.values() if (x := re.search(r"VAR_MUSIC_TIMER >= (\d+)", op))]
    assert list(zip(*MARCAS.values())) == list(zip(marcas[::3],marcas[1::3],marcas[2::3]))
    assert len(marcas) == 3 * len(MARCAS["AdLib"])


def extraer():
    sc = listado(149)
    verificar_ramas(sc)
    camara, logo, isla, titulo = MARCAS["AdLib"][:4]
    cards = []
    fuente = tinta = y = None
    visible = None
    marca = 0
    adlib = False
    for pos, op in sc.items():
        if "VAR_SOUNDCARD == 3" in op:
            adlib = True
        if adlib and (m := re.search(r"VAR_MUSIC_TIMER >= (\d+)", op)):
            adlib = False
            marca = int(m[1])
            if visible:
                visible["until"] = marca
        if pos == "00ED":
            marca = 0  # El umbral 26 regula la cámara antes de LS 202.
        if m := re.match(r"InitCharset\((\d+)\)", op):
            fuente = int(m[1])
        if visible and (m := re.match(r"delay\((\d+)\)", op)):
            assert not visible["ticks"] and int(m[1]) % 2 == 0
            visible["ticks"] = 3 * (int(m[1]) // 6 + 1)
        if not op.startswith("print(255,"):
            continue
        if m := re.search(r"Color\((\d+)\)", op):
            tinta = int(m[1])
        if m := re.search(r"Pos\(160,(\d+)\)", op):
            y = int(m[1])
        if "Text(" not in op:
            continue
        partes = re.findall(r'"[^"]*"', op)
        texto = "\n".join(ast.literal_eval(s).encode("latin1").decode("cp850") for s in partes)
        assert texto.count("\n") == op.count("newline()")
        if texto == " ":
            visible = None
            continue
        if pos in ("0316","0369"):
            assert visible["offset"] == "02C3"
            visible["variants"].append(texto)
            continue
        visible = dict(offset=pos, variants=[texto], font=fuente, ink=tinta, y=y,
                       ticks=0, music=marca, until=0, fastOnly=pos=="0139")
        cards.append(visible)
        marca = 0
    assert len(cards) == 17 and sum(len(c["variants"]) for c in cards) == 19
    assert [c["ticks"] for c in cards] == [63,63,63,93,123,93,93,123,63,63,81,123,33,33,33,123,153]
    assert [c["music"] for c in cards] == [0,0,61,75,88,106,121,0,143,155,168,200,210,217,222,231,247]
    assert [c["until"] for c in cards if c["until"]] == [155,168,217,222,228]
    assert [c["offset"] for c in cards if c["font"] == 2] == ["01A4","04C9","0723","07CF","088D"]
    assert all(c["ink"] == (5 if i==2 else 13) and c["y"] == (160 if i<2 else 150)
               for i,c in enumerate(cards))
    return dict(camera=camara, logo=logo, island=isla, title=titulo, cards=cards)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modo = parser.add_mutually_exclusive_group()
    modo.add_argument("--write", action="store_true", help="Regenerar desde SC 149")
    modo.add_argument("--check", action="store_true", help="Verificar sin escribir (por defecto)")
    args = parser.parse_args()
    esperado = extraer()
    if args.write:
        SALIDA.write_text(json.dumps(esperado, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    actual = json.loads(SALIDA.read_text(encoding="utf-8"))
    if actual != esperado:
        for i, card in enumerate(esperado["cards"]):
            if i >= len(actual["cards"]) or actual["cards"][i] != card:
                raise SystemExit(f"SC 149 {card['offset']}: difiere la cartela {i+1}")
        raise SystemExit("SC 149: difieren las marcas de entrada o el número de cartelas")
    print("SC 149: 17 cartelas, 19 textos y 18 marcas por cada una de las tres ramas de música")


if __name__ == "__main__":
    main()
