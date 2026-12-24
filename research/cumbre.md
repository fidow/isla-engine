# La terraza y la cima · hito 34

Véanse las [mediciones y limitaciones de esta revisión](fidelidad/isla.md#herman-cumbre-y-desenlace-del-lanzamiento). La secuencia de LS 207 se contrasta en [el hundimiento](fidelidad/finales.md). Esta nota conserva la descripción del hito anterior.

## Rutas y escenas

La [tabla de viajes](rutas.json) vincula los verbos 8 y 10 de OC 185 en la sala 15 con LS 203 y los de OC 246 en la sala 16 con LS 201. El primer destino es la entrada 247 de la terraza, el segundo es la 122 de la cima. Cada ascenso muestra el traje 35 durante tres ciclos de espera, nueve pasos. Los caminos de regreso son directos. El motor consulta las coordenadas de las entradas compiladas desde los JSON de cada sala.

La terraza presenta el traje 58 con la postura inicial 2 de SC 1 y las coordenadas de EN. OC 248 comparte la descripción de OC 249. OC 291 y LS 202 permiten guardar y leer el primer memo. El nuevo bit 32 del inventario de notas es independiente del orden de lectura de la charca y las playas. Tras lanzar la roca, EN 0056–006D devuelve 291 si todavía no se ha recogido el segundo memo. LS 202 0033–0067 solicita el índice 1 de SC 161. Cuando el racimo no ha caído se fija el bit 538 y el mensaje advierte sobre el platanero. Si ya cayó, el mensaje habla del barco. Los bits 128 y 256 del campo de notas de la adaptación guardan respectivamente la segunda carta y la variante del platanero. No se recupera el primer memo si no se leyó antes del lanzamiento. SC 162 relee los índices en orden. El octavo cambia el nombre a «demasiados memos». Véanse la [comprobación de los discos](reloj_isla.py) y los dos lanzamientos con relectura de [la prueba nativa](../tests/debug.cpp).

## El árbol de goma

La [secuencia C++](../game/cinematics/cumbre.hpp) observa la entrada en la caja 7 de la cima según LS 204. LS 205 mueve al protagonista a (343,121) y muestra cuatro estados del saliente. El descenso acumula los enteros del 1 al 15 hasta desplazar al personaje 120 píxeles. La falsa ventana se dibuja con 132 y los cinco fotogramas 133 a 137. Es una imagen del juego. Sus botones carecen de acciones independientes. La subida empieza con ocho desplazamientos de 15 píxeles y continúa con dos arcos de 15 pasos. El personaje termina en (313,121). La partida conserva el derrumbe y bloquea las cajas 6 y 7 al regresar.

[El programa de trazas](cumbre.cpp) genera las coordenadas de cada paso del motor. [La comparación](cumbre.py) toma del guion los límites, los retardos y los desplazamientos por tramo. Los 388 pasos coinciden contando tres pasos por cesión y midiendo cada retardo en el planificador. La comparación empieza al llegar al borde y termina al encolar la frase. Las muestras se componen a partir de las pausas medidas. La posición de cámara no forma parte del CSV. La prueba web verifica la ventana y la imagen del saliente después de cargar.

Desde la raíz, tras generar los recursos de la compilación web, en un entorno con G++ y Python 3.12 se puede reproducir la comparación con estos comandos.

```sh
g++ -std=c++20 -I. -Ibuild/isla-web research/cumbre.cpp -o build/traza-cima
build/traza-cima > build/34-peak.csv
python3 research/cumbre.py build/34-peak.csv
```

## Ambiente y límites

SC 45 mueve dos aves en las salas 11, 15, 20 y 80. La versión C++ utiliza el traje 17, el rectángulo de cada sala y la corrección por distancia al centro de cámara salvo en el cauce. La semilla se comparte con el mono y el bloque WINGS conserva la marcha al cargar. La [visita de Herman](herman.md) comienza al caminar. Las entradas siguen marcadas como parciales.

## Lanzamiento en la sala 11

En [lanzamiento.hpp](../game/cinematics/lanzamiento.hpp) se separan el rebote, los dos tramos de vuelo, el impacto y la reposición. El ángulo es la variable 241. SC 1, 07D8 la inicializa a 2. LS 200, 0034–007F fija el vértice en x = 218 + 6 × ángulo. LS 201, 0025–0055 calcula la altura mediante divisiones enteras sucesivas y reduce la escala hasta un mínimo de 16. LS 202, 0031–005D acumula las elevaciones del primer rebote.

LS 207 distingue el primer impacto en el barco (traje 108, sonido 43 y capa 952) de los siguientes (traje 112 y sonido 46). El bit 436 enlaza con la [vuelta a Mêlée](vuelta-melee.md). LS 200, 00ED–01F4 consulta el bit 530 para el [platanero](fruta-playa.md). El rebote se contrasta en [la sonda del lanzamiento](lanzamiento_isla.py).

**Sacudida del platanero. Corregida y probada.** [La sonda VGA](temblor.py) ejecuta LS 200 de la sala 11 en 0100 y 0105, mide las tres cesiones intermedias y registra las salidas a 03D4 y 03D5 del controlador de DOS. En modo 13h el registro 0D toma los valores 0, 80, 160, 80, 0, 160, 240 y 80. A cuatro píxeles por unidad de dirección y 320 por fila se ven desplazamientos hacia arriba de 0, 1, 2, 1, 0, 2, 3 y 1 filas. Hay una actualización cada ocho pulsos del contador, unas 29,59 por segundo. El efecto dura nueve actualizaciones y al desactivarlo todos los valores vuelven a cero.

La [prueba nativa](../tests/temblor.hpp) comprueba las ocho fases iniciales y compara los píxeles del plano completo, incluido Guybrush, con los de la misma escena inmóvil. Las 72 medidas coinciden. La adaptación antes alternaba dos píxeles en ambos sentidos cada tres pasos y desplazaba solo el fondo. Para repetir el cotejo, ejecutar `python -B research/temblor.py RUTA_AL_EJECUTABLE_DE_TESTS_ISLA`. La prueba mide escrituras del controlador, sin capturar el barrido de un monitor. Se usa el contador de la parte III porque no se conoce la fase del reloj del PC al impactar. El color de las últimas cero a tres filas depende de la memoria de vídeo que queda después de la imagen visible. La sonda no lee esa zona y el motor rellena esas filas con el color 0.

LS 203 devuelve una de las variantes 123 a 125 al hueco 126. Los bits 135 y 136 distinguen la primera roca y la primera reposición. Se conserva la variante visible al cargar. Las futuras variantes se sortean con el generador compartido de la isla que se restaura con la partida.
