# Seguimiento horizontal de un actor

[Cámara, superposiciones y barridos en las calles](fidelidad/mirador.md#29-y-199--seguimiento-texto-y-desplazamiento).

El [motor](../engine/graphics/camera.hpp) usa esta rutina en el callejón (32, 344 píxeles) y en el claro del tesoro (64, 496 píxeles). Los puntos de entrada de los objetos 433 y 727 están en X 38 y 119. El borde izquierdo parte de cero. Las dos salas admiten respectivamente cuatro y veintitrés encuadres alineados a ocho píxeles.

## Evidencia

En la imagen descomprimida, 0981 inicializa los límites 10 y 30. La rutina 865E selecciona el modo 2 y el actor a seguir. Las pruebas usan el actor 1 en la misma sala, sin avance rápido ni guion opcional de cámara. En 15C6 se compara su columna en pantalla con ambos límites inclusivos. El intervalo de reposo abarca X 80 a 247. Al salir se activa 728C. Desde 1649 la cámara sigue el valor de X del actor, limitado por 7752 y 7754. En 16A2 se desactiva el seguimiento al coincidir la franja del actor con la del centro. Si un borde impide centrar al actor, el seguimiento puede quedar activo aunque el fondo esté quieto.

La sonda arranca cada caso con el objetivo anterior en el centro visible. Para cada encuadre se barren todas las coordenadas horizontales de la sala, con el seguimiento activo e inactivo. El resultado compara la posición y el indicador de seguimiento tras ejecutar 1570. Se comprueba también que el motor no repita el movimiento en los dos pasos siguientes. Son 2.752 casos en el callejón y 22.816 en el tesoro.

En LS 200 de la sala 64 se ejecuta la orden 12 en 0048, 008A, 0189 y 01EE. Alterna los centros 160 y 336. Cada barrido completo ocupa 22 ciclos con 3 pasos por ciclo y una observación final de la salida de espera. Se comparan las cuatro series con el motor, aplicando el [ritmo normal](laberinto.md#reloj-de-la-cámara). Al saltar una secuencia desde una posición intermedia solo se recorren las franjas restantes.

## Muelle

La sala 33 tiene 1.008 píxeles de ancho y 87 posiciones posibles de cámara. Al volver del embarcadero, LS 201 limita el centro a 160 mientras X esté entre 160 y 308 en la entrada oeste. En la entrada este permite centros de 712 a 848 mientras X esté entre 566 y 726. Al salir del intervalo se recuperan los límites generales incluso si el protagonista vuelve a pasar por la misma zona.

La sonda ejecuta LS 201 desde ambos extremos hasta su primera cesión y repite el ciclo siguiente para las 1.008 posiciones posibles de Guybrush. Sustituye la instrucción final de parada por una cesión que permita observar el resultado. Con los límites obtenidos se ejecuta 1570–16FE para ambos estados de seguimiento, las 87 posiciones generales, la única del oeste y las 18 del este. Las 213.696 comparaciones del borde, el seguimiento y la liberación del límite coinciden con el motor.

## Reproducción

Desde la raíz, en una consola de desarrollo de Visual Studio con Python y Unicorn disponibles, se puede ejecutar la comparación sin SDL.

```powershell
cl /nologo /std:c++20 /utf-8 /EHsc /I. tests/seguimiento.cpp /Fobuild/seguimiento.obj /Febuild/seguimiento.exe
python -B research/camara_actor.py build/seguimiento.exe
python -B research/camara_actor.py --anchas build/seguimiento.exe
python -B research/camara_texto.py build/seguimiento.exe
python -B research/camara_actor.py --muelle build/isla-windows-x64/Release/prueba_costa.exe
```

La sonda necesita el original local. La prueba C++ y el juego son independientes de él. El contraste mide decisiones de encuadre y barridos desde los extremos. No reproduce toda la caminata de DOS ni acredita la sincronización de los diálogos de la excavación. Otras salas emplean todavía reglas específicas.

## Salas anchas

La opción `--anchas` toma las medidas HD de los discos y examina las 26 salas de más de 320 píxeles. Con límites completos coinciden 1.508.928 estados del actor, el borde y la activación del seguimiento. Las restricciones locales y las panorámicas dirigidas requieren pruebas aparte. El [informe de medición](fidelidad/comercio.md) incluye la comprobación específica de la sala 37 al ceder el control.

## Texto durante el seguimiento

En el bucle principal, 04B3 llama a 1570 para mover la cámara. En 04BD se llama a A2CC. La página puede empezar si el centro actual (21DC) y el objetivo (3950) pertenecen a la misma franja de ocho píxeles y el centro coincide con el del ciclo anterior (30D2). Al alcanzar la última franja hay que esperar al siguiente ciclo. Si la sala impide seguir avanzando, la cámara puede estar quieta aunque 728C siga activo.

Cuando cambia el centro, 04442 comprueba si hay tinta (6F58). Si la hay, A5CC cancela el mensaje, pone a cero el reloj (5978) y limpia la máscara. Una página que aún espera su primer dibujo conserva la oportunidad de empezar con su duración completa.

La [sonda](camara_texto.py) recorre las anchuras de las salas 32, 33 y 64, desde todas las franjas iniciales hacia los extremos y ambos lados de los umbrales de seguimiento. Ejecuta 1570, la entrada a A2CC y la decisión de 4442 con y sin tinta, omitiendo la restauración de un rectángulo real. Los 10.852 ciclos coinciden con la cámara C++ para esos recorridos de objetivo fijo. El [ensayo del muelle](../tests/pueblo.cpp) comprueba por separado la retirada de la primera página, la espera de la segunda y la reanudación tras guardar.

El resultado se aplica al seguimiento ordinario. Las panorámicas dirigidas y las secuencias con su propio sistema de mensajes requieren contrastes específicos.
