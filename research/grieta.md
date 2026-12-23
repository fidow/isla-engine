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

## Alcance

En el mapa sur el motor separa las zonas terrestres 0 a 8 y las acuáticas 9 a 17. Para los desplazamientos de un píxel por paso, [MapGrid](../engine/navigation/grid.hpp) busca una ruta corta dentro de la máscara transitable. No reproduce necesariamente el recorrido exacto del intérprete antiguo.

Las cuerdas se recogen por separado en la charca (LF 40, OC 582, 0052) y el fuerte (LF 80, OC 842, 0044). Los accesos de depuración preparan ambas cuerdas y respetan las que ya se han colocado. El cronómetro compara las ocho ramas de escalada. Las paletas se han cotejado hasta el puerto VGA, sin captura de monitor.
