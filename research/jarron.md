# El jarrón del vestíbulo y el barril de grog

Las rutas de los guiones se encuentran en [cobertura.csv](cobertura.csv). Los desplazamientos están en hexadecimal. Los números de objeto, propietario, sonido y guion son decimales.

## Del vestíbulo a la cocina

En la sala 53, OC 630 asigna la acción predeterminada de mirar en 0027, describe el jarrón como un Ming en 002D y lo recoge en 0050. La entrada de uso en 0054 reenvía la acción al otro objeto mediante `doSentence(8,Local[0],VAR_ME)`. La reacción al grog se decide en la cocina.

En la sala 41, OC 380 distingue tres casos al usar el barril.

| Entrada | Objeto | Resultado |
| --- | --- | --- |
| 0064–009F | Jarra de clase 140 | Si SC 65 está activo se rechaza el llenado. En otro caso se llama a LS 215 con la jarra. |
| 00A2–00BC | Cacerola 333 | El protagonista rechaza esa cantidad. |
| 00BF–00CC | Jarrón 630 | Se llama a LS 215 con el jarrón incluso si SC 65 ya está activo. |

LS 215 inicia la animación 11 y suspende LS 201, el bucle del sonido 67. Entre 000B y 0011 reproduce el [sonido 48](../assets/sounds/0048.json) durante `delay(60)`. Después reanuda LS 201, restaura la animación 3 y termina la secuencia en 001A.

La comprobación de 001B separa los dos recipientes. Para el jarrón hay dos frases separadas por una espera en 0022. En 004E y 0052 el propietario pasa por 0 y queda en 14. El salto de 0056 evita la rama 0059–0070 que inicia SC 65, cambia el nombre de la jarra y ajusta su clase. La destrucción del jarrón tampoco cancela una jarra de grog que ya estuviera en uso.

## Consecuencias durante el primer robo

En la sala 53, LS 210 llama a LS 206 en 003E y espera a que termine. Entre 0056 y 006C solo llama a LS 219 con argumento 13 y cambia el propietario de 630 a 0 y después a 14 si el protagonista lleva el jarrón **después** de LS 206.

| Estado al entrar en LS 206 | Acción de LS 206 | Resultado tras la comprobación de LS 210 |
| --- | --- | --- |
| Destruido en el barril | En 0000–000C el propietario 14 provoca un salto a 00BB. Se omite la salida al vestíbulo. | Sigue destruido. |
| En el inventario | En 0049–008E el protagonista lo devuelve al vestíbulo, con propietario 15. | Se puede volver a recoger. |
| En el vestíbulo | En 0091 el protagonista lo recoge. | Se pierde durante el robo. |

El salto de la secuencia de LS 210 conduce a 042B. La restauración de objetos en 0477–04B0 se ocupa de 889–892 y no modifica el propietario de 630. Por eso el momento del salto puede cambiar el desenlace.

## Correspondencia en el motor

En [Coast](../game/rooms/costa.hpp), `pourBarrel` inicia la pose 11 y el sonido 48. Tras [33 pasos medidos en LS 215](fidelidad/cocina.md), `finishPour` detiene el sonido y decide qué hacer según el recipiente. Para el jarrón desactiva `vase`, activa `vaseGone` y muestra la reacción. La [partida](../game/partida.hpp) admite esa pérdida antes del primer robo. El [vestíbulo](../game/rooms/mansion.hpp) oculta el objeto y la [secuencia del despacho](../game/cinematics/despacho.hpp) omite los pasos `Vase` y `Return` si ya se destruyó.

El [ambiente de LS 201](gaviota.md) se interrumpe al empezar el vertido y se reinicia al terminar. Las [52 composiciones de las órdenes 11 y 3](fidelidad/cocina.md#posturas-del-barril-y-del-vuelo) coinciden con la selección del traje 1, incluido el regreso al reposo en las cuatro orientaciones.
