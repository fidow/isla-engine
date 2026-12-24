# Bob en el acantilado

[Medición de los gestos de Bob y del rescate](fidelidad/finales.md#barco-fantasma-bob-y-herman). La revisión distingue las comparaciones directas de las pruebas de juego y actualiza las estimaciones históricas de esta nota.

La sala 70 inicia LS 204 desde LS 201. Tras la charla inicial, el destino de la boda se averigua por dos rutas.

| Estado | Opciones en orden de pantalla |
| --- | --- |
| Sin preguntas previas | Qué boda, dónde se celebra, por qué sigue aquí |
| Ya se preguntó qué boda | Dónde se celebra, por qué sigue aquí |
| Destino conocido | Perseguirles, rendirse, por qué sigue aquí |

La pregunta sobre la presencia de Bob desaparece al seleccionarla. LS 204, 06C0–074A, consulta los bits 441 y 440 por separado. Preguntar por la ubicación activa 441. Cuando 440 sigue a cero, 0946–0993 añade la revelación de Bob y la frase interrumpida de Guybrush. La despedida ordinaria y la rendición convergen en 0A6C.

## Clics y despedida anticipada

SC 32 desactiva los verbos 120 a 128 y vacía las nueve asociaciones de objetos al crear cada menú. SC 14, 0000–0078, traduce los clics sobre la escena en una respuesta si hay una asociación. El valor 1 actúa en cualquier punto del escenario. LS 204, 0797–07A2, lo asigna al índice 3, verbo 123, solo tras conocer la ubicación. El jugador todavía puede seleccionar las demás frases en el panel inferior.

La comparación de 0329 acepta el verbo 124 en el saludo, pero el saludo solo ofrece 120 a 123. El único 124 que se habilita es el de 07B8, tras activar 441. Por eso las opciones normales no llevan a 0C04. La prueba aislada de OC 923 conserva esa rama sin añadir una respuesta ficticia.

## Animación y pruebas

El traje 54 contiene nueve fotogramas para la acción 7. LS 204 la ejecuta al saludar, hablar del tiempo, responder a la primera amenaza, comentar la cabeza, dar la ubicación y explicar por qué se quedó atrás. En 0205 hay cinco ciclos antes del gesto. [El reloj de las cuevas](tiempos_cuevas.py) verifica los seis intervalos en la copia VGA. En las muestras del saludo y del tiempo se ve la pose durante 27 pasos y, en la segunda, una espera previa de 15. El bucle aislado LS 202 tiene una [limitación sobre su activación indirecta](laberinto.md#bob-en-el-acantilado-de-la-sala-70).

Ejecutar `python research/contrastar_bob.py` desde la raíz compara las 42 entradas de texto, incluidas 14 opciones, con los guiones extraídos. La prueba requiere el material de referencia local. Las pruebas del motor en `tests/debug.cpp` y `tests/raiz.py` cubren la ruta directa y la conversación por etapas.

## Protestas, botella y salida

Se corrigieron el generador local del diálogo, las pausas de la amenaza y la reacción al despedirse. [RootReturn](../game/cinematics/raiz.hpp) consume ahora los dos registros de la isla que [Landing](../game/cinematics/playa.hpp) le entrega en cada paso. Para repetir el contraste con el original, [compilar la sonda de las cuevas](fidelidad/finales.md#cómo-repetir-las-mediciones) y ejecutar `python -B research/reloj_bob.py build/cuevas.exe`.

| Tramo | Resultado directo |
| --- | --- |
| LS 204, 01D1, 03F0, 0633 y 0862 | Los cuatro menús ejecutan un sorteo binario cada tres pasos mientras esperan la variable 193. Coinciden los registros en 84 esperas con tres pares de registros iniciales. |
| SC 14, 00F7–0105 y LS 204, 0413 | Con la fuente 2, centro en X=110 y velocidad normal, A422 y 0423 consumen 96 pasos para la frase de 039C. Se conservan las dos filas y el espacio sustituido por un salto no cuenta como letra. SC 14 cede dos veces más antes de indicar el verbo 121. La sonda fija esa lectura y prueba de 0 a 15 ciclos de espera previa. Coinciden las 48 elecciones, incluidas las cuatro respuestas, la segunda página de 04C1 y el valor de la variable 278. |
| LS 204, 022D–02E3 | Al amenazar, Guybrush levanta la botella durante 33 pasos. Después de la respuesta espera otros 33 y la baja en 18. Se comparan las celdas del traje 101 en 168 pasos, incluidos los dos intentos. El tiempo de lectura de Bob se separa de esta medida. |
| LS 204, 0B2D–0BD1 | Desde el giro de 0B38, la acción 8 de Bob empieza en 93. La escala desciende de 250 a 0 de tres en tres pasos entre 135 y 165. Se restablece en 168 para la acción 10 y Bob sale en 177. La exclamación de Guybrush llega en 228. El motor la adelantaba a 106. Se contrastan las celdas de los trajes 101 y 54 y la escala en los 228 pasos. |
| LS 204, 0B2D, 0BE2 y 0BF3 | Se comparan 18 ciclos de posición en las cuatro combinaciones de protesta y rescate. Con protestas se va antes a (92,98). Los destinos finales son (87,98) con Herman y (124,98) con la tripulación. El ensayo parte de (110,96) como la entrada de depuración. |

La [sonda](reloj_bob.py) ejecuta por separado los bucles de espera, el reloj del mensaje, la marcha y las órdenes de los trajes. Conoce el momento de entrega de la variable 193. No observa el desfase entre el clic físico y la ranura de SC 14, ni reproduce las interrupciones del texto. No existe una traza desde el arranque con los consumos de otras salas. Por ello no se deduce qué protesta aparecerá en una partida histórica concreta.

[La prueba web de la protesta](../tests/bob.py) se ejecuta con `python -B tests/bob.py` y la Web en el puerto 8138. Selecciona la amenaza, deja terminar la frase de Guybrush y comprueba la tinta 11 de Bob. En la franja (148,88)–(163,98) hay 122 píxeles distintos del fondo antes de la retirada y cero al desaparecer Bob. El menú vuelve al llegar la tripulación. Las capturas `build/debug-bob-*.png` son del motor propio.
