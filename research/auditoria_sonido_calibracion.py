"""Mide el desfase entre voces de un efecto y la caída del operador de referencia."""
import argparse
from ctypes import CDLL
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
from auditoria_sonido import RATE, render_effects
from auditoria_sonido_rutas import Partida, ROOT, CORE


def channels(args):
    from auditoria_mar_efectos import PRUEBAS
    name, action, _ = PRUEBAS[args.case]
    number = 10 if args.case in ("ida", "vuelta") else 30
    with TemporaryDirectory(dir=ROOT / "build") as directory:
        file = name + ".estado"
        shutil.copyfile(args.states / file, Path(directory) / file)
        with Partida(args.core, ROOT / "MONKEY", directory) as g:
            g.restore(name)
            mark = []
            pcm = []
            origin = g.a.samples

            def observe(g):
                if not mark and g.b(0x5b18 + number) & 127:
                    mark.append(g.a.samples - origin)

            g.a.audio_sink = lambda _, raw: pcm.append(raw)
            g.observers.append(observe)
            action(g)
            g.a.audio_sink = None
            if len(mark) != 1 or g.a.av.sample_rate != 48000:
                raise AssertionError((name, mark, g.a.av.sample_rate))
            audio = np.frombuffer(b"".join(pcm), dtype="<i2").astype(float).reshape(-1, 2)/32768
            if len(audio) != g.a.samples - origin:
                raise AssertionError("Falta un bloque de señal")
    first = audio[mark[0]:mark[0]+48000]
    bins = np.sqrt(np.mean(first.reshape(-1, 160, 2)**2, axis=(1, 2)))
    out = subprocess.check_output([args.probe, "--effects"], text=True, input=f"30 1 0 {number}\n")
    engine = np.loadtxt(out.splitlines())[:, -10:].reshape(-1)
    if len(bins) != 300 or len(engine) != 300:
        raise AssertionError(("ventanas de 1/300 s", len(bins), len(engine)))

    def levels(values):
        return dict(peak_db=round(float(20*np.log10(values.max())), 3),
                    rms_db=round(float(10*np.log10(np.mean(values**2))), 3))

    result = dict(ad=number, original=levels(bins), engine=levels(engine))
    if number == 10:
        # Las dos voces empiezan con los mismos registros. Buscar el siguiente
        # ataque antes del retorno de la primera onda con un período de 340 muestras.
        mono = first.mean(axis=1)
        onset = int(np.flatnonzero(abs(mono) > 0.001)[0])
        delta = np.diff(mono[onset:onset+440])
        ref = delta[:40]
        corr = np.correlate(delta, ref, "valid")
        denom = np.sqrt(np.correlate(delta**2, np.ones(len(ref)), "valid")*corr[0])
        normalized = corr / np.maximum(denom, 1e-12)
        lag = int(64 + np.argmax(normalized[64:280]))
        later = int(280 + np.argmax(normalized[280:380]))
        if not (190 <= lag <= 194 and normalized[lag] >= 0.9 and 336 <= later <= 343):
            raise AssertionError(("ataque de la segunda voz", lag, later, normalized[lag]))
        result.update(onset=onset, delay_samples=lag, delay_ms=round(lag/48, 3),
                      derivative_similarity=round(float(normalized[lag]), 6), period_samples=later)
    return result


def estimate(path):
    """Medición de laboratorio con una senoide aislada y sin partitura."""
    lib = CDLL(str(path.resolve()))
    rows = []
    for dr in range(7, 12):
        for block in (3, 4):
            writes = [(0,r,v) for r,v in [
                (1,32), (0x20,33), (0x23,3), (0x40,63), (0x43,0),
                (0x60,240), (0x63,240|dr), (0x80,0), (0x83,0xFF),
                (0xc0,0), (0xa0,194), (0xb0,0x20|(block<<2))]]
            samples = abs(render_effects(lib, writes, RATE)[:, 0])
            peaks = np.flatnonzero((samples[1:-1] >= samples[:-2]) &
                                   (samples[1:-1] > samples[2:]) & (samples[1:-1] > .005))+1
            keep = peaks[(peaks > 12) & (peaks < RATE-4)]
            slope = -float(np.polyfit(keep/RATE, np.log(samples[keep]), 1)[0])
            expected = 49716 * np.log(2) / 32 / 8192 * (2**dr) * (1+.25*(block//2))
            if abs(slope/expected-1) > .02:
                raise AssertionError((dr, block, slope, expected))
            rows.append(dict(dr=dr, block=block, measured=round(slope, 4),
                             predicted=round(float(expected), 4)))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--states", type=Path, required=True)
    parser.add_argument("--probe", type=Path, required=True)
    parser.add_argument("--opl", type=Path, required=True)
    parser.add_argument("--core", type=Path, default=CORE)
    cases = ("ida", "vuelta", "vacío", "ocupado")
    parser.add_argument("--case", choices=cases)
    args = parser.parse_args()
    if args.case:
        print(json.dumps(channels(args)))
        return
    results = {"operator": estimate(args.opl)}
    for case in cases:
        out = subprocess.check_output([sys.executable, "-B", "-X", "utf8", __file__,
                                       *sys.argv[1:], "--case", case], encoding="utf-8")
        results[case], = [json.loads(line) for line in out.splitlines() if line.startswith("{")]
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
