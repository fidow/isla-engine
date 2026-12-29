# Auditoría VGA de la travesía

Esta revisión amplía [el inventario anterior de la travesía](fidelidad/cierre-mar.md). Sus R remiten a ROADMAP en `3fa9686`. La base de trabajo fue `34b2abd`. Las cifras usan pasos del motor a 30 Hz. Un ciclo normal del guion abarca tres pasos.

Hay tres clases de evidencia. Las sondas por bloques ejecutan las rutinas originales con estados preparados. Las [pruebas de partida íntegra](auditoria_mar_vivo.py) restauran instantes de una [partida jugada con entradas normales](partida_completa_vga.py) y actúan con el ratón o el teclado, sin modificar la memoria. Solo las operaciones de F5 comprueban las funciones internas de guardar y cargar. Los recorridos nativos y web prueban Isla. Cuando hay contraste se identifican ambos lados y la magnitud cotejada.

## R200 · Tripulación en cubierta

**Corregido.** [La sonda de cubierta](auditoria_mar.py) ejecuta las ramas de LS 204, OC 267, SC 14, SC 17 y SC 32 en la copia VGA. [El programa de contraste](auditoria_mar.cpp) entra desde el estado de la receta, en cubierta y con los pies en (114,125). Usa clic secundario, teclas y clics sobre rótulos o sobre la escena. [El motor](../game/puzzles/tripulacion.hpp) ya mantiene oculta la botonera hasta terminar la respuesta, hace las pausas, distingue el papel disponible del recogido y conserva los gestos de los actores 8, 4 y 5.

| Acción | Medida del original y del motor |
| --- | --- |
| Preguntar por los muchachos o por el tiempo | Respuesta de 4 en 66 o 117. Control en 132 o 204. |
| Pedir ayuda | Los tres miran al protagonista. El actor 8 habla en 123 y el control vuelve en 258. |
| Enseñar el mapa | La pregunta acaba en 99. SC 14 cede dos veces. El tema queda usado en 105. Los 11 cambios siguientes empiezan en 108, 141, 144, 168, 192, 216, 219, 243, 246, 270 y 273. Las respuestas llegan en 297, 429 y 468. Control en 534. |
| Acusar de motín | Las dos opciones del submenú llevan a la misma respuesta. Control en 477. Un clic en la escena activa el verbo por defecto, lo lee y vuelve a pronunciarlo en 483. Control en 546. |
| Volver a cuidar el barco | La fila de salida y el clic en la escena principal devuelven el control en 102. |
| Agotar temas | Primera vez en 171. Al repetir, en 78. El bit 502 solo cambia al responder el tripulante. |
| Mirar, empujar o tirar | La última frase permite cambiar de verbo desde 120 o 210, aun visible. El actor 4 conserva el gesto 11. |
| Usar a solas, con tinta, cuerda o vino | Hay tres respuestas distintas. Las cuatro aceptan otro verbo sin esperar al final del texto. |

Coinciden 24 rutas, 1.875 muestras de estados y capas, 66 menús con 104.559 píxeles de tinta y 69 páginas con 88.892 píxeles de texto y contorno. Los menús empiezan en (0,145), sin números impresos, con filas de ocho píxeles. La acusación ocupa dos líneas y la definición, tres. Se comparan la máscara de texto, las celdas y las posiciones del guion por separado. La sonda fija la semilla al salir del primer sondeo del menú. Supone que SC 14 entrega el resultado antes de que LS 204 lo lea en el mismo ciclo. Si la ranura de entrada va después, aún puede haber una cesión más. En la partida íntegra, el grupo `tripulacion` encadena siete conversaciones desde `cubierta_receta`. En las cinco con pregunta, SC 14 fue la ranura 1 y LS 204 la 5. La entrega de la selección tras el texto tardó 14 o 15 fotogramas del núcleo a 70,086 Hz, dos ciclos de guion. Las marcas 328, 329, 330, 331, 333 y 502 empaquetadas en ese orden dieron 1, 9, 11, 27, 31, 63 y 63. Queda sin observar una disposición inversa durante una partida jugada.

**Corregido.** LS 205 escoge un tripulante cada 93 pasos. En 373 muestras de reposo se obtuvieron 12 sorteos, en el orden 8, 5, 5, 8, 4, 4, 5, 5, 5, 4, 8, 5. Se aisló este guion del resto de consumidores del generador. [El guardado](../game/partida.hpp) conserva reloj, actor y postura en un sufijo opcional. Se comprueban 24 restauraciones y la carga sin sufijo en el motor.

### Primera entrada en el camarote y mando durante la marcha

**Corregido.** En las 24 rutas la marca `camarote` de LF 7 daba (160,140) en los dos juegos. En la copia el actor miraba al frente. Isla lo dejaba mirando a la derecha y descartaba las órdenes durante la marcha. [La sonda de LS 200](auditoria_mar_camarote.py) restaura `arenga`, alcanza la primera entrada en LF 7 y lee el reloj, las coordenadas, la orientación, la actividad del texto, el verbo Mirar, el estado del cajón y la disponibilidad de entrada. [La prueba de Isla](../tests/sopa.cpp) avanza desde el final de la arenga por ciclos de tres pasos. Se compararon 50 ciclos por recorrido, con **350 de 350 muestras coincidentes** en tres repeticiones.

