"""Isla Mono desde la playa hasta la primera sala del laberinto. Solo teclado y ratón."""


class Isla:
    def __init__(self, g, marca):
        self.g, self.marca = g, marca

    def check(self, condicion, donde):
        if not condicion:
            raise AssertionError((donde, self.g.status()))

    def menu(self, sala=25, limite=30000):
        g = self.g
        g.wait(
            lambda: (
                g.room == sala
                and g.var(32) == 14
                and g.control[1]
                and not g.var(3)
                and not g.var(193)
                and 50 <= g.var(229) <= 58
            ),
            limite,
            6,
        ).step(28)

    def libre(self, sala, limite=22000):
        """Termina las visitas automáticas de Herman eligiendo la última respuesta."""
        g = self.g
        fin = g.frame + limite

        def listo():
            return (
                g.room == sala
                and g.control == (1, 1)
                and not g.actor(1)["moving"]
                and (2 <= sala <= 6 or not g.var(3) or sala == 25 and any(v[3] == 218 for v in g.slots()))
            )

        def despedir():
            return (
                g.var(32) == 14
                and any(v[3] == 92 for v in g.slots())
                and g.control[1]
                and not g.var(3)
                and not g.var(193)
                and 50 <= g.var(229) <= 58
            )

        while g.frame < fin:
            g.wait(lambda: despedir() or listo(), fin - g.frame, 6)
            g.step(38)
            if despedir():
                g.key(chr(g.var(229) - 1), after=145)
            elif listo() and g.var(32) != 14:
                return
        raise TimeoutError(g.status())

    def paso(self, x, y, sala, boton=False, tecla=None, mundo=False, espera=96):
        g = self.g
        if tecla:
            g.key(tecla, after=23)
        (g.world if mundo else g.click)(x, y, boton, after=espera)
        self.libre(sala)

    def objeto(self, numero, tecla=None, solo=False):
        """El disco conserva el orden de adquisición y muestra seis filas por vista."""
        g = self.g
        for sentido in ("a", "q"):
            for _ in range(40):
                antes = g.inventory
                if numero in antes:
                    if tecla:
                        g.key(tecla, after=24)
                    g.key(str(1 + antes.index(numero)), after=26)
                    if tecla and not solo:
                        self.check(g.var(108) == numero, ("selección", numero))
                    return
                g.key(sentido, after=26)
                if g.inventory == antes:
                    break
        raise AssertionError(("inventario", numero, g.status()))

    def playa(self, alterna):
        g = self.g
        self.check(g.room == 20, "llegada")
        if g.actor(1)["suit"] == 72:
            g.wait(lambda: g.control[1], 24000, 6).step(38)
            self.marca("isla_arena")
            self.paso(160, 100, 20, espera=270)
        self.libre(20)
        self.marca("isla_playa")
        self.paso(300, 50, 2, mundo=True)
        self.paso(28, 27, 3)
        self.paso(119, 59, 80)
        self.marca("isla_fuerte")
        self.paso(146, 127, 80, tecla="p")
        self.paso(202, 109, 80, tecla="s", espera=350)
        self.marca("isla_canon")
        self.paso(182, 123, 80, tecla="p")
        self.paso(196, 132, 80, tecla="p")
        self.marca("isla_polvora")
        self.paso(315, 120, 3)
        self.paso(316, 123, 4)
        self.paso(116, 131, 15)
        self.paso(118, 124, 15, tecla="p", mundo=True)
        self.marca("isla_mechero")
        self.objeto(845, "u")
        self.paso(200, 114, 15, mundo=True)
        self.objeto(163, "u")
        self.objeto(846)
        g.step(390)
        self.libre(4)
        self.marca("isla_presa")
        self.paso(221, 157, 40)
        self.paso(178, 132, 40, tecla="p")
        self.marca("isla_estanque")
        self.paso(110, 139, 4)
        self.paso(116, 131, 15)
        self.paso(125, 40, 16, tecla="u", mundo=True)
        self.marca("isla_terraza")
        if alterna:
            self.paso(269, 45, 11, mundo=True)
            self.paso(210, 98, 11, tecla="s", mundo=True, espera=520)
            self.check(g.bit(436), "hundir el barco")
            self.marca("isla_naufragio")
            self.paso(280, 108, 11, tecla="p", mundo=True)
            self.paso(90, 139, 16, mundo=True)
        for _ in range(2):
            self.paso(232, 94, 16, tecla="s", mundo=True)
        self.check(g.var(241) == 4, "apuntar a la palmera")
        self.paso(269, 45, 11, mundo=True)
        self.paso(210, 98, 11, tecla="s", mundo=True, espera=520)
        self.marca("isla_palmera")
        self.paso(90, 139, 16, mundo=True)
        self.paso(245, 134, 15, mundo=True)
        self.paso(164, 139, 4, mundo=True)
        self.paso(132, 196, 2)
        self.paso(148, 100, 18)
        self.marca("isla_grieta")
        self.objeto(842, "u")
        self.paso(106, 100, 18)
        self.paso(132, 85, 18)
        self.objeto(582, "u")
        self.paso(139, 71, 18)
        self.paso(180, 54, 18, tecla="p")
        self.marca("isla_remos")
        self.paso(16, 137, 2)
        self.paso(151, 148, 20)
        self.paso(208, 92, 20, tecla="p", mundo=True)
        self.marca("isla_tres_platanos")
        self.paso(145, 116, 2, tecla="u", mundo=True)
        if alterna:
            self.paso(3, 83, 3)
            self.paso(106, 174, 130)
            # La espera genérica ya puede despedir a Herman. Observar SC 92 antes de elegir.
            g.click(289, 118, True, after=355)
            g.wait(lambda: any(v[3] == 92 for v in g.slots()), 5200, 5)
            self.libre(130)
            self.marca("isla_playa_oeste")
            self.paso(100, 111, 3, tecla="u")
            self.paso(218, 196, 2)
        self.paso(151, 148, 20)
        self.marca("isla_barca")

    def norte(self):
        self.paso(145, 116, 2, tecla="u", mundo=True)
        self.paso(302, 2, 5)
        self.paso(61, 3, 6)
        self.paso(266, 157, 132)
        self.paso(100, 40, 6, True)
        self.paso(116, 51, 25, espera=390)
        for _ in range(5):
            if self.g.camera == 0:
                return
            self.paso(8, 137, 25)
        self.check(False, "oeste del poblado")

    def escape(self):
        g = self.g
        self.norte()
        self.paso(100, 132, 25, tecla="p")
        self.marca("isla_cinco_platanos")
        g.click(300, 139)
        self.menu()
        self.marca("isla_primer_menu")
        g.key("3")
        self.libre(27)
        self.marca("isla_encierro")
        self.paso(95, 128, 27, tecla="p")
        self.paso(115, 130, 27, tecla="o")
        self.marca("isla_tablon")
        self.paso(115, 130, 6)
        self.marca("isla_fuga")
        self.paso(266, 157, 132)
        self.paso(100, 111, 6, tecla="u")
        self.paso(300, 196, 5)
        # Dejar que SC 24 complete el rótulo de la entrada norte antes de
        # volver al sector de la selva por el límite sur.
        g.step(185)
        self.paso(76, 197, 2)
        self.paso(151, 148, 20)
        self.paso(300, 50, 2, mundo=True)
        self.marca("isla_mono_mapa")

    def claro(self):
        g = self.g
        for _ in range(10):
            if g.room == 21:
                break
            mono = g.actor(2)
            self.check(mono["room"] == 2, "mono en la selva")
            g.click(mono["x"], mono["y"], after=185)
        self.libre(21)
        self.marca("isla_claro")
        for vez, numero in enumerate((273, 274, 275, 298, 299), 1):
            self.objeto(numero, "g")
            # LS 201 puede empezar la trepa cuando el mono ya está parado.
            # SC 23 rellena la segunda casilla solo sobre el destinatario.
            for _ in range(20):
                g.wait(
                    lambda: (
                        g.actor(2)["suit"] == 6
                        and not g.actor(2)["moving"]
                        and not any(v[3] == 201 for v in g.slots())
                    ),
                    8000,
                    3,
                )
                mono = g.actor(2)
                x, y = mono["x"], mono["y"] - 9
                g.move(x, y).step(10)
                if g.var(109) == 2 and g.actor(2)["suit"] == 6:
                    g.click(x, y, after=95)
                    if (g.var(144) == vez - 1 and g.var(108) == numero
                            and (any(v[3] == 201 for v in g.slots())
                                 or (g.var(107) == 3 and not g.actor(1)["moving"]))):
                        # Si empezó a trepar durante el clic sigue seleccionado el mismo plátano.
                        continue
                    break
            else:
                self.check(False, "señalar al mono")
            g.wait(lambda: g.var(144) == vez, 3000, 6)
            self.libre(21)
            self.marca(f"isla_entrega{vez}")
        self.paso(25, 94, 2)
        self.marca("isla_mono_salida")
        self.paso(124, 3, 4)
        self.paso(308, 132, 5)
        self.paso(231, 96, 12, espera=380)
        self.marca("isla_explanada")

    def cabeza(self):
        for _ in range(7):
            if self.g.camera + 319 >= 810:
                return
            self.paso(315, 129, 12)
        self.check(False, "alcanzar la verja")

    def idolo(self):
        g = self.g
        for _ in range(5):
            if g.hero[0] >= 550:
                break
            self.paso(315, 129, 12)
        self.paso(660, 55, 12, tecla="y", mundo=True)
        self.marca("isla_nariz")
        g.click(204, 132, after=160)
        g.wait(lambda: g.actor(2)["suit"] == 74 and g.actor(2)["pose"] == 9, 2900, 4)
        self.libre(12)
        self.marca("isla_balanceo")
        # En algunas fases el mono llega antes que el desplazamiento de la cámara.
        self.cabeza()
        self.paso(810, 52, 69, mundo=True)
        self.paso(216, 112, 69, tecla="p", mundo=True)
        self.marca("isla_idolo")
        self.paso(1, 134, 69)
        self.paso(6, 130, 12)
        for _ in range(8):
            if g.room != 12:
                break
            g.click(2, 129, after=565)
        self.libre(5)
        self.paso(14, 167, 4)
        self.paso(132, 196, 2)
        self.paso(151, 148, 20)
        self.marca("isla_playa_idolo")

    def ofrenda(self):
        g = self.g
        self.norte()
        g.click(301, 139)
        self.menu()
        self.marca("isla_segundo_menu")
        g.key("1")
        g.wait(lambda: g.control[1] and g.var(32) == 206 and not g.var(3), 12000, 5)
        self.marca("isla_ofrenda")
        self.objeto(738, "g")
        g.world(445, 116)
        g.wait(lambda: g.bit(97), 15000, 6)
        self.libre(25)
        self.marca("isla_gracias")
        for _ in range(6):
            if g.camera + 319 >= 550:
                self.paso(550, 90, 6, mundo=True)
                break
            self.paso(310, 135, 25)
        self.check(g.room == 6, "salir de la aldea")
        g.click(116, 51)
        for n, respuesta in enumerate("122111111111"):
            self.menu()
            self.marca(f"isla_favor{n + 1}")
            g.key(respuesta, after=130)
        self.libre(25)
        self.marca("isla_promesa")
        self.objeto(860, "g")
        self.paso(355, 116, 25, mundo=True, espera=385)
        self.marca("isla_cabeza")

    def llave(self):
        for _ in range(5):
            if self.g.camera <= 150:
                break
            self.paso(8, 137, 25)
        self.paso(181, 110, 27, mundo=True)
        self.paso(130, 105, 27, tecla="p")
        self.paso(230, 110, 25)
        self.marca("isla_recoge")
        for _ in range(5):
            if self.g.camera + 319 >= 521:
                break
            self.paso(307, 136, 25)
        self.objeto(321, "g")
        self.paso(521, 110, 25, mundo=True, espera=390)
        self.marca("isla_llave")
        self.paso(550, 90, 6, mundo=True)
        self.paso(266, 157, 132)
        self.paso(100, 111, 6, tecla="u")
        self.paso(300, 196, 5)
        self.paso(128, 117, 131)
        self.paso(309, 120, 5)
        self.marca("isla_este")

    def bajar(self):
        self.paso(231, 96, 12)
        self.cabeza()
        self.paso(810, 52, 69, mundo=True)
        self.paso(310, 133, 69)
        self.objeto(277, "u")
        self.paso(366, 58, 12, mundo=True)
        self.marca("isla_boca")
        self.paso(810, 51, 65, mundo=True)
        self.paso(310, 118, 65)
        self.marca("isla_setas")
        for _ in range(9):
            if self.g.camera + 319 >= 944:
                break
            self.paso(310, 118, 65)
        self.objeto(311, "u", solo=True)
        self.g.step(260)
        self.libre(65)
        self.marca("isla_entrada")
        self.paso(944, 85, 39, mundo=True)
        self.marca("laberinto")


def jugar(g, marca, alterna=False):
    isla = Isla(g, marca)
    isla.playa(alterna)
    isla.escape()
    isla.claro()
    isla.idolo()
    isla.ofrenda()
    isla.llave()
    isla.bajar()
