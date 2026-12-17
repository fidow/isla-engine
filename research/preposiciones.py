"""Verifica las clases iniciales de SC 8. Usa --write para regenerar el JSON."""
import argparse
import json
import struct
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SALAS = ROOT / "src/salas"
LOGO = SALAS / "DISK_0001/LE/LF_0010"
OUTPUT = ROOT / "game/objects/preposiciones.json"


def comprobar(path, *pasos):
    lineas = path.read_text("latin1").splitlines()
    pos = 0
    for paso in pasos:
        try:
            pos = lineas.index(paso, pos) + 1
        except ValueError:
            raise SystemExit(f"{path}: falta o está fuera de orden {paso}") from None


def guiones():
    comprobar(LOGO / "SC_0008.sc",
              "0000: Var[105] = 0;", "0005: Local[1] = 129;",
              "000A: unless (classOfIs(Local[0],[Local[1]])) goto 0018;",
              "0013: Var[105] = Local[1];", "0018: Local[1]++;",
              "001B: unless (Local[1] > 132) goto 000A;")
    comprobar(LOGO / "SC_0004.sc",
              "03BE: unless (Var[107] == 8) goto 03D5;",
              "03C5: unless (Var[108]) goto 03D5;", "03CA: startScript(8,[Var[108]]);",
              "03D0: Var[110] = Var[105];", "03D5: unless (Var[107] == 3) goto 03E6;",
              "03DC: unless (Var[108]) goto 03E6;", "03E1: Var[110] = 132;")
    comprobar(LOGO / "SC_0022.sc",
              '0216: VerbOps(129,[New(),Text("en"),Off()]);',
              '021F: VerbOps(130,[New(),Text("con"),Off()]);',
              '0229: VerbOps(131,[New(),Text("en"),Off()]);',
              '0232: VerbOps(132,[New(),Text("a"),Off()]);')
    comprobar(LOGO / "SC_0012.sc",
              '0017: VerbOps(100,[Text(getVerb(Var[107]) + " " + getName(Var[108]) + " " + getVerb(Var[110]) + " " + getName(Var[109])),Color(3),On()]);')
    # Los cambios de clase durante la partida quedan fuera de la tabla inicial.
    cocina = SALAS / "DISK_0005/LE/LF_0014/RO"
    for i, obj in enumerate((409, 449, 721, 729)):
        comprobar(cocina / "EN.sc", f"{0x1D+7*i:04X}: setClass({obj},[130]);")
        comprobar(cocina / "EX.sc", f"{16*i:04X}: setClass({obj},[1,2,3,4]);")
    comprobar(SALAS / "DISK_0005/LE/LF_0019/RO/EN.sc",
              "004B: unless (Var[243] == 0) goto 00CA;", "0057: setClass(391,[129]);")
    camarote = SALAS / "DISK_0006/LE/LF_0072/RO"
    comprobar(camarote / "EN.sc", "002C: unless (VAR_RESULT == VAR_ROOM) goto 0077;",
              "0046: VAR_RESULT = getObjectOwner(759);", "004B: unless (VAR_RESULT == 15) goto 0077;",
              "0070: setClass(800,[130]);")
    comprobar(camarote / "EX.sc", "000F: setClass(800,[1,2,3,4]);")


def objetos():
    datos = (ROOT / "MONKEY/000.LFL").read_bytes()
    offset = 0
    while offset + 6 <= len(datos):
        size, tag = struct.unpack_from("<I2s", datos, offset)
        if size < 6 or offset + size > len(datos):
            raise SystemExit(f"Bloque inválido en 000.LFL a partir de {offset}")
        if tag == b"0O":
            cantidad = int.from_bytes(datos[offset+6:offset+8], "little")
            if cantidad != 1000 or size != 8 + 4*cantidad:
                raise SystemExit("Directorio de objetos inesperado en 000.LFL")
            # Tres bytes de clases y uno de estado y propietario por objeto.
            # SC 8 conserva la última coincidencia ascendente de los bits 0 a 3.
            resultado = {}
            for obj in range(1, cantidad):
                bits = datos[offset+8+4*obj] & 15
                if bits:
                    resultado[str(obj)] = 128 + bits.bit_length()
            return resultado
        offset += size
    raise SystemExit("Falta el directorio 0O de 000.LFL")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Regenerar game/objects/preposiciones.json")
    args = parser.parse_args()
    guiones()
    previsto = objetos()
    if args.write:
        OUTPUT.write_bytes((json.dumps(previsto, indent=2) + "\n").encode())
    tabla = json.loads(OUTPUT.read_bytes())
    if tabla != previsto or any(type(v) is not int for v in tabla.values()):
        raise SystemExit("Las clases iniciales de preposiciones.json no coinciden con 000.LFL")
    print(f"Preposiciones OK · {len(previsto)} objetos · SC 4, 8, 12, 22 y cambios de sala")


if __name__ == "__main__":
    main()
