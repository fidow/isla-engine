# Conexiones de Isla Mono · hito 32

La ejecución utiliza [Atlas](../game/rooms/archipielago.hpp), los mapas editables y las imágenes de los objetos. El código de investigación y los guiones recuperados quedan fuera de la compilación.

## Sectores de movimiento

Los EN de las salas 2 a 6 cambian las cajas permitidas según la caja de entrada. La tabla conserva los índices de los JSON, empezando en cero.

| Mapa | Tierra | Agua |
| --- | --- | --- |
| 2 sur | 0–8 | 9–17 |
| 3 oeste | 0–18 o 19–24 | 25–37 |
| 4 centro | 0–11 o 12–18 | 19, 20 o 21 por separado |
| 5 este | 0–6 | 7–14 |
| 6 norte | 0–10 | 11–19 |

[atlas.py](atlas.py) lee las llamadas a SC 34 y resuelve las delegaciones entre objetos. Compara los 28 destinos relativos y sus desplazamientos con la tabla de C++. Comprueba aparte la entrada fija de OC 31 en (66,196). La prueba no verifica el instante exacto del cruce. La ruta usa una cuadrícula y recurre a la tabla de pasos entre cajas cuando el destino es una línea aislada.

## Desembarcos

OC 41, 42 y 77 transforman la posición de llegada y actualizan la playa de la barca al desembarcar. El EN de la sala 1 cambia las imágenes y bloquea la caja 2, 4 o 1 según la variante 130, 131 o 132. OC 17, 46, 71 y 72 devuelven al mapa a pie y OC 18 devuelve al agua. En el sur se mantiene la sala 20. El guardado almacena el último amarre incluso al caminar a otra playa.

## Objetos y entradas

- En la sala 3, LS 200 mide la distancia al fuerte. Aquí el clic en 44 encamina al personaje al acceso y la llegada abre la sala 80. Falta activar también por proximidad sin clic explícito. OC 842 añade una única cuerda y OC 847 devuelve a (115,58).
- OC 61 y 69 entran por 575. La salida de la charca lleva a (227,162). El EN de 40 solo inicia las animaciones de agua cuando 567 está activo. La cuerda elevada 583 delega en SC 3. La que se puede recoger es 582. Falta la transformación desde la sala 15. El texto de alcance se comparte provisionalmente con la grieta.
- SC 1 inicia la variable 353 en 2. SC 164 salta el 4 en la primera serie, de modo que las tres notas disponibles se leen en orden 2, 3 y 5. La botella tiene el índice 7. Las lecturas se agrupan como en SC 163. OC 292 y SC 162 permiten releer en orden numérico. Los textos de SC 161 se guardan en [playa.json](../game/dialogues/playa.json). Faltan los gestos específicos de lectura y las notas de las demás salas.
- La reaparición del mono tras cruzar a pie usa el punto de entrada de Guybrush. Falta trasladar su separación exacta y reproducir los encuentros y temporizadores de Herman.

## Pruebas

[debug.cpp](../tests/debug.cpp) usa clics y recarga entre destinos. Visita tres playas en barca, lee las notas y la botella, vuelve al sur, entra al fuerte a pie desde un inicio independiente y recupera la cuerda sin concederla por depuración. Otra ruta llega a la charca y al este. [atlas.py en tests](../tests/atlas.py) comprueba el cambio visible del suelo y de la segunda fila del inventario en Chromium. [bordes.cpp](bordes.cpp) simula clics independientes en las 29 salidas y valida la región de destino, su sector y la posición alcanzada. El centro de 63 coincide con la charca 69. La prueba verifica esa prioridad y usa (35,185) para salir por 63. Pasaron los 29 casos. No hay todavía una comparación cuadro a cuadro con el original.

[charca.py](charca.py) extrae la transición visual de SC 44 y los bucles de LS 200 y LS 201 en [charca.json](charca.json). Se han comprobado las dimensiones de los PNG, la caja bloqueada y los dos grupos de tres fotogramas. Este inventario es de investigación. Falta integrar la fase con agua en el motor y verificar el orden visual de las capas.
