# Duelos del camino y de Carla

## Movimiento

SC 71 de LF 88 asigna el punto y pasa su signo a SC 97. Durante el intercambio, VAR_TIMER_NEXT vale 10. Se usa una duración de cinco pasos del motor a 30 Hz por fotograma y una pausa final de 15 pasos para delay(30). El ajuste temporal exacto sigue pendiente de comparación en DOS.

* SC 98 combina dos acciones por traje. En un punto normal ambos caminan con la acción 2 y superponen sus espadas. SC 85 desplaza a los dos actores ocho píxeles tras el primer ciclo y otros ocho tras el cuarto, según el signo del punto.
* SC 1 de LF 10 inicia Var 279 en 3. SC 97, 007C–0114, añade esa cantidad de intercambios si es mayor que uno y la reduce hasta uno. Cada intercambio adicional puede invertir los papeles. Después se ejecuta la variante 7 con el ganador como atacante.
* El punto decisivo solo usa la variante 8 y no desplaza a los actores. El atacante conserva las acciones 6 y 16 y el perdedor 7 y 13. Cada paso de SC 98 solicita un sonido de 38 a 41.
* El contador se anota tras las derrotas, separado por dos puntos, cuando ya ha bajado a 2 o 1. Los registros anteriores sin sufijo se leen con el valor inicial 3 porque no contienen el número de puntos disputados.

## Diálogo y cierre

SC 72 y 86 eligen los textos que SC 82 y 83 depositan en las cadenas 24 y 25. El motor consulta directamente las tablas editables de game/duelos.json. Desde la raíz del proyecto, ejecutar `python research/contrastar_duelos.py` contrasta el orden y texto con los guiones originales de investigación. El juego y su compilación prescinden de esos archivos.

La respuesta 20 de SC 76 repite el ataque sin puntuar. SC 112 detiene los guiones de elección y libera la cadena 29. En el motor las elecciones son temporales. Contest impide elegir una vez resuelto el duelo, commit registra el resultado una vez y Encounter vuelve al mapa. Un encuentro nuevo sustituye al anterior. Queda determinar qué respuesta admite la frase 33 de Carla.
