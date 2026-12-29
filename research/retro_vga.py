"""Adaptador de pruebas para una copia local en un núcleo Libretro de DOS.
No se enlaza con el juego. El núcleo recibe una carpeta temporal con copias.
"""

import ctypes as C
import shutil
import struct
import tempfile
from pathlib import Path

ptr = C.c_void_p
string = C.c_char_p
uint = C.c_uint
sz = C.c_size_t
boolean = C.c_bool
cshort = C.c_int16
callback = C.CFUNCTYPE


class Info(C.Structure):
    _fields_ = [("path", string), ("data", ptr), ("size", sz), ("meta", string)]


class Var(C.Structure):
    _fields_ = [("key", string), ("value", string)]


class System(C.Structure):
    _fields_ = [
        ("name", string),
        ("version", string),
        ("extensions", string),
        ("need_fullpath", boolean),
        ("block_extract", boolean),
    ]


class Map(C.Structure):
    _fields_ = [
        ("flags", C.c_uint64),
        ("address", ptr),
        ("offset", sz),
        ("start", sz),
        ("select", sz),
        ("disconnect", sz),
        ("length", sz),
        ("name", string),
    ]


class Memory(C.Structure):
    _fields_ = [("tables", C.POINTER(Map)), ("count", uint)]


class Geometry(C.Structure):
    _fields_ = [
        ("width", uint),
        ("height", uint),
        ("max_width", uint),
        ("max_height", uint),
        ("aspect", C.c_float),
    ]


class AV(C.Structure):
    _fields_ = [("geometry", Geometry), ("fps", C.c_double), ("sample_rate", C.c_double)]


