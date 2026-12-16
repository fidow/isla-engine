# El cocinero tras las tres pruebas

Las referencias de [cobertura.csv](cobertura.csv) para la sala 28 se encuentran en `src/salas/DISK_0002/LE/LF_0028`. Los desplazamientos están en hexadecimal. Los números de objeto, actor, guion y bit son decimales.

## Primer encuentro

Mirar o hablar con el objeto 332 ejecuta la entrada 0037 de OC 332. Antes de completar las tres pruebas se inicia LS 220. Con el contador 195 en tres o más se inicia SC 59 en 0044. Habla el actor 6, el cocinero.

Al comenzar SC 59, la consulta del bit 66 en 0018 distingue la primera conversación de las siguientes. Si está apagado se ofrecen tres intervenciones, en este orden.

| Elección | Rama | Efecto |
| --- | --- | --- |
| Preguntar qué pasa | 0126–012D | Pasa directamente al relato. |
| Preguntar por los piratas | 0130–017A | Explica que están saqueando la mansión. Activa el bit 551 en 0175 y cambia la primera opción del [encargado del arco](arco.md). |
| Pedir un trago | 017D–01C9 | El cocinero reprende al protagonista antes de contar lo sucedido. |

Las tres ramas llegan a 01CD. En 01CF y 01D6 se activan los bits 66 y 304. El primero evita repetir el relato y el segundo permite reconocer el secuestro al leer el [cartel del muelle](cartel.md), incluso sin la carta. Ninguno de los dos implica por sí mismo que el personaje sepa del saqueo.

El salto de la cinemática está en 01DB–01DD y termina en 038B. Omite el relato del secuestro y la pregunta del protagonista, pero conserva la explicación del cocinero sobre conseguir un barco y buscar el refugio en Monkey Island (0393–044D). En visitas posteriores el salto de 0028 lleva directamente al menú de 0450.

## Preguntas y despedida

La selección se procesa en 05FE–087A. El menú se vuelve a construir después de cada respuesta salvo la despedida. El orden de los temas es el del listado, aunque desaparezcan opciones.

| Tema | Memoria | Comportamiento |
| --- | --- | --- |
| Motivo del rescate | 67 | La marca se activa al ofrecer la pregunta en 045A. Solo está disponible en la primera presentación del menú. Si se elige, el guion muestra «AMOR» centrado en (155,95) con tinta 4 en 0663. |
| Dónde obtener un barco | 68 | Recomienda a Stan y activa la marca en 070A. |
| Pedirle que acompañe al protagonista | 69 | Se excusa por una antigua herida y activa la marca en 0782. |
| Despedirse | 402 | Siempre desea suerte. Solo la primera vez, 07A7–0816, añade los consejos sobre qué llevar y recuerda escribir. |
| Pedir una bebida | 70 | En 0828 comprueba si se ejecuta SC 65 de la sala 41. Si hay una jarra de grog en proceso de deterioro, recuerda que el protagonista ya tiene una y mantiene la opción. En caso contrario indica que se sirva él mismo y activa la marca en 086E. |

La despedida salta a 087D. En 0893–08A1 se comprueban las marcas 68 y 69 y, si ambas están activas, se quita la clase 13 del objeto 332. El final restaura el controlador de verbos, el cursor y la entrada del jugador.

## Correspondencia en el motor

[CookTalk](../game/dialogues/cocinero.hpp) conserva los bits 66–70 y 402 en `memory`. La [partida](../game/partida.hpp) guarda esas seis marcas bajo la etiqueta `KITCHEN` y bloquea el guardado durante la conversación. [Coast](../game/rooms/costa.hpp) consulta las jarras activas para la bebida y propaga las noticias del secuestro a `heardAbduction` y las del saqueo a `Reservation::Asked`.

La cobertura sigue siendo parcial. El motor actualiza varias marcas al elegir una respuesta, antes de terminar de pronunciarla. El salto de la introducción también abarca las réplicas anteriores a 01DB. Queda verificar la equivalencia de la clase 13 y los tiempos de presentación.
