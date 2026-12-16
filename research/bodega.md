# Bodega del barco, sala 8

Referencias de la edición VGA española en los [listados indexados](cobertura.csv). Las posiciones se expresan en coordenadas del juego.

| Bloque | Evidencia | Implementación |
| --- | --- | --- |
| LS 200 | 0000, 0053 y 00A6 dibujan las parejas 99/102, 100/103 y 101/104. Hay una cesión por pareja y un salto al principio en 00F9. | `Supplies::draw` alterna las dos series en (248,88) y (64,112). |
| LS 200 | Para tarjeta 3, los resultados 1, 2 y 3 seleccionan respectivamente los sonidos 65, 63 y 64. | `Supplies::stepHold` usa un generador independiente para el ambiente. |
| OC 95 | Verbo por defecto 9 en 004D, recoger en 0053 y descripción con el nombre actual en 005C. | La cuerda pasa al inventario. La imagen 95 reemplaza el suelo a partir de (200,120). |
| OC 98 | Abrir en 002C, Mirar en 003D y verbo por defecto 9 en 0026. | Barriles vacíos en el extremo derecho. |
| OC 106 | Abrir en 0021 y Mirar en 0045. | Baúles oxidados delante de la escalera. |
| OC 108 | Abrir en 0039, Cerrar en 004F y Mirar en 008E, con una espera entre las dos frases. | Respuestas del vino en la página de inventario del barco. |

Los cuadros se mantienen durante dos pasos del motor siguiendo la convención del fuego de la cocina. Falta comparar la cadencia con la edición original. La semilla y el contador son ambientales y no se serializan. Las interacciones con el vino no consumen el objeto. Queda analizar el reenvío del verbo Usar en 0032. Las nuevas correspondencias son parciales.

La incorporación de seis imágenes con dos planos aumenta de 532 a 538 las imágenes de objetos distintas compiladas y de 536 a 548 los planos asociados.

## Cuerda y condición de entrada

En la versión 0.61.16, OC 95 conserva una correspondencia parcial. La zona de 32 × 24 usa el punto de llegada (214,143). La descripción de «Mirar» toma el nombre de `holdRopeName` y lo inserta en `holdRopeLook` del diálogo del camarote. Falta la rama «Usar» de 0070 y los cambios de nombre posteriores. La imagen añade dos planos de oclusión.

El bloque EN arranca LS 200 en 0034 y espera en 0037. En 0038 el listado salta al final si el bit 321 está a cero. La única escritura explícita encontrada en los listados es la de 003D, dentro de esa misma rama. No se ha supuesto que el comentario se produzca en la primera visita. Queda contrastar la inicialización de esa marca en la edición de referencia.
