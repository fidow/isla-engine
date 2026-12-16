"""Comprueba los textos y encuentros de Herman, incluido el fuerte."""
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


def extraer(path, prefijo):
    original = path.read_text("latin1")
    grupos = {}
    for offset, linea in re.findall(r"^([0-9A-F]{4}): (.*Text\(.*)", original, re.M):
        partes = re.findall(r'"(?:\\.|[^"\\])*"', linea)
        if len(partes) != 1 + linea.count(" + wait() + "):
            raise SystemExit(f"{path} {offset}: revisar pausas")
        grupos[prefijo + offset] = [
            ast.literal_eval(p).encode("latin1").decode("cp850")
            .replace("\x0f", "™").replace(chr(96), '"').replace("^", "…") for p in partes
        ]
    return grupos


def textos():
    grupos = extraer(PLAYA / "SC_0092.sc", "herman")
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


def playas():
    zona = SALAS / "DISK_0007/LE"
    ro = zona / "LF_0001/RO"
    comprobar(SALAS / "DISK_0001/LE/LF_0010/SC_0001.sc", "0737: PseudoRoom(1,2,3,4);")
    for mapa, objeto, playa, bote, pie in [(3, 41, 130, "003C", "004F"),
                                           (5, 42, 131, "0029", "004F"),
                                           (6, 77, 132, "0047", "005A")]:
        comprobar(zona / f"LF_{mapa:04}/RO/OC_{objeto:04}.sc",
                  f"{bote}: Var[142] = {playa};", f"{pie}: putActorInRoom(VAR_EGO,{playa});")
    comprobar(ro / "EN.sc", "0003: unless (Var[142] == VAR_ROOM) goto 0018;",
              "000A: setState(18,1);", "0018: setState(18,0);",
              "0066: unless (VAR_ROOM == 130) goto 00A3;", "006D: setBoxFlags(2,128);",
              "00A3: unless (VAR_ROOM == 131) goto 00EC;", "00AA: setBoxFlags(4,128);",
              "00EC: unless (VAR_ROOM == 132) goto 011A;", "00F3: setBoxFlags(1,128);",
              "0137: unless (!Bit[361]) goto 0162;", "013F: Resource.loadCostume(75);",
              "0145: Resource.loadScript(92);", "014B: Resource.loadScript(93);",
              "0151: Resource.loadScript(94);", "0157: Resource.loadScript(95);",
              "015A: startScript(200,[]);", "015D: Var[116] = 93;")
    comprobar(ro / "LS_0200.sc", "0000: breakHere();",
              "0001: VAR_RESULT = getActorMoving(VAR_EGO);", "0006: unless (VAR_RESULT) goto 0000;",
              "000B: delay(180);", "000F: WaitForActor(VAR_EGO);",
              "0013: unless (!Bit[361]) goto 0058;", "0018: Bit[361] = 1;",
              '001F: ActorOps(7,[Init(),Costume(75),Name("Herman Toothrot"),TalkColor(14)]);',
              "0038: setClass(7,[133,141]);", "0042: putActorInRoom(7,VAR_ROOM);",
              "0046: putActor(7,241,73);", "004C: walkActorToActor(7,VAR_EGO,30);",
              "0051: WaitForActor(7);", "0054: endCutscene();", "0055: startScript(92,[]);")
    comprobar(ro / "EX.sc", "0000: Resource.unlockCostume(75);", "000C: Resource.unlockScript(95);",
              "0028: setBoxFlags(1,0);", "002C: setBoxFlags(2,0);", "0030: setBoxFlags(4,0);",
              "0034: stopScript(45);", "0036: stopScript(95);", "0038: stopScript(94);",
              "003A: putActorInRoom(7,0);", "003D: Var[116] = 10;", "0042: Bit[380] = 0;")
    comprobar(PLAYA / "SC_0092.sc", "024B: unless (VAR_ROOM != 132) goto 02A0;",
              "0252: unless (!Bit[436]) goto 02A0;", "0257: animateCostume(7,246);",
              "0281: faceActor(7,VAR_EGO);", "029D: goto 02D3;", "032B: animateCostume(7,8);",
              "0664: Exprmode Var[100] = ((120 + 1) - 1);",
              "06AF: Exprmode Var[100] = ((120 + 2) - 1);",
              "0718: Exprmode Var[100] = ((120 + 3) - 1);",
              "08EF: unless (VAR_ROOM == 80) goto 0935;", "098A: animateCostume(7,9);",
              "0A09: unless (VAR_ROOM == 80) goto 0A36;")
    comprobar(PLAYA / "SC_0094.sc", "0059: unless (VAR_ROOM == 12) goto 0082;",
              "0082: walkActorTo(7,241,73);", "0088: WaitForActor(7);", "008B: putActorInRoom(7,0);")
    fondo = json.loads((ROOT / "game/rooms/0001.json").read_bytes())
    areas = fondo["areas"]
    if areas[0]["corners"][:2] != [[203, 73], [243, 73]] or [a["scale"] for a in areas] != [32768]*4 + [255]:
        raise SystemExit("LF1: revisar zona inicial o escalas")
    a, y0, b, y1 = fondo["scaling"][0]
    if [a + int((y-y0)*(b-a)/(y1-y0)) for y in (73, 75, 81, 109)] != [121, 128, 150, 252]:
        raise SystemExit("LF1: revisar interpolación de escala")


