# Buitres del mapa de Isla Mono

Véanse las [mediciones y limitaciones de esta revisión](fidelidad/isla.md#aves-mapa-y-estela).

Fuente de referencia en `src/salas/DISK_0007/LE`. Los seis guiones globales se encuentran en `LF_0002`. Cada región de la 2 a la 6 aporta sus propias rutinas `RO/EN.sc` y `RO/EX.sc`. Las posiciones de instrucciones se dan en hexadecimal, sin contar la cabecera.

## Cuándo aparecen

Al entrar, si el bit 365 está apagado, EN ejecuta SC96 para preparar las dos tablas de movimiento. Después distingue entre tierra y agua mediante la zona de paso del protagonista. La rama de agua arranca SC36 para la estela y salta por encima de SC41. La entrada a pie llama a SC41 incluso si acaba de cambiar de región dentro del mapa.

| Región | SC96 | Zonas de agua | SC36 | SC41 a pie |
|---|---|---|---|---|
| 2 | 0022 | > 8 | 00D4 | 015C |
| 3 | 0012 | ≥ 25 | 0092 | 0162 |
| 4 | 001F | ≥ 19 | 0126 | 012C con bandera F |
| 5 | 0012 | > 6 | 008A | 009B |
| 6 | 0012 | > 10 | 0062 | 007C |

En las cinco salidas EX 0035–003B detiene, por orden, SC41, SC39, SC37 y SC38. En 0050–0053 lleva a los actores 3 y 4 a la sala 0. En 0056–005D libera el traje 5 si la variable 145 supera 1. No hay una orden directa de parada de SC40 en los listados. Tampoco se reinicia la variable 145 en EX.

| Variable 145 al entrar a pie | Comportamiento |
|---|---|
| 0 | SC41 0000–0013 arranca SC40 si aún no corre y termina. SC40 espera 600 unidades, escribe 1 y libera su propio recurso. Cambiar de región conserva la espera. Si vence mientras el jugador sigue allí, hace falta otra entrada a pie para ver el vuelo. |
| 1 | SC41 0016–006F lanza la secuencia larga. Si se sale antes de 0064, se conserva el 1 y la próxima entrada a pie repite las dos pasadas desde el principio. |
| 2 | SC41 0072–007D cede una vez, inicia SC37 para el actor 3 y, tras 60 unidades, para el 4. Cada entrada reinicia las órbitas pequeñas alrededor del protagonista. |

La escritura de 2 ocurre después de que **ambas** instancias de SC39 hayan entregado el vuelo a SC37. No espera a que termine el encogimiento. Los dos SC37 ya han elegido traje 5. El cambio a 2 afecta a la próxima entrada, donde eligen traje 17.

## Cronología a 30 Hz

SC1 de la sala 10 fija `VAR_TIMER_NEXT = 6` en 0760. Las cesiones de `breakHere` duran tres pasos de 30 Hz. Un `delay` se reanuda en el primer ciclo que lleva el contador por debajo de cero. Así SC40 dura 303 pasos. La tabla toma como cero la entrada a pie con variable 145 igual a 1 y el protagonista quieto en (160,100).

| Paso | Hecho |
|---|---|
| 0 y 63 | SC38 arranca en (180,240) y (270,240). Mueve antes de ceder, por lo que las primeras muestras son (171,234) y (261,234). Ambos usan traje 5 y pose 6. |
| 276 y 309 | Tras las esperas de 120 y 420 unidades, SC41 pone a cero ambas elevaciones y lanza SC39 para el actor 3. El actor 4 lo sigue 60 unidades después. Cada uno comienza en (486,219) y cede antes de moverse. |
| 354 y 387 | Última muestra de cada pasada de vuelta, en (252,63). Cada avance resta 9 en X y 6 en Y. |
| 357 y 390 | Al alcanzar elevación 143, el punto (243,57) da paso en el mismo ciclo a SC37. Primer punto de la espiral en (234,51), pose 11 y escala 255. |
| 396 | SC41 comprueba la terminación de SC39 en 0059–005E y cede otra vez en 0063. La adaptación cuenta una consulta después de la última entrega y una cesión más. |
| 507 y 540 | Última muestra encogida, escala 5. |
| 510 y 543 | Pose 27, escala 255, nombre «buitre». La imagen de esta pose ya es pequeña. |

Con variable 145 igual a 2, las primeras muestras pasan a los pasos 3 y 36. Se omiten las pasadas y el encogimiento. Una vuelta completa ocupa 64 cesiones, equivalentes a 192 pasos. Estos tiempos describen la adaptación a ritmo fijo. El original depende de cómo se intercalen los guiones, de las pausas y de cambios temporales de ritmo como SC44 de la sala 15 en 00F9–0133.

## Trayectoria y dibujo

SC96 00D0–034B escribe 64 valores en la cadena 22 para Y y otros 64 en la 23 para X. SC37 interpreta un byte mayor que 127 como `128 - byte`. La tabla X equivale a adelantar 16 lugares la tabla Y, con una excepción en X[0], que vale 100 en vez de 99. Los trajes 5 y 17 tienen una imagen frontal de pose 27. La pose 6 del traje 5 repite diez celdas de aleteo.

SC37 parte del índice 58. Por eje, divide el radio entre 100, multiplica por el valor de tabla y vuelve a dividir entre 100, truncando hacia cero en cada división. Usa la posición calculada **antes** de acercar el centro un píxel por eje al protagonista. El actor se coloca a Y=200 con elevación igual a 200 menos la Y visible.

* En la espiral el centro arranca en (160,100), con radio 9000. Mientras supera 2000 pierde 150 por muestra y acaba en 1950. La pose se obtiene con el índice dividido entre cuatro en la tabla de 16 posiciones de SC37 0000. El índice baja dos unidades por muestra y la escala pierde cinco. Tras 51 muestras, la pose 27 avanza de una en una en sentido decreciente.
* Al regresar con variable 145 igual a 2, el radio es 2000 desde el comienzo y se usa directamente la pose 27. SC37 007F–009D toma como centro inicial al protagonista si está en la misma sala, o (160,100) si está ausente. El caso habitual de la adaptación en `game/rooms/archipielago.hpp` usa la posición del héroe en la entrada a pie.

## Comprobación

Ejecutar `python -B research/buitres.py` desde la raíz con los listados y la copia local en `MONKEY`. El comprobador lee los bloques mediante los índices de disco, contrasta las cinco entradas y salidas, el temporizador, las dos escrituras directas de la variable 145 y las ramas de los seis guiones. Compara los 128 valores y las poses con `game/cinematics/buitres.hpp`, revisa las acciones de los dos trajes y calcula muestras independientes de la espiral. Las pruebas de ejecución del movimiento están en `tests/isla.cpp`. El comprobador estático no mide los tiempos del ejecutable original.
