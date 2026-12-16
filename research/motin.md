# Tripulación de la cubierta del barco

Los [listados de la sala 19](cobertura.csv) se encuentran en `src/salas/DISK_0005/LE/LF_0019/RO`. Los desplazamientos de esta página son hexadecimales. Los números de objeto, actor y variable son decimales.

## Zona y respuestas de OC 267

La [ficha de cubierta](../game/rooms/0019.json) define una zona de 136 × 48 píxeles desde (136,96) y un punto de llegada en (114,125). EN coloca a los actores 8, 4 y 5 en (155,120), (199,119) y (231,118) al descansar en cubierta, entre 011C y 0131.

[Supplies::hit](../game/puzzles/receta.hpp) reconoce el objeto 267. En [Coast](../game/rooms/costa.hpp), la acción secundaria selecciona Hablar, de acuerdo con el verbo 13 de 003C. Mirar en 0042–0088 encadena una observación del protagonista, la réplica del actor 4 y la respuesta del protagonista. La rama de 0089 distingue el objeto 95, otro objeto o ninguno. Dos verbos comparten la respuesta de 013A. Hablar en 01AB inicia LS 204.

Las frases están en [camarote.json](../game/dialogues/camarote.json), bajo claves que empiezan por `crew`. Las 33 entradas de los dos bloques en [textos.json](textos.json) se agrupan en 28 claves al reutilizar frases iguales. La opción `crewMutiny` sustituye el control de espacio de 035B y su relleno por un espacio.

## Conversación de LS 204

[Mutiny](../game/puzzles/tripulacion.hpp) reconstruye las opciones antes de avistar la isla. El orden de presentación depende de las preguntas ya vistas. Las marcas 328 a 333 corresponden a los índices de tema sumados a 327.

| Tema | Condición de presentación | Respuesta |
| --- | --- | --- |
| 1 · Saludo | Primera apertura, 01AB | Actor 4 |
| 4 · Ayuda | Sustituye al saludo desde la segunda apertura hasta que se elija, 01FB | Actor 8 |
| 2 · Tiempo | Pendiente, 0262 | Actor 4 |
| 6 · Mapa | Pendiente y el protagonista tiene el papel 91, 02D2 | Actor 8 y después actor 4 |
| 3 · Motín | Pendiente, 0345 | Protagonista y actor 8. Sigue un submenú de dos opciones |
| 5 · Despedida | Siempre disponible en el menú principal, 03C8 | Termina la conversación |

El saludo se marca en 0438 al presentar el menú, aunque el jugador elija otra opción. En el submenú de 0569–068A ambas elecciones convergen en la frase de 066C. La definición conserva sus saltos de línea en el JSON. El menú normaliza los espacios al preparar el texto para la pantalla.

Cuando se han elegido los temas 2, 3, 4 y 6, la rama de 0135 sustituye el menú por un comentario. La primera vez interviene también el actor 8 y responde el protagonista. El bit 502 evita repetir este intercambio.

Tras el avistamiento, `stew.seen` selecciona la rama de 0012. En la primera conversación el protagonista anuncia la llegada y responde el actor 8. El bit 503 distingue las visitas posteriores. En ellas el protagonista comenta la falta de ayuda y el actor 8 replica si el resultado aleatorio es 1 entre los valores 0 a 4.

## Guardado y alcance

[partida.hpp](../game/partida.hpp) conserva siete indicadores en un sufijo opcional del campo de provisiones del barco. Los guardados anteriores sin sufijo parten sin temas marcados. La carga comprueba, entre otras condiciones, que el tema del mapa requiere el papel y que la conversación de llegada requiere el avistamiento. El guardado queda suspendido mientras se elige una respuesta.

[La prueba de recorrido](../tests/pueblo.cpp) comprueba las opciones, la persistencia, las dos salidas del submenú y el cambio tras avistar la isla. La correspondencia sigue siendo parcial. Queda contrastar el desplazamiento de cámara de 0031–0034, las pausas, los gestos de los tres actores y la secuencia exacta de resultados aleatorios. El acceso a las respuestas de 0089 depende también de las combinaciones de inventario que admite el motor.
