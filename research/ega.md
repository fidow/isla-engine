# Selección de vídeo y tramado EGA

[Contraste de los pares de color en 111 vistas](fidelidad/mirador.md#33--fondos-color-e-iluminación).

Desde la raíz, ejecuta `python -B research/ega.py` con la copia de referencia, Capstone y Unicorn. La opción `--export` vuelve a escribir [las tablas editables](../assets/ega.json) desde los discos y sobrescribe cualquier personalización de ese archivo. El editor solo lee el JSON. Las direcciones son hexadecimales relativas a la imagen desempaquetada.

## Arranque

El ensayo ejecuta el lector de argumentos desde 00000 hasta 0035A. La tabla de saltos de 002D6 usa la primera letra de cada argumento. En 00098 se escribe 14 en DS:2008 y en 000A2 se escribe 19. Se probaron las dos letras en mayúsculas y minúsculas, la ausencia de argumentos y las dos combinaciones en orden inverso.

| Argumentos | Valor seleccionado |
|---|---|
| Sin opciones | Depende de la detección |
| E, e, V e | 14 (0Eh) |
| V, v, E v | 19 (13h) |

Por cada entrada se inyectaron 36 pares de códigos de detección de 0 a 5, después de la llamada de detección física. 0F230–0F289 elige el valor y da prioridad a la opción solicitada. Sin opción ni adaptador reconocido se observa el cero antes de la ruta de error. Se comprobaron independientemente las copias a la variable 49 en 0F0F6 y 00A40. Los 252 casos son pruebas de estas rutinas aisladas, no arranques completos.

En los listados se cotejaron 220 comparaciones con los bytes de los discos. Hay 216 igualdades y dos desigualdades con 4. Las dos igualdades con 14 aparecen en LS 200 de la sala 48 y en la entrada de la sala 58 en 0757. La primera alterna colores en el cruce y la segunda afecta al claro 215. Ninguna selección probada produce 4. El [modo 4](colores_modo4.md) continúa disponible para explorar esas ramas. Queda abierta la posibilidad de modificaciones indirectas durante la partida.

## Conversión de una franja

En 03100 se identifica SP mediante el nombre de DS:0533. Se leen 256 bytes por sala tras los seis de cabecera. Hay 83 tablas y 75 secuencias distintas. En 0F36D–0F3B2 se separan las mitades alta y baja del byte en 162E y 172E.

El ensayo de 13CEA–140D7 entrega dos filas de ocho índices iguales entre sí, separadas por 320 bytes. Se registran las máscaras escritas en 03CF y las tintas enviadas a A000:7FFF. Cada fila produce dos grupos de ocho puntos. En la primera pasada (13D48) se usa primero la mitad alta y luego la baja. En la segunda (13F15) se invierte el orden. La paridad es relativa a la primera línea del bloque. El ensayo conserva la caché de ocho tintas entre grupos y comprueba también las escrituras omitidas al repetirse una tinta.

El editor toma la fila superior del fondo como origen. Amplía horizontalmente el lienzo al doble de muestras y conserva su proporción visual. Las 16 tintas RGB son una aproximación. La prueba `python tests/editor_colores_web.py` compara dos filas de los 256 índices en las 83 tablas. No se simulan las escrituras dinámicas de los guiones, el monitor ni el dibujo de actores en esta vista.

## Registros de la costa y del claro

El ensayo toma los argumentos de SetPalColor de los bloques de los discos, los entrega al manejador en SI y DI y ejecuta 096EF–096F9. Comprueba el indicador de actualización y recoge las salidas a 03C0 de 0F3C2–0F3F1. Para las tintas 8 a 15 el programa emplea valores de registro 16 a 23. Se capturan las escrituras de la rutina aislada, sin medir la sincronización con el monitor.

| Guion | Sustituciones sobre los puntos de SP | Pares registrados en 03C0, en decimal |
|---|---|---|
| 48 LS 200, 001C–0033 | 10 → 12 y 13 → 14 | (10,20), (13,22) |
| 48 LS 200, 0036–0041 | 10 → 14 y 13 → 12 | (10,22), (13,20) |
| 48 EX, 0007–0012 | 10 → 10 y 13 → 13 | (10,18), (13,21) |
| 58 EN, 075E–0769 en 215 | 4 → 14 y 5 → 6 | (4,22), (5,6) |

La costa inicia LS 200 en EN 0041. Cada fase termina con dos cesiones. El fondo 48, la puerta y los píxeles utilizados de los trajes 1, 35 y 36 carecen de puntos con las tintas 10 y 13. El nombre activo del inventario toma la tinta fija 12. La prueba nativa coloca una franja controlada con los 256 índices para comprobar el ciclo completo.

En la capa 659 hay 148 píxeles del índice 196 (par 04) y 14 del 197 (par 55). En el claro 215 pasan a 0E y 66. Los colores VGA de esa sala siguen la rama 076D que cambia los índices 196 y 197 por 176 y 177. El fondo compartido y los demás claros conservan sus tablas.
