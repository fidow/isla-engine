# Las dos aves de SC45

Véanse las [mediciones y limitaciones de esta revisión](fidelidad/isla.md#aves-mapa-y-estela).

El guion está en `src/salas/DISK_0007/LE/LF_0020/SC_0045.sc`. Las entradas y salidas se encuentran en `RO/EN.sc` y `RO/EX.sc` de cada recurso. Las posiciones de instrucción son hexadecimales. Los actores 3 y 4 usan el traje 17 en estas salas. Los vuelos de los mismos números de actor en el mapa tienen [otros guiones](buitres.md).

## Entradas y salidas

Las cinco entradas ejecutan dos llamadas consecutivas a SC45, primero para 3 y luego para 4. Los bytes de cada pareja son `6A 2D 01 03 00 FF 6A 2D 01 04 00 FF`. Las marcas F y R permiten que el guion resista la congelación ordinaria y que ambas instancias coexistan. Todas las salidas ejecutan `stopScript(45)`.

| Recurso | Sala durante el juego | EN actor 3 | EN actor 4 | EX |
|---|---|---|---|---|
| 1 | Playas oeste 130, este 131 y norte 132 | 012B | 0131 | 0034 |
| 11 | Cima | 005E | 0064 | 0029 |
| 15 | Bifurcación del río | 00A3 | 00A9 | 0006 |
| 20 | Playa principal | 007C | 0082 | 0000 |
| 80 | Fuerte | 0048 | 004E | 000F |

**Ninguna de las tres playas secundarias omite las aves.** SC1 0737 de la sala 10 figura como `PseudoRoom(1,2,3,4)`. La copia contiene `CC 01 82 83 84 00`, que vincula 130, 131 y 132 al recurso 1. EN distingue las tres salas en 0066, 00A3 y 00EC. Las ramas que cambian las zonas de paso, los decorados y las notas confluyen en 011A. Después de recolocar al protagonista se lanzan ambas aves. La comprobación de Herman en 0137 es posterior. Al cambiar de playa, aunque se reutilice el fondo, se inicia otra pareja.

En la playa 20, EN fija en memoria el traje 17 y SC45. Ambas ramas del estado de la barca pasan por 007C. La comprobación de la llegada inicial en 0088 ocurre después de arrancar las aves. El vuelo hacia la isla y la cartela del capítulo preceden a la entrada en la playa. En la cima, los bits 436 y 530 afectan a las precargas. En la bifurcación, los estados de la presa y los objetos modifican las zonas y las precargas. En el fuerte, el bit 137 se consulta después de las aves.

Solo EX de la sala 20 elimina explícitamente la clase 149 con `setClass(...,[21])` y envía a ambos actores a la sala 0. En las otras salidas basta con constatar la parada del guion. SC128 de la sala 70 libera el traje 17 y SC45 en 0005 y 0014, operaciones de gestión de recursos independientes de la parada en EX.

## Posiciones y destinos

SC45 0000–0034 fija velocidad (1,1), clases 150 y 149, orientación inicial al frente con 250, escala 255 y elevación cero. La clase 150 permite el movimiento fuera de las zonas transitables. La 149 fuerza el recorte. Usa pose 27 en marcha y 28 al iniciar y al quedar en reposo. En `assets/animations/0017.json` las pistas 108 y 109 repiten la celda 1. De la 110 a la 115 repiten la celda 0. Ninguna de estas pistas alterna imágenes.

En 0039–00AC se elige el rectángulo. La primera posición limita cada amplitud a 250 antes del sorteo en 00B1–00ED. El máximo de `getRandomNr` está incluido. La Y inicial cubre toda la altura permitida en las cinco ramas.

| Sala | X de inicio | X de vuelo | Y | Ajuste por cámara |
|---|---|---|---|---|
| 130, 131, 132 | 0–250 | 0–320 | 0–32 | Sí |
| 11 | 0–250 | 0–450 | 35–88 | Sí |
| 15 | 243–334 | 243–334 | 16–53 | No |
| 20 | 0–250 | 0–500 | 0–32 | Sí |
| 80 | 20–270 | 20–300 | 25–66 | Sí |

Las playas secundarias utilizan el caso general de 00A7. El extremo X=320 es un objetivo admisible del guion incluso en un fondo de 320 píxeles. La ejecución sigue estos pasos para cada actor.

1. En 00FB–0100 se coloca en su posición inicial. Desde 0107 elige un desplazamiento horizontal de −25 a 25 y vertical de −3 a 3 respecto a su posición actual.
2. En 012F–0158, salvo en la sala 15, compara la **X actual** con el centro de la cámara. Si la diferencia supera 100 resta 20 al destino. Si es menor que −100 suma 20. Exactamente a ±100 no lo modifica.
3. En 015D–01A5, si el destino rebasa un borde lo sitúa diez píxeles hacia dentro en X o cinco en Y. Una coordenada justo en el límite queda intacta.
4. En 01A5 ordena caminar, en 01AC espera al actor y en 01B0 vuelve a 0107. Los sorteos siguientes cambian el destino sin volver a elegir el origen.

## Cadencia y límites de la adaptación

SC45 no incluye `delay` ni un número fijo de `breakHere`. La duración depende del desplazamiento. En la referencia local, `o5_wait` de `motor/engines/scumm/script_v5.cpp` vuelve a la misma instrucción y cede mientras el actor se mueve. SC1 0760 configura `VAR_TIMER_NEXT = 6`. La aproximación a 30 Hz es un ciclo cada tres pasos. El cambio temporal a 12 de SC44 ocurre tras pasar la cámara al actor 10 de la sala 4, fuera del encuadre del río.

`SeaBirds` en `game/cinematics/cumbre.hpp` elige el origen y el primer objetivo al entrar y luego avanza a velocidad (1,1) cada tres pasos. Utiliza la secuencia compartida de la isla y aproxima el centro de cámara a partir del protagonista y los límites del fondo. Una tirada que coincide con la posición actual se repite en el mismo ciclo. El listado por sí solo no demuestra una pausa de duración fija en ese caso ni una coincidencia exacta de las secuencias aleatorias con la partida original.

## Verificación

Desde la raíz, `python -B research/aves.py` requiere los listados y la copia en `MONKEY`. Revisa las llamadas directas, recorre las ramas de entrada y salida, contrasta los bytes de las llamadas y los alias, extrae las constantes de cada rectángulo y comprueba el movimiento, la espera y las pistas del traje. Los desplazamientos de la adaptación se prueban aparte en `checkSeaBirds` de `tests/isla.cpp`.
