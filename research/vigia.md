# El vigía entre el mirador y el muelle

[Clases, apellido y moneda en el despachador](fidelidad/mirador.md#199--vigía-clases-apellido-y-moneda).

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

[Purse](../game/objects/doblones.hpp) calcula el saldo y el nombre, y [Coast](../game/rooms/costa.hpp) oculta la entrada a cero y muestra la descripción al examinarla. La partida conserva el saldo y las siete marcas. La correspondencia es parcial. El motor representa la propiedad mediante la disponibilidad en inventario, sin reproducir el propietario 14. La [sonda del vigía](vigia.py) comprueba las siete posiciones en SC 56 y el reenvío en 0063 con siete objetos. El astillero comparte estas marcas y vuelve a admitir la oferta de efectivo al aumentar el saldo.

## El apellido de Guybrush

En la sala 38, LS 202 consulta el bit 108 en 0338. Cuando el vigía ya conoce al protagonista, 033D llama a SC 141 y 0340 imprime la cadena 30. En la sala 53, LS 217 llama al mismo guion en 003B y el sheriff usa esa cadena en 003E. Los dos textos conservan sus propios marcadores, `{apellido}` y `{texto_30}`. La [función C++](../game/dialogues/apellido.hpp) calcula el nombre una sola vez por intervención, incluso si una traducción repite el marcador o lo omite.

En la sala de archivo 10, SC 141 parte de Threepwood. Cambia la consonante en 000E, la parte central desde 008A, la terminación desde 00F7 y la letra final desde 0132. Cada llamada usa respectivamente 8, 6, 4 y 4 posibilidades. El carácter @ oculta una letra sin cambiar los índices de las escrituras posteriores. Se elimina al terminar. Con los registros iniciales, los índices 1, 4, 3 y 0 producen Threewink.

En LS 202 las esperas de 06A6 y 0C76 repiten una llamada con dos posibilidades hasta recibir la selección en Var 193. La lista inicial de saludos queda fuera de estos bucles. En 0DCB se decide si añadir la réplica después de corregir al vigía. El motor calcula tres pasos por ciclo de espera como en los menús de esgrima. Desde 0.62.100 la llamada de 033D espera a que termine «¡Socorro!» en 0336 y la de 0DCB espera a que termine «Ah, sí.» en 0DC9. Si se interrumpe antes, 0321 desvía la ejecución a 0EAB y se omite la llamada pendiente. Se han cotejado 61 ciclos consecutivos en cada bucle con el despachador y la semilla inicial. El ensayo inyecta la respuesta, por lo que la latencia física del teclado queda fuera.

En la mansión, LS 217 coloca al sheriff en (89, 94), cede el turno en 002E y 002F y espera en 0037 a que Guybrush termine de caminar hasta (100, 105). Si se interrumpe, 000F desvía la ejecución a 032C y se pasa al primer plano sin preparar las frases que faltaban. Las listas de excusas del sheriff (53, LS 217, 01E4) y de preguntas sobre el secuestro (83, LS 203, 03C2) repiten la misma consulta de Var 193 que el vigía. [ReplyWait](../game/dialogues/espera.hpp) comparte la cadencia entre estas listas.

Las partidas conservan el campo antiguo del vigía para leer y volver a guardar su valor. Las decisiones nuevas avanzan los dos registros guardados con los duelos, también antes de la clase. No se puede inferir el historial completo de llamadas de una partida anterior.

### Comparación de SC 141

Ejecutar desde la raíz en PowerShell después de compilar las pruebas de Windows, con la copia original en MONKEY.

```powershell
build/isla-windows-x64/Release/prueba_pueblo.exe --apellidos | Set-Content -Encoding ascii build/apellidos.txt
python -B research/apellidos.py build/apellidos.txt
```

La [prueba independiente](apellidos.py) recorre las ramas y escrituras de SC 141 a partir del disco y coteja los 768 casos con C++. Comprueba también las llamadas en ambas salas, los dos bucles de espera y la réplica opcional. Hay 272 resultados distintos porque algunas ramas sobrescriben letras y tres de los cuatro valores finales conservan la d. El juego y sus compilaciones funcionan sin esta prueba ni los discos.