class Run:
    def __init__(self, lib, directory, files, config=None, verbose=False):
        self.lib = Path(lib).resolve()
        self.verbose = verbose
        self.config = {("dosbox_pure_" + k).encode(): str(v).encode() for k, v in (config or {}).items()}
        self.options = {}
        self.maps = []
        self.handlers = []
        self.log = set()
        self.exited = False
        self.key_cb = None
        self.screen = None
        self.form = 0
        self.mouse = [0] * 12
        self.audio_sink = None
        self.samples = 0
        self.presented = 0
        self.held = set()
        self.resume = False
        self.closed = False
        self.video_on = True
        self.frames = 0
        self.errors = []
        path = Path(directory).resolve()
        path.mkdir(parents=True, exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=path, prefix="sesion-")
        work = Path(self.temp.name)
        self.home = str(work).encode("utf-8")
        self.content = work / "data"
        self.content.mkdir()
        for p in Path(files).iterdir():
            if p.is_file() and p.suffix.upper() in (".LFL", ".LEC", ".EXE", "._A_", "._B_"):
                shutil.copyfile(p, self.content / p.name)
        self.path = str(self.content / "MONKEY.EXE").encode("utf-8")
        self.core = C.CDLL(str(self.lib))

        def proto(name, result=None, *args):
            f = getattr(self.core, "retro_" + name)
            f.restype = result
            f.argtypes = args
            return f

        def register(name, method, result, *args):
            T = callback(result, *args)
            ref = T(method)
            self.handlers.append(ref)
            proto("set_" + name, None, T)(ref)

        self.frame = proto("run")
        self.save_size = proto("serialize_size", sz)
        self.save = proto("serialize", boolean, ptr, sz)
        self.load = proto("unserialize", boolean, ptr, sz)
        self.unload = proto("unload_game")
        self.deinit = proto("deinit")
        self.get_av = proto("get_system_av_info", None, ptr)
        if proto("api_version", uint)() != 1:
            raise RuntimeError("Versión Libretro incompatible")
        self.sys = System()
        proto("get_system_info", None, ptr)(C.byref(self.sys))
        if verbose:
            print(self.sys.name, self.sys.version, self.sys.extensions, flush=True)
        register("environment", self.environment, boolean, uint, ptr)
        register("video_refresh", self.present, None, ptr, uint, uint, sz)
        register("audio_sample", self.one_audio, None, cshort, cshort)
        register("audio_sample_batch", self.audio, sz, ptr, sz)
        register("input_poll", lambda: None, None)
        register("input_state", self.input, cshort, uint, uint, uint, uint)
        proto("init")()
        self.data = Info(self.path, None, 0, None)
        if not proto("load_game", boolean, ptr)(C.byref(self.data)):
            self.deinit()
            self.temp.cleanup()
            raise RuntimeError("No se pudo iniciar la copia en el núcleo")
        self.av = AV()
        self.get_av(C.byref(self.av))
        if verbose:
            print(
                "AV",
                self.av.geometry.width,
                self.av.geometry.height,
                self.av.fps,
                self.av.sample_rate,
                flush=True,
            )

    def environment(self, n, p):
        try:
            return self._environment(n, p)
        except Exception as e:  # noqa: BLE001 - Propagar el fallo al salir de la llamada C.
            self.errors.append((n, e))
            return False

    def _environment(self, n, p):
        code = n & 65535
        if self.verbose and n not in self.log:
            self.log.add(n)
            print("env", n, flush=True)
        # Los directorios de sistema, recursos y guardado viven en el temporal.
        if code in (9, 30, 31):
            C.cast(p, C.POINTER(string))[0] = self.home
        elif code == 3:
            boolean.from_address(p).value = True
        elif code == 6:
            if self.verbose:
                print("aviso", string.from_address(p).value)
        elif code == 7:
            self.exited = True
        elif code == 10:
            # RETRO_PIXEL_FORMAT_XRGB8888
            if uint.from_address(p).value != 1:
                return False
            self.form = 1
        elif code == 12:
            cb = ptr.from_address(p).value
            self.key_cb = callback(None, boolean, uint, C.c_uint32, C.c_uint16)(cb) if cb else None
        elif code == 15:
            var = Var.from_address(p)
            chosen = self.config.get(var.key, self.options.get(var.key))
            var.value = chosen
            return chosen is not None
        elif code == 16:
            index = 0
            while index < 2048:
                var = Var.from_address(p + index * C.sizeof(Var))
                if not var.key:
                    break
                values = var.value.split(b"; ", 1)[-1].split(b"|")
                self.options[var.key] = values[0]
                if self.verbose:
                    print(var.key, values[:14], flush=True)
                index += 1
        elif code == 17:
            boolean.from_address(p).value = False
        elif code == 32:
            self.av = AV.from_buffer_copy(C.string_at(p, C.sizeof(AV)))
        elif code in (18, 11, 35, 37, 55, 69):
            return True
        elif code == 36:
            # SET_MEMORY_MAPS. Conservar punteros vivos y límites, sin escribir en la máquina.
            m = Memory.from_address(p)
            self.maps = [
                (v.name, v.start, v.length, v.address + v.offset if v.address else 0)
                for v in m.tables[: m.count]
            ]
            if self.verbose:
                print("memory", self.maps)
        elif code == 47:
            C.c_int.from_address(p).value = 3
        elif code == 49:
            boolean.from_address(p).value = False
        elif code == 52:
            uint.from_address(p).value = 0
        elif code == 61:
            uint.from_address(p).value = 2
        else:
            return False
        return True

    def input(self, port, device, index, key):
        if port:
            return 0
        if device == 2 and key < len(self.mouse):
            value = self.mouse[key]
            if key < 2:
                self.mouse[key] = 0
            return value
        if device == 3:
            return int(key in self.held)
        return 0

    def one_audio(self, a, b):
        if self.audio_sink:
            self.deliver(struct.pack("<hh", a, b))
        self.samples += 1

    def deliver(self, pcm):
        try:
            self.audio_sink(self.frames, pcm)
        except Exception as e:  # noqa: BLE001 - Propagar el fallo al salir de la llamada C.
            self.errors.append(("audio", e))

    def audio(self, p, n):
        if self.audio_sink and p and n:
            self.deliver(C.string_at(p, n * 4))
        self.samples += n
        return n

    def present(self, p, w, h, pitch):
        if not p or not w or not h:
            return
        self.presented += 1
        if self.video_on:
            self.screen = (w, h, pitch, self.form, C.string_at(p, h * pitch))

    def rgb(self):
        from PIL import Image

        w, h, pitch, fmt, data = self.screen
        if fmt != 1:
            raise RuntimeError(("Formato de píxel sin implementar", fmt))
        return Image.frombytes("RGB", (w, h), data, "raw", "BGRX", pitch, 1)

    def step(self, n=1):
        for i in range(n):
            self.frame()
            self.resume = False
            self.frames += 1
            if self.errors:
                raise RuntimeError(self.errors)
            if self.exited:
                raise EOFError(self.frames)

    def key(self, value, down):
        k = ord(value) if isinstance(value, str) else value
        (self.held.add if down else self.held.discard)(k)
        if self.key_cb:
            self.key_cb(down, k, k if 32 <= k < 127 else 0, 0)

    def snapshot(self):
        self.resume = True
        n = self.save_size()
        if not 0 < n < 512 * 1024 * 1024:
            raise RuntimeError(("Tamaño de estado", n))
        data = C.create_string_buffer(n)
        if not self.save(data, n):
            raise RuntimeError("Fallo al guardar instantánea")
        return data.raw

    def restore(self, data):
        self.resume = True
        if not self.load(data, len(data)):
            raise RuntimeError("Fallo al restaurar instantánea")

    def close(self):
        if self.closed:
            return
        self.closed = True
        try:
            # La serialización detiene el hilo DOS hasta el siguiente retro_run.
            if self.resume and not self.exited:
                self.audio_sink = None
                self.frame()
            self.unload()
            self.deinit()
        finally:
            self.temp.cleanup()
