# Procedencia, acceso y orden al cambiar de sala

`python research/transiciones.py` comprueba la instalación de los guiones en SC 1, los cuerpos de SC 5, 6, 7, 11 y 12 y las referencias relevantes de SC 23, LS 205 de la sala 42 y EN de la sala 58. Recorre los listados de los bloques registrados en los discos y comprueba los operandos y saltos de las comparaciones literales de las variables 101 y 113. Las lecturas calculadas mediante índices variables quedan fuera del recuento.

## Orden de ejecución

SC 1 de LF 10 instala SC 5 en `VAR_ENTRY_SCRIPT` (0614), SC 6 en `VAR_ENTRY_SCRIPT2` (0619) y SC 7 en `VAR_EXIT_SCRIPT` (061E). En la referencia local de ScummVM, `runExitScript` y `runEntryScript` en `motor/engines/scumm/script.cpp` permiten distinguir estas fases.

1. SC 7 copia `VAR_ROOM` en la variable 101 antes del EX de la sala que se abandona. La variable conserva el número lógico incluso con un decorado compartido.
2. En la nueva sala, SC 5 aplica `lights(11,0,0)` y se inicia EN. Si EN cede el turno, su continuación puede ejecutarse después de SC 6.
3. SC 6 llama a SC 11 y SC 12, guarda `VAR_WALKTO_OBJ` en la variable 113 y cancela las órdenes con `doSentence(STOP)`. En la referencia local `o5_loadRoomWithEgo` de `script_v5.cpp` asigna el objeto de llegada durante el cambio de escena y vuelve a poner esa variable del motor a cero al finalizar. La copia en 113 permite consultarlo más tarde.

## Dónde importa la procedencia

Las 22 comparaciones de la variable 101 se distribuyen así. Los valores son los de las condiciones del guion, incluidos los que se comparan dos veces.

| Sala de archivo | Guion | Salas comparadas |
|---|---|---|
| 25 | EN y LS 200 | Distinta de 27 en EN. Igual a 6 o 27 en LS 200 |
| 28 | LS 205 | 41 |
| 29 | LS 200 | 35 |
| 33 | EN | 38, 96, 83 y de nuevo 83 |
| 34 | EN | 36 y 38 |
| 35 | EN | 34, 33 y 29 |
| 48 | EN | 37 |
| 58 | EN | 212 |
| 61 | EN | 85 y 209 |
| 65 | EN | 12 |
| 77 | EN | 70 |
| 85 | EN | 61 y 64 |

En el bar, LS 205 en 0046 distingue el retorno de la cocina para iniciar LS 216. En la tienda de vudú, LS 200 en 0005 distingue la entrada desde la calle. En el muelle la segunda comparación con 83 añade LS 201 al arranque de LS 203.

En el bosque el archivo 58 representa varias salas. La rama de la 207 comprueba en 043C si se llega desde la 212 para elegir las zonas y las salidas disponibles. Otra decisión depende del objeto de acceso. OC 866 en el mapa 85, en 001D, lleva a la sala 218 por 668. El objeto pulsado en el mapa y el objeto de llegada tienen identificadores distintos.

EN de LF 58 cede en 0979 antes de las dos únicas comparaciones literales de 113. Con 669 ordena caminar a (27, 98), (27, 110) y (27, 120). Con 668 repite las tres alturas con X 294. Las órdenes aparecen consecutivas, sin espera intermedia. El motor propio utiliza la última meta y la ajusta a las zonas transitables.

## Qué se restablece

SC 11 copia la orden predeterminada de 111 en 107, limpia los objetos y la preposición de 108–110 y deja 180 a −1. SC 12 vuelve a formar la frase del verbo 100, incluida la variante de color de 357. SC 1 fija 111 en 10 (Ir a) en 07AE. Hay una excepción en la secuencia de falta de aire. LS 205 de LF 42 escribe 1 en 015B, vuelve a ejecutar SC 11 y SC 12 y selecciona el controlador 211.

SC 7 también establece la altura de texto en −80 y la presentación de los mensajes del actor 255. Si 182 contiene un verbo resaltado, recupera la tinta 2 o la 4 con 357 igual a 1 y limpia 182. SC 23 en 0110–0127 y 0142 confirma el uso de esa variable para el resaltado.

## Alcance del código propio

`Coast::arrive` guarda la ubicación anterior en `previousRoom` antes de cambiarla. Usa esa procedencia en el bar y en la tienda de vudú. `entryObject` recibe el argumento de entrada del bosque y vale cero cuando no se especifica acceso. `clearSentence` descarta la acción pendiente, vuelve a Ir a y quita las selecciones de inventario de la costa y la pala sin perder los objetos adquiridos.

La asociación de SC 6 y SC 7 es parcial. El motor mantiene su propia presentación del texto y el resaltado. Estos campos de transición por sí solos no reproducen el planificador de guiones, las 22 ramas de procedencia, todos los paneles de inventario ni los cambios directos de ubicación que prescinden de `arrive`. Las pruebas de `tests/pueblo.cpp` y `tests/debug.cpp` cubren el acceso al bosque y el descarte de selecciones en cambios de sala.
