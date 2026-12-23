"""Mide los plazos del controlador AD y, opcionalmente, la señal de Isla Engine."""
from argparse import ArgumentParser
from pathlib import Path
from subprocess import check_output
from audio_ad import numbers, snapshots
from bloques import require


def samples(ticks):
    return (ticks * 2521 * 4 * 44100 + 1193181) // 1193182


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--comparar', type=Path)
    args = parser.parse_args()
    ids = numbers()
    readings = []
    if args.comparar:
        readings = check_output([args.comparar, '--signal'], text=True).splitlines()
        require(len(readings) == len(ids), 'cantidad de efectos')
    print('AD | Actualizaciones | Duración nominal (ms) | Inicio en motor (muestra) | Pico | RMS')
    print('---:|---:|---:|---:|---:|---:')
    for i, n in enumerate(ids):
        steps = list(snapshots(n))
        # La primera escritura de alta y el fin se observan en 388h/389h
        # y en la tabla de canales del controlador original.
        require(any(voice.endswith(',1') for voice in steps[0].split()), n)
        ticks = len(steps)
        active = steps[-1] != ' - - -'
        prefix = '≥' if active else ''
        signal = ['—'] * 3
        if readings:
            first, count, remains, peak, rms = readings[i].split()
            require(int(count) == samples(ticks) and int(remains) == int(active), (n, readings[i], ticks))
            require(samples(1) <= int(first) < int(count), (n, first))
            require(0 < float(rms) <= float(peak) < 1, (n, rms, peak))
            signal = [first, peak, rms]
        print(n, prefix + str(ticks), prefix + f'{ticks*2521*4000/1193182:.2f}', *signal, sep=' | ')


if __name__ == '__main__':
    main()
