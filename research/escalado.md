# Escalado de los trajes

La sonda de [escalado](escalado.py) usa la edición española descomprimida en memoria. Desde la raíz, ejecuta `python -B research/escalado.py build/isla-windows-x64/Release/prueba_escalado.exe` después de la compilación nativa. El ensayo requiere los originales, Unicorn, Capstone y Pillow. La prueba `escalado` de CTest funciona sin archivos DOS y usa solo la celda sintética.

## Posición y muestreo

B8D1 calcula la coordenada horizontal del personaje en pantalla descontando la cámara. DB27–DB45 selecciona el reflejo si la orientación es 0 y el bit alto de CO+7 está desactivado. Los trajes 47 y 107 mantienen su orientación. DDFC–DE47 aplica los [desplazamientos entre capas](postes.md#desplazamientos-entre-capas).

La tabla de DS:1052 tiene 256 entradas. En la mitad superior, el umbral es el índice relativo con sus ocho bits en orden inverso. En la inferior, la entrada cero vale 255 y las demás recorren los índices 191–128, 223–192, 239–224, 247–240, 251–248, 253–252 y 254 antes de invertir los bits. El motor calcula la tabla al compilar.

DE7B–E028 mide la distancia del origen de la celda al pie. La fase inicial es 128 menos la distancia absoluta de cada eje, salvo en horizontal con reflejo, donde se suma. Se cuentan tantas entradas como unidades de distancia y se conservan las que tienen umbral estrictamente menor que la escala. El signo del desplazamiento se aplica al resultado. Con escala 255 se usa la distancia completa. La primera columna reflejada empieza en el pie menos el desplazamiento horizontal.

En 14860 el dibujante sin máscara recorre la imagen por columnas. Omite las filas cuyo umbral no pasa la prueba. En horizontal pinta la columna actual antes de decidir si avanza. Pueden coincidir varias columnas en un destino. Los píxeles transparentes conservan el color previo. La máscara se consulta en el destino. El editor replica esta secuencia en `rasterPose`.

## Alcance del cotejo

Se omite el registro de rectángulos modificados en E4C6. Se mantienen la selección de la rutina de dibujo, la descompresión por columnas y las escrituras sobre la superficie de 320 × 144. Las firmas FNV incorporan posición y color de cada píxel no nulo y la escala. Se inicializa el fondo en cero. Durante el cotejo del traje 36 se representa el negro opaco de la paleta con el valor 256 para distinguirlo del fondo vacío.

- La celda sintética de 10 × 11 se sitúa a ambos lados del origen, en las dos orientaciones, con y sin una máscara diagonal. Se barren los 255 tamaños en cada caso.
- El modo opcional `--polea` dibuja las diez celdas del traje 36 por separado, con escalas 40, 50, 119, 160, 237 y 255. La sonda obtiene los colores de CO y el motor de los recursos editables.
- El barrido de F7 se contrasta con el editor mediante `tests/editor_fondo.py --cxx` y `tests/prueba_fondo.cpp`. La prueba de cámara del laberinto compara cada fotograma compuesto.

## Recorte y máscaras

DDFC calcula el ancho visible por umbrales y descarta las celdas que quedan fuera. Cuando el dibujo avanza hacia la derecha y empieza en X negativa, DDA8 consume tantas columnas de origen como indica el desplazamiento. El dibujo se reanuda en cero con la fase inicial de escala. En sentido inverso, si X supera 320 se saltan X − 320 columnas y se empieza en 319. Si no se saltan columnas al comienzo, se descuenta del total el exceso del extremo opuesto.

En el caso reflejado que empieza exactamente en 320, la dirección lineal de la primera columna coincide con el inicio de la fila siguiente. El motor y el editor limitan esta escritura a filas válidas de un lienzo de 320 píxeles.

E221–E2E2 selecciona el dibujo según escala, plano (7708, tabla 6F28) y texto (6F58). La rutina 14699 combina mediante OR la máscara del texto y la del plano elegido. La sonda coloca el texto en 50006h y los planos a 5.760 y 11.520 bytes de esa base. El primer plano totalmente opaco permite detectar si se usa por error al seleccionar el segundo. En C++ se pinta después un glifo negro para comparar el resultado visible.

Se añaden 1.600 casos sintéticos con 20 orígenes, diez escalas, dos sentidos, dos opciones de plano y texto activado o desactivado. El traje 36 se prueba en siete posiciones, con 120 dibujos interiores y 720 junto a los bordes. La comparación de capas individuales no acredita una escena completa. Queda medir la iluminación y el desplazamiento de la cámara en DOS.
