"""Entradas reproducibles del mirador al circo en la copia VGA completa."""


def jugar(g, marca, rapido=False, *, desde_bar_sin_charla=False):
    """Recorre el primer tramo sin sustituir el estado de ningún guion."""

    def verificar(sala, objetos=None):
        if g.room != sala or (objetos is not None and g.inventory != objetos):
            raise AssertionError((sala, objetos, g.status()))

    if not desde_bar_sin_charla:
        g.dock(rapido)
        verificar(33)
        marca("muelle")
        for n in range(3):
            g.click(305, 138, after=405)
            marca(f"andar{n + 1}")
        g.world(715, 105, True, after=235)
        marca("puerta")
        g.world(715, 105, after=410)
        verificar(28)
        marca("bar")
    else:
        verificar(28)
    g.click(313, 65, after=410)
    marca("barrido")
    g.wait(lambda: g.camera == 320, 900).step(120)
    marca("mesa")

    if not desde_bar_sin_charla:
        g.key("t").click(120, 100, after=225)
        marca("pregunta")
        g.wait(lambda: g.control[1] and not g.var(3), 1800, 6).step(32)
        marca("piratas")
        for i, opcion in enumerate("212355"):
            g.key(opcion, after=114)
            g.wait(lambda: g.control[1] and not g.var(3), 12800, 6).step(32)
            marca(f"pruebas{i + 1}")
        if any(slot[3] == 220 for slot in g.slots()):
            raise AssertionError(g.status())

    g.wait(lambda: g.actor(6)["room"] == 28 and g.actor(6)["x"] < 268, 11000, 5)
    marca("cocinero")
    g.click(284, 92, after=395)
    verificar(41, [])
    marca("cocina")
    for x, y, nombre, objetos in [(80, 100, "carne", [331]), (111, 115, "cacerola", [331, 333])]:
        g.key("p").click(x, y, after=400)
        verificar(41, objetos)
        marca(nombre)
    g.click(211, 90, True, after=400)
    marca("exterior")
    for n in range(3):
        g.click(301, 134)
        g.wait(lambda: g.hero[1] == 133, 340)
        marca(f"salto{n + 1}")
        if n < 2:
            g.wait(lambda n=n: g.var(271) > n, 400).step(25)
    g.wait(lambda: g.control[1], 240)
    g.key("p", after=29).click(239, 131, after=375)
    verificar(41, [331, 333, 378])
    marca("pescado")
    g.click(37, 100, after=475)
    verificar(28)
    marca("regreso")
    g.click(4, 64, after=770)
    marca("salida")
    g.click(51, 85, after=466)
    marca("fantasma")
    g.wait(lambda: g.room == 33 and g.control[1], 20000, 12).step(120)
    marca("volver")
    for _ in range(8):
        if g.room != 33 or not g.camera:
            break
        g.click(10, 137, after=520)
    if g.room == 33:
        g.click(15, 75, after=1190)
    verificar(38)
    marca("vigia")
    g.click(300, 72, after=620)
    verificar(85)
    marca("mapa")
    g.click(135, 86, after=1020)
    verificar(52)
    marca("claro")
    g.click(0, 118, after=870)
    marca("curva")
    g.click(93, 60)
    g.wait(lambda: g.room == 51, 1700).step(120)
    marca("circo")
    for n, j in enumerate("212 "):
        # Los hermanos siguen hablando mientras el primer menú ya acepta teclas.
        g.wait(lambda: g.control[1], 19600, 9).step(20)
        marca(f"opcion{n + 1}")
        if j != " ":
            g.key(j, after=115)
    g.key("g", after=25).click(189, 164, after=29)
    if g.var(108) != 333:
        raise AssertionError(g.status())
    marca("casco")
    g.click(148, 105, after=355)
    g.wait(lambda: g.control[1] and not g.var(3), 18300, 6).step(30)
    verificar(51, [331, 378])
    marca("caida")
    g.key("2")
    g.wait(lambda: g.room == 52 and g.control[1], 11600, 6).step(190)
    verificar(52, [497, 331, 378])
    marca("doblones")
    g.click(310, 94, after=1020)
    g.click(300, 115, after=1000)
    verificar(85)
    marca("postcirco")
