"""Cambia la instrumentación del MIDI local del bar. Véase docs/musica_bar.md."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import warnings

import mido
import numpy as np
from pedalboard import Reverb
import pyloudnorm as pyln
from scipy import signal
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parents[1]
RATE = 44100
SOURCE = ROOT / "assets/music/roland/0151.mid"
# Canales MIDI con índice desde cero. El canal 1 se divide por articulación.
PARTS = ("arco", "corto", "contrabajo", "guitarra", "acordeon", "percusion")
PROGRAMS = {"guitarra": 25, "acordeon": 21}
# Copias del canal completo para poder elegir otro timbre en la mezcla.
ALTERNATES = {"solista-aire": (1, "acordeon"), "solista-cuerda": (1, "guitarra"),
              "respuesta-cuerda": (4, "guitarra")}
SAMPLES = {
    # Ruta en VSCO, dinámica, octava de los nombres de muestra, ataque y caída.
    "arco": ("Solo Violin/Arco Vib", "f", 0, .012, .145),
    "corto": ("Solo Violin/spic", "v2", 12, .001, .145),
    "contrabajo": ("Solo Contrabass/Pizz", "v3", 12, .001, .27),
}


def loop_frames():
    # Mismo agrupamiento de pulsos que tools/recursos.py y mismo reloj que Score.
    ad = json.loads((ROOT / "assets/music/0101.json").read_bytes())
    ticks = {0, ad["length"]}
    for start, duration, *_ in ad["notes"]:
        ticks.update((start, start + duration))
    ticks = sorted(ticks)
    period = sum(max(1, (b-a)//2) for a, b in zip(ticks, ticks[1:]))
    return round(period * 256 * 2521 * RATE / (ad["tempoByte"] * 1193182))


def events(track):
    tick = 0
    for i, msg in enumerate(track):
        tick += msg.time
        if msg.type in ("note_on", "note_off"):
            yield i, (tick, msg.type, msg.channel, msg.note, msg.velocity)


def separate(folder, frames, short=False):
    song = mido.MidiFile(SOURCE)
    if song.type != 0:
        raise ValueError("Se esperaba el MIDI de una pista del bar")
    track = song.tracks[0]
    tempo = round(frames / RATE * 1e6 * song.ticks_per_beat / sum(m.time for m in track))
    channels = {2: "contrabajo", 3: "guitarra", 4: "acordeon", 9: "percusion"}
    starts = defaultdict(list)
    parts = {}
    for i, (tick, kind, ch, note, velocity) in events(track):
        if kind == "note_on" and velocity:
            starts[ch, note].append((i, tick))
        else:
            start, onset = starts[ch, note].pop(0)
            parts[start] = parts[i] = ("corto" if tick-onset <= 53 else "arco") if ch == 1 else channels[ch]

    # Repartir los mensajes existentes sin desplazar sus tiempos absolutos.
    restored = Counter()
    controls = {name: c for c, name in channels.items()}
    for part in (PARTS if short else (*PARTS, *ALTERNATES)):
        channel, program = ALTERNATES.get(part, (None, part))
        stem = mido.MidiTrack()
        delta = 0
        for i, msg in enumerate(track):
            delta += msg.time
            if msg.type == "set_tempo":
                msg = msg.copy(tempo=tempo)
            elif msg.type == "end_of_track":
                delta += 550  # Solo silencio, para conservar las colas.
            elif msg.type in ("program_change", "control_change"):
                if part in SAMPLES or msg.channel != controls.get(part, channel):
                    continue
                if msg.type == "program_change":
                    msg = msg.copy(program=PROGRAMS[program])
                elif msg.control in (7, 10):
                    msg = msg.copy(value=108 if msg.control == 7 else 64)
            elif not msg.is_meta:
                if channel is not None:
                    if msg.channel != channel:
                        continue
                elif parts.get(i) != part:
                    continue
            stem.append(msg.copy(time=delta))
            delta = 0
        path = folder / f"{part}.mid"
        mido.MidiFile(type=0, ticks_per_beat=song.ticks_per_beat, tracks=[stem]).save(path)
        saved = [e for _, e in events(mido.MidiFile(path).tracks[0])]
        if channel is None:
            restored.update(saved)
        elif saved != [e for _, e in events(track) if e[2] == channel]:
            raise ValueError(f"Se alteró el canal de {part}")
    if restored != Counter(e for _, e in events(track)):
        raise ValueError("Las pistas separadas difieren del MIDI de entrada")
    print(sum(n for e, n in restored.items() if e[1] == "note_on"), "notas del MIDI verificadas")


def read(path):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", wavfile.WavFileWarning)  # Metadatos de los instrumentos.
        rate, samples = wavfile.read(path)
    if rate != RATE or samples.ndim != 2 or samples.shape[1] != 2:
        raise ValueError(f"Se esperaba estéreo a {RATE} Hz en {path}")
    if samples.dtype == np.int16:
        return samples.astype(float) / 32768
    if samples.dtype == np.float32:
        return samples.astype(float)
    raise ValueError(f"Formato de muestra inesperado en {path}")


def rms(x):
    return np.sqrt(np.mean(np.square(x)))


def instrument(folder, vsco, part):
    subfolder, layer, shift, attack, release = SAMPLES[part]
    lines = [f"<global> ampeg_attack={attack} ampeg_release={release} amp_veltrack=50"]
    for variant in ([""] if part == "arco" else ["_rr1", "_rr2"]):
        patches = {}
        for path in (vsco / "Strings" / subfolder).glob(f"*_{layer}{variant}.wav"):
            name = path.stem.split("_")[2]
            key = 12 * (1 + int(name[-1])) + "C D EF G A B".index(name[0]) + name.count("#") + shift
            patches[key] = path
        if not patches:
            raise FileNotFoundError(f"Faltan muestras en {subfolder} para {layer}{variant}")
        lines.append("<group>" + (f" seq_length=2 seq_position={variant[-1]}" if variant else ""))
        keys = sorted(patches)
        for i, key in enumerate(keys):
            low = (key + keys[i-1])//2 + 1 if i else 0
            high = (key + keys[i+1])//2 if i+1 < len(keys) else 127
            # Igualar parcialmente el ataque de las diferentes grabaciones.
            level = rms(read(patches[key])[:RATE//6].mean(axis=1))
            gain = np.clip(.85 * 20 * np.log10(.033 / level), -8, 8) + 15
            sample = f"{part}_{key}{variant}.wav"
            shutil.copyfile(patches[key], folder / sample)
            lines.append(f"<region> volume={gain:.2f} pitch_keycenter={key} lokey={low} "
                         f"hikey={high} sample={sample}")
    sfz = folder / f"{part}.sfz"
    sfz.write_text("\n".join(lines)+"\n", encoding="utf-8")
    return sfz


def render(folder, args):
    for part in (PARTS if args.short else (*PARTS, *ALTERNATES)):
        midi = folder / f"{part}.mid"
        wav = folder / f"{part}.wav"
        if part in SAMPLES:
            sfz = instrument(folder, args.vsco, part)
            command = [args.sfizz, "--sfz", sfz, "--midi", midi, "--wav", wav,
                       "-s", str(RATE), "-q", "8"]
        else:
            command = [args.fluidsynth, "-niq", "-r", str(RATE), "-g", "0.49", "-F", wav,
                       "-T", "wav", "-O", "float", "-C", "0", "-R", "0", args.soundfont, midi]
        subprocess.run(command, check=True, stdout=subprocess.DEVNULL)


def filtered(x, cutoff, kind="low"):
    sos = signal.butter(2, cutoff, fs=RATE, output="sos", btype=kind)
    return signal.sosfilt(sos, x, axis=0)


def long_mix(frames, violin, bass, guitar, accordion, drums, lead_air, lead_pick, answer_pick):
    """Funde las pistas de la misma interpretación sin mover las notas."""
    # Cada grupo es una mezcla del mismo canal solista y su respuesta.
    # El bajo, el rasgueo y la percusión conservan la misma posición en la sala.
    rhythm = bass + guitar + drums
    original = rhythm + violin + accordion
    air = rhythm + lead_air + .91 * answer_pick
    strings = rhythm + lead_pick + .91 * accordion
    quiet = 1.06 * bass + 1.38 * guitar + .90 * drums + .88 * accordion
    duet = rhythm + .74 * violin + .58 * lead_pick + accordion
    bow = rhythm + violin + answer_pick
    finish = rhythm + .82 * violin + .49 * lead_air + accordion

    # Los cambios de nivel ocurren entre frases de la toma. Al suprimir
    # el remate de tres pasadas se enlaza directamente con el siguiente bajo.
    edits = [
        (True, original, []),
        (False, air, [(5.10, original), (9.07, strings), (14.32, air)]),
        (True, quiet, [(5.10, strings), (9.07, bow), (11.70, duet), (16.95, air)]),
        (False, strings, [(5.10, quiet), (9.07, air), (14.32, original)]),
        (True, bow, [(2.56, air), (6.42, strings), (9.07, quiet), (14.32, strings),
                     (18.23, original)]),
        (False, quiet, [(2.56, duet), (6.42, air), (11.70, strings), (16.95, bow)]),
        (True, duet, [(5.10, air), (9.07, original), (14.32, finish), (18.23, original)]),
    ]
    blocks, tails = [], []
    for complete, first, changes in edits:
        stop = frames if complete else round(19.62 * RATE)
        block = first[:stop].copy()
        last = first
        for seconds, last in changes:
            at = round(seconds * RATE)
            width = round(.054 * RATE)
            fade = np.linspace(0, 1, width)[:, None]
            block[at:at+width] *= 1 - fade
            block[at:at+width] += last[at:at+width] * fade
            block[at+width:] = last[at+width:stop]
        if complete:
            tail = last[stop:]
        else:
            # La guitarra sigue resonando cuando entra el remate. Conservar
            # su caída y retirar la percusión antes del siguiente golpe.
            block[-220:] += (guitar[stop-220:stop] - block[-220:]) * np.linspace(0, 1, 220)[:, None]
            tail = guitar[stop:stop+RATE//2]
        blocks.append(block)
        tails.append(tail)
    for i, block in enumerate(blocks):
        tail = tails[i-1]
        block[:len(tail)] += tail
    return np.concatenate(blocks)


def mix(folder, frames, short=False):
    def stem(part, level, pan, width, hp, lp):
        x = read(folder / f"{part}.wav")
        if len(x) < frames:
            x = np.pad(x, ((0, frames - len(x)), (0, 0)))
        x = filtered(filtered(x, hp, "high"), lp)
        # Calcular la ganancia con la misma referencia en ambas versiones.
        y = x[:frames].copy()
        tail = x[frames:2*frames]
        y[:len(tail)] += tail
        level /= rms(y.mean(axis=1))
        if not short:
            # La resonancia se suma después de elegir el timbre de cada frase.
            y = np.zeros((frames + RATE, 2))
            count = min(len(x), len(y))
            y[:count] = x[:count]
        mid = y.mean(axis=1)
        side = (y[:, 1] - y[:, 0]) * .5 * width + pan * mid
        return np.stack([mid-side, mid+side], axis=1) * level

    violin = (stem("arco", .040, -.11, .34, 195, 8900) +
              stem("corto", .030, -.11, .34, 195, 8700))
    bass = stem("contrabajo", .053, .00, .12, 42, 4600)
    guitar = stem("guitarra", .027, -.43, .60, 140, 11000)
    accordion = stem("acordeon", .029, .41, .60, 175, 6800)
    drums = stem("percusion", .023, .06, .65, 56, 11000)
    if short:
        x = violin + bass + guitar + accordion + drums
    else:
        lead_air = stem("solista-aire", .045, .28, .60, 175, 6800)
        lead_pick = stem("solista-cuerda", .047, -.26, .60, 140, 11000)
        answer_pick = stem("respuesta-cuerda", .028, -.37, .60, 140, 11000)
        x = long_mix(frames, violin, bass, guitar, accordion, drums, lead_air, lead_pick, answer_pick)
        frames = len(x)

    # Reflexiones cercanas y una misma sala para los cinco músicos. Calentar
    # la reverberación con la cola de la vuelta previa, sin insertar silencios.
    early = filtered(x, 4500)
    for left, right, level in [(601, 827, .113), (1523, 1319, .076), (2699, 3053, .042)]:
        x[:, 0] += level * np.roll(early[:, 1], left)
        x[:, 1] += level * np.roll(early[:, 0], right)
    send = filtered(x, 150, "high")
    room = Reverb(room_size=.335, damping=.62, width=.88, dry_level=0, wet_level=1)
    wet = room(np.concatenate([send[-2*RATE:], send], axis=0).T, RATE).T[-frames:]
    x += wet * (.21 * rms(x) / rms(wet))
    x = .9 * np.tanh(x / .9)
    meter = pyln.Meter(RATE)
    x *= 10 ** ((-19.4 - meter.integrated_loudness(x)) / 20)
    if not np.max(abs(x)) < 1:
        raise ValueError("Revisar niveles antes de convertir la mezcla a 16 bits")
    return (x * 32767).round().astype(np.int16)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sfizz", default="sfizz_render")
    parser.add_argument("--fluidsynth", default="fluidsynth")
    parser.add_argument("--vsco", required=True, type=Path)
    parser.add_argument("--soundfont", required=True, type=Path)
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--solo-entrada", action="store_true", dest="short",
                        help="Exportar solo la versión corta de 22 segundos")
    args = parser.parse_args()
    if args.output is None:
        args.output = Path("introduccion.wav" if args.short else "velada.wav")
    frames = loop_frames()
    with TemporaryDirectory() as work:
        folder = Path(work)
        separate(folder, frames, args.short)
        render(folder, args)
        pcm = mix(folder, frames, args.short)
    wavfile.write(args.output, RATE, pcm)
    print(f"{args.output} · {len(pcm)} pares estéreo a {RATE} Hz")


if __name__ == "__main__":
    main()
