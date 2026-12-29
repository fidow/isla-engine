"""Compara el teclado y el ratón en las 25 páginas del saludo y en la primera cartela."""
import argparse
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build" / "partida_web_controles"
ACTIONS = ("reposo", "intro", "izq6", "der6", "izq24", "der24", "punto",
           "izq_der", "der_izq", "escape", "ambos")


def sample(g, room):
    g.move(150, 90)
    g.snapshot("control")
    result = {}
    for action in ACTIONS:
        g.restore("control")
        first = g.frame
        skip = action in ("escape", "ambos")
        if action.endswith(("6", "24")):
            g.click(150, 90, right=action.startswith("der"), hold=int(action[3:]), after=0)
        elif action in ("ambos", "izq_der", "der_izq"):
            # Se mantienen ambos en el segundo tramo. La única diferencia
            # es si la primera pulsación se adelantó nueve refrescos.
            try:
                if action != "ambos":
                    g.a.mouse[2 if action == "izq_der" else 3] = 1
                    g.step(9)
                g.a.mouse[2:4] = [1, 1]
                g.step(12)
            finally:
                g.a.mouse[2:4] = [0, 0]
        elif action != "reposo":
            g.key({"intro": 13, "punto": 46, "escape": 27}[action], after=0)
        g.step((145 if skip else 31) - (g.frame - first))
        state = [g.room, g.w(0x7762), g.w(0x5978), g.var(11)]
        result[action] = state
        if skip:
            if g.room != (96 if room == 38 else 33):
                raise AssertionError((action, result))
        else:
            stable, speaker, remaining, clock = result["reposo"]
            if ([g.room, state[1]] != [room, speaker] or stable != room
                    or (room == 38 and remaining + clock != state[2] + state[3])):
                raise AssertionError((action, result))
    g.restore("control")
    return result


def check(g):
    g.start().wait(lambda: g.room == 38, 14000)
    pages = []
    last_wait = last_speaker = 0
    limit = g.frame + 6400
    while g.room == 38:
        g.step()
        voice, wait = g.w(0x7762), g.w(0x5978)
        if voice in (1, 2) and wait >= 25 and (wait > last_wait or voice != last_speaker):
            g.step(9)
            pages.append(sample(g, 38))
        last_wait, last_speaker = g.w(0x5978), g.w(0x7762)
        if g.frame > limit:
            raise TimeoutError(g.status())
    if len(pages) != 25 or g.room != 96:
        raise AssertionError((len(pages), g.room))
    title = sample(g.step(200), 96)
    return {"nucleo": g.digest, "perfil": g.config, "saludo": pages, "cartela": title}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sonda", type=Path, default=Path(__file__).parent)
    parser.add_argument("--datos", type=Path, default=ROOT / "MONKEY")
    parser.add_argument("--nucleo", type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(args.sonda.resolve()))
    from partida_vga import Partida

    params = {"files": args.datos, "out": OUT}
    if args.nucleo:
        params["core"] = args.nucleo
    with Partida(**params) as g:
        result = check(g)
    path = OUT / "controles.json"
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("25 páginas y 1 cartela,", len(ACTIONS), "ensayos por estado", path)


if __name__ == "__main__":
    main()
