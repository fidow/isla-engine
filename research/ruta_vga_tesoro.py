"""Entradas originales desde el mapa hasta recuperar el tesoro del bosque."""


def jugar(g, marca):
    def pasar(x, y, destino):
        g.click(x, y)
        g.wait(lambda: g.room in (destino, 49), 2100, 7).step(120)
        if g.room == 49:
            if __package__:
                from .ruta_vga_pueblo import _viajar
            else:
                from ruta_vga_pueblo import _viajar
            _viajar(g, x, y, destino)
        g.wait(lambda: g.room == destino and g.control[1] and not g.actor(1)["moving"], 1000, 7).step(30)
        marca(f"tesoro{destino}")

    initial = g.var(195)
    if g.room != 85 or g.bit(86) or 410 not in g.inventory:
        raise AssertionError(g.status())
    pasar(70, 87, 218)
    pasar(144, 40, 215)
    g.key("p", after=25).click(272, 120, after=585)
    if 670 not in g.inventory:
        raise AssertionError(g.status())
    marca("petalo")
    for salida in [
        (8, 72, 220),
        (308, 72, 213),
        (8, 72, 212),
        (308, 72, 204),
        (144, 40, 211),
        (308, 72, 216),
        (8, 72, 201),
        (152, 40, 64),
    ]:
        pasar(*salida)

    g.click(300, 110, after=550)
    marca("antes_excavar")
    pala = g.inventory.index(410)
    g.click(110, 156, after=29).click(195, 157 + 8 * pala, after=30)
    if (g.var(107), g.var(108)) != (8, 410):
        raise AssertionError(g.status())
    marca("usar_pala")
    g.world(392, 110, after=1280)
    marca("excavando")
    g.wait(lambda: g.bit(86) and g.control[1] and not g.actor(1)["moving"], 20000, 7).step(120)
    if 729 not in g.inventory or g.var(195) != initial + 1:
        raise AssertionError(g.status())
    marca("tesoro")
    for _ in range(5):
        if g.camera <= 90:
            break
        g.click(32, 120, after=445)
    g.world(119, 50)
    g.wait(lambda: g.room == 85 and g.control[1], 1600, 5).step(58)
    marca("atajo_tesoro")
    g.wait(
        lambda: g.room == 85 and g.control == (1, 1) and not any(s[3] == 203 for s in g.slots()), 1500, 3
    ).step(15)
    if g.hero != (72, 86):
        raise AssertionError(g.status())
    marca("fin_tesoro_mapa")
