# Del saludo del mirador al primer capítulo

Los desplazamientos son hexadecimales. Los números de sala, objeto, actor y variable son decimales. Los [listados de la edición VGA española](cobertura.csv) se encuentran bajo `src/salas/DISK_0001/LE`.

## El saludo en la sala 38

LS 200 inicia LS 203 en 0054 durante la primera visita. El [mirador](../game/rooms/mirador.hpp) usa una corrutina y el [bucle de plataforma](../engine/platform/main.cpp) actualiza el juego 30 veces por segundo. La conversión de las esperas explícitas de LS 203 usa dos unidades del guion por paso del motor.

| LS 203 | Acción en el listado | Espera en el motor |
| --- | --- | --- |
| 000A–0018 | Espera 60, inicia el sonido de la variable 85 y camina a (257,92). | 30 pasos y luego hasta terminar la ruta. |
| 001C–0020 | Orden 246, de frente, y espera 30. | 15 pasos. |
| 0024–0030 | Poses 7 y 8, cada una seguida por una espera de 30. | 15 pasos por pose. |
| 0034–0046 | Pose 5 y orden de caminar hacia el objeto 498. Tras llegar se orienta y saluda. | Sin pausa adicional tras la pose 5. Se espera a que termine el camino. |
| 0089–00D1 | El vigía reacciona al saludo y el protagonista aclara dónde está. | Las páginas avanzan con el diálogo. |
| 00D3–00D9 | El vigía se vuelve hacia el protagonista. Dos instrucciones `breakHere` preceden a la respuesta. | Dos pasos antes de «¡Ah!». |
| 023F–0255 | El protagonista camina a (244,106), el vigía se gira, termina la ruta y se espera 60. | 30 pasos después de llegar. |
| 02C0–02C5 | El protagonista camina a las escaleras, objeto 494. | Hasta terminar la ruta. |

El [diálogo editable](../game/dialogues/mirador.json) contiene 12 intervenciones y 25 páginas. El guion intercala esperas de mensaje. El tiempo de lectura automático del motor depende de la longitud del texto. Queda medir la duración real de los mensajes, los desplazamientos y las poses en la ejecución de referencia.

## Dos saltos distintos

1. **Esc durante el saludo.** LS 203 establece el punto de salto en 0005–0007. El destino 02C9 es común al salto y al final normal. Allí se limpia el mensaje, se pide la pose 5, termina la cinemática y en 02D3 se ejecuta la acción 10 del objeto 494. La acción usa la entrada general de OC 494 en 0025. La entrada 0024 corresponde al verbo 90.
2. **Esc durante la portada.** La sala 96 tiene su propio punto de salto en LS 200, 0004–0006. El destino 0017 detiene el sonido. A continuación se devuelve el control y se entra en el muelle por el objeto 435 de la sala 33 hacia (346,133).

En OC 494, 0025–0057 contempla desvíos de la historia hacia la sala 83 al superar las tres pruebas. Durante la presentación inicial se llega a 005F. Si el bit 395 está apagado, se marca y se carga la sala 96. En los descensos posteriores, 006E lleva directamente a la sala 33 cuando no hay un desvío. [Coast::descend](../game/rooms/costa.hpp) comprueba primero el desvío del muelle y conserva la primera portada mediante `chapterShown`.

**V durante la presentación** permite explorar el mirador sin bajar las escaleras. Es una función de prueba del motor. El salto de LS 203 continúa hacia el capítulo. La tecla **M** queda reservada al sonido.

## Portada de la sala 96

EN ejecuta el guion 17 con el parámetro 1, fija la pantalla de 0 a 200 en 0006 e inicia LS 200 en 000C. El motor muestra el fondo completo y la paleta de la sala 96 con la cámara en cero. [El generador](../tools/recursos.py) incorpora ambos recursos junto con el tema 104.

LS 200 oculta el cursor y desactiva la entrada normal. En 0009–0012 inicia el sonido indicado por la variable 81 y consulta si sigue sonando. SC 1 de la sala 10 asigna a esa variable el tema 154 si la tarjeta de sonido vale 4 y el 104 en la otra rama (041C, 0437 y 0499).

La correspondencia es parcial. El motor usa el tema 104 y calcula la espera redondeando hacia arriba la duración de la pista a pasos de 1/30 de segundo. Así se puede avanzar incluso sin dispositivo de audio. No consulta el estado de reproducción del controlador original ni selecciona el tema 154. El modo de capítulo del motor restringe las acciones y admite avanzar con un clic o con Esc. Queda contrastar el cursor, el guion 17 y la sincronización exacta con el audio original.
