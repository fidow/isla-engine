# Sonido, reloj musical y escenas ligadas a la música

[Síntesis, prioridades y fase de las voces](cierre-sonidos.md#r198) · [salida de audio por plataforma](cierre-sonidos.md#r201).

Los números R identifican la línea de [ROADMAP.md](../../ROADMAP.md) antes de la revisión. Para las entradas compartidas con puzles, textos o cámaras, aquí se comprueba la parte sonora. Las duraciones de escena se expresan en pasos de simulación de 30 Hz y las posiciones musicales en muestras a 44.100 Hz.

- **Comparación directa**. Se ejecutan las rutinas de la copia local en memoria con Unicorn. Las pruebas conservan la planificación, las órdenes de los trajes o las escrituras del controlador que se indican. Se sustituye el acceso al disco y al hardware. El planificador recibe intervalos regulares y el reloj de guion se aproxima a 60 unidades por segundo. El [reloj de guion](../reloj_guiones.md) explica la diferencia con el tiempo físico.
- **Lectura de datos**. Se cotejan instrucciones, parámetros y recursos en los discos. Una asignación al actor no demuestra que esa animación llegue a producir sonido.
- **Prueba de Isla Engine**. Se comprueba la señal calculada, la sincronización de estados o la salida del navegador en el motor nuevo. Una muestra generada por el motor no se usa como referencia acústica de la copia.
- **Límite acústico común**. La edición contiene partituras, efectos y un controlador que escribe a los puertos 388h y 389h. No contiene una grabación PCM de la salida de una tarjeta AdLib. Sin una grabación sincronizada de la tarjeta y su ganancia no se puede certificar igualdad de forma de onda, ataque acústico, mezcla analógica, volumen percibido ni latencia de altavoz. Las duraciones de controlador y los instantes de disparo sí se pueden medir sin ese dato.

## R197 y R198 · Banco de sonido y eventos

**Corregido y comparado con el controlador.** [partituras_ad.py](../partituras_ad.py) ejecuta 12DEF–12F72 y detecta cada vuelta en 12E74. Anota ataque, liberación, canal y 13 registros por nota, incluidos los cinco de cada operador. [prueba_efectos](../../tests/efectos.cpp) devuelve los valores de la [partitura del motor](../../engine/audio/music.hpp). Se compararon las 20 canciones hasta el fin o dos vueltas completas. Las 15.796 notas coinciden, 10.422 de ellas en la primera vuelta. Las 135 notas de las 10.557 editables que no llegan a sonar en el primer pase se explican por la ocupación de los nueve canales. El archivo editable conserva todas las notas.

Se corrigieron el reloj de los temas que usaban un tempo fijo, la selección del primer canal libre, la frecuencia y el nivel del instrumento. El controlador ignora la velocidad del ataque MIDI. El [generador](../../tools/recursos.py) conserva los 40 pulsos de inicio, los intervalos positivos divididos entre dos con mínimo de uno, el avance de cada tema según su byte de tempo dividido por 256 (193/256 en el tema 110) y la frecuencia de 1.193.182/2.521 Hz. Las posiciones absolutas evitan sumar el redondeo de cada vuelta. Los temas 104–107 duran 405.037 muestras cada uno, unos 9,185 s y 276 pasos de juego. Los resultados individuales figuran en [medidas de música](medidas.md#música).

**Efectos comparados.** [audio_ad.py](../audio_ad.py) reproduce las 19.079 actualizaciones de los 70 efectos aislados. Terminan 61 durante la ventana. Los efectos 4, 15, 26, 27, 30, 32, 36, 48 y 66 siguen activos al cortar en la actualización 1.200. Para estos solo se conoce un mínimo de 10,142 s en la prueba aislada. [mezcla_ad.py](../mezcla_ad.py) coteja las 4.900 parejas de efectos y los 1.400 cruces música/efecto. Se conservan las [prioridades](../audio_ad.md#prioridad-y-reloj-compartido), el corte de los efectos al iniciar una canción y su rechazo mientras dure. [efectos_medidos.py](../efectos_medidos.py) añade el primer valor no nulo, el pico y el nivel eficaz **del motor**. Véanse las [70 mediciones](medidas.md#efectos) y las [lecturas de los 125 instrumentos](../audio_ad.md#último-byte-del-instrumento).

### Activaciones y límites

**Activaciones examinadas.** [eventos.csv](eventos.csv) enumera para cada efecto su sala, bloque, desplazamiento y cabeceras C++ con referencia directa. [entradas_ad.py](../entradas_ad.py) verifica las instrucciones en los recursos locales. Hay llamadas o asignaciones para 66 efectos y referencias de juego para 64. Los seis casos restantes se delimitan así.

- El 1 no tiene llamada localizada. De 14 y 66 se encuentran las paradas en SC 89, 0EC4 y SC 105, 0030. No hay un inicio que se pueda fechar en los listados revisados.
- EN 75 precarga 57, pero LS 205 escoge de 1 a 3 y alcanza 54, 55 o 56. No se fuerza un cuarto resultado.
- Los efectos 68 y 71 corresponden a tarjeta 0 en LS 215 de 35 y LS 212 de 41. En la sala 35, tarjeta 0 pide 68 en 0017 sin espera y a los pasos 6, 12, 18, 24 y 30 del bloque de 016F. La tarjeta 3 no pide ninguno en esos tramos. En 41 la prueba directa da 70 para AdLib y 71 para tarjeta 0, ambos en el paso de entrada.

El inventario musical [temas.json](../temas.json) recoge 73 llamadas a los 20 temas. Se comprobaron en los discos las 19 asignaciones de SC 1 y las 73 órdenes de inicio y parada. [sonidos.json](../sonidos.json) recoge 57 asignaciones de 42 efectos en 31 bloques de 15 salas. La hora absoluta en una partida interactiva depende de las órdenes, sorteos, poses, posiciones y ranuras activas. La tabla identifica los puntos de llamada y la sonda de controlador mide el primer registro a partir de la orden. Donde no hay una traza específica de escena abajo, la posición en el guion es evidencia estática y no se atribuye un instante observado en una partida.

**Tarjeta Roland comparada.** [partituras_ro.py](../partituras_ro.py) ejecuta la orden de inicio en 139C9 y la rama del controlador en 138A6–13909 de la copia local. Por cada interrupción se capturan las escrituras de 330h y los incrementos de 1979:0008, con el puerto disponible. Antes de empezar, el controlador envía el cambio de control 123 con valor cero a cada uno de los 16 canales. Se han cotejado 117.796 bytes y 4.641 marcas en las [19 partituras RO](medidas.md#roland), incluidos dos pases si hay bucle. Coinciden los valores y los instantes con los eventos editables, contando la primera interrupción después del inicio. [roland.py](../../tests/roland.py) comprueba en los MIDI el contenido de una sola pasada, 12.424 notas y 2.857 marcas. [partituras.py](../../tests/partituras.py) comprueba las 20 AD y sus 10.557 notas. La selección de tarjeta se ensayó en las salas 8, 35 y 41. No se dispone de una captura de salida de MT-32 ni del altavoz de PC. El sintetizador de juego utiliza AD. El tiempo de las órdenes se contrasta con el reloj nominal del controlador. La respuesta acústica y la latencia en otro dispositivo no se deducen de ese reloj.

**Altavoz y puerto C0h medidos.** [reloj_wa.py](../reloj_wa.py) carga los 90 bloques WA para cada una de las dos ramas, comprueba los cuatro punteros de canal y ejecuta el inicio en 1191B o 11922 y la interrupción en 114BB–1152E. La [tabla de las 270 ejecuciones](medidas.md#altavoz-y-puerto-c0h) separa activación y liberación del recurso. En las dos variantes, 101, 102, 103, 108, 109, 114, 115 y 116 terminan en la primera interrupción sin abrir la salida. Es el caso de la iglesia con el 103. La música 110 se activa en la segunda interrupción y termina en la 16.909. Las versiones de 117 terminan en 13.076 y 13.027. Además se ensayó la ruta mixta del controlador 1213C, precargando la segunda tabla WA para los efectos y la cabecera AD con la marca 80h para la música. Se midió su primer registro de amplitud y la liberación del recurso. La sonda fija qué recurso llega al controlador, sin simular la detección de tarjeta en el arranque. Son mediciones del original para distinguir las variantes. Isla Engine utiliza la música de AdLib y carece de un circuito de altavoz físico que permita el contraste acústico.

## Tema 115 en la receta

**Comparación directa de órdenes y reloj.** [musica_receta.py](../musica_receta.py) enlaza las mediciones del efecto y la partitura con el planificador de SC 105. Se ejecuta el controlador en memoria por separado y se suministran a `isSoundRunning` los resultados correspondientes a cada paso. Se interceptan las peticiones en 8148 y los cortes en 0F55:7C92. La primera llamada, al efecto 28, fija el paso cero. Termina en la actualización 358, muestra 133.429. La primera consulta que detecta el final es la de 93. La espera de 30 unidades ocupa 18 pasos. Con disco fijo, 00E1 pide el tema 115 a 111 y el mareo empieza en 174. La primera nota se activa 6.802 muestras después de la orden.

| Salto de escena en pasos de guion | Sin salto | 27 | 90 | 111 | 114 | 174 | 237 | 402 | 705 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Inicio de 115 con disco fijo | 111 | 27 | 90 | 111 | 111 | 111 | 111 | 111 | 111 |
| Inicio de 115 sin disco fijo | 750 | 27 | 90 | 111 | 114 | 174 | 237 | 402 | 705 |

Cada uno de los 18 casos da una sola petición de música. Al saltar, 022A consulta el estado y 0234 la arranca si estaba detenida. El salto se instala en 00C3, paso 24. La sonda omite la carga de pantallas y la marcha, que [termina en seis ciclos](mar.md#r45-y-r83-travesía). Usa los contadores de las cartelas obtenidos con la fuente 4 y comprueba la rama de espera de cada una. En la ruta normal se vuelve al guion de la cocina tras 750 pasos de planificador. La [transición visual](mar.md#r45-y-r83-travesía) añade cinco pasos de motor.

**Discrepancia corregida y cubierta.** OC 184 mantiene la pose 12 y el tema durante tres pasos antes de cortarlo y cargar el pasillo. El motor omitía la espera y volvía a arrancar el tema al regresar por OC 111 sin pasar por cubierta. La entrada de la sala 14 solo precarga la partitura. Se corrigieron tanto la espera como el silencio de la segunda entrada.

**Pruebas del motor.** [pueblo.cpp](../../tests/pueblo.cpp) comprueba el inicio a 111, seis saltos entre 27 y 237, el regreso al paso 755, los 48 pasos del despertar, la salida, el regreso y la recarga antes del avistamiento. El bit 17 del estado de la receta conserva el silencio únicamente en la cocina con el guiso terminado y sin haber avistado la isla. [sopa.cpp](../../tests/sopa.cpp) recorre las 40.320 permutaciones de ingredientes y los 262.144 valores posibles del campo en tres salas. Una partida antigua sin ese bit conserva el comportamiento de la primera visita. Los archivos antiguos de la cocina carecen del dato para distinguir una reentrada.

**Límites.** El juego emplea la rama de disco fijo y permite omitir los destellos con Escape incluso antes de la instalación del salto de la copia. No se simulan cambios de disquete ni el tiempo de lectura del soporte. Las peticiones se comparan en el reloj nominal, sin igualar la latencia del dispositivo.

## Tema 115 en las cuevas

**Discrepancia corregida y cubierta.** Faltaba seleccionar la música en el pasillo y el laberinto. La [sonda de entradas](../musica_receta.py) ejecuta las ramas de cada bloque EN que contienen las órdenes de inicio y parada. En 12 y 65 se prueban ambos resultados de la consulta de canción activa. Si ya suena la indicada no se vuelve a iniciar. Se omiten los cambios de objetos y el lanzamiento de guiones secundarios de la cubierta.

| Sala | Órdenes observadas en el ciclo de entrada |
|---|---|
| 12, plaza | 0034 inicia 116 si hace falta. |
| 65, pasillo | 0077 inicia 115 si hace falta. |
| 70, acantilado | 002C detiene 111 y 002F detiene 115. |
| 77, cubierta fantasma | 0027 detiene 115 y 006D inicia 111. |

Los listados de 69 y 39 carecen de otra petición musical. El [motor](../../game/rooms/costa.hpp) mantiene 116 al visitar el primer plano de la plaza y 115 en el laberinto. [debug.cpp](../../tests/debug.cpp) recorre 48 caminos hasta el acantilado, vuelve al pasillo y comprueba además la entrada directa con botella y el viaje de ida y vuelta a la cubierta. Las tres partituras suman 2.304 notas cotejadas con el controlador en dos vueltas. La fase del altavoz al cambiar de sala queda sujeta al límite acústico general.

**Salida Web del motor.** [audio_web.py](../../tests/audio_web.py) sigue las dos secuencias. Una ejecución en Chromium dio picos de 0,24635 tras despertar, cero al regresar a la cocina, 0,34882 en cubierta, cero en el acantilado y 0,34252 de vuelta en el pasillo. El analizador confirma la existencia de señal o silencio en esas ventanas. La identidad del tema se comprueba por separado en las pruebas nativas.

## R73 · Presentación musical

**Tiempos, máscaras y texto corregidos y comparados.** [reloj_prologo.py](../reloj_prologo.py) ejecuta SC 149 desde 0020, LS 204, las once instancias de LS 203 y LS 202. Introduce el reloj obtenido de AD 110, sustituye la consulta de canción activa por su fin medido en el pulso 32.706 y omite las órdenes de dibujo durante el ensayo de tiempos. [prueba_isla](../../tests/isla.cpp) compara los 17 intervalos completos tanto para modo 13 como para la variante de tiempos de modo 4. La imagen de juego se dibuja en VGA.

| Evento | Paso observado |
|---|---:|
| Cámara derecha | 81 |
| Inicio del barrido | 123 |
| Primer y último brillo | 133 y 193, cada uno durante 45 pasos |
| Regreso a la isla y arranque de las nubes | 280 |
| Dos primeras cartelas en VGA | 343–405 y 406–468 |
| Dos primeras cartelas en modo 4 | 280–342 y 343–405 |
| Título OC 113 | 616 |
| Fin de AD 110 y salida de SC 149 | 2.750 y 2.752 |

El fin de la canción son 4.042.261 muestras. La consulta del guion tarda dos pasos más en observarlo. La cámara vuelve al terminar el barrido. El cruce de la marca musical por sí solo adelantaba el retorno. El ensayo verifica la posición horizontal de la primera nube cada nueve pasos.

Las fuentes originales 2 y 4 y el trazador de texto de la copia dibujan cada variante sobre una página limpia. Se corrigió el centrado y el ajuste de líneas. Coinciden los 71.986 píxeles de los 19 textos, incluidas las tres variantes de programación. Nueve fondos de 320 × 200 suman 576.000 píxeles RGB iguales en los pasos 81, 280, 343, 615, 616, 850, 1.444, 2.146 y 2.647. La referencia de fondo combina BM y OI de los discos, los planos originales y el dibujo de las nubes por la rutina de trajes. Se compara esa composición separada del texto. No se capturó la salida completa de vídeo ni la carga desde el disco.

**Síntesis con límite acústico.** De AD 110 se compararon 2.584 ataques y liberaciones, incluidos los registros y el canal de cada uno. La comprobación de la onda se limita a la señal de Isla Engine por el motivo descrito al inicio. [prologo.py](../../tests/prologo.py) comprueba audio, pantallas, salida completa, interrupción y recuperación de la partida en la web. La [nota del prólogo](../prologo.md) detalla cómo editarlo.

## R105 · Barco fantasma

**Ritmo y salida corregidos y probados.** [reloj_sonidos.py](../reloj_sonidos.py) ejecuta las pausas de SC 73 y el traje 51. La pose 6 ocupa 57 pasos y la 7 ocupa 18. Sobre la base fija se ven las celdas 18–25, dos ciclos vacíos, 25–18 y un ciclo vacío. En movimiento aparecen 26–31. Para un valor aleatorio n entre 0 y 100, la pausa ocupa 3 × (⌊n / 6⌋ + 1) pasos, entre 3 y 51. Se prueban 0, 1, 5, 6, 30, 99 y 100. [Brillo](../../game/cinematics/brillo.hpp) conserva los huecos.

**Salida del camarote.** El objeto 754 llama a la carga por 801 en 77 con destino adicional (−1,−1). SC 69 inicia SC 73 y SC 74 lo detiene. La sonda comprueba esas instrucciones. [debug.cpp](../../tests/debug.cpp) recorre la salida desde 72, verifica la sala, la posición de llegada y el reinicio del brillo. La actuación del jugador y el cambio completo de sala se prueban en el motor. No se simula el paseo integral de la copia en el planificador aislado.

| Guion de referencia | Medida de la copia y corrección en el motor |
|---|---|
| Sala 71, LS 201 | Primer ronquido a 18. Para el pico de tres ciclos, cierre a 27, segunda fase a 45, fin a 51, pausa desde 54 y siguiente ciclo a 117. |
| Sala 73, LS 200 | Diez y veinte cesiones equivalen a 30 y 60 pasos. |
| Sala 75, LS 201–202 | Los ocho cambios de animales se escalonan cada tres pasos. La espera inicial de los aleteos son 18 pasos. |
| Sala 75, LS 203–204 | Pausa de 33 y 16 ciclos hasta 81. Los siete golpes de texto se suceden cada tres pasos. |
| Sala 75, LS 205 y OC 781 | Un golpe de herramientas cada seis pasos. Tras el texto, 153 pasos de trabajo y dos pausas de 18. SC 25 solicita el efecto 2 a los 171 pasos. El 53 empieza a 189 y dura 75.100 muestras, con fin detectado a los 54 pasos. |

**Órdenes con la misma semilla.** Con A943DE35 y 37A9ED27, LS 201 de 71 pide alternativamente 51 y 52 en los pasos 18, 48, 123, 165, 252 y 297. LS 202 de 75 produce diez peticiones del 58 en 24, 27, 36, 54, 63, 84, 105, 111, 117 y 138. Al ejecutar juntos LS 200 y LS 205, el primer rótulo se sortea después del sonido y los siguientes antes. Se corrigió el orden. Los 15 primeros golpes cada seis pasos son 54, 55, 55, 55, 55, 54, 56, 56, 54, 56, 56, 55, 54, 56 y 55. La prueba nativa retira cada efecto tras observarlo para distinguir solicitudes sucesivas de un mismo recurso.

Las comprobaciones de [sonidos del barco](../../game/cinematics/sonidos_barco.hpp), [pluma](../../game/puzzles/pluma.hpp), [debug.cpp](../../tests/debug.cpp) y [pluma.py](../../tests/pluma.py) cubren la reproducción y el acceso al contenido de la caja. La mezcla de los efectos de bodega se compara por grupo, prioridad y corte en el controlador. El volumen físico queda limitado como se indicó al inicio.

## R129 · Cerveza y repetición

**Corregido y comparado.** [SC 129](../desenlace.md#cerveza-y-repetición) corta el tema 100 en el paso 81. El traje 115 dispara el efecto 20 en 318 y 786 a velocidad normal. Se comparan las dos pasadas con tres velocidades de lectura. [espuma.py](../espuma.py) distingue la orden de guion de la llamada del traje. [desenlace.py](../../tests/desenlace.py) verifica los dos retornos de señal tras el silencio y el avance hasta los créditos.

## R133 y R135 · Retrato, bucles y fuegos

**Cierre y reanudación corregidos.** La réplica 0110 lanza SC 140 en 0131, antes de esperar el fin de frase. El controlador termina AD 117 en la muestra 2.481.095. Con una consulta cada tres pasos el bucle AD 118 comienza en el paso 1.689. Su primer ataque está en 6.896, su primera vuelta termina en 1.936.760 y su segunda vuelta en 3.866.624. El desfase inicial pertenece al comienzo de la partitura. Se corrigieron los tiempos de las dos canciones y la pérdida de la cola de la vuelta anterior al restaurar.

En [prueba_efectos](../../tests/efectos.cpp), dos sintetizadores de Isla Engine, continuo y restaurado, difieren menos de 0,0005 en cada una de las 8.192 muestras posteriores a cada frontera y al recuperar a los cuatro segundos más 321 muestras. Hay señal durante las primeras 6.896 muestras de ambas repeticiones. La misma prueba comprueba que el último contador de partida admitido, mil millones de pasos, produce una muestra finita sin recorrer todas las vueltas. El valor se conserva en 64 bits. [audio_retrato.py](../../tests/audio_retrato.py) espera el cambio de canción y comprueba la recuperación del bucle en el navegador. La forma de la cola se contrasta entre dos estados del motor. El fin de cada nota y de cada vuelta procede del controlador original.

**Tiempos de SC 134 y SC 135 corregidos.** [reloj_sonidos.py](../reloj_sonidos.py) mide las siguientes secuencias. [prueba_isla](../../tests/isla.cpp) compara posiciones, celdas, pausas, colores y órdenes de sonido.

- Sobre el mapa, los cuatro rótulos aparecen en 3, 24, 45 y 66. Duran 18 pasos cada uno. El efecto 20 llega en 87. La escala inicial en 120 es 5 y crece de 20 en 20 cada tres pasos hasta 156. Se oculta en 192. [reloj_prologo.py](../reloj_prologo.py) compara también el texto del plano aéreo, 858 píxeles, y cuatro posiciones de la explosión, 385 píxeles cada una, tras corregir la fuente y el centrado.
- Ya en el cielo, las poses 6, 7, 9 y 8 empiezan en 18, 39, 69 y 93. La rutina de trajes D80A y BC60 con el traje 113 da las celdas 0–4, 5–12, 22–27 y 13–21, cada grupo con un ciclo vacío al principio y otro al final. Las llamadas observadas en 8148 son 20 en 39, 17 en 69 y 19 en 93. Se retira el actor en 126. SC 160 se ejecuta de 144 a 297.
- Con semillas A943DE35 y 37A9ED27, SC 159/160 da las mismas cinco figuras en ambos modos. Los pasos son 0, 69, 135, 198 y 258. Las posiciones son (153,48), (234,7), (76,34), (261,48) y (213,4). Las poses son 7, 9, 8, 8 y 7. En el plano sin imagen se piden directamente 20, 17, 19, 19 y 19. En el plano visible la orden sale del traje. Cada figura dura 33 pasos y el padre emplea un ciclo adicional en observar su fin. El intervalo total es de 54 a 69 pasos. El estado aleatorio global de una partida previa puede variar. Las semillas fijan esta prueba.
- En el retrato, la primera secuencia de movimientos llega a 33, 36, 48, 51 y 69. Los bloques siguientes ocupan 51, 84 y 36 pasos sin contar la lectura interactiva. La retirada de 289 deja un ciclo de tres pasos. Las últimas esperas duran 63 o 33 y después 33 pasos. Los cuatro primeros destellos de LS 200–202 empiezan en 0, 39, 93 y 135 y se restauran en 21, 60, 105 y 147. Los primeros colores son 2, 10 y 15 en 0, 3 y 6. Se conserva la rama sin blanco.

**Volumen durante la conversación.** Los efectos 17 a 20 solicitados durante AD 117 o 118 se descartan en 12B52. Su contribución al sonido durante la música es cero. La prueba nativa coteja 57.344 muestras por canción con y sin los cuatro efectos. Son idénticas. Sin música, los picos aislados del motor son 0,383697, 0,388373, 0,424338 y 0,568138, respectivamente. El controlador mantiene 17, 18 y 19 durante 308 actualizaciones y 20 durante 358. El límite acústico se aplica al tramo sin música. [fuegos.py](../../tests/fuegos.py), [retrato.py](../../tests/retrato.py) y [desenlace.py](../../tests/desenlace.py) comprueban las transiciones en el navegador.

## Otras escenas

| Entrada | Estado y evidencia |
|---|---|
| R53 · Puertas | **Coincidente.** OC 381 y 401 en las salas 29 y 30 tardan 3, 6 y 3 pasos en abrir. El planificador confirma el gesto en 3, SC 25 con efecto 2 en 9 y la devolución del control en 12. Cerrar llama a SC 26 con efecto 3 en 6. [Sonda](../reloj_sonidos.py), [instrucciones](../puertas.md) y [motor](../../game/objects/puerta.hpp). |
| R71 · Cañón | **Corregido.** [reloj_barco.py](../reloj_barco.py) obtiene 135 pasos en LS 251, 117 para SC 104 y la llamada del traje 80 al efecto 29 a los 99 pasos de la pose 6, antes de la celda 24. Las duraciones aisladas de 28 y 29 se miden por separado en la [tabla](medidas.md#efectos). |
| R87 y R200 · Esgrima | **Coincidente para las órdenes ensayadas.** [reloj_guiones.py](../reloj_guiones.py) registra 38, 41, 41, 38, 40 y 40 en los ciclos 0 a 5 de SC 98. En los dos órdenes de ranuras ensayados, el guion padre observa el fin en el ciclo 7 o 6. La [nota del reloj](../reloj_guiones.md) delimita estos casos. No hay un único tiempo absoluto para una respuesta del jugador. |
| R97 · Presa | **Coincidente.** [SC 44](../reloj_sonidos.py) pide 32 y 42 en el mismo ciclo y detiene 32 en el paso 48. En la [charca](../../game/puzzles/charca.hpp) son 30 pasos de explosión y 18 de torrente. |
| R147 · Vudú | **Comparado.** [LS 200](../puerta_vudu.md) cede dos veces alrededor del centrado y espera 33 pasos tras el paseo opcional y el cierre. La [sonda](../reloj_sonidos.py) mide la pausa. El tema 115 tiene primer ataque en 6.802 y primera vuelta de 1.282.384 muestras. EX 29 lo detiene. |
| R149 · Polea | **Órdenes comparadas, límite acústico.** En los [postes](../postes.md#animación-y-sonidos) el traje 35 activa seis veces el 9 al subir y ninguna al bajar. El 10 se detiene al llegar y el 12 depende del sentido. Sus duraciones aisladas son 9, 612 y 36 actualizaciones. Los datos acústicos disponibles son los [picos y niveles eficaces del motor](medidas.md#efectos). |
| R157 · Despacho | **Órdenes y mezcla identificadas.** El [despacho](../despacho.md) detalla las llamadas de ambas entradas y la ventana. [audio_despacho.py](../../tests/audio_despacho.py) distingue los ruidos de LS 208 del impacto al saltar la segunda búsqueda. El contraste con la tarjeta se limita a prioridad, registros e instantes de guion. |
| R165 · Promesa | **Corregido y probado.** LS 203 espera la salida del interlocutor en 05A3. La marcha a (160,121) en 05AD y SC 140 en 05B4 preceden a la espera de llegada en 05B7 y a la frase de 05BB. [reloj_sonidos.py](../reloj_sonidos.py) coteja los bytes y [pueblo.cpp](../../tests/pueblo.cpp) comprueba la música durante el paseo, la entrada desde tierra sin tema y el salto desde el agua al bucle. [Muelle](../muelle.md#música-del-reencuentro-y-del-juramento). |
| R169 · Bodega | **Coincidente.** En la sala 8, LS 200 alterna las entradas 0000, 0053 y 00A6 cada tres pasos. Con las semillas de la prueba de fuegos y AdLib se solicitan 65, 64, 64, 65, 63, 63, 64, 64, 64, 63, 65, 64, 64, 63, 65, 64, 65, 63, 64, 63. Con tarjeta 4 no se solicita ninguno. [Sonda](../reloj_sonidos.py) y [prueba](../../tests/debug.cpp). |
| R187 · Iglesia | **Reloj corregido y comparado.** [EN de la sala 78](../iglesia-temprana.md) inicia Var[78], AD 103, y EX lo detiene. Se comparan 197 notas en la primera vuelta, primer ataque en 4.566, fin en 2.503.644 y segunda vuelta de 2.498.984 muestras. [iglesia.py](../../tests/iglesia.py) comprueba sonido, vuelta al silencio, recuperación y ambas salidas. |
| R200 · Circo y tienda | **Coincidente.** En LS 203 de 51 se pide 61 en el paso 87 y se detiene a 117 para dar paso a 62. LS 207 de 30 pide 21 de inmediato y reanuda el guion a los 33 pasos. [Sonda](../reloj_sonidos.py), [circo](../../game/rooms/circo.hpp) y [tienda](../../game/rooms/tienda.hpp). |
| R200 · Cartel | **Corregido y probado.** [LS 203, 204 y 205](../seguimiento.md#cartel-del-barranco) de la sala 58 piden 35 en los pasos 0 y 18, 36 en 21 y 37 en 66. El 36 se corta en 63. Las cuatro ramas ensayadas recuperan el tema 109 o 114 en 84. La sonda mide ambas ranuras. El corte físico se sustituye por una marca y el cruce del tendero se prueba aparte. |
| R200 · Meathook | **Corregido y probado.** LS 201 de 37 da tres tramos de 66, 78 y 42 pasos. En el primero se oía un solo sonido continuo y faltaban peticiones repetidas en los dos siguientes. SC 49 también activaba una sola vez el efecto 7 durante el ascenso. En el [primer plano de la sala 50](comercio.md#ranuras-de-la-casa-y-espacio-final-de-la-máquina), la ocupación de referencia da 47 peticiones, una por ciclo durante 141 pasos. [Secuencias de las compuertas](../meathook.md#compuertas-y-sonidos), [sonda](../reloj_sonidos.py) y [prueba de las dos ramas](../../tests/pueblo.cpp). |

## R201 · Salida de audio del motor

**Prueba funcional.** Windows x64 se comprobó antes de SDL con las pruebas nativas. En Chromium se midió la salida del nodo de audio a través de un analizador. En una ejecución de [audio_retrato.py](../../tests/audio_retrato.py) se observaron picos de 0,18663 al comenzar 117, cero al silenciar y 0,30107 al reactivar. Para 118 se observaron 0,36131 antes de cargar, 0,33123 durante la pregunta y 0,32753 tras la recuperación. [audio_muelle.py](../../tests/audio_muelle.py) dio cero antes del encuentro, 0,19902 durante la intervención, 0,34871 al volver al muelle y cero en el mirador. [audio_cocina.py](../../tests/audio_cocina.py) dio 0,03125 durante el efecto 67, cero tras el corte y 0,13458 al verter. Son ventanas de muestreo, no valores fijos que deban repetirse en otro dispositivo.

**Limitación de plataforma.** El medidor de Chromium termina en el grafo de Web Audio. No mide la tarjeta, el mezclador del sistema o el altavoz. Esta serie se ejecutó en Windows. No acredita la salida acústica de un escritorio Linux ni de un Mac físico.

## Reproducción

Ejecutar desde la raíz con los recursos de serie. Las sondas de DOS necesitan la copia de trabajo en `MONKEY`, los listados de investigación y las dependencias de análisis, entre ellas Unicorn. Las pruebas nativas usan los destinos de CMake `prueba_efectos` y `prueba_isla`. Se puede sustituir la ruta por la de otra compilación.

```powershell
$pruebas = 'build/isla-windows-x64/Release'
python -B research/partituras_ad.py --comparar "$pruebas/prueba_efectos.exe"
python -B research/audio_ad.py "$pruebas/prueba_efectos.exe"
python -B research/mezcla_ad.py "$pruebas/prueba_efectos.exe"
python -B research/efectos_medidos.py --comparar "$pruebas/prueba_efectos.exe"
python -B research/entradas_ad.py --check
python -B research/partituras_ro.py
python -B research/reloj_wa.py
python -B research/temas.py --check
python -B research/sonidos.py --check
python -B research/reloj_ad.py --check
python -B research/reloj_sonidos.py
python -B research/musica_receta.py
& "$pruebas/prueba_pueblo.exe"
& "$pruebas/prueba_sopa.exe"
& "$pruebas/prueba_debug.exe"
python -B research/reloj_prologo.py --comparar "$pruebas/prueba_isla.exe"
python -B research/prologo.py --check
python -B research/fuegos.py
python -B research/espuma.py "$pruebas/prueba_isla.exe"
python -B research/retrato.py "$pruebas/prueba_isla.exe"
python -B tests/efectos.py
python -B tests/partituras.py
python -B tests/roland.py
& "$pruebas/prueba_efectos.exe"
```

Las pruebas web enlazadas requieren Playwright, Chromium y el juego servido en `http://127.0.0.1:8138/`. Cada una se ejecuta por separado, por ejemplo con `python -B tests/prologo.py`. Los datos medidos de los discos y las pruebas propias quedan separados aun cuando ambas se reproduzcan desde el mismo directorio.
