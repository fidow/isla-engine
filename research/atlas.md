# Conexiones de Isla Mono · hito 32

Véanse las [mediciones y limitaciones de esta revisión](fidelidad/isla.md#aves-mapa-y-estela). Esta nota conserva la descripción del hito anterior.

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

- En la sala 3, LS 200 mide la distancia al fuerte. Aquí el clic en 44 encamina al personaje al acceso y la llegada abre la sala 80. LS 200 también activa la entrada sin seleccionar el objeto dentro de dos píxeles de (119,57), solo en el sector de tierra inferior. OC 842 añade una única cuerda y OC 847 devuelve a (115,58).
- OC 61 y 69 entran por 575. La salida de la charca lleva a (227,162). El EN de 40 solo inicia las animaciones de agua cuando 567 está activo. La cuerda elevada 583 delega en SC 3. La que se puede recoger es 582. SC 44 cambia la sala desde la presa. Véase [la comprobación de las dos cuerdas](#la-cuerda-de-la-charca).
- SC 1 inicia la variable 353 en 2. SC 164 salta el 4 en la primera serie, de modo que las tres notas disponibles se leen en orden 2, 3 y 5. La botella tiene el índice 7. Las lecturas se agrupan como en SC 163. OC 292 y SC 162 permiten releer en orden numérico. Los textos de SC 161 se guardan en [playa.json](../game/dialogues/playa.json). Las notas de 0 a 7 están disponibles. El gesto específico de lectura de la variante de disco no cuenta con captura de referencia. Véase [la nota de la terraza](fidelidad/isla.md#herman-cumbre-y-desenlace-del-lanzamiento).
- La reaparición del mono tras cruzar a pie usa el punto de entrada de Guybrush. Los umbrales de seguimiento se explican en [la playa](fruta-playa.md) y los encuentros en [Herman](herman.md).

## Pruebas

[debug.cpp](../tests/debug.cpp) usa clics y recarga entre destinos. Visita tres playas en barca, lee las notas y la botella, vuelve al sur, entra al fuerte a pie desde un inicio independiente y recupera la cuerda sin concederla por depuración. Otra ruta llega a la charca y al este. [atlas.py en tests](../tests/atlas.py) comprueba el cambio visible del suelo y de la segunda fila del inventario en Chromium. [bordes.cpp](bordes.cpp) simula clics independientes en las 29 salidas y valida la región de destino, su sector y la posición alcanzada. El centro de 63 coincide con la charca 69. La prueba verifica esa prioridad y usa (35,185) para salir por 63. Pasaron los 29 casos. No hay todavía una comparación cuadro a cuadro con el original.

[charca.py](charca.py) extrae la transición visual de SC 44 y los bucles de LS 200 y LS 201 en [charca.json](charca.json). Se han comprobado las dimensiones de los PNG, la caja bloqueada y los dos grupos de tres fotogramas. Este inventario es de investigación. La fase con agua y el orden visual se comprueban en [la charca](../tests/charca.py).

## La cuerda de la charca

**Selección corregida y comparada.** En seco, el cadáver 572 tapaba toda la zona seleccionable de la cuerda 583. Con agua, las 16 filas inferiores del cuerpo 584 interceptaban la salida. [Atlas::hit](../game/rooms/archipielago.hpp) respeta ahora la prioridad del bloque RO de LF 40. En la copia local, 4980 busca primero 582, 583, 297 y 575, antes de 584 y 572. [La sonda](alcance_charca.py) cotejó con el motor cada punto de 320 × 144 en seco, con agua y después de recoger la cuerda, en cada caso con y sin la nota. Coinciden **276.480 selecciones**. Se fijaron las clases que cambian SC 44, SC 164 y la recogida de 582. La medida aísla los objetos de sala, sin el personaje de Herman bajo el cursor.

| Estado | Puntos de cuerda | Puntos del cuerpo | Puntos de salida con nota | Puntos de salida sin nota |
| --- | ---: | ---: | ---: | ---: |
| En seco | 256 de 583 | 1.536 de 572 | 4.736 | 5.120 |
| Con agua | 192 de 582 | 512 de 584 | 4.544 | 4.928 |
| Con agua y cuerda recogida | 0 | 512 de 584 | 4.736 | 5.120 |

**Respuesta corregida.** La orden sobre (207,45) apunta a 583. El punto de uso (198,36) se proyecta en (198,121). Las marchas de la copia local desde (92,121), (198,142), (198,121) y (152,125) llegan en 14, 11, 1 y 6 ciclos. La distancia devuelta por 70A0 al llegar es cero. La prueba de guiones parte de esa posición. Ejecuta SC 4, toma la orden de su cola y ejecuta SC 2. Para Coger, SC 4 en 0451 encola el verbo 11 y en 04A1 llama a SC 11, que restablece la variable 107 a 10. OC 583 en 001E invoca SC 3 sin argumento. Se obtiene «Eso no parece funcionar.» en 010E. Iniciar SC 2 directamente con 107 a 11 habría dado «No puedo coger eso.». La respuesta de alcance de OC 572 sí lleva el argumento 79 en 0044.

**Hablar y Dar.** En SC 23, 003F–0065 descarta 583 para Hablar. SC 4 no encola orden y deja «Hablar a». Dar, en cambio, conserva 583 como primer objeto y pide destinatario con «Dar cuerda a». El cadáver 572 no sirve como receptor. Elegir Mirar cancela la frase de entrega. Para la variante con Herman la sonda fija el receptor 7 tras la selección. SC 2 en 0230–0237 encola Dar y después Coger. Se ejecuta primero Coger y la negativa de SC 3 cancela la entrega. [La interacción](../game/cinematics/playa.hpp) y [el panel](../game/rooms/costa.hpp) conservan esas diferencias.

**Prueba del motor.** [Depuración](../tests/debug.cpp) ensaya los doce verbos por tecla y clic. Comprueba la posición, la continuidad del control y los tiempos de las respuestas medidos por separado en DOS. A velocidad 6, Abrir dura 63 pasos, Mirar 78, Empujar y Tirar 57 y los otros cinco rechazos 66. Ir a termina sin frase. El ensayo comprueba los rótulos, la cancelación y la entrega fallida con Herman colocado en (150,130). Guarda y restaura con la cuerda aún en alto, activa la fase con agua y recoge 582. Después, (178,132) apunta a la salida y (178,127) al cuerpo. Ninguna prueba mide el tiempo total de marcha y conversación con los demás guiones activos.

Desde la raíz, sustituir la ruta del ejecutable por la de la compilación local de `tests/debug.cpp`.

```text
build/Release/prueba_debug.exe
python -B research/alcance_charca.py build/Release/prueba_debug.exe
```
