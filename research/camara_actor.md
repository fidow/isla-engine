# Seguimiento horizontal de un actor

El [motor](../engine/graphics/camera.hpp) usa esta rutina en el callejón (32, 344 píxeles) y en el claro del tesoro (64, 496 píxeles). Los puntos de entrada de los objetos 433 y 727 están en X 38 y 119. El borde izquierdo parte de cero. Las dos salas admiten respectivamente cuatro y veintitrés encuadres alineados a ocho píxeles.

## Evidencia

En la imagen descomprimida, 0981 inicializa los límites 10 y 30. La rutina 865E selecciona el modo 2 y el actor a seguir. Las pruebas usan el actor 1 en la misma sala, sin avance rápido ni guion opcional de cámara. En 15C6 se compara su columna en pantalla con ambos límites inclusivos. El intervalo de reposo abarca X 80 a 247. Al salir se activa 728C. Desde 1649 la cámara sigue el valor de X del actor, limitado por 7752 y 7754. En 16A2 se desactiva el seguimiento al coincidir la franja del actor con la del centro. Si un borde impide centrar al actor, el seguimiento puede quedar activo aunque el fondo esté quieto.

La sonda arranca cada caso con el objetivo anterior en el centro visible. Para cada encuadre se barren todas las coordenadas horizontales de la sala, con el seguimiento activo e inactivo. El resultado compara la posición y el indicador de seguimiento tras ejecutar 1570. Se comprueba también que el motor no repita el movimiento en los dos pasos siguientes. Son 2.752 casos en el callejón y 22.816 en el tesoro.

En LS 200 de la sala 64 se ejecuta la orden 12 en 0048, 008A, 0189 y 01EE. Alterna los centros 160 y 336. Cada barrido completo ocupa 22 ciclos con 3 pasos por ciclo y una observación final de la salida de espera. Se comparan las cuatro series con el motor, aplicando el [ritmo normal](laberinto.md#reloj-de-la-cámara). Al saltar una secuencia desde una posición intermedia solo se recorren las franjas restantes.

## Reproducción

Desde la raíz, en una consola de desarrollo de Visual Studio con Python y Unicorn disponibles, se puede ejecutar la comparación sin SDL.

```powershell
cl /nologo /std:c++20 /utf-8 /EHsc /I. tests/seguimiento.cpp /Fobuild/seguimiento.obj /Febuild/seguimiento.exe
python -B research/camara_actor.py build/seguimiento.exe
```

La sonda necesita el original local. La prueba C++ y el juego son independientes de él. El contraste mide decisiones de encuadre y barridos desde los extremos. No reproduce toda la caminata de DOS ni acredita la sincronización de los diálogos de la excavación. Otras salas emplean todavía reglas específicas.
