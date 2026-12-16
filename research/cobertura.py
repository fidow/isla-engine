"""Registro de trazabilidad. Sólo se usa fuera de la compilación."""
from pathlib import Path
from collections import Counter
import csv,hashlib,io,re,sys

root=Path(__file__).resolve().parents[1]
src=root/'src/salas'
files=sorted(src.rglob('*.sc'))
blocks={}
for path in files:
    room=int(next(p[3:] for p in path.parts if p.startswith('LF_')))
    key=(room,path.stem)
    if key in blocks:raise ValueError(key)
    blocks[key]=path
if len(blocks)!=1649:raise ValueError(f'Inventario inesperado de {len(blocks)} bloques')

links={}
def partial(room,names,code,feature):
    for name in names.split():
        name=re.sub(r'^([LOS]C|LS)(\d+)$',lambda m:f'{m[1]}_{int(m[2]):04}',name)
        key=room,name
        if key not in blocks or key in links:raise KeyError(key)
        if not (root/code).is_file():raise FileNotFoundError(code)
        links[key]=(code,feature)

coast='game/rooms/costa.hpp'
town='game/rooms/pueblo.hpp'
kitchen='game/rooms/cocina.hpp'
island='game/rooms/isla.hpp'
landing='game/cinematics/playa.hpp'
partial(20,'EN LS201 LS202',landing,'Llegada, mono, visita de Herman y despertar')
partial(20,'OC269 OC270 OC271 OC272 OC273 OC276 OC278 OC290 LS200 LS203',landing,'Playa, plátano, barca sin remos y aviso')
grove='game/cinematics/mono.hpp'
atlas='game/rooms/archipielago.hpp'
river='game/puzzles/charca.hpp'
peak='game/cinematics/cumbre.hpp'
partial(15,'OC185 LS203',atlas,'Subida a la terraza por los peldaños')
partial(16,'EN OC246 OC247 OC248 OC249 OC291 LS201 LS202',atlas,'Terraza, escultura, primera nota, lectura y enlaces')
partial(11,'EN LS204 LS205',peak,'Cajas de paso, caída, falsa ventana, rebote y cierre del saliente')
partial(11,'OC122 OC123',atlas,'Camino de vuelta y examen de la roca inicial')
partial(20,'SC45',peak,'Dos aves y límites por sala')
partial(4,'OC52',atlas,'Entrada al cauce por el camino inferior')
partial(15,'EN LS201 LS202 SC44',river,'Animaciones del cauce y aspecto tras la restitución del agua. Falta el inicio de la secuencia.')
partial(15,'OC163 OC186 OC190 OC295',atlas,'Roca, nota y dos caminos de regreso al centro')
partial(40,'EN LS200 LS201 OC572 OC584',river,'Terreno, agua animada y respuestas en la charca')
partial(40,'OC582',atlas,'Cuerda accesible en la orilla con agua')
partial(20,'SC165',river,'Saludo, preguntas y límite de intentos en la charca')
partial(10,'SC34',atlas,'Traslado entre mapas con desplazamientos de coordenadas')
partial(1,'EN OC17 OC18 OC46 OC71 OC72 OC293 OC296 LS201',atlas,'Tres playas, desembarco, botella y notas')
partial(2,'OC24 OC25 OC29 OC30 OC31',atlas,'Bordes del sur')
partial(3,'EN LS200 OC34 OC35 OC36 OC37 OC38 OC40 OC41',atlas,'Mapa oeste, playa y acceso al fuerte')
partial(4,'EN OC47 OC48 OC49 OC50 OC51 OC53 OC54 OC55 OC56 OC57 OC58 OC61',atlas,'Sectores centrales, charca y bordes')
partial(5,'EN OC42 OC63 OC65 OC66 OC68 OC69',atlas,'Mapa este, playa y charca')
village='game/cinematics/aldea.hpp'
partial(6,'OC78',atlas,'Entrada al poblado')
partial(25,'LS203 LS205 LS206 OC972',village,'Ofrenda, rechazos, bloqueo de salida y apertura de ambas puertas')
gate='game/puzzles/explanada.hpp'
partial(25,'LS218',village,'Herman en el poblado cuando se sale con el recogeplátanos')
partial(20,'SC92 SC93 SC94 OC277',village,'Conversación, intercambio del recogeplátanos, salida y examen de la llave')
partial(69,'SC91',gate,'Uso de la llave en la oreja y apertura de la boca')
partial(86,'EN LS200 LS201','game/dialogues/navegante.hpp','Primer plano, mirada y entrega')
partial(25,'SC137 SC138 OC312','game/dialogues/navegante.hpp','Negociación, permiso y equipamiento del collar')
caves='game/puzzles/laberinto.hpp'
partial(25,'SC100','game/dialogues/navegante.hpp','Examinar en primer plano sin iniciar conversación')
partial(10,'SC63',coast,'Cerrar la vista del navegante al pulsar')
partial(86,'EX',landing,'Reponer el dibujo de la sala y los controles al cerrar el primer plano')
partial(39,'LS212',caves,'Primera indicación compartida con el uso manual del navegante')
partial(65,'LS200',caves,'Guardar el navegante al alejarse de la cueva')
partial(70,'LS200',caves,'Espera y retirada del navegante al llegar al acantilado')
partial(65,'OC732',landing,'Bifurcación por la botella entre laberinto y acantilado')
lights='game/cinematics/luces_cueva.hpp'
partial(65,'SC169 SC170 LS204',lights,'Dos ciclos de color y umbral del centro de cámara')
partial(65,'EX',lights,'Restauración de la paleta al salir del pasillo')
partial(39,'LS210 OC526 OC528 OC529 OC530 OC531 OC532 OC534 OC536 OC537 OC539 OC541 OC543 OC544',caves,'Inspección de detalles con reacciones acumuladas y desplazamiento según la pieza')
partial(39,'OC545 OC546',caves,'Setas con descripción independiente y rechazo al tocarlas')
partial(39,'EX',lights,'Retirada de ambos ciclos del laberinto al salir')
partial(65,'SC171 SC172',coast,'Colores de los verbos y del inventario al entrar y salir de las cuevas')
partial(39,'EN LS200 LS201 LS202 LS203 LS204 LS205 LS206 LS207 LS208 LS209 OC507 OC508 OC509 OC510 OC538 OC905 OC906 SC106',caves,'Composición, cruces, guía, salidas y progreso')
partial(25,'LS211 LS212 OC957 OC959 OC960 OC961 OC962 OC963 OC164',village,'Chozas vacías, visitas repetidas, puerta reforzada y observación de Herman')
partial(25,'LS215 LS216 LS217 OC310',village,'Poses de espera, segunda conversación y examen del grupo')
partial(25,'SC101 SC107 SC108 SC109 OC311 LS213 LS214',village,'Entrega del folleto, indicaciones y uso de la cabeza')
ghosts='game/cinematics/fantasmas.hpp'
partial(70,'OC746 OC747 OC748',ghosts,'Examinar el barco y embarcar')
feather='game/puzzles/pluma.hpp'
magnet='game/puzzles/iman.hpp'
partial(72,'EN LS200 LS201 LS202 OC754 OC755 OC758 OC759',magnet,'Visita jugable, alarma, brújula, llave y puerta')
partial(74,'EN LS200 LS201 LS202 LS203 OC766 OC767 OC768 OC769 OC770 OC771 OC775',magnet,'Rata, plato, grog, manteca y salida')
partial(71,'EN LS200 LS201 LS202 OC512 OC522 OC527 OC749 OC750',magnet,'Guardia dormido, herramientas y salida')
partial(77,'OC803',ghosts,'Chirrido, manteca y apertura de la puerta')
partial(75,'LS200 OC783',feather,'Apertura con herramientas e inspección de la raíz')
partial(77,'OC804',feather,'Escotilla de la cubierta')
partial(73,'EN LS200 LS201 OC760 OC761 OC762 OC763 OC764 OC765',feather,'Paso entre cubierta y bodega, literas, cosquillas y jarra')
partial(75,'EN LS201 LS202 LS203 LS204 OC776 OC777 OC778 OC779 OC780 OC781 OC782 OC784',feather,'Animales, pluma, inspección de la carga y retorno')
partial(77,'EN SC69 SC75 LS200 LS201 LS202 LS203 LS204 LS205 LS206 LS207 OC801 OC805 OC806 OC818',ghosts,'Llegada, collar, tripulación, excusas, huida, puerta y salida')
wedding='game/cinematics/boda.hpp'
partial(83,'LS204 LS205',wedding,'Muelle de la cuarta parte, cuatro respuestas y desvío de la izquierda')
partial(35,'LS205 LS211 LS212 LS213',wedding,'Arco, invitación, preguntas por el disfraz y salida del espectro')
partial(34,'OC441 OC445 OC447',wedding,'Desvíos y paso a la iglesia por la puerta')
partial(78,'EX OC819 OC820',coast,'Visita temprana a la iglesia, dos salidas y fin de la música')
partial(78,'EN LS200 LS201 LS202',wedding,'Ceremonia, luces, cuatro respuestas y tiempo de espera')
partial(45,'EN LS200 LS201',wedding,'Conversación de la boda y continuación en desenlace.hpp')
finale='game/cinematics/desenlace.hpp'
partial(78,'SC122 SC123 SC124 SC125 SC126 SC129 SC130 SC131 SC133 SC134 SC144 SC148',finale,'Viaje sobre el mapa, astillero, tiempo de reacción, reintento local, repetición y reencuentro')
partial(59,'OC907 OC924',finale,'Recogida, examen y uso de la cerveza en el astillero')
partial(89,'EN SC127 SC135 SC142 SC143',finale,'Conversación con Elaine, gestos, Stan y Herman, tarjetas de créditos')
partial(83,'SC140',finale,'Secuencia musical de los temas 117 y 118')
home='game/cinematics/raiz.hpp'
partial(70,'LS205 LS207',home,'Regreso alternativo con Herman y llamada al alejarse')
partial(70,'LS206 LS208 LS209 SC128',home,'Tripulación, saludo interrumpible de Bob, rótulo y llegada a Mêlée con el barco disponible')
partial(70,'SC167 LS201 LS204',home,'Regreso con la raíz y conversación sobre la boda')
partial(25,'SC103 SC168 LS207 LS208',home,'Entrega, encuentro con el mono, botella y retorno al acantilado')
partial(70,'EN LS203 OC745',caves,'Llegada, luces y regreso al pasillo')
partial(65,'EN LS201 LS202 LS203 OC731',gate,'Entrada, salida y primera observación de las setas')
partial(5,'OC64',atlas,'Entrada a la explanada desde el este')
partial(12,'EN LS202 LS203 LS204 LS205 LS206 LS207 OC62 OC138 OC139 OC141 OC142 OC143 OC144 OC149 OC157 OC158 OC159 OC160 OC958',gate,'Nariz, mono, puerta, observaciones y salidas')
partial(69,'LS200 LS201 LS202 OC733 OC734 OC735 OC736 OC737 OC738 OC739 OC740 OC741 OC742 OC743 OC744',gate,'Mini-ídolo, otros ídolos, cabeza, oreja y salida')
partial(25,'EN LS200 LS202 LS204 LS209 LS210 OC300 OC303 OC308 OC309 OC975 SC99 SC102',village,'Fruta, encuentro, espera y traslado a la choza')
partial(27,'EN LS200 OC294 OC313 OC314 OC315 OC316 OC317 OC318 OC319 OC320 OC321',village,'Nota, calavera, tabla y fuga al mapa norte')
partial(6,'EN OC70 OC75 OC76 OC77',atlas,'Mapa norte y playa')
partial(20,'OC292 SC161 SC162 SC163 SC164',atlas,'Lectura de notas y archivo de memos')
partial(40,'OC297 OC575 OC583',atlas,'Nota en la charca seca, cuerda fuera de alcance y regreso')
partial(80,'OC842 OC847',atlas,'Cuerda del fuerte y vuelta al mapa')
gap='game/puzzles/grieta.hpp'
partial(2,'OC32',gap,'Punto de entrada y regreso de la grieta')
partial(18,'EN LS200 LS201 LS202 LS203 OC73 OC74 OC114 OC115 OC161 OC252 OC253 OC256 OC257',gap,'Tres niveles, cuerdas, ascenso, descenso, remos y retorno al mapa')
partial(2,'LS200 LS201 LS202 LS203',grove,'Recorrido del mono en el mapa y entrada al claro')
partial(21,'EN EX LS200 LS201 LS202 LS203 LS204 LS205 OC279 OC280 SC43',grove,'Encuentro, subida, entregas, hambre y seguimiento')
partial(2,'EN OC26 OC27',landing,'Mapa a pie y retorno a la playa')
partial(10,'SC1',coast,'Selección de pistas musicales')
partial(10,'SC25 SC26',coast,'Cambio de estado y sonido al abrir o cerrar puertas y armarios ya conectados. Pendientes las clases y otras parejas de objetos.')
partial(10,'SC141','game/dialogues/vigia.hpp','Variaciones del apellido')
partial(38,'EN LS200 LS201 LS203','game/rooms/mirador.hpp','Primera entrada y presentación')
partial(38,'LS202','game/dialogues/vigia.hpp','Preguntas al vigía')
partial(38,'OC494 OC496 OC498',coast,'Escaleras, camino y vigía')
partial(38,'SC117','game/cinematics/barco.hpp','Primera salida del bar')
partial(33,'OC435 OC436 OC437 OC438',coast,'Salidas, puerta y cartel')
partial(28,'EN LS200 LS204 LS206 LS207 LS208 LS210',town,'Ambiente inicial y animaciones')
partial(28,'LS201 OC334',coast,'Cámara y cortina')
partial(28,'LS205 LS211 LS212 LS216',kitchen,'Ciclo del cocinero')
partial(28,'LS203 LS214 LS215 LS218 OC322 OC323',coast,'Acceso a la cocina y salida')
partial(28,'OC329 OC353 OC356 OC365 OC368',coast,'Respuestas de la chimenea y mesas')
pub='game/dialogues/taberna.hpp'
faces='game/dialogues/mesas.hpp'
partial(28,'OC332 OC341 OC344 OC347 OC350',coast,'Inicio de conversaciones y respuestas tras agotarlas')
partial(28,'LS220 LS222',pub,'Jefes, tres pruebas y perro')
partial(28,'LS221',faces,'Colores de los tres interlocutores')
partial(79,'SC88',pub,'Mancomb y las autoridades de la isla')
partial(81,'SC89',pub,'Esteban y la historia de LeChuck')
partial(82,'SC90',pub,'Presentación del vendedor')
for room in [79,81,82]:partial(room,'LS200',faces,'Parpadeo del primer plano')
partial(82,'LS201',faces,'Animación de la insignia')
partial(35,'EN LS200 LS202 LS204 LS206 LS207 LS209',town,'Actores, arco, pasadizos y luces')
partial(35,'EX LS210 OC457',coast,'Reloj y memoria entre visitas')
partial(35,'OC448 OC451 OC452 OC453 OC454 OC455 OC456 OC458 OC460',coast,'Observaciones, puertas y vuelta al muelle')
partial(41,'EN LS200 LS202 LS203 LS204 LS206 LS207 LS208 LS209',kitchen,'Olla, tablón y saltos del ave')
partial(41,'OC324 OC331 OC333 OC378 OC380 OC894 OC901 LS213 LS214',coast,'Puertas, objetos, estofado y condimentos')
partial(48,'LS204 LS205',island,'Subida y bajada del poste')
partial(48,'OC597 OC599 OC600 OC604 OC605',coast,'Salida, poste, cartel y cable')
partial(52,'LS200',island,'Banderines')
partial(52,'LS201 LS203 OC621 OC623',coast,'Cámara, velocidad, carpa y salida')
partial(85,'EN LS201',island,'Mapa y nombres de destinos')
partial(85,'OC864 OC865 OC867 OC868 OC872',coast,'Destinos con ruta de ida y vuelta')

