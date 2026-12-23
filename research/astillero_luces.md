# Las luces sobre la puerta de Stan

Este análisis amplía [el estudio del astillero](astillero.md). La copia local contiene los listados en `src/salas/DISK_0004/LE/LF_0059`. Los desplazamientos de instrucciones son hexadecimales y los identificadores de objeto, decimales.

**No se ha identificado una llamada inicial a LS202 en la sala 59.** El guion contiene dos instrucciones que vuelven a iniciarlo cuando cambia el estado de la puerta. Ambas requieren que ya se esté ejecutando. La presencia de seis imágenes y de una rutina completa permite comprobarla de forma aislada. No basta para activar las luces durante una visita normal.

## Qué arranca realmente

EN 002E inicia LS205 con la bandera F. Este guion escoge tres banderines a partir de intervalos entre 693 y 710 según la posición de cámara. Sus sorteos no incluyen las imágenes 684–689.

EN 003A–0051 inicia LS201 si el actor 3 está fuera de la sala 59, el bit 51 está apagado y la variable 195 vale al menos 3. LS201 coloca a Stan en (325,118), abre la puerta con `setState(682,1)` en 0038 y arranca SC56 en 003C. La apertura por sí sola no llama a LS202.

| Ruta de SC56 | Estado de la puerta |
|---|---|
| Fin normal de la compra | 3EA9 activa el bit 51. Si el actor 3 sigue en 59, 3EB2–3EBD salta a 2540. Stan camina a (218,85), sale de la sala y 254C llama a SC26 con 682. |
| Salto de la secuencia de compra | 3A35–3A37 fija como destino 3E67. Con `VAR_OVERRIDE`, 3E75 retira al actor y 3E78 llama a SC26 con 682 antes de completar la compra. |
| Salida sin compra | 2535 carga la sala 85 y 253D salta a 3ED2, donde retira al actor. Esta rama no pasa por ninguno de los dos cierres anteriores. |

SC26 de la sala 10, 000A–002D, solo cierra si el estado era 1. Lo cambia a 0 y reproduce el sonido 3. En esta llamada no hay segundo objeto. EX de 59 solo contiene `halt()`. La referencia local en `motor/engines/scumm/room.cpp` ejecuta la salida y luego `killScriptsAndResources` de `script.cpp`, que termina los guiones locales. La bandera F de los reinicios no convierte LS202 en un guion global. No se observa una limpieza explícita de los estados 684–689 en EX.

## Búsqueda de llamadas

En los listados de 59 solo LS202 contiene `startScript(202,...)`, en 0034 y 0068. El número local 202 también se usa en guiones globales. La sala que está activa durante cada llamada es importante.

| Guion | Posiciones | Contexto |
|---|---|---|
| SC49 | 0139 | OC486 de la sala 37 inicia esta secuencia. Tras un posible corte a 50 vuelve a seguir al protagonista. |
| SC89 | 0879 y 0E33 | Carga 81 en 0009 y regresa a 28 en 0EC6. |
| SC90 | 02C8 y 03E8 | Carga 82 en 0009 y regresa a 28 en 05CD. |
| SC105 | 0259 | Acaba de cargar la cocina 14 en 023A. |
| SC149 | 00FE | Presentación en la sala 10, cargada en 0051. |

[astillero_luces.py](astillero_luces.py) comprueba también cinco llamadas por variable. SC 2 usa Var[116], que toma 202 en la sala 21 y se restablece al salir. SC 47 usa Var[192] con 200 y 208. SC 70 usa Local[1], con valores 58 y 200 procedentes de SC 113 y SC 111. Las dos llamadas de OC 843 usan Var[242], con valores 154, 200 y 0. En las salas 21, 28, 53, 57 y 72 los controladores instalados con el valor 202 se restablecen al salir. SC 126 y SC 130 de la sala 78 utilizan el astillero durante el final sin iniciar directamente este guion. El rastreo estático no descarta otra entrada desde el intérprete porque no se ha capturado toda la actividad del despachador en la sala 59.

