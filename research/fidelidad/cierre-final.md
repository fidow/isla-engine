# Laberinto, barco fantasma y desenlace

Las referencias R corresponden al [plan de 3fa9686](https://github.com/fidow/isla-engine/blob/3fa9686/ROADMAP.md). Revisión VGA del 28 de diciembre de 2026. Una comparación directa ejecuta el guion o la rutina de la copia local en el estado descrito. Una comparación de recursos lee datos de los discos. Las partidas, recargas y capturas Web prueban Isla. Un ciclo normal equivale a tres pasos de Isla a 30 Hz.

## Cómo repetir

Desde la raíz, con la copia local y los requisitos de [las sondas de finales](finales.md#cómo-repetir-las-mediciones), repetir allí la batería del laberinto, la boda, el barco y el desenlace. Para las ampliaciones usar el terminal de MSVC de 64 bits, la cabecera de recursos ya generada en `build` y los ejecutables indicados en esa nota.

```powershell
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /I. /Ibuild research/contraste_final.cpp /Fobuild/contraste_final.obj /Febuild/contraste_final.exe /link /STACK:16777216
python -B -X utf8 research/contraste_final.py build/contraste_final.exe
python -B -X utf8 research/contraste_final_navegante.py
python -B -X utf8 research/balbuceo.py build/debug-prueba.exe
python -B -X utf8 research/literas.py build/debug-prueba.exe
python -B -X utf8 research/espuma.py build/isla-prueba.exe
python -B -X utf8 research/retrato.py build/isla-prueba.exe
python -B -X utf8 research/reloj_sonidos.py
python -B -X utf8 research/fuegos.py
python -B -X utf8 research/iglesia.py
build/debug-prueba.exe
```

[El contraste de reintentos](../contraste_final.py) coteja cada fila con [el turno jugable de C++](../contraste_final.cpp). [El del navegante](../contraste_final_navegante.py) comprueba las condiciones y tiempos de la copia. Las comprobaciones de Isla están en [debug.cpp](../../tests/debug.cpp), bloque «SC 107/108 y SC 137». La [batería de muestras](../tiempos_cuevas.py) usa [muestras_cuevas.cpp](../muestras_cuevas.cpp). Las sondas terminan con error si una medida deja de coincidir.

## R27

- **Coincide.** En el [banco de variables](../inicio_grupo.py) coinciden cinco valores y dos registros por ronda en 128 rondas y 878 sorteos. Las [entradas](../entrada_cuevas.py) abarcan 256 casos, 24 parejas, cinco puertas, 290 intentos y 60 combinaciones de puerta y verbo. Se repitieron 128 entradas seguidas con y sin recarga. [LS 204 y 206](../guia_cuevas.py) incluyen 538, rechazos, marcas y la vuelta a la entrada al agotar candidatas.
- **Coincide.** Con registros y turnos fijados, [56 sustituciones](../relevo_cuevas.py) dieron 2.429 ciclos y [118 órdenes de vuelta](../vuelta_cuevas.py) dieron 4.969. [Intercalado](../intercalado_cuevas.py) midió 112 cruces, 170 búsquedas y 422 intentos. Hubo 420 lecturas y dos cancelaciones. [Entrega](../entrega_cuevas.py) midió 80 secuencias y 60 cruces. Tras acabar LS 208, LS 206 lee en el ciclo siguiente y LS 207 publica en el segundo o entre el sexto y el octavo.
- **Corregido.** La [interrupción de la búsqueda](../interrupcion_cuevas.py) cubre 1.163 casos, 935 recargas, 697 cambios en el azar y 749 en el rumbo, con solapamiento. Los [212 desvíos](../desvio_cuevas.py) conservan el estado al recargar. [LS 212 y OC 311](../reloj_navegante.py) comprueban 39 casos y cinco respuestas. Las dos ramas del collar se detallan en [R109](#r109).
- **Limitación.** Las [ranuras de prueba](finales.md#laberinto-y-guía) reproducen órdenes conocidas. Faltan la traza desde el arranque y el instante real de cada clic. Las esperas del jugador y otros actores consumen sorteos. Estas cifras miden resultados por estado, sin inferir la distribución estadística de toda una campaña, la latencia de la cola ni la validez universal del filtro de 14 píxeles de Isla.

## R93

- **Corregido.** En [LS 213](../boda.md) las poses 6, 7, 8, 9, 10, 8 y 11 se ordenan en los pasos 1, 34, 52, 76, 88, 133 y 151. El traje 104 aparece del 106 al 132. En el 133 se retira al invitado y en el 169 comienza la frase. [Tiempos](../tiempos_final.py) y [capas con D80A y DAA6](../tiempos_cuevas.py) comprueban 168 pasos del traje 101 y 27 del 104.
- **Limitación.** En el [muelle](../boda.md#muelle-y-calle-baja-disco-2) se midieron centro (130,50), 69 pasos de lectura y 1.031 píxeles. La [redirección a 863](../../tests/boda.py) y la retirada del invitado se verifican en Isla. Falta un cuadro VGA sincronizado con la marcha para precisar el inicio de la frase y cada píxel de oclusión.

## R95

- **Coincide.** [SC 126, 125 y 132](../contraste_final.py) colocan al protagonista en (297,106) tanto al comenzar como al volver desde las cuatro salas con y sin cerveza. [SC 2, SC 122 y B81C](../tiempos_final.py) dan acceso inmediato a 926. Para 927 se necesitan 11 ciclos hasta (232,111) y LeChuck corta en el ciclo 0 o 1 según la ranura. Ninguno de los retornos normales permite acumular avance. [La partida](../../tests/debug.cpp) conserva 926 al recargar y no abona 927. [La selección](../../tests/isla.cpp) da prioridad a 924 en (110,100) y a 927 en (110,108).
- **Limitación.** El [ensayo](../contraste_final.py) cubre las entradas de guion con un turno normal. Omite clics durante la carga de recursos y posiciones introducidas a mano, que no proceden de estas entradas.

## R105

- **Corregido.** [SC 73 y traje 51](../reloj_sonidos.py) dan 57 y 18 pasos en poses 6 y 7. El [brillo](../../game/cinematics/brillo.hpp) alterna 18–25, dos ciclos vacíos, 25–18 y otro vacío. Al moverse usa 26–31. La pausa da entre 3 y 51 pasos, probada para 0, 1, 5, 6, 30, 99 y 100.
- **Coincide.** [OC 754, SC 69 y 74](sonidos.md#r105--barco-fantasma) enlazan 72 con 77 por 801 y controlan el brillo. [La salida jugable](../../tests/debug.cpp) verifica ubicación, posición y reinicio. Con registros fijados la [sonda de sonido](../reloj_sonidos.py) anota seis ronquidos entre los pasos 18 y 297, diez aleteos entre 24 y 138 y golpes cada seis pasos.
- **Limitación.** La [medición de mezcla](sonidos.md#r105--barco-fantasma) separa órdenes, prioridad y cortes de la salida acústica. No hay registro analógico del equipo original ni una ejecución continua del paseo y carga del camarote en el planificador aislado.

## R109

- **Corregido.** En [LS 200/201 y SC 137](../tiempos_cuevas.py) coinciden 3.240 pasos de mirada, foco y registros, y 159 muestras de entrega. La cuarta amenaza espera 63 pasos. La mirada pasa por 4, 3 y 2. En la asignación del juego, 883 aparece en el paso 15 y el permiso en el 78. Al intercambiar ranuras se adelantan a 12 y 75. [Los menús](../../tests/debug.cpp) alternan súplicas y amenazas, prueban las dos filas extremas, salida y recarga.
- **Corregido.** [SC 137 desde 0C0A](../contraste_final_navegante.py) distingue conceder el permiso y recuperar los verbos. Antes el [motor](../../game/cinematics/playa.hpp) los devolvía al cerrar el retrato. Los 16 regresos medidos dan 21 pasos si ya llevaba la cabeza. Si la sacó para hablar, SC 108 deja el control en 27 o 30 según orientación y en 24 o 27 con las ranuras invertidas. En las zonas excluidas son 24. [La prueba de juego](../../tests/debug.cpp) comprueba que las órdenes y el guardado esperan hasta el último paso.
- **Limitación.** La [sonda](../contraste_final_navegante.py) fija la orientación dejada por SC 107 y usa los indicadores de sala y zona precargados. Omite el cambio gráfico, el seguimiento de cámara y el interior de SC 17. El instante medido es la ejecución de 0C42 y 0C4F, sin estimar la duración de la carga física.

## R129

- **Corregido.** [SC 130, 131 y B81C](../tiempos_final.py) cotejan 533 ciclos de posición y escala en nueve pares de puntos y tres arcos, incluido el vuelo inmóvil. Los hitos de persecución se dan en 147, 306, 426, 579 y 690. A422 y 0423 dan 36 pasos para cada rótulo, frente a los 15 anteriores. [SC 123, 124 y 132](../caidas.md) dan 285 de turno aunque se esté leyendo, 66 de lanzamiento y cambios en 33, 66, 105 y 141. Se prueba el [límite restaurable](../../game/partida.hpp) en [depuración](../../tests/debug.cpp).
- **Coincide.** [SC 124 → 125 → 131/132/133](../contraste_final.py) y el [turno jugable](../contraste_final.cpp) dieron 222 reintentos, las 16 parejas de salas y dos secuencias de 16 turnos. Coinciden destino, pose visible, avance de semilla, ciclos de vuelo, posiciones finales y duraciones de 402, 411, 441, 465, 468 y 480 pasos. Hubo 45 repeticiones del sorteo de pose, 19 con cambio. Se inyectó en cada extracción el par derivado de la semilla guardada de Isla. El intérprete hizo el sorteo y eligió la rama.
- **Limitación.** En [865E y 1570](../tiempos_final.py) se mantienen los bordes 120, 0, 24 y 0 de las salas 59, 43, 32 y 83. En el [callejón](../contraste_final.py) también se conservan 0, 8 y 16. Isla fija 24. La sonda precarga la sala, por lo que no permite elegir entre esos cuatro orígenes ni medir un paneo inicial. La inyección de registros tampoco revela la semilla global de una partida libre.
- **Corregido.** En [SC 129](../espuma.py) se compararon 5.040 celdas de selección, 823 ciclos de pose, 24 textos y 9.438 píxeles de voz y contorno. Las dos pasadas terminan en 843, 909 y 1.041 pasos con incrementos de lectura 0, 3 y 9. El [desenlace jugable](../../tests/desenlace.py) comprueba el avance tras la repetición.

## R131

- **Corregido.** En la [iglesia](../iglesia.md) la llegada a (145,142) consume 22 ciclos. El invitado pasa de X=341 a −25 a velocidad (16,4) y escala 252 mientras están disponibles las cuatro respuestas. [La marcha y el reloj](../tiempos_final.py) comparan las celdas 30–33 en 72 pasos y la espera de 303. Al objetar, el novio gira de espaldas al frente por la izquierda. La marcha de diez ciclos se corta en Y=124. Los dos trayectos del altar duran 14 ciclos hasta (110,132) y (178,132).
- **Corregido.** [LS 200, 0573](../balbuceo.py) cubre los cinco órdenes de respuesta. El balbuceo se interrumpe al elegir. Las 21 muestras, incluidos los cambios en 0, 39, 81, 120, 159, 195, 231 y 234, coinciden en posición, tinta y contorno con [la prueba del altar](../../tests/debug.cpp).
- **Limitación.** [La prueba Web](../../tests/boda.py) acredita el corte al altar en Isla. Las [medidas directas](finales.md#boda-vuelos-y-combate) aíslan capas y marcha. Falta un cuadro VGA simultáneo que incluya las máscaras del invitado y el menú.

## R133

- **Corregido.** [SC 135 y SC 146](../retrato.py) coinciden en los 23 textos, sus contadores, 35.596 píxeles y seis franjas de respuesta. Se contrastaron la paleta y las siete capas de la sala 89. [Los gestos](../desenlace.md#gestos-y-diálogo) usan dos parpadeos de 18 pasos. [El reloj](../reloj_sonidos.py) da los cambios iniciales en 33, 36, 48, 51 y 69. Los bloques siguientes ocupan 51, 84 y 36, sin contar la lectura. 289 se mantiene durante la respuesta elegida y deja tres pasos al retirarse.
- **Coincide.** [Los destellos](../desenlace.md#destellos) empiezan en 0, 39, 93 y 135 y restituyen en 21, 60, 105 y 147. [Isla](../../tests/isla.cpp) comprueba colores 2, 10 y 15 y la variante sin blanco. La mezcla de créditos se trata en [sonidos](sonidos.md#r133-y-r135--retrato-bucles-y-fuegos).
- **Coincide.** En [la prueba Web](../../tests/retrato.py) se detectaron los 560 píxeles de ambas respuestas, tres estados de paleta, la restitución de 10, 3 y 11, la segunda respuesta y el muelle. Con la máquina compilando, el menú apareció a los 50,50 segundos de reloj real. El ensayo pasó al ampliar su espera de 50 segundos. Esta demora del banco de pruebas no mide la cadencia VGA.

## R135

- **Corregido.** [SC 134 y traje 113](../reloj_sonidos.py) dan rótulos en 3, 24, 45 y 66 de 18 pasos cada uno. La explosión pasa de escala 5 a 245 entre 120 y 156 y desaparece en 192. En el cielo empiezan las poses 6, 7, 9 y 8 en 18, 39, 69 y 93. Se retira el actor en 126. [La prueba de recursos](../fuegos.py) verifica ocho acciones y 28 imágenes.
- **Coincide.** Con A943DE35 y 37A9ED27, [SC 159 y 160](../desenlace.md#repetición-y-cambios-de-plano) dan cinco figuras en ambos modos en 0, 69, 135, 198 y 258, con poses 7, 9, 8, 8 y 7. Cada figura ocupa 33 pasos, tres de espera del padre y una pausa de 18–33. [El motor](../../tests/isla.cpp) prueba posiciones, celdas y cambios de plano.
- **Limitación.** La [comparación de ambos planos](sonidos.md#r133-y-r135--retrato-bucles-y-fuegos) fija el par inicial. Se desconoce el consumo aleatorio anterior a cada corte. En Isla los fuegos y los destellos usan secuencias separadas. Tampoco se observó una parada explícita de SC 160 al enlazar con los créditos. El volumen se mide en la nota de sonido.

## R173

- **Corregido.** [SC 107 y 108](../contraste_final_navegante.py) con trajes 1 y 92 y marcha B81C miden 0, 3, 6 y 6 pasos de giro desde izquierda, derecha, frente y espalda. [El motor](../../game/puzzles/laberinto.hpp) usaba 9, 0, 0 y 0. La acción 10 dura 12 pasos al sacar y tres al guardar. El aviso al recolocar el collar se da después del giro. [La prueba](../../tests/debug.cpp) cubre las cuatro orientaciones.
- **Coincide.** La [condición anterior a 00FE](../contraste_final_navegante.py) rechaza los trajes 51, 79 y 92 y compara los dos textos con [el repertorio](../../game/dialogues/playa.json). Se verificaron tres combinaciones del collar y el aviso único. En 8, 9 y 12 se omiten ambos cambios. En pasillo y acantilado se espera al actor y luego 33 pasos. [La partida](../../tests/debug.cpp) comprueba la retirada al cruzar X=900 y la recarga.
- **Corregido.** En [373 muestras desde el cambio de traje](../tiempos_cuevas.py), sin tiempo de lectura, el comentario entra en el ciclo 25. El efecto 22 se solicita en 34, 42, 44, 46, 48 y 50, nueve ciclos antes al repetir. La respuesta final llega en 65 o 56. [La prueba de juego](../../tests/debug.cpp) cuenta las seis activaciones y restaura la primera búsqueda.
- **Limitación.** El [ensayo](../contraste_final_navegante.py) omite el repintado del nombre y la espera de lectura al recolocar el collar. La duración del aviso en una partida y la mezcla del efecto no se pueden obtener de las órdenes aisladas.

## R175

- **Corregido.** La [prueba de Mirar](../tiempos_cuevas.py) cubre 142 órdenes de los 15 objetos en 21 posiciones y 30 parejas. Antes diferían 103 giros o duraciones. Ahora se conserva el rumbo de llegada salvo en cuatro posiciones de clase 138 que siguen el cursor. Quedan 138 al alcance y cuatro fuera. [La distancia](../distancia_cuevas.py) acepta 1.089 de 4.225 puntos, incluidos ensayos diagonales a 15, 16 y 17.
- **Corregido.** [LS 210](../detalles_laberinto.py) verifica 25 reacciones y el cierre. La respuesta 22 usa un glifo de puntos suspensivos. En 18 prevalece 021B, que salta a 03D1. El texto alternativo de 023E es inalcanzable en los contadores 1–27. [Los clics](../../tests/debug.cpp) alternan objetos y comprueban 18 y 22.

## R177

- **Corregido.** [SC 169 y 170](../tiempos_cuevas.py) actualizan los índices cada seis y tres pasos. Antes cambiaban en cada paso. Coinciden seis índices en 72 muestras y los recursos PA de 256 colores de 39 y 65. Los trajes 1 y 92 usan 16 índices. Solo el índice 1 está en el ciclo. [Depuración](../../tests/debug.cpp) cubre 303–305, interfaz y restauración.
- **Limitación.** La [prueba de paletas](finales.md#laberinto-y-guía) lee PA y CO y contrasta órdenes. El motor reinicia la fase al cargar. Faltan capturas simultáneas del controlador VGA para comparar el cuadro compuesto y la fase de una partida histórica.

## R179

- **Coincide.** Para el juego, la [cámara](../camara_laberinto.py) avanza ocho píxeles en cada uno de 40 ciclos de 24 pulsos por sentido. [116 órdenes](../cruce_guybrush.py) dieron 5.427 ciclos, 38 cruces a izquierda, 18 a derecha y 60 sin cruce. Seis llegadas proyectan el umbral a X=315 o 326. [Las máscaras](../planos_laberinto.py) coinciden con la composición de referencia de 30 parejas, entre 4.219 y 28.048 cambios de píxel por fondo.
- **Limitación.** La [prueba auxiliar](../../tests/camara_laberinto.py) comparó seis índices durante 18 pasos. El recorrido del editor duró 626 pasos frente a 874 del juego por la interpolación de ruta. Esa comparación no certifica el cuadro completo de DOS. El editor queda fuera del alcance.

## R181

- **Coincide.** En [SC 127](../retrato.py) las 16 tarjetas del juego conservan las esperas, con 18 pasos de negro entre ellas. [El registro](../desenlace.md#tarjetas-de-sc-127) sitúa las tarjetas 1, 13 y 16 en 18, 2.670 y 3.033. El aviso se repite cada 102 pasos, 33 visibles y 69 ocultos. La edición de menús, tarjetas y eventos de entrada pertenece al editor y queda fuera de esta revisión.

## R191

- **Corregido.** En [LS 207 de la cima](../tiempos_cuevas.py), el primer acierto activa 436, la imagen 952, el efecto 43 y la pose 2 del traje 108 durante 93 pasos. El segundo usa 46 y pose 6 del 112 durante 24. Antes duraban 31 y ocho. Se cotejaron 236 muestras, incluidas las celdas elegidas por DAA6. [El disparo y la carga](../../tests/debug.cpp) mantienen la elección de Herman.
- **Corregido.** Desde la puerta 745, [las marchas](../vuelta-melee.md) proyectan (2,122) en (6,122). Los trayectos hacia Bob, vuelta, retirada de Bob, llegada sin él y salida suman 74 muestras en 15, 13, 20, 13 y 13 ciclos. [La sonda](../tiempos_cuevas.py) compara otras 136 del rescate. Herman va a (57,98). Los tres tripulantes caminan por el suelo hasta (94,98), (79,98) y (64,98) desde los pasos 33, 51 y 75. El saludo pasa de 66 a 114. La salida dura 45 ciclos sin Bob y 50 con él. [La prueba de Isla](../../tests/raiz.py) comprueba las posiciones de los pies.
- **Corregido.** [LS 204](../contrastar_bob.py) conserva 42 intervenciones y 14 opciones. Las seis órdenes del gesto de Bob duran 27 pasos y la del tiempo espera 15 antes. [Los menús](../reloj_bob.py) dan 84 esperas, 48 protestas en cuatro ramas y 414 muestras de reacción. La exclamación pasa de 106 a 228 desde 0B38. [Las celdas 39–47](../../tests/isla.cpp) se prueban sobre el fondo.
- **Limitación.** Las [medidas de Bob](../bob.md#protestas-botella-y-salida) usan tres pares iniciales y omiten la latencia hasta SC 14. [LS 202](../laberinto.md#bob-en-el-acantilado-de-la-sala-70) da 93 pasos de espera y 27 de gesto, sin una llamada indirecta demostrada en partida. En [LS 206](finales.md#barco-fantasma-bob-y-herman) se fijó 03DD y se omitió la impresión. Se ensayó la interrupción inmediata de Herman y la espera completa. Quedan sin traza los desfases intermedios, labios de Otis y orden de las capas al cruzarse.

## R193

- **Coincide.** [Proyección y tolerancia de ocho píxeles](../alcance_cuevas.py) dieron 124 puntos idénticos y 112 alcanzables. Se compararon [6.004 rutas](../rutas_cuevas.py) en 30 parejas, [912 órdenes](../comparar_sonda.py) en 2.636 ciclos y [140 marchas de Guybrush](../marcha_cuevas.py) en 3.790 ciclos.
- **Coincide.** Los [tres pasos del actor 11](../pasos_navegante.py) dieron 693 posiciones y 231 rumbos, 126 de frente y cinco de espaldas. La [reorientación](../reorientar_cuevas.py) compara 108 marchas y 4.908 ciclos en dos órdenes. El [giro](../ritmo_navegante.py) cuadra en 4.608 celdas y seis acciones. [Marcha y reposo](../marcha_navegante.py) dieron 140 secuencias. Los [1.856 perfiles](../perfiles_cuevas.py) dan la firma `c2afbba6`.
- **Corregido.** La [lectura en pantalla](../../tests/ruta_pistas.hpp) se acerca a la primera puerta si hay dos a la derecha y vuelve a comprobar la cabeza, incluso reflejada. En la tanda **1.3.2**, [el registro nativo y Web](../../tests/cobertura_recorrido.py) coincide en las pistas de ambas partidas. Por separado se comprobaron las 58 entradas. Herman leyó 27 pistas, tres de frente y dos de espaldas por perfil. La única consulta al inventario fue horizontal en el paso 250031. La tripulación leyó 16 por inventario, tres de frente y dos de espaldas. [Los seis órdenes de reclutamiento](../../tests/tripulaciones.py) alcanzaron ambos finales en nativo y Web. Son pruebas de Isla. Los conteos de [la tanda anterior](finales.md#laberinto-y-guía) corresponden a otra ejecución.

## R200

- **Corregido.** En [los pasajes 760, 761 y 782](../dialogos_fantasma.py) se recuperaron los avisos y la posición de la rampa (74,104). Las otras dos llegadas son (267,100) y (54,102). [Los diálogos](finales.md#mensajes-del-laberinto-y-del-barco) incluyen las dos negativas del collar, saludo, marca de Bob y muelle y las tres variantes de los pollos. Son 33 páginas y 35.526 píxeles sin diferencias de composición. La tinta y el borde vienen de la copia. Fondos y poses son de Isla.
- **Corregido.** En [las literas](../literas.py) las zonas de 764 y 765, poses y capas del traje 50 coinciden en 726 ciclos de seis recorridos. Al pasar de X=119 a 121 en el paso 6 se ocultan en el 3 y vuelven en el 114. [La prueba de la pluma](../../tests/literas.hpp) pulsa a ambos lados de la reactivación y restaura nueve estados. Dos cosquillas habilitan 762.
- **Corregido.** El [índice 0O y la marcha del imán](../tiempos_cuevas.py) dan estado 0 y dueño 15 para 754, 759, 783 y 791. La llave llega en el paso 63, antes 21, tras tres oscilaciones y nueve avances. Se cotejaron 64 muestras. El [parche 759](../llave-fantasma.md#pared-del-camarote-al-recoger-la-llave) cambia 225 de 256 índices en (144,56). [La prueba](../../tests/isla.cpp) comprueba la pared tras coger, cargar y regresar.
- **Corregido.** [La alarma y la ronda](../ronda_fantasma.py) coinciden en 1.084 muestras de 16 parejas de frases, 90 de ronda y 81 de reposo. El capitán avanza y vuelve en siete ciclos por tramo. Los seis primeros intervalos de chirrido son de seis pasos y el último texto y la respuesta duran 45 y 57. En [OC 803](../llave-fantasma.md#ronda-y-alarma) desaparece 802 en 186 y vuelve el marinero en 267. [La partida](../../tests/debug.cpp) impide guardar durante la retirada, la vuelta y la ronda y permite engrasar tras la carga.
- **Coincide.** Los [guiones de la cubierta](../collar.md#puertas-de-la-cubierta) y [de la bodega](../llave-fantasma.md#puerta-derecha-y-raíz) dan los estados esperados en Isla. [Depuración](../../tests/debug.cpp) y [prueba del imán](../../tests/iman.py) recorren acceso con y sin collar, excusas y huida, dos órdenes de la llave, escotilla, jarra, rata, grasa, herramientas, cajón y raíz. [El regreso](../regreso-raiz.md) distingue recoger 783, salir por 745 y activar 383 al recibir la botella, incluido el salto de escena. [Las partidas](../../tests/recorrido.cpp) verifican ambas salidas del acantilado hasta los créditos.
- **Limitación.** Los [ensayos de literas](../pluma.md#pies-y-botella-en-las-literas) fijan X, sin marcha previa ni cuadro completo. El formato anterior a `BUNKCLOCK` no permite saber cuánto llevaba oculta la botella. En [la alarma](../llave-fantasma.md#ronda-y-alarma) falta el intervalo desde el clic al inicio. Los ensayos de órdenes no conservan una partida VGA por variante para contrastar la retirada completa del traje, la carga de la aldea o todas las recargas. [El inventario de objetos](finales.md#barco-fantasma-bob-y-herman) acredita el estado de 791 sin hallar una orden que lo dibuje.
