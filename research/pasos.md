# Marcha en línea recta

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
