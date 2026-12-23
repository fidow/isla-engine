# Reintentos y aterrizajes del final

[Vuelos, velocidad, rótulos, reintentos y límites de la cámara](fidelidad/finales.md#boda-vuelos-y-combate). La revisión distingue las comparaciones directas de las pruebas de juego y actualiza las estimaciones históricas de esta nota.

Los guiones globales de este tramo se encuentran en [LF_0078 del disco 3](../src/salas/DISK_0003/LE/LF_0078/). El motor conserva el enfrentamiento en [desenlace.hpp](../game/cinematics/desenlace.hpp) y cambia la vista según la sala elegida.

## Primer vuelo desde el altar

[LS 200 de la sala 45](../src/salas/DISK_0003/LE/LF_0045/RO/LS_0200.sc) llama a SC 130 en 1598. Antes de entrar al astillero, SC 130 carga el mapa 85 y los trajes 90, 91 y 94. Retira el objeto 783 en 001C. El salto de 0020–0022 desemboca en 00E9, desde donde se detiene SC 131 y se carga la sala 59.

| Llamada de SC 130 | Actor | Trayecto | Espera antes del siguiente tramo |
|---|---|---|---|
| 0028 | Protagonista | 872 (70,126) a (179,19) | Final de SC 131 y SC 144, luego 30 unidades |
| 0052 | 9 | 872 (70,126) a (179,19) | Final de SC 131, luego 60 unidades |
| 0081 | Protagonista | (179,19) a (260,73) | Final de SC 131 |
| 009D | 9 | (179,19) a (260,73) | Final de SC 131, luego 60 unidades |
| 00CD | Protagonista | (260,73) a 870 (206,147) | Final de SC 131 |

En 0072 aparece POW en (179,16), color 10. En 00BD aparece BIFF en (260,70), color 14. Los dos mensajes preceden a la siguiente llamada sin esperar a que termine el texto. Con la velocidad de texto normal se ven durante 36 pasos. A422 carga 69 y 72 unidades respectivamente, que 0423 agota en doce ciclos.

### Restos en paralelo

En 0025, justo antes del primer vuelo, SC 130 inicia [SC 144](../src/salas/DISK_0003/LE/LF_0078/SC_0144.sc). El actor 11 aparece en 872 con traje 94, escala 5 y pose 6 de frente. La acción 26 repite catorce imágenes. Cada paso añade 6 a x, resta 3 a y y suma 7 al contador de escala. En 0042–0057, cuando el contador supera 255, deja de aplicarse y se suman otros 4 a x y se restan otros 2 a y. El tamaño visible se conserva en 250.

| Paso | Posición | Escala visible |
|---|---|---|
| 1 | 76,123 | 12 |
| 35 | 280,21 | 250 |
| 36 | 290,16 | 250 |
| 39 | 320,1 | 250 |
| 40 | 330,−4 | 250 |

El límite de 0063 es estrictamente x mayor que 320. Después del paso 40 se retira al actor 11. La primera espera de SC 130 comprueba por separado la marcha del protagonista y los restos, por lo que la persecución depende de que ambos hayan acabado.

### Escala y orientación de SC 131

En [SC 131](../src/salas/DISK_0003/LE/LF_0078/SC_0131.sc) los argumentos con y igual a cero identifican objetos del mapa. El actor auxiliar 12, con traje 0, se coloca en el destino. El protagonista usa el traje 90 de frente y sortea la pose 6 si la tirada de 0 a 2 da 1 o 2, o la pose 7 si da 0. El actor 9 usa el traje 91 y la pose 6. Primero mira al frente, cambia a espalda si el destino está más arriba y finalmente mira a la izquierda si el destino está a su izquierda. En los dos vuelos de SC 130 esto da espalda (acción 27) y frente (26), respectivamente.

La escala inicial es 5. SC 131 calcula la mitad entera de la distancia inicial al actor 12. Mientras la distancia restante no baje estrictamente de esa mitad, el contador aumenta en 10. Luego baja en 10 hasta quedar a cinco unidades o menos del destino. Si el contador sigue por encima de 5, baja de 5 en 5. El guion solo escribe la escala durante el aumento si el valor es como máximo 255 y durante el descenso de diez si es como mínimo 5. Al acabar retira tanto al viajero como al actor auxiliar.

Cuando la mitad entera vale cero, 0137 vuelve a sortear la pose del protagonista después del sorteo de 0035. La segunda tirada determina la pose visible. Esta rama deja al actor en el mismo sitio y aplica 25 incrementos de diez hasta 255 y 25 decrementos hasta 5.

## Inicio de un reintento

[SC 130](../src/salas/DISK_0003/LE/LF_0078/SC_0130.sc) prepara la primera llegada al astillero. En 02BF llama a SC 133 con (225,105). Al terminar quita la clase 24 de los objetos 924, 935, 936 y 939. En 04F8 manda al actor 9 a (243,104) y en 04FE instala SC 126. Esta primera posición de espera se conserva mientras se repita la sala 59 sin salir de ella.

[SC 126](../src/salas/DISK_0003/LE/LF_0078/SC_0126.sc) devuelve al protagonista el traje 1, lo sitúa en (297,106) mirando a la izquierda y arranca los dos controles de turno.

- [SC 122](../src/salas/DISK_0003/LE/LF_0078/SC_0122.sc) comprueba si el protagonista se mueve, detiene la orden y llama a SC 124.
- [SC 123](../src/salas/DISK_0003/LE/LF_0078/SC_0123.sc) asigna al actor 9 el traje 95. Tras dos ciclos de pose 6, las poses 7, 8 y 9 duran 180 unidades cada una. A 30 pasos por segundo corresponden 285 pasos en total.

SC 123 corre en paralelo al control de movimiento de SC 122. Cuenta los pasos 0–5 en pose 6, 6–98 en pose 7, 99–191 en pose 8 y 192–284 en pose 9. En la última se superpone la capa 3 con las imágenes 23 y 24. No espera a que se lea una descripción. Los objetos que permiten examinar la cerveza o al adversario tampoco lo detienen. El motor mantiene el reloj mientras se ve ese texto y lo borra cinco ciclos después de empezar el lanzamiento, siguiendo la impresión en blanco de 0024 de SC 124.

[SC 124](../src/salas/DISK_0003/LE/LF_0078/SC_0124.sc) detiene ambos controles. Espera cinco ciclos tras la pose 10 del actor 9 y otros cinco al colocar al protagonista con el traje 103 y la pose 6. En 0053–006F lo desplaza diez veces, 20 píxeles a la derecha y 15 de elevación por ciclo. Lo retira, cambia al actor 9 a la pose 11 y espera dos ciclos. En 007F llama a SC 125. Solo después de que termine vuelve a iniciar SC 123 y SC 122.

## Elección de sala y vuelo

[SC 125](../src/salas/DISK_0003/LE/LF_0078/SC_0125.sc) guarda la sala de origen en Local[2]. En la rama de disco fijo elige entre tres puntos de [la isla](../game/rooms/0085.json). La tirada 0 corresponde a 871, la 1 a 870 y la 2 a 872. En este último caso otra tirada decide entre el callejón (1) y el muelle (0). Sin disco fijo se elige 870.

La comprobación de 0066–0079 fuerza el astillero si se parte de otro lugar sin la cerveza 907. Por tanto, es posible salir del astillero sin haberla recogido. Si el protagonista sigue sin ella al perder el siguiente turno fuera del astillero, vuelve a tenerla a su alcance.

| Sala | Punto y coordenadas del mapa | Protagonista, SC 132 | Actor 9, SC 133 | Elaine, SC 148 |
|---|---|---|---|---|
| 59, astillero | 870 (206,147) | 297,106 | 230,105 | 511,108 |
| 43, exterior del gimnasio | 871 (274,107) | 186,133 | 124,133 | 331,96 |
| 32, callejón | 872 (70,126) | 190,134 | 136,134 | 370,136 |
| 83, muelle | 872 (70,126) | 185,121 | 140,121 | 345,121 |

El vuelo del reintento solo llama a [SC 131](../src/salas/DISK_0003/LE/LF_0078/SC_0131.sc) para el protagonista. Los ceros que siguen a cada objeto en 00C2 de SC 125 indican que se deben consultar sus coordenadas. SC 131 asigna el traje 90 y la velocidad (8,8). Si hay desplazamiento, aumenta la escala en la primera mitad, la reduce en la segunda y acaba de reducirla al aproximarse al final. Cuando coinciden los puntos, 0137–016C vuelve a elegir entre las poses 6 y 7 y cambia la escala de 5 a 255 y de vuelta a 5 en incrementos de diez. Este vuelo dura 50 ciclos, incluso cuando se pasa de 32 a 83 o a la inversa.

SC 125 carga el destino, centra la cámara en 280 si es el astillero y espera 60 unidades. Siempre inicia SC 132 y espera a que acabe. Para decidir si llama también a SC 133 compara las salas de origen y destino. El paso entre callejón y muelle requiere la llegada del actor 9 aunque no haya desplazamiento horizontal en el mapa.

## Llegada y recuperación

[SC 132](../src/salas/DISK_0003/LE/LF_0078/SC_0132.sc) inicia el traje 102 de frente y sitúa los pies en las coordenadas del destino. La tabla cuenta pasos a 30 Hz desde la llegada. Los ciclos de espera se suman a las demoras, expresadas en unidades de 1/60 s.

| Pasos | Instrucción | Acción del traje 102 |
|---|---|---|
| 0–32 | Elevación de 200 a 0, de 20 en 20 | Acción 6, imagen 0 |
| 33–65 | Pose 6 y demora de 60 unidades | Acción 26, imágenes 0 a 3 |
| 66–104 | Pose 7, siete ciclos y demora de 30 unidades | Acción 30, imágenes 3, 3, 3, 4, 4, 5, 6 |
| 105–140 | Pose 8 y doce ciclos | Acción 34, imágenes 6, 6, 6, 7, 7, 6, 8, 9, 9, 9, 10, 11 |

[SC 133](../src/salas/DISK_0003/LE/LF_0078/SC_0133.sc) coloca al actor 9 de frente, a escala 255, sin elevación y con el traje 93. La pose 6 dura veinte ciclos. La acción 26 tiene dos capas. La primera empieza con un contador y la segunda presenta su primera imagen en el índice 13. Después el actor recupera el traje 32 y mira a la derecha. Si se repite sala se omite SC 133 y se mantiene la posición anterior. En 01CB–01E2, SC 125 devuelve el traje 1 al protagonista, lo orienta a la izquierda y espera a que la cámara lo siga.

## Cerveza y salida

[OC 907](../src/salas/DISK_0004/LE/LF_0059/RO/OC_0907.sc) permite recoger la cerveza en el astillero. En los cuatro escenarios el verbo 8 del adversario comprueba el objeto 907 en 0022. Si coincide, inicia [SC 129](../src/salas/DISK_0003/LE/LF_0078/SC_0129.sc) en 0029. Para otro objeto se llama a SC 3. El verbo 9 en 0033 tiene un texto distinto en cada sala. Los rectángulos usan coordenadas de la sala, antes de descontar el desplazamiento de la cámara.

| Objeto | Esquina superior izquierda | Tamaño | Clave de diálogo |
|---|---|---|---|
| [924](../src/salas/DISK_0004/LE/LF_0059/RO/OC_0924.sc) | 208,56 | 32 × 48 | rival0033 |
| [939](../src/salas/DISK_0004/LE/LF_0043/RO/OC_0939.sc) | 88,88 | 40 × 48 | gymRival |
| [935](../src/salas/DISK_0003/LE/LF_0032/RO/OC_0935.sc) | 104,88 | 40 × 48 | laneRival |
| [936](../src/salas/DISK_0002/LE/LF_0083/RO/OC_0936.sc) | 104,72 | 40 × 48 | dockRival |

SC 129 detiene los controles y el lanzamiento. Tras la repetición llama a SC 134 y espera antes de iniciar SC 148. En la rama de disco fijo de SC 134 el punto de la explosión corresponde al mapa de la última sala. SC 148 coloca a Elaine en las coordenadas de la tabla y le ordena acercarse al protagonista a una distancia de 30. El resto del [desenlace](desenlace.md) continúa en la sala 89.

## Alcance y controles

Durante el turno de reacción, [partida.hpp](../game/partida.hpp) guarda en `@SITE` la sala, la marca de la primera estancia en el astillero y la semilla. Los campos de `FINALE` conservan la cerveza y el tiempo del turno. La marca inicial solo es válida en la sala 59. El motor usa una semilla inicial de 12 y repite el sorteo de pose cuando coinciden los puntos de mapa.

[vuelo.hpp](../game/cinematics/vuelo.hpp) usa el mayor desplazamiento entre ejes como distancia, conserva la fracción de avance y calcula el paso con la escala actual. El listado llama a `getDist` sin exponer su implementación. La ejecución de SC 131 y B81C coincidió en 533 muestras de posición y escala. La sonda fija cada destino y omite la selección aleatoria de pose.

`python research/caidas.py` verifica los cinco vuelos, los 40 ciclos de SC 144, el control de turno, las ramas de destino, las esperas, los cuatro objetos y sus textos. Compara los píxeles, desplazamientos y acciones de los trajes 90, 91 y 94 de LF_0085, 95 de LF_0045 y 102 y 93 de LF_0059 con los recursos originales. La prueba web [tests/caidas.py](../tests/caidas.py) observa el movimiento en el astillero y el exterior del gimnasio.
