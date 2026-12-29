"""Control de la copia local en ejecución. La memoria DOS solo se lee.

Todas las acciones de la ruta usan el teclado o el ratón del núcleo.
Las instantáneas de la máquina sirven para depurar, no acreditan el
funcionamiento de Guardar y Cargar dentro del juego.
"""

import ctypes as C
import hashlib
import json
import struct
import zlib
from pathlib import Path

if __package__:
    from .analizar import unpack
    from .retro_vga import Run
else:
    from analizar import unpack
    from retro_vga import Run

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build/partidas"
CORE = ROOT / "build/dosbox_pure_libretro.dll"
DIGEST = "eb582df47d5e3338764b3f87a169968c6b9198e6580a9e694f1732061cd5a09e"
CFG = {"cycles": "2750", "machine": "svga"}


class Partida:
    """Una instancia por proceso, con directorio de juego temporal propio."""

    def __init__(self, core=CORE, files=ROOT / "MONKEY", out=OUT, digest=DIGEST, config=None):
        self.out = Path(out).resolve()
        src = Path(files).resolve()
        if self.out == src or src in self.out.parents:
            raise ValueError("La salida debe estar fuera del original")
        self.image, _ = unpack((src / "MONKEY.EXE").read_bytes())
        self.signature = self.image[0xE64 : 0xE64 + 23]
        self.ds = None
        self.ram = None
        self.base = None
        self.observers = []
        self.events = []
        self.config = dict(CFG, **(config or {}))
        self.digest = hashlib.sha256(Path(core).read_bytes()).hexdigest()
        if self.digest != digest:
            raise ValueError(f"SHA-256 del núcleo distinto al previsto: {self.digest}")
        self.disks = {
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(src.iterdir())
            if p.suffix.upper() in (".LFL", ".LEC", ".EXE")
        }
        self.a = Run(core, self.out, src, self.config)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.a.close()

    def locate(self):
        for _, start, size, ptr in self.a.maps:
            if start or not ptr or size < 0x30000:
                continue
            mem = C.string_at(ptr, min(size, 0xA0000))
            i = mem.find(self.signature)
            base = i - 0xE64
            if (
                256 <= base <= len(mem) - 0x297B0
                and mem[base - 256 : base - 254] == b"\xcd "
                and mem.count(self.signature) == 1
            ):
                self.ram = ptr
                self.base = base
                self.ds = ptr + base + 0x197B0
                return
        raise RuntimeError("No se localizó el ejecutable en la memoria convencional")

    def check(self):
        if not self.ds or not any(
            addr == self.ram and not start and size >= self.base + 0x297B0
            for _, start, size, addr in self.a.maps
        ):
            self.locate()

    def read(self, offset=0, length=65536):
        if offset < 0 or length < 0 or offset + length > 65536:
            raise IndexError((offset, length))
        self.check()
        return C.string_at(self.ds + offset, length)

    def b(self, i):
        return self.read(i, 1)[0]

    def w(self, i):
        return int.from_bytes(self.read(i, 2), "little")

    def d(self, i):
        return int.from_bytes(self.read(i, 4), "little")

    def var(self, k):
        return self.w(0x7730 + 2 * k)

    def bit(self, k):
        return (self.b(0x4D44 + k // 8) >> (k % 8)) & 1

    @property
    def frame(self):
        return self.a.frames

    @property
    def room(self):
        return self.var(4)

    @property
    def lf(self):
        return self.b(0x4F78)

    @property
    def camera(self):
        return self.w(0x394A) * 8

    @property
    def mouse(self):
        return (self.w(0x3D74), self.w(0x3EAA))

    @property
    def control(self):
        return self.b(0x3235), self.b(0x4E06)

    @property
    def hero(self):
        return self.w(0x3D1C), self.w(0x3D90)

    @property
    def speech(self):
        return (
            self.read(0x2FD2, 255).partition(b"\0")[0].decode("cp850").replace("\r", " ")
            if self.var(3)
            else ""
        )

    @property
    def inventory(self):
        """Identificadores en las seis filas visibles, no toda la mochila."""
        return [v for v in struct.unpack("<6H", self.read(0x7730 + 2 * 134, 12)) if v]

    @property
    def rng(self):
        return self.d(0x544C), self.d(0x5564)

    def owned(self):
        """Bolsa completa en orden de adquisición, incluidos duplicados."""
        who = self.var(1)
        directory = struct.unpack("<80H", self.read(0x34C4, 160))
        return [v for v in directory if v and self.b(0x456A + v) & 15 == who]

    def slots(self):
        v = self.read(0x6000, 0x100)
        return [
            [
                i,
                v[0x52 + i],
                v[0xB6 + i],
                struct.unpack_from("<H", v, 0xCA + 2 * i)[0],
                struct.unpack_from("<I", v, 2 + 4 * i)[0],
            ]
            for i in range(20)
            if v[0x52 + i]
        ]

    def actor(self, i):
        if not 1 <= i <= 12:
            raise IndexError(i)
        return {
            "x": self.w(0x3D1A + 2 * i),
            "y": self.w(0x3D8E + 2 * i),
            "face": self.b(0x4E24 + i),
            "room": self.b(0x5BE7 + i),
            "suit": self.b(0x3D34 + i),
            "box": self.b(0x4F54 + i),
            "moving": self.b(0x4DCE + i),
            "pose": self.b(0x7672 + i),
        }

    def status(self):
        return {
            "frame": self.frame,
            "samples": self.a.samples,
            "room": self.room,
            "lf": self.lf,
            "camera": self.camera,
            "hero": self.actor(1),
            "control": self.control,
            "mouse": self.mouse,
            "dialogue": self.speech,
            "delay": self.w(0x5978),
            "rng": self.rng,
            "slots": self.slots(),
            "verb": self.var(107),
            "object": self.var(108),
            "inventory": self.inventory,
        }

    def step(self, n=1):
        if n < 0:
            raise ValueError(n)
        if not self.observers:
            self.a.step(n)
        else:
            for _ in range(n):
                self.a.step()
                for obs in self.observers:
                    obs(self)
        return self

    def wait(self, condition, limit=1200, delta=1):
        deadline = self.frame + limit
        if delta < 1:
            raise ValueError(delta)
        while not condition():
            if self.frame >= deadline:
                raise TimeoutError(self.status())
            self.step(min(deadline - self.frame, delta))
        return self

    def event(self, kind, **args):
        self.events.append(dict(frame=self.frame, samples=self.a.samples, type=kind, **args))

    def key(self, value, after=9, hold=3):
        self.event("key", key=value, hold=hold)
        self.a.key(value, True)
        try:
            self.step(hold)
        finally:
            self.a.key(value, False)
        return self.step(after)

    def start(self, fast=False):
        if self.frame:
            raise ValueError("El núcleo ya ha arrancado")
        self.step(720)
        self.locate()
        # Tiempos de entrada fijos de esta copia en el perfil de referencia.
        for f, k in [(890, 13), (1203, 13), (1306, "0"), (1321, "0"), (1336, "0"), (1351, "0")]:
            self.step(f - self.frame).key(k, after=0)
        if fast:
            for f in (1468, 1671, 1874, 2077):
                self.step(f - self.frame).key(27, after=0)
        return self

    def dock(self, fast=False):
        self.start(fast)
        self.wait(
            lambda: (
                self.room == 33 and self.control == (1, 1) and self.hero[0] > 300 and self.camera == 184
            ),
            30000,
            2,
        )
        return self.step(50)

    def move(self, x, y):
        if not (0 <= x < 320 and 0 <= y < 200):
            raise ValueError((x, y))
        for _ in range(5):
            mx, my = self.mouse
            if (mx, my) == (x, y):
                return self
            dx, dy = 2 * (x - mx), 2 * (y - my)
            self.event("move", x=x, y=y, dx=dx, dy=dy)
            self.a.mouse[:2] = [dx, dy]
            self.step(5)
        if self.mouse != (x, y):
            raise RuntimeError(("Cursor", x, y, self.mouse, self.status()))
        return self

    def click(self, x, y, right=False, after=9, hold=6):
        self.move(x, y)
        self.event(
            "click", x=x, y=y, world_x=x + self.camera, button="right" if right else "left", hold=hold
        )
        bu = 3 if right else 2
        self.a.mouse[bu] = 1
        try:
            self.step(hold)
        finally:
            self.a.mouse[bu] = 0
        return self.step(after)

    def world(self, x, y, *args, **kwargs):
        return self.click(x - self.camera, y, *args, **kwargs)

    def path(self, name):
        dest = (self.out / name).resolve()
        if self.out not in dest.parents:
            raise ValueError(name)
        dest.parent.mkdir(parents=True, exist_ok=True)
        return dest

    def capture(self, name):
        self.a.rgb().save(self.path(name + ".png"))
        return self

    def dump(self, name):
        self.path(name + ".ds").write_bytes(self.read())
        self.path(name + ".json").write_text(
            json.dumps(self.status(), ensure_ascii=False), encoding="utf-8"
        )
        return self.capture(name)

    def snapshot(self, name):
        blob = self.a.snapshot()
        meta = {
            "core": self.digest,
            "config": self.config,
            "disks": self.disks,
            "sha256": hashlib.sha256(blob).hexdigest(),
            "frame": self.frame,
            "samples": self.a.samples,
            "events": self.events,
        }
        self.path(name + ".estado").write_bytes(
            json.dumps(meta, sort_keys=True).encode() + b"\n" + zlib.compress(blob, 1)
        )
        return self

    def restore(self, name):
        hdr, _, data = self.path(name + ".estado").read_bytes().partition(b"\n")
        meta = json.loads(hdr)
        if meta["core"] != self.digest or meta["disks"] != self.disks or meta["config"] != self.config:
            raise ValueError("La instantánea pertenece a otra configuración")
        blob = zlib.decompress(data)
        if hashlib.sha256(blob).hexdigest() != meta["sha256"]:
            raise ValueError("Instantánea dañada")
        if self.frame < 720:
            self.a.step(720 - self.frame)
        self.a.restore(blob)
        self.a.frames = meta["frame"]
        self.a.samples = meta["samples"]
        self.events = meta["events"]
        self.locate()
        return self.step()
