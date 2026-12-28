"""Prueba de audio Linux en Xvfb con el controlador disk de SDL 3.

Mide el ejecutable real, sin --smoke-test. Solo imprime estadísticas, no guarda
audio ni conecta el juego a la salida física del escritorio.
"""
import array
import ctypes
import math
import os
from pathlib import Path
import select
import subprocess
import sys
import tempfile
import time


def measure(binary):
    # El proceso se inicia en una pantalla virtual privada con xvfb-run.
    x11 = ctypes.CDLL('libX11.so.6')
    xtst = ctypes.CDLL('libXtst.so.6')
    x11.XOpenDisplay.restype = ctypes.c_void_p
    display = ctypes.c_void_p(x11.XOpenDisplay(None))
    if not display:
        raise RuntimeError('No se pudo abrir la pantalla virtual')

    def mute():
        key = x11.XKeysymToKeycode(display, ord('m'))
        for down in (1, 0):
            if not xtst.XTestFakeKeyEvent(display, key, down, ctypes.c_ulong(0)):
                raise RuntimeError('Fallo al pulsar M en Xvfb')
        x11.XSync(display, False)

    with tempfile.TemporaryDirectory() as folder:
        env = dict(os.environ, HOME=folder, SDL_VIDEO_DRIVER='x11', SDL_RENDER_DRIVER='software',
                   SDL_AUDIO_DRIVER='disk', SDL_AUDIO_DISK_OUTPUT_FILE='/dev/stdout',
                   SDL_AUDIO_FREQUENCY='44100', SDL_AUDIO_FORMAT='F32',
                   SDL_AUDIO_CHANNELS='2', SDL_AUDIO_DISK_TIMESCALE='1')
        game = subprocess.Popen([binary, '--prologue'], env=env, cwd=folder, stdout=subprocess.PIPE)

        def sample(label, silence):
            # El dispositivo disk negocia F32 estéreo a 44,1 kHz. Dejar medio
            # segundo para la apertura o la cola del dispositivo antes de medir.
            readings = array.array('f')
            deadline = time.monotonic()+15
            while len(readings) < 3*44100:
                ready = select.select([game.stdout], [], [], max(0, deadline-time.monotonic()))[0]
                if not ready:
                    raise RuntimeError(f'{label}, sin salida de SDL')
                block = os.read(game.stdout.fileno(), min(8192, (3*44100-len(readings))*4))
                if not block:
                    raise RuntimeError(f'{label}, el juego se cerró con {game.poll()}')
                readings.frombytes(block)
            left, right = readings[44100::2], readings[44101::2]
            if left != right or not all(map(math.isfinite, left)):
                raise RuntimeError(f'{label}, canales distintos o no finitos')
            peak = max(map(abs, left))
            rms = math.sqrt(sum(x*x for x in left)/len(left))
            print(label, len(left), 'muestras por canal, pico', round(peak, 6), 'RMS', round(rms, 6))
            if not (peak == 0 if silence else 0.0001 < peak < 1):
                raise RuntimeError(f'{label}, pico {peak}')

        try:
            sample('Prólogo', False)
            mute()
            sample('Silencio', True)
            mute()
            sample('Reanudación', False)
        finally:
            x11.XCloseDisplay(display)
            game.terminate()
            try:
                game.wait(timeout=5)
            except subprocess.TimeoutExpired:
                game.kill()
                game.wait()


if __name__ == '__main__':
    launch = 'from contraste_sonidos_sdl import measure; import sys; measure(sys.argv[1])'
    subprocess.run(['xvfb-run', '-a', sys.executable, '-B', '-c', launch, str(Path(sys.argv[1]).resolve())],
                   cwd=Path(__file__).resolve().parent, check=True)
