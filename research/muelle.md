# Regreso al muelle desde el primer plano

[Promesa, objeto 439 y retorno a la panorámica](fidelidad/mirador.md#165--promesa-y-regreso-del-muelle).

La [transición por bloques](efecto_muelle.md) se selecciona antes de ejecutar la salida del primer plano.

La llegada desde el vestíbulo se documenta en [los interrogatorios de la sala 53](fidelidad/pueblo.md#interrogatorios-del-vestíbulo). LS 217 conserva la pregunta con el apellido equivocado, los cuatro desenlaces de las excusas y el giro antes de salir hacia el muelle. Las respuestas 122 y 123 comparten frase.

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

El [ensayo de cámara](camara_actor.md#muelle) ejecuta LS 201 desde las dos entradas y comprueba la liberación de los límites antes del seguimiento. Las restricciones, los bordes y la activación del seguimiento coinciden en 213.696 casos. El [estado de 439 y su rectángulo](fidelidad/mirador.md#29-y-165--transeúntes-salidas-y-objetos) se comprueban aparte.

## Música del reencuentro y del juramento

[El ensayo de la sala 83](fidelidad/mirador.md#165--promesa-y-regreso-del-muelle) detalla las cinco variantes de LS 201, la elección de una sola segunda frase según la excusa ante la gobernadora, los ocho desplazamientos de acercamiento y la vuelta a tres preguntas tras activar el bit 448 en LS 203. [El reloj de SC 62](reloj_guiones.md#sc-62-en-el-muelle) contrasta las páginas y el trayecto del sheriff.

En SC 1 de la sala 10, la configuración AD asigna 117 y 118 a las variables 96 y 97 en 04DA y 04DF. La rama de la tarjeta 4 asigna 167 y 168 en 0478 y 047D. El motor usa las partituras AD. SC 140 está archivado en la sala 83 y se utiliza también en [el desenlace](desenlace.md). En 0000 inicia la variable 96, consulta en 0004 si sigue sonando y al terminar inicia la variable 97 en 000E. La [introducción 117](../assets/music/0117.json) dura 2.481.095 muestras a 44.100 Hz. SC 140 detecta el final en el paso 1.689. El [tema 118](../assets/music/0118.json) tarda 1.936.760 muestras en completar su primera vuelta y 1.929.864 más en completar la siguiente. Véanse las [mediciones del controlador](fidelidad/medidas.md#música).

| Entrada en la sala 83 | Activación | Efecto del salto |
| --- | --- | --- |
| Variable 276 en 4, LS 201 | Tras salir del agua con pruebas pendientes, se muestra la frase `ohGovernor` en 0415 y se inicia SC 140 en 0428 antes de esperar el fin de esa frase. | El cierre en 078C–07C0 no fuerza ningún tema. Si se omite la escena antes de 0428, el reencuentro queda sin música. |
| Variable 276 en 5, LS 203 | Tras completar las tres pruebas al salir del agua, se inicia SC 140 en 05B4 durante el avance a (160,121). En 05BB comienza `risk`. | El salto de 044E a 0703 comprueba en 0714 si el tema 118 está activo y lo inicia en 071E si falta. |
| Variable 276 en 2, LS 203 | Al llegar desde tierra, 05A6 omite el juramento y la llamada musical. | En 070D se omite también la activación del bucle. |

EX de la sala 83 solo cambia el efecto de transición. Al volver a la sala 33 continúa la música. EX de la sala 33 detiene SC 140 en 0000 y las dos partituras en 0002 y 0005, y libera los recursos en 0008–0010.

[PierMusic](../game/cinematics/muelle.hpp) usa la señal 140 de la primera página de `ohGovernor`. En el juramento empieza durante el desplazamiento anterior a `risk`. [La sonda](reloj_sonidos.py) coteja las instrucciones de LS 203 y SC 140. [La prueba de pueblo](../tests/pueblo.cpp) comprueba el sonido antes de llegar al destino, con la frase todavía pendiente. Al saltar `Oath` desde el agua se pasa al bucle. [Coast](../game/rooms/costa.hpp) conserva el tema en la sala 33 y lo descarta al cambiar de destino. La [partida](../game/partida.hpp) guarda `PIER 117` para la introducción o `PIER 118` para el bucle. Al cargar se reinicia la partitura guardada desde su comienzo. No se conserva la posición exacta dentro del tema.

## Paseantes en la sala 42

En la vista submarina, EN inicia LS 209 en 00C3 con independencia de la velocidad de máquina. LS 209 espera 5400 unidades, inicia LS 208 una sola vez y termina. Esta espera de 90 segundos transcurre a la vez que el temporizador de aire de LS 205 y las animaciones de [la superficie y los peces](fauna.md).

LS 208 (0000–0056) llama a SC 46 para preparar a los actores 6 y 7 con el traje 18. Aplica las clases 150 y 149 y fija la escala en 255. La velocidad asignada en SC 46 para la sala 42 es (8,2). El actor 6 parte de (−25,26) hacia (170,26) y el actor 7 va de (355,26) a (190,26). La conversación empieza cuando ambos han llegado.

| Bloque y tramo | Claves en [muelle.json](../game/dialogues/muelle.json) | Páginas y color |
| --- | --- | --- |
| LS 208, 0059–018F | `pierTalk0` a `pierTalk7` | Alternan 13 y 11. La tercera intervención tiene dos páginas. |
| LS 208, 0191–01D9 | `pierTalk8` | Tres páginas en color 13. |
| LS 208, 01DB–0207 | `pierTalk9` | Una pausa de 180 unidades precede a la última frase, también de color 13. |
| LS 210, 000B–0031 | `pierBye0` y `pierBye1` | Dos despedidas idénticas, primero en color 13 y después en 11. |

Al terminar la conversación, LS 208 inicia LS 210 en 0209. También se puede interrumpir al recoger el ídolo 586. LS 203 detiene LS 209 en 0008 y comprueba si LS 208 sigue activo antes de llamar a LS 210 en 0013. Recoger el ídolo durante la espera cancela la visita y recogerlo durante la despedida no inicia otra.

LS 210 detiene LS 208 y comprueba el movimiento del actor 6. Solo si está parado muestra ambas despedidas. El destino de salida depende exclusivamente de su posición horizontal en 003E–0043. Si supera 30, el actor 6 sale por la derecha y el 7 por la izquierda. Si es igual o inferior a 30, cada uno vuelve por donde llegó. El guion termina sin esperar al final del recorrido.

[Passers](../game/cinematics/paseantes.hpp) espera 2703 pasos antes de entrar y 93 después de `pierTalk8`. SC 46 fija la velocidad (8,2) por ciclo. Con las posiciones de LS 208 tardan 25 y 21 ciclos en llegar. El ensayo compara las 15 páginas de LS 208 y 210, su composición VGA y su duración. [Fall](../game/cinematics/muelle.hpp) mantiene un diálogo independiente y llama a `interrupt` al llegar al ídolo para cogerlo. Según SC 2, 02D9–02DE, la orden de marcha y la espera preceden a OC 586. El informe detalla el límite del contraste del diálogo interrumpido.

## Transeúntes y precarga

La visita de la sala 42 inicia SC 46 directamente para dos actores concretos. La vista panorámica de la sala 33 tiene un guion de recorrido distinto.

### Recursos al llegar

[EN de 33](../src/salas/DISK_0001/LE/LF_0033/RO/EN.sc) llama a [LS 203](../src/salas/DISK_0001/LE/LF_0033/RO/LS_0203.sc) en 002C, 0039 y 0046 según la sala anterior (38, 96 u 83) y solo antes de completar las tres pruebas. En 0000–0036 se suceden pares de operaciones de reserva y carga para el traje 18 y los guiones 46, 50, 51, 52, 53, 54, 47 y 48. No hay sorteo, espera, colocación de actor ni inicio de guion. [EX de 33](../src/salas/DISK_0001/LE/LF_0033/RO/EX.sc) deja esas reservas intactas. [EN del mirador](../src/salas/DISK_0001/LE/LF_0038/RO/EN.sc) las libera en el mismo orden en 000D–0025.

### Recorrido por el extremo derecho del muelle

[DockPasser](../game/rooms/transeunte_muelle.hpp) reproduce el recorrido a petición con **F8 → Mêlée → 2** y **F8 → I → 7 → F8**. El encuadre temporal de cámara en 688 permite verlo sin mover al protagonista. El depurador elige un traje y el sentido con un generador independiente del tránsito de las calles. La cámara temporal y el bloqueo de órdenes son decisiones del depurador. No son instrucciones de LS 200.

Las coordenadas de 437 y 436 se proyectan al mapa de navegación en (715, 132) y (1020, 113). Se usan límites de (8,2) por ciclo de tres pasos. La [sonda de la panorámica](panoramas.py), grupo D, compara con el original las posiciones en los 49 y 51 ciclos de los dos recorridos. El control de puerta y los efectos 2 y 3 se comparten con el manejo por el jugador.

[LS 200](../src/salas/DISK_0001/LE/LF_0033/RO/LS_0200.sc) recibe el actor en `Local[0]` y sortea el sentido con `getRandomNr(1)`. Si encuentra 437 cerrada, usa [SC 25](../src/salas/DISK_0001/LE/LF_0010/SC_0025.sc) y [SC 26](../src/salas/DISK_0001/LE/LF_0010/SC_0026.sc) sobre la pareja 437 y 322. Con la puerta ya abierta omite ambas llamadas y las cesiones asociadas.

- Resultado 1, 0009–0046. Comprueba 437 antes de colocar al actor. Si debe abrir, cede una vez tras abrir, coloca al actor en 437, cede dos veces y pide cerrar. Camina hasta 436 y lo retira al llegar.
- Resultado 0, 0049–0081. Coloca al actor en 436, lo hace caminar a 437 y comprueba la puerta al llegar. Si debe abrir, cede dos veces tras abrir, retira al actor, cede una vez y pide cerrar. Con la puerta abierta lo retira directamente.

### Qué puede activar ese recorrido

[SC 47](../src/salas/DISK_0001/LE/LF_0033/SC_0047.sc) termina al arrancar con tres pruebas completas. En otro caso rota por los actores 4 a 8, comprueba si están fuera de escena y, para cada actor libre, llama a SC 46 y en 0035 ejecuta el guion local indicado por la variable 192. El número local depende de la sala activa.

| Sala | Asignación y arranque de SC 47 | Otros arranques | Salida con menos de tres pruebas |
| --- | --- | --- | --- |
| 34 | [EN](../src/salas/DISK_0003/LE/LF_0034/RO/EN.sc) 0069 asigna 200 y 0092 usa 6,3 | OC 444 en 0037 | [EX](../src/salas/DISK_0003/LE/LF_0034/RO/EX.sc) 0007–0009 detiene SC 47 e inicia SC 48 |
| 35 | [EN](../src/salas/DISK_0002/LE/LF_0035/RO/EN.sc) 00FA asigna 208 y 00FF usa 10,6 | LS 216 en 1D54 y LS 218 en 09F7 | [EX](../src/salas/DISK_0002/LE/LF_0035/RO/EX.sc) 0024–0026 detiene SC 47 e inicia SC 48 |

[SC 48](../src/salas/DISK_0001/LE/LF_0033/SC_0048.sc) retira precisamente a los actores 4 a 8. En los listados revisados solo esas dos salas asignan la variable 192 e inician SC 47. Tampoco se ha localizado una llamada directa a LS 200 en la sala 33. Incluso [SC 117](../src/salas/DISK_0001/LE/LF_0038/SC_0117.sc), que carga el muelle por 437 en 058E, carece de esas llamadas.

**Comparación directa y límite de activación.** En el grupo D de [panorámicas](panoramas.py), la marcha de LS 200 tarda 49 y 51 ciclos en recorrer los dos sentidos entre (1020,113) y (715,132). Se comparan posición, orientación y zona desde el estado de entrada de cada trayecto. La medida excluye el tiempo adicional de abrir o cerrar la puerta. [El motor](../game/rooms/transeunte_muelle.hpp) reproduce ambos trayectos desde F8. En partida, [Coast](../game/rooms/costa.hpp) reinicia el tránsito al cambiar de sala y solo actualiza [FootTraffic](../game/rooms/transeuntes.hpp) en las dos [calles](transeuntes.md). La precarga de LS 203 no coloca al actor y ninguna de las llamadas localizadas a SC 47 se ejecuta en la sala 33. Sin un llamador identificado no se puede atribuir a los peatones del muelle un instante de aparición en una partida normal. [El informe](fidelidad/mirador.md#29-y-165--transeúntes-salidas-y-objetos) separa estos dos recorridos de los paseantes de la sala 42.

[Mediciones y pruebas de regresión de esta escena](fidelidad/pueblo.md#fauna-y-paseantes).
