# Del altar a los créditos

El código de game/cinematics/desenlace.hpp utiliza recursos generados desde los PNG y JSON del proyecto. Las claves de game/dialogues/desenlace.json conservan los desplazamientos de cada texto. No se consulta el ejecutable ni se ejecutan los guiones originales durante la partida.

## Conversación y cambio de escena

- Disco 3, LF_0045/RO/LS_0200, 08F5–0B14. Las cinco opciones visibles corresponden, por orden, a 120, 124, 122, 123 y 121. Los índices visibles no se pueden usar directamente como códigos internos.
- 0B14–0E34 alterna tres contestaciones. Los bits 461 a 466 retiran réplicas y el contador local limita las rondas. En C++ el contador se obtiene del número de bits activos. Las ramas 0E37 y 10EF conservan las respuestas a las preguntas por la boda y el motivo para dejar vivir a Guybrush.
- 12F7–1482 usa el traje 101. La salida común hasta 1598 utiliza los trajes 95 y 103 y termina en SC_0130.
- LF_0078/SC_0130, 0005–00ED. Se pierde el objeto 783. SC_0131 escala los personajes en dos mitades de cada vuelo y SC_0144 muestra restos en paralelo. Se usan las coordenadas de 872 y 870 y los puntos intermedios (179,19) y (260,73). Las trayectorias y la selección de poses son aproximadas.

## Astillero

- SC_0130, 014F–0504. Cámara en x=280. Trajes 117 y 118, objetos 907, 926 y 927. Stan entra por la derecha y el traje 93 de SC_0133 representa la llegada posterior. Los trajes 99 y 125 se superponen en la máquina.
- SC_0126 devuelve el control en (297,106). SC_0122 vigila los desplazamientos y SC_0123 espera tres tramos de 180 unidades. SC_0124 y SC_0125 permiten reintentar. Se ha implementado el regreso local a 870. Quedan los destinos alternativos 871 y 872 y las animaciones de aterrizaje de SC_0132.
- Disco 4, LF_0059/RO/OC_0907 y OC_0924. La cerveza puede recogerse y examinarse. La combinación de 907 con 924 inicia SC_0129. La repetición usa el bit 537. Los tiempos, los efectos y las áreas táctiles son aproximados.
- SC_0134 usa el mapa y la sala 10 para la vista aérea. SC_0148 inicia el reencuentro en la sala 59 y pasa a SC_0135. Los fondos que aparecen durante la secuencia son vistas de la misma escena. El guardado distingue el astillero final con el código interno 159.

## Epílogo

- LF_0089/SC_0135, SC_0142 y SC_0143. El retrato utiliza las capas 283 a 289. Las dos opciones sobre la cerveza se enlazan con Stan y la rama de Herman en la playa. Las tres últimas respuestas desembocan en SC_0127. Falta la variante con los tripulantes en la choza y los cambios de paleta de LS_0200–0202.
- Disco 2, LF_0083/SC_0140. Los temas 117 y 118 se reproducen en secuencia. Las tarjetas de SC_0127 se almacenan en game/creditos.json. Se omite la introducción opcional de puntos porque SC_0135 llama a SC_0127 sin argumentos. Se mantienen los nombres y los avisos originales. La tipografía y los tiempos son aproximados.

## Verificación

tests/debug.cpp combina rutas del altar, restauración de las réplicas, tiempo agotado, cerveza, repetición y preguntas finales. tests/desenlace.py prueba el mismo tramo en el navegador y mide la señal de audio del epílogo. La partida de 0.46 en el altar sin sufijo FINALE se reanuda en 08F5. Estos recorridos no demuestran que se pueda jugar desde la primera escena hasta el final sin saltos.
