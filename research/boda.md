# La boda en Mêlée

[Reloj, trajes de la calle, giros y recorrido del altar](fidelidad/finales.md#boda-vuelos-y-combate). La revisión distingue las comparaciones directas de las pruebas de juego y actualiza las estimaciones históricas de esta nota.

La ruta de la cuarta parte se implementa en game/cinematics/boda.hpp y los diálogos se editan en game/dialogues/boda.json. El código C++ no ejecuta guiones originales. Los sufijos hexadecimales de cada clave de diálogo remiten al desplazamiento en la copia de referencia.

## Muelle y calle baja, disco 2

- LF_0083/RO/OC_0862 y OC_0863, desde 0022. El bit 453 identifica esta visita. La izquierda redirige a la derecha y LS_0205 recuerda la dirección de la iglesia. El primer intento dispara LS_0204. La escena usa el traje 105 en (210,121), cuatro respuestas entre 00BF y 01BC, el traje 101 y la capa 966. En 03AC se desactiva la clase 6. El siguiente intento lleva a 458 en la sala 35.
- LF_0035/RO/EN, 00A8–00E6, sustituye a los habitantes por el actor 9 con traje 104. LS_0212 comprueba x menor de 299 e y mayor de 120. LS_0211 presenta seis grupos de respuestas. Las alternativas de la botella convergen en 0A70. LS_0213 retira al actor y activa el bit 455. OC_0459 y LS_0205 enlazan el arco con la sala 34 en (750,128).
- El motor usa las ubicaciones internas 135 y 134 para las visitas finales a las salas 35 y 34. Comparten mapas y gráficos con la primera visita. El sufijo WEDDING conserva ambos encuentros, la puerta y la salida de Elaine. Una partida antigua del muelle sin ese sufijo empieza con el primer encuentro pendiente.

La [medición del muelle](fuentes_muelle.py) fija la frase de la izquierda, LS 205 en 000D, en (130,50), con 138 unidades de lectura. La prueba nativa de boda comprueba 69 pasos, los 1.031 píxeles del rótulo y la redirección a 863. [La prueba en Chromium](../tests/boda.py) compara el texto y su borde en `debug-boda-izquierda.png` antes de continuar hacia la calle. El instante exacto de la frase durante la marcha queda fuera de esta medición.

## Calle alta e iglesia, disco 3

- LF_0034/RO/OC_0441, 0442, 0443, 0445 y 0446 reorientan a Guybrush hacia 447. OC_0447, 0050–005E, lleva a 819 de la sala 78 con la puerta abierta.
- LF_0078/RO/EN activa LS_0200 y, si tenemos 783, las capas 973 y 974 y LS_0201. Se usa una secuencia determinista para alternar las capas de las luces. LS_0201 coloca los trajes 32 y 11 y plantea cuatro objeciones. LS_0202 espera 600 unidades, representadas aquí por 303 pasos a 30 Hz. Tanto la espera como una respuesta terminan en la sala 45.
- LF_0045/RO/EN y LS_0200, 0000–08F3. Tras las cuatro primeras respuestas aparece Elaine con los trajes 109 y 77. Los bits 467–469 condicionan las preguntas posteriores. La pregunta sobre el vestido desencadena la animación del traje 11 y la salida. El tramo siguiente arranca en 08F5.
- LF_0010/SC_0001, disco 1, fija las variables 78 y 76 en 103 y 100 para la rama de audio elegida. Las partituras proceden de assets/music.

El [contraste de la iglesia](iglesia.py) vincula las cinco entradas equivocadas con sus frases y con la orden para dirigirse a 447. El callejón 441 en 0030 distingue «Esa» del «Eso» de 443 y 446. La prueba nativa de boda comprueba las cinco respuestas y el destino al ejecutar la interacción.

## Comprobaciones y límites

Los [recorridos nativos](../tests/debug.cpp) cubren las cuatro respuestas del muelle, varias rutas de la invitación, la espera en la ceremonia, las respuestas del altar y la carga. La [prueba Web](../tests/boda.py) compara recortes de las capturas con los fondos de las tres últimas salas. La [sonda de la cuarta parte](tiempos_final.py) compara los tiempos y recorridos de la iglesia y del altar. Las pruebas de pantalla no demuestran la coincidencia de todas las máscaras. Las animaciones de salida y la redirección al pulsar a la izquierda del muelle son aproximaciones.

## Balbuceo de LeChuck y preguntas a Elaine

**Discrepancia corregida y cubierta.** Faltaba el texto simultáneo y el motor obligaba a preguntar por la boda antes de poder señalar el vestido. En la copia VGA, LS 200 de la sala 45 lanza SC 32 en 0445. Ofrece desde el primer menú los verbos 120, 126 y 121 en X=0 e Y=145, 153 y 161. Salen en ese orden las preguntas por la fuga, la boda y el vestido. Las teclas 1, 2 y 3 se reasignan al retirar una de las preguntas opcionales.

**Medición directa.** 0573 ejecuta `print(9)` con cinco separadores de página. El guion carece de una orden de sonido en ese bucle. Con los bits 543 y 544 inicialmente a cero, 0569 marca el primer menú. LS 201 activa 544 al elegir un verbo y encadena SC 14, que llega a la réplica de Guybrush en 00F7. El bucle se interrumpe y 0564 evita repetirlo al volver de una pregunta.

La [sonda del altar](balbuceo.py) empieza por la selección de fuente. La primera versión de la sonda imponía la 1 al actor 9 y daba por válido un texto sin borde. SC 1 en 005B selecciona la 2. LS 201 de la iglesia llama a SC 17(5) en 00F1. Su tramo 00C7–0151 selecciona la 1 para los verbos 120 a 128 y restaura la 2, que se conserva al volver de SC 17(1). El campo de fuente propia en 3DB4 de los actores 1, 9 y 10 queda a cero tras sus órdenes de inicialización. Sus tintas son 15, 11 y 13.

El motor dibuja ahora los diálogos con la fuente 2 y contorno negro. El sacerdote usa (159,40) en la iglesia y (160,20) en el altar. La tabla muestra cinco páginas de la iglesia y ocho del altar a la velocidad inicial. Se mide el contador con los espacios que el ajuste de línea sustituye por saltos ya descontados. Cada cantidad de píxeles comprende la tinta y el borde, contrastados también con la máscara escrita por la copia VGA.

| Orden | Tinta | Centro y fila superior | Pasos por página | Píxeles por página |
|---|---:|---|---|---|
| Iglesia, 004A, sacerdote | 2 | (159,40) | 93, 36, 99, 87 | 1647, 166, 1888, 1529 |
| Iglesia, 0231, sacerdote | 2 | (159,40) | 66 | 991 |
| 030D, Guybrush | 15 | (110,52) | 51 | 614 |
| 0327, LeChuck | 11 | (178,52) | 51 | 614 |
| 033A, sacerdote | 2 | (160,20) | 51 | 644 |
| 0355, LeChuck | 11 | (178,52) | 48 | 537 |
| 0367, Elaine | 13 | (220,44) | 66, 135, 69 | 989, 2917, 1040 |
| 03EA, Elaine | 13 | (220,44) | 132 | 2822 |

En 0573 LeChuck está en (178,132) y su frase se centra en (178,52). El código 5E ocupa un glifo. El contador al llegar a cero deja un ciclo sin texto tras la última página.

| Pasos a 30 Hz desde la apertura | 0 | 39 | 81 | 120 | 159 | 195 | 231 | 234 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Texto | …cómo… | …quién… | …pero… | …qué… | …yo… | …em… | Silencio | …cómo… |
| Píxeles de tinta 11 | 107 | 123 | 101 | 89 | 67 | 71 | 0 | 107 |
| Píxeles de borde | 170 | 203 | 161 | 144 | 114 | 110 | 0 | 170 |

Con los [requisitos de la cuarta parte](fidelidad/finales.md), ejecutar `python -B research/balbuceo.py build/debug-prueba.exe`. Coinciden las duraciones de las 21 muestras y los 18.135 píxeles de texto y contorno. Para las trece primeras se despachan las órdenes de texto por separado y se avanza a la siguiente al leer el contador. Para 0573 se ejecuta el planificador completo del bucle. La sonda omite asignar el nombre de Guybrush, dibujar la boca y seleccionar la pantalla. Comprueba los verbos y las condiciones de las cinco rutas hasta 06DF, sin dibujar los botones ni ejecutar el giro y las réplicas posteriores. Las esperas entre intervenciones, los tiempos de esas réplicas y el cuadro VGA completo quedan fuera de esta comparación.

**Pruebas del motor.** `prueba_debug --balbuceo` entra por la ceremonia, deja transcurrir el diálogo o lo salta y prueba las secuencias 3, 12, 22, 111 y 211. Comprueba la interrupción con ratón o teclado, un clic fuera de la opción, la tecla 4, la botella seleccionada o sin seleccionar y la llegada al siguiente diálogo. La prueba Web guarda `build/debug-boda-gobernadora.png`, `build/debug-boda-balbuceo.png` y `build/debug-boda-sin-balbuceo.png` para comprobar los cambios de texto sin perder el menú y la retirada del texto tras elegir.

## Continuación del altar

En el disco 3, LF_0045/RO/LS_0200 vuelve a abrir el diálogo en 08F5. Hay cinco respuestas entre 0907 y 0A65. El menú de 0BC7 consulta seis bits, del 461 al 466, para retirar las respuestas usadas. La escritura está en 0E2D. Hay otros dos grupos de respuestas en 0E70 y 1125. Las animaciones posteriores usan los trajes 101, 95 y 103. En 1598 se inicia SC_0130.

SC_0130 pertenece a LF_0078 del mismo disco. Carga la sala 85 en 0005 y llama a SC_0131 para las trayectorias por los puntos (179,19) y (260,73). En 00ED carga la sala 59. El [desenlace](../game/cinematics/desenlace.hpp) gestiona estas visitas de la cuarta parte.

## El espectro de la calle

OC 783 de la sala 75 comparte identificador entre la raíz y la botella. Una vez transformada, 0073 describe el líquido y 00DA–00E1 invierte la orden para ejecutar Usar 116 con 783. El objeto 907 pertenece al combate posterior. OC 116 en la sala 35, 0030–0041, deriva a LS 213 si recibe 783 o a LS 211 en los demás casos. El punto de interacción es (299,128). LS 212 exige x menor de 299 e y mayor de 120, por lo que llegar justo al punto permite usar la botella sin contestar al invitado.

LS 211 mueve a Guybrush a (309,128) tras 0366 y de vuelta a (299,128) después de 0382. LS 213 usa el traje 101. Contando el primer paso como 1, las poses 6, 7, 8, 9, 10, 8 y 11 comienzan en 1, 34, 52, 76, 88, 133 y 151. El invitado usa la pose 6 del traje 104 del paso 106 al 132. Desaparece en 133 y la frase empieza en 169. Cada espera de 30 unidades ocupa 18 pasos. D80A y DAA6 confirmaron las capas de ambos trajes.
