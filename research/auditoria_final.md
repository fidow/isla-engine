# Auditoría VGA del regreso y el desenlace

Se amplían [las comprobaciones de finales](fidelidad/cierre-final.md) de 1.3.3. Las etiquetas R remiten al plan de 3fa9686. Una muestra por ciclo equivale a tres pasos de Isla a 30 Hz. Las sondas de Python ejecutan el intérprete de la copia local en estados definidos. Las pruebas C++ recorren el motor de Isla. Las primeras no miden el tiempo de acceso al disco ni capturan el monitor. Las segundas acreditan regresiones y partidas.

## R129 y R95 · Cámara de los reintentos

**Corregido.** [Carga de SC 125](auditoria_final_camara.py) ejecuta 2CA8, 2AB4, 865E, 1570, el guion de entrada de la sala y los guiones globales 5 y 6. Parte de las cuatro salas de combate y vuelve a cada una desde el vuelo. En 16 combinaciones y 1.212 muestras el borde izquierdo permanece en 120 para el astillero y en 0 para el gimnasio, el callejón y el muelle. En el callejón los pies de Guybrush y LeChuck están en (190,134) y (136,134). La versión anterior conservaba un desplazamiento de 24 píxeles. La [cámara del duelo](../game/cinematics/desenlace.hpp) usa el borde medido. [Prueba de puntero y texto](../tests/isla.cpp) en los límites del blanco, junto con [tiempos](tiempos_final.py) y [espuma](espuma.py).

**Queda pendiente** medir la entrada del ratón durante la carga física y los sorteos que preceden a SC 125 en partida libre. Los diálogos, la caché y el repintado de las transiciones se excluyen del reloj de la sonda. Los 16 cruces se refieren a combinaciones de sala de origen y destino, independientes de la probabilidad de cada sorteo.

## R109 · Cabeza del navegante al volver al acantilado

**Corregido.** La [sonda anterior](contraste_final_navegante.py) aislaba SC 137 y suprimía la entrada de la sala. Sus 21–30 pasos no incluían la espera de LS 200. La [nueva sonda](auditoria_final_navegante.py) ejecuta SC 107 cuando procede, conserva las coordenadas, sale de LF 86 y recarga LF 70. Ejercita la cámara, la proyección, SC 17, EN 70, las cuatro llamadas a LS 203, LS 200 y SC 108. Desde 0C0A hasta 0C42 y 0C4F, los 160 casos dieron los intervalos siguientes.

| Zona y mano al iniciar la conversación | Izquierda | Derecha | Frente | Espaldas | Mano al volver |
| --- | ---: | ---: | ---: | ---: | --- |
| 5, ocupada | 57 | 60 | 63 | 63 | Libre |
| 5, libre | 60 | 63 | 63 | 63 | Libre |
| 8, 9 o 12, ocupada | 54 | 54 | 54 | 54 | Ocupada |
| 8, 9 o 12, libre | 24 | 24 | 24 | 24 | Libre |

LS 200 empieza en el paso 12 si está activo el bit 426 y llama a SC 108 en el 45. El bloqueo de SC 156 en la ranura 2 se conserva hasta que termina la maniobra. Verificados posición, dirección, cámara, traje, bit 426, estado de SC 156 y restauración del guion de verbos en cuatro ranuras de SC 137 y dos salidas del retrato. [Corrección](../game/puzzles/laberinto.hpp) y pruebas de [guardado y control](../tests/debug.cpp) y [uso del collar](../tests/laberinto.py). El salto voluntario de Isla conserva el estado final.

**Corregido.** En (143,119) la rampa 9 tiene prioridad sobre el suelo. D17A acepta el punto antes del redondeo de CE06. En LF 52 el punto (141,114) cae sobre la prolongación exterior de la rampa 6 y D2A2 rechaza un polígono invertido. Se ajustó [scriptFloor](../engine/navigation/path.hpp) y se conservó el comportamiento de nearest. La [comparación de rampas](auditoria_final_suelo.py) con [la función de Isla](auditoria_final_suelo.cpp) pasó de 53 discrepancias a cero en 6.670 muestras de 241 rampas de 43 salas. Son 482 extremos, 5.706 puntos interiores de coordenadas enteras y 482 prolongaciones. Se contrasta el área y la posición proyectada. No se presupone que se pueda caminar a cada uno en una partida.

