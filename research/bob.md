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

El traje 54 contiene nueve fotogramas para la acción 7. LS 204 la ejecuta al saludar, hablar del tiempo, responder a la primera amenaza, comentar la cabeza, dar la ubicación y explicar por qué se quedó atrás. En 0205 hay cinco ciclos antes del gesto. Las protestas de 0413 se sortean entre cuatro respuestas. Su generador es local al diálogo y aún falta sincronizar la secuencia global y los tiempos con DOS.

Ejecutar `python research/contrastar_bob.py` desde la raíz compara las 42 entradas de texto, incluidas 14 opciones, con los guiones extraídos. La prueba requiere el material de referencia local. Las pruebas del motor en `tests/debug.cpp` y `tests/raiz.py` cubren la ruta directa y la conversación por etapas.
