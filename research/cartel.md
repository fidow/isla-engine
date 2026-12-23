# El cartel electoral del muelle

[Velocidades y cambio de zona medidos](fidelidad/mirador.md#29-y-199--seguimiento-texto-y-desplazamiento).

Los desplazamientos son hexadecimales. Los identificadores de objeto, sala, guion y bit son decimales. Las rutas y huellas de los listados de la edición VGA española están en [cobertura.csv](cobertura.csv).

## Qué dice el cartel

En la [sala 33](../game/rooms/0033.json), el objeto 438 ocupa un rectángulo de 24 × 32 píxeles desde (256,88). El personaje se acerca a (268,132) y mira de espaldas. OC 438 selecciona Mirar como verbo predeterminado en 0021. La acción comienza en 0027 y comprueba las condiciones en orden. La primera que se cumple determina toda la respuesta.

| Desplazamiento | Condición del listado | Memoria del motor | Respuesta |
| --- | --- | --- | --- |
| 0027–0050 | Bit 304 | `plunge.hasLetter` o `heardAbduction` | Promesa de rescatar a Elaine. |
| 0053–0072 | Bit 83 + 2 | `Trial::Idol` adquirido o aceptado | Comentario cariñoso. |
| 0075–00BB | Bits 407 y 412 | `knowsRejection` y nombre conocido por conversación o entrenamiento | Identifica a LeChuck por su nombre. |
| 0075–00FD | Bit 407 sin el 412 | `knowsRejection` sin conocer el nombre | Habla de «ese pirata». |
| 0100–016E | Ninguna anterior | Estado inicial o solo `heardChuck` | Lee el llamamiento a la reelección y, tras una pausa, el lema. |

Solo la última rama inicia una cinemática. El salto de 0105–0107 conduce al cierre de 0168. Saber quién es LeChuck por sí solo no desbloquea el comentario romántico. Aceptar la prueba del ídolo conserva su prioridad aunque el personaje deje de llevar el objeto.

## Dónde cambia la memoria

- **Secuestro.** En la sala 83, LS 203 recoge la carta 940 en 0732 y activa el bit 304 en 0739. Es el recorrido que representa el indicador de la carta en [muelle.hpp](../game/cinematics/muelle.hpp). El bit original también se activa en la sala 28, SC 59, 01D6, al conocer la noticia en la taberna. OC 332 llama a ese guion en 0044 con las tres pruebas superadas. El motor conserva la noticia del cocinero en `heardAbduction`. Si todavía no hay carta se guarda con la etiqueta `NEWS`.
- **Prueba del ídolo.** En la sala 42, LS 200 llama a SC 68 con el argumento 2 en 004A. En la sala 10, SC 68 marca el bit correspondiente en 0097. [La memoria de las pruebas](../game/dialogues/taberna.hpp) distingue haber oído la explicación de haber obtenido la prueba.
- **Rechazo y nombre.** SC 88 de la sala 79 activa el bit 407 en 0C75 y el 412 en 0E15. SC 89 de la sala 81 activa ambos en 0807 y 0811. El bit 412 también se escribe en la sala 28, LS 220 en 03CC y LS 222 en 02D7, y en la sala 43, SC 57 en 1011 al entrar en la lección. El original permite conocer el nombre independientemente de la historia del rechazo. [Coast::posterText](../game/rooms/costa.hpp) comprueba `heardChuck` y también `training.trained` para reconocer partidas con la lección completada. SC 57 activa el bit en 1011 después de cargar 60 y antes del salto de 1016 a 1D90. El motor lo deduce al cerrarse la puerta de la clase. El cartel permanece inaccesible en ese intervalo. [Costa](../tests/costa.cpp) comprueba el texto al regresar y [la clase](fidelidad/duelos.md#puerta-y-clase-de-esgrima) comprueba las dos rutas de salida.

La [partida](../game/partida.hpp) conserva la carta, el progreso de las pruebas y las dos marcas de conversación. Estos estados se pueden combinar sin almacenar una copia de la respuesta del cartel.

## Velocidad al atravesar el muelle

EN de la sala 33 inicia LS 202 en 0056. El bucle lee la zona del protagonista en 0001 y 0015. Si su índice es menor o igual que 5, aplica `WalkSpeed(12,4)` en 000D. Cuando supera 5, recupera `WalkSpeed(8,2)` en 0021. EX vuelve a fijar la velocidad ordinaria en 0013.

[Coast::step](../game/rooms/costa.hpp) usa la zona al comienzo del ciclo de marcha. En la ruta de (9,76) a (346,133) el personaje alcanza la zona 6 en el ciclo 44 y el límite de (8,2) se aplica desde el 45. La ida dura 86 ciclos y la vuelta 88. El [ensayo](marcha_pueblo.py) compara el cambio con LS 202 durante 266 recorridos. EX también detiene [la música del muelle](muelle.md) en 0000–0010.
