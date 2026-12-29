"""Entradas por objeto en el mapa de Mêlée y regreso desde el circo."""

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from struct import pack

from unicorn import UC_HOOK_MEM_WRITE
from unicorn.x86_const import UC_X86_REG_IP, UC_X86_REG_BP, UC_X86_REG_SP, UC_X86_REG_DI

from capas_marcha import prepare_costume
from marcha import ROOT, prepare, require


def colocar(obj, previa):
    """Desde el índice de objeto ya resuelto hasta la llamada de cámara de 7C29."""
    vm = prepare(0, 0, previa, 85, 255)
    cpu = vm.cpu
    # EN 0061–0069 desactiva el camino de Carla antes de la colocación.
    for area in (43, 44, 45):
        cpu.mem_write(0x42000 + 1 + 20 * area + 17, b"\x80")
    prepare_costume(vm, 3, previa)
    x, y = obj["approach"]
    for addr, value in ((0x7732, 1), (0x2268, 0), (0x3fc8, x), (0x4054, y)):
        cpu.mem_write(vm.DS + addr, pack("<H", value))
    for addr, value in ((0x6233, 1), (0x2ecf, 1), (0x40df, obj["facing"])):
        cpu.mem_write(vm.DS + addr, bytes([value]))
    cpu.reg_write(UC_X86_REG_BP, 0xf000)
    cpu.reg_write(UC_X86_REG_SP, 0xeff6)
    cpu.mem_write(0x3effa, pack("<hHH", -1, obj["id"], previa))
    cpu.reg_write(UC_X86_REG_DI, 65535)
    # BA5F/BA66 escriben la primera proyección. B9A4/B9AB la vuelven a proyectar.
    escritos = []
    def escritura(cpu, access, addr, size, value, user):
        if addr in (vm.DS + 0x3d1c, vm.DS + 0x3d90):
            escritos.append((cpu.reg_read(UC_X86_REG_IP), value))

    cpu.hook_add(UC_HOOK_MEM_WRITE, escritura, begin=vm.DS + 0x3d1c, end=vm.DS + 0x3d90)
    vm.run(0x7bba, 0x7c29, limit=50000)
    require([ip for ip, _ in escritos] == [0xba5f, 0xba66, 0xb9a4, 0xb9ab], escritos)
    return [v for _, v in escritos[:2]], [vm.read(0x3d1a), vm.read(0x3d8e), cpu.mem_read(vm.DS + 0x4e25, 1)[0],
            cpu.mem_read(vm.DS + 0x4f55, 1)[0]]


def entradas():
    data = json.loads((ROOT / "game/rooms/0085.json").read_bytes())
    # Las salidas del puente y las de duelo reposicionan al actor por guion.
    sources = {865: [(48, 597)], 866: [(58, 668), (61, 719), (64, 727)],
               867: [(52, 623)], 868: [(38, 496)], 870: [(59, 679)], 871: [(43, 593), (43, 595)]}
    result = []
    for door, paths in sources.items():
        for room, action in paths:
            src = next((ROOT / "src/salas").glob(f"*/LE/LF_{room:04}/RO/OC_{action:04}.sc"))
            require(f"loadRoomWithEgo({door},85,-1,-1);" in src.read_text("latin1"), (door, room, action))
        obj = next(o for o in data["objects"] if o["id"] == door)
        positions = [colocar(obj, face) for face in range(4)]
        require(all(p == positions[0] and p[1][2] == (obj["facing"] ^ 1) for p in positions), positions)
        result.append(dict(entrada=door, salidas=paths, destino=obj["approach"],
                           orientacion_objeto=obj["facing"], primera=positions[0][0], xy_dir_caja=positions[0][1]))
    return result

def salida(g, carpeta):
    for marca in ("doblones", "postcirco"):
        shutil.copyfile(carpeta / (marca + ".estado"), g.path(marca + ".estado"))
    g.restore("postcirco")
    objetivo = g.frame - 1
    referencia = json.loads((carpeta / "postcirco.json").read_bytes())
    require(objetivo == referencia["frame"] and g.actor(1) == referencia["hero"], carpeta)
    ordenes = [e for e in g.events if e["type"] == "click"][-2:]
    g.restore("doblones")
    cambios = []
    def seguimiento(g):
        h = g.actor(1)
        estado = [g.room, h["room"], h["x"], h["y"], h["face"], h["box"], h["suit"], h["moving"]]
        if g.room == 85 or h["room"] == 85:
            if not cambios or cambios[-1][1:] != estado:
                cambios.append([g.frame] + estado)

    g.observers.append(seguimiento)
    try:
        g.click(310, 94, after=1020).click(300, 115, after=1000)
        g.step(110)
    finally:
        g.observers.remove(seguimiento)
    # El traje 3 puede instalarse un cuadro antes del posicionamiento por el objeto 867.
    acceso = next((i for i, s in enumerate(cambios) if s[3:5] == [132, 87]), None)
    require(acceso is not None and all(s[1:] == [85, 85, 132, 87, 0, 22, 3, 0]
                                      for s in cambios[acceso:]), (carpeta, cambios))
    require(g.actor(1) == referencia["hero"], (carpeta, g.status()))
    return dict(origen=carpeta.name, semilla_marca=referencia["rng"], cuadro_marca=objetivo,
                clics_marca=[[s["frame"], s["x"], s["y"]] for s in ordenes],
                cambios=cambios, fin=g.frame)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("salida", type=Path)
    parser.add_argument("--motor", type=Path, help="Ejecutable de tests/isla.cpp")
    parser.add_argument("partidas", type=Path, nargs="*")
    opt = parser.parse_args()
    tabla = entradas()
    sesiones = []
    opt.salida.parent.mkdir(parents=True, exist_ok=True)
    if opt.partidas:
        from partida_vga import Partida
        with tempfile.TemporaryDirectory(dir=opt.salida.parent) as tmp:
            with Partida(files=ROOT / "MONKEY", out=Path(tmp)) as g:
                for carpeta in opt.partidas:
                    sesiones.append(salida(g, carpeta))
    result = dict(entradas=tabla, salidas=sesiones)
    if opt.motor:
        datos = subprocess.check_output([opt.motor, "--entradas-melee"], text=True).splitlines()
        nativas = [list(map(int, linea.split())) for linea in datos]
        esperado = [[p["entrada"], d, *p["xy_dir_caja"]] for p in tabla for d in range(4)]
        require(esperado == nativas, ("entradas de Isla", esperado, nativas))
        result["coincidencias_nativas"] = len(nativas)
    opt.salida.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Entradas medidas:", len(tabla), "salidas del circo:", len(sesiones))


if __name__ == "__main__":
    main()