def barco():
    cima = SALAS / "DISK_0008/LE/LF_0011/RO"
    comprobar(cima / "LS_0200.sc", "00D9: unless (Var[241] == 2) goto 00ED;",
              "00E0: startScript(207,[]);", "00ED: unless (Var[241] == 4) goto 01F4;",
              "00F9: Bit[530] = 1;")
    comprobar(cima / "LS_0207.sc", "002C: unless (!Bit[436]) goto 006F;",
              "0031: Bit[436] = 1;", "0036: startSound(43);", "0038: drawObject(952,255,255);",
              "006F: startSound(46);")
    comprobar(SALAS / "DISK_0008/LE/LF_0016/SC_0154.sc",
              "012B: unless (Bit[436]) goto 0166;", "0163: goto 01A9;")
    regreso = SALAS / "DISK_0006/LE/LF_0070"
    comprobar(regreso / "RO/LS_0204.sc", "0BDD: unless (Bit[436]) goto 0BF3;",
              "0BE2: walkActorTo(VAR_EGO,87,98);", "0BF3: walkActorTo(VAR_EGO,124,98);")
    comprobar(regreso / "SC_0128.sc", "00A2: unless (Bit[436]) goto 00FB;", "00F8: goto 016B;")
    raiz = (ROOT / "game/cinematics/raiz.hpp").read_text("utf8")
    if not all(s in raiz for s in ('withHerman?87:124,98', 'withHerman?"dockReturn00A7":"dockReturn00FB"')):
        raise SystemExit("Revisar correspondencia de Bit[436] con el regreso en raiz.hpp")


