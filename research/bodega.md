# Bodega del barco, sala 8

Referencias de la edición VGA española en los [listados indexados](cobertura.csv). Las posiciones se expresan en coordenadas del juego.

| Bloque | Evidencia | Implementación |
| --- | --- | --- |
| LS 200 | 0000, 0053 y 00A6 dibujan las parejas 99/102, 100/103 y 101/104. Hay una cesión por pareja y un salto al principio en 00F9. | `Supplies::draw` alterna las dos series en (248,88) y (64,112). |
| LS 200 | Para tarjeta 3, los resultados 1, 2 y 3 seleccionan respectivamente los sonidos 65, 63 y 64. | `Supplies::stepHold` usa un generador independiente para el ambiente. |
| OC 98 | Abrir en 002C, Mirar en 003D y verbo por defecto 9 en 0026. | Barriles vacíos en el extremo derecho. |
| OC 106 | Abrir en 0021 y Mirar en 0045. | Baúles oxidados delante de la escalera. |
| OC 108 | Abrir en 0039, Cerrar en 004F y Mirar en 008E, con una espera entre las dos frases. | Respuestas del vino en la página de inventario del barco. |

Los cuadros se mantienen durante dos pasos del motor siguiendo la convención del fuego de la cocina. Falta comparar la cadencia con la edición original. La semilla y el contador son ambientales y no se serializan. Las interacciones con el vino no consumen el objeto. Queda analizar el reenvío del verbo Usar en 0032. Las nuevas correspondencias son parciales.

La incorporación de seis imágenes con dos planos aumenta de 532 a 538 las imágenes de objetos distintas compiladas y de 536 a 548 los planos asociados.
