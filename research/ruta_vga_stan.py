"""Entradas VGA de la primera visita a Stan, el pagaré y la compra del barco.

Cada función arranca en el mapa y solo avanza mediante clics o teclado.
La compra acaba en el muelle, antes de responder a la tripulación.
"""
if __package__:
    from .ruta_vga_otis import sala
    from .ruta_vga_pagare import pagare
else:
    from ruta_vga_otis import sala
    from ruta_vga_pagare import pagare


def _menú(g):
    g.wait(lambda: g.room == 59 and g.control[1] and g.var(32) == 14
           and not g.var(3) and any(g.bit(384+i) for i in range(6)), 19000, 7)
    g.step(75)


def _astillero(g):
    sala(g, 85)
    g.click(204, 142, after=1560)
    _menú(g)


def _decir(g, opción):
    g.key(str(opción), after=205)
    _menú(g)


def _salir(g, opción):
    g.key(str(opción), after=205)
    g.wait(lambda: g.room == 85 and g.control == (1, 1), 19000, 7).step(120)


def _comprobar(g, condición, descripción):
    if not condición:
        raise AssertionError((descripción, g.status()))


def consulta(g, marca):
    _astillero(g)
    marca('stan_primera_visita')
    _decir(g, 3)  # Barco barato.
    marca('stan_medio_de_pago')
    _decir(g, 2)  # Pedir crédito.
    _decir(g, 4)  # Reconsiderar el barco.
    _salir(g, 5)
    _comprobar(g, g.var(277) == 1 and 683 in g.inventory and 800 in g.inventory,
               'Tarjeta y brújula')
    marca('fin_consulta')


def compra(g, marca):
    _comprobar(g, 411 in g.inventory, 'Pagaré')
    saldo = g.var(194)
    _astillero(g)
    _decir(g, 3)
    _decir(g, 4)
    marca('stan_negociar')
    _decir(g, 1)
    for i in range(5):
        _decir(g, 2)
        marca('stan_quitar_' + str(i+1))
    _decir(g, 3)
    _decir(g, 3)
    _comprobar(g, g.var(202) == 8200, 'Precio tras retirar cinco extras')
    marca('stan_precio')
    _decir(g, 2)
    marca('stan_ofertas')
    _decir(g, 3)
    _decir(g, 4)
    _salir(g, 2)
    _comprobar(g, g.var(201) == 5200 and g.var(204) == 4000, 'Ofrecer 4000 y salir')
    _comprobar(g, g.var(277) == 2 and g.inventory.count(683) == 2
               and g.inventory.count(800) == 1, 'Dos tarjetas y una brújula')
    marca('stan_dos_tarjetas')
    _astillero(g)
    _decir(g, 2)
    _decir(g, 4)
    _comprobar(g, g.var(204) == 5000 and not g.bit(51), 'Primera oferta de 5000')
    _decir(g, 2)
    marca('stan_oferta_final')
    g.key('4', after=370)
    g.wait(lambda: g.control[1] and not any(s[3] == 56 for s in g.slots()),
           27000, 7).step(120)
    _comprobar(g, g.bit(51) and g.var(194) == saldo and 411 not in g.inventory
               and g.inventory.count(683) == 2 and g.inventory.count(800) == 1,
               'Compra a crédito')
    marca('stan_vendido')
    for _ in range(6):
        if g.room != 59:
            break
        g.click(12, 121, after=750)
    sala(g, 85)
    g.wait(lambda: g.control == (1, 1), 1200, 7).step(120)
    marca('stan_mapa')
    g.click(70, 126, after=1150)
    sala(g, 83)
    marca('fin_stan')


def jugar(g, marca):
    """Desde el mapa con los tres reclutas hasta la bienvenida de Stan."""
    _comprobar(g, all(g.bit(i) for i in (76, 88, 89)), 'Tripulación completa')
    consulta(g, marca)
    pagare(g, marca)
    compra(g, marca)
