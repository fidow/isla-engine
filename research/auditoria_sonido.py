"""Mide la cola, solapamientos y nivel de los efectos de la copia local VGA."""
from collections import Counter, defaultdict
from ctypes import CDLL, POINTER, c_int, c_int16, c_uint32
from math import log10
from pathlib import Path
from struct import pack
import argparse
import csv
import json
import subprocess
import sys

import numpy as np
from unicorn import UC_HOOK_CODE, UC_HOOK_INSN
from unicorn.x86_const import (UC_X86_INS_OUT, UC_X86_REG_AX, UC_X86_REG_DS, UC_X86_REG_IP,
                               UC_X86_REG_SP)
from audio_ad import BASE, numbers
from mezcla_ad import Driver
from reloj_mirador import DS, ROOT, require
from tiempos_final import Clock
from vuelo_gaviota import Flight

RATE = 44100
STEP = RATE // 30
PIT = 1193182
DIV = 2521
CARD = 0x7730 + 2 * 48
IDS = frozenset(numbers())


class Queue(Driver):
    """Llama a la cola y al despachador del EXE en vez de inyectar voces."""
    def __init__(self):
        super().__init__()
        self.cpu.hook_add(UC_HOOK_INSN, self.out, None, 1, 0, UC_X86_INS_OUT)
        self.cpu.hook_add(UC_HOOK_CODE, self.on_start, begin=0x17124, end=0x17124)

    def on_start(self, cpu, *_):
        pos = 0x30004 + cpu.reg_read(UC_X86_REG_SP)
        self.played.append((self.step, int.from_bytes(cpu.mem_read(pos, 2), "little")))

    def out(self, cpu, port, size, value, *_):
        if port == 0x388:
            self.reg = value
        elif port == 0x389:
            require(self.reg is not None, "registro sin índice")
            self.writes.append((self.sample, self.reg, value))
            self.reg = None

    def reset(self):
        super().reset()
        self.reg = None
        self.step = self.irq_count = self.sample = 0
        self.played, self.writes = [], []
        self.cpu.mem_write(DS + 0x2286, pack("<H", 3))
        self.cpu.mem_write(DS + 0x729e, bytes(1))
        self.cpu.reg_write(UC_X86_REG_DS, BASE // 16)
        self.run(0x129f9, 0x12a11)
        self.cpu.reg_write(UC_X86_REG_DS, DS // 16)
        require(self.writes == [(0, 1, 0), (0, 189, 0), (0, 8, 0), (0, 1, 32)],
                ("inicio AD", self.writes))

    def order(self, number):
        if number > 0:
            self.run(0x174b4, 0x174da, number)
        else:
            self.run(0x171e2, 0x17253, -number)
            self.played.append((self.step, number))

    def flush(self):
        self.run(0x174dc, 0x17508)
        require(self.cpu.mem_read(DS + 0x729e, 1) == b"\0", "cola sin vaciar")

    def voices(self):
        return tuple(sorted(self.active()))

    def cycle(self, commands):
        for number in commands:
            require(number in IDS or -number in IDS, ("efecto", number))
            self.order(number)
        self.flush()
        before = self.voices()
        self.step += 1
        end = self.step * STEP
        while self.irq_count < end * PIT // (DIV * RATE):
            self.irq_count += 1
            self.sample = (self.irq_count * DIV * RATE + PIT - 1) // PIT
            self.irq()
        self.sample = end
        return before, self.voices()


def x86_orders(c, tick):
    """Registra las llamadas en la frontera de carga de recursos, en una VM aislada."""
    orders = []

    def observe(cpu, address, *_):
        number = c.word(cpu.reg_read(UC_X86_REG_SP) + 4)
        orders.append((tick() * 3, number if address == 0x8148 else -number))

    for address in (0x8148, 0x171e2):
        c.cpu.mem_write(address, b"\xcb")
        c.cpu.hook_add(UC_HOOK_CODE, observe, begin=address, end=address)
    return orders


def variables(c):
    c.cpu.mem_write(DS + 0x544c, pack("<I", 0xa943de35))
    c.cpu.mem_write(DS + 0x5564, pack("<I", 0x37a9ed27))
    c.cpu.mem_write(DS + CARD, pack("<H", 3))


def pour(first):
    c = Clock()
    variables(c)
    c.add(41, 201, first)
    c.add(41, 215, 3 - first)
    orders = x86_orders(c, lambda: c.time)

    def visit(number, pc, _):
        if number == 215:
            if pc == 5:
                c.jump(9)
            if pc == 0x16:
                c.jump(8191)

    c.on_instruction = visit
    c.cpu.mem_write(0x42000 + 8191, b"\x80")
    for _ in range(12):
        c.step()
    return orders


class Kitchen(Flight):
    """LS 201 y 202 con pescado. Hereda la marcha DOS de la gaviota."""
    def __init__(self, jump):
        super().__init__(jump)
        variables(self)
        self.orders = x86_orders(self, lambda: self.tick)
        self.load("LS_0201")
        self.load("LS_0202")
        self.scripts[156] = self.records[90, 'SC_0156'][2][6:]
        # La restauración del tablero a partir de LS 202:001A conserva congelada
        # la ranura de SC 156 hasta que LS 202:005C retorna por SC 19.
        for slot, n, pc, status in ((1, 202, 0x1a, 2), (2, 156, 5, 130), (5, 201, 0, 2)):
            self.w(0x60ca + 2 * slot, n)
            self.w(0x6002 + 4 * slot, pc)
            self.w(0x6004 + 4 * slot, 0)
            self.cpu.mem_write(DS + 0x6052 + slot, bytes([status]))
            self.cpu.mem_write(DS + 0x60b6 + slot, b"\2")
            self.cpu.mem_write(DS + 0x6066 + 4 * slot, bytes(4))

    def dispatch(self, cpu, *args):
        slot = cpu.mem_read(DS + 0x6000, 1)[0]
        n = self.word(0x60ca + 2 * slot)
        pc = self.word(0x6f5a) - 1
        if n == 206 and pc == 0x8b:
            self.done = True
            return  # stopObjectCode deja ejecutar todavía la ranura 5.
        if n in (156, 201) or (n in (202, 212) and self.scripts[n][pc] == 0x1c):
            self.events.append((self.tick, n, pc))
            return
        if n == 202 and pc in (0x1c, 0x49, 0x4e, 0x55, 0x5c):
            if pc == 0x5c:
                self.cpu.mem_write(DS + 0x6052 + 2, b"\2")
            self.w(0x6f5a, self.next[n][pc])
            cpu.reg_write(UC_X86_REG_IP, 0x652a)
            return
        super().dispatch(cpu, *args)


def flight(jump):
    c = Kitchen(jump)
    while not c.done:
        require(c.tick < 120, c.events[-8:])
        c.next_state()
    return c.tick * 3 + 1, c.orders


def render_effects(library, writes, frames, buffered=False):
    """Convierte únicamente puertos de efectos en el laboratorio OPL."""
    data = np.ascontiguousarray(writes, dtype=np.uint32)
    output = np.empty((frames, 2), dtype=np.int16)
    render = library.measure_effects_clocked if buffered else library.measure_effects
    render.restype = c_int
    render.argtypes = [POINTER(c_uint32), c_uint32, c_uint32, POINTER(c_int16)]
    require(not render(data.ctypes.data_as(POINTER(c_uint32)), len(writes),
                       frames, output.ctypes.data_as(POINTER(c_int16))), "OPL")
    return output.astype(float) / 32768


def reference_audio(library, writes, steps, buffered=False):
    stereo = render_effects(library, writes, steps * STEP, buffered)
    return np.sqrt(np.mean(stereo.reshape(-1, 147, 2) ** 2, axis=(1, 2)))


def pulse_shape(library):
    # Tono de calibración aislado sin envolvente de caída ni modulación
    # audible. Las dos mitades de la forma 3 deben tener el mismo periodo.
    writes = [(0,r,v) for r,v in [
        (1,32), (0x20,33), (0x23,33), (0x40,63), (0x43,0),
        (0x60,240), (0x63,240), (0x80,0), (0x83,0), (0xe3,3),
        (0xc0,1), (0xa0,0), (0xb0,0x26)]]
    wave = render_effects(library, writes, RATE)[:, 0]
    spectrum = np.abs(np.fft.rfft(wave - np.mean(wave)))
    fundamental = 512 * 49716 / (2**19)
    dominant = int(np.argmax(spectrum))
    flat = np.mean(abs(wave)<0.02*np.max(abs(wave)))
    require(abs(2 * fundamental - dominant) <= 1 and 0.48 <= flat <= 0.53, ("forma 3",dominant,flat))
    return dict(hz=fundamental, dominant=dominant, quiet=round(float(flat),4))


def summarize(bins):
    peak = float(np.max(bins))
    require(peak > 0.0003, ("sin nivel medible", peak))
    active = np.nonzero(bins > max(0.0003, peak * 0.01))[0]
    return {"first": int(active[0]), "last": int(active[-1]),
            "rms_db": round(10 * log10(np.mean(bins ** 2)), 3),
            "peak_bin_db": round(20 * log10(peak), 3)}


def native(binary, mode, commands=""):
    text = subprocess.check_output([binary, mode], input=commands, text=True)
    data = np.loadtxt(text.splitlines(), ndmin=2)
    require(data.shape[1] == 20 and np.isfinite(data).all(), "sonda nativa")
    return data


def run_case(driver, steps, orders):
    timeline = defaultdict(list)
    for t, n in orders:
        require(0 <= t < steps, ("instante", t, n))
        timeline[t].append(n)
    driver.reset()
    voices = []
    last = max(timeline, default=-1)
    for t in range(steps):
        voices.append(driver.cycle(timeline[t]))
        if t >= last and not driver.active():
            # Sin voces ni más peticiones, el chip conserva las posibles
            # colas pero el programa ya no emite más escrituras de efecto.
            voices.extend([((), ())] * (steps - len(voices)))
            break
    return voices, driver.played, driver.writes


def check_case(library, name, reference, data):
    voices, played, writes = reference
    require(len(data) == len(voices), (name, "longitud"))
    for t, (expected, row) in enumerate(zip(voices, data)):
        got = tuple(tuple(sorted(int(v) for v in group if v))
                    for group in (row[:3], row[3:6]))
        require(got == expected, (name, t, expected, got))
    a = reference_audio(library, writes, len(data))
    clocked = reference_audio(library, writes, len(data), buffered=True)
    b = data[:, 10:].reshape(-1)
    return {"name": name, "steps": len(voices), "orders": len(played),
            "writes": len(writes), "opl": summarize(a), "isla": summarize(b),
            "correlation": round(float(np.corrcoef(a, b)[0, 1]), 5),
            "buffered": summarize(clocked),
            "buffered_correlation": round(float(np.corrcoef(clocked, b)[0, 1]), 5)}


def effects(binary, opl, driver):
    cases = {}
    loops = {4, 15, 26, 27, 30, 32, 36, 48, 66}
    for number in sorted(IDS):
        steps = 75 if number in loops else 360
        orders = [(0, number)]
        if number in loops:
            orders.append((60, -number))
        if number == 47:
            orders.append((45, -47))
        cases[str(number)] = run_case(driver, steps, orders)
        require(not driver.active(), ("sigue activo", number))
    for slot in (1, 2):
        orders = pour(slot)
        expected = [(0, 67)] if slot == 1 else []
        expected += [(0, 48), (33, -48), (33, 67)]
        require(orders == expected, ("vertido", slot, orders))
        case = cases[f"pour{slot}"] = run_case(driver, 60, orders)
        require(case[0][0][0] == ((48, 67) if slot == 1 else (48,)), "inicio")
        require(case[0][3][0] == (48,) and case[0][33][0] == (67,), "solape")
    requests = []
    for voices, played, _ in cases.values():
        requests.append(f"{len(voices)} {len(played)}")
        requests.extend(f"{t} {n}" for t, n in played)
    data = native(binary, "--effects", "\n".join(requests) + "\n")
    for name, case in cases.items():
        steps = len(case[0])
        yield check_case(opl, name, case, data[:steps])
        data = data[steps:]
    require(not len(data), "sobran muestras")
    data = native(binary, "--kitchen")
    for jump in range(5):
        steps, orders = flight(jump)
        case = run_case(driver, steps, orders)
        yield check_case(opl, f"flight{jump}", case, data[:steps])
        data = data[steps:]
    require(not len(data), "sobran pasos")


def drivers():
    d = Queue()
    selected, starts = [], []
    answers = {}
    def detect(cpu, address, *_):
        cpu.reg_write(UC_X86_REG_AX, answers[address])
    for address in (0xed14, 0x124ba, 0x136b4):
        d.cpu.mem_write(address, b'\xcb')
        d.cpu.hook_add(UC_HOOK_CODE, detect, begin=address, end=address)
    for probes in range(8):
        d.reset()
        d.cpu.mem_write(DS + 0x5cc0, b"\xff\xff")
        # No se prueban dispositivos físicos. Las tres detecciones devuelven
        # respuestas controladas, la decisión la toma el despachador real.
        for bit, address in enumerate((0xed14, 0x124ba, 0x136b4)):
            answers[address] = (probes >> bit) & 1
        d.run(0x1735a, 0x1739c)
        card = d.cpu.mem_read(DS + 0x2286, 1)[0]
        require(card == probes.bit_length(), ("detección", probes, card))
        selected.append(card)
    for card, address in enumerate((0x1191b, 0x11922, 0x1213c, 0x12afd, 0x139c9)):
        d.reset()
        d.cpu.mem_write(DS + 0x1cfa, b"\0\0")
        d.cpu.mem_write(DS + 0x5cc0, pack("<H", card))
        d.run(0x1735a, 0x1739c)
        require(d.cpu.mem_read(DS + 0x2286, 1)[0] == card, ("fijada", card))
        d.order(67)
        d.run(0x174dc, address)
        arg = int.from_bytes(d.cpu.mem_read(0x30004 + d.cpu.reg_read(UC_X86_REG_SP), 2), "little")
        require(arg == 4 * 67, ("entrada", card, arg))
        starts.append(hex(address))
    return {"automatic": selected, "forced": starts}


def queue_cases():
    d = Queue()
    for orders, expected in (
            ([67, 70], [70, 67]),
            ([70, 67], [67, 70]),
            ([67, 48, 67, -67], [-67, 48]),
            ([67, 67, -67, 67], [-67, 67]),
            (list(range(1, 13)), list(range(10, 0, -1)))):
        d.reset()
        for n in orders:
            d.order(n)
        d.flush()
        require([n for _, n in d.played] == expected, ("cola", orders, d.played))


def overlapping_orders():
    """Órdenes con partitura sin convertir sus registros en señal."""
    d = Queue()
    count = 0
    for theme, effects in ((101, (67, 69, 70)), (103, (2,)),
                           (117, (17, 18, 19, 20)),
                           (118, (17, 18, 19, 20)), (115, (28,))):
        d.load_score(theme)
        for fx in effects:
            for commands in ((theme, fx), (fx, theme)):
                d.reset()
                for n in commands:
                    d.order(n)
                d.flush()
                require(d.music() and not d.active(), ("prioridad musical", commands))
                d.order(fx)
                d.flush()
                require(d.music() and not d.active(), ("efecto diferido", fx))
                d.order(-theme)
                d.flush()
                require(not d.music() and not d.active(), ("efecto retenido", fx))
                d.order(fx)
                d.flush()
                require(d.active() == {fx}, ("efecto posterior", fx))
                count += 1
    return count


def theme_map(card):
    c = Clock()
    c.add(10, 1, 1, 9)
    c.write(CARD, card)
    def visit(number, pc, _):
        if pc == 0x15:
            c.jump(0x41c)
        if pc == 0x4e4:
            c.jump(8191)
    c.on_instruction = visit
    c.cpu.mem_write(0x40000 + 8191, b"\x80")
    c.step()
    recorded = {i: c.word(0x7730 + 2*i) for i in [75,76,77,78,*range(81,90),*range(92,98)]}
    return c.word(CARD), recorded


def theme_order(c, room, block, start, end):
    c.write(0x6002+4,start)
    c.write(0x6004+4,0)
    c.byte(0x6052+1, 2)
    c.byte(0x60b6+1,2)
    code = c.records[room, block][2]
    base = {"LS": 7, "SC": 6, "OC": 0, "EN": 6, "EX": 6}[block[:2]]
    c.cpu.mem_write(0x40000,code[base:])
    c.cpu.mem_write(0x40000 + 8191,b"\x80")
    c.events = []
    def visit(number,pc,_):
        if room == 28 and block == "EN" and pc in (0x31, 0x3b, 0x94):
            # La rama de tres pruebas y el regreso solo cambian objetos o actores.
            c.jump(0x34 if pc == 0x31 else 0x91)
        elif room == 34 and block == "EN" and pc == 0x46:
            c.jump(0x49)  # LS 203 solo se invoca en la visita anterior a la boda.
        elif pc == end:
            c.jump(8191)
    c.on_instruction=visit
    c.step()
    return c.events


def theme_cases():
    themes = json.loads((ROOT / "research/temas.json").read_text(encoding="utf-8"))
    hints = {28: 75, 78: 78, 58: 86, 85: 93, 12: 95, 65: 94,
             2: 95, 3: 95, 4: 95, 5: 95, 6: 95}
    c = Clock()
    c.add(14, 105, 1)
    results = x86_orders(c, lambda: 0)
    count = Counter()
    for card in range(5):
        normalized, values = theme_map(card)
        require(normalized == (3 if card == 2 else card), ("selección", card))
        c.write(CARD, normalized)
        for key, initial in themes["variables"].items():
            value = initial + 50 * (card == 4)
            require(values[int(key)] == value, ("partitura", key, values))
            c.write(0x7730 + 2 * int(key), value)
            count["variables"] += 1
        for row in themes["llamadas"]:
            room, block = row["sala"], row["bloque"]
            pc = int(row["posicion"], 16)
            start = row["accion"] == "startSound"
            sound = values.get(row["variable"], row["partitura"])
            request = sound if start else -sound
            branch = start and block == "EN" and room in hints
            for flag in ((0, 1, 128, 129) if branch else (0,)):
                results.clear()
                selected = values[hints[room]] if branch else sound
                c.cpu.mem_write(DS + 0x5b18, bytes(200))
                c.byte(0x5b18 + selected, flag)
                theme_order(c, room, block, pc - (10 if branch else 0), pc + (3 if row['variable'] else 2))
                expected = [] if flag & 1 else [(0, request)]
                require(results == expected, (room, block, pc, expected, results))
                count["condicional" if branch else "directa"] += 1
    require(count == {'variables': 95, 'directa': 310, 'condicional': 220}, count)
    return dict(count)


def guards():
    """Filtros previos a isSoundRunning en EN 28 y EN 58."""
    c = Clock()
    c.add(14, 105, 1)
    results = x86_orders(c, lambda: 0)
    count = Counter()
    for card in range(5):
        normalized, values = theme_map(card)
        c.write(CARD, normalized)
        for k, v in values.items():
            c.write(0x7730 + 2*k, v)
        for flag in (0, 1, 128, 129):
            c.byte(0x5b18 + values[75], flag)
            for returned in (False, True):
                c.byte(0x4d44 + 453 // 8, int(returned) << (453 % 8))
                for trials in range(4):
                    c.write(0x7730 + 2 * 195, trials)
                    results.clear()
                    theme_order(c, 28, "EN", 0x2c, 0x91)
                    allowed = not returned and trials < 3 and normalized >= 3 and not flag & 1
                    expected = [(0, values[75])] if allowed else []
                    require(results == expected, ("bar", card, returned, trials, flag, results))
                    count["bar"] += 1
            c.byte(0x5b18 + values[86], flag)
            for status in (0, 129, 130):
                c.write(0x60ca + 4, 64)
                c.byte(0x6052 + 2, status)
                c.byte(0x60b6 + 2, 2)
                results.clear()
                theme_order(c, 58, "EN", 0x3b, 0x51)
                expected = [] if status or flag & 1 else [(0, values[86])]
                require(results == expected, ("bosque", card, status, flag, results))
                count["forest"] += 1
            c.byte(0x6052 + 2, 0)
    return dict(count)


def high_street():
    c = Clock()
    c.add(14, 105, 1)
    variables(c)
    c.write(0x7730 + 2 * 78, 103)
    results = x86_orders(c, lambda: 0)
    bit = lambda n: c.cpu.mem_read(DS + 0x4d44 + n // 8, 1)[0] & (1 << (n % 8))
    c.byte(0x4d44 + 453 // 8, 0)
    for busy in (0, 1):
        c.byte(0x4d44 + 481 // 8, busy << (481 % 8))
        theme_order(c, 34, "EN", 0x3c, 0x4f)
        require(not results and not bit(453), "calle alta anterior")
    theme_order(c, 70, "SC_0128", 0x2f, 0x34)
    require(bit(453), "regreso a Mêlée")
    for busy in (0, 1):
        results.clear()
        c.byte(0x4d44 + 481 // 8, busy << (481 % 8))
        theme_order(c, 34, "EN", 0x3c, 0x4f)
        require(results == [(0, 103)], "calle alta al volver")
    results.clear()
    c.byte(0x5b18 + 103, 1)
    theme_order(c, 78, "EN", 0x44, 0x51)
    require(not results, "la iglesia conserva el tema")
    c.byte(0x5b18 + 103, 0)
    theme_order(c, 78, "EN", 0x44, 0x51)
    require(results == [(0, 103)], "la iglesia inicia el tema")


def csv_signals(rows):
    out = csv.writer(sys.stdout, lineterminator="\n")
    fields = ("first", "last", "rms_db", "peak_bin_db")
    out.writerow(["name", "steps", "orders", "writes",
                  *("opl_" + k for k in fields), *("isla_" + k for k in fields),
                  "correlation", *("buffered_" + k for k in fields), "buffered_correlation"])
    for row in rows:
        out.writerow([row["name"], row["steps"], row["orders"], row["writes"],
                      *(row["opl"][k] for k in fields),
                      *(row["isla"][k] for k in fields), row["correlation"],
                      *(row["buffered"][k] for k in fields), row["buffered_correlation"]])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--probe", type=Path, help="ejecutable de auditoria_sonido.cpp")
    parser.add_argument("--opl", type=Path, help="biblioteca de auditoria_opl.c")
    parser.add_argument("--csv", action="store_true", help="solo medidas por señal")
    args = parser.parse_args()
    if args.csv and not args.probe:
        parser.error("--csv exige --probe y --opl")
    if bool(args.probe) != bool(args.opl):
        parser.error("--probe y --opl van juntos")
    queue_cases()
    high_street()
    result = {"drivers": drivers(), "commands": theme_cases(), "high_street": 6,
              "guards": guards(), "mixed": overlapping_orders()}
    if args.probe:
        opl = CDLL(str(args.opl.resolve()))
        result["shape3"] = pulse_shape(opl)
        rows = list(effects(args.probe, opl, Queue()))
        result["signals"] = rows
        result["checks"] = {
            "cases": len(rows),
            "steps": sum(r["steps"] for r in rows),
            "orders": sum(r["orders"] for r in rows),
            "writes": sum(r["writes"] for r in rows),
        }
    if args.csv:
        csv_signals(result["signals"])
    else:
        print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
