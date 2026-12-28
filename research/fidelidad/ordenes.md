# Órdenes, entregas y cambios de sala

[Activación de las entregas](cierre-comercio.md#r37) · [contador de órdenes y tiempos de respuesta](cierre-comercio.md#r39).

## R37. Dar un objeto

**Cadencia corregida y cubierta por una prueba.** La copia consultada cae en los ciclos 2, 5, 8 y 11 de SC 10 para las poses de dar, recibir, soltar y volver a reposo. Se han contrastado las dos ramas de propiedad y la pose predeterminada o explícita. [La entrega](../entrega.md) documenta la prueba jugable de la llave y la pausa a ambos lados del paso 15.

**Activación reproducida con una orden preparada.** [La sonda de SC 2](../entrega.md#activación-del-selector-10) obtiene dos llamadas a SC 10 con la cacerola dentro del alcance y el selector de EX 36. Los clics de la carpa pasan por LS 200. Las otras altas de clase eligen SC 93 para Herman y LS 202 para el mono. Entre las 15 escrituras literales del selector y las ocho altas en actores no se identificó una orden ordinaria que alcance SC 10. Las posiciones y el estado de inventario se preparan en la sonda. No se incorpora una entrega nueva al juego.

## R39. Cacerola y doblones

**Comparación directa de la decisión de reenvío.** [La sonda](../reloj_ordenes.py) ejecuta el inicio de SC 2 hasta 0022 o 003A y contrasta 698 estados con [el motor](../../tests/ordenes.cpp), incluidos los objetos 333 y 497 en ambos sentidos. Se compara la última pareja, el contador, la decisión de rechazar el reenvío y los dos registros de azar. Hay 374 ciclos y 32 reinicios al lanzar SC 13 de forma expresa. La pausa hasta el reinicio es de 11 ciclos. Se esperan antes 22 ciclos sin lanzarlo.

[Los siete objetos](../reenvios.py) permiten 42 pares ordenados teóricos. [Pueblo](../../tests/pueblo.cpp) prueba los dos órdenes con la cacerola y los doblones en la cocina. [La prueba de recogida](../../tests/recogida_melee.py) pasa por la tienda con páginas distintas de inventario. Estas son pruebas de interacción propias. El despacho de SC 2 se comparó por separado de la navegación del inventario y de los clics.

**Límite de activación.** No se encontró una llamada a SC 13 entre los [destinos variables examinados](../sc13.md#qué-ocurriría-al-ejecutar-sc-13). Bloquear y precargar un recurso no lo ejecuta. Por ello no se añade esa tarea periódica ni su consumo de azar a una partida normal. El contador propio solo trata los reenvíos mutuos y no se serializa.

## R47. Verbo activo, procedencia y primer paso en el bosque

**Corregido y probado.** [La prueba de las transiciones](../bosque_dos.py) incluye 48 combinaciones de ocho procedencias y seis verbos. Ejecuta las instrucciones de SC 7 que guardan la sala y las de SC 6 que guardan la puerta. SC 11 copia el verbo predeterminado 10 y deja a cero los dos objetos y la preposición. La variable 180 queda a −1. [El control de los listados](../transiciones.py) contrasta también las 22 comparaciones de procedencia, las dos de acceso, la presentación del verbo y la excepción de la escena sin aire.

- En dos partidas de Isla Engine se observaron 501 registros de sala, **499 cambios y dos comienzos de partida**. En 46 cambios, «Usar» quedaba en la orden interna de la isla mientras el panel ya mostraba «Ir a». Una nueva elección reemplazaba esa orden y el guardado no escribía ese campo. La discrepancia no probaba un bloqueo de partida. Ahora [el recorrido](../../tests/recorrido.cpp) exige la limpieza de los campos al cambiar de sala, incluidas las combinaciones de inventario y las selecciones de la pala. [Escenas](../../tests/escenas.cpp) introduce una selección previa al salto al capítulo para comprobar el camino que no usa `arrive`.
- En las veinte variantes de LF 58 se comparan las 47 entradas por 666, 668 y 669. Se usan las zonas y las posiciones de [los objetos de cada variante](../bosque.py). La rutina 7BBA proyecta el acceso y orienta al protagonista. EN, desde 0979, cede una vez. Las tres órdenes de marcha de cada entrada lateral se ejecutan sin espera intermedia. En la copia la llamada de 046C al planificador precede a la de 04AE a B81C. La primera zancada ocurre al reanudarse EN, tres pasos después de la colocación.
- El motor avanzaba cuatro píxeles en cada paso. [La marcha del bosque](../../game/rooms/isla.hpp) conserva la imagen dos pasos y avanza ocho píxeles en el tercero, con el último tramo limitado al destino. En 17 entradas por la derecha y 15 por la izquierda tarda cuatro y seis ciclos respectivamente. Las otras 15 solo requieren la colocación. Coinciden **205 muestras de posición, orientación y zona**, incluyendo la llegada desde el mapa a la variante 218.

**Límites.** Se ejecutan las secciones de los guiones y rutinas señaladas con la escena preparada. Se omite la impresión del mensaje de SC 7 y se inspeccionan de forma estática las tintas de SC 12 y 23. La prueba de las 499 transiciones refleja dos rutas del motor. No supone haber filmado todos los cambios de sala en la edición antigua ni pulsado en cada instante posible de un cambio de escena.

## Reproducción

Los contrastes con la copia local requieren los ficheros de investigación. Las pruebas nativas del motor funcionan sin ellos.

```powershell
python research/entrega.py
python research/ordenes_dos.py
python research/reenvios.py
python research/reloj_ordenes.py build/isla-windows-x64/Release/prueba_ordenes.exe
python research/transiciones.py
python research/bosque.py --check
python research/bosque_dos.py build/isla-windows-x64/Release/prueba_escenas.exe
build/isla-windows-x64/Release/prueba_escenas.exe
build/isla-windows-x64/Release/prueba_recorrido.exe
```
