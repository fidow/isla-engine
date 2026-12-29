"""Compara la mezcla de la partida completa, sin leer ni grabar audio del equipo."""
from ctypes import string_at
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json
import shutil
import subprocess
import sys

import numpy as np

from partida_vga import CORE, Partida

ROOT = Path(__file__).resolve().parents[1]


def rms(audio):
    return float(np.sqrt(np.mean(np.square(audio))))


def describe(values):
    return [round(float(x), 3) for x in np.percentile(values, [0, 50, 100])]


def advance(g):
    previous = g.w(0x7746)
    g.wait(lambda: g.w(0x7746) != previous, 20)
    current = g.w(0x7746)
    if (current - previous) % 65536 != 6:
        raise AssertionError(("temporizador", previous, current))


def kitchen(g, binary, count):
    g.restore("cocina")
    advance(g)
    g.step(3)
    slots = {n: (slot, status) for slot, status, _, n, _ in g.slots()}
    if not (g.room == 41 and g.w(0x2286) == g.var(48) == 3 and
            slots[156] == (2, 2) and slots[201] == (5, 1)):
        raise AssertionError(("estado de cocina", g.status()))
    seed = g.rng
    delay = g.d(0x6066 + 4 * 5)
    params = f"{seed[0]} {seed[1]} {delay} {count}"
    out = subprocess.check_output([binary, "--ambient"], input=params, text=True)
    data = np.loadtxt(out.splitlines(), ndmin=2)
    if data.shape != (count * 3, 23):
        raise AssertionError("longitud de señal de Isla")
    pcm, boundaries, started = [], [], []
    g.a.audio_sink = lambda _, raw: pcm.append(raw)
    origin = g.a.samples
    for cycle in range(count):
        advance(g)
        boundaries.append(g.a.samples - origin)
        g.step(3)
        row = data[3 * cycle]
        expected = tuple(map(int, row[:2])), int(2 * (row[2] - 3)), int(row[3])
        actual = g.rng, g.d(0x6066 + 4 * 5), 67 if g.b(0x5b18 + 67) & 127 else 0
        if expected != actual:
            raise AssertionError(("registros, demora y efecto", cycle, expected, actual))
        started.append(bool(actual[2]))
    advance(g)
    boundaries.append(g.a.samples - origin)
    g.a.audio_sink = None
    samples = np.frombuffer(b"".join(pcm), dtype="<i2").astype(float).reshape(-1, 2) / 32768
    if len(samples) != g.a.samples - origin:
        raise AssertionError("captura PCM incompleta")
    rate = g.a.av.sample_rate
    bursts, widths, levels = [], [], []
    for i, active in enumerate(started):
        audio = samples[boundaries[i]:boundaries[i+1]]
        a = np.max(abs(audio), axis=1)
        if active:
            # Umbral de muestras de measure() en auditoria_sonido.cpp.
            audible = np.flatnonzero(a > 0.0001)
            if not len(audible):
                raise AssertionError(("efecto sin señal", i))
            bursts.append(1000 * audible[0] / rate)
            widths.append(1000 * (audible[-1] + 1 - audible[0]) / rate)
            levels.append(20 * np.log10(rms(audio)))
    if not bursts:
        raise AssertionError('no se alcanzó un hervor, aumenta --cycles')
    native = data.reshape(count, 3, -1)[started]
    if np.any(native[:, 0, 9] < 0) or np.any(native[:, -1, 10] < 0):
        raise AssertionError('la ventana de hervor de Isla no cubre los tres pasos')
    offsets = native[:, :, 9] + [0, 1470, 2940]
    ends = native[:, :, 10] + [0, 1470, 2940]
    return dict(cycles=count, seed=seed, delay=delay, rate=rate, card=g.var(48),
                starts=len(bursts), elapsed_ms=round(1000 * (boundaries[-1]-boundaries[0])/rate, 3),
                dos=dict(first_ms=describe(bursts), width_ms=describe(widths), db=describe(levels)),
                isla=dict(first_ms=describe(offsets[:, 0] / 44.1),
                          width_ms=describe((ends[:, -1] + 1 - offsets[:, 0]) / 44.1),
                          db=describe(10 * np.log10(np.mean(native[:, :, 13:] ** 2, axis=(1, 2))))))


def driver_base(machine):
    machine.check()
    base = machine.ram + machine.base + 0x19200
    if not (machine.ram < base and base + 0x5b0 == machine.ds):
        raise AssertionError("segmento AD")
    return base


