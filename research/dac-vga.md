# Salida VGA de la edición española

[Captura de memoria de vídeo y contraste de los fondos](fidelidad/mirador.md#33--fondos-color-e-iluminación).

Ejecuta `python research/dac_vga.py` con la copia local de investigación y sus dependencias Capstone y Unicorn. El ensayo usa la imagen descomprimida por `analizar.py`, sin arrancar el juego. Intercepta las instrucciones de entrada y salida en memoria. El editor y el motor funcionan con los recursos del proyecto sin acceder a estos discos ni al ejecutable.

## Selección del adaptador

En 0F230–0F289 el programa consulta dos códigos de adaptador. Al inyectar 3, 4 y 5 como primer código, con el segundo y la selección forzada a cero, se observan respectivamente 14, 19 y 19 en DS:768B. En 0F0F6–0F0FD se copia el byte a la variable 49, en DS:7792. La otra copia se encuentra en 00A40. Por tanto, el código de detección 4 y el valor 4 que comprueban los guiones son conceptos distintos. Estos ensayos no demuestran que se active esa rama de los guiones al iniciar el juego en VGA.

## Datos escritos en la tarjeta

Los ocho discos contienen 83 bloques PA de 768 bytes de color, precedidos de cabecera y longitud. Todos coinciden con los JSON. La rama 13h de 0F407 usa el desplazamiento de PA. El ensayo prepara la dirección y el contador de 256 entradas en el marco de pila, y ejecuta desde 0F448 hasta 0F506. El bucle selecciona un índice por el puerto 03C8 y escribe tres componentes en 03C9. Cada componente se desplaza dos veces a la derecha. Se comprobaron las 21.248 entradas, incluidas las de las salas sin fondo.

En 0F322 se inicializan las tablas de índices solicitados (36B2) y aplicados (5D38). Con el bit 1 del indicador 2098 marcado, el bucle de 0F4B6 solo escribe las diferencias, en orden de destino. Se simula el retrazado vertical devolviendo 8 al leer 03DA. Como estímulo de prueba se inyectan las sustituciones de las salas físicas de `game/colores_modo4.json`. Se observaron 188 actualizaciones y ninguna al repetir la misma tabla. Esta inyección prueba la ruta de escritura incremental independientemente de los guiones que pudieran solicitarla.

## Vista previa

El [editor de colores](../editor/README.md#colores-de-sala) expresa el nivel de salida de 0 a 63 como `round(n × 255 / 63)`. Por ejemplo, 171 pasa a 42 y se representa por 170. De los 63.744 componentes, 43.100 cambian al efectuar esta conversión. La expansión a ocho bits es una decisión de presentación. No se midieron el monitor, la gamma ni los tiempos de retrazado.

`python tests/editor_colores_web.py` recorre las paletas en Chromium con una rampa de 256 índices. Para 0088 y 0094 se crean imágenes temporales porque solo hay paleta. La prueba comprueba también que las sustituciones se aplican antes de convertir la salida y que la vista no modifica los datos guardados.
