"""Laberinto, barco fantasma y ambas vueltas a Mêlée en la copia VGA completa."""


class Final:
    def __init__(self, g, marca):
        self.g, self.marca = g, marca

    def confirmar(self, condicion, parte):
        if not condicion:
            raise AssertionError((parte, self.g.status()))

    def libre(self, sala, limite=30000):
        g = self.g

        def listo():
            return (
                g.room == sala
                and g.control == (1, 1)
                and g.var(32) not in (14, 209)
                and not g.actor(1)["moving"]
                and not g.var(3)
                # En los pasos laterales Guybrush se detiene antes que la cámara.
                and (sala != 39 or g.camera in (0, 320))
            )

        fin = g.frame + limite
        while g.frame < fin:
            g.wait(listo, fin - g.frame, 6).step(40)
            if listo():
                return
        raise TimeoutError(g.status())

    def paso(self, x, y, sala, tecla=None, mundo=False, espera=135):
        g = self.g
        if tecla:
            g.key(tecla, after=26)
        (g.world if mundo else g.click)(x, y, after=espera)
        self.libre(sala)

    def objeto(self, numero, tecla):
        g = self.g
        for sentido in ("a", "q"):
            for _ in range(40):
                antes = g.inventory
                if numero in antes:
                    g.key(tecla, after=26).key(str(antes.index(numero) + 1), after=26)
                    return
                g.key(sentido, after=28)
                if g.inventory == antes:
                    break
        raise AssertionError(("inventario", numero, g.status()))

    def menu(self, sala, limite=42000, charla=False):
        g = self.g
        g.wait(
            lambda: (
                g.room == sala
                and g.control[1]
                and g.var(32) in (14, 209)
                and (charla or not g.var(3))
                and not g.var(193)
                and 50 <= g.var(229) <= 58
            ),
            limite,
            6,
        ).step(22)

    def puerta(self, objetivo):
        """4980 lee la tabla local tras desplazar los huecos de LS 200 y 201."""
        g = self.g
        for i in range(1, g.b(0x3EAC) + 1):
            if g.w(0x4124 + 2 * i) == objetivo:
                x, y, ancho, alto = [8 * g.b(k + i) for k in (0x3EAD, 0x3EF3, 0x3F39, 0x3F7F)]
                return x + ancho // 2, y + alto // 2
        raise AssertionError(("puerta", objetivo, g.status()))

    def altura(self, objetivo):
        """LS 207 hace que el actor 11 pruebe el recorrido antes de indicar el rumbo."""
        g = self.g
        if objetivo in (905, 906):
            return 53 if objetivo == 905 else 117
        for _ in range(260):
            guia = g.actor(11)
            if g.actor(10)["x"] == g.hero[0] and g.var(273) < 4:
                if abs(guia["x"] - 320) < 13:
                    return 53 if guia["y"] < 85 else 117
                if not guia["moving"]:
                    break
            g.step(6)
        return 53 if g.hero[1] < 85 else 117

    def laberinto(self):
        g = self.g
        self.confirmar(g.room == 39 and g.bit(426), "entrada con la cabeza en la mano")
        for nivel in range(6):
            g.wait(lambda: g.room == 39 and g.var(163) and g.var(264) == nivel, 8000, 5)
            self.libre(39)
            for intento in range(10):
                g.wait(lambda: g.var(163), 8000, 5)
                objetivo = g.var(163)
                x, y = self.puerta(objetivo)
                self.marca(f"cueva_{nivel + 1}_{intento + 1}")
                if objetivo not in (905, 906) and 0 <= x - g.camera <= 319:
                    g.world(x, y, after=125)
                    break
                # El trozo contiguo se alcanza por el paso alto o por el bajo.
                y = self.altura(objetivo)
                borde = 0 if g.camera else 320
                for altura in (y, 170 - y):
                    g.click(1 if g.camera else 318, altura, after=650)
                    self.libre(39)
                    if g.camera == borde:
                        break
                self.confirmar(g.camera == borde, ("paso lateral", nivel, objetivo))
            else:
                raise AssertionError(("salida del laberinto", g.status()))
            g.wait(lambda: g.var(264) == nivel + 1, 4500, 5)
        self.libre(70)
        self.confirmar(not g.bit(426), "guardar la cabeza")
        self.marca("acantilado")

    def collar(self):
        g = self.g
        self.objeto(311, "t")
        for i in range(5):
            g.wait(
                lambda: (
                    g.room == 86
                    and g.var(32) == 204
                    and g.control[1]
                    and not g.var(3)
                    and not g.var(193)
                    and g.var(229) == 53
                ),
                20000,
                5,
            ).step(28)
            self.marca(f"navegante_{i + 1}")
            g.click(80, 175, after=135)
        self.libre(70)
        self.marca("permiso")
        self.objeto(312, "u")
        g.step(175)
        self.libre(70)
        self.marca("collar")
        self.paso(211, 77, 77)
        self.marca("cubierta_fantasma")

    def barco(self):
        g = self.g
        self.paso(369, 124, 73, mundo=True)
        self.marca("literas")
        self.paso(271, 72, 75)
        self.paso(200, 115, 75, "p", True)
        self.marca("pluma")
        self.paso(67, 77, 73, mundo=True)
        for i in range(2):
            self.objeto(780, "u")
            self.paso(135, 55, 73, espera=400)
            self.marca(f"cosquillas_{i + 1}")
        self.paso(63, 95, 73, "p")
        self.marca("jarra")
        self.paso(39, 70, 77)
        self.paso(185, 126, 77, mundo=True)
        self.paso(70, 80, 77, "o", True)
        self.paso(70, 80, 72, mundo=True)
        self.marca("camarote_fantasma")
        self.objeto(800, "u")
        self.paso(149, 63, 72, espera=480)
        self.marca("iman")
        self.paso(280, 80, 77)
        self.paso(273, 115, 77, mundo=True)
        self.paso(360, 124, 73, mundo=True)
        self.paso(270, 72, 75)
        self.objeto(759, "u")
        self.paso(226, 99, 75, mundo=True)
        self.marca("escotilla")
        self.paso(226, 99, 74, mundo=True)
        self.objeto(762, "u")
        self.paso(114, 131, 74, espera=450)
        self.marca("rata")
        self.paso(270, 114, 74, "p")
        self.marca("manteca")
        self.paso(53, 78, 75)
        self.paso(78, 65, 73, mundo=True)
        self.paso(35, 60, 77)
        self.objeto(775, "u")
        self.paso(430, 86, 77, mundo=True)
        self.marca("engrasada")
        self.paso(430, 86, 77, "o", True)
        self.paso(430, 86, 71, mundo=True)
        self.paso(120, 72, 71, "p")
        self.marca("herramientas")
        self.paso(230, 81, 77)
        self.paso(360, 124, 73, mundo=True)
        self.paso(270, 72, 75)
        self.objeto(749, "u")
        self.paso(312, 88, 75, mundo=True, espera=570)
        self.marca("caja")
        self.paso(321, 88, 75, "l", True, espera=620)
        self.marca("raiz")
        self.paso(146, 103, 75, mundo=True)
        self.paso(67, 77, 73, mundo=True)
        self.paso(39, 70, 77)
        self.marca("con_raiz")
        self.paso(270, 78, 70, mundo=True)
        self.marca("desembarco")

    def regreso(self, alterna):
        g = self.g
        self.confirmar(bool(g.bit(436)) == alterna, "alternativa del barco")
        self.confirmar(self.tiene(783), "recoger la raíz")
        g.click(8, 90, after=220)
        self.menu(25, 11500)
        self.marca("entrega")
        g.key("1", after=195)
        self.libre(25)
        self.marca("botella")
        g.world(550, 90, after=220)
        for i, tecla in enumerate("13231111311" if alterna else "132311131"):
            self.menu(70, 12000, charla=True)
            self.marca(f"regreso_{i + 1}")
            g.key(tecla, after=125)
        self.libre(83)
        self.confirmar(g.inventory == [497, 783], "inventario del muelle")
        self.marca("melee")

    def tiene(self, objeto):
        return self.g.b(0x456A + objeto) & 15 == self.g.var(1)

    def boda(self):
        g = self.g
        g.click(315, 92, after=150)
        self.menu(83)
        self.marca("pirata_muelle")
        g.key("3", after=150)
        self.libre(83)
        self.paso(313, 90, 35, espera=450)
        self.marca("tras_muelle")
        g.click(80, 100, after=150)
        self.menu(35)
        self.marca("invitacion")
        g.key("3", after=150)
        self.libre(35)
        self.paso(160, 76, 34, mundo=True, espera=750)
        self.marca("iglesia_ext")
        self.paso(544, 95, 34, "o", True, espera=820)
        self.confirmar(g.b(0x456A + 447) >> 4 == 1, "abrir la iglesia")
        self.marca("iglesia_pts")
        g.world(544, 95, after=155)
        self.menu(78)
        self.marca("iglesia")
        g.key("3", after=150)
        self.menu(45)
        self.marca("boda_1")
        g.key("3", after=150)
        for i in range(2):
            # LF 45, LS 201. El balbuceo continúa con el menú disponible.
            g.wait(
                lambda: (
                    g.room == 45
                    and g.var(32) == 201
                    and g.control[1]
                    and not g.var(193)
                    and g.var(229) == 52 - i
                ),
                9500,
                5,
            ).step(28)
            self.marca(f"boda_{i + 2}")
            g.key("2", after=150)
        self.menu(45)
        self.marca("boda_4")
        g.key("4", after=150)

    def combate(self):
        g = self.g
        g.wait(lambda: g.room == 59 and g.var(32) == 126 and g.control[1], 24000, 6).step(40)
        self.marca("atrapado")
        g.click(70, 75, after=190)
        self.confirmar(g.hero == (297, 106) and g.camera == 120, "salir de la máquina")
        self.marca("desafio")
        g.key("p", after=29).click(151, 107, after=95)
        self.confirmar(self.tiene(907), "cerveza")
        self.marca("cerveza")
        self.objeto(907, "u")
        g.click(117, 91, after=115)
        self.marca("spray")

    def creditos(self, alterna):
        g = self.g

        def retrato(ultimo):
            return (
                g.room == 89
                and g.var(32) == 146
                and g.control[1]
                and not g.var(193)
                and g.var(291) == ultimo
            )

        self.confirmar(any(slot[3] == 129 for slot in g.slots()), "rociar a LeChuck")
        g.wait(lambda: retrato(121), 20000, 6).step(28)
        self.marca("epilogo")
        g.click(90, g.var(292) + 14, after=180)
        sala, actor = (27, 4) if alterna else (130, 7)
        g.wait(lambda: g.room == sala and g.var(3) and g.var(25) == actor, 12000, 5).step(32)
        self.marca("isla_final")
        g.wait(lambda: retrato(123), 13000, 5).step(27)
        self.marca("leccion")
        # La primera respuesta ocupa las dos primeras filas.
        g.click(90, g.var(292) + 24, after=180)
        g.wait(
            lambda: g.room == 0 and any(v[3] == 127 and v[4] == 0xA7 for v in g.slots()), 12500, 5
        ).step(28)
        self.marca("titulo_creditos")
        # SC 127 termina en un bucle. 0B80 espera con el último cartel visible.
        g.wait(lambda: any(v[3] == 127 and v[4] == 0xB80 for v in g.slots()), 30000, 6).step(25)
        self.marca("creditos")


def jugar(g, marca, alterna=False):
    final = Final(g, marca)
    final.laberinto()
    final.collar()
    final.barco()
    final.regreso(alterna)
    final.boda()
    final.combate()
    final.creditos(alterna)