def church(g):
    """Desde LF 35 se entra en 34, se abre OC 447 y se cruza a LF 78."""
    from ruta_vga_final import Final

    g.restore("invitacion")
    route = Final(g, lambda _: None)
    g.key("3", after=150)
    route.libre(35)
    origin = g.a.samples
    fields, pcm = {}, []
    previous = 0
    frames = 0

    def observe(machine):
        nonlocal previous, frames
        base = driver_base(machine)
        marker = machine.a.samples - origin
        pointer = int.from_bytes(string_at(base, 2), "little")
        if machine.room == 34:
            fields.setdefault("street", marker)
        if machine.room == 78:
            fields.setdefault("church", marker)
        if machine.b(0x729e):
            sound = machine.b(0x768e)
            if sound == 103:
                fields.setdefault("queue103", marker)
            if sound == 2:
                fields.setdefault("queue2", marker)
        elif "queue2" in fields:
            fields.setdefault("flush2", marker)
        if pointer:
            fields.setdefault("driver103", marker)
            frames += 1
        if previous and pointer < previous:
            raise AssertionError(("reinicio musical", machine.room, marker))
        previous = pointer
        if pointer and (not (machine.b(0x5b18 + 103) & 127) or any(string_at(base + 0x176, 18))):
            raise AssertionError(("prioridad musical", machine.room, marker))

    g.a.audio_sink = lambda _, raw: pcm.append(raw)
    g.observers.append(observe)
    route.paso(160, 76, 34, mundo=True, espera=750)
    route.paso(544, 95, 34, "o", True, espera=820)
    if g.b(0x456a + 447) >> 4 != 1:
        raise AssertionError("puerta cerrada")
    g.world(544, 95, after=155)
    g.observers.remove(observe)
    g.a.audio_sink = None
    if list(fields) != ["street", "queue103", "driver103", "queue2", "flush2", "church"]:
        raise AssertionError(("calle e iglesia", fields))
    audio = np.frombuffer(b"".join(pcm), dtype="<i2").astype(float).reshape(-1, 2) / 32768
    begin = fields["driver103"]
    if np.max(abs(audio[begin-4800:begin])) > 0.0003:
        raise AssertionError("hay señal antes de iniciarse AD 103")
    fields["audible103"] = begin + int(np.flatnonzero(np.max(abs(audio[begin:]), axis=1) > 0.0003)[0])
    if len(audio) != g.a.samples - origin or g.room != 78 or not previous:
        raise AssertionError("captura de vuelta incompleta")
    return dict(frames=frames,
                ms={k: round(1000 * (v - fields["street"]) / g.a.av.sample_rate, 3)
                    for k, v in fields.items()})


def tavern(g, binary):
    """Desde la cocina se sale por la puerta, sin tocar el estado de sonido."""
    g.restore("pescado")
    origin = g.a.samples
    pcm, changes, starts = [], [], []
    previous = 0

    def observe(machine):
        nonlocal previous
        pointer = int.from_bytes(string_at(driver_base(machine), 2), "little")
        position = machine.a.samples - origin
        if machine.room == 28:
            if not changes:
                changes.append(position)
            if len(changes) == 1 and machine.b(0x729e) and machine.b(0x768e) == 101:
                changes.append(position)
            if pointer and (not previous or pointer < previous):
                starts.append(position)
        previous = pointer

    g.a.audio_sink = lambda _, raw: pcm.append(raw)
    g.observers.append(observe)
    g.click(37, 100)
    g.wait(lambda: len(starts) == 3, 3800)
    g.observers.remove(observe)
    g.a.audio_sink = None
    if len(changes) != 2 or not (changes[0] <= changes[1] < starts[0]):
        raise AssertionError(("entrada al bar", changes, starts))
    if g.w(0x2286) != 3 or not (g.b(0x5b18 + 101) & 127):
        raise AssertionError("AD 101 no sigue activo")
    samples = np.frombuffer(b"".join(pcm), dtype="<i2").astype(float).reshape(-1, 2) / 32768
    audio = samples[starts[0]:starts[-1]]
    first = np.flatnonzero(np.max(abs(audio), axis=1) > 0.0003)[0]
    rate = g.a.av.sample_rate
    out = subprocess.check_output([binary, "--bar"], text=True).split()
    if len(out) != 5:
        raise AssertionError("mezcla del bar")
    onset, initial, period, peak, power = map(float, out)

    def report(rate, times, peak, power):
        return dict(onset_first_loop_repeat_ms=[round(1000 * p / rate, 3) for p in times],
                    peak_db=round(float(20 * np.log10(peak)), 3),
                    rms_db=round(float(20 * np.log10(power)), 3))

    return dict(room_to_queue_ms=round(1000 * (changes[1] - changes[0]) / rate, 3),
                queue_to_driver_ms=round(1000 * (starts[0] - changes[1]) / rate, 3),
                dos=report(rate, [first, *np.diff(starts)], np.max(abs(audio)), rms(audio)),
                isla=report(44100, [onset, initial, period], peak, power))


