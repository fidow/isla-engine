"""Comprueba las sugerencias fijas del verbo 90 y los destinos iniciales de SC 23."""
import argparse
import json
import re
import struct
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SALAS = ROOT / "src/salas"
LOGO = SALAS / "DISK_0001/LE/LF_0010"
OUTPUT = ROOT / "game/objects"


def verbos():
    # Cruzar las etiquetas de SC 22 con los botones del motor. El número
    # original del verbo no coincide con su posición en el enum de C++.
    cpp = (ROOT / "engine/inventory/actions.hpp").read_text("utf8")
    nombres = {texto: verbo for verbo, texto in re.findall(r'\{Verb::(\w+),U"([^"]+)"', cpp)}
    script = (LOGO / "SC_0022.sc").read_text("latin1")
    tabla = {int(numero): nombres[texto] for numero, texto in re.findall(
        r'VerbOps\((\d+),\[New\(\),Text\("([^"]+)"\),Key\(\d+\),SetXY\(\d+,\d+\),On\(\)\]\);', script)
        if int(numero) <= 13}
    if len(tabla) != 12 or tabla[3] != "Give" or tabla[13] != "Talk":
        raise SystemExit("Revisar la correspondencia de los verbos de SC 22")
    return tabla


def cursor():
    script = (LOGO / "SC_0023.sc").read_text("latin1").splitlines()
    pasos = [
        "0000: unless (VAR_CURSORSTATE > 0) goto 0154;",
        "0007: unless (VAR_MOUSE_Y > 152) goto 0038;",
        "000E: unless (VAR_MOUSE_X > 168) goto 002E;",
        "0015: Exprmode Local[2] = ((VAR_MOUSE_Y - 152) / 8);",
        "0024: Local[0] = Var[134 + Local[2]];",
        "002E: Local[0] = findObject(VAR_VIRT_MOUSE_X,VAR_VIRT_MOUSE_Y);",
        "0038: Local[0] = findObject(VAR_VIRT_MOUSE_X,VAR_VIRT_MOUSE_Y);",
        "003F: unless (Var[107] == 13) goto 006A;",
        "0046: unless (classOfIs(Local[0],[141])) goto 0052;",
        "0052: Local[0] = actorFromPos(VAR_VIRT_MOUSE_X,VAR_VIRT_MOUSE_Y);",
        "0059: unless (classOfIs(Local[0],[141])) goto 0065;",
        "0065: Local[0] = 0;",
        "006A: unless (Var[107] == 3) goto 009A;",
        "0071: unless (Var[110]) goto 009A;",
        "0076: unless (classOfIs(Local[0],[133])) goto 0082;",
        "0082: Local[0] = actorFromPos(VAR_VIRT_MOUSE_X,VAR_VIRT_MOUSE_Y);",
        "0089: unless (classOfIs(Local[0],[133])) goto 0095;",
        "0095: Local[0] = 0;",
        "009A: unless (VAR_ROOM == 21) goto 00C0;",
        "00A1: unless (Var[107] == 9) goto 00C0;",
        "00A8: unless (!Local[0]) goto 00C0;",
        "00AD: Local[0] = actorFromPos(VAR_VIRT_MOUSE_X,VAR_VIRT_MOUSE_Y);",
        "00B4: unless (Local[0] != 2) goto 00C0;",
        "00C0: unless (Local[0] != Var[180]) goto 0154;",
        "00C7: Var[180] = Local[0];",
        "00CC: unless (Var[110]) goto 00E8;",
        "00D1: unless (Local[0] != Var[108]) goto 00E0;",
        "00D8: Var[109] = Local[0];",
        "00E0: Var[109] = 0;",
        "00E8: unless (Var[107] == 10) goto 010B;",
        "00EF: VAR_RESULT = getObjectOwner(Local[0]);",
        "00F4: unless (VAR_RESULT == 15) goto 0103;",
        "00FB: Var[108] = Local[0];",
        "0103: Var[108] = 0;",
        "010B: Var[108] = Local[0];",
        "0110: unless (Var[182]) goto 0128;",
        "0115: VerbOps(Var[182],[Color(2)]);",
        "011B: unless (Var[357] == 1) goto 0128;",
        "0122: VerbOps(Var[182],[Color(4)]);",
        "0128: Var[181] = 0;",
        "012D: VAR_ME = Local[0];",
        "0132: startObject(Local[0],90,[]);",
        "0137: unless (Var[181]) goto 0142;",
        "013C: VerbOps(Var[181],[Color(14)]);",
        "0142: Var[182] = Var[181];",
        "0147: VAR_RESULT = isScriptRunning(VAR_SENTENCE_SCRIPT);",
        "014C: unless (!VAR_RESULT) goto 0154;",
        "0151: startScript(12,[]);",
    ]
    pos = 0
    for paso in pasos:
        try:
            pos = script.index(paso, pos) + 1
        except ValueError:
            raise SystemExit(f"SC 23: revisar {paso}") from None