**Queda pendiente** contrastar una conversación completa, con sus tiempos de lectura y cuadros de interfaz durante SC 17. Se omitieron las operaciones de cursor y composición de verbos, el fundido, la parte central del diálogo y el dibujo de la lava. Las zonas de rampa se probaron en estados de entrada fijados.

## R105 y R200 · Camarote y llave

**Corregido.** [El recorrido en la copia](auditoria_final_barco.py) inicia OC 801 con la puerta abierta. Ejecuta la carga de LF 72, el índice de objetos 3256, los trajes, la cámara, B81C y LS 202. Se ordenó volver a cubierta con y sin llave, intentar cogerla y usar la brújula en ambos órdenes. En cada ruta se interrumpió o completó la entrada, inyectando la orden en uno de los diez primeros ciclos. [El recorrido en Isla](auditoria_final_barco.cpp) emplea las teclas y pulsaciones del juego, desde la parada de depuración de la puerta. Las 1.151 muestras de los 50 recorridos coinciden en sala, pies, rumbo, movimiento, borde de cámara, congelación de SC 73 y pose del brillo.

- Antes se aparecía en (249,117) a la izquierda. En el original se parte de (288,111), se gira en (249,113) y se alcanza (249,117) de frente en siete ciclos. La vuelta desde ese reposo por 754 tarda siete ciclos y termina en (93,116), a la derecha. EX retira el traje 51 con SC 74 y EN lo repone con SC 69. El brillo arranca con la pose 6 antes de la orden de marcha.
- Al intentar cogerla desde ese reposo, LS 201 interrumpe la orden en (177,111) a los nueve ciclos, frente a (172,111) en cuatro muestras de intervalo con la marcha anterior. Con el imán se llega a (181,116) en nueve ciclos y la recogida se ordena 21 ciclos después. LS 202 congela el brillo desde la orden y LS 201 desde la alarma. [Movimiento y uso de la brújula](../game/puzzles/iman.hpp), [animación](../game/cinematics/playa.hpp), [prueba de la secuencia](../tests/debug.cpp) y [pared tras recoger la llave](../tests/isla.cpp).

**Queda pendiente** medir desde el clic físico hasta LS 202. Las órdenes se inyectan al entrar en el guion, con los objetos y verbos especificados. El intérprete llega hasta pickupObject y se omite su operación de inventario. La retirada del actor y el fin del bloqueo sí se ejecutan. La prueba de Isla cubre inventario y recarga. No se midió la salida acústica analógica ni el cuadro completo de las literas durante la marcha. Las partidas anteriores a BUNKCLOCK carecen del contador de ocultación. Siguen sin contrastar todas las recargas de la aldea y el posible dibujo de 791.


## R191 · Herman, Carla, Otis, Meathook y Bob en el acantilado

**Corregido.** La [sonda de la vuelta](auditoria_final_tripulacion.py) registra por ciclo las coordenadas, miradas y orden que devuelve B83E, además del hablante, el punto de impresión y cada página tras la división de líneas. El [comparador del motor](auditoria_final_tripulacion.cpp) arranca al terminar la conversación con Bob, con el mismo grupo y el mismo verbo en cada ciclo. Las 5.891 filas de los trece itinerarios coinciden. En la matriz hay ocho rutas de Herman y cinco de la tripulación, incluidos ambos grupos sin Bob, llamadas manuales y automáticas, y saludos interrumpidos y completos.

