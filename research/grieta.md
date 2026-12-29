# La grieta y los remos

Véanse las [mediciones y limitaciones de esta revisión](fidelidad/isla.md#grieta-presa-y-óptica).

Los bloques proceden de las salas de archivo 2, 18 y 20 del [inventario de guiones](cobertura.csv). La lógica reconstruida se encuentra en [grieta.hpp](../game/puzzles/grieta.hpp) y [playa.hpp](../game/cinematics/playa.hpp).

## Recorrido

| Origen | Regla | Prueba |
|---|---|---|
| Sala 2, OC 32 | Se guardan las dos coordenadas antes de entrar en la grieta. El punto de llegada se proyecta en el borde transitable. | El personaje sale al punto que ocupaba al entrar. |
| Sala 18, EN y LS 200 | El traje 79 se muestra a escalas 255, 140 y 95. Las zonas 0 a 4 forman el borde. La zona 5 representa la cornisa y la 6, el fondo. | Se guarda en la cornisa y en el fondo. La carga comprueba que las cuerdas necesarias siguen colocadas. |
| Sala 18, OC 161, 256, 257 y LS 202 | El árbol sugiere la rama. Las cuerdas 582 y 842 son intercambiables. Al usar una de ellas se reproduce la pose 6 durante 69 pasos. Aparece la cuerda y se mantiene la pose 7 otros 51 pasos. | La prueba nativa coloca primero la segunda cuerda. El navegador lo hace en el orden contrario. |
| Sala 18, LS 201 y 203 | El suelo y las acciones sobre objetos activan el cambio de nivel. Para bajar se usan las poses 8, 9 y 10 durante 15, 54 y 21 pasos. Para subir se usan 8, 11 y 10 durante 15, 51 y 21 pasos. | Pedir los remos sin haber colocado las cuerdas no concede el objeto. Tras colocarlas se pueden recoger y salir por la jungla. |
| Sala 18, OC 253 y 252 | El objeto 253 solo se recoge en el fondo. Al recogerlo se aplica la imagen que cubre los remos del fondo original. | El navegador guarda al recogerlos, reinicia y carga antes de salir. |
| Sala 20, LS 200 y sala 2, EN y OC 26–27 | Los remos pasan a la barca. Se cambia al traje 4 y se parte de (156, 168). Para desembarcar se vuelve a (148, 98) de la playa. | Se guarda y carga en el agua. La vuelta conserva la barca equipada. |

## Entrada, órdenes y salida de LF 18

En LF 2, OC 32 guarda las coordenadas del protagonista en las variables 140 y 141 antes de cambiar de sala. En 002C lo coloca en (11,143), la posición de llegada de OC 252. En LF 18, EN en 0010–002F asigna traje 79 y velocidad (8,2), prepara el actor 11 sin traje y arranca LS 200 con la zona de paso del protagonista. Los guiones locales 201 y 203 pasan a gestionar los verbos y las órdenes.

EN 0034–0046 exige modo de vídeo 4 y bit 562 a cero. Primero activa el bit, cede una vez y después dice «¿Qué hay abajo, en la grieta?». Los listados no contienen otra referencia directa a ese bit. Visitar la grieta en otro modo deja pendiente la frase. En F8, **Grieta (modo 4)** permite probar esta condición. `crackFirst` contiene la frase y `visited` conserva la marca. Esta opción reproduce la condición de entrada sin cambiar el modo gráfico del juego.

LS 200 empieza dando valor 18 a las zonas 0–6. Aplica 128 a las zonas de los otros dos niveles. Al entrar por el borde bloquea 5 y 6. En la cornisa bloquea 0–4 y 6. En el fondo bloquea 0–5.

* LS 201 en 0000–005A deriva a SC 4 los verbos distintos de Ir a, los eventos ajenos a la vista de juego y los clics sobre objetos. Para caminar por el suelo obtiene la zona de destino con el actor 11, tras habilitar temporalmente las siete zonas. En 0093 restablece las restricciones del nivel de origen mediante LS 200.
* LS 203 en 0002–0035 elige el objeto de la escena, incluido el segundo si el primero pertenece al inventario. Asigna el borde a 252 y 256, la cornisa a 257 y el fondo a 253, 73, 74, 114 y 115. Si el destinatario no pertenece a la escena, pasa directamente a SC 2.
* El tramo de LS 201 entre 0099 y 0215 coincide byte a byte con LS 203 entre 00B2 y 022E. Al bajar, comprueba los objetos 254 y 255 y sitúa al protagonista en (127,89) o (146,63). Al subir desde el fondo pasa por 259 y reaparece en 255. Desde la cornisa pasa por 258 y reaparece en 254. LS 201 termina caminando al punto pulsado. LS 203 ejecuta SC 2 con los argumentos originales y espera a que termine.

OC 252 en 001E–0038 exige una zona de paso de 0 a 4 para regresar al punto de LF 2 almacenado en 140 y 141. **EX solo restablece el valor 18 de la zona 0 y los guiones normales de verbos y órdenes, 4 y 2.** En el motor propio, `floorMap` separa las restricciones por nivel. `CrackPuzzle::step` limpia la selección de cuerda y el destino al salir, y `Landing` borra la orden pendiente y vuelve a Ir a. La limpieza de esos campos es una decisión del motor propio.

`python -B research/grieta.py` coteja EN, EX, el texto de `playa.json`, las zonas de LS 200, los dos recorridos de LS 201 y LS 203 y los enlaces de OC 32 y OC 252 con los discos de la copia local. El control es estático y no certifica que un paso del motor dure lo mismo que una cesión del intérprete.

## Camino a la grieta en el mapa sur

**Corregido y comparado.** Al pulsar OC 32 en LF 2, Isla iba siempre al punto de aproximación del objeto. Con la posición de F8 (149,136), un clic en (148,100) hacía un rodeo por (89,75) y dejaba el regreso en (151,98) tras 34 pasos. En el directorio 0O, 32 tiene la clase 10. En la rama de clase 138 de SC 33 se ordena caminar hasta el punto pulsado. El guion SC 114 fija velocidad (4,4). [Landing](../game/cinematics/playa.hpp) usa [RoomWalk](../engine/animation/room_walk.hpp) en ese trayecto y entrega las coordenadas reales a `CrackPuzzle`.

| Clic en el mapa | Posición que guarda OC 32 | Ciclos de marcha | Pasos hasta entrar en LF 18 |
|---|---|---:|---:|
| (148,100) | (144,100) | 9 | 30 |
| (130,102) | (130,102) | 9 | 30 |
| (158,92) | (158,92) | 37 | 114 |

Para repetirlo, ejecutar `python -B research/ruta_grieta.py build/isla-windows-x64/Release/prueba_isla.exe` con los datos locales y el binario de [isla.cpp](../tests/isla.cpp). [La sonda](ruta_grieta.py) carga la sala y los objetos de los discos, comprueba el bloque BX y ejecuta la selección 4980 en los 48 × 24 puntos. Se fija al actor en (149,136), zona 8, mirando al frente. Tras preparar el objeto seleccionado se enlazan EN 00F3–0106, la orden de velocidad, SC 33 en 0033–0046 y las lecturas de OC 32 en 001E–0027. Se ejecuta B81C entre consultas de `WaitForActor`.

Coinciden los 1.152 clics, las posiciones en 28.099 ciclos y los 682 destinos distintos. El cambio de sala añade un ciclo por orden. La [captura de la partida](auditoria_litoral.py) separa el último movimiento y la carga de LF 18 en los tres clics de la tabla. En los ciclos anteriores a la llegada también se compara la orientación. Al pasar a LF 18 la prueba usa la posición de regreso porque la orientación ya es la de entrada a la nueva sala. La copia se ejecuta por tramos enlazados. Quedan fuera el tiempo de carga de LF 18, la prioridad de un clic que también alcance al mono y las entradas desde otros puntos. Ahora el motor también utiliza la marcha por zonas en barca.

**Pruebas del motor.** El modo `--camino-grieta` guarda en la grieta, carga y vuelve a pie al punto de entrada en cada caso. La prueba sin argumentos comprueba además la repetición del clic durante la marcha, la cancelación al señalar el suelo y el bloqueo del guardado en marcha. Los dos recorridos de [partida completa](../tests/recorrido.cpp) entraron por OC 32, recuperaron los remos y continuaron hasta ambos finales.

## Alcance

El motor separa las zonas terrestres 0 a 8 y las acuáticas 9 a 17 del mapa sur. [MapGrid](../engine/navigation/grid.hpp) sigue disponible para otras rutas. El contraste anterior corresponde al viaje a pie hacia OC 32.

Las cuerdas se recogen por separado en la charca (LF 40, OC 582, 0052) y el fuerte (LF 80, OC 842, 0044). Los accesos de depuración preparan ambas cuerdas y respetan las que ya se han colocado. El cronómetro compara las ocho ramas de escalada. Las paletas se han cotejado hasta el puerto VGA, sin captura de monitor.