| Entrada en LF 7 | Resultado medido desde el ciclo 0 |
| --- | --- |
| Sin órdenes | Pies en (32,134) al entrar. La marcha empieza en 2 y acaba en (160,140) en 18. El actor mira al frente en 19. La frase desaparece en 37. |
| Tecla L en 5 | Mirar se mantiene desde 6, incluida la frase. |
| Clic en (205,115) en 8 | Llegada a (205,130) en 24 y frase de 25 a 42. |
| Mismo clic en 23 | La frase continúa. La marcha acaba en (205,130) en 29, mirando a la derecha. |
| Abrir en 5 y cajón en 8 | Llegada a (118,120) en 18. La acción 10 ocupa los ciclos 19 a 22. El cajón se abre en 23. La entrada vuelve en 24. |
| Salir por la puerta en 8 | En 16 se llega a cubierta en (111,79), sin la frase de LS 200. |
| Escape en 8 y 23 | Se mantienen el recorrido y la duración de la frase. |

[El acceso](../game/rooms/costa.hpp) proyecta dos veces la posición de la puerta, conserva la marcha de las zonas y espera al último destino señalado. Durante la carga de LF 19 se leyeron en el mismo ciclo el punto anterior, uno intermedio y el nuevo. Se compara la lectura en la que SC 4 ya ha limpiado el objeto de la orden. En los demás ciclos se toma la muestra más frecuente. Los estados de memoria de la copia incluyen la postura y el contador de frase. La prueba cruzada compara la presencia del texto, sin afirmar identidad de cada gesto.

**Prueba web.** [La travesía en Chromium](../tests/viaje.py) reconoce el primer cuadro de LF 7 por el regreso del panel. Mirar se ignora en ese cuadro y se acepta un ciclo después. La prueba coteja los píxeles de la frase «Estoy perdido.» en (160,60), su ausencia en los ciclos 18 y 37, su presencia en 19 y 36 pese a pulsar Escape y la posición (160,140) al guardar en 37.

## R45 y R71 · Guiones simultáneos

**Coincide.** En la misma [sonda de cubierta](auditoria_mar.py), las órdenes de OC 260 y 264 reservan LS 251 con marca F. EN 19 reserva LS 205 sin ella. En las ocho combinaciones de esas dos órdenes y los cuatro modos de SC 18, los estados de las ranuras pasan a 1 y 129. La mecha sigue avanzando. Su demora final de 120 deja la ranura lista al ciclo 21. El contador de reposo conserva las 180 unidades hasta SC 19 y después necesita 31 ciclos. [La prueba nativa](../tests/sopa.cpp) abre el menú con la mecha encendida y comprueba el disparo en vacío y la pausa de LS 205. [El avistamiento](../game/puzzles/sopa.hpp) deja la tripulación en reposo durante la escena de modo 1.

**Coincide en las cuatro rutas ensayadas.** Desde `canon_cargado`, el grupo `canon` prende 951 sobre 260. Disparar en vacío y hablar con la tripulación extinguen LS 251 a los 328 fotogramas del núcleo con humo 82 y bit 399 a cero. Durante la conversación LS 204 sigue activo y LS 205 permanece detenido. Salir por la escotilla retira LS 251 a los 172 fotogramas y deja el cañón cargado. Al volver siguen el actor 6 en pose 6 y la variable 356 a 1. Entrar en la boca retira LS 251 a los 356 fotogramas con SC 104 activo y sin el disparo vacío. Al recuperar el control en la playa se obtiene el mismo inventario que por el atajo de la cacerola. Las cifras de vídeo incluyen la orden y las esperas de la prueba.

**Limitación.** En partida se observaron los modos 1 y 2, sin un itinerario que encadene todos los modos 0 y 3 preparados por separado. [Cañón web](../tests/canon.py) prueba la cancelación, el disparo en vacío y el atajo. El tiempo entre chispa y humo en la ejecución web fue de 4,50 s.

## R45 y R83 · Efecto 28 y transición de la sopa

**Comparación directa con límite.** [La sonda de SC 105](auditoria_mar_vapor.py) ejecuta las rutinas x86 de la interrupción del reloj, el controlador AD 28, la espera y la consulta de actividad en la misma memoria. La consulta 00CF lee el indicador original de DS:5B34. Se registra la petición de 115 sin reproducir esa pieza. Se omiten marcha y dibujo, ya medidos por [la sonda de travesía](reloj_barco.py). Se varían cuatro fases del controlador y las 48 posiciones posibles del contador al pedir el efecto.

| Casos preparados | Primera consulta libre | Solicitud de música | Mareo | Comienzo del cierre |
| --- | --- | --- | --- | --- |
| 42 | 90 | 108 | 171 | 234 |
| 150 | 93 | 111 | 174 | 237 |
| Motor | 93 | 111 | 174 | 237 |

El indicador baja entre las interrupciones 1.429 y 1.432. En la fase 4, un desfase de 8 permite verlo en el ciclo 30 y uno de 9 lo traslada al 31. Los recuentos describen entradas de prueba. Se desconoce la frecuencia real de cada fase. Se mantiene la variante del ciclo 31, que a 30 Hz supera las 133.429 muestras de control. El número de pulsos de CPU por actualización cambia durante la carga.

