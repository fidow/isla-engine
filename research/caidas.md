# Reintentos y aterrizajes del final

Los guiones globales de este tramo se encuentran en [LF_0078 del disco 3](../src/salas/DISK_0003/LE/LF_0078/). El motor conserva el enfrentamiento en [desenlace.hpp](../game/cinematics/desenlace.hpp) y cambia la vista según la sala elegida.

## Inicio de un reintento

[SC 130](../src/salas/DISK_0003/LE/LF_0078/SC_0130.sc) prepara la primera llegada al astillero. En 02BF llama a SC 133 con (225,105). Al terminar quita la clase 24 de los objetos 924, 935, 936 y 939. En 04F8 manda al actor 9 a (243,104) y en 04FE instala SC 126. Esta primera posición de espera se conserva mientras se repita la sala 59 sin salir de ella.

[SC 126](../src/salas/DISK_0003/LE/LF_0078/SC_0126.sc) devuelve al protagonista el traje 1, lo sitúa en (297,106) mirando a la izquierda y arranca los dos controles de turno.

- [SC 122](../src/salas/DISK_0003/LE/LF_0078/SC_0122.sc) comprueba si el protagonista se mueve, detiene la orden y llama a SC 124.
- [SC 123](../src/salas/DISK_0003/LE/LF_0078/SC_0123.sc) asigna al actor 9 el traje 95. Tras dos ciclos de pose 6, las poses 7, 8 y 9 duran 180 unidades cada una. A 30 pasos por segundo corresponden 272 pasos en total.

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
| 0–10 | Elevación de 200 a 0, de 20 en 20 | Acción 6, imagen 0 |
| 11–40 | Pose 6 y demora de 60 unidades | Acción 26, imágenes 0 a 3 |
| 41–62 | Pose 7, siete ciclos y demora de 30 unidades | Acción 30, imágenes 3, 3, 3, 4, 4, 5, 6 |
| 63–74 | Pose 8 y doce ciclos | Acción 34, imágenes 6, 6, 6, 7, 7, 6, 8, 9, 9, 9, 10, 11 |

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

Durante el turno de reacción, [partida.hpp](../game/partida.hpp) guarda en `@SITE` la sala, la marca de la primera estancia en el astillero y la semilla. Los campos de `FINALE` conservan la cerveza y el tiempo del turno. La marca inicial solo es válida en la sala 59. Los reintentos utilizan un generador propio. El vuelo interpola las posiciones entre los puntos de mapa. Quedan por cotejar la serie aleatoria y la sincronización de los cambios de traje con la ejecución original.

`python research/caidas.py` verifica los controles de turno, las ramas de destino, las esperas, los cuatro objetos y sus textos. Compara los cuadros de los trajes 102 y 93 con los recursos CO_0102 y CO_0093 de LF_0059 del disco 4, incluidos los píxeles y desplazamientos de cada imagen. La prueba web [tests/caidas.py](../tests/caidas.py) observa el movimiento en el astillero y el exterior del gimnasio.