partial(51,'EN LS200 LS202 LS205 LS206 LS207 LS208 OC616 OC617 OC618 OC619','game/rooms/circo.hpp','Hermanos, casco, vuelo y recompensa')
partial(35,'LS218 OC449','game/dialogues/vendedor.hpp','Conversación y compraventa del mapa')
partial(63,'EN SC120','game/dialogues/vendedor.hpp','Lectura del pergamino y pistas de baile')

partial(85,'OC866',coast,'Entrada al cruce del bosque')
partial(58,'EN',island,'Selección de variantes, áreas y capas generadas desde bosque.json')
partial(58,'LS200 LS203 LS204 LS205 OC662',coast,'Acceso, cartel y barranco')
partial(58,'OC666 OC667 OC668 OC669',coast,'Caminos, entradas y comprobación del mapa')
partial(58,'OC656 OC657 OC658 OC659 OC660 OC663 OC670',coast,'Inspección de objetos, raíz y recogida y uso del pétalo')
partial(64,'OC724 OC725 OC726 OC727',coast,'Cartel, placa, X y regreso al mapa')
carla='game/rooms/carla.hpp'
partial(61,'EN LS200 LS201 SC58 SC61 SC113 SC136',carla,'Residencia, presentación, requisitos, combate, recompensa y reclutamiento por conversación o nota')
partial(61,'OC720',coast,'Examinar o hablar con la maestra')
partial(44,'OC721',coast,'Lectura y uso de la camiseta de esgrima')
partial(38,'SC118','game/cinematics/barco.hpp','Escondrijo de LeChuck tras reclutar al primer tripulante')
partial(61,'OC719',coast,'Regreso al cruce desde la casa')
partial(35,'OC459',coast,'Paso al arco de la calle alta')
partial(32,'EN LS200 OC433 OC434 OC953','game/cinematics/callejon.hpp','Entrada, conversación con el sheriff, carteles y salida')
partial(34,'LS203',coast,'Llamada desde el callejón al acercarse')
partial(34,'OC442 OC446',coast,'Regreso y puerta de la tienda')
partial(30,'EN LS200 LS209 LS204 LS206 LS211','game/rooms/tienda.hpp','Tendero presente, salida y compra de espada, pala y menta')
partial(30,'OC401 OC402 OC403 OC408 OC410 LS213',coast,'Puerta y acciones sobre artículos, caja y tendero')
partial(64,'LS200','game/cinematics/tesoro.hpp','Excavación, cambios de cámara y camiseta')
partial(64,'OC729',coast,'Lectura de la camiseta')
partial(10,'SC68',coast,'Registro de pruebas, incluido el robo en game/cinematics/muelle.hpp')
partial(85,'LS200 OC869 OC871',coast,'Detección del peaje, puente y acceso al gimnasio')
partial(57,'EN LS201 LS202 OC635 OC636 OC637',coast,'Bloqueo de zonas, acceso y salidas del puente')
partial(57,'LS200 LS203 LS204 LS205 SC55','game/rooms/puente.hpp','Duende, conversación, peaje y cruce')
partial(43,'OC592 OC593 OC594 OC595',coast,'Exterior del gimnasio, puerta, cartel y caminos')
partial(43,'SC57','game/rooms/gimnasio.hpp','Inscripción, cobro, comprobación y lección de insultos')
partial(88,'SC98 SC110','game/rooms/gimnasio.hpp','Trajes de la clase y combinación de acciones')
partial(88,'SC76 SC77 SC157 SC158','game/dialogues/duelos.hpp','Selección de frases, repetición y rendición')
partial(88,'SC71 SC78 SC79 SC80 SC81 SC84 SC87','game/dialogues/duelos.hpp','Reglas de puntuación y aprendizaje para los duelos')
road='game/rooms/camino.hpp'
partial(85,'LS202 SC111',road,'Viajeros, rutas, selección de rival y regreso al mapa')
partial(49,'LS200',road,'Conversación en el camino y desafío tras entrenar')
partial(88,'SC70 SC72 SC85 SC86 SC97',road,'Inicio, ventana de seis opciones, desplazamiento y salida')
estate='game/rooms/mansion.hpp'
partial(34,'OC440',coast,'Acceso al jardín de la mansión')
partial(36,'EN OC473 OC474 OC475',coast,'Bloqueo de zonas, puerta, salida y caniches')
partial(36,'LS200 LS201 LS202 LS203 LS204',estate,'Capas, comida, aviso y ladridos')
partial(53,'EN OC162 OC630 OC631 OC632 OC633 OC634',coast,'Entrada, inspección, jarrón y puertas del vestíbulo')
office='game/cinematics/despacho.hpp'
partial(53,'LS203 LS204 LS205 LS206 LS210 LS213 LS214 LS216 LS218 LS220',office,'Primera entrada al despacho, sheriff, caída, manual, órdenes, cámara y salida')
partial(53,'OC886 OC889 OC890 OC891 OC892',coast,'Comprobación de la lima e inspección de cuatro objetos')
prison='game/rooms/carcel.hpp'
partial(34,'OC443',coast,'Acceso a la cárcel')
partial(30,'OC409',coast,'Lectura del paquete de menta')
partial(31,'EN LS200 LS201 LS204 LS205 LS207',prison,'Paseo de los presos y luces')
partial(31,'LS202 LS203 OC418',prison,'Primer encuentro, opciones, menta e intercambio del repelente')
partial(31,'OC413 OC414 OC415 OC893',coast,'Salida, celdas cerradas y apertura del pastel')
partial(53,'LS211 LS215','game/cinematics/idolo.hpp','Segundo intento, intercambio de objetos y salto por la ventana')
partial(53,'OC884',coast,'Inspección del ídolo')
meeting='game/cinematics/gobernadora.hpp'
partial(53,'LS212',meeting,'Persecución, cinco explicaciones y llegada de la gobernadora')
partial(23,'SC116 LS200',meeting,'Retrato, parpadeos, tres rondas y regreso al vestíbulo')
pier='game/cinematics/muelle.hpp'
partial(53,'LS217',pier,'Intercepción al abrir la puerta, cuatro respuestas y traslado')
partial(83,'LS202 OC940',pier,'Partida del barco, entrega de la nota y lectura en costa.hpp')
partial(83,'EN SC62 LS201 LS203 OC862 OC863',pier,'Caída, regreso, conversación según pruebas y salidas')
partial(42,'EN LS200 LS201 LS203 LS205 LS211 OC585 OC586 OC944 OC945 OC946 OC947 OC948 OC949 OC950',pier,'Cuerda, inspección, límite de aire, recogida del ídolo y ascenso')
grog='game/puzzles/grog.hpp'
partial(28,'OC373 OC374 OC375 OC376 OC377',coast,'Recogida e interacción con jarras tras completar las tres pruebas')
partial(28,'SC59',coast,'Fragmento del relato del cocinero sobre el secuestro')
partial(41,'LS215',coast,'Llenado en el barril sin animación ni reacción del jarrón')
partial(41,'SC65 SC66',grog,'Desgaste por sala, trasvase y consumo en la aventura')
partial(31,'SC67 LS208',prison,'Dos fugas y desenlaces de la conversación con Otis')
partial(31,'OC416 OC417',coast,'Las dos cerraduras admiten el grog')
fortune='game/rooms/vudu.hpp'
house='game/rooms/meathook.hpp'
partial(29,'EN LS200 LS201 LS202 LS205 LS206',fortune,'Cámara por zona, aparición de la adivina y capas de la tienda')
partial(29,'LS203 LS204 LS210 OC396',fortune,'Conversación, visiones y elevación de la esfera')
partial(29,'OC381',coast,'Puerta y regreso a la calle')
partial(29,'OC382 OC383 OC384 OC385 OC386 OC387 OC388 OC389 OC390 OC391 OC392 OC393 OC395',fortune,'Examinar, abrir y recoger el pollo')
partial(48,'EN LS201 LS202 LS203 LS207',island,'Dos orillas, subida automática, recorrido por el cable y escala')
partial(48,'OC596 OC598 OC602 OC603 OC606',coast,'Casa, poste, uso del pollo y cable de vuelta')
partial(37,'EN LS200 LS203 SC60',house,'Recepción, diálogo inicial, tatuaje, nota y propuesta de capitán')
partial(37,'LS201 LS204 LS206 OC482 OC483',house,'Mecanismos, capas de la jaula y fuego')
partial(37,'OC486 SC49 LS202',house,'Apertura, reacción y descubrimiento del ave')
partial(37,'LS205 LS207',house,'Reclutamiento, retirada y segundo intento')
partial(50,'EN LS200',house,'Primer plano durante el desafío')
partial(30,'LS201 LS202 LS203 LS205','game/puzzles/credito.hpp','Combinación, validación de giros y recogida única de la nota')
partial(30,'OC404 LS207 OC932','game/rooms/tienda.hpp','Manija, vigilancia y vuelta del tendero al tocar la campanilla')
partial(30,'OC411 OC412',coast,'Lectura de la nota y del cartel')
partial(83,'LS200','game/cinematics/viaje.hpp','Llegada de Stan y la tripulación, dos elecciones y entrega de folletos. Tiempos aproximados')
partial(97,'SC119','game/cinematics/viaje.hpp','Título, travesía, selección de objetos en costa.hpp y entrada a la cubierta')
partial(19,'LS200','game/cinematics/viaje.hpp','Discusión de la tripulación antes de entrar al camarote')
partial(19,'OC262 OC266',coast,'Accesos a la escotilla y al mástil')
partial(17,'EN OC250 OC251',coast,'Bandera animada, recogida y regreso a cubierta')
partial(9,'OC109 OC110 OC111 OC112',coast,'Escalera, escotilla, puerta y ventana del entrepuente')
partial(8,'OC93 OC96 OC97 OC107',coast,'Escalera y baúles de la bodega, obtención de vino')
partial(14,'OC175 OC181 OC182 OC183 OC184 OC969',coast,'Armario de cocina, cereal, premio, cacerola y regreso')
partial(14,'LS200','game/puzzles/receta.hpp','Animación alterna del fuego y la olla')
partial(7,'EN','game/puzzles/receta.hpp','Cambio de la zona transitable 10 tras mover el baúl y ruta alternativa')
partial(7,'OC83 OC87 OC91',coast,'Traslado, apertura e inspección del baúl y lectura del papel')
partial(84,'EN','game/puzzles/receta.hpp','Composición del pergamino en diecinueve líneas')
partial(8,'OC94',coast,'Recogida de una porción para la olla')
partial(14,'OC176 SC105 LS201 LS202','game/puzzles/sopa.hpp','Receta, consumo, vapor y despertar')
partial(19,'EN LS206 OC268',coast,'Vista desde cubierta y llegada ante la isla')
partial(19,'LS205 OC261',coast,'Descanso de los tripulantes y puerta del camarote')
partial(7,'LS200 OC80 OC81 OC82 OC85 OC88 OC89 OC90 OC92 OC165 SC145',coast,'Entrada, objetos del escritorio, baúl, armario con llave, cama, diario, marcapágina y salida')
partial(85,'OC870',coast,'Acceso desde las luces al astillero')
partial(59,'EN LS201 SC56','game/rooms/astillero.hpp','Visita, selección de barco, financiación, negociación, carta y compra')
partial(59,'LS205','game/rooms/astillero.hpp','Animación aproximada de las luces del astillero')
partial(59,'OC672 OC673 OC674 OC675 OC676 OC677 OC678',coast,'Descripciones antes y después de comprar el barco')
partial(59,'OC679 OC712 OC671 OC683 OC800',coast,'Regreso al mapa, cartel, máquina, tarjeta y brújula')
out=io.StringIO()
writer=csv.writer(out,lineterminator='\n')
writer.writerow(['sala_de_archivo','bloque','estado','fuente_cpp','alcance_parcial','origen','sha256'])
counts=Counter()
for key,path in blocks.items():
    state='parcial' if key in links else 'sin revisar'
    code,feature=links.get(key,('',''))
    counts[state]+=1
    writer.writerow([*key,state,code,feature,path.relative_to(root).as_posix(),hashlib.sha256(path.read_bytes()).hexdigest()])
report=root/'research/cobertura.csv'
if '--check' in sys.argv:
    if report.read_text('utf8')!=out.getvalue():raise SystemExit('El inventario ha cambiado. Revisar antes de regenerar.')
else:
    report.write_text(out.getvalue(),encoding='utf8',newline='')
print(len(blocks),dict(counts))
