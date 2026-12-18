# Marcha en la sala 33

La [sonda](marcha_sala.py) carga las zonas BX de la copia local y el traje 1. Usa la rutina DD5D para las dos tablas de escala SA, proporciona las tablas al actor y ejecuta la orden BD0C y el avance B81C–B83D. El [comparador C++](../tests/marcha_sala.cpp) recibe las zonas y las rutas de [0033.json](../game/rooms/0033.json) y avanza el mismo [RoomWalk](../engine/animation/room_walk.hpp) que utiliza el juego.

Se toma un origen por zona y se camina hacia los otros doce en ambos sentidos. Se añaden los dos descensos y una salida del intervalo de la cámara este. En cada ciclo se comprueban X, Y, orientación y si el actor sigue andando. Los 159 recorridos suman 14.034 ciclos.

| Origen | Destino solicitado | Llegada | Ciclos |
| --- | --- | --- | ---: |
| 9, 76 | 346, 133 | 346, 133 | 131 |
| 9, 76 | 307, 133 | 307, 133 | 124 |
| 566, 132 | 782, 130 | 782, 130 | 34 |

En diez recorridos hacia el este, calcular la escala a partir del polígono más cercano daba X 809 donde DOS alcanzaba 810 en Y 120. El motor actualiza la zona de la ruta antes de aplicar la escala del tramo siguiente, aunque ambos tramos avancen en el mismo ciclo. La prueba de costa verifica además que, tras saltar el capítulo, el primer descenso sigue en marcha después de 392 pasos de simulación y termina en el 393.

## Reproducción

Desde la raíz, en una consola de desarrollo de Visual Studio con Python y Unicorn disponibles

```powershell
cl /nologo /std:c++20 /utf-8 /EHsc /I. tests/marcha_sala.cpp /Fobuild/marcha_sala.obj /Febuild/marcha_sala.exe
python -B research/marcha_sala.py build/marcha_sala.exe
```

Solo la comparación requiere los archivos originales. Las órdenes de la sonda parten de la orientación frontal y se completan sin interrupciones. El contraste no mide los fotogramas del traje, la simultaneidad de los guiones ni el tiempo real de presentación en DOS.
