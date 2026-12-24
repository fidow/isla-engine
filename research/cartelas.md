# Cartelas narrativas

[Saltos de línea, posiciones y tiempos de cada cartela](fidelidad/mirador.md#81--cartelas-camarote-y-créditos).

La [fuente 4](../assets/fonts/4.json) conserva el avance y los desplazamientos de cada glifo. El índice 1 del PNG toma el color de la orden de impresión. El 2 conserva el contorno negro. El carácter 15 de SC 134 se puede escribir como ™ en el diálogo editable. La narración de la travesía mantiene su tinta amarilla predeterminada.

## Excavación del tesoro

[Resultados de la comprobación de marcha, excavación y Escape](fidelidad/duelos.md#claro-y-bosque).

La orden `python -B research/reloj_tesoro.py build/isla-windows-x64/Release/prueba_pueblo.exe` compara [LS 200](reloj_tesoro.py) con la [escena en C++](../game/cinematics/tesoro.hpp). El ensayo prepara las fuentes 2 y 4 y mide las ocho intervenciones en A422. Las frases de 009F, 00F4 y 0134 se dividen en filas de 25 y 6, 26 y 7, y 26 y 26 caracteres. El espacio sustituido por el salto deja de sumar tiempo. El contador de A422 da 153, 159 y 216 unidades respectivamente. El intérprete comprueba si el mensaje sigue activo antes de borrarlo, por lo que la continuación se produce un ciclo después de agotar el contador.

La sonda ejecuta el planificador, las esperas, las pausas y los desplazamientos de cámara originales. Sustituye el dibujo de glifos y las operaciones de escena por registros de eventos e inyecta los contadores medidos. Por separado ejecuta las dos impresiones de narrador desde 64FE hasta A309 tras preparar SC 7 para comprobar sus coordenadas y color.

| Acción | Ciclo desde la primera frase |
|---|---:|
| Comienzo de la excavación con la pala | 31 |
| Primer barrido y primera cartela | 62 y 105 |
| Regreso y frase al tocar fondo | 126 y 181 |
| Hallazgo de la camiseta y comentario sobre la talla | 232 y 252 |
| Segundo barrido a la izquierda y segunda cartela | 358 y 381 |
| Último regreso y golpe de la pala | 403 y 426 |
| Recogida de la camiseta | 443 |

Son tiempos nominales sin intervención, con incremento de tres unidades por carácter. El ciclo 426 corresponde al cambio de pose. La animación y las solicitudes al controlador se comprueban por separado.

## Capas y sonido de la pala

Tras compilar las pruebas de Windows se puede ejecutar `python -B research/pala.py build/isla-windows-x64/Release/prueba_pueblo.exe`. La [sonda](pala.py) verifica que los datos de los trajes 35 y 43 están en DISK05.LEC. A partir de los tiempos de LS 200 reproduce las poses frontales de la excavación con D80A y DAA6. Registra las capas elegidas a la entrada de DE47 y omite la escritura en la pantalla. En cada ciclo ejecuta BC60 y captura las solicitudes a 8148 antes del controlador de audio.

En DC13 el valor 7B omite la celda durante ese cuadro. Así desaparece la segunda capa en el décimo cuadro de la acción 8, tras nueve cuadros con la celda 4. En DC85–DCAB el valor 78 marca un sonido al pasar a la siguiente imagen. El traje 35 permite comprobar la detección con la acción 6 y el efecto 9 en los ciclos 1 y 5 contando desde cero.

El traje 43 ocupa 269 ciclos del recorrido sin saltos. En la copia VGA española no solicita los efectos asignados por LS 200. Las versiones anteriores del motor añadían golpes periódicos y un golpe final. Se han retirado esas llamadas y se conservan ambos efectos editables. La comparación cubre las capas y las peticiones del traje. La comparación de la imagen compuesta se describe a continuación.

## Primer plano del agujero

LS 200 activa los objetos 728 y 730, añade las clases 150 y 149 y coloca al protagonista en (395, 140). Al regresar, quita las clases 22 y 21, retira los objetos y vuelve a (392, 108). La clase 21 fuerza el primer plano de oclusión en B917. El rectángulo de 728 en (360, 104) coincide tanto en color como en máscara con la zona correspondiente de 730 en (352, 88). El contorno irregular de la tierra empieza en la fila 105 en los extremos. Tapar todas las filas a partir de 128 dejaba parte del personaje por delante del terreno.

La orden `python -B research/agujero.py build/isla-windows-x64/Release/prueba_pueblo.exe` contrasta el [dibujo de la sala 64](agujero.py) con el estado de la escena C++ cada tres pasos. La prueba comprueba los bloques BM y OI en el disco 5, decodifica sus colores y máscaras y reconstruye los cambios de traje y pose según los tiempos de LS 200. Ejecuta las rutinas originales de clases, selección de imágenes y dibujo del actor. Fuerza un repintado sobre el fondo nuevo incluso si la pose permanece quieta. La sonda superpone los píxeles de las cinco frases sobre el agujero a partir de la rutina de texto de DOS con la fuente 2. Las segundas filas de 009F, 00F4 y 0134 alcanzan el sector medido.

La comparación abarca las columnas de sala 352 a 447 que entran en la vista y las filas 70 a 143. Los 443 ciclos coinciden en posición de cámara y 360 muestran parte del sector, con 2.401.152 muestras RGB iguales. Se incluyen las dos poses de la camiseta, las bocas y la pala. El ensayo usa la velocidad inicial sin saltos. No comprueba toda la pantalla ni ejecuta una partida DOS completa.

Como contraste separado, la sonda coteja con las rutinas VGA los 6.770 píxeles de tinta y contorno de las seis frases habladas, incluida la introducción que queda por encima de esa zona. [La prueba en navegador](../tests/tesoro.py) verifica la introducción en (216,28) y el hallazgo en (219,60) con la fuente 2, las dos cartelas con la fuente 4 y los nombres del inventario con la fuente 1. Se ensayan el final normal y tres interrupciones de la excavación.

## Escape durante la excavación

La orden `python -B research/saltos_tesoro.py build/isla-windows-x64/Release/prueba_pueblo.exe` compara la [interrupción de LS 200](saltos_tesoro.py) con el motor. La prueba parte del ciclo siguiente a la primera frase y ensaya cada turno del guion hasta la entrega. Para cada interrupción restaura el segmento de datos, la pila y los registros de la ejecución normal tras medir la rama alternativa.

En 0005 la orden 58 guarda la posición 0007 y el índice del guion. La prueba entra en 11B0 tras el reconocimiento de la tecla. El intérprete reactiva el guion, activa VAR_OVERRIDE y consume la dirección guardada. LS 200 salta a 01AF, imprime un espacio en 01B4 y continúa por 01BE. El recorrido normal pasa por 01BC y retira el salto. En ambos casos las pulsaciones posteriores ya no reinician la animación.

Si el borde izquierdo está en 176, la espera de cámara de 01F1 termina de inmediato. Se conserva la cesión de 01F3 y las acciones 8 y 7 duran diez y siete ciclos. La camiseta se recoge 18 ciclos después de aceptar Escape. A esa duración se suma un ciclo por cada franja de ocho píxeles que falte para llegar a 176. El regreso más largo dura 40 ciclos.

Se comparan el encuadre y la pose en cada ciclo hasta 0219 con pulsaciones repetidas. Son 443 puntos de interrupción, 23 posiciones iniciales de cámara y 10.201 ciclos de regreso. La prueba abarca las pulsaciones sin efecto una vez desactivado el salto. No mide la latencia del teclado ni la sincronización de entradas entre dos ciclos del guion.

## Evidencias y límites

Las direcciones corresponden a los guiones indicados en [cobertura.csv](cobertura.csv). El motor expresa los tiempos en pasos de 1/30 de segundo. Cada cesión consume tres pasos y el intérprete vence una espera literal al pasar de su valor.

| Sala y bloque | Instrucciones | Aplicación |
|---|---|---|
| 38, SC 117 | 0007–00AF | Tinta 11 en (5,5) y (20,60), con límite derecho 300 sobre el río. Texto sobre negro en el paso 33 y del río en el 99. |
| 38, SC 118 | 0007–00E9 | Música desde el fondo negro. Texto sobre negro en el paso 63 y en (20,40) en el 162. El salto de 00DB permite pasar al camarote. |
| 43, SC 57 | 1405–142C y 1478–14A3 | Texto en (10,10) con tinta 15. Las dos esperas de mensaje duran 57 y 63 pasos. |
| 64, LS 200 | 0051–0085 y 018F–01B4 | Tinta 10. Las dos órdenes heredan de SC 7 el centro 160 y el borde superior 8. |
| 70, SC 167 y 25, SC 168 | 0017–0070 y 0012–0046 | Dieciocho pasos en negro y mensaje a la izquierda en (5,5), tintas 10 y 12. Las esperas duran 126 y 75 pasos. |
| 78, SC 129 | 010C–014F | Después de 33 pasos, cinco ciclos de doce visibles y tres sin texto en (160,120). |
| SC 134 | 004B–0083 | Tras tres pasos, cuatro ciclos de dieciocho visibles y tres sin texto en (160,160). La explosión empieza en el paso 87. |
| 95 y 96, EN y EX | 0006 y 0000 | La portada ocupa 320 × 200. Al salir se recupera la vista normal de 144 filas y la zona inferior del juego. Se comprueba el cambio de escena y se cotejan las máscaras de ambas alturas. |

## Pruebas

- [Pueblo](../tests/pueblo.cpp) comprueba las esperas del río, la música, Esc y la parte inferior de la portada del primer capítulo.
- [Isla](../tests/isla.cpp) comprueba los retornos, la portada del capítulo cuarto, las pausas de cada destello y el sonido de la explosión.
- [Puente](../tests/puente.py) compara las dos cartelas del gimnasio en Chromium con imágenes calculadas directamente a partir del PNG, las métricas y la paleta. Requiere la versión web servida en el puerto 8138.

La [sonda de impresión](cartelas_pueblo.py) coteja con el motor los píxeles VGA de estas leyendas y de los créditos. Los límites de las mediciones de tiempo se indican por separado en el informe.
