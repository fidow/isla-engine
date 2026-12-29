"""Mide los extremos horizontales que se pasan a E4C6 por celda."""
from struct import unpack
from unittest.mock import patch

from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_SP, UC_X86_REG_SS

import contraste_comercio_puente as dibujo


def limites(traje, cara):
    registros = []
    preparar = dibujo.prepare

    def registrar(cpu, direccion, longitud, contexto):
        pila = (cpu.reg_read(UC_X86_REG_SS) << 4) + cpu.reg_read(UC_X86_REG_SP)
        x1, x2 = unpack("<hh", cpu.mem_read(pila + 6, 4))
        registros.append([x1 - 106, x2 - 106])

    def iniciar(*args):
        vm = preparar(*args)
        vm.cpu.hook_add(UC_HOOK_CODE, registrar, begin=0xE4C6, end=0xE4C6)
        return vm

    # El ensayo del duende ya separa un actor de la capa de fondo.
    # Anotar ahora la llamada de redibujado antes del retorno simulado.
    with patch.object(dibujo, "prepare", iniciar):
        _, pixel = next(dibujo.actor_frames(58, traje, 106, 93, cara, [(3, 1)]))
    return registros, len(pixel)


def main():
    for cara in range(4):
        limites_luz, cantidad = limites(114, cara)
        limites_heroe, _ = limites(1, cara)
        esperado = [[-3, 1]] if cara == 0 else [[-1, 3]]
        if limites_luz != esperado or cantidad != 5:
            raise AssertionError((cara, limites_luz, cantidad))
        if limites_heroe != [[-14 if cara == 2 else -10, 10], [-6, 6]]:
            raise AssertionError((cara, limites_heroe))
        print(cara, "Traje 1", limites_heroe, "Traje 114", limites_luz, "Píxeles visibles", cantidad)


if __name__ == "__main__":
    main()
