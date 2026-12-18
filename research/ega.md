# Selección de vídeo y tramado EGA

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