**D063 · Medición directa con reserva de temporización.** El grupo `vapor` parte de `antes_canela` y cambia el instante en que se añade el último ingrediente. Con el perfil de 2.750 ciclos, en 55 órdenes hubo 40 lecturas libres a los 29 ciclos y 15 a los 30, entre 187 y 193 unidades de VAR[11]. Desde la lectura libre siempre transcurrieron seis ciclos hasta pedir 115 y 27 hasta el mareo.

[Perfiles de la espera](auditoria_mar_perfiles.py) usa una partida F5 de 25.097 bytes y la recarga en procesos independientes. En la tanda de 50 ensayos se observaron las siguientes esperas.

| Escala | 29 ciclos | 30 ciclos | 31 ciclos |
| --- | ---: | ---: | ---: |
| 1,0 | 4 | 0 | 0 |
| 1,2 | 0 | 4 | 0 |
| 1,3 | 0 | 3 | 19 |
| 1,4 | 0 | 0 | 14 |
| 1,5 | 0 | 0 | 6 |

En 1,3, esperando tres fotogramas antes del clic en (196,94), la consulta quedó libre con 31 avances de seis unidades. Con nueve fotogramas de espera los primeros incrementos fueron 6, 7, 7, 7 y 6. Se liberó a los 30 con 183 unidades acumuladas. Con reloj regular sí se obtuvieron 111 y 174 en los 19 ensayos estables de 1,3, como en el motor. La distribución cambia con la carga del equipo. No se asignó una probabilidad a los resultados ni se alteró el reloj normal del motor. El cierre de imagen y el cursor no se han alineado simultáneamente con cada muestra de audio.

## R65 y R69 · Inventario y cacerola

**Corregido.** [La sonda de la cacerola](auditoria_mar_olla.py) despacha eventos de SC 4, comprueba los reenvíos y la distancia en SC 2, ejecuta las ramas de OC 176 y contrasta [las acciones del motor](../game/rooms/costa.hpp). El original da un destino en (197,126). Se coloca al actor en ese punto al comprobar la distancia. Antes de aplicar el objeto, SC 2 ejecuta el gesto 10 de espaldas durante 12 pasos con la celda 39. En ese intervalo el motor bloquea nuevas órdenes.

Se contrastaron 44 casos, 19 con reenvío del objeto de inventario, 31 con texto y 16 con salida a SC 105. Cada uno de los ocho ingredientes se probó primero y último en los dos órdenes. Se incluyeron la tinta repetida, la sopa acabada y el intento sin receta. En las 28 vías sin cambio de escena, SC 4 acepta Mirar con la frase aún visible. Se comprueba la orden de sonido mediante su identificador.

OC 176 en 0442 retira libro 80, pluma 81, papel 91, marcapáginas 92, llave 175 y carta 940. Se verificaron los seis con la cacerola primero y los reenvíos de 80, 81 y 175. Ninguno suma un ingrediente. El papel perdido elimina el tema del mapa sin borrar el bit de conocimiento de la receta. [Las pruebas de sopa](../tests/sopa.cpp) descartan los seis mediante clics, guardan y recargan tras cada uno, añaden tinta después y comprueban que libro y carta no reaparezcan en la isla. El registro de [la sopa](../game/puzzles/sopa.hpp) conserva el formato anterior si no hay descartes nuevos.

**Corregido en la interfaz.** En el grupo `fuego`, Usar el papel 91 entra en LF 84 con guion de verbos 63. El marcapáginas 92 responde «Eso no parece funcionar.». Libro 80 y pluma 81 sí abren la segunda selección y el fuego en (192,116) consume cualquiera de los dos para dar 951. [La ruta del barco](../tests/ruta_barco.hpp), [el equipaje](../tests/equipaje.py) y [el cañón](../tests/canon.py) emplean la pluma. El grupo `opcionales` echa los seis objetos en la olla sin añadir ingredientes. El grupo `finales` utiliza cada uno de los ocho ingredientes como último. En los ocho itinerarios se vuelve a (197,136) con los bits 427–434 activos y la variable 258 a 1.

**R69 · Coincide para las cuatro órdenes físicas.** El grupo `petalo` vuelve al bosque después de comprar el barco, recoge el pétalo y llega con él a la cocina. Empezar por 670 y señalar el fuego 179 o la olla 176 da una negativa y conserva el pétalo. Empezar por el fuego muestra «¡Ayy! Está caliente.» inmediatamente. Empezar por la olla y añadir el pétalo lo descarta en silencio. Ninguna orden da 951 ni cuenta un ingrediente. El salto 00D9 del fuego con argumento 670 solo se obtuvo inyectando el argumento en la prueba anterior.

## R65 y R173 · Tinta, catalejo y collar

**Coincide en las órdenes ensayadas.** En el grupo `tinta` se seleccionan ambos objetos de la lista. [El contraste nativo](auditoria_mar.cpp) comprueba las respuestas y la activación del guion, antes y después de terminar la interacción. Los 28 estados de 24 órdenes incluyen las variantes de catalejo 843 y lente en LF 80, 15, 16 y 11, además de la cabeza 311 y el collar 312 en LF 25, 39, 70 y 77. Solo el catalejo completo en 16 y 11 inicia SC 154. Con el collar puesto, 311 hace que SC 107 lo retire antes de orientar la cabeza. No se pierde tinta en estos ensayos.

