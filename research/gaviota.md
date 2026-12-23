# Sonidos de la cocina y vuelos de la gaviota

Los guiones de la sala 41 están en `src/salas/DISK_0002/LE/LF_0041/RO`. Los desplazamientos están en hexadecimal. Los números de guion, sonido, objeto y variable son decimales. [sonidos.json](sonidos.json) registra las instrucciones que reproducen cada efecto.

## Llegada y regreso

EN inicia la animación de la olla y el ambiente en 0027–002A. Si el pescado 378 pertenece a la sala (propietario 15), carga el traje 31 y el sonido 69 e inicia LS 204. Este guion configura al actor 7 y distingue dos situaciones mediante el bit 424.

| Bit 424 | Guion | Resultado |
| --- | --- | --- |
| Apagado | LS 204, 0017–002C | Espera hasta que la coordenada horizontal del protagonista supere 170. Activa el bit antes de iniciar LS 205. |
| Encendido | LS 204, 002F–0042 | Devuelve la clase 134 al pescado y coloca directamente al ave en (252,133), con las órdenes 248 y 8. |

En LS 205 el ave entra por (340,100) y vuela hacia (260,120). Al llegar se coloca en (252,133), usa la animación 6 y espera seis fotogramas antes de asignar la clase 134 al pescado y pasar a la animación 8. El umbral de 170 se aplica solo a la primera llegada.

EN consulta también el estado de la puerta 324. Si está cerrada, bloquea las zonas 3 y 4 y asigna la clase 152 al pescado si sigue allí. Al abrirla, OC 324 (002A–004F) habilita ambas zonas, asigna la clase 24 al pescado presente e inicia LS 203. Al volver con la puerta abierta, EN repite esa preparación en 0048–0063.

EX retira al actor 7 y libera el guion 65 y el sonido 48 en 0000–0006. No borra el bit 424. Cuando el pescado ya no pertenece a la sala, EN omite la llamada a LS 204 incluso si se abre la puerta.

## Ambiente y barril

EN inicia LS 201 en 002A. En 0000–0007 este guion termina si `VAR_SOUNDCARD` es distinto de 3. Con el valor 3 reproduce el [efecto 67](../assets/sounds/0067.json) en 0009, calcula `getRandomNr(4) * 6`, espera y vuelve a 0009. El primer sonido precede al primer sorteo.

Durante el [vertido del barril](jarron.md), LS 215 detiene LS 201 en 0009, reproduce el efecto 48 entre 000B y 0011 y vuelve a iniciar LS 201 en 0013. La pausa afecta al guion que genera las repeticiones. No hay una orden explícita de detener el sonido 67 en LS 215.

## Del tablón al vuelo

LS 203 espera hasta que la distancia del protagonista al objeto 902 sea inferior a tres. Inicia LS 202, espera a que termine y vuelve a comprobar la distancia. En LS 202, si el bit 100 está apagado, se dibuja el tablón 902 y se dispara el efecto 69 en 001A. La clase 134 del pescado 378 permite iniciar LS 206. Con el bit 100 activo se muestra el aviso de que el tablón está enganchado. Ambas ramas terminan colocando al protagonista en (294,131) y dibujando el objeto 903.

LS 206 cambia el pescado a la clase 6 y eleva al actor 7 en cinco pasos hasta 90. Después elige una trayectoria según la variable 271 (0036–0064). LS 212 traduce cada llamada de vuelo al [efecto 70](../assets/sounds/0070.json) en 0007 para la tarjeta 3 o al efecto 71 en 0010 para la tarjeta 0. La tabla cuenta las llamadas a LS 212, excluyendo el sonido del tablón.

