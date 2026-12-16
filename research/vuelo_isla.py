"""Comprueba el final de SC 104 desde 005E y su tabla de posiciones."""
import re
from pathlib import Path


SALAS = Path(__file__).resolve().parents[1] / "src/salas"
GUION = SALAS / "DISK_0005/LE/LF_0019/SC_0104.sc"
TITULO = SALAS / "DISK_0006/LE/LF_0098/RO"
INVENTARIO = (105, 95, 670, 449, 331, 81, 904, 91, 92, 108, 175, 183, 182, 951)


def instrucciones(path, inicio=0):
    lineas = path.read_text("latin1").splitlines()
    return {int(s[:4], 16): s[6:] for s in lineas
            if re.match(r"^[0-9A-F]{4}: ", s) and int(s[:4], 16) >= inicio}


def comprobar(guion, pasos):
    for pos, texto in pasos.items():
        if guion.get(pos) != texto:
            raise SystemExit(f"Revisar {pos:04X}, se esperaba {texto}")


def vuelo(sc):
    comprobar(sc, {
        0x005E: "loadRoom(87);", 0x0060: "ActorOps(1,[Sound(0),Costume(83)]);",
        0x0067: "setClass(VAR_EGO,[150,148]);", 0x0071: "animateCostume(1,250);",
        0x0074: "putActorInRoom(1,87);", 0x0077: "putActor(1,164,80);",
        0x007D: "animateCostume(1,6);", 0x0094: "putActor(1,164,Local[0]);",
        0x009A: "Exprmode Var[100] = (Local[2] / 2);", 0x00A5: "Local[0] -= Var[100];",
        0x00AA: "Exprmode Var[100] = (Local[3] / 1);", 0x00B5: "Local[1] += Var[100];",
        0x00BA: "unless (Local[1] > 255) goto 00C9;", 0x00C1: "goto 00DD;",
        0x00C4: "Local[1] = 255;", 0x00C9: "Local[3]++;", 0x00CC: "Local[2]++;",
        0x00CF: "ActorOps(1,[Scale(Local[1])]);", 0x00D5: "breakHere();",
        0x00D6: "unless (Local[0] < -50) goto 0094;", 0x00DD: "stopSound(30);",
    })
    locales = []
    for i, pos in enumerate((0x80, 0x85, 0x8A, 0x8F)):
        m = re.fullmatch(rf"Local\[{i}\] = (\d+);", sc[pos])
        if not m:
            raise SystemExit(f"Revisar valor inicial de Local[{i}]")
        locales.append(int(m[1]))
    y, escala, avance, incremento = locales
    cuadros = []
    while y >= -50:
        actual = y
        y -= avance // 2
        escala += incremento
        if escala > 255:
            break
        incremento += 1
        avance += 1
        cuadros.append((len(cuadros)+1, 164, actual, escala))
    if locales != [95, 1, 0, 3] or (len(cuadros), actual, escala, y) != (20, 5, 274, -5):
        raise SystemExit("Revisar el límite de escala y el último paso de SC 104")
    return cuadros


def titulo(sc):
    comprobar(sc, {
        0x00DF: "beginOverride();", 0x00E1: "goto 00F6;", 0x00E4: "loadRoom(98);",
        0x00E6: "startSound(Var[83]);", 0x00E9: "breakHere();",
        0x00EA: "VAR_RESULT = isSoundRunning(Var[83]);",
        0x00EF: "unless (!VAR_RESULT) goto 00E9;",
        0x00F4: "loadRoom(0);", 0x00F6: "loadRoom(0);",
    })
    comprobar(instrucciones(TITULO / "EN.sc"), {
        0: "startScript(17,[1]);", 6: "SetScreen(0,200);", 12: "halt();"})
    comprobar(instrucciones(TITULO / "EX.sc"), {
        0: "SetScreen(0,144);", 6: "startScript(17,[2]);", 12: "halt();"})
    comprobar(instrucciones(SALAS / "DISK_0001/LE/LF_0010/SC_0001.sc"), {
        0x041C: "unless (VAR_SOUNDCARD == 4) goto 0485;", 0x0441: "Var[83] = 156;",
        0x0482: "goto 04E4;", 0x04A3: "Var[83] = 106;"})


def playa(sc):
    comprobar(sc, {
        0x00F8: "ActorOps(1,[Sound(0),Costume(1)]);", 0x00FF: "putActorInRoom(VAR_EGO,20);",
        0x0103: "putActor(VAR_EGO,344,105);", 0x010A: "setClass(VAR_EGO,[22,20]);",
        0x014C: "Bit[398] = 1;", 0x0151: "endCutscene();", 0x0152: "startScript(17,[2]);",
        0x0158: "actorFollowCamera(VAR_EGO);", 0x015B: "oldRoomEffect-set(-32383);",
        0x015F: "stopObjectCode();",
    })
    retirados = {pos: orden for pos, orden in sc.items() if orden.startswith("setOwnerOf(")}
    if retirados != {0x0114+4*i: f"setOwnerOf({objeto},0);" for i, objeto in enumerate(INVENTARIO)}:
        raise SystemExit("Revisar los cambios de propietario de SC 104")
    comprobar(instrucciones(SALAS / "DISK_0007/LE/LF_0020/RO/EN.sc"), {
        0x0088: "unless (Bit[398]) goto 00BF;", 0x008D: "Bit[398] = 0;",
        0x0092: "ActorOps(VAR_EGO,[Costume(72)]);", 0x009C: "animateCostume(VAR_EGO,6);",
        0x00A0: "VAR_VERB_SCRIPT = 201;", 0x00B9: "startScript(202,[]);"})


if __name__ == "__main__":
    sc = instrucciones(GUION, 0x005E)
    cuadros = vuelo(sc)
    titulo(sc)
    playa(sc)
    notas = Path(__file__).with_suffix(".md").read_text("utf8")
    tabla = [tuple(map(int, fila)) for fila in re.findall(
        r"^\| (\d+) \| (\d+) \| (\d+) \| (\d+) \|$", notas, re.M)]
    if tabla != cuadros or ", ".join(map(str, INVENTARIO)) not in notas:
        raise SystemExit("Actualizar tabla o inventario en vuelo_isla.md")
    print("SC 104 desde 005E OK · 20 cuadros, título 98, 14 objetos y llegada a la sala 20")