def enter_kitchen(g):
    g.restore("cocinero")
    fields, pcm = {}, []
    origin = g.a.samples

    def observe(machine):
        marker = machine.a.samples - origin
        if not (machine.b(0x5b18 + 101) & 127):
            fields.setdefault("end101", marker)
        if machine.room == 41:
            fields.setdefault("room41", marker)
            if machine.b(0x729e) and machine.b(0x768e) == 67:
                fields.setdefault("queue67", marker)
            if not machine.b(0x729e) and machine.b(0x5b18 + 67) & 127:
                fields.setdefault("active67", marker)

    g.a.audio_sink = lambda _, raw: pcm.append(raw)
    g.observers.append(observe)
    g.click(284, 92)
    g.wait(lambda: "active67" in fields, 420)
    g.step(9)
    g.observers.remove(observe)
    g.a.audio_sink = None
    if list(fields) != ["end101", "room41", "queue67", "active67"]:
        raise AssertionError(("transición a cocina", fields))
    samples = np.frombuffer(b"".join(pcm), dtype="<i2").astype(float).reshape(-1, 2) / 32768
    a = np.max(abs(samples), axis=1)
    first, end = fields["end101"], fields["active67"]
    fields["tail101"] = first + int(np.flatnonzero(a[first:end] > 0.0003)[-1])
    fields["audible67"] = end + int(np.flatnonzero(a[end:] > 0.0003)[0])
    return {key: round(1000 * (value - first) / g.a.av.sample_rate, 3)
            for key, value in fields.items()}


def board(g, binary):
    g.restore("exterior")
    origin = g.a.samples
    pcm, events = [], []
    previous = set()
    seen = set()

    def observe(machine):
        nonlocal previous
        now = {n for n in (67, 69, 70) if machine.b(0x5b18 + n) & 127}
        for n in sorted(now - previous):
            events.append((n, machine.a.samples - origin))
        if machine.b(0x6054) == 130:
            for slot, _, _, script, _ in machine.slots():
                if script in (156, 201, 202, 206):
                    seen.add((slot, script))
        previous = now

    g.a.audio_sink = lambda _, raw: pcm.append(raw)
    g.observers.append(observe)
    for count in (400, 400, 520, 710, 800):
        g.click(301, 134, after=0)
        g.step(count)
    g.observers.remove(observe)
    g.a.audio_sink = None
    if not {(1, 202), (2, 156), (3, 206), (5, 201)} <= seen:
        raise AssertionError(("ranuras del tablón", seen))
    audio = np.frombuffer(b"".join(pcm), dtype="<i2").astype(float).reshape(-1, 2) / 32768
    if g.a.av.sample_rate != 48000:
        raise AssertionError("frecuencia PCM")
    report = {"slots": sorted(seen)}
    for number in (67, 69, 70):
        # El aleteo alcanza el máximo más tarde. Descartar ventanas que
        # incluyen una orden distinta o una nueva interrupción.
        start = 60 if number == 70 else 3
        end = start + 15
        peaks = []
        # Un aleteo puede seguir activo y relanzarse sin cambiar la marca.
        guard = 48000 if number == 67 else 2880
        for n, pos in events:
            if n != number or any(m != n and pos - guard <= t < pos + end*160 for m, t in events):
                continue
            block = audio[pos + start*160:pos + end*160]
            if len(block) != 15*160:
                continue
            level = np.sqrt(np.mean(block.reshape(-1, 160, 2)**2, axis=(1, 2))).max()
            if level > 0.0003:
                peaks.append(20 * np.log10(level))
        if not peaks:
            raise AssertionError(("sin ventanas", number))
        data = subprocess.check_output([binary, "--effects"], text=True,
                                       input=f"10 1 0 {number}\n")
        values = np.loadtxt(data.splitlines())[:, 10:].reshape(-1)
        level = 20 * np.log10(np.max(values[start:end]))
        report[number] = dict(count=len(peaks), dos_db=describe(peaks),
                              isla_db=round(float(level), 3),
                              delta_db=round(float(level - np.median(peaks)), 3))
    return report