**D070 · Corregido.** El grupo `collar` usa 312 desde cinco puntos de LF 70. Se midió el giro en ciclos y el tiempo del actor 12 con traje 51 y pose 6, un píxel por debajo de los pies. Se comprobaron los nombres «collar en Guybrush» y «collar en navegante», el bit 357, el cambio de verbo con «Qué raro me queda.» aún visible y la retirada sin otro SC 138.

| Punto | Orientación inicial | Giro | Efecto |
| --- | --- | ---: | ---: |
| 110,96 | derecha | 2 | 20 |
| 65,106 | izquierda | 0 | 20 |
| 83,125 | frente | 2 | 20 |
| 110,84 | fondo | 2 | 0 |
| 110,85 | fondo | 2 | 20 |

La posición 110,84 separa las zonas de ambos actores. Falta comprobar si una misma coordenada compartida por dos zonas da respuestas distintas según la procedencia. En `abordaje`, SC 75 pasa por (271,103) con poses 3, 7, 6, 8 y 5. Con permiso y sin collar se abre la lista de excusas. Con el collar se repite SC 138 y SC 69 cede un ciclo antes de devolver los verbos. [La secuencia del barco](../game/cinematics/fantasmas.hpp), [los estados de isla](../tests/entregas_isla.hpp), [el modo de prueba](../tests/debug.cpp) y [el recorrido web](../tests/laberinto.py) cubren la corrección.

### Coordenadas del primer plano de LF 86

**Coincide en las coordenadas del retrato y del regreso.** [SC 137](../src/salas/DISK_0008/LE/LF_0025/SC_0137.sc) guarda las dos coordenadas de LF 70 en 0120 y 0125. Pone al actor en (0,0) con elevación 200 en 012A–0135, carga LF 86 y recupera las coordenadas de LF 70 en 0C11–0C15. Las cinco marcas de conversación de cada una de las 24 rutas dieron (123,49), dirección 1, con el actor elevado fuera de la imagen. Es la proyección de (0,0) al único cuadrilátero de LF 86, entre (123,49) y (163,85). Las 24 entradas al acantilado, las 12 restauraciones y los 24 regresos tras el permiso dieron (110,96), dirección 1.

[El inspector](recorrido_vga_estado.hpp) mantiene `hero` como posición del mundo y expone la proyección del retrato de SC 137 en `portrait_anchor`. [Las parejas](parejas_vga.py) indican cuándo emplean esa proyección, con ambas coordenadas del mundo en columnas aparte. El ajuste corresponde a la comparación de estados. El dibujo del primer plano usa [las capas de los ojos y el collar](../game/cinematics/entrega.hpp).

## R65 · Marcha, cámara y llegada a los objetos

**Corregido.** [El registro de marcha](auditoria_mar_pasos.py) compara el último estado de cada VAR[11] con [la traza del motor](auditoria_mar_pasos.cpp). El núcleo a veces se detiene entre las escrituras de X e Y de un mismo paso. Se conservan las muestras crudas en `mar_pasos_fuente.json`. En `mar_pasos.json` se informa de la demora inicial del botón y se alinea el primer desplazamiento al ciclo 1. Se compara cada cambio con el instante, X, Y, orientación y cámara juntos. La llegada se comprueba aparte, al asentarse la sala nueva.