- LS 205 y 207, con Bob. Herman aún camina cuando llama en el ciclo 21. Guybrush gira en el 26. Ambos se vuelven en el 156. Aunque se haya pulsado la llamada del menú en el 160 o 165, LS 207 empieza en el 169 y sustituye el texto. En el 186 Herman y Bob están en (15,116) y (2,122). El primer ofrecimiento se consume al mostrarlo, también si se elige preguntar por la cabeza.
- LS 205, sin Bob. Herman llega a (57,98) y gira dos veces. El bit 118 evita que se lean en voz alta las opciones 0326, 036A, 03C1 y 042D. Tras una espera se muestra la misma frase de 042D en los cuatro casos.
- LS 206 y 208. Carla llega a (94,98), Otis a (79,98) y Meathook a (64,98). Sus entradas empiezan en los ciclos 11, 17 y 25. El primer saludo es del 38. El menú del 85 admite responder mientras los otros hablan. Al salir, la despedida de Otis conserva el anclaje inicial y desaparece al dejar él la escena. El guion anterior dejaba personajes visibles después de su salida.
- Los textos recuperan dos signos ™ comprobados al maquetar los originales. [Diálogos](../game/dialogues/playa.json), [transiciones y marchas](../game/cinematics/raiz.hpp), [rutas de omisión y variantes](../tests/debug.cpp) y [pies en la llegada](../tests/isla.cpp).

**Límites de la prueba.** LS 201 se acorta después de colocar a Bob. Los verbos entran en la ranura de entrada del intérprete, sin simular el movimiento del cursor. No se dibujan glifos ni se carga la sala siguiente. Las partidas completas comprueban además dos rutas usando el teclado y el ratón del juego. Aún falta cotejar los fotogramas de los trajes en cada paso y el color de los píxeles de los textos.

## R95 y R129 · Bolsa, selección y reintentos en una partida

**Corregido.** Los [desvíos sobre la partida íntegra](auditoria_final_partida.py) conservan la carga, los mandos y las ranuras. En ocho puntos se cotejaron los identificadores de la lista y los propietarios. Guybrush trae 497 y 783 desde Mêlée hasta la última respuesta en la boda. Al quedar atrapado y al recuperar el control solo tiene 497. La botella recogida es 907 y sigue con él hasta los créditos. [Bolsa del combate](../game/cinematics/desenlace.hpp) y [selección de objetos](../game/rooms/costa.hpp), con pruebas en [Isla](../tests/isla.cpp) y [las rutas](../tests/recorrido.cpp).

- En los 14 puntos de borde, pasar el ratón por la fila podía asignar 907 a Var[108]. Tras pulsar Usar, el cambio de Var[110] a 130 y la posterior ejecución de SC 129 solo se observaron entre X 176 y 257 e Y 160 y 167, incluidos. Se ensayaron los doce verbos por teclado. Usar monedas con el rival da «Eso no parece funcionar.».
- También funciona Usar sobre la botella del suelo y a continuación sobre el rival. El segundo clic provoca la recogida y el ataque. Un clic secundario sin seleccionar no recoge la botella ni dispara contra el rival. Se retiraron ambos atajos.
- Dejando pasar varios turnos se visitaron los cuatro destinos y se verificó la cámara, la permanencia de la cerveza y la ejecución de SC 129 al elegirla. Las coordenadas están en píxeles de la sala. El clic se da en píxeles del monitor.

| Sala | Borde | Guybrush | Rival | Clic probado |
| --- | ---: | --- | --- | --- |
| 59, primer turno | 120 | 297,106 | 243,104 | 117,91 |
| 32 | 0 | 190,134 | 136,134 | 136,106 |
| 83 | 0 | 185,121 | 140,121 | 140,93 |
| 43 | 0 | 186,133 | 124,133 | 124,105 |

En un retorno al astillero tras pasar por otra sala el rival se planta en (230,105). El ensayo de los 16 cruces de SC 125 sigue siendo independiente de este recorrido. La nueva sonda conserva los dos registros de azar por visita. No se ha sincronizado con Isla la latencia de carga de cada recurso ni se ha deducido la probabilidad del siguiente destino a partir de una sola partida.

## R133 y R135 · Retrato, fuegos y créditos

