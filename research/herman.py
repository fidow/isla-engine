"""Comprueba los textos de Herman y sus encuentros en la cima, la charca y la explanada."""
import ast
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SALAS = ROOT / "src/salas"
PLAYA = SALAS / "DISK_0007/LE/LF_0020"


def comprobar(path, *pasos):
    lineas = path.read_text("latin1").splitlines()
    pos = 0
    for paso in pasos:
        try:
            pos = lineas.index(paso, pos) + 1
        except ValueError:
            raise SystemExit(f"{path}: falta o está fuera de orden {paso}") from None


def textos():
    original = (PLAYA / "SC_0092.sc").read_text("latin1")
    grupos = {}
    for offset, linea in re.findall(r"^([0-9A-F]{4}): (.*Text\(.*)", original, re.M):
        partes = re.findall(r'"(?:\\.|[^"\\])*"', linea)
        if len(partes) != 1 + linea.count(" + wait() + "):
            raise SystemExit(f"SC92 {offset}: revisar pausas")
        grupos["herman" + offset] = [
            ast.literal_eval(p).encode("latin1").decode("cp850")
            .replace("\x0f", "™").replace(chr(96), '"').replace("^", "…") for p in partes
        ]
    if (len(grupos), sum(map(len, grupos.values())), list(grupos.values()).count([" "])) != (108, 145, 11):
        raise SystemExit("SC92: revisar recuento de grupos, páginas o separadores")
    juego = json.loads((ROOT / "game/dialogues/herman.json").read_bytes())
    if juego != grupos:
        diferencias = sorted(k for k in juego.keys() | grupos.keys() if juego.get(k) != grupos.get(k))
        raise SystemExit(f"SC92: revisar {diferencias}")


def encuentro(sala, local, *ruta):
    ro = SALAS / f"DISK_0008/LE/LF_{sala:04}/RO"
    cima = sala == 11
    comprobacion = "0086: unless (!Bit[360]) goto 00B1;" if cima else "0083: unless (!Bit[363]) goto 00AE;"
    comprobar(ro / "EN.sc", comprobacion,
              "00A9: startScript(206,[]);" if cima else "0088: startScript(202,[]);",
              "00AC: Var[116] = 93;" if cima else "008B: Var[116] = 93;")
    comprobar(ro / f"LS_{local:04}.sc",
              "0001: VAR_RESULT = getActorMoving(VAR_EGO);",
              "0006: unless (VAR_RESULT) goto 0000;",
              "000B: delay(120);",
              "0010: WaitForActor(VAR_EGO);" if cima else "000F: WaitForActor(VAR_EGO);",
              *ruta)
    comprobar(ro / "EX.sc", "0000: Resource.unlockCostume(75);",
              "000C: Resource.unlockScript(95);",
              "002B: stopScript(95);" if cima else "0015: stopScript(95);",
              "002D: stopScript(94);" if cima else "0017: stopScript(94);",
              "002F: putActorInRoom(7,0);" if cima else "0019: putActorInRoom(7,0);",
              "0032: Var[116] = 10;" if cima else "001C: Var[116] = 10;",
              "0037: Bit[380] = 0;" if cima else "0021: Bit[380] = 0;")