En 48 órdenes coincidieron los 860 cambios y los 48 destinos. Se midieron 15 respuestas o cambios de sala que también coincidieron en el ciclo. Para LF 72 se completa el ciclo del primer texto a fin de incluir el desplazamiento que se produce después de la impresión. [La prueba de alarma](#r200--alarma-en-el-camarote) continúa hasta devolver el control.

Los ocho casos de `tierra` contrastan también la frase o la sala tras Usar tinta. El contador indica los ciclos hasta el primer texto o el cambio de sala.

| Sala y objeto | Pies al responder o al llegar | Ciclos | Resultado |
| --- | --- | ---: | --- |
| 20 y 272 | 230,91 | 18 | «No llego desde aquí.» |
| 25 y 300 | 121,139 | 5 | Rechazo seguido de «Podría ser una trampa.» |
| 25 y 310 | 437,136 | 2 | «Creo que están teniendo una grave discusión.» |
| 40 y 572 | 198,121 | 12 | «No llego desde aquí.» |
| 40 y 584 | 199,142 | 11 | «Baaj.» |
| 130 y 18 | 136,191 | 7 | LF 3 |
| 131 y 18 | 137,137 | 25 | LF 5 |
| 132 y 18 | 291,141 | 20 | LF 6 |

[Las órdenes de la isla](../game/cinematics/playa.hpp) usaban una zancada por paso en varias salas. Ahora [el recorrido a pie](../game/rooms/archipielago.hpp) respeta los tres pasos por avance, la proyección del acceso al objeto y el giro final. Al leer el cartel 995 se llega a (436,124). Al salir por 575 con la presa intacta se llega a (225,165), tras la proyección del destino (227,162). La pasarela de 747 añade la espera de OC 746 antes de la cubierta.

[La cámara](../game/rooms/costa.hpp) mantiene la zona central y recorre franjas de ocho píxeles. En LF 20, caminando desde (344,105) hacia (284,122) permanece en 184, mientras que hacia (470,113) está en 224 al detenerse el personaje y termina en 304. [La prueba de restauración](../tests/debug.cpp) guarda y recupera durante ese barrido. En LF 25, LS 209 lleva el borde a cero cuando el actor cruza al oeste de 260. Desde (329,137) el primer avance de la cámara es en el ciclo 11, tras pasar por X 257. Se contrastaron además las cámaras de LF 11, 15, 69, 75 y 77. Los estados de partida se fijan en los puntos registrados. No se midieron todos los posibles redireccionamientos de una orden ya en marcha.

## R200 · Alarma en el camarote

**Corregido.** [La sonda de LS 201](auditoria_mar_alarma.py) restaura `camarote_fantasma`, cambia la espera previa al clic y ejecuta dos tipos de orden. Se puede andar hacia (147,125) o intentar coger la llave en (149,63). Cada marcha inicia su primer avance en el ciclo 1. Se tomaron 70 órdenes hasta obtener las 16 parejas de frases, cuatro por cuatro. La distribución depende de los sorteos de SC 156 previos a la alarma. Se conserva la primera toma de cada pareja. [La prueba de Isla](auditoria_mar_alarma.cpp) usa los dos registros de la copia en el primer ciclo de congelación, antes de los dos sorteos de LS 201.

Hubo 1.276 muestras coincidentes de posición, orientación y texto de ambos actores. Se normaliza el signo `^` de la fuente como puntos suspensivos. Desde la primera cesión de LS 201 se compararon 1.116 estados de bloqueo y 840 pares de registros del generador durante la congelación. Al devolver el control puede reanudarse SC 156. El intervalo de la medición del generador acaba antes de esa devolución. En el ciclo 9 Isla ya reserva la interrupción. En la copia la bandera de entrada baja al ejecutarse el guion en el 10. Se ensayó la tecla L al cruzar el umbral y con demoras de uno a siete fotogramas, tanto caminando como al intentar recoger la llave. Ninguna de las 16 órdenes cambió el verbo. Isla también rechaza la orden al cruzar el umbral. [La sonda de LS 202](auditoria_final_barco.py) cubre el acceso anterior, incluido el momento de la interrupción. Los valores siguientes son ciclos del guion.

| Primera respuesta en LS 201 | Aparece | Se retira | Aparece la segunda | Vuelve el control |
| --- | ---: | ---: | ---: | ---: |
| 0048 | 13 | 37 | 48 | 57 |
| 006F | 13 | 54 | 65 | 74 |
| 00BA | 13 | 41 | 52 | 61 |
| 00EA | 13 | 38 | 49 | 58 |

[La escena](../game/puzzles/iman.hpp) conserva el giro del capitán de izquierda a frente y derecha, y el de Guybrush en sentido inverso. En el ciclo 9 se cruza X 180, en el 10 se inicia la orden de vuelta y en el 13 se imprime la primera frase antes de mover los pies de X 200 a 208. Los dos botones del ratón dejan la frase en pantalla. El primer paso de regreso del capitán coincide con la segunda línea. [La regresión nativa](../tests/debug.cpp) verifica que la tecla L aún no cambia el verbo al octavo ciclo y sí al noveno, con la línea a la vista. Antes se esperaba a que desapareciera. Las cuatro duraciones observadas de la segunda frase, en orden de guion, son 19, 32, 29 y 21 ciclos. La comparación de estas duraciones corresponde a la velocidad de texto normal.

En la compilación web de la auditoría, [la alarma](../tests/alarma.py) mostró las respuestas 1 y 4. En el ciclo 56 la tecla L aún no surtió efecto. En el 57 cambiaron el panel y el verbo mientras la segunda frase seguía visible. [El recorrido del imán](../tests/iman.py) obtuvo la llave, guardó, recuperó y volvió a entrar en el camarote. Desde el siguiente destino de prueba llegó hasta el cajón de LF 75 y lo abrió. Estas dos pruebas ejercitan Isla en el navegador.

## R63 · Ranuras del primer plano

**Coincide en las seis órdenes ensayadas.** [La sonda de la tripulación](auditoria_tripulacion.py) comienza tras la inmersión y recluta a los tres compañeros en los órdenes OCM, OMC, COM, CMO, MOC y MCO. En los seis, el campo `plano` mostró a LS 200 en la ranura 3 antes de SC 49 en la 7, con 373 o 374 fotogramas de vídeo en común. [La prueba de Meathook](../tests/meathook.py) completa la visita en web.

**Limitación.** En la [matriz preparada](fidelidad/cierre-mar.md#r63), 60 de 240 distribuciones de ranuras permitían el orden inverso. En estas seis partidas no se alcanzó ninguna. Los fotogramas de coexistencia de dos guiones no equivalen a los 141 pasos de la animación.

### Órdenes sobre el mapa y la receta

**Corregido.** [La sonda de los documentos](auditoria_mar_documentos.py) vuelve a la misma fila visible antes de cada orden de teclado o ratón en la copia íntegra. [La prueba nativa](../tests/sopa.cpp) reproduce las órdenes con el inventario de seis filas. Coinciden sala resultante, verbo, objeto seleccionado y texto en **273 de 273** casos. El mapa 449 se ensayó en LF 7, 14, 19 y 48. El papel 91, en las tres primeras. Cada combinación incluye los doce verbos por teclado y con ambos botones, más tres destinos de Dar.

[OC 449](../src/salas/DISK_0002/LE/LF_0035/RO/OC_0449.sc) da prioridad a Mirar con el botón derecho salvo al Hablar. [OC 91](../src/salas/DISK_0005/LE/LF_0007/RO/OC_0091.sc) mantiene el verbo elegido. En ambos documentos, ocho verbos provocan cuatro respuestas de rechazo y Dar espera al destinatario. Al señalar el fondo se mantiene Dar. Al repetir el objeto se anula y otro objeto de la lista da la respuesta genérica. Se registraron 43 aperturas de LF 63 y 18 de LF 84. En la cocina, Usar el mapa prepara una combinación. En la costa, leerlo da la respuesta específica de la zona.

## R71 y R149 · Mecha, disparo y cable

**Medición directa.** [La sonda de efectos](auditoria_mar_efectos.py) inicia cuatro procesos independientes. En la copia en ejecución registra cambios de actividad y PCM a 48 kHz. En Isla mide cada efecto aislado con la [sonda de sonido](auditoria_sonido.cpp). Los niveles de la tabla son los de Isla menos los del núcleo, en dB. Con varias activaciones se usa la mediana de la copia.

| Efecto y trayecto | Marcas | Diferencia de pico | Diferencia RMS |
| --- | ---: | ---: | ---: |
| 9 al subir | 6 | −1,139 | −0,404 |
| 10 de ida | 1 | −0,418 | −0,178 |
| 10 de vuelta | 1 | −0,252 | −0,135 |
| 12 de ida | 1 | −0,574 | −0,528 |
| 30 en vacío | 1 | −0,353 | −0,081 |
| 30 al viajar | 1 | −0,296 | +0,015 |
| 29 en vacío | 1 | −0,757 | −0,077 |
| 29 al viajar | 1 | −1,473 | −0,762 |

**Corregido en parte.** Antes del ajuste del sintetizador, en vacío el pico de 30 quedaba 7,203 dB por debajo. El de 10 en la ida quedaba 2,210 dB por encima. El cambio en la forma de onda y la separación de 192 muestras entre voces de 10 redujeron esas diferencias. La activación de 12 se observó solo en la ida. En 29 aún entra señal del efecto anterior. Estos intervalos no aíslan el timbre de cada operador ni miden la latencia física de salida.

**Coincide la decisión sobre la mecha.** [La comprobación por grupos de audio en tres rutas](auditoria_sonido_mezcla.md#r71) acota el solape de los efectos 29 y 30. Con Guybrush dentro, dura entre 584,98 y 599,27 ms en la copia y 600 ms en Isla. Sin pasajero no hay solape audible. En la copia, 30 se detiene entre 57,06 y 71,33 ms antes de que suene 29. En Isla ambas órdenes se emiten en el mismo paso. Esa diferencia de entrega sigue medida por separado.

Para 28, [la mezcla en partida](auditoria_sonido.md#mezcla-en-partida) y [los datos de la ruta](auditoria_sonido_partida.json) registran señal sobre el umbral RMS 0,0003 de +120 a +3.153,3 ms y, en Isla aislado, de +6,7 a +3.026,7 ms respecto a la activación. La diferencia de anchura es 13,3 ms. La marca de 115 llega 699,1 ms después del fin de la de 28. SC 105 consulta la actividad del controlador, independientemente de ese umbral.

## R125 y R200 · Continuidad del viaje

**Coincide en los resultados comprobados.** [El tramo jugable del barco](ruta_vga_mar.py) selecciona la cuarta respuesta para Otis y Carla, obtiene el diario, el premio y la receta, añade 88, 105, 251, 182, 108, 409, 391 y 904 en ese orden, prende la pluma, recoge pólvora de nuevo, instala la cuerda, carga el cañón y usa la cacerola. El grupo `canon` ensaya también el embarque a mano. Tras el paso por el mar y el encuentro con Herman, el control vuelve en LF 20 en (344,105), con cámara 184, traje 1 y guion de verbos 4. En la partida de referencia llegaron los objetos 497, 721, 729, 892, 409, 940, 683, 800, 683, 859, 860, 861, 80 y 88, incluidas las dos tarjetas de Stan.

[El recorrido de Isla](../tests/ruta_barco.hpp) cubre los dos enlaces y [el recorrido íntegro](../tests/recorrido.cpp) continúa hasta ambos finales. En web se probaron [la lista](../tests/lista_barco.py), [el orden](../tests/orden_barco.py), [el premio](../tests/premio_barco.py), [la tripulación](../tests/tripulacion.py) y [la restauración del viaje](../tests/viaje.py). El premio se comprueba por los diez textos y por el intervalo permitido de sus posiciones, dado que SC 156 comparte el generador. Para comparar guardados se detiene el reloj durante la operación. Estas pruebas por sí solas no equiparan la semilla global, la fase del cursor o la mezcla durante una partida completa.

### Vuelo, primera llegada y control

**Corregido.** [La sonda en la copia íntegra](auditoria_mar_vuelo.py) restaura `canon_disparo` y agrupa las lecturas por cambios de la variable 11. Se conserva la lectura más frecuente de cada ciclo dentro del guion activo. En los cambios de página, el contador de texto aumenta con cada carácter que se imprime y se toma la recarga mayor de ese mismo ciclo. La sonda tampoco exige que el primer fotograma de una carga muestre ya la sala completa.

Se compararon [las salidas de Isla](auditoria_mar_vuelo.cpp) y de la copia en **529 ciclos**. Hubo 20 muestras del vuelo en LF 87, con posición, escala y cámara, 92 del título en LF 98, 416 de LS 202 en LF 20 y una al volver a aceptar órdenes. En la playa coincidieron la posición, orientación, acción del personaje visitante, texto y cámara de las 416 muestras. Cinco repeticiones dieron la misma secuencia. La acción se identifica por el número de postura o por el estado de marcha. Esta medición no coteja cada celda del traje ni la señal de audio del título.

| Ciclo desde la entrada en LF 20 | Resultado en ambas ejecuciones |
| ---: | --- |
| 0, 26, 33 | El mono aparece en (96,90) y cruza por (294,106) y (234,100). |
| 57, 61, 65, 69, 73 | Aparecen las cinco llamadas del mono. |
| 103, 129 | Herman aparece en (96,90) y llega a (294,106). |
| 151, 164, 209, 235, 314, 330, 365 | Empiezan las siete páginas de sus cuatro intervenciones. |
| 390, 415 | Herman sale por (300,104) hasta (416,71). |
| 416 | Vuelve el control con Guybrush enterrado y LS 201 como guion de entrada. |

[La escena de llegada](../game/cinematics/playa.hpp) usaba trayectos rectos sin proyectar los pies sobre el suelo. Devolvía el control al cabo de 1.057 pasos. Ahora tarda 1.248, con tres pasos por ciclo de guion. Desde la marca `playa_herman` se comparó la primera intervención sin entrada y con clic izquierdo o derecho en (124,67). Las tres duraron 222 unidades de la variable 11. Escape omitió la intervención. Una vez pulsado (160,100) para levantarse, LS 201 requirió 20 ciclos hasta los verbos normales. Pulsar Escape durante esa maniobra dejó en marcha la postura 7. [La regresión nativa](../tests/debug.cpp) verifica la marcha, los gestos, los dos botones, los 416 ciclos de encuentro y la incorporación.

**Prueba web.** [La llegada en Chromium](../tests/llegada_playa.py) verifica la tinta y el contorno de las cinco llamadas y las siete páginas de saludo. Comprueba los clics antes y después de devolver el control en el ciclo 416 y que Mirar se acepta cuando reaparecen los verbos veinte ciclos después del clic.

## R167 · Descenso y órdenes en los postes

**D052, D053 y D054 corregidos.** Los grupos `postes` y `ordenes_poste` comprueban 20 situaciones en LF 48 y 22 selecciones junto al umbral de descenso. [El control de los postes](../game/rooms/isla.hpp), [la interpretación de la orden](../game/rooms/costa.hpp) y [el guardado](../game/partida.hpp) preservan el acceso especial del poste 598 al volver a cruzar. Se probaron [los casos nativos](../tests/pueblo.cpp), [las dos orillas en web](../tests/postes.py) y [la visita a la casa](../tests/meathook.py).

- Al subir por 599 se llega a (248,73) mirando a la izquierda. Mirarlo gira al actor a la derecha. Un clic a Y 109 lo deja arriba. A 110 baja a (264,129). La orden de ir a (196,135) se completa tras bajar.
- El cable lleva a (153,51), de frente en la zona 9. El 598 carece de clase 8 y responde «No puedo llegar.» mirando a la derecha con las teclas W, L, U, O y S. Repetir el cruce sin bajar conserva la negativa. El botón secundario sobre la casa abre la puerta 596 en (240,52).
- A Y 55 sigue arriba. A 56 baja a (154,67). Al subir desde ese pie se activa la clase 8. Mirar da «Es igual al del otro lado.» hacia la izquierda. La respuesta se conserva tras dos cruces y se ve de frente. Bajar por el propio poste quita la clase.
- Se probaron W, L, O, S, U, T, G y el pollo en ambos lados del umbral, además de W, L y el pollo con el botón secundario. Las variables 107 a 110 conservan la selección, por ejemplo 8, 391, 0, 131. Esta prueba sigue la orden tras la detección para estos casos. [El barrido anterior](fidelidad/cierre-mar.md#r167) cubre los 92.160 puntos solo hasta la decisión.

## R169 · Recarga del camarote y entrada en bodega

**Coincide el estado guardado y recuperado en la copia.** En `camarote`, con el baúl abierto y vacío, [F5](guardado_vga.py) graba 27.212 bytes. Cerrar el baúl invierte los estados 15 y 31 de los objetos 83 y 84. Salir a cubierta cambia el directorio. Tras cargar se recuperan los 15 identificadores del camarote, los 27 objetos de la bolsa, el bit de receta, los estados 15, 31, 31, 31, 16, 17 y 17 de 83 a 87, 91 y 904, y el actor en (156,123), orientación 2 y pose 5. [La prueba nativa de la misma escena](../tests/sopa.cpp) comprueba la persistencia en Isla.

Al volver a mirar el baúl se comparan dos ventanas de 90 fotogramas a 320 × 200. En esta toma hubo 21 imágenes distintas antes y 17 después, con 13 idénticas incluyendo texto, actor y cursor. La esquina de 8 × 8 en (8,8) conservó los 64 píxeles RGB (16,4,0). El número de imágenes distintas depende de la fase del cursor. Es una comparación de la copia consigo misma tras F5. [El contraste con el motor por capas](fidelidad/cierre-mar.md#r169) es independiente.

**Limitación.** El grupo `bodega` vuelve a LF 8 al llegar a cubierta, después de recoger las provisiones, con el premio, antes de la sopa, antes de la canela, al despertar, tras el avistamiento y con el cañón cargado. En 2.477 fotogramas de esas ocho visitas, el bit 321 permaneció a cero y no apareció la frase del olor. Se llegó siempre a (202,106). [La búsqueda de escrituras indirectas](contraste_mar_bodega.py) tampoco identificó una orden jugable que lo activase. La rama positiva sigue comprobada solo con estado preparado.

## Reproducción

Las sondas requieren la copia local en `MONKEY`, las dependencias de las sondas Python y los encabezados generados de la edición VGA. Para ejecutar la copia completa hacen falta el núcleo de prueba indicado en [el controlador](partida_vga.py) y el ejecutable de [la sonda de sonido](auditoria_sonido.md#reproducción). En Windows, desde una consola de desarrollo x64, ajustar la ruta de compilación a la carpeta que contiene los encabezados generados. Los binarios y las trazas se guardan en `build`.

```powershell
$generados = "build/isla-windows-x64"
cl.exe /nologo /std:c++20 /utf-8 /bigobj /EHsc /permissive- /MD /DNDEBUG /Od /I. /I"$generados" research/auditoria_mar.cpp /Fo:build/auditoria_mar.obj /Fe:build/auditoria_mar.exe /link /STACK:33554432
cl.exe /nologo /std:c++20 /utf-8 /bigobj /EHsc /permissive- /MD /DNDEBUG /Od /I. /I"$generados" research/auditoria_mar_pasos.cpp /Fo:build/auditoria_mar_pasos.obj /Fe:build/auditoria_mar_pasos.exe /link /STACK:33554432
cl.exe /nologo /std:c++20 /utf-8 /bigobj /EHsc /permissive- /MD /DNDEBUG /Od /I. /I"$generados" research/auditoria_mar_alarma.cpp /Fo:build/auditoria_mar_alarma.obj /Fe:build/auditoria_mar_alarma.exe /link /STACK:33554432
cl.exe /nologo /std:c++20 /utf-8 /bigobj /EHsc /permissive- /MD /DNDEBUG /Od /I. /I"$generados" research/auditoria_mar_vuelo.cpp /Fo:build/auditoria_mar_vuelo.obj /Fe:build/auditoria_mar_vuelo.exe /link /STACK:33554432
python -B -X utf8 research/auditoria_mar.py build/auditoria_mar.exe
python -B -X utf8 research/auditoria_mar_olla.py build/auditoria_mar.exe
python -B -X utf8 research/auditoria_mar_vapor.py build/auditoria_mar.exe
python -B -X utf8 research/partida_completa_vga.py --ruta tripulacion --orden OCM --estados --salida build/partidas --hasta desembarco
python -B -X utf8 research/auditoria_mar_vivo.py --salida build/partidas --exe build/auditoria_mar.exe
python -B -X utf8 research/auditoria_mar_pasos.py --salida build/partidas --exe build/auditoria_mar_pasos.exe
python -B -X utf8 research/auditoria_mar_alarma.py --salida build/partidas --exe build/auditoria_mar_alarma.exe
python -B -X utf8 research/auditoria_mar_vuelo.py --salida build/partidas --exe build/auditoria_mar_vuelo.exe
python -B -X utf8 research/auditoria_mar_camarote.py --salida build/partidas --exe "$generados/Release/prueba_sopa.exe"
python -B -X utf8 research/auditoria_mar_documentos.py --salida build/partidas --exe "$generados/Release/prueba_sopa.exe"
python -B -X utf8 research/auditoria_mar_perfiles.py build/partidas --exe build/auditoria_mar.exe
python -B -X utf8 research/auditoria_mar_efectos.py build/partidas build/sonido.exe
```

La ejecución íntegra produce las marcas jugables. La siguiente guarda los resultados de cada grupo en `mar_<grupo>.json`. Con `--grupos` se pueden seleccionar casos. El grupo `tierra` es requisito para los trayectos y el grupo `postes` para el audio. Las capturas, volcados y partidas se mantienen en el directorio privado de prueba.

Ejecutar también `prueba_sopa` y `prueba_pueblo`. [Gestos](gestos_barco.py) y [voces](voz_barco.py) admiten la ruta de `prueba_sopa` como argumento para repetir el contraste anterior.