| Variable 271 | Trayectoria | Llamadas | Siguiente valor si queda el pescado |
| --- | --- | --- | --- |
| 0 | LS 207 desciende en cinco pasos | 0 | 1 |
| 1 | LS 208 avanza a la derecha y aterriza | 2 | 2 |
| 2 | LS 209 realiza el vuelo largo | 5 | 3 |
| 3 | LS 209 intercala LS 210 después de la tercera llamada | 8 | 4 |
| 4 | LS 209 intercala LS 210 después de la tercera y de la quinta llamada propias | 11 | 2 |

LS 208 llama a LS 212 en 001C y 005B. LS 209 lo hace en 001B, 004C, 007A, 00B2 y 00D6. En 0098 y 00F4 comprueba si la variable supera 2 y 3 respectivamente. Tras la segunda excursión, 0108 asigna 1 a la variable. LS 206 suma uno en 0080 si el propietario del pescado sigue siendo 15. De ahí el ciclo 0, 1, 2, 3, 4, 2, 3, 4…

LS 209 introduce una pausa en 004B antes del segundo sonido. Al aterrizar, LS 208 y LS 209 ponen al ave en (252,133), activan la animación 6 y restauran la clase 134 del pescado antes de esperar seis fotogramas. El pescado deja de estar disponible desde el aterrizaje.

LS 210 toma la elevación actual en 0000. La primera excursión comienza a 76 y la segunda a 15. Sus tres tramos apuntan a las coordenadas horizontales 400, 200 y 200 y llaman a LS 212 en 0015, 003F y 0069. La altura aumenta 18, baja 30 y sube 12, por lo que el ave termina a la altura de partida.

## Si se recoge el pescado

OC 378 permite recoger el pescado mientras tiene la clase 6. En 004C–0051 activa el bit 100 y entrega el objeto. LS 206 espera al final del vuelo para comprobar el propietario en 0071. Si ha cambiado inicia LS 211 en 0088.

LS 211 usa la animación 10, espera 30 unidades y reafirma el bit 100. Alterna las órdenes 248, 250, 248, 250, 249, 251 y 249 con esperas de 20 unidades. Tras la animación 7 y siete pausas de un fotograma coloca al actor en (260,120), lo dirige a (340,95) y lo retira de la sala. Esta salida carece de llamadas a LS 212.

## Correspondencia en el motor

En [Kitchen](../game/rooms/cocina.hpp), `approach` comprueba el umbral de 170 y `gullSeen` conserva la primera llegada. `enter` limpia los desplazamientos y las esperas al cambiar de sala. La [partida](../game/partida.hpp) guarda la etiqueta `GULL` cuando el ave ya llegó y el pescado sigue en la sala sin que haya habido saltos. En los demás casos basta consultar el contador y la ubicación del pescado. El motor deduce el bloqueo del tablón de la retirada del pescado y usa `stuck` para mostrar el aviso.

EN y EX tienen cobertura parcial. El motor gestiona los recursos de sonido y los guiones de forma distinta a las operaciones de carga y liberación de la sala original.

[Kitchen](../game/rooms/cocina.hpp) usa un generador independiente para el ambiente. Las [cinco pausas de LS 201](fidelidad/cocina.md) duran 3, 6, 9, 12 o 15 pasos según el sorteo de 0 a 4. [Coast](../game/rooms/costa.hpp) da prioridad al tablón y a las fases de vuelo sobre el ambiente, corta el efecto 67 al verter, lo reinicia al terminar y detiene los efectos 67 y 70 al abandonar la cocina.

`flight` mantiene la elevación separada de los pies y conserva los restos de marcha. Al aterrizar, el pescado recupera la clase 134. Tras las seis cesiones con la pose 6, LS 206 tarda un ciclo adicional en consultar al dueño. La salida espera 18 pasos, alterna siete direcciones cada 12 pasos y muestra las siete celdas de la pose 7 en 21 pasos. La [sonda de la sala 41](fidelidad/cocina.md#posturas-del-barril-y-del-vuelo) contrasta las diez ramas del vuelo y las llamadas a LS 212 con la tarjeta 3. Los instantes de disparo son independientes de la latencia física del altavoz.
