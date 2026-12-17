# El casco del circo

## Qué guion se ejecuta

La entrada de la sala 51 prepara el traje 40 y los sonidos 61 y 62 si Guybrush tiene la cacerola 333. En 0072 inicia LS 207. Tras aceptar el número y afirmar que tiene casco, LS 207 instala LS 200 como controlador de verbos en 0DAC y espera el bit 103 en 0DBB.

LS 200 reúne dos acciones en 0021. Dar un objeto al hermano 3 o 4 conserva el destinatario. Usar la cacerola directamente en el inventario llega al mismo punto desde 0125. Guybrush camina hasta (243,135), mira al frente y espera dos pasos. Si el objeto es incorrecto, responde el hermano elegido. Si es la cacerola, se usa el traje 40 con la acción 6 durante cinco pasos, se espera un delay(30) de quince pasos a 30 Hz y el hermano 4 la aprueba. La acción 7 dura cinco pasos antes de recuperar el traje 1 y activar el bit 103.

LS 210 contiene otra comprobación de 333 y dos acciones de cinco pasos. Omite el cambio de traje, la espera adicional y la aprobación. No se encontró ninguna llamada a LS 210 desde la sala 51 ni una asignación de ese número como controlador. El motor sigue la ruta de LS 200 en ambas acciones de inventario. La cacerola se consume en LS 203, 00CB, tras el aterrizaje.

## Del casco al cañón

LS 207 ordena la acción 8 durante la segunda frase de los hermanos en 0E0C y la acción 6 al caminar en 0E1F. Ambas se ejecutan con el traje normal. Tras orientar a los tres actores, 0E40–0E42 espera tres pasos antes de las instrucciones. El bloque que comienza en 0E43 permite omitir las instrucciones y detener LS 202.

En LS 202 Guybrush se acerca a (327,121), mira a la derecha y dice «ECO». Después de terminar la frase hay cuatro pausas. El segundo «eco» se imprime sin esperar su final, de modo que puede verse durante el regreso al cañón. El motor lo sitúa junto al punto de origen. El guion imprime como actor 255 sin coordenadas explícitas, así que la posición exacta del texto queda por contrastar.

En 0ECF LS 207 manda al actor a (318,122), lo gira al frente y espera otros tres pasos antes de LS 203. Las comprobaciones de esta secuencia están en `tests/pueblo.cpp`.
