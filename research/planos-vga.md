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

Los objetos 356, 357, 358 y 377 de la sala 28, y el 842 de la sala 80, terminan con el control hexadecimal 82 en la última columna. Ese control indica dos filas repetidas pero el byte de valor queda fuera de la longitud declarada. En `assets/object-masks` se conservan las filas de cada uno como texto de ceros y unos. Los dos últimos grupos de ocho píxeles de la derecha se marcan con signos de interrogación. El análisis estricto mantiene esos huecos. La reconstrucción experimental se guarda por separado en PNG.

## Escritura de columnas y continuidad en disco (0.61.2)

REA identificó la imagen descomprimida por SHA-256 `fffaeb90c2d36379f3303fa478532f70956adfcd1955b58db54c93f3d0ceeea5`. El proveedor no admitió la lectura de la imagen plana. Los desplazamientos siguientes se contrastaron directamente con Capstone en modo x86 de 16 bits. Son desplazamientos hexadecimales de archivo.

En 033B8 la búsqueda recibe 057Fh, correspondiente a la cadena OI en 19D2F. La rutina lee el identificador a partir del byte 6 del bloque. En 0337D calcula una diferencia de punteros, suma ocho bytes de cabecera y guarda el desplazamiento de imagen en la tabla 423Ch. Al dibujar, 04B8D convierte la fila y la altura a píxeles. En 04BA1–04BDB se suma el desplazamiento de la imagen a la base del recurso de sala. 04BDE llama a 04566. La ruta observada usa el bloque dentro de la sala. No se observa una copia individual de cada imagen en este recorrido.

En 04566 la rutina obtiene la tira de color. Desde 046CF recorre los planos, lee en 0470A el desplazamiento de la columna y calcula en 0473D el destino por fila, plano y columna. La llamada de 04760 apunta a 0F55:4B98, desplazamiento 140E8. La rutina carga el alto en filas, usa 80h para distinguir la repetición y 7Fh para la longitud. En 1410D lee un único valor para una repetición. En 1410E escribe ese valor directamente. En 1411A copia el byte literal. Ambas ramas avanzan 39 bytes adicionales al incremento de un byte, para un total de 40 bytes por fila de pantalla. No hay mezcla con el valor anterior en esas escrituras.

El control final 82h pide un byte que ya queda fuera del objeto. Si los bloques están contiguos en la memoria del juego como en el disco decodificado, el siguiente byte ocupa las dos últimas filas de la columna derecha. El desplazamiento es decimal desde el inicio del disco y el valor está en hexadecimal.

| Sala | Objeto | Disco | Desplazamiento | Valor |
| --- | --- | --- | --- | --- |
| 28 | 356 | 02 | 75407 | AA |
| 28 | 357 | 02 | 76857 | A0 |
| 28 | 358 | 02 | 78297 | 91 |
| 28 | 377 | 02 | 89530 | 08 |
| 80 | 842 | 08 | 459694 | C8 |

`python research/mascaras_objetos.py` revisa los fragmentos de código, localiza cada bloque completo una sola vez en la copia aportada y contrasta dos formas de completar los 80 píxeles. Con `--extract` crea solo los PNG ausentes. La comprobación siguiente resuelve la duda sobre la continuidad en memoria.

## Los 80 píxeles de los cinco objetos

**Comparado y coincidente.** Con la copia local, Unicorn y Pillow, ejecutar desde la raíz `python -B -X utf8 research/planos_dos.py`. La [sonda](planos_dos.py) usa [el cargador de sala](seleccion_dos.py) de la edición VGA. Ejecuta 3256 sobre cada bloque RO completo, confirma las 606 direcciones de imágenes OI y recorre las columnas con 046CF y 140E8. La comparación usa los bits escritos en memoria de vídeo emulada.

| Dato | Medida |
| --- | ---: |
| Planos de fondo | 63 |
| Planos de objetos | 598 |
| Columnas de ocho píxeles | 6.283 |
| Bits idénticos | 5.051.840 |
| Último byte de 356, 357, 358, 377 y 842, en decimal | 170, 160, 145, 8, 200 |

En los cinco casos, la rutina toma el byte siguiente a la imagen y lo repite en las dos últimas filas de la columna. Los diez bytes coinciden con los PNG del proyecto. Esta medida comprueba el contenido de los planos. El orden de actores y la elección del plano durante el juego son comprobaciones separadas.

## Uso en el juego

[Comparación de las 6.283 columnas, verificación de vínculos y 126 recortes de escenas](fidelidad/planos.md).

`tools/recursos.py` enlaza los planos de sala en el orden de `masks`. `Screen::draw` elige uno por profundidad y aplica la cámara al consultar el bit. `tests/debug.cpp` pinta filas opacas en los seis mapas con dos planos y contrasta las doce huellas de la silueta obtenida. También verifica la profundidad cero sin oclusión. Las huellas del dibujo se calculan con un byte 0 o 1 por píxel.

La prueba `python -B -X utf8 tests/mascaras_objetos.py` cuenta los planos enlazados en la compilación, incluidos los objetos que comparten imágenes. El número de planos archivados también incluye imágenes que la partida no dibuja.

### Referencia para la composición del laberinto

De los planos locales completos, 179 contienen al menos un bit activo, repartidos entre 175 imágenes. En la sala 39, los 146 emplazamientos de las piezas originales tienen máscara de objeto. La base sola contiene 13.758 bits activos. Al colocar las máscaras locales de cada pareja se modifican entre 4.219 y 28.048 píxeles respecto a la base. Para estas treinta composiciones concretas, reemplazar el rectángulo completo y unir los bits activos dan el mismo resultado. Esto no demuestra qué operación utiliza el ejecutable ni que ambas sirvan en otras salas.

`python research/planos_laberinto.py --check` comprueba [las treinta huellas](planos-laberinto.json) a partir de las posiciones originales de LS200 y LS201. La prueba nativa usa esas composiciones desde 0.61.1. No proceden de una captura de la partida.
