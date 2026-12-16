"""Contrasta los cinco plátanos, sus textos y su entrega al mono con los listados."""
import ast
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SALAS = ROOT / "src/salas"
BASE = SALAS / "DISK_0001/LE/LF_0010"
PLAYA = SALAS / "DISK_0007/LE/LF_0020/RO"
JUNGLA = SALAS / "DISK_0007/LE/LF_0021/RO"
ALDEA = SALAS / "DISK_0008/LE/LF_0025/RO"
FRUTA = (273, 274, 275, 298, 299)
TEXTOS = json.loads((ROOT / "game/dialogues/playa.json").read_bytes())


def comprobar(path, *pasos):
    lineas = path.read_text("latin1").splitlines()
    pos = 0
    for paso in pasos:
        try:
            pos = lineas.index(paso, pos) + 1
        except ValueError:
            raise SystemExit(f"{path}: falta o está fuera de orden {paso}") from None


def texto(path, clave, *offsets):
    lineas = path.read_text("latin1").splitlines()
    paginas = []
    for offset in offsets:
        linea = next((s for s in lineas if s.startswith(offset + ": ")), "")
        partes = re.findall(r'"(?:\\.|[^"\\])*"', linea)
        if "Text(" not in linea or len(partes) != 1 + linea.count(" + newline() + "):
            raise SystemExit(f"{path} {offset}: revisar texto")
        paginas.append(" ".join(ast.literal_eval(s).encode("latin1").decode("cp850") for s in partes))
    if TEXTOS.get(clave) != paginas:
        raise SystemExit(f"{path}: revisar {clave} en playa.json")


def inventario():
    for objeto in FRUTA:
        origen = PLAYA if objeto <= 275 else ALDEA
        path = origen / f"OC_{objeto:04}.sc"
        datos = bytes.fromhex(path.read_text("latin1").splitlines()[0][7:])
        if int.from_bytes(datos[6:8], "little") != objeto or datos[datos[18]:-1].decode("cp850") != "plátano":
            raise SystemExit(f"{path}: revisar identificador o nombre")
        verbos = {}
        for i in range(19, datos[18]-1, 3):
            verbos[datos[i]] = int.from_bytes(datos[i+1:i+3], "little")
        esperado = {9: 0x2B, 11: 0x3B, 90: 0x25} if objeto == 273 else {9: 0x28, 90: 0x22}
        if verbos != esperado:
            raise SystemExit(f"{path}: revisar verbos {verbos}")
        comprobar(path, f"{verbos[90]:04X}: Var[181] = 9;")
        texto(path, "beach273", f"{verbos[9]:04X}")
    comprobar(BASE / "SC_0001.sc", "09A7: unless (Local[0] == 4444) goto 09C6;",
              "09AE: loadRoom(20);", "09B0: pickupObject(273);", "09B3: pickupObject(274);",
              "09B6: pickupObject(275);", "09B9: loadRoom(25);", "09BB: pickupObject(298);",
              "09BE: pickupObject(299);")


def recoger():
    texto(PLAYA / "OC_0270.sc", "beach270", "0026")
    texto(PLAYA / "OC_0272.sc", "beach272", "003B")
    comprobar(PLAYA / "OC_0273.sc", "003B: pickupObject(273);")
    comprobar(SALAS / "DISK_0008/LE/LF_0011/RO/LS_0200.sc",
              "00ED: unless (Var[241] == 4) goto 01F4;", "00F4: unless (!Bit[530]) goto 018F;",
              "00F9: Bit[530] = 1;", "0107: setState(278,1);", "010B: setClass(278,[24]);")
    racimo = PLAYA / "OC_0278.sc"
    texto(racimo, "beach278", "005A")
    comprobar(racimo, "002C: unless (classOfIs(273,[24])) goto 0038;", "0035: pickupObject(273);",
              "0038: Local[0] = 274;", "003D: pickupObject(Local[0]);", "0040: setState(Local[0],0);",
              "0044: Local[0]++;", "0047: unless (Local[0] > 275) goto 003D;",
              "004E: setState(278,0);", "0052: setClass(278,[152]);")
    cuenco = ALDEA / "OC_0975.sc"
    texto(cuenco, "villageBowl", "0039", "0080", "00AC", "0106")
    comprobar(cuenco, "0033: unless (getState(309) == 0) goto 0080;",
              "00A0: unless (getState(309) == 0) goto 0106;", "00A6: doSentence(11,309,0);")
    fruta = ALDEA / "OC_0309.sc"
    texto(fruta, "villageFruit", "002C")
    comprobar(fruta, "0050: Local[0] = 298;", "0055: pickupObject(Local[0]);",
              "0058: setState(Local[0],0);", "005C: Local[0]++;",
              "005F: unless (Local[0] > 299) goto 0055;", "0066: drawObject(309,255,255);",
              "006D: setClass(309,[152]);", "0074: startScript(202,[],F);")
    rechazo = ALDEA / "LS_0203.sc"
    texto(rechazo, "villageRejectFruit", "02C1")
    comprobar(rechazo, "02BA: unless (Local[0] == 273) goto 0310;",
              "0310: unless (Local[0] == 274) goto 031D;", "0317: goto 02C1;",
              "031D: unless (Local[0] == 275) goto 032A;", "0324: goto 02C1;",
              "032A: unless (Local[0] == 298) goto 0337;", "0331: goto 02C1;",
              "0337: unless (Local[0] == 299) goto 0344;", "033E: goto 02C1;")


