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
