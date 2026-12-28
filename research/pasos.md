# Marcha en línea recta

[Marcha del tendero y pausas del seguimiento](fidelidad/cierre-comercio.md#r143) · [seguimiento del mono con un objetivo en movimiento](fidelidad/cierre-isla.md#r200).

[La sonda](pasos.py) ejecuta fragmentos de la imagen DOS descomprimida en memoria. Solo la prueba de investigación usa Unicorn y la copia original. El motor calcula cada paso en [stride.hpp](../engine/navigation/stride.hpp).

## Evidencia

Las direcciones son desplazamientos en la imagen con DS en 197B0h. Los campos de cada actor se almacenan en vectores paralelos.

| Código | Operación |
| --- | --- |
| 0AA9–0AB4 | Inicializa los máximos horizontal y vertical a 8 y 2 en 4FC0 y 4FFC. |
| 8295–82E5 | Parte de la posición del actor de destino, suma o resta la distancia según el lado y ajusta la posición mediante CAE2 y las zonas BX. |
| C0BE–C223 | Calcula la velocidad por eje en formato 16.16. Conserva origen y destino, guarda velocidades en 3198 y 31CC y pone a cero los restos en 3200 y 321A. |
| C22E–C260 | Carga las velocidades del actor seleccionado en 2E92. |
| C34B–C578 | Para un tramo dentro de la misma zona, lee la escala, actualiza coordenadas en 3D1A y 3D8E y guarda los restos. |

El cálculo sustituye las diferencias nulas por uno antes de dividir. Proyecta el máximo vertical en el eje horizontal. Si la parte entera de la velocidad horizontal rebasa su límite, proyecta en sentido inverso. En cada ciclo descarta los ocho bits bajos de cada velocidad **antes** de multiplicar por la escala. Suma el resto anterior y la posición en punto fijo. Divide hacia cero, conserva los 16 bits bajos y limita cada eje por la distancia recorrida desde el origen. Esta combinación importa al atravesar X 0.

## Sala 83

Los tres segmentos BX indican escala 255. La sonda obtiene los siguientes destinos de la rutina de aproximación al protagonista en (143,121).

| Actor | X inicial | Separación | Destino |
| --- | ---: | ---: | --- |
| Stan | 168 | 15 | 158,121 |
| Stan | 120 | 15 | 128,121 |
| Otis | 345 | 25 | 168,121 |
| Carla | −25 | 25 | 118,121 |
| Meathook | −25 | 50 | 93,121 |

LS 200 en 05B1 salta a 05F3 en la ejecución normal. Solo al interrumpir la escena se coloca a Otis en 169 y se fuerza la pose 8 del casco. El traje 49 termina la secuencia de la pose 7 en el mismo fotograma 16 que muestra la pose 8.

## Reproducción

```powershell
python -B research/pasos.py build/isla-windows-x64/Release/prueba_pueblo.exe
python -B research/zarpar.py
```

La primera prueba contrasta las velocidades, posiciones y restos de los nueve tramos del muelle y 744 casos adicionales con cuatro escalas y tres combinaciones de velocidad. Las diferencias de coordenadas cubren ambos sentidos, ejes inmóviles y diagonales. Se comprueban 6.693 actualizaciones. La sonda aísla el integrador con una escala fija por tramo. Omite las decisiones de giro, la transición entre zonas y el arranque de animaciones. Tampoco mide el intervalo real entre dos cuadros del juego completo.

## Cruces y giros del muelle

La [segunda sonda](marcha.py) usa las tres zonas y la tabla de rutas de BX en la sala 83. Ejecuta la orden desde BD0C, luego la actualización completa de los actores B81C–B83D hasta que desaparecen las marcas de marcha. Usa el actor 1 en una sala sin otros personajes y sin cargar trajes. Incluye los nueve trayectos del embarque y cuatro controles con las cuatro orientaciones iniciales. Se cotejan X, Y, orientación y número de ciclos con el código de [WalkCycle](../engine/animation/walk.hpp).

- En 009F de LS 200, Stan recibe las clases 150 y 148. La sonda ejecuta 9A58–9AA9 con ambos valores y comprueba la máscara 28h. BD68 prueba el bit 20h y deja el campo de zona en 255. En este caso, el recorrido de X 80 a 120 tiene seis actualizaciones y pasa por X 103.
- Con las zonas normales, el mismo trayecto pasa por 87, 95, 107, 115 y 120. En la tercera actualización DOS llega a 100 y reinicia el cálculo hacia 120. La primera posición visible del nuevo tramo es 107. Carla empieza en Y 120 y alcanza X 100 un ciclo antes de subir a Y 121.
- C26D–C2E2 elige dirección vertical cuando el valor absoluto de la velocidad vertical multiplicado por tres supera al de la horizontal. CA34–CA4A consulta una tabla de cuatro por cuatro en DS:0FE2. Para invertir el sentido horizontal, el personaje mira primero al frente. El desplazamiento continúa durante el giro.

```powershell
python -B research/marcha.py build/isla-windows-x64/Release/prueba_pueblo.exe
```

La comparación abarca 52 marchas y 876 ciclos. El muelle no tiene pendientes ni escalas variables. Las direcciones verticales se deducen de la tabla y quedan fuera de esas rutas. La prueba tampoco coteja los fotogramas de los trajes.

## Capas durante la marcha

[capas_marcha.py](capas_marcha.py) repite las 52 marchas con los trajes originales de Guybrush (1), Meathook (2), Otis (13), Stan (21) y Carla (25). Los casos de control adicionales usan el traje 1 o 13. El ensayo prepara la tabla de recursos en DS:5278, inicializa el traje y el reposo por D80A y llama a DAA6 después de cada actualización de los actores. El punto de observación DE47 recoge la capa en DS:3247 y la referencia de celda en DS:555C antes de escribir en vídeo. La extracción de vestuario relaciona esa referencia con el índice del atlas editable.

En la vuelta de Stan desde X 80 se dibuja la celda 18 de frente. Después, ya mirando a la derecha, aparecen las celdas 12, 13, 14 y 15. En X 120 aparece el reposo con las capas 0, 2, 3, 4 y 6. La pista 5 recibe una secuencia nueva, pero sigue en pausa. Antes se confundía una pausa con el borrado de la capa. La prueba compara el orden y los índices de las celdas visibles en el punto de dibujo, además de la posición y la orientación. No compara los píxeles finales ni ejecuta los diálogos simultáneos de LS 200.

```powershell
python -B research/capas_marcha.py build/isla-windows-x64/Release/prueba_pueblo.exe
```

## Conversación durante la marcha

[habla_muelle.py](habla_muelle.py) ejecuta las acciones 4 y 5 con la orientación actual en D80A. La primera activa la conversación y la segunda la termina. Las intercala en las 52 marchas anteriores antes de empezar o entre la actualización de posición y la llamada a DAA6. Las cinco programaciones comienzan en los ciclos 0, 1, 2, 3 y 0. Las dos últimas solicitan el fin de frase en los ciclos 5 y 3 respectivamente si el trayecto dura lo suficiente.

En C2FA–C320 el controlador tiene en cuenta la última acción de animación registrada en DS:7672 por D8EF. Cuando llega a una frontera sin la marca de marcha activa, puede reiniciar el dibujo aunque la orientación no cambie. La comparación sin diálogo no ejercitaba esta rama.

Al volver desde X 80 para entregar el manual, Stan gira y sigue andando mientras las capas de conversación están en pausa. Si la frase sigue activa al llegar a X 120, se ven las celdas 0, 35, 41, 44 y 5 en las capas 0, 2, 3, 4 y 6. La capa 5 permanece oculta. La prueba de pueblo verifica también esta situación dentro de la escena y el cambio al cerrar el mensaje.

```powershell
python -B research/habla_muelle.py build/isla-windows-x64/Release/prueba_pueblo.exe
```

El ensayo compara las posiciones, orientaciones y celdas visibles ante órdenes concretas. Los instantes de esas órdenes son entradas del ensayo. La prueba no mide la duración real de cada frase en DOS.