def explanada():
    ro = SALAS / "DISK_0006/LE/LF_0012/RO"
    jungla = SALAS / "DISK_0007/LE"
    comprobar(jungla / "LF_0021/RO/LS_0202.sc",
              "0017: startScript(203,[273]);", "0027: startScript(203,[274]);",
              "0037: startScript(203,[275]);", "0047: startScript(203,[298]);",
              "0057: startScript(203,[299]);")
    comprobar(jungla / "LF_0021/RO/LS_0203.sc",
              "000A: Var[144] += 1;", "0047: startScript(43,[],F);")
    for sala, offset in [(2, "0159"), (3, "015F"), (4, "01D4"), (5, "0102")]:
        en = jungla / f"LF_{sala:04}/RO/EN.sc"
        lineas = en.read_text("latin1").splitlines()
        inicio = lineas.index(offset + ": startScript(43,[]);")
        previas = [linea[6:] for linea in lineas[inicio - (5 if sala == 2 else 3):inicio]]
        fin = f"{int(offset, 16) + 3:04X}"
        if previas[:3] != ["VAR_RESULT = getActorRoom(2);",
                           f"unless (VAR_RESULT == VAR_ROOM) goto {fin};",
                           f"unless (Var[144] >= 5) goto {fin};"]:
            raise SystemExit(f"{en}: revisar condiciones de seguimiento")
    comprobar(jungla / "LF_0002/RO/EX.sc",
              "0060: unless (Var[144] < 5) goto 0069;", "0067: stopScript(43);")
    comprobar(jungla / "LF_0021/SC_0043.sc",
              "004E: unless (Var[144] >= 5) goto 005D;", "0055: Local[7] = 1;",
              "005D: Local[7] = 0;", "0062: unless (!Local[7]) goto 00E6;",
              "006B: unless (VAR_RESULT != 21) goto 00E6;",
              "00DA: unless (Local[10] > 30) goto 00E6;", "00E4: stopScript(0);",
              "014F: unless (Local[7]) goto 01AB;", "0165: unless (Local[1] != 12) goto 0180;",
              *(f"{i:04X}: breakHere();" for i in range(0x180, 0x188)),
              "018D: unless (VAR_RESULT == 12) goto 01A8;",
              "01A1: putActorInRoom(2,12);", "01A4: putActorAtObject(2,139);")
    comprobar(jungla / "LF_0005/RO/OC_0064.sc", "0021: loadRoomWithEgo(139,12,224,136);")
    comprobar(ro / "EN.sc", "0037: unless (getState(147) == 0) goto 005B;",
              "0058: goto 006F;", "0060: setBoxFlags(Local[0],0);",
              "007A: VAR_RESULT = isScriptRunning(43);",
              "007E: unless (VAR_RESULT) goto 0094;", "0086: Resource.loadCostume(6);",
              "008C: Resource.loadCostume(74);", "008F: Bit[364] = 1;",
              "0094: unless (!Bit[364]) goto 00BA;", "009C: Resource.loadCostume(75);",
              "00A2: Resource.loadScript(92);", "00B4: Resource.loadScript(95);",
              "00B7: startScript(208,[]);")
    comprobar(ro / "LS_0204.sc", "0054: VAR_RESULT = isScriptRunning(43);",
              "0058: unless (VAR_RESULT) goto 0060;", "005D: startScript(205,[]);")
    comprobar(ro / "LS_0205.sc", "000D: stopScript(43);", "0016: walkActorToObject(2,149);")
    comprobar(ro / "OC_0139.sc", "001E: VAR_RESULT = isScriptRunning(43);",
              "0022: unless (VAR_RESULT) goto 0030;", "0027: putActorInRoom(2,5);",
              "002A: putActor(2,233,97);", "0030: loadRoomWithEgo(64,5,-1,-1);")
    for objeto, x in [(139, 167), (140, 756)]:
        cabecera = (ro / f"OC_{objeto:04}.sc").read_text("latin1").splitlines()[0]
        datos = bytes.fromhex(cabecera.removeprefix("header "))
        if datos[13:17] != x.to_bytes(2, "little") + b"\x7e\x00":
            raise SystemExit(f"OC {objeto}: revisar punto de destino")
    comprobar(ro / "LS_0208.sc", "0000: breakHere();",
              "0001: VAR_RESULT = getDist(VAR_EGO,140);",
              "0008: unless (VAR_RESULT < 200) goto 0000;", "000F: startScript(209,[]);")
    comprobar(ro / "LS_0209.sc", "0000: breakHere();",
              "0001: unless (VAR_CAMERA_POS_X >= 684) goto 0000;",
              "000A: Bit[364] = 1;", "000F: Var[116] = 93;", "0014: animateCostume(VAR_EGO,255);",
              '0018: ActorOps(7,[Init(),Costume(75),Name("Herman Toothrot"),TalkColor(14)]);',
              "0031: setClass(7,[133,141]);", "003B: Exprmode Var[100] = (VAR_CAMERA_POS_X - 180);",
              "0046: putActorInRoom(7,12);", "0049: putActor(7,Var[100],90);",
              "004F: VAR_RESULT = getActorX(VAR_EGO);", "0054: unless (VAR_RESULT <= 700) goto 0063;",
              "005B: walkActorToActor(7,VAR_EGO,30);", "0060: goto 0074;",
              "0063: walkActorTo(7,660,127);", "0069: walkActorTo(VAR_EGO,693,127);",
              "0070: WaitForActor(VAR_EGO);", "0074: WaitForActor(7);",
              "0077: endCutscene();", "0078: startScript(92,[]);")
    comprobar(ro / "EX.sc", "0006: Resource.unlockCostume(75);",
              "0012: Resource.unlockScript(95);", "0015: stopScript(95);",
              "0017: stopScript(94);", "0019: putActorInRoom(7,0);",
              "001C: Var[116] = 10;", "0021: Bit[380] = 0;")
    comprobar(PLAYA / "SC_0092.sc", "014E: unless (VAR_ROOM == 12) goto 01BD;",
              "01BA: goto 032E;", "05D2: unless (VAR_ROOM == 12) goto 0664;",
              "05D9: Exprmode Var[100] = ((120 + 1) - 1);",
              "0629: Exprmode Var[100] = ((120 + 2) - 1);", "0661: goto 0718;",
              "0891: unless (VAR_ROOM == 12) goto 08EF;", "08EC: goto 098D;",
              "0A09: unless (VAR_ROOM == 80) goto 0A36;", "0A43: animateCostume(7,8);",
              "1ACB: unless (VAR_ROOM == 12) goto 1AD8;", "1AD2: animateCostume(7,249);",
              "1AD5: WaitForActor(7);")
    comprobar(PLAYA / "SC_0094.sc", "0059: unless (VAR_ROOM == 12) goto 0082;",
              "0060: walkActorToObject(7,139);", "0064: breakHere();",
              "0065: Exprmode Var[100] = (VAR_CAMERA_POS_X - <VAR_RESULT = getActorX(7)>);",
              "0073: unless (Var[100] > 180) goto 0064;", "007A: putActorInRoom(7,0);",
              "007D: stopScript(0);")


