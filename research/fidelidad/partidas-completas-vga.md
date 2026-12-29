# Partidas completas con la copia local

## Método

El [piloto](../partida_completa_vga.py) arranca una copia temporal de los discos. Seguir la [preparación de la referencia](partidas-vga.md). En el directorio raíz ejecutar

```powershell
python -B -X utf8 research/partida_completa_vga.py --ruta herman --orden MCO --recargas --estados --salida build/partidas/H-MCO-recargas
python -B -X utf8 research/partida_completa_vga.py --ruta tripulacion --orden CMO --estados --salida build/partidas/T-CMO-continua
```

Las rutas recorren el [arranque](../ruta_vga_inicio.py), [pueblo y duelos](../ruta_vga_pueblo.py), [tesoro](../ruta_vga_tesoro.py), [mansión](../ruta_vga_otis.py), [reclutamiento](../ruta_vga_tripulacion.py), [astillero](../ruta_vga_stan.py), [travesía](../ruta_vga_mar.py), [isla](../ruta_vga_isla.py) y [desenlace](../ruta_vga_final.py). Herman hace primero esgrima y la tripulación busca primero el tesoro. C, M y O corresponden a Carla, Meathook y Otis. El orden ha de incluir las tres letras exactamente una vez.

`original.json` registra las huellas de los discos y el núcleo, los mandos, la frecuencia, las visitas a salas, los puntos de control y las recargas. `eventos.jsonl` recoge los cambios de sala, cámara, control, posición, generador aleatorio, inventario visible, órdenes y mensajes en el reloj de vídeo y el de muestras de audio. Los puntos guardan capturas. Con `--estados` se conservan también el segmento de datos y el estado de ejecución local. El piloto juega desde el arranque en todas las variantes. Si falla o se detiene por `--hasta`, el campo `completa` queda a falso. Los estados de ejecución sirven para investigar un incidente fuera de la partida medida.

## Primera serie

| Final | Orden | Cargas | Cuadro de créditos | Puntos | Entradas | Cambios de sala e inicio |
|---|---|---:|---:|---:|---:|---:|
| Herman | COM | 0 | 692526 | 264 | 1532 | 341 |
| Herman | MCO | 3 | 673470 | 270 | 1527 | 333 |
| Tripulación | CMO | 0 | 655967 | 262 | 1449 | 325 |
| Tripulación | MOC | 0 | 670673 | 261 | 1460 | 325 |
| Tripulación | OMC | 3 | 669477 | 265 | 1517 | 327 |

El recuento empieza al arrancar. Incluye tiempos de lectura y espera del piloto. Las duraciones y los encuentros fortuitos varían. La verificación del final comprueba la escena de salida y la llegada al último cartel de SC 127. Estas cifras miden la copia original. El cierre de cada pareja exige comprobar por separado el recorrido y el estado de Isla.

## Prueba de carga

El [menú de guardado](../guardado_vga.py) recibe F5 y las órdenes del jugador en el mapa de Mêlée una vez reunida la tripulación, en la aldea al obtener la cabeza y en el acantilado. Antes de cargar se camina para verificar que la restauración tiene efecto. X antes, después de caminar y tras cargar en la primera serie con recargas.

| Lugar | Herman MCO | Bytes | Tripulación OMC | Bytes |
|---|---|---:|---|---:|
| Mapa | 77 → 57 → 77 | 22486 | 72 → 107 → 72 | 22446 |
| Aldea | 405 → 288 → 405 | 25574 | 405 → 288 → 405 | 25550 |
| Acantilado | 110 → 120 → 110 | 25576 | 110 → 120 → 110 | 25544 |

Las seis restauraciones recuperaron la ubicación, la escena física, la cámara, la ficha del personaje, el inventario visible y el control. La primera serie conserva el inventario completo y el saldo en los segmentos de datos. En las siguientes se leen además al guardar y volver. El comparador conserva los cambios del reloj, las ranuras y el azar. La igualdad de los campos anteriores deja por comprobar la continuidad exacta de todos los guiones en marcha.

