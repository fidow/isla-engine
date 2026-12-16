# Comparación de gráficos VGA y planos de oclusión

La referencia de 0.61.0 son los bloques BM y OI y las paletas PA.rgb extraídos de la copia aportada en `src/salas`. [Inventario y huellas](planos-vga.json). Esto comprueba la conversión de datos. No permite concluir que la composición de una escena o la posición de un actor coincidan con el juego original.

| Recurso | Resultado |
| --- | --- |
| Fondos BM | 81 PNG coinciden en dimensiones e índices. Las salas 88 y 94 tienen altura cero y carecen de imagen. |
| Objetos OI | 606 PNG coinciden en dimensiones e índices. Otros 333 registros contienen solo la cabecera. |
| Paletas de sala | 83 tablas de colores coinciden con PA.rgb. El motor usa el JSON de cada sala. |
| Máscaras BM | 63 planos coinciden bit a bit. Hay seis salas con dos planos. |
| Máscaras OI | 593 planos completos verificados y cinco parciales. |

En total se comparan 6.083.904 índices de color y 5.043.904 bits de planos completos. De los 656 planos completos, 415 están vacíos. Un plano vacío se conserva porque permite que un actor quede visible donde otro plano lo ocultaría.

## Procedimiento

`research/planos_vga.py` lee la geometría del bloque HD o de la cabecera OC. Vuelve a decodificar cada tira con un lector de bits independiente de `graficos.py`. El modo 1 contiene bytes directos. Los modos 14 a 18 recorren columnas y los modos 24 a 28 recorren filas. La última cifra determina el número de bits para un color literal. Los cambios relativos mantienen o invierten el sentido. El programa compara los índices sin pasar por RGB para distinguir colores duplicados de una paleta.

Después del bloque de color, cada plano comienza con su longitud y una tabla de desplazamientos de 16 bits. Cada columna de ocho píxeles contiene secuencias de filas repetidas o literales. Un desplazamiento cero deja la columna vacía. Las huellas de las máscaras corresponden a los bytes desempaquetados por filas, con ocho píxeles por byte. Una huella nula identifica un plano parcial.

Desde la raíz se puede repetir la comparación sin alterar recursos.

```sh
python -X utf8 tests/planos_vga.py
python -X utf8 research/planos_vga.py --check
```

Para recuperar archivos de máscara de objeto ausentes, `python -X utf8 research/planos_vga.py --extract` crea solo los que faltan y actualiza el informe. Si hay una edición diferente informa del primer píxel distinto. La comparación no forma parte del proceso de compilación.

## Datos incompletos

Los objetos 356, 357, 358 y 377 de la sala 28, y el 842 de la sala 80, terminan con el control hexadecimal 82 en la última columna. Ese control indica dos filas repetidas pero el byte de valor queda fuera de la longitud declarada. En `assets/object-masks` se conservan las filas de cada uno como texto de ceros y unos. Los dos últimos grupos de ocho píxeles de la derecha se marcan con signos de interrogación. No se lee el bloque siguiente para completar el valor.

## Uso en el juego

`tools/recursos.py` enlaza los planos de sala en el orden de `masks`. `Screen::draw` elige uno por profundidad y aplica la cámara al consultar el bit. `tests/debug.cpp` pinta filas opacas en los seis mapas con dos planos y contrasta las doce huellas de la silueta obtenida. También verifica la profundidad cero sin oclusión. Las huellas del dibujo se calculan con un byte 0 o 1 por píxel.

Los 598 planos locales de objetos se han extraído para futuras composiciones. Falta integrar los cambios de máscara al aparecer o desaparecer una capa y verificar las excepciones de los trajes y las cinemáticas.

### Referencia para la composición del laberinto

De los planos locales completos, 179 contienen al menos un bit activo, repartidos entre 175 imágenes. En la sala 39, los 146 emplazamientos de las piezas originales tienen máscara de objeto. La base sola contiene 13.758 bits activos. Al colocar las máscaras locales de cada pareja se modifican entre 4.219 y 28.048 píxeles respecto a la base. Para estas treinta composiciones concretas, reemplazar el rectángulo completo y unir los bits activos dan el mismo resultado. Esto no demuestra qué operación utiliza el ejecutable ni que ambas sirvan en otras salas.

`python research/planos_laberinto.py --check` comprueba [las treinta huellas](planos-laberinto.json) a partir de las posiciones originales de LS200 y LS201. Son referencias para probar el motor cuando se incorporen las máscaras de las piezas. No proceden de una captura de la partida.