def fuerte():
    ro = SALAS / "DISK_0008/LE/LF_0080/RO"
    local = ro / "LS_0202.sc"
    grupos = extraer(local, "hermanFort")
    if grupos.pop("hermanFort02BF", None) != [" "] or sum(map(len, grupos.values())) != 8:
        raise SystemExit("LF80 LS202: revisar páginas y separador")
    playa = json.loads((ROOT / "game/dialogues/playa.json").read_bytes())
    if len(grupos) != 5 or grupos != {k: v for k, v in playa.items() if k.startswith("hermanFort")}:
        raise SystemExit("LF80 LS202: revisar textos de playa.json")
    comunes = json.loads((ROOT / "game/dialogues/herman.json").read_bytes())
    for offset in ("0486", "04EF", "052F", "0592", "0727", "08F6", "0A10"):
        if not comunes.get("herman" + offset):
            raise SystemExit(f"LF80 SC92: revisar herman{offset}")
    comprobar(ro / "EN.sc", "002A: Resource.loadCostume(75);", "0030: Resource.loadScript(92);",
              "0042: Resource.loadScript(95);", "0088: unless (Bit[137]) goto 0090;",
              "008D: animateCostume(11,4);", "0090: startScript(202,[]);", "0093: Var[116] = 93;")
    comprobar(ro / "OC_0844.sc", "002C: unless (!Bit[137]) goto 003C;",
              "0031: Bit[137] = 1;", "0036: startScript(200,[]);")
    comprobar(ro / "LS_0200.sc", "0033: Bit[137] = 1;")
    comprobar(ro / "OC_0843.sc", "0032: pickupObject(843);", '005D: setObjectName(843,"lente");',
              "0066: setClass(843,[6,130]);")
    for obj, x, y in [(847, 319, 123), (848, 174, 128)]:
        header = (ro / f"OC_{obj:04}.sc").read_text("latin1").splitlines()[0]
        if bytes.fromhex(header[7:])[13:17] != x.to_bytes(2, "little") + y.to_bytes(2, "little"):
            raise SystemExit(f"LF80: revisar destino de OC {obj}")
    comprobar(local, "0001: unless (Bit[137]) goto 0000;", "0007: VAR_RESULT = getObjectOwner(843);",
              "000C: unless (VAR_RESULT == VAR_EGO) goto 0006;", "0013: delay(60);",
              "0017: WaitForActor(VAR_EGO);",
              "001B: Exprmode Var[100] = ((<VAR_RESULT = getActorX(VAR_EGO)> - 185) / 15);",
              "002D: unless (Var[100]) goto 0013;", "0034: animateCostume(7,248);",
              '0037: ActorOps(7,[Init(),Costume(75),Name("Herman Toothrot "),TalkColor(14)]);',
              "0051: setClass(7,[133,141]);", "005B: putActorInRoom(7,80);",
              "005E: putActorAtObject(7,847);", "0067: unless (VAR_RESULT < 185) goto 0077;",
              "006E: walkActorTo(7,211,127);", "0077: walkActorTo(7,179,129);",
              "0080: faceActor(7,VAR_EGO);", "0084: faceActor(VAR_EGO,7);",
              "008E: goto 02BD;", "0091: unless (!Bit[362]) goto 0244;",
              "0096: unless (classOfIs(843,[134])) goto 00CE;",
              "0109: unless (VAR_RESULT < 185) goto 0119;", "0110: walkActorTo(7,201,127);",
              "0119: walkActorToObject(7,848);", "0241: goto 02BB;",
              "02BD: endOverride();", "02C4: endCutscene();", "02C5: startScript(92,[]);")
    comprobar(PLAYA / "SC_0092.sc", "0144: unless (VAR_ROOM == 80) goto 014E;", "014B: goto 032E;",
              "0466: unless (VAR_ROOM == 80) goto 05D2;", "046D: unless (!Bit[362]) goto 0520;",
              "0472: Bit[362] = 1;", "0477: Exprmode Var[100] = ((120 + 2) - 1);",
              "04E0: Exprmode Var[100] = ((120 + 1) - 1);", "051D: goto 05CF;",
              "0520: Exprmode Var[100] = ((120 + 1) - 1);",
              "0583: Exprmode Var[100] = ((120 + 2) - 1);", "05CF: goto 0718;",
              "08EF: unless (VAR_ROOM == 80) goto 0935;", "0A09: unless (VAR_ROOM == 80) goto 0A36;",
              "0D7B: unless (VAR_ROOM != 80) goto 0DC7;")
    comprobar(PLAYA / "SC_0094.sc", "004B: unless (VAR_ROOM == 80) goto 0059;",
              "0052: walkActorToObject(7,847);", "0056: goto 0088;", "0088: WaitForActor(7);",
              "008B: putActorInRoom(7,0);")
    comprobar(ro / "EX.sc", "0011: stopScript(95);", "0013: stopScript(94);",
              "0015: putActorInRoom(7,0);", "0018: Var[116] = 10;", "001D: Bit[380] = 0;")


def main():
    textos()
    fuerte()
    explanada()
    playas()
    barco()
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
    print("SC92 OK · 108 grupos, 145 páginas (11 separadores) · LF80 LS202 OK · 5 grupos, 8 páginas")
    print("LF1, LF11, LF12, LF40, SC43, SC94, SC95 y barco OK")


if __name__ == "__main__":
    main()