**Corregido.** [Guiones y registro del retrato](auditoria_final_fuegos.py) y [reproductor de Isla](auditoria_final_fuegos.cpp). Se han restituido el orden de los sorteos de LS 200, LS 202, SC 159 y SC 160, el intervalo de un ciclo antes de sortear la siguiente espera y el uso de los dos registros compartidos. Cuatro semillas con figuras visibles y otras cuatro con figuras ocultas dan 4.800 comparaciones por ciclo de posición, pose, orientación, paleta, órdenes y registros. A ello se suman 300 ciclos capturados en cada una de dos partidas, con posición, pose, orientación y registros coincidentes. En la primera se contaron 16 figuras desde (1016499826,976315708) y en la segunda 15 desde (1276525855,1000929998). Para reproducir las dos capturas se proporcionan los intervalos reales leídos de Var[11], limitados a 15. El juego usa el intervalo nominal de seis.

**Corregido.** SC 127 conserva SC 160 en los créditos. De ocho instantes distintos de respuesta al final, seis dejaron SC 159 congelado en estado 130, con SC 160 esperando y los registros inmóviles durante 505 cuadros. En dos, retrasando 81 y 111 cuadros la respuesta, el sorteo siguió activo sin mostrar las figuras. La [observación del controlador en tres partidas](auditoria_sonido_rutas.md) separa las órdenes de los efectos audibles. En dos se observaron 61 arranques de SC 159 por partida en LF 0 y en la tercera quedó congelado. En ninguna hubo efectos activos en este tramo.

[Retrato](../game/cinematics/retrato.hpp), [fuegos](../game/cinematics/fuegos.hpp), [enlace de la cámara](../game/cinematics/desenlace.hpp), [guardado opcional de la fase](../game/partida.hpp) y pruebas de ambas ramas y de recarga durante 225 pasos en [la prueba de depuración](../tests/debug.cpp) e [Isla](../tests/isla.cpp). El cotejo arranca con los registros de la entrada, sin inferir que los sorteos anteriores al retrato vayan sincronizados en una partida libre de cada motor.

## R173 · Collar del navegante

La [medición de SC 138 en partida](auditoria_mar.md) incluye Usar 312 y combinarlo con la tinta. Al equipar en una misma zona se observan 20 ciclos con el traje 51 y dos previos si Guybrush aún debe girar. Al borde de las zonas en (110,84) se omiten los 20 ciclos si el actor 12 cae fuera de la zona de Guybrush. La misma nota cubre la transición de SC 75 a SC 69. Sigue pendiente el cotejo de la mezcla analógica de esa escena en el equipo de origen.

## R93 y R131 · Muelle, calle baja, iglesia y altar

**Corregido.** [La sonda de la partida](auditoria_final_boda.py) compara el teclado, el ratón, las posiciones y las capturas con [la simulación por ciclos](auditoria_final_boda.cpp). Los cuadros se cotejan en los seis bits altos de cada canal VGA y se aparta un cuadrado de hasta 21 por 21 píxeles alrededor del puntero. La sonda no sustituye los objetos ni los mandos de la partida. Se usaron dos llegadas desde la boca de la cabeza y tres partidas desde el principio. Estas últimas fueron T-CMO continua, T-OMC con recargas y H-MCO con recargas.

**LF 83.** Por la izquierda Guybrush llega a X −25 en el ciclo 14, vuelve a X 8 en el 18 y en el 19, X 16, aparece el aviso en (130,50). Sus 387 píxeles blancos se ven durante 23 ciclos dentro de los 1.031 píxeles de texto y contorno. Var[3] aún conserva durante un ciclo la cadena que ya se ha borrado. El guion anterior evitaba salir del encuadre y no volvía caminando al mostrar el aviso.

