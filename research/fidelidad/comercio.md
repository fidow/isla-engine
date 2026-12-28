# Tienda, puente, astillero y casa de Meathook

[Órdenes con la cacerola y los doblones](cierre-comercio.md#r39) · [regreso del mapa del tesoro](cierre-comercio.md#r139) · [seguimiento del tendero](cierre-comercio.md#r143).

Las referencias de línea corresponden al ROADMAP anterior a esta revisión. Las comparaciones directas de [comercio.py](../comercio.py) ejecutan fragmentos del intérprete y los bloques de la copia local en memoria. La [sonda de objetos](../seleccion_dos.py) carga las habitaciones con la rutina original y consulta la selección de objetos. La comparación de guiones usa los listados y operandos extraídos. Las pruebas funcionales de [pueblo.cpp](../../tests/pueblo.cpp) y [ruta_comercio.hpp](../../tests/ruta_comercio.hpp) solo necesitan el juego editable.

Un ciclo corresponde a tres pasos nominales de 30 Hz con seis unidades de reloj. Las esperas variables continúan cuando el contador baja de cero. Las mediciones separan los ciclos de guion de la duración real al presentar imágenes y reproducir sonido en un equipo concreto.

## Reproducción

Desde la raíz, sustituir las rutas de los dos ejecutables por las del equipo. La aplicación y la prueba nativa no leen la carpeta del original. Las sondas de Python requieren la copia local en `MONKEY`, los listados de `src/salas` y las dependencias de investigación, incluido Unicorn. El ejecutable de seguimiento se compila como se indica en [cámara](../camara_actor.md#reproducción).

```powershell
build/isla-windows-x64/Release/prueba_pueblo.exe
build/isla-windows-x64/Release/prueba_stan.exe
python -B research/comercio.py build/isla-windows-x64/Release/prueba_pueblo.exe
python -B research/camara_actor.py --anchas build/seguimiento.exe
python -B research/tienda.py --check
python -B research/seguimiento.py
python -B research/carla.py --check
python -B research/puente.py --check
python -B research/meathook.py
python -B research/escape_meathook.py
python -B research/stan.py
python -B research/astillero_luces.py
python -B research/zarpar.py
python -B research/preposiciones.py
```

Para conservar la salida independiente del motor se puede ejecutar `prueba_pueblo.exe --comercio > comercio.txt`. La sonda obtiene esa misma salida en memoria y falla en la primera diferencia. Las pruebas que adelantan diálogos con clics miden el orden de las operaciones y las esperas que permanecen tras omitir el texto.

Como prueba funcional web, con Chromium de Playwright y el juego servido en `http://127.0.0.1:8138/`, ejecutar también los siguientes recorridos.

```powershell
python -B tests/tendero.py
python -B tests/campanilla.py
python -B tests/tienda.py
python -B tests/salida_tienda.py
python -B tests/puente.py
```

En la compilación web comprobada, el cruce del arco conserva los 84 píxeles cotejados del tendero. La campanilla cubre la primera llamada y la vuelta tras el recado. La prueba reconoce los 633 píxeles del comentario 5 antes y después de recargar. En una ejecución el texto reanudó con 37 de los 42 pasos guardados y la espera siguiente bajó de 543 a 538 en esos mismos cinco pasos. El recorrido del puente detectó aparición y retirada del aviso, el consumo del arenque, la llegada al gimnasio, las dos cartelas, sonido y restauración de la partida. Son pruebas del motor web y sus recursos. Las comparaciones directas de la copia histórica se detallan aparte a continuación.

## 89 y 151 · Casa de Meathook

| Comprobación | Estado y evidencia |
|---|---|
| Persecución tras el insulto | **Corregida y probada.** En SC 60, 17CA–17EC, la última frase coincide con la carrera de Meathook desde (155,129) hasta (145,129). Las órdenes hacia 477 salen en los pasos 9 y 15. `check_house` compara posición y mirada cada ciclo con la rutina de marcha. Cuando Guybrush alcanza (94,109) en el paso 42, Meathook está en (99,112). Se abre la puerta y la salida se produce un ciclo después. Antes ambos iniciaban a la vez el mismo recorrido al terminar el texto. |
| Cámara de LS 201 y SC 49 | **Corregida y probada.** Se ejecutan las dos condiciones originales y la rutina 1570 para las 480 abscisas de la sala en cada rama. Con borde 160, en X 240 queda quieta y en 239 retrocede a 152. El juego usaba un umbral aproximado. Coinciden las 960 decisiones de disparo y borde. |
| Acceso manual a 477 | **Comparado en los dos estados habituales.** `findObject` devuelve 477 en sus 48 celdas, tanto abierto como cerrado. Su extremo derecho es X 111. Queda fuera de la vista cuando se cede el control, incluso en la primera franja de retroceso en que se inicia LS 207. Al entrar y al despedirse el guion controla a los actores. El ensayo funcional de los verbos de 477 parte de un estado de prueba con la puerta al alcance. No se halló un intervalo jugable para activarlos en los dos casos medidos. |
| Retirada y despedida | **Corregidas y probadas.** [Guiones y prueba de salida](../meathook.md). LS 207 abre durante dos ciclos y LS 205 espera 33 pasos para el regreso del anfitrión. La primera frase final espera a Meathook y a la cámara. Guybrush aún puede caminar y su réplica espera a que llegue. La prueba nativa comprueba esos estados, el cierre exterior, las doce acciones y la vuelta por el cable. |

**Límite.** Se reproducen las órdenes y la marcha con coordenadas de entrada controladas. No se capturó una partida continua con la entrada del ratón entre instrucciones del intérprete. La sonda permite concluir sobre visibilidad y disparo de LS 207 en las dos ramas estudiadas. No confirma el aspecto de cada botón pulsado en una pantalla original ni la superposición exacta del texto durante la carrera.

## 113 · Tienda

| Comprobación | Estado y evidencia |
|---|---|
| Ausencias al entrar | **Coincidente con generadores igualados.** EN 30, 00A1, da las mismas 5 ausencias en 40 visitas desde la semilla de prueba 7919. `check_visits` escribe en ambos registros del intérprete el estado expandido de cada visita. [tienda.py](../tienda.py) comprueba por separado la ausencia forzada durante SC 64. |
| Saludo, campanilla y primeras órdenes | **Corregidos y probados.** LS 200 espera 33 pasos. LS 207 incorpora al tendero en el paso 33 y permite la intervención en el 51. El saludo iniciado se conserva al pedir conversación. Se comprueba también el caso de pedirla durante la espera, la interrupción del seguimiento y la omisión de texto. Las esperas se miden con el reloj original. El solapamiento de clics se prueba en C++. |
| Vuelta al mostrador | **Corregida y probada.** LS 207 tarda 30 ciclos de marcha y un giro desde (80,126). Para LS 204, `check_shop` compara los tres tramos del tendero de 15, 11 y 4 ciclos, el giro y los 21 del comprador. En la prueba se adelanta el reproche en el paso 46. El tendero puede reclamar al llegar y el menú espera al comprador hasta el paso 109. |
| Comentarios al curiosear | **Corregidos y probados.** LS 212 espera 453 pasos y después entre 303 y 603 en incrementos de 30. La sonda ejecuta las escrituras originales de los bits 324, 98 y 99 y compara 40 elecciones para cada una de las ocho combinaciones. Coinciden los 320 índices de frase, los intervalos y el consumo de sorteos. |
| Devoluciones sin pagar | **Corregidas y probadas.** Antes desaparecía la deuda al pulsar una respuesta. En LS 211, 0681–06C9 y 09F7–0A44, Guybrush camina hasta la espada en (232,127) o sube hasta la pala en (155,77). La pieza reaparece al iniciar la acción 10. Tras tres ciclos vuelve al mostrador (232,135), se retira la pieza del inventario y se muestra la última frase. La espada requiere 4 ciclos de ida, 3 de gesto y 7 de vuelta incluido el giro. La pala requiere 60, 3 y 61, con la mano levantada solo durante los primeros 2 ciclos del gesto. Son 42 y 372 pasos nominales desde el inicio de la marcha. |

`check_restock` ejecuta la marcha del original y las cesiones de LS 211, lee los operandos de pose, estado y propiedad y compara las 138 muestras de `checkRestock`. La sonda omite la impresión y la animación del traje. La prueba nativa coteja el fondo compuesto de la tienda al reponer el objeto, impide guardar a mitad del recorrido y comprueba la omisión en la ida, el gesto y la vuelta sin cobrar. El dibujo de la mano y el instante de pulsación de la tecla de salto en el original quedan fuera de esta medición.

En Web 1.2.1, [salida_tienda.py](../../tests/salida_tienda.py) prepara 70 doblones y un artículo sin pagar en cada ensayo de devolución. Distingue el tapado y la reaparición de 14 píxeles de la espada fuera de la silueta de Guybrush y de los 136 que cambian en la pala. Comprueba las dos respuestas del tendero por artículo, la vuelta del menú y la carga del guardado con el mismo saldo en (232,135), mirando a la derecha y sin el artículo. Las capturas se regeneran en `build/salida-*.png`. [tienda.py](../../tests/tienda.py) recorre la compra desde 378 hasta 303 doblones, la devolución rechazada de la pala pagada y su uso en el tesoro.

**Límite.** La semilla de tienda se guarda por separado. Igualar los dos registros al inicio de cada sorteo acredita esa selección, pero no predice la sucesión de ausencias tras consumir aleatorios en otros guiones. Los clics que solapan el saludo se simulan en el motor porque la sonda de tiempos omite el tratamiento de entrada y la impresión de voz.

## 123 · Inventario de Stan

**Guiones contrastados y discrepancias corregidas con prueba.** [stan.py](../stan.py), [zarpar.py](../zarpar.py) y [preposiciones.py](../preposiciones.py) permiten revisar los textos, los verbos y la negociación. `checkStanObjects` prueba estas rutas mediante clics, con partidas preparadas del barco y de la isla.

| Objeto | Resultado y cobertura |
|---|---|
| Tarjeta 683 | SC 56 entrega hasta cinco copias y rechaza el sexto intento. Se conserva la cuenta al guardar. Usarla con la chimenea 329 consume todas tras la frase y los dos ciclos de gesto. Durante el gesto se impide guardar. Volver a Stan repone la tarjeta sin duplicar la brújula. |
| Brújula 800 | Se puede seleccionar en la sala 59 antes de recogerla. La clase 24 la retira después. Antes de zarpar apunta hacia Stan. OC 872 escribe 3 en Var[276] ya en el mapa y EN 83 inicia LS 200. Desde el barco y en la isla apunta hacia Mêlée. LS 203 de la aldea responde con tres intervenciones, de los actores 5, 4 y 5, y la conserva. |
| Folletos 859, 860 y 861 | Usar muestra directamente cada título en ambas etapas. En la aldea 859, 861 y la tarjeta obtienen la respuesta común. El 860 recibe otra antes de la promesa. Solo este último permite la entrega de la guía después de la promesa. |
| Coste de los extras | **Coincidencia directa para la primera negociación.** `check_extras` ejecuta 54 instrucciones de SC 56 desde 01C4 y las siete lecturas indexadas de 3199. El coste de las luces parte de cero en Var[208], seguido de seis rebajas de 450. La oferta pasa de 10.000 a 7.300. |

**Comparación directa y límite.** `check_gifts` ejecuta en SC 56 los dos umbrales de entrega con las seis cuentas de 0 a 5 y comprueba la puesta a cero en OC 329. Ejecuta OC 800 con tres valores de Var[276] y el bit 453 a cero. La ruta de OC 872 a EN 83 confirma la condición al zarpar. LS 200 y SC 119 no modifican esas variables. En LS 203 inyecta los cinco objetos en cada una de las dos ramas, antes y después de la promesa, y comprueba a qué respuesta o llamada conducen. No reproduce cada entrega en una partida histórica que conserve los contadores, las clases y todos los propietarios entre capítulos.

### Precio de las luces de Stan

**Coincidencia directa con el estado inicial.** En [`check_extras`](../comercio.py), Var[208] vale cero al cargar la imagen local. En SC 56, los 54 despachos de 01C4 a 0234 escriben 450 en los índices 1 a 7. El diálogo recorre del 0 al 6. La sonda ejecuta las instrucciones de quitar (3199), reponer (2F97) y avanzar de opción (31CD–31D9). Al quitar los siete extras la oferta queda sucesivamente en 10.000, 9.550, 9.100, 8.650, 8.200, 7.750 y 7.300 doblones. Al incluir las luces sigue en 7.300 y al incluir los otros seis vuelve a 10.000. Las siete rebajas coinciden con la traza de `prueba_pueblo --comercio`. [La prueba de Stan](../../tests/stan.cpp) recorre las 128 combinaciones dos veces y vuelve a incluir todos los extras.

**Límite.** El cero procede de la memoria inicial. Al escribir 137 como control antes de 01C4, SC 56 conserva ese valor y descuenta 137 al quitar las luces. La sonda elige las acciones directamente y no carga una partida histórica que haya podido modificar Var[208] con anterioridad. El control inyectado no demuestra que esa situación sea alcanzable en partida. El [letrero de la puerta](#159--astillero) es otra comprobación.

### Impresiones en blanco de SC 56

**Comparación directa.** `python -B research/fuentes_comercio.py` dibuja el saludo de Stan (002D) y ejecuta por separado cada impresión de un espacio (00FA, 0493 y 3E6C). En las tres se borran los 382 píxeles previos y la máscara queda vacía. El contador interno conserva 63 unidades. El siguiente despacho corresponde a mover a Guybrush (00FF), mover a Stan (0498) o animar a Guybrush (3E71). Ninguna de las tres instrucciones siguientes espera el mensaje. Los retardos de 30 unidades en 0114 y 04AF aparecen después del cambio de posición. La [sonda](../fuentes_comercio.py) verifica el borrado en un fondo uniforme y los destinos inmediatos, sin cronometrar el salto completo de la escena.

## 139 · Puente

**Corregido y probado.** [Secuencia y direcciones](../puente.md). `check_orders` ejecuta LS 202 con cinco pares de parámetros hasta la transferencia a SC 2. Usar con el repelente conserva el verbo en los dos órdenes. Con el arenque se convierte en Dar al duende. Usar el duende solo se resuelve como un ofrecimiento fallido. La inversión de los argumentos a nivel de guion no implica que la interfaz ofrezca siempre dos casillas.

`check_toll` ejecuta el temporizador de los 16 caracteres del aviso. Da 108 unidades, 18 ciclos y 54 pasos a velocidad normal. Los cuatro plazos de LS 203 miden 123, 153, 183 y 213 pasos. La prueba abre las áreas 1 y 2 y compara los 28 ciclos de marcha hasta el camino 636. Las acciones 8–14 de LS 205 duran 225 pasos. Las siete acciones y las dos anteriores suman 113 ciclos de muestra y 580 pares de capa e imagen del traje 20. Coinciden con las celdas entregadas al dibujante original. Los giros de salida ocupan 60 pasos.

**Límite.** La comparación se hace antes de pintar y omite la espera voluntaria de la voz entre las acciones 6 y 7. Se comprueban las capas activas, la orientación, el temporizador y la cadencia. No se dispone de una captura continua de los píxeles finales de la cara con la voz y el texto simultáneos.

### Saldo exacto del entrenamiento

**Coincidencia directa.** [`check_training`](../comercio.py) ejecuta SC 57, de 0A5D a 0AAC, con cuatro saldos preparados. Con 29 y 30 doblones el menú conserva su fila y tecla en 145 y 49. Con 31 y 60 pasa a 153 y 50 tras crear la opción de pagar. SC 57 llama a OC 497 en 0BC7 con el verbo 250 y los importes 0 y 30. La sonda pasa esos operandos a OC 497 y ejecuta la cuenta en 006A–007E. Quedan 1 y 30 doblones. El ensayo se limita a la condición y el cálculo, sin simular la selección ni el dibujo de la opción. [La prueba nativa de pueblo](../../tests/pueblo.cpp) comprueba por separado la ausencia de esa opción con 30 y el momento del cobro con 31.

## 143 · Seguimiento del tendero

**Corregido y probado.** [Ruta de SC 64](../seguimiento.md). `check_guide` compara la marcha original del actor con el caminante de Isla en las doce etapas, en el orden de la tabla de la nota. Son 10, 32, 185, 28, 10, 4, 7, 10, 9, 5, 40 y 103 ciclos. Coinciden las 443 posiciones y orientaciones, incluidos los cambios de dirección. Fuera del mapa se aplica velocidad (8,2) y en él (2,2). En 218, 215 y 217 se suman cuatro cesiones de retirada por escena, 12 pasos cada una. La prueba nativa guarda y reconstruye la marcha en curso, incluido el cartel. Las partidas anteriores sin la marca de ritmo terminan el tramo en su cadencia anterior.

**Visita y mapa corregidos con prueba.** `check_visit` coteja los 34 ciclos hasta el escondite y los 14 de la salida sin áreas de SC 121. El interior aparece en el paso 21 de la pausa y el saludo en el 27. Tras volver al exterior se acepta una orden del jugador mientras el tendero espera. En el paso 33 se ordena su salida, en el 66 se devuelve la cámara al protagonista y en el 75 llega a (475,83). Al abrir el mapa de baile, SC 120 carga la sala 63. EX de 34 corta entonces el tema de seguimiento. La prueba nativa coteja primera lectura y repetición desde 34 y 35. El cambio musical se verifica con los listados y el estado del motor.

**Límite.** La sonda toma las áreas activas y el desplazamiento de los objetos de las variantes editables del bosque. Para la variante 209 abre el paso entre las dos órdenes. No incluye en esos 443 ciclos la animación del cartel, las cargas de sala, el movimiento de cámara de la visita a Carla ni la música. Las ramas de SC 121 y el atajo tienen pruebas de estado separadas en [carla.py](../carla.py) y [seguimiento.py](../seguimiento.py).

## 149 · Cámara de las salas anchas

**Coincidencia directa del componente.** [camara_actor.py](../camara_actor.py) lee las anchuras de las cabeceras HD y ejecuta 1570 del intérprete en las 26 salas de más de 320 píxeles. Con los límites completos y ambos estados de seguimiento coinciden 1.508.928 combinaciones de sala, posición, encuadre y seguimiento. Se comprueba además la permanencia del borde los dos pasos posteriores.

**Límite.** El barrido inyecta la posición del actor y el encuadre. Los cortes de cámara, los límites que impone cada escena y las panorámicas dirigidas no se deducen de este ensayo. [El muelle y el claro](../camara_actor.md) y la casa de Meathook tienen controles separados. Para el cable, las posturas y las órdenes sonoras véanse [postes](../postes.md) y [controlador de audio](../audio_ad.md). El contraste acústico requiere la salida del mezclador y queda separado de la prueba de cámara.

## 159 · Astillero

| Comprobación | Estado y evidencia |
|---|---|
| ¿Quién inicia las luces de la puerta? | **Limitación concreta.** [astillero_luces.py](../astillero_luces.py) comprueba las llamadas directas, las cinco llamadas por variable y la instalación y retirada de controladores. Solo se encontraron los dos reinicios de LS 202, en 0034 y 0068, en la sala 59. Los arranques directos de otras salas no ejecutan este guion local. Falta una traza continua del despachador en todas las entradas a 59 para descartar un origen adicional. Se conserva el acceso por F8. Ambas ramas de espera sí se midieron en el intérprete y se corrigieron a 6, 9 y 12 pasos. |
| Banderines | **Corregidos y probados.** `check_flags` ejecuta 60 vueltas de LS 205, con centros de cámara a ambos lados de los umbrales. Se comparan las imágenes elegidas y el estado de los dos registros al terminar cada vuelta. Las decisiones duran tres pasos, 180 muestras en total. El motor antes sorteaba en cada paso. |
| Clics en barco y accesos | **Corregidos y probados.** El orden de los bloques de código rige la selección. Los accesos 681 y 680 y el barco 675 se solapaban en 28 casillas de 8 × 8 que seleccionaban otro objeto. Además, faltaba la casilla de la brújula. `check_selection` coteja las 1.440 casillas con la brújula y de nuevo tras recogerla. Las seis cesiones de cada cambio de nivel equivalen a 18 pasos. |
| Máquina de grog | **Corregida y probada.** Los tres ruidos escritos ocupan 9, 9 y 21 pasos, 39 en total. La cámara debe alcanzar la franja de destino antes del aviso sin monedas. El personaje se vuelve de espaldas a izquierda y a frente entre las dos páginas. La página en blanco al mirar carece de una espera posterior en el listado. |

**Límite.** El generador de banderines está aislado de los demás guiones. La sonda no mezcla sorteos de Stan con los de LS 205. La sonda de la máquina ejecuta la condición de espera de OC 671 con 321 centros posibles y el giro 246. Con destino 268, solo se puede continuar en la franja 264–271. La medición de sus ruidos omite el dibujo del texto. La [prueba del último espacio](#ranuras-de-la-casa-y-espacio-final-de-la-máquina) distingue la duración del contador interno de la tinta visible y la recepción del clic.

Los operandos y ejemplos de clic se detallan en [astillero](../astillero.md) y las vías de inicio revisadas en [luces](../astillero_luces.md).

## Órdenes del inventario y sugerencias del cursor

La [nota de órdenes](../ordenes.md) distingue SC 4, que decide si se envía la orden, de SC 12 y SC 23, que presentan la frase y el verbo sugerido. [cursor_dos.py](../cursor_dos.py) ejecuta las rutinas originales con estados controlados. Para reproducir las comprobaciones del original y la prueba nativa de [ruta_comercio.hpp](../../tests/ruta_comercio.hpp), ejecutar desde la raíz con las dependencias indicadas arriba.

```powershell
python -B research/cursor_dos.py
python -B research/preposiciones.py
python -B research/sugerencias.py
python -B research/inventario_seis.py
python -B research/comercio.py build/isla-windows-x64/Release/prueba_pueblo.exe
```

| Comprobación | Comparación directa y prueba funcional |
|---|---|
| Tintas de la orden | **Corregidas.** SC 171 y 172 cambian Var[357]. SC 12 usa 3 en reposo y SC 4 usa 11 al emitir una orden sobre un objeto. En la variante de las cuevas usa 4 y 12. SC 23 repone la sugerencia anterior a 2 o 4. `checkCursorOrders` compara los píxeles de los dos modos. En la tienda, al pulsar en 401 y apartar el cursor, se mantiene «Abrir puerta» hasta terminar la marcha. La prueba web distingue los 128 píxeles de la frase antes y después de enviarla. |
| Selección del inventario | **Coincidente en la lista de seis filas.** SC 4 distingue los doce casos de primer y segundo objeto de Dar. SC 9 conserva el verbo, los objetos y el enlace en 16 desplazamientos de Dar y Usar incluidos ambos límites. Los 24 botones habituales y del loro limpian los objetos al cambiar de verbo. SC 8 da el mismo enlace que la tabla editable en los 1.000 identificadores, con las clases iniciales. |
| Rutas de SC 4 | **Medidas hasta la decisión de envío.** Se prueban 16 combinaciones de botón, bit 547, verbo y objeto, los clics sobre el hueco, el título y el inventario al andar, la petición de hablar con Herman y el envío con cero, uno y dos objetos. Se comprueba que la orden incompleta espera y que el dueño del objeto impide caminar al inventario. La sonda se detiene antes de la marcha o de invocar el guion de la acción. |
| Prioridad de actores | **Comparación directa con superposición preparada.** La rutina 4924 elige el menor identificador visible dentro de la franja y de la altura. Se ensayan los 66 pares entre 1 y 12, los ocho píxeles de X 176–183, los dos extremos Y 93 y 138, ocultación y límites exteriores. Para Dar, SC 23 prefiere 408 y permite buscar un actor sobre 410. Si el primer actor carece de clase de entrega, descarta el destino. No vuelve a buscar otro actor. |
| Clases durante la historia | **Corregidas.** En 28, EN 0047 quita la clase de entrega al objeto 332 al sustituir a los piratas por el cocinero. SC 59, 08A1, le quita la de conversación. En 25, 972 acepta una ofrenda. El objeto 310 admite además conversación tras el regreso. Se prueban sus dos rectángulos de 63 casillas cada uno al retirar la clase de ocultación. La sonda comprueba también la entrada y salida del mono, las cinco visitas de Herman y su retirada, y la conversación con el fantasma 923. Las pruebas nativas cubren 332, 972, 310 y el mono. |
| Panel del loro | **Corregido.** OC 486 sugiere Abrir (1) mientras conserva la clase 6. Tras SC 49, 010B, sugiere el primero de los doce verbos especiales (18). SC 17 habilita 18–29 y SC 23 marca 18 con tinta 14. LS 208 restaura 1–13. La prueba nativa compara los doce botones y la frase en cada elección, con el puntero sobre el loro. |
| Puerta interior 713 | **Coincidente en ambos estados.** La entrada 90 de OC 713 sugiere Abrir solo si está cerrada. La entrada de paso en 003B tiene salida hacia 592 solo abierta. La prueba nativa prepara el interior mediante F8, abre con clic derecho, guarda, carga, cierra, vuelve a abrir y atraviesa hasta la otra cara. La sonda no comprueba el acceso ordinario al interior antes o después del entrenamiento. |

**Pruebas web del motor.** Sobre `http://127.0.0.1:8138/` con Chromium de Playwright se comprueban rótulos, resaltado, desplazamiento y posición tras cargar en los tres capítulos. En los ensayos de carga se aparta el cursor de la lista para distinguir la selección del resaltado al pasar el ratón.

```powershell
python -B tests/orden.py
python -B tests/sugerencias.py
python -B tests/orden_isla.py
python -B tests/lista_melee.py
python -B tests/lista_barco.py
python -B tests/lista_isla.py
python -B tests/meathook.py
```

**Límites.** Se leen los registros de verbos tras analizar los argumentos. La sonda omite la reserva de texto 9563–95D9 y el dibujo 90ED–9104. Las máscaras del solapamiento se escriben en memoria para probar cada par con las mismas coordenadas. Falta una captura continua de los actores cruzándose en el original para atribuir un resultado a una pose concreta. Los ensayos de SC 4 usan eventos ya entregados. No miden la repetición de teclas, los atajos de depuración ni la carrera completa hacia Herman. La vista por páginas de Isla Engine es propia. El contraste histórico de conservación de la selección se limita a las seis filas y sus flechas.

## Ranuras de la casa y espacio final de la máquina

```powershell
python -B research/ranuras_casa.py
python -B research/primer_plano_meathook.py build/isla-windows-x64/Release/prueba_debug.exe
python -B research/maquina_espacio.py
```

**Casa de Meathook. Corregida y probada.** [La sonda de ranuras](../ranuras_casa.py) prepara los tres guiones activos de la casa y ejecuta la llamada de SC 2 en 039A, la de OC 486 en 0059, la parada de LS 201, la congelación de SC 18, la limpieza al salir de la sala y las reservas de EN 50. En 69C8 recoge cada asignación antes de despachar manualmente las instrucciones que afectan a la ocupación. El asignador original recorre las ranuras 1 a 19 y toma la primera libre. En la ocupación de referencia, SC 2, OC 486, SC 49, EN 50 y LS 200 ocupan 4, 5, 6, 2 y 1, respectivamente.

Se ensayan las seis permutaciones de SC 23, LS 206 y LS 201 con 0 a 9 ranuras anteriores retenidas. Con 0, 1 o 2 huecos iniciales adicionales, en las 180 combinaciones LS 200 se procesa antes que SC 49. Con 3 huecos iniciales sucede lo contrario en las 60 combinaciones. Por ejemplo, las ranuras pasan a 1, 2, 3, 2 y 4. [El planificador](../primer_plano_meathook.py) confirma el retorno en el paso 141 para el primer ejemplo y en 144 para el segundo. La prueba nativa de [debug.cpp](../../tests/debug.cpp) coteja con el primer ejemplo los seis cambios de imagen y las 47 peticiones del efecto 7, además de Escape. La simulación omite los recursos que no cambian ranuras y no reproduce la ocupación de toda una partida. Son combinaciones controladas, no porcentajes de aparición. Véase [primer plano](../meathook.md#primer-plano-y-vuelta-a-la-escena).

**Máquina de grog. Coincidente en presentación e interacción.** [La prueba de OC 671](../maquina_espacio.py) carga las cuatro fuentes originales y ejecuta la impresión, la restauración de fondo y el reloj con un área VGA de 320 × 144. Como control positivo se imprime una frase con actor 255 de LS 222 de la sala 28, que deja 140, 607, 140 y 1.094 píxeles de tinta. El espacio de 00AE borra esa impresión y deja a cero la máscara. El fondo permanece intacto en las trece muestras de cada fuente, desde el ciclo 0 hasta el 12. OC 671 termina en 00B3 en el mismo ciclo. La cuenta de 63 unidades se agota en el ciclo 11 y la variable 3 refleja el borrado en el 12. SC 1 instala los controladores de escena y de verbos. En 0042 la llamada a SC 18 bloquea el cursor y la entrada del usuario. La prueba salta las seis páginas hasta 00AD. SC 19 restablece ambos controles antes de 00AE. Un clic de escena ya llega a SC 4 con los argumentos 2, 0 y 1 en el ciclo 0. La sonda se detiene a la entrada de SC 4 y omite la selección de superficie y el aviso de región sucia. La prueba funcional `checkMachine` en [pueblo.cpp](../../tests/pueblo.cpp) agota las seis páginas y emite la siguiente orden sin una séptima pausa. El motor omite la cuenta invisible. Véase [astillero](../astillero.md#oc-671).

## Selector de entrega

**R37. Activación reproducida con una orden preparada.** Ejecutar `python -B research/entrega.py`, `python -B research/selector_entrega.py` y `python -B research/ordenes_dos.py`. [Los tres controles](../entrega.md#activación-del-selector-10) separan las referencias de los listados, la selección real de SC 2 y los cuatro tiempos de SC 10. Las dos entregas preparadas de 333 alcanzan SC 10 a 31 y 40 píxeles. En cambio, cuatro clics de la carpa seleccionan LS 200 y sus ramas de aceptación y rechazo. El intérprete asigna 93 en cinco visitas de Herman y 202 para el mono. Al reinicializar al actor o retirar la clase desaparece la rama de entrega. No se encontró una partida ordinaria que ejecute SC 10 en estas rutas. Las pruebas del motor para el gesto y el cambio de dueño se describen en [órdenes](ordenes.md#r37-dar-un-objeto).

## Fuentes de voz y de menú

**Comparación directa.** `python -B research/fuentes_comercio.py` ejecuta la inicialización de los actores y las instrucciones originales de SC 1, SC 7 y SC 17. [La sonda](../fuentes_comercio.py) carga las cuatro fuentes de disco. No asigna de antemano una fuente al diálogo. Al entrar en ACAA registra el byte 563F de cada glifo. La inicialización 0AD0 deja 3DB4 + actor en cero. A37D copia la fuente del mensaje y usa la del actor si tiene una propia. Como control positivo se fuerza 3 en el tendero para una única frase y se obtiene 3 en los trece glifos.

En SC 17(5), 00C7–0151, los nueve verbos 120–128 nacen con 1 en 5980 + ranura. La fuente general vuelve a 2. B5EF conserva la 1 al dibujar cada opción. El segundo juego de opciones de SC 17 y el verbo Abrir de SC 22 se dibujan igualmente en 1.

| Sala y guion | Interlocutor, fuente 2 | Opción, fuente 1 | Guybrush, fuente 2 |
|---|---:|---:|---:|
| 30 LS 211 | 002D · 13 | 0068 · 28 | 0404 · 34 |
| 35 LS 218 | 005C · 35 | 0130 · 20 | 0674 · 44 |
| 59 SC 56 | 002D · 8 | 0571 · 37 | 227B · 8 |
| 37 SC 60 | 0046 · 5 | 0426 · 30 | 00FD · 3 |
| 35 LS 216 | 0565 · 38 | 0041 · 55 | 1AA7 · 49 |
| 28 LS 220 | 0035 · 57 | 02EF · 24 | sin muestra |

Cada celda indica la dirección hexadecimal y el número de glifos de la primera página. Las frases y las opciones se ejecutan por separado, con el actor en (160,122). LS 216 fija la posición en (110,40) y LS 220 en (140,40). Se conservan las tintas de los seis interlocutores, 13, 12, 13, 12, 10 y 14 en el orden de la tabla. Se omite la animación de boca. Las cifras no describen una ruta única de conversación.

**Correcciones y prueba del motor.** En el [ensayo nativo de comercio](../../tests/ruta_comercio.hpp), `checkTradeSpeech` verifica el recuento tras partir las frases según la posición. Se ejecuta con el argumento `--comercio` de la prueba de pueblo. El centro de cada actor se limita a 80–240. Cada espacio sustituido por un salto desaparece del reloj. La columna de tiempo refleja las unidades leídas en 5978 del original a velocidad ordinaria.

| Escena | Centro | Glifos tras el ajuste | Contador | Píxeles con contorno |
|---|---:|---:|---:|---:|
| Tienda, LS 212 en 0147 | 240 | 26 | 138 | 1.049 |
| Regreso, LS 207 en 00DD | 240 | 58 | 234 | 2.322 |
| Vendedor de mapas, LS 218 en 03AF | 240 | 43 | 189 | 1.802 |
| Stan, SC 56 en 012A | 240 | 33 | 159 | 1.352 |
| Meathook, LS 207 en 0079 | 80 | 28 | 144 | 1.217 |
| Meathook, LS 205 en 00BB | 100 | 33 | 159 | 1.387 |
| Meathook, misma frase junto a la manija | 139 | 34 | 162 | 1.387 |

**Comparación directa de píxeles.** Con [marcha_sala.cpp](../../tests/marcha_sala.cpp) compilado con la cabecera de recursos, ejecutar `python -B research/fuentes_comercio.py build/marcha_sala.exe`. Las siete muestras de la tabla ejecutan las instrucciones originales de impresión. La sonda comprueba la máscara de 40 × 144 bytes contra la superficie VGA y entrega al motor el texto de disco anterior al ajuste, los pies del actor, la cámara y la tinta. Coinciden los 10.516 píxeles de los siete mensajes, incluidos los contornos. El último caso ilustra cómo la misma frase tarda tres unidades más cuando cabe en una sola fila.

[La máquina de grog](../astillero.md#ls-200) emplea 2 con alineación izquierda y colores 4, 12 y 4. En [la casa](../meathook.md#panel-especial), LS 205 en 002A coloca el graznido del loro en (370 − cámara, 67), color 10. SC 60 en 12DE y 184D centra los saludos de la calavera en la X de Meathook, a 80 píxeles sobre sus pies, con color 7. Las seis impresiones pertenecen al actor 255. La prueba nativa coteja su posición, tinta y contorno y comprueba que las dos últimas se emiten al saludar y al despedirse. Como control adicional, LS 201 en 0039 de la calle baja usa (312 − cámara, 70), color 10 y la misma fuente 2. Para estas siete impresiones fijas, los 2.716 píxeles de la [plantilla web](../../tests/tipografia.py) coinciden con la operación VGA. Se trata de una comparación con la plantilla de prueba, sin ejecutar el navegador.

**Excepciones y alcance.** Se cotejan en disco 66 instrucciones `InitCharset` del listado, 8 para la fuente 1, 36 para la 2, una para la 3 y 21 para la 4. También se ejecutan muestras concretas. El mapa, la receta, el aviso de los perros y la mención a Spiffy usan 1. Las dos opciones invertidas de la carpa en LS 207 usan 3 y en 102B vuelve la 2. Las cartelas de cambio de escena, el mugido del yak y muestras de títulos y créditos usan 4. La prueba sustituye el gestor de memoria de las etiquetas y omite la limpieza previa del menú y su resaltado. En las catorce muestras de píxeles conserva la escritura VGA y la máscara, omitiendo la selección de superficie y el aviso de región sucia. En las demás intercepta los glifos antes de escribir en vídeo. El inventario de instrucciones literales no demuestra que todos esos textos se alcancen en una partida.

**Pruebas funcionales en navegador.** Con la Web 1.3.0 en 8138, los guiones [tienda](../../tests/tienda.py), [salida del local](../../tests/salida_tienda.py), [campanilla](../../tests/campanilla.py), [pasos de Stan](../../tests/pasos_stan.py) y [Meathook](../../tests/meathook.py) verifican tinta y contorno de las voces. En la tienda se conserva el comentario al guardar y volver a cargar, y al devolver ambos artículos reaparece el menú. [Camisetas](../../tests/camisetas.py) comprueba las respuestas de la bodega, el color 3 de la orden previa y la lectura de mapa y receta en fuente 1. También pasaron [sugerencias](../../tests/sugerencias.py), [luces](../../tests/luces_stan.py) y [atajo](../../tests/atajo.py). Se reproducen desde la raíz con `python -B tests/nombre.py` usando el archivo de cada enlace. Estas rutas verifican la web y son independientes de las comparaciones de memoria VGA.