def entregar():
    comprobar(JUNGLA / "EN.sc", "0020: Var[116] = 202;", "0025: VAR_VERB_SCRIPT = 204;",
              "002A: VAR_SENTENCE_SCRIPT = 205;", "0067: setClass(2,[133]);")
    comprobar(BASE / "SC_0002.sc", "003F: unless (Local[0] == 3) goto 0140;",
              "00F2: VAR_RESULT = getVerbEntryPoint(Local[1],3);", "00F9: unless (VAR_RESULT) goto 011E;",
              "011E: unless (classOfIs(Local[2],[133])) goto 0137;",
              "0127: startScript(Var[116],[Local[1],Local[3],Local[2]]);")
    texto(JUNGLA / "LS_0204.sc", "monkeyWait", "0090")
    comprobar(JUNGLA / "LS_0204.sc", "000B: unless (Var[107] == 3) goto 00B1;",
              "001E: unless (Local[3] == 2) goto 00B1;", "0029: unless (VAR_RESULT == 6) goto 008B;",
              "007C: VAR_RESULT = isScriptRunning(202);")
    oferta = JUNGLA / "LS_0202.sc"
    texto(oferta, "monkeyRefuse", "006B")
    pasos = []
    for n, objeto in enumerate(FRUTA, 1):
        pasos.extend([f"{n*16:04X}: unless (Local[0] == {objeto}) goto {(n+1)*16:04X};",
                      f"{n*16+7:04X}: startScript(203,[{objeto}]);", f"{n*16+13:04X}: goto 0098;"])
    comprobar(oferta, "0000: faceActor(VAR_EGO,2);", "0005: faceActor(2,VAR_EGO);",
              "0009: WaitForActor(VAR_EGO);", "000D: WaitForActor(2);", *pasos,
              "008C: VAR_RESULT = isScriptRunning(43);", "0090: unless (!VAR_RESULT) goto 0098;",
              "0095: startScript(200,[]);")
    entrega = JUNGLA / "LS_0203.sc"
    comprobar(entrega, "0002: setOwnerOf(Local[0],0);", "0006: setOwnerOf(Local[0],14);",
              "000A: Var[144] += 1;", "000F: VAR_VERB_SCRIPT = 4;", "0014: animateCostume(2,9);",
              "001B: animateCostume(VAR_EGO,10);", "0022: animateCostume(VAR_EGO,3);",
              "002C: animateCostume(2,10);", "0044: animateCostume(2,3);",
              "0047: startScript(43,[],F);", "004A: breakHere();", "004B: endCutscene();")
    guion = entrega.read_text("latin1")
    pausas = [int(x, 16) for x in re.findall(r"^([0-9A-F]{4}): breakHere\(\);", guion, re.M)]
    if pausas != [*range(0x17, 0x1B), *range(0x1F, 0x22), *range(0x26, 0x2C),
                  *range(0x2F, 0x44), 0x4A] or guion.count("Var[144]") != 1:
        raise SystemExit("LF21 LS203: revisar pausas y contador")
    mirar = JUNGLA / "LS_0205.sc"
    comprobar(mirar, "0000: unless (Local[0] == 9) goto 0095;", "0007: unless (Local[1] == 2) goto 0095;",
              "0017: unless (Var[144] < 2) goto 0046;", "0046: unless (Var[144] < 5) goto 0072;")
    for clave, offset in [("monkeyHungry", "001E"), ("monkeyMore", "004D"), ("monkeyHappy", "0072")]:
        texto(mirar, clave, offset)
    comprobar(JUNGLA / "EX.sc", "0000: Var[116] = 10;")


if __name__ == "__main__":
    inventario()
    recoger()
    entregar()
    print("Plátanos 273, 274, 275, 298 y 299 OK · recogida, entrega, 35 pausas y textos de playa.json")
