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

[La prueba de recorrido](../tests/pueblo.cpp) comprueba las opciones, la persistencia, las dos salidas del submenú y el cambio tras avistar la isla. El guardado también se suspende entre las frases de la llegada, hasta que la cámara vuelve a Guybrush y se activa el bit 503.

## Comparación de LS 204 y OC 267

En cubierta, la voz del actor 1 en OC 267 se centra sobre (114,125) y las de los actores 4 y 8 sobre (199,119) y (155,120). Se resta el desplazamiento de cámara y se limita el centro a 80–240. Para el aviso y la respuesta con cámara 104 ambos centros son 80. La altura de la primera línea se obtiene restando 80 a la coordenada vertical del pie. [El contraste de LS 200 y 204](fidelidad/mar.md#frases-habladas-a-bordo) compara con la copia local las cuatro páginas de la llegada y las 22 del debate anterior. Se comprueban el centro, la altura, los saltos de línea, los colores y los pasos de lectura.

**Corregido.** El motor encadenaba los textos de llegada sin los dos movimientos de cámara ni la reacción de los personajes. Con la copia local se puede reproducir la medición ejecutando `python -B research/gestos_barco.py build/isla-windows-x64/Release/prueba_sopa.exe`. [La sonda](gestos_barco.py) ejecuta por separado la orden de cámara y su espera, el planificador y la selección de capas de los trajes. [La prueba nativa](../tests/sopa.cpp) habla con la tripulación tras el avistamiento y emite una traza con `--motin`.

- En 002B el actor 8 adopta la pose 10. Tras tres cesiones, 0031 pide el centro 264. La rutina 1570 mueve el borde izquierdo 8 píxeles por ciclo, de 0 a 104 en trece ciclos. La orden de 00E0 sigue al protagonista en x=114. El límite mínimo de 160 devuelve la cámara a 0 en trece ciclos.
- Desde 0036, las cinco demoras y las dos cesiones finales sitúan las órdenes en los pasos 24, 42, 105, 111, 135 y 141. Los actores 5 y 4 pasan a la pose 10. Los actores 8, 4 y 5 vuelven a la 11 por este orden. El 8 usa la 9 al hablar. Coinciden la cámara y las capas 3 a 5 de los trajes 69, 71 y 70 en los 84 ciclos del ensayo. La prueba avanza las dos páginas de la réplica tras ocho ciclos. La duración de lectura queda fuera de esta medida.
- La repetición de la visita ejecuta 0111 y 0115 al acabar la frase. El motor usa el generador del guion conservado en la partida. Con los registros iniciales `A943DE35` y `37A9ED27` coinciden los 128 pares de registros posteriores y las 19 respuestas afirmativas de la copia local. **Límite.** El ensayo fija los registros iniciales y aísla LS 204. No se conoce la secuencia previa de llamadas a otros guiones, como LS 205 durante la estancia en cubierta, para una partida arbitraria.
- En OC 267 se ensayan las tres salidas de 0089. SC 4 y 8 emiten Usar sin complemento, que llega a 00F5. La cuerda y la tinta invierten el orden en sus respectivos guiones y SC 2 selecciona 267. OC 267 toma 0095 con la cuerda y 00C0 con la tinta. La prueba `checkForwarding` reproduce los tres clics y comprueba los textos y la conservación de los objetos. La tinta es la muestra elegida para «otro objeto».

**Prueba de WebAssembly.** Con el servidor en el puerto 8138, `python -B tests/motin_llegada.py` elige «Isla a la vista», inicia la conversación y compara una franja de cada imagen de Chromium con el fondo de la sala 19. En la web 1.2.4 se observaron los trece desplazamientos de 8 píxeles hasta 104 y los trece de vuelta hasta 0. [La prueba](../tests/motin_llegada.py) admite que el navegador omita cuadros al presentar las imágenes. La traza nativa compara los 84 ciclos sin omitir ninguno.
