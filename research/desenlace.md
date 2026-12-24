# Del altar a los créditos

[Píxeles y tiempos de SC 127, 129 y 134](fidelidad/mirador.md#81--cartelas-camarote-y-créditos).

[Interrupción de 927, persecución y turnos de reacción](fidelidad/finales.md#boda-vuelos-y-combate). La revisión distingue las comparaciones directas de las pruebas de juego y actualiza las estimaciones históricas de esta nota.

El código de game/cinematics/desenlace.hpp utiliza recursos generados desde los PNG y JSON del proyecto. Las claves de game/dialogues/desenlace.json conservan los desplazamientos de cada texto. No se consulta el ejecutable ni se ejecutan los guiones originales durante la partida.

## Conversación y cambio de escena

- Disco 3, LF_0045/RO/LS_0200, 08F5–0B14. Las cinco opciones visibles corresponden, por orden, a 120, 124, 122, 123 y 121. Los índices visibles no se pueden usar directamente como códigos internos.
- 0B14–0E34 alterna tres contestaciones. Los bits 461 a 466 retiran réplicas y el contador local limita las rondas. En C++ el contador se obtiene del número de bits activos. Las ramas 0E37 y 10EF conservan las respuestas a las preguntas por la boda y el motivo para dejar vivir a Guybrush.
- 12F7–1482 usa el traje 101. La salida común hasta 1598 utiliza los trajes 95 y 103 y termina en SC_0130.
- LF_0078/SC_0130, 0005–00ED. Se pierde el objeto 783. SC_0131 escala los personajes en dos mitades de cada vuelo y SC_0144 muestra restos en paralelo. Se usan las coordenadas de 872 y 870 y los puntos intermedios (179,19) y (260,73). La trayectoria se midió en SC 131. La sonda omite la elección aleatoria de las poses.

## Astillero

- SC_0130, 014F–0504. Cámara en x=280. Trajes 117 y 118, objetos 907, 926 y 927. Stan entra por la derecha y el traje 93 de SC_0133 representa la llegada posterior. Los trajes 99 y 125 se superponen en la máquina.
- SC_0126 devuelve el control en (297,106). SC_0122 vigila los desplazamientos y SC_0123 espera dos ciclos y tres tramos de 180 unidades. Los [reintentos y aterrizajes](caidas.md) de SC_0124 y SC_0125 usan 870, 871 y 872. SC_0132 se ejecuta en cada caída y SC_0133 interviene al cambiar de sala.
- SC_0130, 01F2–020E. Los montones 926 y 927 aparecen tras romperse la máquina. Ambos OC, 0020–002B, desactivan el objeto y llaman a OC 497 con el verbo 250 y los argumentos [2,0]. Cada recogida abona dos doblones. El objeto 926 comparte la posición de uso de 907 con Guybrush en SC 126, 002B. El 927 exige moverse hasta (232,111). SC 122, 0001–0011, anula la orden al detectar movimiento y arranca SC 124. La [sonda de SC 2 y SC 122](tiempos_final.py) mide que la cancelación se impone en el mismo ciclo o el siguiente. Llegar a 927 requeriría once ciclos desde ese punto. La prueba de depuración guarda y carga tras recoger 926, intenta repetir la operación y comprueba la interrupción al ir a por 927.
- Disco 4, LF_0059/RO/OC_0907 y OC_0924. La cerveza puede recogerse y examinarse. La combinación de 907 con 924 inicia SC_0129. La repetición usa el bit 537. El [contraste de la espuma y la selección](#cerveza-y-repetición) muestra las correcciones de tiempo, sonido y prioridad en las zonas compartidas.
- SC_0134 usa el mapa y la sala 10 para la vista aérea. SC_0148 inicia el reencuentro en la última sala del enfrentamiento y pasa a SC_0135. Los fondos que aparecen durante la secuencia son vistas de la misma escena. El guardado distingue el astillero final con el código interno 159 y conserva el destino de los reintentos en el sufijo @SITE.

## Cerveza y repetición

**Comparación directa y corrección.** `python -B research/espuma.py build/isla-windows-x64/Release/prueba_isla.exe` requiere la copia local y [la prueba nativa de la isla](../tests/isla.cpp) compilada. [La sonda](espuma.py) ejecuta SC 129 desde 0032 con el planificador, la fuente 2, el contador de mensajes y el bit 537. Conserva los dos pases. El cartel de repetición y sus intervalos se verifican [por separado](fidelidad/mirador.md#81--cartelas-camarote-y-créditos). La selección de pose del guion alimenta las rutinas D80A, DAA6 y BC60 con los trajes 101 y 115. Para consultar las celdas que siguen quietas se fuerza únicamente el indicador de repintado. La prueba de texto omite el movimiento de boca y el marcado de regiones sucias.

En 0060 se corta Var[76], tema 100, a los 81 pasos desde la orden de usar 907. Antes se cortaba en 51. En 0063 se asigna el efecto 20 al traje 115. La asignación por sí sola no lo dispara. BC60 lo solicita en la pose 8, 33 pasos después de 00CA. El código de sonido 78h se consume al terminar la celda 24. La siguiente celda visible es la 25. El motor omitía la solicitud en ambos pases y detenía las poses durante todas las frases. Solo 00B2 espera el final de las dos páginas de 0096.

| Incremento de texto | Mensajes del primer pase | Efecto 20 en ambos pases | Cartel desde | Regreso a 006A | Salida a 0155 |
| --- | --- | --- | --- | --- | --- |
| 0 | 81, 138, 168, 234 | 285, 720 | 408 | 516 | 843 |
| 3, habitual | 81, 138, 177, 267 | 318, 786 | 441 | 549 | 909 |
| 9 | 81, 138, 195, 333 | 384, 918 | 507 | 615 | 1041 |

Coinciden 823 ciclos de poses de los dos pases, 24 páginas y 9.438 píxeles de texto y contorno con el ancla (123,24) en el astillero inicial. Se comparan las celdas de Guybrush y, a partir de 006A, las de LeChuck. La sonda no compara el fondo, la composición de los dos actores con el decorado ni los píxeles del rival antes del cambio de traje.

**Selección.** [La rutina de selección](seleccion_dos.py) comprueba 5.040 celdas de 8 × 8 en siete estados. Se usan cuatro variantes de la sala 59, con cerveza y primer montón en el escenario o recogidos, y una de cada sala 43, 32 y 83. En la copia se aplican los cambios de clase de SC 130 y se simula la retirada de 907 mediante la clase 24. El contraste cubre los siete objetos de la escena, excluyendo los demás identificadores del resultado. En el cruce de 924 y 927, tres celdas de la fila Y=96 corresponden al rival. En coordenadas de pantalla (110,100) selecciona 924 y (110,108) selecciona 927. En 43 la puerta 592 y el camino 593 se anteponen a 939 en seis celdas. Se corrigen los dos órdenes y se comprueba la selección de las cuatro esquinas de cada celda en el motor. [La prueba de depuración](../tests/debug.cpp) sigue comprobando la interrupción de la marcha hacia 927. La prueba no mide la precisión física de un dedo en una pantalla táctil.

**Salida Web del motor.** [El recorrido en Chromium](../tests/desenlace.py) comprueba el primer mensaje de cada pase, el silencio antes de la orden, el retorno de señal y la vuelta a silencio antes de continuar al mapa y los créditos. Los picos muestreados fueron 0,29975 y 0,44350. La medida del navegador se hizo con el reloj y el sonido corregidos, antes del ajuste de la celda posterior al estallido y la prioridad de las zonas compartidas. Esos dos ajustes se contrastan con la prueba nativa anterior. El efecto 20 aislado dura [358 actualizaciones](fidelidad/medidas.md#efectos) del controlador AD. No se dispone de una grabación sincronizada de la tarjeta original para contrastar la forma de onda.

## Epílogo

- LF_0089/SC_0135, SC_0142 y SC_0143. El retrato utiliza las capas 283 a 289. Las dos opciones sobre la cerveza se enlazan con Stan y la rama de Herman en la playa. Las tres últimas respuestas desembocan en SC_0127. La variante con los tripulantes en la choza se detalla en [la vuelta a Mêlée](vuelta-melee.md).
- Disco 2, LF_0083/SC_0140. Los temas 117 y 118 se reproducen en secuencia. Las tarjetas de SC_0127 se almacenan en game/creditos.json. Se omite la introducción opcional de puntos porque SC_0135 llama a SC_0127 sin argumentos. Se mantienen los nombres y los avisos originales. La tipografía y los tiempos son aproximados.

Las [mediciones de SC 134, SC 135 y la mezcla](fidelidad/sonidos.md#r133-y-r135--retrato-bucles-y-fuegos) reúnen los instantes de disparo, los píxeles de los rótulos, los registros musicales y las pruebas de restauración. Se reproducen con [reloj_sonidos.py](reloj_sonidos.py), [reloj_prologo.py](reloj_prologo.py) y [partituras_ad.py](partituras_ad.py).

## Fuegos artificiales

SC 134, 148, 159 y 160 están en el archivo de la sala 78. Los fuegos se ven sobre el cielo de la sala 10 y el retrato de la 89. El recurso CO_0113 está en el disco 1, LF_0010. El actor 12 usa ese traje con las clases [150,148] en SC 134. SC 135 las ajusta mediante [150,20,149] al comenzar el retrato.

### Secuencia inicial

En la rama de disco fijo, SC 134 reproduce el efecto 20 directamente sobre el mapa en 0095. Después carga la sala 10, prepara el traje y los dos guiones de repetición y espera 30 unidades. Los tiempos siguientes separan los ciclos de `breakHere` de las esperas `delay`, que están en unidades de 1/60 s. La simulación usa 30 pasos por segundo.

| Paso en el cielo | Posición | Pose | Ciclos | Imágenes | Efecto |
|---|---|---|---|---|---|
| 18 | 190,50 | 6 | 7 | 0–4 | ninguno |
| 39 | 190,50 | 7 | 10 | 5–12 | 20 |
| 69 | 200,45 | 9 | 8 | 22–27 | 17 |
| 93 | 180,60 | 8 | 11 | 13–21 | 19 |

La orden 249 orienta al actor a la derecha. La pose 9 remapea 9 a 2 y 11 a 10. La pose 8 recupera la paleta. La asignación de sonido en 010B precede a la pose 6, pero su acción carece del control 120. Este control aparece antes de la primera imagen de las poses 7, 8 y 9. Por eso el motor reproduce el efecto al iniciar cada explosión. La rutina del traje deja un ciclo sin imagen al principio y otro al final de cada una de estas cuatro figuras.

En el paso 126 se retira el actor. Tras otras 30 unidades, SC 134 arranca SC 160 en modo visible. La repetición dura 300 unidades de guion, del paso 144 al 296 inclusive. SC 134 detiene SC 160 en 017C.

### Repetición y cambios de plano

SC 159 elige la coordenada horizontal sumando dos enteros aleatorios de 0 a 160, de modo que el centro es más probable. La vertical va de 0 a 50, la pose de 7 a 9 y el efecto de 17 a 20. Las órdenes 249 y 248 son equiprobables. El cambio de paleta ocurre si el sorteo de 0 a 2 da cero.

Con el argumento cero, SC 159 coloca al actor en la sala actual, lo anima durante once ciclos y lo retira. Con el argumento uno inicia el sonido directamente en 0087 y espera los mismos once ciclos. SC 160 pasa el argumento, espera a que acabe SC 159 y añade de 30 a 60 unidades antes del siguiente lanzamiento. El planificador mide 33 pasos para la figura, tres hasta que el padre observa el fin y 18–33 para la pausa.

- SC 148 llama a SC 160 con 1 antes de que Elaine camine hacia el protagonista. Su posición inicial depende de la última sala del enfrentamiento, 43, 59, 83 o 32.
- SC 135 arranca el modo visible en 0012. En la rama de disco fijo conserva solo el audio en 0391 durante SC 142, la escena de Stan, y recupera la imagen en 03A6. En 0432 detiene la repetición durante SC 143, en la playa o en la choza. En 0443 reinicia los fuegos al volver al retrato.
- La comparación de SC 159/160 con semillas fijadas conserva los pasos 0, 69, 135, 198 y 258 y los mismos sorteos en ambos planos. El motor reinicia el ciclo al cambiar de modo. SC 135 encadena SC 127 sin una orden explícita de parada final de SC 160. El controlador rechaza los efectos mientras suenan 117 y 118. La secuencia aleatoria depende de las acciones previas y el ensayo aislado no fija la semilla al cambiar de plano en una partida completa.

`python research/fuegos.py` contrasta los cinco guiones y compara las ocho acciones de ambas orientaciones con el recurso original y assets/animations/0113.json. `python research/sonidos.py --check` distingue las llamadas directas de las asignaciones al traje y comprueba los cuatro efectos.

## Retrato y respuestas

EN de la sala 89 llama a SC 17 en modo 1, habilita la vista de 320 × 200 e inicia LS 202. EX restituye las entradas 10, 3 y 11 y el área de juego de 144 píxeles de altura. La implementación de game/cinematics/desenlace.hpp selecciona la paleta y la vista de cada plano. Así los cambios del retrato quedan aislados. No se simula la rama de vídeo 4 de EN.

### Destellos

LS 202 llama a LS 200 y espera a que acabe. En el primer ciclo, LS 200 asigna el mismo color a las entradas 10, 3 y 11. Elige entre 2 y 3. En el siguiente usa el color elegido más 8. Tras otro ciclo puede cambiar las tres entradas a blanco (15) con probabilidad de un medio. LS 202 espera entre 0 y 20 unidades y llama a LS 201, que copia respectivamente los colores 6, 12 y 7. El reposo dura de 30 a 60 unidades antes de comenzar otro destello. PortraitLights conserva el ciclo de consulta del guion padre y las esperas de guion medidas en [reloj_sonidos.py](reloj_sonidos.py).

El fondo y las capas 283–289 no contienen píxeles con índices 10, 3 ni 11. El traje 113 sí usa 3 y 11, y en su variante verde remapea 11 a 10. Por eso se aplica la paleta al dibujar los fuegos. Las dos secuencias aleatorias son independientes en el motor.

### Gestos y diálogo

Los pares 283–284 y 285–286 forman parpadeos de tres fases. Se muestra la primera capa durante un ciclo, la segunda durante 20 unidades y la primera durante otro ciclo. Al final se oculta la capa. Esto suma 18 pasos de simulación. El listado de SC 135 intercala estos gestos con los mensajes.

- Tras 60 unidades se inicia el parpadeo 285–286. Pasan otras 30 unidades antes de la primera frase, en el paso 69. La capa 289 acompaña la pregunta de 00AA.
- Al comenzar la respuesta de 0110 se inicia SC 140. Tras 60 unidades empieza el parpadeo 283–284. Se espera al final del mensaje y otras 60 unidades, se ejecuta 285–286 y se esperan 60 unidades más. La oferta de 0183 muestra 288.
- Tras la primera elección, en la rama de disco fijo, el protagonista añade 02D4 o 030A. A las 30 unidades comienza 283–284. Luego llega 0362 y se retira 288 antes de cortar a Stan. Tras la vuelta al retrato el bit 436 determina si el comentario se refiere a la tripulación o a Herman. En 0484 se superponen 288 y 289 antes de la pregunta final.

### Zonas de clic y teclas

SC 146 usa solo la coordenada vertical. Descarta los puntos por encima de Var[292] y los que dan un código superior a Var[291]. Calcula el código sumando 120 al cociente entero de la distancia vertical entre diez. Las franjas son inclusivas. La última queda recortada por la altura de 200 píxeles.

| Pregunta | Y visible | Verbo | Tecla asignada | Texto | Continuación |
|---|---|---|---|---|---|
| Cerveza | 171–180 | 120 | 1 | end021F | 02D4 |
| Cerveza | 181–190 | 121 | 2 | end0263 | 030A |
| Lección | 161–170 | 120 | 1 | end04C3 | 0669 |
| Lección | 171–180 | 121 | sin asignación nueva | end0535 | 0669 |
| Lección | 181–190 | 122 | 2 | end059D | 06CD |
| Lección | 191–199 | 123 | 3 | end05F4 | 06F7 |

SC 32 reinicia Var[229] en 49, el código de la tecla 1. SC 135 avanza esa variable tras cada opción visible. La entrada adicional de 0535 se coloca fuera de pantalla en Y=210, conserva una errata y no avanza el contador de teclas. La etiqueta de la primera opción puede ocupar dos renglones. En el motor la primera franja y la tecla 1 reproducen end04C3. Al pulsar la segunda franja se muestra end0535. Ambas desembocan en 0669. Los atajos se resuelven por índice visible, mientras que el propio SC 146 solo consulta el ratón.

Tras una elección válida, SC 146 desactiva los verbos del 120 al 128, oculta el cursor, inhibe la entrada y reproduce el texto elegido en (220,8). Solo al terminar el mensaje escribe Var[193]. En la última pregunta, SC 135 espera en 0657–0658 a que SC 146 publique la elección. La capa 289 sigue visible mientras se lee la respuesta. Se retira en 065D y el guion deja pasar un ciclo en 0661 antes de la réplica. El motor representa esa espera con una página vacía de tres pasos. Para 120 y 121 muestra 287 durante la espera de 120 unidades previa a 06A4. Para 122 solo hay una réplica. Para 123 muestra 287 durante 60 unidades y la retira antes de 071B. Todas las ramas esperan 60 unidades después del último mensaje antes de iniciar los créditos.

`python research/retrato.py` coteja ocho bloques de 89, el reinicio de teclas de SC 32, las capas y los 23 textos. Al comparar con game/dialogues/desenlace.json convierte el circunflejo en puntos suspensivos y elimina la marca de espaciado de las dos versiones de la primera respuesta. El motor calcula la disposición del texto y no garantiza la sincronización de cada fotograma con el original.

### Tinta y contador de las respuestas

**Comparación directa.** `python -B research/retrato.py build/prueba_isla.exe` usa el ejecutable de [tests/isla.cpp](../tests/isla.cpp) con `--retrato-vga`. La [sonda](retrato.py) carga las dos fuentes y reproduce la selección de SC 1 y SC 17. Ejecuta las 17 órdenes de texto de SC 135 y la de SC 146 en 003D para cada uno de los seis verbos. En esta última coloca los bytes del verbo procedentes de SC 135 en la ranura elegida. El intérprete resuelve `getVerb` con la posición y el color del guion. Las voces se centran en (92,8) para Elaine, tinta 13, y (220,8) para Guybrush, tinta 15. Ambas llevan borde negro.

Coinciden los 35.596 píxeles de las 23 intervenciones, incluida la máscara de cobertura de la copia VGA, y las duraciones calculadas con velocidad de lectura 6. El motor recorre las cuatro franjas de la lección, ambas opciones de la oferta y los dos estados de la tripulación. Se fuerza el avance al leer cada contador. El contraste excluye los fotogramas de espera entre frases, los gestos y la fase de los destellos.

**Correcciones cubiertas.** Al convertir las dos variantes de la primera respuesta se eliminaba `FE 08` seguido de tres espacios. El ajuste de línea de la copia sustituye esos espacios por tres signos `@`. Aunque la marca y esos signos carecen de tinta, suman cuatro caracteres al contador.

| Verbo y origen | Unidades de lectura | Pasos antes | Pasos corregidos | Píxeles |
|---|---:|---:|---:|---:|
| 120, 04C3 | 273 | 132 | 138 | 2.789 |
| 121, 0535 | 270 | 129 | 135 | 2.750 |

**Prueba del motor.** En modo de depuración la insignia F8 ocupaba las columnas 270 a 319 de las filas 0 a 10. Se superponía a 36 píxeles del rótulo 0263 y 44 del 030A. Mientras habla Guybrush en el retrato se dibuja en la parte inferior. [La prueba nativa](../tests/debug.cpp) comprueba que las once filas superiores se conservan al activar la insignia y que esta vuelve arriba en el menú. [La prueba web](../tests/desenlace.py) comprueba el dibujo del texto de 0907 en el altar y de 0263 en el retrato, con la insignia visible.

## Música y cierre de los créditos

SC 135 inicia SC 140 en 0131, justo después de empezar a mostrar end0110. No hay una espera de fin de mensaje entre ambas instrucciones. En game/cinematics/desenlace.hpp el contador musical empieza a cero al llegar a esa intervención. Sigue avanzando durante la conversación y las preguntas, incluso en silencio. Si se adelantan todas las frases, el reloj puede arrancar al agotarse la cola de mensajes del retrato.

SC 140 está en la sala de archivo 83. En 0000 reproduce Var[96] y en 0003–0009 espera a que termine antes de lanzar Var[97] en 000E. La rama AD de SC 1 asigna los temas 117 y 118 a esas variables. El primero dura 2.481.095 muestras a 44.100 Hz. La consulta cada tres pasos detecta el final en el paso 1.689 y activa el bucle 118. Termina su primera vuelta en la muestra 1.936.760 y su segunda vuelta en la 3.866.624.

### Recuperación de la música

Los guardados de las preguntas de cerveza y lección añaden `@CUE` después de los campos de `FINALE`. El valor indica pasos transcurridos desde el comienzo de 117. Se aceptan de 0 a 1.000.000.000. Los guardados anteriores sin ese dato reinician la introducción al recuperar una de estas preguntas.

En el astillero final, antes de los créditos, Coast calcula una posición a 44.100 muestras por segundo. Cada paso son 1.470 muestras. Para 117 multiplica el contador por 1.470. Para 118 descuenta 1.689 pasos y conserva el resultado absoluto en muestras. La partitura transforma la posición a pulsos del controlador y localiza la vuelta correspondiente.

Al cargar o quitar el silencio, el sintetizador reconstruye las notas activas, la fase de los osciladores y sus envolventes. La posición tiene precisión de un paso de simulación. La reconstrucción incluye las colas de la vuelta anterior. [La prueba de audio](../tests/efectos.cpp) compara 8.192 muestras en cada una de las dos primeras fronteras con una tolerancia absoluta de 0,0005. El desplazamiento de las preguntas deja de aplicarse al entrar en créditos.

### Tarjetas de SC 127

SC 135 espera 60 unidades después del último mensaje y llama a SC 127 sin argumentos. SC 127 carga la sala 0 y espera 30 unidades en negro antes de la primera tarjeta. La ruta normal salta a 007E y omite la rama opcional que reproduce Var[92]. Las dieciséis duraciones de game/creditos.json conservan el valor nominal a 30 pasos por segundo. Para cada espera se consume un ciclo más al llegar a cero. Hay 18 pasos de negro entre tarjetas.

| Paso desde la entrada en SC 127 sin saltos | Tarjeta | Suceso |
|---|---|---|
| 18 | 1 | Aparece el título por primera vez. Continúa la música del retrato. |
| 2.670 | 13 | Vuelve el título. En la rama de disco fijo, 0A94 inicia Var[76], tema 100. |
| 3.033 | 16 | Empieza el aviso final. El tema 100 continúa en bucle. |

El aviso se muestra 60 unidades. Tras borrarlo, las esperas de 30, 60 y 30 unidades dejan la pantalla en negro. El salto de 0BA2 a 0B53 repite indefinidamente el aviso sin detener la música. En el motor equivale a 33 pasos visibles y 69 ocultos.

`python research/retrato.py` verifica la llamada musical, la espera de la capa 289, la secuencia de tarjetas y el aviso final. `python research/temas.py --check` comprueba la rama de partituras, las frecuencias y las posiciones en los cambios de tema y de vuelta. La prueba web tests/audio_retrato.py cubre la carga de las preguntas y la reanudación tras quitar el silencio.

## Verificación

tests/debug.cpp combina rutas del altar, restauración de las réplicas, tiempo agotado, cerveza, repetición y preguntas finales. tests/desenlace.py prueba el mismo tramo en el navegador y mide la señal de audio del epílogo. La partida de 0.46 en el altar sin sufijo FINALE se reanuda en 08F5. Estos recorridos no demuestran que se pueda jugar desde la primera escena hasta el final sin saltos.