- Por la derecha llega a (345,121) en 33 ciclos y por la izquierda en 60. Al ciclo siguiente se da la vuelta, seguido por el pirata diez ciclos después. La primera llamada se imprime en movimiento diez veces y la siguiente siete. Las posiciones, las miradas de Guybrush, las frases visibles y la apertura del menú coinciden en los 117 ciclos por la izquierda y 90 por la derecha. Se eligió una respuesta al aparecer el menú, sin esperar otros once ciclos a que se borrase Var[3].
- Tras las cuatro elecciones, el gesto empieza a los 33, 29, 29 y 27 ciclos de la primera frase. Contando la pose 6 como ciclo cero, en el 35 se corta al pirata. En el 54 se ve la mancha. El pirata sale a la derecha en el 55 y se retira en el 64. La frase de Guybrush empieza en el 70. Son 402 muestras por partida incluyendo lectura, poses de Guybrush, desplazamiento del pirata, mancha y salida. Se comparó además la imagen del menú del muelle en las cinco partidas sin diferencias.
- [Implementación de LS 204 y LS 205](../game/cinematics/boda.hpp), [ensayo nativo](../tests/debug.cpp) y [recorrido web](../tests/boda.py). Los tiempos bajo carga física del sistema y la pose de la boca en cada intervención quedan fuera del cotejo.

**LF 35 y 34.** Al pasar por 863 se aparece de frente en (437,108) y el invitado también mira al frente en (240,128). La calle conserva los dibujos 462–471 que quedaron encendidos. El valor observado en las dos primeras partidas fue 704, correspondiente a 468, 469 y 471. En las otras tres, 25, 41 y 43, también conservados desde la salida del despacho. Las cinco capturas de la calle a la llegada coinciden. [Luces de la calle](../game/rooms/pueblo.hpp) y [guardado opcional](../game/partida.hpp) conservan los diez indicadores y el tiempo hasta el próximo cambio. La [regresión lucesDeCalle](../tests/debug.cpp) comprueba cuatro salas, espera 1, 42 y 450, los límites del campo, las cargas del formato anterior y el primer cambio después de restaurar. Las partidas anteriores al campo no permiten recuperar las luces que había al guardar.

El [desvío de las puertas](auditoria_final_partida.py) registra el aviso de 458 al caminar hacia 459. En 447, dos clics primarios dejan la puerta cerrada, los tres secundarios abren, cierran y abren, y el último primario entra. Durante las cinco primeras órdenes los pies quedan en (544,101), de espaldas. La [prueba del regreso](../tests/recorrido.cpp) incluye la apertura explícita de 447.

**Bolsa.** La última columna con tinta de «172 doblones», «botella mágica de seltz» y «cerveza de raíz» fue 241, 294 y 256. El original acepta respectivamente 242, 295 y 257. Se midieron 72 puntos en LF 83, 35, 34 y 59, con Var[108] y Var[110], los doce verbos de 783 y ocho combinaciones entre 497 y 783. Ahora las [filas de 8 píxeles](../game/cinematics/desenlace.hpp) se utilizan desde el regreso y la [selección de mandos](../game/rooms/costa.hpp) admite también el número de la fila. Al pulsar Usar con ambos objetos, en cualquier orden, se obtiene «Ahora no.». Dar produce «Eso no parece funcionar.». Volver a elegir el mismo objeto cancela la orden.

**LF 78.** [LS 201, LS 200 y LS 203](../game/cinematics/boda.hpp) conservan la máscara de la cortina, la cabeza de espaldas tras el giro, el orden de las velas respecto a 974, la marcha y la posición de las opciones. El inventario sigue a la vista durante el sermón. En los cinco ensayos se sincronizaron las velas y los dos registros una sola vez, al terminar el primer ciclo. A partir de ahí el motor reproduce los ocho sorteos de LS 200. Desde el ciclo 129 se añade antes el sorteo de SC 156, que se había congelado al entrar. La sonda compara los registros, el estado de las velas, las posiciones y la dirección en los 765 ciclos. El contador 5978 da 183, 72, 195 y 174 unidades al iniciar las páginas en los ciclos 22, 53, 65 y 98. Se borra en el 127 y el menú se dibuja en el 128.

