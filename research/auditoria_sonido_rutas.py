"""Mide señal, silencios y prioridad en la ejecución VGA. No escribe audio."""
import argparse
from collections import Counter
from ctypes import string_at
import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
from auditoria_sonido_vga import driver_base, ROOT
from partida_vga import Partida, CORE

# Los límites de la traza proceden de partida_completa_vga.py.
SOURCES = {"inicio": None, "iglesia": "postcirco", "mar": "cubierta_fantasma",
           "juramento": "agua", "creditos": "cerveza"}
TRACKS = (53, *range(100, 119))
RATE = 48000


def ms(samples):
    return round(1000 * samples / RATE, 3)


def db(amplitude):
    if not amplitude:
        return None
    return round(float(20*np.log10(amplitude/32768)), 3)


class Capture:
    """Resume cada bloque recibido. La señal original no se conserva."""
    def __init__(self, g):
        if g.a.av.sample_rate != RATE or g.w(0x2286) != 3:
            raise AssertionError(("perfil de referencia", g.a.av.sample_rate, g.w(0x2286)))
        self.card = (g.w(0x2286), g.var(48))
        self.origin = g.a.samples
        self.start = g.frame
        self.power = []
        self.samples = 0
        self.rooms, self.songs, self.loops, self.cues = [], [], [], []
        self.active = Counter()
        self.fx = []
        self.frozen = []
        self.overlaps = 0
        self.shared_flags = Counter()
        self.last = None
        self.zero, self.restarts, self.clocks = [], [], {}
        self.pointer = 0
        self.queue = ()
        self.observe(g)
        g.observers.append(self.observe)
        g.a.audio_sink = self.signal

    def signal(self, frame, raw):
        block = np.frombuffer(raw, dtype="<i2").reshape(-1, 2).astype(np.int32)
        if not len(block):
            return
        level = np.max(np.abs(block), axis=1)
        audible = np.flatnonzero(level > 0.0003*32768)
        first = self.samples + int(audible[0]) if len(audible) else -1
        end = self.samples + int(audible[-1]) + 1 if len(audible) else -1
        energy = int(np.sum(block**2, dtype=np.int64))
        self.samples += len(block)
        self.power.append((self.samples, int(level.max()), energy, first, end))

    def observe(self, g):
        pos = g.a.samples - self.origin
        if pos != self.samples:
            raise AssertionError(("discontinuidad PCM", pos, self.samples))
        frame = g.frame - self.start
        base = driver_base(g)
        pointer = int.from_bytes(string_at(base, 2), "little")
        state = string_at(base + 0x176, 0x6a)
        effects = tuple(struct.unpack_from("<H", state, 0x58+group)[0]//4
                        for group in (0, 6, 12) if any(state[group:group+6]))
        resources = g.read(0x5b18, 119)
        marked = [n for n in TRACKS if resources[n] & 127]
        # 12B42 conserva el identificador de la partitura multiplicado por 4.
        # Durante la carga del título coexisten las marcas del título y el mirador.
        song = int.from_bytes(string_at(base + 0x160, 2), "little") // 4 if pointer else 0
        if pointer and song not in TRACKS:
            raise AssertionError(("controlador AD", frame, song))
        if song in (110, 108, 104):
            # 12DF4 incrementa el acumulador por interrupción. En 12E09
            # suma uno al contador de 120 y conserva el resto entre vueltas.
            phase = int.from_bytes(string_at(base+12, 2), "little")
            bars, sub = struct.unpack("<HH", string_at(base+0x16a, 4))
            speed = string_at(base+0x3cf, 1)[0]
            self.clocks.setdefault(song, []).append((frame, pos, speed, 120*bars+sub, phase))
        if len(marked) > 1:
            self.shared_flags[",".join(map(str, marked))] += 1
        queue = tuple(g.read(0x768e, g.b(0x729e)))
        if queue and queue != self.queue:
            self.cues.append((frame, pos, queue, song))
        self.queue = queue
        if not self.rooms or self.rooms[-1][2] != g.room:
            self.rooms.append((frame, pos, g.room))
            if g.room == 0:
                self.zero.append(dict(frame=frame, frames=0, scripts=[], commands=Counter(),
                                      effect_frames=Counter(), music_frames=Counter()))
        if g.room == 0:
            interval = self.zero[-1]
            interval["frames"] += 1
            scripts = [(i, num, state) for i, state, _, num, _ in g.slots() if num in (159, 160)]
            if not interval["scripts"] or interval["scripts"][-1][1] != scripts:
                interval["scripts"].append((frame, scripts))
            if queue and self.cues[-1][0] == frame:
                interval["commands"].update(queue)
            interval["music_frames"].update([song])
            interval["effect_frames"].update(effects)
        if pointer and not self.pointer:
            self.restarts.append((frame, song, pointer))
        if not self.songs or self.songs[-1][2] != song:
            self.songs.append((frame, pos, song))
        elif pointer and pointer < self.pointer:
            self.loops.append((frame, pos, song))
        self.pointer = pointer
        if pointer and effects:
            self.overlaps += 1
        if effects != self.last:
            self.fx.append((frame, pos, effects))
            self.last = effects
        self.active.update(effects)
        slot = g.b(0x6054) if g.w(0x60ce) == 156 else 0
        if not self.frozen or self.frozen[-1][2] != slot:
            self.frozen.append((frame, pos, slot))

    def section(self, start, end):
        """Ventana entre dos observaciones al final de cuadros del núcleo."""
        i = int(np.searchsorted(self.times, start, side="right"))
        j = int(np.searchsorted(self.times, end, side="right"))
        if i >= j:
            return {}
        values = self.data[i:j]
        early = values[values[:, 3] >= 0, 3]
        late = values[values[:, 4] >= 0, 4]
        return dict(ms=ms(end-start), peak_db=db(int(values[:, 1].max())),
                    rms_db=db(np.sqrt(float(values[:, 2].sum())/(2*(end-start)))),
                    first_ms=ms(int(early[0])-start) if len(early) else None,
                    tail_ms=ms(end-int(late[-1])) if len(late) else None)

    def clock_report(self):
        results = {}
        for n, rows in self.clocks.items():
            first, last = rows[0], rows[-1]
            deltas = Counter()
            irregular = 0
            for (_, _, v, a, b), (_, _, u, c, d) in zip(rows, rows[1:]):
                advance = (c-a)*256+d-b
                if v and u == v and advance >= 0 and advance % v == 0:
                    deltas[advance//v] += 1
                else:
                    irregular += 1
            results[n] = dict(start=first[2:], finish=last[2:], duration_ms=ms(last[1]-first[1]),
                              irq_by_frame=dict(sorted(deltas.items())), irregular=irregular)
        return results

    def report(self, g):
        g.a.audio_sink = None
        g.observers.remove(self.observe)
        self.data = np.asarray(self.power, dtype=np.int64)
        self.times = self.data[:, 0]
        if int(self.times[-1]) != g.a.samples-self.origin:
            raise AssertionError("faltan muestras")
        endings = [(g.frame-self.start, self.samples, 0)]
        music = []
        for (frame, pos, n), (_, end, _) in zip(self.songs, self.songs[1:]+endings):
            if not n:
                continue
            loops = [p for _, p, _ in self.loops if pos <= p < end]
            lengths = [ms(b-a) for a, b in zip([pos]+loops, loops)]
            music.append(dict(ad=n, frame=frame, at_ms=ms(pos), loops_ms=lengths,
                              **self.section(pos, end)))
        counts, examples = Counter(), {}
        for (frame, pos, ids), (_, end, _) in zip(self.fx, self.fx[1:]+endings):
            for n in ids:
                counts[n] += 1
                if len(ids) == 1 and n not in examples:
                    examples[n] = dict(frame=frame, at_ms=ms(pos), **self.section(pos, end))
        quiet = []
        for (frame, pos, n), (_, end, _) in zip(self.songs, self.songs[1:]+endings):
            if not n and end-pos >= RATE:
                quiet.append(dict(at_ms=ms(pos), **self.section(pos, end)))
        silent = (self.data[:, 1] <= 9)
        limits = np.flatnonzero(np.diff(np.r_[False, silent, False])).reshape(-1, 2)
        gaps = []
        for i, j in limits:
            a = int(self.times[i-1]) if i else 0
            b = int(self.times[j-1])
            if b-a >= RATE//2:
                gaps.append([ms(a), ms(b-a)])
        return dict(start=self.start, frames=g.frame-self.start, samples=self.samples, card=self.card,
                    silence_ms=gaps, shared_flags=dict(self.shared_flags),
                    lf0=self.zero, starts=self.restarts, clocks=self.clock_report(), rooms=[[f, n] for f, _, n in self.rooms],
                    slot2=[[f, n] for f, _, n in self.frozen], music=music,
                    no_music=quiet, simultaneous_frames=self.overlaps,
                    commands=dict(Counter(n for _, _, q, _ in self.cues for n in q)),
                    during_music=dict(Counter(n for _, _, q, song in self.cues
                                              if song for n in q if n not in TRACKS)),
                    fx_frames=dict(self.active), fx_sections=dict(counts), fx_first=examples)


def replay(g, data, name, last, trail=0):
    """Repite las entradas físicas grabadas desde una marca hasta otra."""
    marks = {m["name"]: m for m in data["marcas"]}
    begin, finish = marks[name]["frame"], marks[last]["frame"]
    shift = g.frame - begin
    if shift not in (0, 1) or not data["completa"]:
        raise AssertionError((name, g.frame, begin))
    for event in data["entradas"]:
        f, kind = event["frame"], event["type"]
        if not begin <= f < finish:
            continue
        g.step(f + shift - g.frame)
        if kind == "key":
            g.key(event["key"], after=0, hold=event["hold"])
        elif kind == "move":
            g.move(event["x"], event["y"])
        elif kind == "click":
            g.click(event["x"], event["y"], right=event["button"] == "right",
                    after=0, hold=event["hold"])
        else:
            raise AssertionError(("entrada", kind))
    g.step(finish + shift - g.frame)
    if g.room != marks[last]["room"]:
        raise AssertionError(("destino", name, g.room, marks[last]["room"]))
    g.step(trail)


def run(args):
    with TemporaryDirectory(dir=ROOT / "build") as directory:
        name = SOURCES[args.scene]
        if name:
            file = name + ".estado"
            shutil.copyfile(args.states / file, Path(directory) / file)
        with Partida(args.core, ROOT / "MONKEY", directory, config={"cycles": args.cycles}) as g:
            if name:
                g.restore(name)
            else:
                g.start()
            capture = Capture(g)
            if args.scene == "inicio":
                g.wait(lambda: g.room == 33 and g.control == (1, 1)
                       and g.hero[0] > 300 and g.camera == 184, 30000, 2).step(50)
            elif args.scene == "iglesia":
                from ruta_vga_pueblo import hasta_tienda
                hasta_tienda(g, callejón=True)
            else:
                data = json.loads((args.states / "original.json").read_text(encoding="utf-8"))
                last = {"mar": "con_raiz", "juramento": "fin_inmersion", "creditos": "creditos"}
                replay(g, data, name, last[args.scene], 1500 if args.scene == "creditos" else 0)
            report = capture.report(g)
            report["cycles"] = args.cycles
    songs = [s["ad"] for s in report["music"]]
    groups = set(report["fx_frames"])
    expected = {"inicio": [110, 108, 104], "iglesia": [112, 103],
                "mar": [111, 111, 111, 111, 111, 53, 111],
                "juramento": [117, 118, 115, 112], "creditos": [100, 117, 118, 100]}
    if report["simultaneous_frames"] or songs != expected[args.scene]:
        raise AssertionError((args.scene, songs, report["simultaneous_frames"]))
    if any(s["peak_db"] is None for s in report["music"]):
        raise AssertionError(("sin sonido", args.scene))
    if args.scene == "creditos":
        if not {17, 18, 19, 20} <= groups or len(report["music"][2]["loops_ms"]) < 2:
            raise AssertionError(("fuegos y vueltas", groups, songs))
        last = report["lf0"][-1]
        if (last["effect_frames"] or set(last["commands"]) & {17, 18, 19, 20}
                or not {100, 118} <= set(last["music_frames"])):
            raise AssertionError(("mezcla de créditos", last))
        if [x[1] for x in report["slot2"]] != [2, 130]:
            raise AssertionError(("congelación final", report["slot2"]))
    if args.scene == "mar" and not {2, 58} <= groups:
        raise AssertionError(("caja", groups))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--states", type=Path, required=True)
    parser.add_argument("--core", type=Path, default=CORE)
    parser.add_argument("--scene", choices=SOURCES)
    parser.add_argument("--cycles", default="2750", choices=("2500", "2750", "3000", "3500"),
                        help="Perfil de CPU para el arranque en frío")
    args = parser.parse_args()
    if args.cycles != "2750" and args.scene != "inicio":
        parser.error("Las instantáneas de la partida requieren el perfil de 2750 ciclos")
    if args.scene:
        print(json.dumps(run(args)))
    else:
        results = {}
        for scene in SOURCES:
            command = [sys.executable, "-B", "-X", "utf8", __file__, "--states", args.states,
                       "--core", args.core, "--scene", scene]
            out = subprocess.check_output(command, encoding="utf-8")
            results[scene], = [json.loads(line) for line in out.splitlines() if line.startswith("{")]
        print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