def main():
    textos()
    explanada()
    encuentro(11, 206,
              "0014: VAR_RESULT = isScriptRunning(205);",
              "0018: unless (!VAR_RESULT) goto 000F;",
              "001D: unless (!Bit[360]) goto 0096;",
              "0022: Bit[360] = 1;",
              '0029: ActorOps(7,[Init(),Costume(75),Name("Herman Toothrot"),TalkColor(14),Scale(140)]);',
              "0044: setClass(7,[133,141,150,148]);",
              "0054: putActorInRoom(7,11);",
              "0057: putActor(7,120,165);",
              "005D: walkActorTo(7,120,141);",
              "0063: WaitForActor(7);",
              "0066: setClass(7,[22,20]);",
              "007A: putActor(7,Var[140],Var[141]);",
              "0080: walkActorToActor(7,VAR_EGO,30);",
              "0085: WaitForActor(7);",
              "0089: startScript(92,[]);",
              "008D: VAR_RESULT = isScriptRunning(92);")
    encuentro(40, 202,
              "0013: unless (!Bit[363]) goto 005D;",
              "0018: Bit[363] = 1;",
              '001F: ActorOps(7,[Init(),Costume(75),Name("Herman Toothrot"),TalkColor(14)]);',
              "0038: setClass(7,[133,141,150,148]);",
              "0048: putActorInRoom(7,40);",
              "004B: putActor(7,154,190);",
              "0051: walkActorToActor(7,VAR_EGO,30);",
              "0056: WaitForActor(7);",
              "005A: startScript(92,[]);")
    comprobar(PLAYA / "SC_0092.sc",
              "0021: unless (Bit[380]) goto 002C;", "0026: goto 0E3F;",
              "002C: Bit[380] = 1;", "003E: goto 0330;",
              "0771: VAR_RESULT = getObjectOwner(321);", "0784: Var[260] = 1;",
              "0789: unless (Var[260] == 0) goto 081E;", "081B: goto 1CA0;",
              "0A86: unless (Var[260] == 2) goto 0A90;", "0A8D: goto 0E3F;",
              "0A90: Var[260] = 2;", "0E30: VAR_RESULT = getObjectOwner(321);",
              "0E35: unless (VAR_RESULT != VAR_EGO) goto 0E3F;", "0E3C: goto 1CA0;",
              "1277: startScript(93,[321]);", "1287: goto 0E3F;",
              "1CA7: startScript(94,[],F);", "1CB4: unless (VAR_ROOM != 25) goto 1CC1;",
              "1CBB: startScript(95,[]);", "1CC1: startScript(94,[],F);",
              "1CC4: VAR_VERB_SCRIPT = Local[0];", "1CD1: UserputOn();")
    comprobar(PLAYA / "SC_0095.sc", "0000: animateCostume(7,3);",
              "0003: delay(900);", "0007: startScript(94,[],F);")
    comprobar(PLAYA / "SC_0094.sc", "0000: setClass(7,[5,13]);",
              "0018: unless (VAR_ROOM == 11) goto 003B;",
              "001F: walkActorTo(7,120,141);", "0025: WaitForActor(7);",
              "0028: setClass(7,[150,148]);", "0032: walkActorTo(7,120,165);",
              "003B: unless (VAR_ROOM == 40) goto 004B;", "0042: walkActorTo(7,154,190);",
              "0088: WaitForActor(7);", "008B: putActorInRoom(7,0);")
    print("SC92 OK · 108 grupos, 145 páginas (11 separadores) · LF11, LF12, LF40, SC43, SC94 y SC95 OK")


if __name__ == "__main__":
    main()
