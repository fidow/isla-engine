# El vigía entre el mirador y el muelle

Las referencias corresponden a la edición VGA española. Los desplazamientos de los [bloques indexados](cobertura.csv) son hexadecimales. Los números de actor, objeto, variable y bit son decimales.

## Cuándo aparece el vigía

En la sala 10, SC 68 registra una prueba superada en 0092–009E. Incrementa la variable 195, marca la prueba y cambia su estado a 2. En la sala 38, EN inicia LS 200 en 0049. Este guion compara el contador con tres y consulta el bit 449.

| Estado al entrar en el mirador | LS 200 de la sala 38 | Resultado |
| --- | --- | --- |
| Menos de tres pruebas | 0000 salta a 0018 | El vigía está presente. |
| Tres pruebas y bit 449 apagado | 000C–0016 | El actor 2 pasa a la sala 0 y se activa la clase 24 del objeto 498. No se puede pulsar sobre él. |
| Tres pruebas y bit 449 encendido | 0007 salta a 0018 | El vigía vuelve a estar disponible. |

En 0018–003F se inicializa al actor con el traje 33, escala 239 y color de voz 7. El actor aparece en (107,106) y se quita la clase 24 al objeto 498. La presentación inicial depende por separado del bit 116 en 0046–0054.

En la sala 83, LS 203 coloca al vigía en el muelle e inicia LS 202 en 004F. **El bit 449 se activa al comenzar la partida del barco**, en 0000 de LS 202. La entrega de la carta sucede después, en 0732 de LS 203, donde se recoge el objeto 940. En 073E el vigía sale del muelle.

[Coast::watchmanPresent](../game/rooms/costa.hpp) controla tanto el dibujo como la detección de clics. El motor usa las tres pruebas adquiridas y la posesión de la carta al finalizar la secuencia del [muelle](../game/cinematics/muelle.hpp). Esta equivalencia cubre el regreso jugable al mirador. No representa por separado el intervalo de la cinemática entre la partida del barco y la entrega del objeto.

## Hablar y mirar

OC 498 asigna Hablar como acción predeterminada en 0027, inicia LS 202 de la sala 38 en 0023 y comenta en 002D que el vigía parece dormido al mirarlo. Este LS 202 es distinto del que anima la partida del barco en la sala 83.

LS 202 del mirador comprueba en 0005 la variable 195. Si aún faltan pruebas, salta a 00DB y conserva las ramas de conversación iniciales. Con las tres pruebas, el bit 459 distingue las dos respuestas sobre la gobernadora.

- En 0011–007B se activa el bit, Guybrush hace la pregunta y el vigía responde en dos páginas. Las claves son `askGovernor` y `lostGovernor`.
- En 007E–00D8 el vigía contesta directamente con las tres páginas de `alreadyAnswered`. Ambas rutas terminan sin abrir el menú anterior.

[Conversation::begin](../game/dialogues/vigia.hpp) selecciona esas [frases editables](../game/dialogues/vigia.json). La [partida](../game/partida.hpp) conserva `governorAsked` para recordar la primera pregunta.

## Doblones del inventario

La sala 38 también contiene OC 497. Es un objeto de inventario. En 002E–0062 Mirar distingue un doblón de varios. En 006A–007E la operación 250 suma los ingresos y resta los gastos. Si aumenta el saldo neto, el bucle de 0085–0094 borra siete marcas, los bits 29 a 35. En 009B–00D0 el objeto deja de pertenecer al jugador con saldo inferior a uno. Con saldo positivo se actualiza el nombre en singular o plural y se asigna al protagonista.

[Purse](../game/objects/doblones.hpp) calcula el saldo y el nombre, y [Coast](../game/rooms/costa.hpp) oculta la entrada a cero y muestra la descripción al examinarla. La partida conserva el saldo y las siete marcas. La correspondencia es parcial. El motor representa la propiedad mediante la disponibilidad en inventario, sin reproducir el propietario 14. Queda verificar cada uso de las siete marcas y el reenvío general del verbo Usar al otro objeto en 0063.