def sugerencias():
    tabla = verbos()
    fijas, dinamicas, vacias, vistos = {}, [], [], set()
    for path in SALAS.glob("*/LE/*/RO/OC_*.sc"):
        lineas = path.read_text("latin1").splitlines()
        header = bytes.fromhex(lineas[0].removeprefix("header "))
        obj = int(path.stem[3:])
        if obj in vistos or header[4:6] != b"OC" or int.from_bytes(header[6:8], "little") != obj:
            raise SystemExit(f"Cabecera OC inválida o repetida en {path}")
        vistos.add(obj)
        # Cada entrada ocupa un byte de verbo y dos de desplazamiento.
        for i in range(19, header[18]-1, 3):
            if header[i] != 90:
                continue
            offset = int.from_bytes(header[i+1:i+3], "little")
            inicio = next(j for j, s in enumerate(lineas) if s.startswith(f"{offset:04X}:"))
            primera = lineas[inicio][6:]
            fija = re.fullmatch(r"Var\[181\] = (\d+);", primera)
            if fija and lineas[inicio+1][6:] == "halt();":
                fijas[obj] = tabla[int(fija[1])]
            elif primera == "halt();":
                vacias.append(obj)
            else:
                dinamicas.append(obj)
    if (len(vistos), len(fijas), len(dinamicas), len(vacias)) != (939, 215, 36, 35):
        raise SystemExit("Revisar las entradas del verbo 90")
    print("Sugerencias fijas", dict(sorted(Counter(fijas.values()).items())))
    print("Sin sugerencia", len(vacias), "· Dinámicas", sorted(dinamicas))
    return {str(k): fijas[k] for k in sorted(fijas)}


def destinos():
    # Las clases ocupan tres bytes por objeto. El cuarto codifica estado
    # y propietario. Los cambios de clase en una escena se aplican aparte.
    datos = (ROOT / "MONKEY/000.LFL").read_bytes()
    pos = 0
    while pos + 6 <= len(datos):
        size, tag = struct.unpack_from("<I2s", datos, pos)
        if size < 6 or pos + size > len(datos):
            raise SystemExit(f"Bloque inválido de 000.LFL en {pos}")
        if tag == b"0O":
            cantidad = int.from_bytes(datos[pos+6:pos+8], "little")
            if cantidad != 1000 or size != 8 + cantidad*4:
                raise SystemExit("Directorio de objetos inesperado en 000.LFL")
            masks = [int.from_bytes(datos[i:i+3], "little") for i in range(pos+8, pos+size, 4)]
            return {verbo: [i for i in range(1, cantidad) if masks[i] & (1 << (clase-129))]
                    for verbo, clase in (("Talk", 141), ("Give", 133))}
        pos += size
    raise SystemExit("Falta el directorio 0O de 000.LFL")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Regenerar los dos JSON de game/objects")
    args = parser.parse_args()
    cursor()
    fijas, clases = sugerencias(), destinos()
    for nombre, datos in (("sugerencias", fijas), ("destinos", clases)):
        path = OUTPUT / f"{nombre}.json"
        if args.write:
            path.write_bytes((json.dumps(datos, indent=2) + "\n").encode())
        if json.loads(path.read_bytes()) != datos:
            raise SystemExit(f"Revisar {path.name} frente a los listados y el directorio 0O")
    print(f"SC 23 OK · {len(fijas)} sugerencias · Talk {len(clases['Talk'])} · Give {len(clases['Give'])}")


if __name__ == "__main__":
    main()
