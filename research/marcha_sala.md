# Marcha en la sala 33

[Marcha con la velocidad de cada zona del muelle](fidelidad/mirador.md#29-y-199--seguimiento-texto-y-desplazamiento).

La [sonda](marcha_sala.py) carga las zonas BX de la copia local y el traje 1. Usa la rutina DD5D para las dos tablas de escala SA, proporciona las tablas al actor y ejecuta la orden BD0C y el avance B81C–B83D. El [comparador C++](../tests/marcha_sala.cpp) usa directamente la sala y el traje del archivo generado `recursos.hpp` y avanza el mismo [RoomWalk](../engine/animation/room_walk.hpp) que utiliza el juego.

Se toma un origen por zona y se camina hacia los otros doce en ambos sentidos. Se añaden ocho destinos por origen en torno a los bordes, los dos descensos y una salida del intervalo de la cámara este. En cada ciclo se comprueban X, Y, orientación, si el actor sigue andando y la secuencia de capas y celdas que dibuja. Los 263 recorridos suman 22.788 ciclos y 23.051 celdas.

| Origen | Destino solicitado | Llegada | Ciclos |
| --- | --- | --- | ---: |
| 9, 76 | 346, 133 | 346, 133 | 131 |
| 9, 76 | 307, 133 | 307, 133 | 124 |
| 566, 132 | 782, 130 | 782, 130 | 34 |

En diez recorridos hacia el este, calcular la escala a partir del polígono más cercano daba X 809 donde DOS alcanzaba 810 en Y 120. El motor actualiza la zona de la ruta antes de aplicar la escala del tramo siguiente, aunque ambos tramos avancen en el mismo ciclo. La prueba de costa verifica además que, tras saltar el capítulo, el primer descenso sigue en marcha después de 392 pasos de simulación y termina en el 393.

## Última zancada e interrupciones

En la ruta desde (566, 132) hasta (782, 130) se llega en el ciclo 33. Al girar hacia el fondo, DOS selecciona la celda 18 de la capa 0. La marcha sigue activa durante ese ciclo. En el 34 aparecen las celdas 4 y 5 en las capas 0 y 1. Antes de corregir la última zancada, el motor conservaba el índice anterior y mostraba la celda 19. La prueba nativa de costa reproduce el caso sin usar los archivos originales.

La opción `--desvio` recorre el muelle de (9, 76) a (990, 113) y a la inversa. En cada uno de los 456 ciclos anteriores a la llegada se restauran los registros y el segmento de datos de DOS. Se repite la meta, se señala la posición actual, se vuelve al origen o se elige uno de dos bordes. Para cada una de las 2.280 órdenes se ensayan los tres instantes del ciclo del motor. Son 6.840 casos y 627.891 ciclos de comparación tras el segundo clic.

La sonda avanza el dibujo DOS antes de guardar cada estado. Omitir ese paso deja congelado el índice de animación anterior a la orden. Tras la interrupción se comparan 634.731 selecciones de capa y celda. La orden nueva conserva la zancada si el actor ya está andando y mantiene la dirección. El giro reinicia el índice. Antes de aplicar esta regla, 1.260 casos discrepaban en la animación aunque coincidieran la posición y el fin del movimiento.

En la primera escalera, al caminar desde (9, 76) hacia el este y cambiar el destino a (48, 124) tras el primer ciclo, se mantiene la celda 7 al llegar a (11, 76). La prueba de costa incluye además dos pulsaciones anteriores al primer ciclo para comprobar que no se adelanta la animación.

## Píxeles y profundidad

La [sonda de píxeles](pixeles_muelle.py) ejecuta B8D1–B96F y las rutinas de dibujo que llama, incluida DDFC. A diferencia del ensayo de capas, conserva las escrituras VGA del traje. Usa las zonas BX, las tablas SA, la máscara BM descomprimida y el traje 1 del original. Omite el registro de rectángulos que necesitan refresco. La superficie de 320 × 144 se inicializa con 254, índice ausente en la paleta del traje. La comparación exige el mismo conjunto de coordenadas y el mismo índice en cada una.

Se suman dos cruces completos y doce recorridos cortos a los 263 anteriores. En 23.311 ciclos se comprobaron 5.559.257 píxeles visibles. Al repetir el dibujo en C++ sin máscara aparecen 1.307.327 píxeles adicionales repartidos en 13.273 ciclos. Este último recuento mide el efecto de la máscara en el motor.

En los primeros 265 recorridos la selección de la zona más cercana discrepaba en 472 ciclos, aunque los píxeles visibles coincidían. En las escaleras la zona decide si se consulta el plano 1. El motor usa ahora la zona de la ruta para calcular escala y profundidad. Los trayectos cortos también comprueban que pasar a reposo no cambia por sí solo la zona. Al ir de (787, 133) a (787, 131), por ejemplo, el destino pertenece a la zona 10 y DOS conserva la 9 al detenerse.

La cámara se centra en la franja del personaje, limitada a la sala, para comparar las dos superficies con el mismo origen. Se comprueba el dibujo del actor aislado con iluminación 11. La temporización de la cámara, la composición con otros personajes, los textos y la conversión final de color se estudian aparte.

## Reproducción

Compila el juego para Windows para generar los recursos. Desde la raíz, ejecuta estas órdenes en una consola de desarrollo de Visual Studio con Python y Unicorn disponibles.

```powershell
cl /bigobj /Ibuild/isla-windows-x64 /nologo /std:c++20 /utf-8 /EHsc /I. tests/marcha_sala.cpp /Fobuild/marcha_sala.obj /Febuild/marcha_sala.exe /link /STACK:4194304
python -B research/marcha_sala.py build/marcha_sala.exe
python -B research/marcha_sala.py build/marcha_sala.exe --desvio
python -B research/pixeles_muelle.py build/marcha_sala.exe
```

Solo la comparación requiere los archivos originales. La sonda de píxeles también utiliza Pillow para recortar las franjas de la máscara.
