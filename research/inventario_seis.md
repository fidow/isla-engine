# Las seis filas del inventario

[Ramas del inventario en la carpa](fidelidad/cierre-duelos.md#r103) · [uso de la tinta con objetos y escenarios](fidelidad/cierre-mar.md#r65).

Los guiones comunes de LF 10 están en el disco 1. Los desplazamientos de instrucciones se dan en hexadecimal. Las posiciones son píxeles de la pantalla de 320 × 200.

## Posiciones y atajos

SC 1 carga las abscisas en 03F7 y las ordenadas en 0402. SC 22 selecciona la fuente 1 en 0000 y crea los rótulos en 023A–02BC con color 5 y resaltado 13. El número corresponde al puesto visible y cambia de objeto al desplazarse.

| Tecla | Verbo | Variable del objeto | Posición |
| --- | --- | --- | --- |
| 1 | 101 | 134 | (176,152) |
| 2 | 102 | 135 | (176,160) |
| 3 | 103 | 136 | (176,168) |
| 4 | 104 | 137 | (176,176) |
| 5 | 105 | 138 | (176,184) |
| 6 | 106 | 139 | (176,192) |
| Q | 107 | Retroceder una fila | (149,153) |
| A | 108 | Avanzar una fila | (149,176) |

En 02D6 y 02F4, las flechas usan colores 1, 9 y 8 para normal, resaltado y atenuado. La superior combina los glifos 1–2, 5–6 y 7–8. La inferior usa 9–10, 5–6 y 3–4. Cada glifo mide 8 × 8, de modo que las dos imágenes de 16 × 24 comparten la línea 176. En 0312, la frase de acción es el verbo 100, centrado en (160,144) y de color 3.

## Desplazamiento y altas

SC 1 instala SC 9 en 0628 como guion de inventario. La variable 118 cuenta los objetos que quedan por encima de la primera fila. El número de objetos es el del protagonista actual.

* En 0000–0043 SC 9 corrige los valores negativos y vuelve a cero con seis objetos o menos. Si hay más de seis y recibe un argumento distinto de cero, va al último grupo de seis. En cualquier otro caso limita el desplazamiento al máximo posible.
* En 0048–007A vincula las seis etiquetas y las apaga. En 0084–00BE consulta `findInventory` para los puestos 1 a 6 más el desplazamiento. Guarda cada resultado en las variables 134 a 139 y activa solo los puestos con objeto.
* En 00C5–0105 muestra la flecha superior si el desplazamiento es positivo y la inferior si quedan más de seis objetos contando desde la primera fila visible. Las apaga cuando no sirven. Con siete objetos se alterna entre 1–6 y 2–7.

La referencia local de SCUMM en `script_v5.cpp` llama a `runInventoryScript(1)` al recoger. En `object.cpp`, para esta versión, cambiar propietario o nombre pasa cero. En `script.cpp` ese argumento llega al primer parámetro de SC 9. Por tanto, recoger lleva al final y retirar conserva la posición mientras sea posible. SC 17 en 004E–005B restaura los verbos y llama a SC 9 sin argumento antes de reanudar SC 23.

## Clic, teclado y puntero

SC 4 en 030D–0328 resta o suma **una fila** y encadena SC 9 sin argumento. En 032B–036C, si el verbo sigue siendo Ir a, ignora los puestos 101–106. En otro caso resta 101 al identificador de puesto y lee la variable correspondiente. Si hay preposición en 110 actualiza el segundo objeto (109). De lo contrario actualiza el primero (108). En 0411–0451 espera al complemento cuando lo necesita y envía la orden completa.

La sugerencia puede cambiar el verbo antes de ese control. En 0000–001B, con dos botones, el secundario adopta la sugerencia de 181 cuando existe y no hay preposición. En modo de un botón, 001E–002F exige primer objeto, sugerencia e Ir a.

SC 23 en 0007–0024 detecta el inventario bajo el puntero con `x > 168` e `y > 152`. El índice es la división entera de `y − 152` por 8. Por eso la primera fila de detección empieza en 153 aunque se dibuje en 152. En 00CC–0110 evita repetir el primer objeto como complemento y, con Ir a, descarta como primer objeto lo que ya se posee.

Esta detección del puntero tiene un alcance distinto al clic. En la referencia local, `verbs.cpp` usa `findVerbAtPos` para los rectángulos de los rótulos activos. `checkExecVerbs` trata la tecla de un rótulo activo como un clic primario sobre él. Los códigos de teclado de SC 22 son 49–54, 113 y 97.

## Orden de recogida a bordo

La secuencia se deduce de los listados de las salas 7, 8, 14 y 19. Los desplazamientos de la tabla son hexadecimales.

| Sala y bloque | Tramo | Efecto |
| --- | --- | --- |
| 7, OC 81 y 88 | 002C–002F y 0030 | Recoger la pluma permite alcanzar la tinta. |
| 7, OC 89 y 80 | 00A4 y 0042 | El cajón entrega el libro. Su lectura entrega el marcapáginas. |
| 7, OC 83 | 00AF y 00DF | Primero se incorpora el papel 91 y después la canela 904. |
| 14, OC 182 | 0037–003D, 00CD–00D3 y 015E | El premio 175 ocupa la posición siguiente a la caja y queda oculto con propietario 14 hasta abrirla. |
| 14, OC 179 | 01FB y 0203 | El fuego devuelve 951 a su propietario o lo incorpora por primera vez. |
| 8, OC 94 y 19, OC 265 | 0041 y 006C–0070 | La pólvora 105 sale del inventario al cargar el cañón. Tomar otra porción vuelve a añadirla. |

El motor compara los identificadores antes y después de cada acción. Los objetos que permanecen en la bolsa conservan su posición. La cocina muestra el premio al terminar de masticar y lo sitúa inmediatamente después de la caja.

**Corregido y contrastado con el original.** Al mirar el baúl abierto, [OC 83](fidelidad/mar.md#camarote-tras-registrar-el-baúl) incorpora el papel al imprimir la primera frase. A velocidad inicial, el texto termina en el paso 72. La espera de 00B7 se resuelve en el 75 y comienza el gesto 11. Tras la demora de 20 unidades se recupera la pose 3 y entra la canela en el paso 87 con la segunda frase. El inventario se desplaza una fila con cada recogida.

La [sonda del camarote](camarote_vga.py) coteja 52 muestras de la secuencia con `prueba_sopa --botin`. La [prueba del motor](../tests/sopa.cpp) también adelanta el primer aviso mediante clic o Escape, intenta cambiar de sala durante el gesto y verifica que el guardado queda bloqueado hasta que termina el diálogo. Al volver a cargar, 91 precede a 904 y mirar de nuevo muestra el baúl vacío.

El sufijo opcional `@CARGO posición cantidad ids…` de ISLA 23 guarda solo las nuevas recogidas que siguen presentes a bordo. La posición −1 indica la vista por páginas. Las demás posiciones son desplazamientos de la lista desde cero. El lector comprueba los límites, la propiedad y las repeticiones. En partidas antiguas sin historial, la lista parte del orden de las páginas. El orden de tierra se conserva mediante [@MELEEORDER](#orden-de-recogida-en-mêlée).

## Aplicación en Mêlée

Las páginas y la lista comparten el inventario de cada escena. Cada entrada conserva su página y su área original para que las dos vistas ejecuten la misma acción. Los objetos que ocupan el mismo sitio en varias páginas se muestran una vez. Los alimentos mantienen los índices locales 0, 1 y 2, que la línea de órdenes traduce a 331, 333 y 378. El índice cero corresponde a la carne y sigue siendo una selección válida cuando se oculta al desplazar la lista.

La extensión opcional `@MELEELIST posición` de ISLA 23 guarda el desplazamiento de la lista de Mêlée. Al pasar al barco se conserva la vista y se limita el desplazamiento en función del número de objetos disponibles. El orden de las páginas de Mêlée sigue siendo la base de la lista.

## Aplicación en la isla

La vista de seis filas usa los identificadores de los objetos y conserva la página y la fila que necesita cada acción. Los cinco [plátanos](platanos.md) corresponden a 273, 274, 275, 298 y 299. El objeto 683 es la tarjeta, el 292 agrupa los mensajes y el 163 es la piedra. SC 101 en 04FD y 0504 entrega la cabeza 311 y el collar 312. El cambio de nombre del collar mantiene su identificador, como la raíz y la botella conservan el 783 en SC 103.

SC 171 establece los colores 4 y 12 para los nombres y 12 y 6 para las flechas subterráneas. SC 172 recupera 5 y 13 para los nombres y 1 y 9 para las flechas. El juego distingue el objeto seleccionado del equipo del navegante, que puede permanecer resaltado aunque no se esté formando una orden.

En las partidas ISLA 23, la marca opcional `@ISLANDLIST` entre el estado del primer plátano y `MONO` contiene el desplazamiento de la lista. Solo se valida su límite superior una vez reconstruidos los objetos disponibles. Desde 0.62.53 el campo opcional `@ISLANDORDER cantidad ids…`, situado justo antes de `MONO`, registra las recogidas de la isla, tanto en modo lista como en modo páginas. Tras reconstruir el estado de cada puzle, el lector rechaza duplicados y objetos ausentes. Para partidas sin historial, la base sigue siendo el orden de las páginas sin huecos.

### Recogidas y puestos reservados

En la playa, EN de la sala 20 en 00A5–00AF reserva los objetos 277 y 292 con propietario 14. SC 93 en 00BE y SC 163 en 001A cambian su propietario. El juego coloca la llave y los memos después del equipo inicial y antes de las recogidas posteriores. Así, aunque SC 164 recoge la piedra en 0048 antes de llamar a SC 163, la primera nota aparece delante de la piedra.

OC 278 de la playa y OC 309 de la aldea entregan las frutas en orden de identificador. En la sala 80, LS 200 deja a la vista la bala y la pólvora. LS 201 en 000B recoge cada objeto por separado. SC 101 en 04FD y 0504 entrega primero la cabeza y luego el collar. SC 103 en 0572 cambia el nombre del objeto 783 al convertir la raíz en botella sin cambiar su puesto.

`game/objects/inventario_isla.hpp` compara las posesiones antes y después de cada entrada o paso del juego. Solo reconstruye el historial cuando cambian los objetos. El estado de los puzles sigue determinando qué hay en la bolsa.

## El equipaje después del vuelo

SC 104 de la sala 19 en 0114–0148 retira 105, 95, 670, 449, 331, 81, 904, 91, 92, 108, 175, 183, 182 y 951. OC 176 de la cocina en 013B y 01DD registra el uso de tinta y mentas sin retirar esos objetos. El orden de los supervivientes se reconstruye a partir del inventario del barco y se coloca antes de las reservas de EN 20 y las recogidas de la isla.

En ISLA 23, `@LANDEDBAG cantidad ids…` conserva la parte del historial de a bordo que supera el vuelo. Solo el libro 80 y la tinta 88 pueden figurar como nuevas recogidas del barco. Los demás objetos conservados ya estaban al embarcar. La marca es opcional, de modo que siguen cargando las partidas de isla sin historial de navegación.

SC 93 de la sala 20 en 0183–01F6 anima la entrega a Herman durante dos ciclos, retira 409 y muestra dos frases. La marca `@MINTGIFT` distingue el regalo posterior de la compra y del uso de las mentas en la receta. No modifica el estado del intercambio de la llave.

## Orden de recogida en Mêlée

En LF 41, LS 213 (00CB) cambia el dueño de la carne (331) a 13 y LS 214 (0007) la devuelve al jugador. La prueba de cocina recoge el pescado mientras se cuece la carne. Al recuperarla, debe aparecer antes del pescado.

Cuando una sola acción entrega varios objetos, el orden también importa. En LF 53, LS 210 (04A7) entrega 892, 890, 891 y 889 al saltar la escena. En LF 59, SC 56 (250C y 251F) entrega la tarjeta (683) antes de la brújula (800) cuando corresponden ambas. En LF 83, LS 200 (0C25, 0C2C y 0C33) añade los folletos 859, 860 y 861 después de las pertenencias de tierra.

`@MELEEORDER` guarda la cantidad y los identificadores originales en orden de adquisición. La carga rechaza repeticiones e identificadores ajenos al inventario. En el barco se conservan solo los que viajan y se aplica después el orden de las recogidas de a bordo.

## Control reproducible

`python -B research/inventario_seis.py` compara SC 9 completo y los tramos relacionados de SC 1, 4, 17, 22 y 23 contra los discos de `MONKEY`. Comprueba los listados de los seis rótulos y las dimensiones de los glifos en `assets/fonts/1.json`. La entrega de eventos del intérprete se estudió en el código de referencia y queda fuera de ese control estático. El [ensayo de SC 4 y SC 9 con eventos preparados](fidelidad/comercio.md#órdenes-del-inventario-y-sugerencias-del-cursor) mide la conservación de la selección y los límites de desplazamiento.

[Uso de la tinta tras desembarcar y guardado de las respuestas del río](fidelidad/mar.md#r65-y-r69-tinta-en-tierra-y-pétalo-en-la-cocina).
