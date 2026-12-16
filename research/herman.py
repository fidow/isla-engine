"""Comprueba los textos de Herman y las entradas y salidas de la cima y la charca."""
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


def main():
    textos()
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
    print("SC92 OK · 108 grupos, 145 páginas (11 separadores) · LF11, LF40, SC94 y SC95 OK")


if __name__ == "__main__":
    main()