## Qué haría LS202 si se iniciara

| Estado de 682 | Sorteo y dibujo | Espera y cambio de rama |
|---|---|---|
| 1, abierta | 0006–0013 elige 687, 688 o 689 | 001A–002E espera y repite desde 0006 mientras siga abierta. Al cerrarse, 0034 arranca otra vez LS202 con F. |
| 0, cerrada | 003A–0047 elige 684, 685 o 686 | 004E–0062 espera y repite desde 003A mientras siga cerrada. Al abrirse, 0068 arranca otra vez LS202 con F. |

Cada vuelta hace **dos sorteos independientes**. El primero selecciona la imagen, que puede repetirse. El segundo determina la espera solicitada mediante `VAR_TIMER_NEXT × (1 + getRandomNr(2))`. Con el valor 6 de SC 1 en 0760 son 6, 12 o 18 unidades. La puerta se vuelve a consultar al vencer esa espera. Si cambia y recupera su estado entre dos consultas, el guion no observa la transición.

[check_flags](comercio.py) ejecuta las esperas originales en 002B y 005F con ambos estados. El contador tiene que bajar de cero para reanudarse. Se midieron 6, 9 y 12 pasos a 30 Hz en cada rama. Los [resultados y límites](fidelidad/comercio.md) separan esta prueba de la búsqueda de una primera llamada.

## Objetos e imágenes

El directorio `0O` asigna a todos estos objetos estado inicial 0 y propietario 15. OC682 se llama «puerta», tiene clase 134, origen (192,40), tamaño 40 × 56 y punto de aproximación (214,100). No contiene entradas de verbo. OC684–689 carecen de nombre, padre y verbos, tienen clase 152 y ocupan los mismos 40 × 16 píxeles desde (192,40). OC683 es la tarjeta de visita y no forma parte del ciclo.

Las imágenes de las luces tienen idéntico origen y tamaño entre sí. En la referencia local, `o5_drawObject` limpia los estados de imágenes con el mismo rectángulo y activa la elegida. La puerta tiene otra altura, de modo que dibujar la franja no borra el estado de 682. El cartel interactivo 712 es otro objeto. Su padre local 16 corresponde a OC682 en el orden de los bloques del disco y exige el estado 0. La lista ordenada por identificador en el JSON no sirve para resolver ese índice.

La comparación de índices de paleta muestra que 684 coincide con el recorte del fondo y 687 con la parte alta de 682. Las variantes 685 y 688 cambian 33 píxeles respecto a sus bases, mientras que 686 y 689 cambian 32. Los cambios se limitan a X de 7 a 39 e Y de 4 a 10 dentro de la franja. El resto de cada imagen conserva la versión de puerta correspondiente.

## Prueba en el motor

En F8, seleccionar Equipo y Negociar con Stan. Pulsar I y después 7 para encender las luces. F8 cierra el panel. Repetir I, 7 y F8 para apagarlas. El interruptor solo existe en una sesión de depuración del astillero. F9 devuelve la partida anterior.

En [DoorLights](../game/rooms/astillero.hpp), el primer sorteo escoge una de tres imágenes, con posibilidad de repetición. El segundo elige una espera de 6, 9 o 12 pasos a 30 Hz. El estado de la puerta se vuelve a consultar al vencer esa espera. La prueba usa un generador independiente para conservar los sorteos de los banderines. La salida al mapa detiene la rutina. El estado de las luces no se serializa.

## Control reproducible

Con los listados, la copia en `MONKEY` y Pillow, ejecutar `python -B research/astillero_luces.py` desde la raíz. El control compara las dos ramas binarias con el listado, enumera las llamadas directas locales y globales, contrasta los cambios de puerta y comprueba el orden de los OC, los bloques OI, las coordenadas del JSON y las diferencias de píxeles. No ejecuta el intérprete ni altera la partida.