def study(g, binary, name, actions, numbers, limites=()):
    """Compara la mezcla de partida con disparos aislados en las mismas ventanas."""
    g.restore(name)
    changed, pcm = [], []
    previous = set()
    origin = g.a.samples

    def observe(machine):
        nonlocal previous
        active = {n for n, value in enumerate(machine.read(0x5b18, 119)) if value & 127}
        for n in sorted(active - previous):
            changed.append((n, machine.a.samples - origin))
        for n in sorted(previous - active):
            changed.append((-n, machine.a.samples - origin))
        previous = active

    g.a.audio_sink = lambda _, raw: pcm.append(raw)
    g.observers.append(observe)
    actions(g)
    g.observers.remove(observe)
    g.a.audio_sink = None
    if g.a.av.sample_rate != 48000:
        raise AssertionError("frecuencia PCM")
    audio = np.frombuffer(b"".join(pcm), dtype="<i2").astype(float).reshape(-1, 2) / 32768
    if len(audio) != g.a.samples - origin:
        raise AssertionError("captura PCM incompleta")
    report = {}
    for number, total, bins in numbers:
        positions = [pos for n, pos in changed if n == number]
        releases = [pos for n, pos in changed if n == -number]
        if len(positions) != len(releases):
            raise AssertionError((name, number, changed))
        markers = len(positions)
        if number == 7:
            # La carga del primer golpe puede dejar la marca libre un cuadro.
            # Las cuatro ráfagas de giros tienen pausas de más de medio segundo.
            groups = []
            for pos, end in zip(positions, releases):
                if groups and 0 <= pos - groups[-1][1] <= 1370:  # dos cuadros VGA
                    groups[-1][1] = end
                else:
                    groups.append([pos, end])
            if groups:
                positions, releases = zip(*groups)
        if len(positions) != total:
            raise AssertionError((name, number, changed))
        samples, widths = [], []
        for pos, end in zip(positions, releases):
            if end <= pos:
                raise AssertionError(("intervalo", name, pos, end))
            block = audio[pos:pos + bins*160]
            if len(block) != bins*160:
                raise AssertionError(("duración de la toma", name))
            samples.append(np.sqrt(np.mean(block.reshape(-1, 160, 2)**2, axis=(1, 2))))
            widths.append((end - pos) / 48)
        steps = (bins + 9) // 10
        out = subprocess.check_output([binary, "--effects"], text=True,
                                      input=f"{steps} 1 0 {number}\n")
        values = np.loadtxt(out.splitlines())[:, 10:].reshape(-1)[:bins]
        # Los sonidos de la caja fuerte se repiten en cada giro. Aislar el
        # principio de cada grupo antes de la siguiente orden de LS 201.
        take = min(300, bins)
        chunks = np.array(samples)[:, :take]
        peaks = 20 * np.log10(np.max(chunks, axis=1))
        levels = 10 * np.log10(np.mean(chunks**2, axis=1))
        level = 20 * np.log10(rms(values[:take]))
        peak = 20 * np.log10(np.max(values[:take]))
        report[number] = dict(count=total, markers=markers, flags_ms=describe(widths), bins=take,
                              dos_db=describe(peaks), isla_db=round(float(peak), 3),
                              delta_db=round(float(peak - np.median(peaks)), 3),
                              rms_dos_db=describe(levels), rms_isla_db=round(float(level), 3))
        if number in (28, 47) or number in limites:
            def limits(signal):
                audible = np.flatnonzero(signal > 0.0003)
                return [round(1000 * p / 300, 3) for p in (audible[0], audible[-1]+1)]
            report[number].update(dos_ms=limits(samples[0]), isla_ms=limits(values))
        if number == 48:
            # La jarra ya no está activa en el mismo cuadro en que vuelve el hervor.
            resume = next(pos for n, pos in changed if n == 67 and pos >= positions[0])
            report[number].update(bubbles_after_ms=round((resume-releases[0])/48, 3))
        if number == 28:
            music = next(pos for n, pos in changed if n == 115 and pos > positions[0])
            report[number].update(music_after_ms=round((music-releases[0])/48, 3))
    return report


