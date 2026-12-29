"""Reproduce las marcas de ruta_vga_isla en el núcleo local. Solo teclado y ratón.

Uso: python research/auditoria_isla_directa.py build/normal
     python research/auditoria_isla_directa.py build/herman --oeste
Los .estado contienen memoria de la copia local. No se distribuyen.
"""
from argparse import ArgumentParser
import hashlib
import json
from pathlib import Path
from partida_vga import Partida
from ruta_vga_isla import Isla


def check(ok, *info):
    if not ok:
        raise AssertionError(info)


def owner(g, n):
    return g.b(0x456A + n) & 15


def slots(g):
    return {n: (slot, pc) for slot, _, _, n, pc in g.slots()}


def xyz(g, actor):
    a = g.actor(actor)
    return a["x"], a["y"], a["face"], a["pose"]


class Auditoria:
    def __init__(self, g):
        self.g = g
        self.i = Isla(g, lambda name: None)
        self.data = {"core": g.digest, "discos": g.disks, "config": g.config}

    def shot(self, name):
        g = self.g
        image = g.a.rgb()
        image.save(g.path("auditoria/" + name + ".png"))
        self.data.setdefault("capturas", {})[name] = {
            "cuadro": g.frame, "sala": g.room, "camara": g.camera,
            "actor": g.actor(1), "sha256_rgb": hashlib.sha256(image.tobytes()).hexdigest()
        }

    def run(self, names):
        for name in names:
            self.data[name] = getattr(self, name)()
            print(name, json.dumps(self.data[name], ensure_ascii=False))
            self.g.path("auditoria/isla.json").write_text(
                json.dumps(self.data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
            )

    def acciones(self):
        g = self.g
        observed = []
        for mark, x, y, num, verb, speech in [
                ("fuerte", 146, 127, 842, 9, "Buena"),
                ("canon", 182, 123, 848, 9, "Negra"),
                ("canon", 196, 132, 846, 9, "Tiene"),
                ("tres_platanos", 145, 116, 271, 9, "Qué raro"),
                ("encierro", 95, 128, 317, 0, "")]:
            g.restore("isla_" + mark)
            g.move(x - g.camera, y).step(28)
            check((g.var(180), g.var(181)) == (num, verb), mark, g.status())
            room = g.room
            g.world(x, y, True, after=70)
            if speech:
                g.wait(lambda: bool(g.speech), 380)
            else:
                g.step(180)
            check(g.room == room and owner(g, num) == 15 and
                  (g.speech.startswith(speech) if speech else not g.speech), mark, g.status())
            observed.append([num, verb, owner(g, num)])
        g.restore("isla_mechero")
        self.i.objeto(846, "u", solo=True)
        g.wait(lambda: bool(g.speech), 260)
        check(g.speech == "Eso no parece funcionar." and not g.var(108), g.status())
        self.shot("uso_bala")
        return {"secundario": observed, "usar_bala": g.speech}

    def barcas(self):
        g, i = self.g, self.i
        observed = []
        for room, sector in ((130,3),(131,5),(132,6)):
            if room == 130:
                g.restore("isla_tres_platanos")
                i.paso(145,116,2,tecla="u",mundo=True)
                i.paso(3,83,3)
                i.paso(106,174,130)
            elif room == 131:
                g.restore("isla_este")
                i.paso(128,117,131)
            else:
                g.restore("isla_fuga")
                i.paso(266,157,132)
            g.move(100,111).step(28)
            check((g.var(180),g.var(181)) == (18,0), g.status())
            g.click(100,111,True,after=1)
            g.wait(lambda: g.room != room or bool(g.var(3)),2400)
            check(g.room == sector and g.var(107) == 10, room, g.status())
            observed.append((room,g.room,g.hero))
        return observed

    def salidas_claro(self):
        """LS 204, orden sin destinatario y verbos sobre ambas salidas."""
        g, i = self.g, self.i
        g.restore("isla_claro")
        i.objeto(273,"g")
        start = g.hero
        for x,y in ((129,129),(25,94),(300,94),(285,109)):
            g.click(x,y,after=80)
            check(g.room == 21 and g.hero == start and [g.var(n) for n in (107,108,144)] == [3,273,0],
                  x, y, g.status())
        self.shot("oferta_pendiente")
        replies = {"o":"No parece", "c":"Eso no parece", "s":"No lo puedo", "y":"No lo puedo",
                   "p":"No puedo coger", "u":"Eso no parece", "l":"No veo que",
                   "n":"Eso no parece", "f":"Eso no parece"}
        observed = []
        for x, door in ((25,279),(300,280)):
            for key in "ocsywptgulnf":
                g.restore("isla_claro")
                g.key(key,after=28).click(x,94,after=60)
                if key == "w":
                    g.wait(lambda:g.room == 2,1000)
                elif key == "t":
                    check(g.hero == start and g.var(107) == 13, g.status())
                else:
                    if key == "g":
                        check(g.hero == start and g.var(108) == door and g.var(110) == 132, g.status())
                        g.wait(lambda:g.actor(2)["suit"] == 6 and not g.actor(2)["moving"],1000)
                        for _ in range(20):
                            a = g.actor(2)
                            g.move(a["x"],a["y"]-9).step(10)
                            if g.var(109) == 2:
                                g.click(a["x"],a["y"]-9,after=18)
                                break
                    g.wait(lambda: bool(g.speech),1000)
                    check(g.room == 21 and g.speech.startswith(replies.get(key,"No puedo coger")), door,key,g.status())
                    check(g.hero == ((52,81) if door == 279 else (304,98)), door,key,g.status())
                observed.append((door,key,g.room,g.hero,g.speech[:15]))
        return observed

    def ofrenda(self):
        g = self.g
        g.restore("isla_ofrenda")
        g.world(445, 116, after=80)
        check(g.speech.startswith("No te irás") and g.bit(353) and owner(g, 738) == 1, g.status())
        self.shot("bloqueo")
        g.restore("isla_ofrenda")
        self.i.objeto(738)
        check(g.var(107) == 10 and not g.var(108) and not g.bit(97), g.status())
        self.i.objeto(738, "g")
        g.click(10, 130, after=70)
        selection = [g.var(n) for n in range(107, 111)]
        check(selection == [3, 738, 0, 132] and not g.bit(97), g.status())
        g.world(445, 116, after=20)
        check(g.bit(97) and owner(g, 738) == 0, g.status())
        g.wait(lambda: g.speech.startswith("¡Anda!"), 220)
        self.shot("acepta")
        g.restore("isla_segundo_menu")
        check(not g.bit(354), g.status())
        g.key("1")
        g.wait(lambda: g.speech.startswith("No nos sirves"), 1700)
        g.wait(lambda: g.var(32) == 206 and g.control[1], 1900)
        check(g.speech.startswith("¿Y bien?"), g.status())
        self.shot("control")
        self.i.objeto(738, "g")
        check(g.speech.startswith("¿Y bien?"), g.status())
        g.world(445, 116, after=0)
        g.wait(lambda: g.bit(97) and owner(g, 738) == 0, 90)
        check(g.speech.startswith("¿Y bien?") and owner(g, 738) == 0, g.status())
        g.restore("isla_ofrenda").key(27)
        g.wait(lambda: g.speech.startswith("Obviamente"), 420)
        self.shot("interrupcion")
        g.wait(lambda: g.room == 27 and g.control[1], 2900)
        check(not g.bit(97) and owner(g, 738) == 1, g.status())
        return {"orden": selection, "control_anticipado": True, "esc": g.room}

    def salida(self):
        g = self.g
        observed = []
        for n in range(1, 6):
            for x in (25, 300):
                g.restore("isla_entrega" + str(n))
                check(g.var(144) == n and g.var(32) == 4, g.status())
                g.click(x, 94, after=0)
                g.wait(lambda: g.room == 2 and g.var(32) == 203 and
                       g.actor(2)["suit"] == 73 and (n == 5 or 202 in slots(g)), 900)
                where = slots(g)
                check(43 in where and (202 in where) == (n < 5), g.status())
                if n < 5:
                    check((where[202][0] < where[43][0]) == (n == 1), g.status())
                entry = [*g.hero, *xyz(g, 2)[:3]]
                g.step(50)
                if n < 5:
                    g.wait(lambda: 200 in slots(g), 380)
                observed.append([n, x, where[43][0], where.get(202, (0,))[0],
                                 entry, list(xyz(g, 2)[:3])])
        return observed

    def apuntar(self, obj):
        g = self.g
        self.i.objeto(obj, "g")
        for _ in range(20):
            g.wait(lambda: g.actor(2)["suit"] == 6 and not g.actor(2)["moving"] and
                   201 not in slots(g), 8000, 3)
            x, y, _, _ = xyz(g, 2)
            g.move(x, y - 9).step(10)
            if g.var(109) == 2:
                g.click(x, y - 9, after=0)
                return
        raise AssertionError(g.status())

    def rechazo(self):
        g = self.g
        observed = []
        for mark, pose in (("claro", 8), ("entrega1", 3)):
            g.restore("isla_" + mark)
            hook = g.var(32)
            self.apuntar(317)
            g.wait(lambda: g.speech.startswith("No creo"), 2800)
            check(g.actor(2)["pose"] == pose and owner(g, 317) == 1, g.status())
            g.wait(lambda: g.control[1] and 202 not in slots(g), 300)
            active = 200 if mark == "claro" else 43
            check(active in slots(g), g.status())
            g.step(12)
            self.shot("rechazo_" + mark)
            observed.append([hook, pose, active, xyz(g, 2)])
        g.restore("isla_entrega1")
        self.i.paso(25, 94, 2)
        for _ in range(10):
            if g.room == 21:
                break
            x, y, _, _ = xyz(g, 2)
            g.click(x, y, after=150)
        self.i.libre(21)
        check(g.var(32) == 204, g.status())
        self.apuntar(274)
        g.wait(lambda: g.var(144) == 2, 3000, 6)
        self.i.libre(21)
        second = slots(g)[43][0]
        self.apuntar(275)
        g.wait(lambda: g.var(144) == 3, 3000, 6)
        self.i.libre(21)
        third = slots(g)[43][0]
        check(second > third, second, third)
        return {"rechazos": observed, "reentrada": [second, third]}

    def truco(self):
        g = self.g
        g.restore("isla_primer_menu")
        g.key("4", after=6)
        path, guest, postures = [], [], []
        born = None
        faces = []
        for _ in range(2500):
            if not path or path[-1] != g.hero[0]:
                path.append(g.hero[0])
            facing = [g.actor(n)["face"] for n in (3, 4, 5)]
            if len(set(facing)) == 1 and (not faces or faces[-1] != facing[0]):
                faces.append(facing[0])
            if 207 in slots(g) and born is None:
                born = g.frame
            if g.actor(8)["room"] == 25 and g.actor(8)["y"]:
                x, y, face, pose = xyz(g, 8)
                if not guest or [x, y] != guest[-1]:
                    guest.append([x, y])
                if not postures or pose != postures[-1][1]:
                    postures.append((g.frame - born, pose))
                if pose == 6 and g.frame - born - postures[-1][0] == 50:
                    self.shot("mono_tres_cabezas")
                if len(postures) == 4:
                    break
            g.step()
        check(path == [405,397,389,381,373,365,372,380,388,396,404,405], path)
        check(faces == [0,2,1,2,0], faces)
        check(guest == [[582,137],[574,138],[566,139],[558,140],[550,141],[542,142],[540,143]], guest)
        check([p[1] for p in postures] == [2,3,6,3] and g.var(32) == 14 and g.control[1], g.status())
        g.key("4")
        g.wait(lambda: g.speech.startswith("¡Ja!"), 1200)
        g.wait(lambda: g.speech.startswith("Creo que te comeremos"), 1300)
        g.wait(lambda: g.control[1] and g.var(32) == 206, 3000)
        g.restore("isla_segundo_menu").key("4", after=1260).key("1")
        g.wait(lambda: g.control[1] and g.var(32) == 206, 3200)
        self.i.objeto(738, "g")
        g.world(445, 116, after=0)
        g.wait(lambda: g.bit(352), 400)
        back = []
        for _ in range(220):
            if not g.actor(8)["room"]:
                break
            x, y, _, _ = xyz(g, 8)
            if y and x > 540 and (not back or back[-1] != [x, y]):
                back.append([x, y])
            g.step()
        check(back == [[547,142],[555,141],[563,141],[571,140],[579,140],[587,139],[595,138],
                       [603,138],[610,138]], back)
        return {"intento": path, "caras": faces, "entrada": guest, "cuadro_pose": postures, "salida": back}

    def choza(self):
        g = self.g
        g.restore("isla_gracias")
        g.key("l", after=25).world(486,90,after=5)
        g.wait(lambda: g.var(288) == 1 and bool(g.speech), 800)
        g.wait(lambda: not g.var(3), 450)
        g.key("l", after=25).world(390,40,after=5)
        g.wait(lambda: g.speech.startswith("No puedo ver"), 800)
        first = xyz(g, 1)
        g.step(28)
        self.shot("choza_no_ve")
        g.wait(lambda: g.speech.startswith("Seguro que"), 800)
        turn = [first[2]]
        for _ in range(40):
            if turn[-1] != g.actor(1)["face"]:
                turn.append(g.actor(1)["face"])
            g.step()
        self.shot("choza_frente")
        check(turn == [3,0,2] and xyz(g, 1)[3] == 4, turn, g.status())
        return {"primera": first, "giro": turn, "segunda": xyz(g, 1)}

    def video(self, prefix, finish, limit, observe=None):
        """Huella de todos los cuadros RGB y muestras del fundido y del texto."""
        g = self.g
        start = g.frame
        previous = None
        rooms, cameras, messages, pages = [], [], [], []
        light = []
        last_timer = 0
        sha = hashlib.sha256()
        while g.frame - start < limit:
            image = g.a.rgb()
            if observe is not None:
                observe(image)
            sha.update(image.tobytes())
            tick = g.frame - start
            if not rooms or rooms[-1][1] != g.room:
                rooms.append((tick, g.room))
            age = tick - rooms[-1][0]
            if age in (0, 35, 70, 105):
                self.shot(f"{prefix}_cambio_{len(rooms)}_{age}")
            # Medir el máximo en los tres canales. No equivale al brillo de un monitor.
            maximum = max(m for _,m in image.getextrema())
            if not light or light[-1][1] != maximum:
                light.append((tick, maximum))
            if not cameras or cameras[-1] != g.camera:
                cameras.append(g.camera)
            timer = g.w(0x5978)
            if g.room not in (2,3,4,5,6) and g.var(3) == 255 and g.speech.strip():
                if g.speech != previous:
                    previous = g.speech
                    messages.append((tick, g.room, g.hero, g.actor(1)["suit"], previous[:18]))
                # Una impresión puede ocupar más de un cuadro a 70 Hz.
                # La segunda página se reconoce por el nuevo ascenso del contador.
                if timer > last_timer:
                    if not pages or tick - pages[-1][0] > 15:
                        pages.append([tick, timer, g.hero, len(messages)])
                    else:
                        pages[-1][1] = max(pages[-1][1], timer)
            if pages and tick - pages[-1][0] == 34:
                self.shot(f"{prefix}_pagina_{len(pages)}")
            last_timer = timer
            if finish():
                break
            g.step()
        else:
            raise TimeoutError(g.status())
        self.shot(prefix + "_control")
        return {"salas": rooms, "camara": cameras, "turnos": messages, "paginas": pages,
                "control": g.hero, "cuadros": g.frame - start + 1,
                "maximos_rgb": light, "sha256_rgb": sha.hexdigest()}

    def fuga(self, fast=False):
        g = self.g
        prefix = "fuga_rapida" if fast else "fuga"
        g.restore("isla_tablon")
        if fast:
            for _ in range(3):
                g.key("=", after=32)
        check(g.w(0x777a) == (0 if fast else 3), "velocidad")
        g.click(115,130,after=0)
        empty_band = None
        started = False
        pauses = []
        last_frame = {}
        control_at = None
        visible = False

        def observe(image):
            nonlocal empty_band, started, control_at, visible
            if g.room == 6 and g.control == (1,1) and g.var(32) == 33:
                if control_at is None:
                    control_at = g.frame
                    self.shot(prefix + "_mando")
                visible = image.getbbox() is not None
                return
            if g.room != 25 or g.camera != 264:
                return
            x, y = g.hero
            band = image.crop((0,13,320,38)).tobytes()
            if g.w(0x5978):
                started = True
            elif not started:
                empty_band = band
            elif 99 in slots(g) and band == empty_band and (not pauses or pauses[-1][0] != x):
                pauses.append((x, g.actor(4)["face"]))
                self.shot(f"{prefix}_pausa_{x}")
            if (x,y) in ((558,107),(559,107)) and slots(g).get(210, (0,0))[1] == 67:
                # Conservar el último barrido completo antes de la siguiente posición.
                pixels = image.crop((276,82,308,113)).tobytes()
                last_frame[x] = hashlib.sha256(pixels).hexdigest()

        data = self.video(prefix, lambda: visible, 3800, observe)
        data["cuadros_mando_hasta_imagen"] = g.frame - control_at
        check([r for _,r in data["salas"]] == [27,25,6], data)
        check(data["camara"] == list(range(0,272,8)) + [0], data)
        check(g.hero == (126,64), data)
        check(len(last_frame) == 2 and last_frame[558] != last_frame[559], last_frame)
        data["pasos_finales"] = last_frame
        data["pausas"] = pauses
        if fast:
            check(len(data["turnos"]) == 7 and data["turnos"][-1][4].startswith("No te ofen"), data)
            check([p[1] for p in data["paginas"]] == [60]*8, data)
            check(pauses == [(379,0),(392,0),(405,0),(418,0),(431,0),(443,0),(444,2),(446,1),(459,1)], pauses)
        else:
            check(len(data["turnos"]) == 5 and data["turnos"][-1][4].startswith("Sí, pero"), data)
            check([p[1] for p in data["paginas"]] == [147,168,114,132,183,309], data)
            check(pauses == [(418,0),(441,0),(468,0),(509,0)], pauses)
            data["rapida"] = self.fuga(True)
        return data

    def favor(self):
        g = self.g
        g.restore("isla_gracias")
        self.i.paso(550,90,6,mundo=True)
        g.click(116,51,after=0)
        g.wait(lambda: g.room == 25 and all(g.actor(n)["room"] == 25 and g.actor(n)["x"] for n in (3,4,5)), 3600)
        initial = [xyz(g, n) for n in (5,4,3)]
        g.wait(lambda: g.speech.startswith("¿Has vue"), 900)
        final = [xyz(g, n) for n in (5,4,3)]
        check([a[:3] for a in final] == [(380,135,1),(355,138,1),(330,140,1)], final)
        self.shot("bienvenida")
        g.restore("isla_promesa")
        self.i.objeto(860,"g")
        g.world(355,116,after=0)
        data = self.video("entrega", lambda: g.room == 25 and g.control[1] and owner(g,311) == 1, 7700)
        check([r for _,r in data["salas"]] == [25,86,25], data)
        check(g.hero == (405,140) and owner(g,312) == 1 and owner(g,277) != 1, g.status())
        data["inicio"], data["llegada"] = initial, final
        return data

    def cumbre(self):
        """Reproduce la sacudida tras el primer acierto en el platanero."""
        from PIL import Image

        g, i = self.g, self.i
        g.restore("isla_terraza")
        for _ in range(2):
            i.paso(232,94,16,tecla="s",mundo=True)
        i.paso(269,45,11,mundo=True)
        g.snapshot("cumbre_previa")
        results, captured = [], set()
        for pause in range(0,56,7):
            g.restore("cumbre_previa").step(pause)
            g.key("s",after=21).world(210,98,after=0)
            background = g.a.rgb().resize((320,200), Image.Resampling.NEAREST)
            refs = [background.crop((0,d,158,42+d)).tobytes() for d in range(4)]
            check(len(set(refs)) == 4, "zona de medida")
            g.wait(lambda: any(g.read(0x4F3C,8)),1700)
            start, phase = g.frame, g.w(0x1574)
            shifts = []
            done = None
            for _ in range(70):
                image = g.a.rgb().resize((320,200), Image.Resampling.NEAREST)
                d = refs.index(image.crop((0,0,158,42)).tobytes())
                shifts.append(d)
                if d:
                    check(not any(image.crop((0,200-d,320,200)).tobytes()), pause, g.frame, d)
                    if d not in captured:
                        self.shot(f"sacudida_{d}")
                        captured.add(d)
                if done is None and not any(g.read(0x4F3C,8)):
                    done = g.frame-start
                    elapsed = (g.w(0x1574)-phase) & 0xFFFF
                if done is not None and g.frame-start > done+3:
                    break
                g.step()
            check(done is not None and not shifts[-1] and any(shifts), g.status(), shifts)
            results.append({"espera":pause, "fase":phase&7, "contador":elapsed,
                            "duracion":done, "filas":shifts})
        check(captured == {1,2,3}, captured)
        return results

    def memos(self):
        g, i = self.g, self.i
        observed = {}
        for case, key, direction in (
                ("rio","polvora",1), ("terraza","terraza",1), ("aviso","terraza",1),
                ("choza","encierro",1), ("oeste","tres_platanos",1), ("norte","fuga",1),
                ("charca","presa",0), ("botella","este",0), ("inventario","terraza",1)):
            g.restore("isla_" + key)
            if case == "rio":
                i.paso(315,120,3)
                i.paso(316,123,4)
                i.paso(116,131,15)
                g.key("p",after=21).world(118,124,after=0)
            elif case == "charca":
                i.paso(221,157,40)
                g.key("p",after=21).world(80,131,after=0)
            elif case == "botella":
                i.paso(128,117,131)
                g.key("l",after=21).world(70,107,after=0)
            elif case == "choza":
                g.key("l",after=21).world(183,131,after=0)
            elif case == "inventario":
                g.key("l",after=21)
                g.key(str(g.inventory.index(292)+1),after=0)
            elif case in ("oeste","norte"):
                if case == "oeste":
                    i.paso(145,116,2,tecla="u",mundo=True)
                    i.paso(3,83,3)
                    i.paso(106,174,130)
                else:
                    i.paso(266,157,132)
                g.click(289,118,True,after=0)
            else:
                if case == "aviso":
                    for _ in range(2):
                        i.paso(232,94,16,tecla="s",mundo=True)
                    i.paso(269,45,11,mundo=True)
                    i.paso(210,98,11,tecla="s",mundo=True,espera=520)
                    i.paso(90,139,16,mundo=True)
                g.key("l",after=21).world(226,112,after=0)
            start = g.frame
            phases = []
            captures = set()
            for _ in range(4200):
                a = g.actor(1)
                if a["suit"] == 68:
                    if not phases or phases[-1][1] != a["pose"]:
                        phases.append((g.frame-start,a["pose"],a["face"]))
                    if a["pose"] in (4,6,7) and a["pose"] not in captures and g.frame-start-phases[-1][0] >= 33:
                        self.shot(f"nota_{case}_{a['pose']}")
                        captures.add(a["pose"])
                    if a["pose"] in (4,6,7):
                        check(a["face"] == direction, case, a, phases)
                elif phases:
                    break
                g.step()
            else:
                raise TimeoutError(g.status())
            check(a["suit"] == 1 and a["face"] == direction and 4 in captures and 7 in captures, case, phases, a)
            check((6 in captures) == (case == "inventario"), case, phases)
            observed[case] = {"sala":g.room, "actor": g.hero, "poses":phases, "final":g.frame-start}
        return observed

    def oeste(self):
        g, i = self.g, self.i
        g.restore("isla_tres_platanos")
        i.paso(145,116,2,tecla="u",mundo=True)
        i.paso(3,83,3)
        i.paso(106,174,130)
        g.click(289,118,True,after=0)
        g.wait(lambda: g.actor(7)["room"] == 130, 3000)
        start = g.frame
        poses, arrival, departure = [], [], []
        control = None
        answered = False
        for _ in range(6000):
            if g.actor(7)["room"] != 130:
                break
            x, y, facing, pose = xyz(g,7)
            if not poses or poses[-1][1:] != (facing,pose):
                poses.append((g.frame-start,facing,pose))
            if g.var(32) == 14 and g.control[1] and not g.var(3) and not g.var(193) and 50 <= g.var(229) <= 58:
                answered = True
                g.key(chr(g.var(229)-1),after=145)
                continue
            if g.control[1] and g.var(32) == 4 and g.actor(7)["moving"] and answered and control is None:
                control = (g.frame-start, g.hero, (x,y))
                departure.append((x,y,g.hero))
                self.shot("herman_control")
                def moved(game):
                    cx, cy = xyz(game,7)[:2]
                    if not departure or departure[-1][:2] != (cx,cy):
                        departure.append((cx,cy,game.hero))
                moved(g)
                g.observers.append(moved)
                try:
                    g.click(194,121,after=0)
                finally:
                    g.observers.remove(moved)
                continue
            path = arrival if control is None else departure
            if not path or path[-1][:2] != (x,y):
                path.append((x,y,g.hero))
            g.step()
        else:
            raise TimeoutError(g.status())
        check(control and control[1:] == ((273,120),(243,118)), control)
        check(arrival[0][:2] == (241,73) and (243,120) in [p[:2] for p in arrival], arrival)
        check(departure[-1][:2] == (241,73) and departure[3][2] != control[1], departure)
        arrival = arrival[:next(j for j,p in enumerate(arrival) if p[:2] == (243,120))+1]
        check(len(arrival) == 32 and len(departure) == 30, len(arrival),len(departure),[p[:2] for p in departure])
        self.shot("herman_fuera")
        return {"control": control, "ida": arrival, "vuelta": departure, "posturas": poses}

    def oreja(self):
        g, i = self.g, self.i
        g.restore("isla_este")
        i.paso(231,96,12)
        i.cabeza()
        i.paso(810,52,69,mundo=True)
        i.paso(310,133,69)
        i.objeto(277,"u")
        g.world(366,58,after=0)
        data = self.video("oreja", lambda: g.room == 12 and g.control[1] and g.var(32) == 4, 5600)
        check([n for _,n in data["salas"]] == [69,12], data)
        return data


if __name__ == "__main__":
    arg = ArgumentParser(description=__doc__)
    arg.add_argument("ruta", type=Path, help="directorio con los estados de la ruta")
    arg.add_argument("--oeste", action="store_true", help="usar la rama del barco hundido")
    args = arg.parse_args()
    with Partida(out=args.ruta) as g:
        if args.oeste:
            Auditoria(g).run(("oeste",))
        else:
            Auditoria(g).run(("acciones","ofrenda","salida","rechazo","truco","choza","fuga","favor","oreja","memos","cumbre","barcas","salidas_claro"))