## Cruce de las dos trazas

[Primera serie de doce parejas con Isla 1.3.10](parejas-1.3.10.csv). Incluye los dos desenlaces, los seis órdenes de incorporación y 21 usos de F5. Se comprobaron las huellas RGB de 3.179 capturas originales. La segunda ejecución de las entradas de cada partida de Isla produjo el mismo archivo byte a byte.

El [comparador](../parejas_vga.py) identifica una ruta por el desenlace, el orden real de incorporación y las cargas. Lee los bits 89, 88 y 76 y verifica el personaje que aparece en el último regreso a la isla. Contrasta los sucesivos estados previos a las acciones seleccionadas. Al reclutar primero a Otis, Isla va del muelle a la taberna sin volver al mapa. En esas rutas se omite la marca intermedia del mapa y se mantiene el control de las tres incorporaciones. Las conversaciones a pantalla completa se asocian a su retrato. Las salas virtuales de la vuelta y las fases 24, 28 y 31 del desenlace se traducen a la vista correspondiente. Se conservan en columnas distintas la sala de lógica, el retrato, la fase y la correspondencia física.

| Medida | Coincidencias en 1.566 marcas |
|---|---:|
| Vista o sala correspondiente | 1.566 |
| Doblones | 1.566 |
| Miembros reclutados | 1.566 |
| Inventario completo con repeticiones y orden | 1.310 |
| Sala, X, Y, dirección y cámara a la vez | 932 |

Se conserva cada diferencia, incluidos los desvíos de tiempo desde la llegada al muelle. Las órdenes y las esperas entre dos marcas pueden variar. El reloj relativo y la semilla acumulada no permiten por sí solos atribuir una diferencia a un guion concreto. Los estados de azar de los dos pilotos ya difieren en el muelle. Las 256 diferencias de inventario se repiten en varios puntos. Por ejemplo, cambian las jarras que quedan después de abrir la cerradura y la identificación de la cerveza en el astillero. Para separar una elección distinta de un fallo se repite la acción con el mismo inventario previo.

En una de las 21 recargas se leyó un cambio en el primer byte del cursor entre la lectura de la carga y la captura siguiente del mismo refresco. El campo `cursor_inestable` lo registra. Se conservan y comparan ambas lecturas de F5, el desplazamiento de control y la mochila en las capturas adyacentes. La columna `capturas_verificadas` mide la integridad del archivo RGB de la copia. La igualdad visual de una pareja se mide aparte con el [comparador de imágenes](comparacion-vga.md). Ninguna de las doce parejas se da por cerrada con estos recuentos.

Para repetir una pareja con el binario de [recorrido](../recorrido_vga.md) de la versión elegida, generar la referencia como se describe arriba y ejecutar

```powershell
python -B -X utf8 research/recorrido_vga.py build/registro/traza.exe --ruta herman --orden MCO --medir
python -B -X utf8 research/parejas_vga.py build/recorrido-vga build/parejas build/partidas/H-MCO-recargas --reproducir build/registro/traza.exe --exigir sala equipo doblones
```

Al pasar varias carpetas de referencia se genera un resumen conjunto, un JSON de diferencias y un CSV detallado por pareja. La opción `--matriz` exige las 24 combinaciones. Si se usa `--sin-imagenes`, la salida indica que faltó el control de integridad de las capturas.

## Cola de las luciérnagas

La partida de [pueblo](../../tests/pueblo.cpp) alcanzó la sala 212 con el personaje en (154,84) y ambas luces apagadas, sin espera y con el arranque terminado. [El lector](../../game/rooms/luciernagas.hpp) rechazó ese guardado. En la fase apagada, al igual que en la brillante, la rutina de proximidad espera sin encender si el personaje se mantiene a 40 píxeles o menos. La [regresión de carga](../../tests/isla.cpp) usa los dos recorridos observados y exige conservar los campos al restaurar, permanecer apagadas junto al personaje y reanudar la secuencia a 41 píxeles. Es una corrección interna. Aún se contrasta el estado con la referencia.