def door(g):
    for _ in range(3):
        g.click(305, 138, after=405)
    for _ in range(5):
        g.world(715, 105, right=True, after=180)
        g.key("c")
        g.world(715, 105, after=150)
    if g.room != 33:
        raise AssertionError("puerta del muelle")


def route(g, binary, name):
    from ruta_vga_mar import _mochila
    from ruta_vga_otis import vaso

    def jug(g):
        g.key("u", after=21)
        vaso(g, 373)
        g.click(17, 124, after=289)

    def otis(g):
        g.click(60, 182)
        vaso(g, 375)
        g.click(54, 91, after=1200)

    def second_cell(g):
        g.key("u", after=21)
        vaso(g, 375)
        g.click(160, 84, after=910)
        if not g.bit(134) or g.bit(76):
            raise AssertionError("segunda celda")

    if name == "segunda_celda":
        return study(g, binary, "otis_grog", second_cell, [(47, 1, 450), (2, 1, 150), (3, 1, 300)])

    def safe(g):
        if g.actor(11)["room"] == 30:
            g.click(60, 174).click(289, 107, after=746)
        else:
            g.key("u", after=21).click(267, 115, after=1722)
        g.click(65, 156, after=1157).click(25, 148, after=4380)

    def steam(g):
        _mochila(g, "u", 904)
        g.world(196, 94, after=3)
        g.wait(lambda: g.var(259) == 8, 1200).step(700)

    actions, numbers = {
        "jarras": (jug, [(48, 1, 300)]),
        "otis_grog": (otis, [(47, 1, 450)]),
        "credito_tienda": (safe, [(7, 4, 45)]),
        "antes_canela": (steam, [(28, 1, 1050)]),
    }[name]
    return study(g, binary, name, actions, numbers)


BAR = ("pescado", "cocinero", "exterior", "muelle")
ROUTE = ("jarras", "otis_grog", "credito_tienda", "antes_canela")


def single(args):
    with TemporaryDirectory(dir=ROOT / "build") as directory:
        name = args.single
        filename = ("otis_grog" if name == "segunda_celda" else name) + ".estado"
        shutil.copyfile(args.states / filename, Path(directory) / filename)
        with Partida(args.core, ROOT / "MONKEY", directory) as g:
            if name == "cocina":
                return {"kitchen": kitchen(g, args.binary, args.cycles)}
            if name == "pescado":
                return {"bar": tavern(g, args.binary)}
            if name == "cocinero":
                return {"entry_ms": enter_kitchen(g)}
            if name == "exterior":
                return {"board": board(g, args.binary)}
            if name == "muelle":
                return {"pier": study(g, args.binary, name, door, [(2, 5, 300), (3, 5, 300)])}
            if name == "invitacion":
                return {"church": church(g)}
            if name == "segunda_celda":
                return {"cell": route(g, args.binary, name)}
            return {"route": route(g, args.binary, name)}


def collect(args):
    # Una sola restauración por proceso. El mezclador del núcleo puede
    # conservar muestras de una toma anterior al restaurar otra en caliente.
    names = ["cocina"]
    if args.bar:
        names.extend(BAR)
    if args.route:
        names.extend(ROUTE)
        names.append("segunda_celda")
    if args.church:
        names.append("invitacion")
    data = {}
    for name in names:
        cmd = [sys.executable, "-B", "-X", "utf8", __file__, args.binary,
               "--states", args.states, "--core", args.core,
               "--cycles", str(args.cycles), "--single", name]
        text = subprocess.check_output(cmd, encoding="utf-8")
        report, = [json.loads(row) for row in text.splitlines() if row.startswith("{")]
        if name in ROUTE:
            data.setdefault("route", {}).update(report["route"])
        else:
            data.update(report)
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    parser.add_argument("--states", type=Path, default=ROOT / "build/partidas")
    parser.add_argument("--core", type=Path, default=CORE)
    parser.add_argument("--cycles", type=int, default=600)
    parser.add_argument("--bar", action="store_true")
    parser.add_argument("--route", action="store_true")
    parser.add_argument("--church", action="store_true")
    parser.add_argument("--single", choices=("cocina", *BAR, *ROUTE, "segunda_celda", "invitacion"),
                        help="medir solo esta instantánea en el proceso actual")
    args = parser.parse_args()
    print(json.dumps(single(args) if args.single else collect(args), ensure_ascii=False))


if __name__ == "__main__":
    main()