En 125 de 125 capturas durante la aparición, el cruce y la salida del invitado coinciden las filas 96–199, incluidos el cuerpo, la superposición con Guybrush y el menú. En 122 coincide además el resto de la imagen. Las tres restantes contienen 17, 14 y 25 píxeles de la fase anterior del fondo en el primer cuadro de menú. El programa guarda esos recuentos por separado. De los 765 cuadros coinciden 745 por completo. Las otras diferencias aparecen durante el inicio de la carga, los primeros cambios de luces o en la transición entre páginas. El muestreo se hace al cambio de Var[11] y puede captar un barrido en curso. No se ha igualado el barrido de salida. Los resultados no certifican cada píxel del primer plano del altar. [Prueba del cruce](../tests/isla.cpp) y [ciclos de la iglesia y el altar](tiempos_final.py).

## LF 39. Barridos y reposo de espaldas en 1.3.19

**D145.** En H-CMO-continua-f, cueva_2_1, el clic en (318,53) sitúa al personaje en (326,53). Al llegar la cámara a 320, la primera franja conservaba el escalado del cuadro anterior. El motor lo reiniciaba al recortar por la izquierda. Antes se alteraban 86 píxeles entre (1,28) y (14,52). Al conservar la franja, coinciden los 355 cuadros de los seis barridos de esa partida. [Regresión en ambos sentidos](../tests/debug.cpp).

La [sonda](auditoria_final_cuevas.py) restaura el mismo punto para probar las dos alturas. De las 24 partidas, 23 aportaron barridos. En 35 intentos no se cruzó la pantalla. Los [133 barridos medidos](fidelidad/barridos-1.3.19.csv) suman 8.841 cuadros. Se comparan 320 × 144 píxeles a seis bits por canal, excluyendo el área del cursor. Coinciden 8.813 en la muestra central, 26 un refresco después y dos a los dos refrescos. Cuatro lecturas de paleta requirieron esperar a que estuvieran escritos los 16 índices de la misma fase. El CSV contiene el SHA-256 de los resúmenes binarios concatenados de cada secuencia. La coincidencia visual tras alinear los refrescos deja pendiente la igualdad temporal exacta.

**D144.** Se midieron 21 estados dos veces, con y sin consultar el objeto 311. En 20 ya estaba activa la acción facial 5. En el restante pasó de 1 a 5 solo al consultar la guía. El [dibujo del motor](auditoria_final_cuevas.cpp) con la acción inicial fija difería en 41 de 42 imágenes. Con la acción observada en la copia coinciden 42 de 42. La consulta en el motor y la conservación de la expresión al guardar tienen pruebas internas en debug.cpp. Los barridos se midieron antes del cambio facial y los seis de H-CMO-continua-f se repitieron después.

Compilar la sonda como prueba_isla. El reposo usa las marcas de colores del primer comando.

```sh
python -B -X utf8 research/auditoria_final_cuevas.py build/cc49c.exe build/partidas --todas --salida build/privado/colores46 --casos colores reposo
python -B -X utf8 research/auditoria_final_cuevas.py build/cc49c.exe build/partidas --todas --salida build/privado/todas49 --casos barridos --ambas
python -B -X utf8 research/resumen_barridos.py build/privado/todas49 build/barridos.csv
```

## D143 y D154. Subida al arco de regreso a la iglesia

En 1.3.20 se sustituyó la espera de 22 pasos por la subida de LS 205 y la marcha de EN 34. En las [24 partidas](fidelidad/escalera-1.3.20.csv) se compararon 28 estados de la calle baja, contando el inicial y 27 avances, y cuatro de la alta. El protagonista cruza el arco detrás de la piedra y pasa por (762,129), (757,128), (752,128) y (750,128). Coinciden sala, posición, dirección, escala y cámara en 768 muestras. Los recortes de 21 × 26 píxeles suman 419.328 píxeles RGB iguales a seis bits por canal. Las dos huellas de cada fila resumen los 32 SHA-256 binarios concatenados de esos recortes.

La [sonda de la copia](auditoria_escalera.py) restaura la invitación, elige la tercera respuesta y pulsa en (160,76) en coordenadas de la sala. El [motor](auditoria_escalera.cpp) comienza en el punto de depuración posterior a la conversación. La comparación empieza al activar LS 205. Al cambiar de sala se toma el primer refresco en que las bandas de fondo 245–259 y 298–311 coinciden con la vista estable de la propia copia. En tres casos hizo falta un refresco y en los otros 21 hicieron falta dos. Se excluye la duración de la carga en negro.

