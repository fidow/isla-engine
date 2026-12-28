# Cierre de sonido y música de la edición VGA

Los identificadores corresponden a las líneas del [plan de partida](https://github.com/fidow/isla-engine/blob/3fa9686/ROADMAP.md). La [lista de órdenes](eventos.csv), las [medidas individuales](medidas.md) y el [informe de escenas](sonidos.md) conservan el desglose. Esta revisión vuelve a ejecutar las sondas y amplía el contraste de la fase, los bucles y los ambientes del barco.

- **Coincide** se refiere al dato comparado con la copia local. Se distingue la lectura de instrucciones de la ejecución de las rutinas originales en memoria. Un paso equivale a 1/30 s del reloj de juego. Las muestras se cuentan desde cero a 44.100 Hz.
- **Corregido** señala una discrepancia ya corregida en el código y cubierta por la prueba enlazada. La columna de señal describe únicamente el sintetizador propio.
- **Limitación acústica**. Los [puertos y registros](../audio_ad.md) permiten fechar órdenes de activación, cambios y cortes. Los discos carecen de una grabación sincronizada con la ganancia de la tarjeta y la cadena de salida conocidas. Por eso quedan sin cotejar la forma de onda, la mezcla analógica, las colas audibles y la latencia del altavoz. Una coincidencia de registros no acredita esos extremos.

## R73

**Corregido.** En el [prólogo](sonidos.md#r73--presentación-musical), la [ejecución del planificador](../reloj_prologo.py) y [la prueba nativa](../../tests/isla.cpp) coinciden en los 17 intervalos de cartelas. En VGA el barrido comienza en 123, la cámara regresa en 280 y el título aparece en 616. AD 110 acaba en la muestra 4.042.261, paso 2.750. SC 149 retorna en 2.752. El guion recibe el fin medido del controlador y las marcas de la partitura.

**Coincide.** Las fuentes 2 y 4 y los saltos de línea de los 19 textos producen 71.986 píxeles iguales. En nueve fondos de 320 × 200 coinciden 576.000 píxeles RGB al aplicar los planos BM y OI, la máscara de OC 113 y las nubes. Se comparan fondo y texto por separado. [Escenas y pasos examinados](../reloj_prologo.py#L48-L166). [Chromium](../../tests/prologo.py) verificó el tema, la secuencia completa, Escape y el regreso al juego.

**Limitación.** Coinciden los [2.584 ataques y liberaciones de AD 110](medidas.md#música), incluidos canal y parámetros de instrumento, mediante [la traza de partituras](../partituras_ad.py). La síntesis física se limita por la falta de señal de referencia indicada al inicio.

## R105

**Corregido.** [SC 73 y la salida del camarote](sonidos.md#r105--barco-fantasma) conservan 57 y 18 pasos para las poses, los huecos del traje 51 y pausas de 3 a 51 pasos. Se comprobaron los valores 0, 1, 5, 6, 30, 99 y 100. Se verifican las instrucciones de OC 754, SC 69 y SC 74. [La prueba de juego](../../tests/debug.cpp) recorre la llegada a 77 por 801 y el reinicio del brillo. El paseo integral entre salas no se ejecuta en el planificador aislado.

**Coincide.** [El planificador](../reloj_sonidos.py#L254-L306) y [la sonda de mezcla](../contraste_sonidos.py) utilizan las mismas semillas A943DE35 y 37A9ED27. Se reinyectan los inicios y las paradas de las instrucciones 3C y BC en el controlador. [El motor](../contraste_sonidos.cpp) ejecuta [ShipSounds](../../game/cinematics/sonidos_barco.hpp) y genera 1.470 muestras por paso, sin retirar un efecto para observar la orden siguiente. Coinciden los recursos activos antes y después de cada uno de los 540 pasos.

| Sala y guion | Pasos | Inicios y paradas explícitas | Pasos con señal del motor | Pico del motor | RMS del motor |
|---|---:|---:|---:|---:|---:|
| 71, LS 201, ronquidos | 300 | 6 y 6 | 93 | 0,081050 | 0,011503 |
| 75, LS 202, aleteos | 150 | 10 y 0 | 88 | 0,153171 | 0,017383 |
| 75, LS 200 y 205, herramientas | 90 | 15 y 14 | 90 | 0,424357 | 0,071584 |

**Corregido.** La primera herramienta se sortea antes del rótulo y las siguientes después. Los intervalos son de seis pasos. OC 781 conserva 153 pasos de trabajo y dos pausas de 18. SC 25 solicita el efecto 2 en 171 y la partitura 53 empieza en 189. Termina a las 75.100 muestras y la consulta lo detecta al cabo de 54 pasos. [Órdenes y secuencias](sonidos.md#r105--barco-fantasma), [caja y acceso en la web](../../tests/pluma.py).

**Limitación.** Las tres secuencias se miden por separado. El trabajo suspende los aleteos. La alineación entre guion e interrupciones se fija al arrancar cada ensayo. Un historial interactivo distinto cambia los sorteos. La mezcla audible está sujeta al límite acústico.

## R129

**Corregido.** [SC 129](../desenlace.md#cerveza-y-repetición) corta AD 100 en 81. El traje 115 solicita el efecto 20 en 285 y 720 con incremento de lectura 0, en 318 y 786 con 3 y en 384 y 918 con 9. [La comparación](../espuma.py) incluye las dos pasadas, 823 ciclos de pose y 24 textos. [En Chromium](../../tests/desenlace.py) se detectaron los dos estallidos tras el silencio con picos de 0,423614 y 0,443503.

## R133

**Corregido.** [SC 135](../retrato.py) inicia SC 140 en 0131 tras la réplica de 0110, antes de esperar su fin. [AD 117 y 118](medidas.md#música) terminan la introducción en 2.481.095 muestras y comienzan el bucle en el paso de consulta 1.689. [La prueba de SC 140](../contraste_sonidos.py) inyecta el fin medido de 117 en las 563 consultas originales espaciadas tres pasos y observa ambas órdenes de música. El primer ataque de 118 está en 6.896 y las dos primeras fronteras en 1.936.760 y 3.866.624. [La sonda de controlador](../partituras_ad.py) confirma los ataques y liberaciones. En [el ensayo nativo](../../tests/efectos.cpp) la diferencia absoluta entre la reproducción continua y la restaurada es inferior a 0,0005 durante 8.192 muestras tras cada frontera y al recuperar a cuatro segundos más 321 muestras. [La prueba web de carga](../../tests/audio_retrato.py) también recupera la señal.

**Limitación.** El desfase inicial y las órdenes del controlador sí se cotejan con la copia. La continuidad de la cola se prueba entre dos estados del sintetizador propio. Falta la grabación de la tarjeta para cotejar la envolvente y la mezcla audible. [Detalle del retrato y los créditos](sonidos.md#r133-y-r135--retrato-bucles-y-fuegos).

## R135

**Corregido.** [SC 134, 159 y 160](../reloj_sonidos.py) y [las pruebas de las dos ramas](../../tests/isla.cpp) dan el efecto 20 en 87 sobre el mapa. En el cielo el traje 113 activa 20, 17 y 19 en 39, 69 y 93. Con las semillas de R105 hay cinco figuras de 33 pasos, iniciadas en 0, 69, 135, 198 y 258. En el plano sin imagen se piden 20, 17, 19, 19 y 19 directamente. En el plano visible la orden sale del traje. [Comprobación de las figuras](../fuegos.py) y [ejecución en Chromium](../../tests/fuegos.py).

**Coincide.** [La exclusión durante la música](../mezcla_ad.py) hace que 17–20 aporten cero durante AD 117 y 118. [La prueba](../../tests/efectos.cpp) compara 57.344 muestras por tema con y sin los efectos. Sin música, 17–19 duran 308 actualizaciones, y 20 dura 358. Sus picos aislados en el motor son 0,383697, 0,388373, 0,424338 y 0,568138. **Limitación.** El [volumen sin música](medidas.md#efectos) carece de referencia acústica.

## R165

**Corregido.** En [el juramento](../muelle.md#música-del-reencuentro-y-del-juramento), la [lectura de LS 203](../reloj_sonidos.py#L303-L306) ubica SC 140 en 05B4, después de la orden de marcha en 05AD y antes de esperar la llegada en 05B7. LS 201 lo pide en 0428 tras el texto de 0415. [La sonda de entradas](../contraste_sonidos.py) ejecutó LS 201 y 203, delimitó el paso por 05AD y 05B7 y observó la petición 117 en el mismo ciclo. Desde tierra la rama la omite. Al saltar, solo la llegada desde el agua con 118 inactivo vuelve a pedirlo, en uno de los cuatro casos. [Pueblo](../../tests/pueblo.cpp) comprueba la música durante el paseo, la llegada por tierra sin tema y el salto al bucle desde el agua. [El navegador](../../tests/audio_muelle.py) dio picos de 0 antes de la intervención, 0,261807 durante ella, 0,348710 al regresar al muelle y 0 al salir al mirador. **Limitación.** Se sustituyen la marcha, la espera de llegada y el dibujo de la frase por marcas. La medición fija el orden de las llamadas dentro del guion. El tiempo total depende del paseo.

## R197

**Coincide.** [La sonda del controlador](../controlador_ad.py) identifica las funciones de prioridad, lectura, reloj, modulación y escritura de registros. [El análisis de los efectos](../audio_ad.py) confirma que el controlador lee los bytes 0–13 de cada uno de los 125 instrumentos y deja sin leer el último, que vale cero. Los 20 temas usan el [reloj nominal verificado](../reloj_ad.py). Los [eventos de carga y guardado musical](../../tests/efectos.cpp) de R133 y [la reentrada en la cocina](../../tests/pueblo.cpp) son pruebas de estado de Isla. **Limitación.** Las partidas antiguas sin el bit 17 de la receta no distinguen la segunda entrada. El registro de fase del altavoz físico no forma parte de estos guardados.

## R198

### Banco y asignación de voces

**Corregido.** [Partituras AD](../partituras_ad.py) cotejó 20 temas hasta su final o dos vueltas. Coinciden los ataques, liberaciones, canal y 13 registros de las 15.796 notas observadas. En el primer pase se activan 10.422 de las 10.557 notas [editables](../../tests/partituras.py). Las 135 omitidas se deben a la ocupación de los nueve canales. La prueba cubre el tempo variable, los 40 pulsos de arranque, la selección de canal, la frecuencia, los niveles y el redondeo absoluto de cada vuelta. [Medidas por tema](medidas.md#música).

**Coincide.** [La matriz de prioridad](../mezcla_ad.py) contiene 4.900 parejas. Hubo 70 reinicios, 2.422 sustituciones, 882 coexistencias y 1.526 rechazos. Se probaron también los 1.400 cruces entre los 20 temas y los 70 efectos en el [controlador](../audio_ad.md#prioridad-y-reloj-compartido). El [motor](../../tests/efectos.cpp) prueba el descarte durante la música con el efecto 10 y los cuatro de R135. **Limitación.** El motor aplica el descarte al preparar el bloque. Las pruebas no fijan una lectura de estado entre la orden y ese bloque.

### Fase y duración de los efectos

**Coincide.** [La traza base](../audio_ad.py) cubre 19.079 actualizaciones. 61 de los 70 efectos se liberan dentro de la ventana original de 1.200. Los otros nueve permanecen activos y presentan las siguientes recurrencias. [La nueva sonda](../contraste_sonidos.py) observa el área de datos del controlador AD, las marcas de recursos y los registros escritos. Exige el mismo estado en tres instantes separados por el período y contrasta en cada actualización las voces, registros de control y disparos con [la traza de C++](../contraste_sonidos.cpp).

| AD | Estado de referencia, actualización | Período en actualizaciones | Actualizaciones ensayadas por efecto |
|---|---:|---:|---:|
| 4 y 36 | 9 | 8.820 | 18.840 |
| 15 | 556 | 1.020 | 3.240 |
| 26 | 2 | 10 | 1.220 |
| 27 | 2 | 67 | 1.334 |
| 30 y 32 | 2 | 173 | 1.546 |
| 48 | 2 | 52 | 1.304 |
| 66 | 4.873 | 2.772 | 10.417 |

Hay 58.287 actualizaciones en esta ampliación, 47.487 posteriores al límite anterior. En conjunto se compararon **66.566 actualizaciones distintas** contando una sola vez el tramo común. Los nueve aceptan la parada explícita. Los períodos corresponden a órdenes aisladas con la semilla inicial del controlador. **Limitación.** La repetición de los parámetros no demuestra una repetición idéntica de la onda ni determina cuándo interrumpirá el efecto una acción del jugador.

**Coincide.** Las 280 combinaciones de efecto y fase del divisor se activan en el siguiente pulso compartido. Se observa el primer bit de ataque en los puertos originales y, por separado, la primera muestra del motor por encima de 10⁻⁸ en valor absoluto. La orden se da después de cero, una, dos o tres interrupciones. [Medición por fase](../contraste_sonidos.py) y [niveles de partida](medidas.md#efectos).

| Interrupciones previas | Hasta el ataque en el controlador | Muestra de inicio en 67 efectos | En 48 | En 14 y 50 |
|---:|---:|---:|---:|---:|
| 0 | 4 | 374 | 375 | 746 |
| 1 | 3 | 280 | 281 | 652 |
| 2 | 2 | 187 | 188 | 559 |
| 3 | 1 | 94 | 95 | 466 |

### Llamadas y variantes de tarjeta

**Coincide.** [El inventario](../entradas_ad.py) comprueba los 70 efectos en [eventos.csv](eventos.csv). Hay órdenes o asignaciones para 66 y referencias directas de juego para 64. La cifra de 62 del plan es anterior. [Temas](../temas.py) verificó 19 asignaciones y 73 órdenes identificadas de música. [Sonidos](../sonidos.py) cubre 57 asignaciones de 42 efectos en 31 bloques de 15 salas.

**Limitación.** En los [seis casos sin referencia directa de juego](sonidos.md#activaciones-y-límites), el 1 carece de llamada localizada, 14 y 66 solo tienen paradas, 57 se precarga pero el sorteo de LS 205 alcanza 54–56 y 68 y 71 pertenecen a la tarjeta 0. [La sonda de salas](../reloj_sonidos.py) distingue las órdenes de tarjeta 0 y AdLib en 35 y 41. No se asigna un inicio ficticio a un recurso precargado. Fuera de las secuencias medidas, las posiciones en los guiones son datos estáticos. El instante en una partida depende de la entrada, los sorteos y las ranuras ocupadas.

**Coincide.** Las [19 partituras RO](medidas.md#roland) entregan 117.796 bytes y 4.641 marcas con las mismas posiciones que los eventos editables en [la prueba de puerto 330h](../partituras_ro.py). [El contenido de los archivos](../../tests/roland.py) conserva 12.424 notas y 2.857 marcas a una vuelta.

**Limitación.** [El reloj WA](../reloj_wa.py) mide en la copia original los 90 recursos en 61h, C0h y la vía mixta, 270 ejecuciones. En las dos primeras vías, 101–103, 108, 109 y 114–116 terminan sin abrir la salida. Los signos ≥ de [la tabla WA](medidas.md#altavoz-y-puerto-c0h) indican recursos activos al cerrar la observación, 2.400 interrupciones de efecto o 30.000 de canción. Se fija la selección de tarjeta para cada rama. Isla utiliza AD. Ni la detección física de tarjeta al arrancar ni el sonido real de MT-32, altavoz o puerto C0h se verifican con estas pruebas.

## R51

**Coincide.** En [ambas celdas de la cárcel](pueblo.md#callejón-y-cárcel), [SC 67](../carcel.py) ordena el 47 en el paso 15 y lo detiene en 60. El controlador lo libera por sí mismo en la actualización 149, antes de esa parada. Se midieron [las cuatro fases](../contraste_sonidos.py) y [la salida del motor](../contraste_sonidos.cpp) durante los 45 pasos, 66.150 muestras.

| Fase | Interrupciones hasta liberación | Primera muestra sobre 10⁻⁸ | Última muestra no nula y sobre 10⁻⁴ | Silencio restante del efecto en muestras |
|---:|---:|---:|---:|---:|
| 0 | 596 | 374 | 55.532 | 10.617 |
| 1 | 595 | 280 | 55.438 | 10.711 |
| 2 | 594 | 187 | 55.345 | 10.804 |
| 3 | 593 | 94 | 55.252 | 10.897 |

**Limitación.** En el motor el efecto deja entre 240,75 y 247,10 ms de silencio antes de la orden de parada. El [pico de 0,162105 y RMS de 0,066616](medidas.md#efectos) son medidas digitales. La cola audible en tarjeta no se puede inferir de la liberación del recurso.

## R200

### Escenas y órdenes compartidas con otros apartados

| Referencia | Resultado y prueba |
|---|---|
| R53, puertas | **Coincide.** [OC 381 y 401](../puertas.md) dan el gesto en 3, el 2 en 9 y control en 12. Cerrar pide el 3 en 6. [Planificador](../reloj_sonidos.py) y [puerta del motor](../../game/objects/puerta.hpp). |
| R71, cañón | **Corregido.** [El traje 80](mar.md) ordena el 29 a los 99 pasos de la pose 6, antes de la celda 24, que llega a los 102. [Sonda](../reloj_barco.py). Los efectos 28 y 29 aislados duran 358 actualizaciones. |
| R81 y R87, cartelas | **Corregido.** [La presentación](../presentacion.md) selecciona 104 o 154 según la tarjeta. Los [temas AD 104–107](medidas.md#música) terminan a las 405.037 muestras. [Costa](../../tests/costa.cpp) prueba la consulta en el paso 276. **Limitación.** La sonda inyecta el resultado de la consulta. La portada del motor no reproduce la variante 154. |
| R87 y R91, esgrima | **Coincide.** [SC 97 y 98](../reloj_guiones.md#dos-tareas-de-esgrima) dan 38, 41, 41, 38, 40 y 40 en los ciclos 0–5. El padre detecta el final en 6 o 7 según la ranura. [La prueba de clase](../reloj_guiones.py) cubre 40 series, 800 ataques y 4.800 órdenes. [Viajeros y Carla](../reloj_guiones.md#comparación-de-los-duelos-con-viajeros-y-carla) añaden 168 puntos, 3.416 ciclos y 2.352 peticiones medidas en [la prueba del duelo](../reloj_duelo.py). **Limitación.** [La espera interactiva](duelos.md#puerta-y-clase-de-esgrima) depende de la respuesta y de las ranuras. |
| R97, presa | **Coincide.** [SC 44](../reloj_sonidos.py) pide 32 y 42 juntos y corta el 32 en 48. [Charca](../../game/puzzles/charca.hpp) conserva 30 pasos de explosión y 18 de torrente. |
| R115, pala | **Corregido.** [El traje 43](../cartelas.md#capas-y-sonido-de-la-pala) no dispara sonidos en los 269 ciclos de excavación. Se retiraron los golpes añadidos. [La prueba](../pala.py) detecta como control el efecto 9 en los ciclos 1 y 5 del traje 35. |
| R125, vuelo | **Coincide.** En [el título de la sala 98](../vuelo_isla.md), SC 104 inicia AD 106. [La sonda](../contraste_sonidos.py) ejecuta las 92 consultas con el fin medido de 405.037 muestras. Sale en el paso 276, igual que LS 200 de la sala 96 con AD 104. [Comprobación de señal web](../../tests/audio_web.py). |
| R147, vudú | **Coincide.** [LS 200](../puerta_vudu.md#de-la-calle-a-la-tienda) espera 33 pasos tras el paseo opcional y el cierre. La [sonda estática](../puerta_vudu.py) comprueba Var[94], 115 en AD o 165 con tarjeta 4, y la parada en EX. [La ejecución de las dos ramas](../contraste_sonidos.py) confirma la orden de ambos temas, fijando Var[94] tras la selección. |
| R149, polea | **Coincide.** [El traje 35](../postes.md#animación-y-sonidos) dispara seis veces el 9 al subir y ninguna al bajar. El 10 se detiene al llegar y el 12 depende del sentido. [Las tres duraciones](medidas.md#efectos) son 9, 612 y 36 actualizaciones en aislamiento. [Prueba del cruce](../reloj_postes.py). **Limitación.** Falta la señal física de referencia. |
| R155, caniches | **Coincide.** [LS 204](pueblo.md#mansión-y-caniches) imprime los ladridos en pantalla. LS 201 y 203 carecen de orden sonora asociada a la comida o el aviso. [Sonda](../mansion.py) e [inventario](eventos.csv). No se deduce de ello el silencio de toda la sala. |
| R157, despacho | **Coincide.** [La prueba de LS 207–208 y 218–220](../despacho_dos.py) cotejó 489 ejecuciones, nueve ruidos y nueve barridos. [En Chromium](../../tests/audio_despacho.py) los picos fueron 0,139207 en LS 208, 0,085409 en el segundo robo y 0,603824 en la ventana. **Limitación.** [Las secuencias](despacho.md#reproducción-y-límites) se aíslan de las demás tareas concurrentes. |
| R169, bodega | **Coincide.** [LS 200 de la sala 8](../reloj_sonidos.py) selecciona entre 63–65 cada tres pasos. Con las semillas de R105 hay 20 peticiones en AD y ninguna con tarjeta 4. [Prueba nativa](../../tests/debug.cpp). |
| R187, iglesia | **Corregido.** [EN y EX de 78](../iglesia-temprana.md) arrancan y paran AD 103. [Las 197 notas del primer pase](medidas.md#música) empiezan en 4.566 y cierran la vuelta en 2.503.644 muestras. La siguiente dura 2.498.984. [Prueba web](../../tests/iglesia.py) de ambas salidas, carga y silencio. |
| Circo y tienda | **Coincide.** [LS 203 y 207](../reloj_sonidos.py) dan 61 en 87 y el cambio a 62 en 117 en [el circo](../../game/rooms/circo.hpp). [La campanilla](../../game/rooms/tienda.hpp) pide 21 de inmediato y reanuda en 33. |
| Cartel del barranco | **Corregido.** [LS 203–205](../seguimiento.md#cartel-del-barranco) dan el 35 en 0 y 18, el 36 en 21, su corte en 63 y el 37 en 66. En las cuatro ramas se recupera 109 o 114 en 84. [La sonda](../reloj_sonidos.py) sustituye el corte físico por una marca. |
| Meathook | **Corregido.** [Las compuertas](../meathook.md#compuertas-y-sonidos) conservan los tramos de 66, 78 y 42 pasos. En [el primer plano](../primer_plano_meathook.py) SC 49 pide 47 veces el efecto 7 en 141 pasos para la ocupación de referencia. [Pruebas](../../tests/pueblo.cpp). |
| Cocina del bar | **Coincide.** [LS 201](../gaviota.md#ambiente-y-barril) solicita 67 antes del sorteo y espera 3, 6, 9, 12 o 15 pasos. [LS 215](cocina.md#posturas-del-barril-y-del-vuelo) suspende el generador y usa 48 durante 33 pasos. [Prueba](../../tests/audio_cocina.py). **Limitación.** Se prueban las cinco pausas individualmente, sin presuponer el historial de sorteos. |

### Receta, cuevas y cubierta

**Corregido.** [La medición de SC 105](../musica_receta.py) termina el 28 en 133.429 muestras. El guion lo detecta en 93 y pide AD 115 en 111 con disco fijo o 750 sin él. Los [18 casos](sonidos.md#tema-115-en-la-receta) con y sin salto dan una sola petición. OC 184 espera tres pasos antes de cortarla y OC 111 no la reanuda al volver desde el pasillo. [Pueblo](../../tests/pueblo.cpp), [sopa](../../tests/sopa.cpp) y [la web](../../tests/audio_web.py) prueban reentrada y guardado. **Limitación.** El motor usa la rama de disco fijo y permite omitir los destellos antes del paso 24. La sonda sustituye las cargas y la marcha.

**Corregido.** [Las entradas de las cuevas](sonidos.md#tema-115-en-las-cuevas) piden 116 en 12 y 115 en 65 solo si hace falta. La 70 corta 111 y 115, y la 77 cambia 115 por 111. [La comparación](../musica_receta.py) aísla las órdenes de entrada. [La prueba nativa](../../tests/debug.cpp) recorre 48 caminos y [Chromium](../../tests/audio_web.py) comprueba música en cubierta, silencio en el acantilado y recuperación en el pasillo.

## R201

**Coincide** en las pruebas funcionales. En Windows x64 se ejecutaron los binarios clásicos de [efectos](../../tests/efectos.cpp), [isla](../../tests/isla.cpp), [pueblo](../../tests/pueblo.cpp), [costa](../../tests/costa.cpp), [depuración](../../tests/debug.cpp) y [receta](../../tests/sopa.cpp). Las mediciones antes de SDL reproducen las 70 filas de efectos. También se verificaron las 20 filas de música AD, 19 de RO y 90 de WA de [medidas.md](medidas.md).

[Web Audio en Chromium](../../tests/audio_web.py) volvió a dar señal, silencio y recuperación. Los picos son ventanas de esta ejecución. Las pruebas verifican la presencia o ausencia de señal.

| Prueba | Medidas |
|---|---|
| [Cocina](../../tests/audio_cocina.py) | 0,031251 en 67, 0 en silencio, 0,134455 durante 48 y 0 al salir al mirador. |
| [Despacho](../../tests/audio_despacho.py) y [muelle](../../tests/audio_muelle.py) | Se distinguen los dos robos, el impacto y la entrada del reencuentro, con los valores de R157 y R165. |
| [Retrato](../../tests/audio_retrato.py) | 0,199021 al comenzar 117, 0 al silenciar y 0,345185 al reactivar. En 118, 0,327530 durante el menú, 0,308412 en la lección y 0,343978 tras cargar. |

**Coincide** en Linux. La [prueba del ejecutable completo](../contraste_sonidos_sdl.py) usa Ubuntu 24.04 x86_64 en WSL, Xvfb y el dispositivo virtual `disk` de SDL 3.2.20. Se compiló la [revisión fa2594b](https://github.com/fidow/isla-engine/tree/fa2594b) con GCC 13.3 y sus recursos generados. Las 26 líneas del informe de [contraste de efectos y escenas](../contraste_sonidos.py) coinciden con Windows al sustituir la sonda de C++ por la compilada para Linux. Tras descartar medio segundo por cambio, ambos canales dieron 44.100 muestras finitas e iguales en cada ventana. Se midieron pico y RMS de 0,163115 y 0,068584 en el prólogo, ambos cero tras pulsar M y 0,190086 y 0,070698 tras reanudar. La salida se procesa en memoria. Esta prueba abre el audio de la aplicación, que el modo `--smoke-test` omite.

**Limitación.** Las pruebas terminan en la señal del motor, el grafo del navegador o el dispositivo virtual. No se midieron la tarjeta del sistema, el amplificador ni el altavoz. No se dispuso de un Mac físico en esta sesión.

## Cómo repetir la comprobación

Ejecutar [la batería de referencia](sonidos.md#reproducción) con los datos de trabajo originales y las pruebas nativas del motor. El contraste ampliado se compila aparte desde la raíz con C++20. Indicar el directorio de CMake que contiene `recursos.hpp`. En una consola de desarrollo x64 de Visual Studio se puede usar lo siguiente.

```powershell
$build = 'build/isla-windows-x64'
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /I. "/I$build" "/Fo$build/contraste_sonidos.obj" "/Fe$build/contraste_sonidos.exe" research/contraste_sonidos.cpp
python -B -X utf8 research/contraste_sonidos.py "$build/contraste_sonidos.exe"
python -B -X utf8 research/reloj_guiones.py "$build/Release/prueba_pueblo.exe"
python -B -X utf8 research/despacho_dos.py "$build/Release/prueba_escenas.exe"
python -B -X utf8 research/carcel.py --check --comparar
python -B -X utf8 research/mansion.py --check
python -B -X utf8 research/puerta_vudu.py
python -B -X utf8 research/reloj_postes.py
python -B -X utf8 research/pala.py "$build/Release/prueba_pueblo.exe"
```

Con la web clásica servida en `http://127.0.0.1:8138/` y Chromium de Playwright, se ejecutan las pruebas con `python -B -X utf8 tests/audio_web.py` y de igual forma las de audio de cocina, despacho, muelle y retrato, además de `prologo.py`, `desenlace.py`, `fuegos.py`, `iglesia.py`, `pluma.py` y `retrato.py`. En esta pasada se usó un puerto local temporal y se redirigieron las capturas a una carpeta aislada. En [la prueba del retrato](../../tests/retrato.py) el menú apareció a los 50,50 s bajo carga, fuera del límite anterior de 50 s. Se verificaron los 560 píxeles de ambas respuestas ampliando únicamente el margen de la prueba a 90 s.

La sonda de C++ también se puede compilar en Linux con `g++ -std=c++20 -Os -I. -Ibuild/isla-Linux-x86_64 research/contraste_sonidos.cpp -o build/contraste_sonidos`. Comparar su salida mediante `python3 -B -X utf8 research/contraste_sonidos.py build/contraste_sonidos` si las dependencias de análisis y los datos están disponibles en Linux. En esta pasada se invocó el binario de WSL desde la misma sonda de Python de Windows para mantener idéntica la referencia.

En Linux, con Xvfb, libXtst y el controlador `disk` de SDL habilitado, ejecutar `python3 -B -X utf8 research/contraste_sonidos_sdl.py build/isla-Linux-x86_64/isla`. El aviso de SDL sobre la escritura en `/dev/stdout` identifica el dispositivo virtual elegido. La prueba devuelve un código de error si no recibe muestras, no hay señal, los canales difieren o el silencio falla.
