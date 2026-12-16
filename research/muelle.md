# Regreso al muelle desde el primer plano

La sala 83 muestra el primer plano del muelle. La sala 33 contiene la vista panorámica de 1008 × 144 píxeles. En ambas hay un LS 201. En la sala 83 corresponde al encuentro tras salir del agua y en la sala 33 regula la cámara al regresar. Los desplazamientos de los [listados](cobertura.csv) se expresan en hexadecimal.

## Cómo se identifica la sala anterior

En la sala 10, SC 1 asigna SC 7 a `VAR_EXIT_SCRIPT` en 061E. Al salir, SC 7 copia `VAR_ROOM` en la variable 101 en 0000. EN de la sala 33 consulta ese valor en dos decisiones separadas.

- En 001E–0046, si hay menos de tres pruebas superadas y se viene de 38, 96 u 83, llama a LS 203. Este precarga el traje 18 y varios guiones de [transeúntes](transeuntes.md).
- En 004C–0053, si se viene de 83, inicia LS 201 con independencia de las pruebas superadas. En 0056 inicia siempre LS 202, que controla la [velocidad del protagonista](cartel.md).

La rama de cámara depende de la última transición. En el recorrido del ídolo se pasa desde el vestíbulo a 83, después a la sala 42 y de nuevo a 83. Al salir del agua, LS 200 de la sala 42 elige el valor 4 o 5 de la variable 276 según las pruebas superadas. EN de 83 activa LS 201 o LS 203 respectivamente. Desde tierra, los objetos 494 de la sala 38, 872 de la 85 y 458 de la 35 también pueden conducir a 83 con la variable 276 en 2 para el encuentro del secuestro. El valor 3 conduce al embarque. En particular, OC 458 de la calle baja (0068–0088) comprueba las tres pruebas y los bits 88, 89, 76 y 51 antes de la rama del secuestro. El código de `interceptDock` consulta la compra del barco y los tres reclutamientos también al llegar por el este. La prueba nativa de pueblo recorre el arco, las escaleras y el mapa desde la misma compra.

## Salidas de la sala 83

Con el bit 453 apagado, OC 862 y OC 863 (0022–0032) colocan al protagonista en la sala 33 y activan el seguimiento de cámara. Con el bit 453 activo, OC 862 reenvía la acción a 863 e inicia LS 205. OC 863 deriva a LS 204 o a la sala 35. Esa ruta de la cuarta parte queda fuera de LS 201 de la sala 33.

| Salida | Posición en la sala 33 | Centro en RoomScroll | Borde izquierdo visible | Intervalo de X que conserva la restricción |
| --- | --- | --- | --- | --- |
| OC 862, izquierda | (308,132) | 0–160 | 0 | 160–308 |
| OC 863, derecha | (566,132) | 712–848 | 552–688 | 566–726 |

LS 201 distingue la posición inicial 308 de cualquier otra en 0005–000A. Solo se han identificado las dos posiciones anteriores para estas salidas. Las comparaciones de 001D, 002E, 004E y 005F son estrictas. Los extremos de cada intervalo todavía mantienen el encuadre. Al abandonarlo, 0070 restaura `RoomScroll(0,848)` y el guion termina. Volver a cruzar el límite a pie no vuelve a activar la restricción.

El motor usa el borde izquierdo de una vista de 320 píxeles. Se resta 160 al centro y se recorta al fondo. En la entrada derecha el seguimiento normal para X igual a 566 propondría un borde de 406. El límite temporal lo eleva a 552.

## Entradas directas y guardado

La bajada normal del mirador 38 o del capítulo 96 usa la entrada 435 con destino (346,133). El mapa 85 usa la misma entrada con destino (307,133), a un píxel horizontal de la llegada por OC 862. La calle baja 35 entra por 436 hacia (992,114) y el bar 28 por 437. Ninguno de estos pasos directos procede de 83.

[Coast](../game/rooms/costa.hpp) borra el estado anterior al cambiar de sala. Al terminar la salida del primer plano registra la coordenada de llegada en [DockCamera](../game/cinematics/muelle.hpp) y aplica el límite inmediatamente. La [partida](../game/partida.hpp) guarda `DOCK 308` o `DOCK 566` mientras el protagonista siga en la franja. Una partida anterior sin etiqueta usa el seguimiento normal. Se rechazan entradas incompatibles con la posición guardada.

La cobertura de EN y LS 201 es parcial. El motor calcula el encuadre en cada paso y queda por comparar su cadencia con el original. Esta asociación no acredita los cambios de paleta, el reinicio del objeto 439 ni la precarga de LS 203.