**D154 abierta.** En H-MCO-continua-k y H-MOC-continua-i, la primera imagen completa de LF 34 aún conserva (0,1) en DS 3235h y 4E06h mientras el motor ya admite órdenes. El siguiente ciclo presenta (1,1). Falta comprobar la aceptación efectiva de una orden durante ese refresco. La sonda mantiene la comparación estricta de ambos indicadores y termina con error en esos dos casos. Las [pruebas internas](../tests/debug.cpp) cubren la trayectoria y el momento en que vuelve el control en Isla.

Compilar la sonda como prueba_debug. Para las demás partidas sustituir el directorio de entrada y el de salida. El archivo escalera.json conserva las muestras, el control y las dos huellas por cuadro.

```sh
python -B -X utf8 research/auditoria_escalera.py build/st50c.exe build/partidas/H-CMO-continua-f --salida build/privado/H-CMO-continua-f-gate
python -B -X utf8 research/auditoria_escalera.py build/st50c.exe build/partidas/H-MCO-continua-k --salida build/privado/H-MCO-continua-k-gate
```

## D154. Recepción de Abrir en la entrada a LF 34

La [prueba de entrada](auditoria_control_iglesia.py) tomó dos instantes por partida. En (762,129) aún no había imagen y el par de control era (0,1). En (757,128) ya se veía la calle y el par era (1,1). Se usó una instantánea en memoria sin el refresco adicional de Partida.restore y se verificaron reloj, posición e indicadores al recuperar cada muestra.

En los [12 ensayos](fidelidad/control-iglesia-1.3.21.json) se pulsó O durante un refresco al inicio, se omitió o se pulsó tras 45 refrescos. Después se hizo clic en (544,95). El motor se inició en la misma coordenada de marcha. Ambos terminaron en (544,101), de espaldas. La puerta se abrió en los ocho casos con tecla y quedó cerrada en los cuatro sin tecla. Por tanto, el cero de 3235h no prueba por sí solo que se pierda la pulsación. Sigue sin aislarse la duración de esa fase cuando ya se ve el primer cuadro. Tampoco se ha probado el clic directo durante el cambio.

Compilar [la sonda](auditoria_escalera.cpp) y ejecutar desde la raíz del proyecto.

```sh
python -B -X utf8 research/auditoria_control_iglesia.py build/st51b.exe build/partidas --salida build/privado/control51d
```

## D154. Botones antes de presentar la calle en 1.3.22

[La comparación ampliada](auditoria_control_iglesia.py) sitúa el puntero en (64,95) antes de entrar en LF 34. En cada partida se prueban ambos botones, ausencia de clic, clic secundario tardío y los tres casos de teclado. El motor usa la vista anterior hasta presentar la primera imagen. Antes aplicaba la cámara de LF 35 al clic y terminaba en (277,106). La [regresión](../tests/debug.cpp) exige que ambos botones conserven la marcha hacia (750,128) cuando todavía no se ha dibujado LF 34. El teclado sigue activo.

**26 de 28 resultados iguales.** [Registro de las cuatro fases](fidelidad/control-iglesia-1.3.22.json). En negro coinciden los 14 resultados. En la primera imagen completa de H-MOC-continua-i, muestra 668036, el protagonista sigue en (762,129) y la copia ignora ambos botones. Isla ya camina hasta la puerta. En H-MCO-continua-k, muestra 627723, está en (757,128) y ambos juegos aceptan ambos botones. El clic tardío funciona en los cuatro casos. D154 permanece abierta. La sonda informa de las diferencias y sale con error si aparecen. No se ha añadido una espera artificial de carga.

Compilar la sonda de la escalera y ejecutar el mismo comando del apartado anterior con el ejecutable actualizado. En cada inicio se registran partida, espera previa, número de refresco, Var[11], indicadores, posición y número de componentes de color distintos de cero. La sonda comprueba estos puntos de partida antes de enviar la orden, sin elegir la fase por su resultado.
