# La boda en Mêlée

[Reloj, trajes de la calle, giros y recorrido del altar](fidelidad/finales.md#boda-vuelos-y-combate). La revisión distingue las comparaciones directas de las pruebas de juego y actualiza las estimaciones históricas de esta nota.

La ruta de la cuarta parte se implementa en game/cinematics/boda.hpp y los diálogos se editan en game/dialogues/boda.json. El código C++ no ejecuta guiones originales. Los sufijos hexadecimales de cada clave de diálogo remiten al desplazamiento en la copia de referencia.

## Muelle y calle baja, disco 2

- LF_0083/RO/OC_0862 y OC_0863, desde 0022. El bit 453 identifica esta visita. La izquierda redirige a la derecha y LS_0205 recuerda la dirección de la iglesia. El primer intento dispara LS_0204. La escena usa el traje 105 en (210,121), cuatro respuestas entre 00BF y 01BC, el traje 101 y la capa 966. En 03AC se desactiva la clase 6. El siguiente intento lleva a 458 en la sala 35.
- LF_0035/RO/EN, 00A8–00E6, sustituye a los habitantes por el actor 9 con traje 104. LS_0212 comprueba x menor de 299 e y mayor de 120. LS_0211 presenta seis grupos de respuestas. Las alternativas de la botella convergen en 0A70. LS_0213 retira al actor y activa el bit 455. OC_0459 y LS_0205 enlazan el arco con la sala 34 en (750,128).
- El motor usa las ubicaciones internas 135 y 134 para las visitas finales a las salas 35 y 34. Comparten mapas y gráficos con la primera visita. El sufijo WEDDING conserva ambos encuentros, la puerta y la salida de Elaine. Una partida antigua del muelle sin ese sufijo empieza con el primer encuentro pendiente.

## Calle alta e iglesia, disco 3

- LF_0034/RO/OC_0441, 0442, 0443, 0445 y 0446 reorientan a Guybrush hacia 447. OC_0447, 0050–005E, lleva a 819 de la sala 78 con la puerta abierta.
- LF_0078/RO/EN activa LS_0200 y, si tenemos 783, las capas 973 y 974 y LS_0201. Se usa una secuencia determinista para alternar las capas de las luces. LS_0201 coloca los trajes 32 y 11 y plantea cuatro objeciones. LS_0202 espera 600 unidades, representadas aquí por 303 pasos a 30 Hz. Tanto la espera como una respuesta terminan en la sala 45.
- LF_0045/RO/EN y LS_0200, 0000–08F3. Tras las cuatro primeras respuestas aparece Elaine con los trajes 109 y 77. Los bits 467–469 condicionan las preguntas posteriores. La pregunta sobre el vestido desencadena la animación del traje 11 y la salida. El tramo siguiente arranca en 08F5.
- LF_0010/SC_0001, disco 1, fija las variables 78 y 76 en 103 y 100 para la rama de audio elegida. Las partituras proceden de assets/music.

## Comprobaciones y límites

tests/debug.cpp recorre las cuatro respuestas del muelle, varias rutas de la invitación, la espera en la ceremonia, las respuestas del altar y la carga. tests/boda.py compara recortes de las capturas web con los fondos de las tres últimas salas. La [sonda de la cuarta parte](tiempos_final.py) compara los tiempos y recorridos de la iglesia y del altar. Las pruebas de pantalla no demuestran la coincidencia de todas las máscaras. No se reproduce el balbuceo concurrente de LeChuck de 0573. Las animaciones de salida y la redirección al pulsar a la izquierda del muelle son aproximaciones.

## Continuación por implementar

En el disco 3, LF_0045/RO/LS_0200 vuelve a abrir el diálogo en 08F5. Hay cinco respuestas entre 0907 y 0A65. El motor deberá admitir más de cuatro opciones en esta escena sin cortar las líneas que ocupan dos filas. El menú de 0BC7 consulta seis bits, del 461 al 466, para retirar las respuestas usadas. La escritura está en 0E2D. Hay otros dos grupos de respuestas en 0E70 y 1125. Las animaciones posteriores usan los trajes 101, 95 y 103. En 1598 se inicia SC_0130.

SC_0130 pertenece a LF_0078 del mismo disco. Carga la sala 85 en 0005 y llama a SC_0131 para las trayectorias por los puntos (179,19) y (260,73). En 00ED carga la sala 59. Ambas salas ya tienen variantes jugables anteriores. La entrada de la cuarta parte debe conservar su estado propio.

Al ampliar este tramo conviene reanudar las partidas de 0.46 de la sala 45 con el indicador revealed activo justo en la pregunta de 08F5.

## El espectro de la calle

OC 783 de la sala 75 comparte identificador entre la raíz y la botella. Una vez transformada, 0073 describe el líquido y 00DA–00E1 invierte la orden para ejecutar Usar 116 con 783. El objeto 907 pertenece al combate posterior. OC 116 en la sala 35, 0030–0041, deriva a LS 213 si recibe 783 o a LS 211 en los demás casos. El punto de interacción es (299,128). LS 212 exige x menor de 299 e y mayor de 120, por lo que llegar justo al punto permite usar la botella sin contestar al invitado.

LS 211 mueve a Guybrush a (309,128) tras 0366 y de vuelta a (299,128) después de 0382. LS 213 usa el traje 101. Contando el primer paso como 1, las poses 6, 7, 8, 9, 10, 8 y 11 comienzan en 1, 34, 52, 76, 88, 133 y 151. El invitado usa la pose 6 del traje 104 del paso 106 al 132. Desaparece en 133 y la frase empieza en 169. Cada espera de 30 unidades ocupa 18 pasos. D80A y DAA6 confirmaron las capas de ambos trajes.
