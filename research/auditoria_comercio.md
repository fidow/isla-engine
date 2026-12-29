# Comercio, órdenes y caminos de Mêlée en VGA

Continuación del [registro de fidelidad](fidelidad/cierre-comercio.md). Las pruebas de partida usan entrada física, memoria y vídeo de la copia del jugador. Las pruebas aisladas ejecutan instrucciones del original con estados preparados. Los programas C++ miden Isla Engine. Los tiempos de vídeo se indican en cuadros del núcleo, los de los guiones en pasos de juego. Los cuadros absolutos dependen de la partida. Las sondas cotejan orden, estados e imágenes en los puntos indicados.

## R37 · Entregas

**Coincide en la carpa.** [Cuatro entregas desde la calle](auditoria_entrega.py) pasan por EX 36, que pone Var[116] a 10. En la carpa los hermanos 3 y 4 conservan la clase 133, a 31 y 40 píxeles de Guybrush. La selección de la sala ya es 200. Al dar carne (331) se rechaza el objeto y al dar la cacerola (333) se inicia la prueba con cualquiera de los dos. LS 200 atiende la orden y LS 203 cambia el dueño de la cacerola de 1 a 0. No se observó SC 10 en esos recorridos.

**Limitación.** [Análisis de activaciones](auditoria_comercio_activaciones.py) ejecuta los cinco destinos calculados con controles positivos 10, 13 y 202, las escrituras de selectores y las restauraciones sobre valores previos. El cuerpo de SC 10 sí se alcanza en la [prueba preparada](selector_entrega.py). Falta una partida que lo active de manera ordinaria. La muestra por cuadro puede omitir llamadas que empiezan y acaban en un solo cuadro.

**Muestreo continuo de SC 10.** [Lectura por cuadro y por marca](auditoria_activaciones_partida.py) de dos partidas desde el arranque hasta los créditos, sin recargas. Tras localizar el segmento de datos se observaron 656.505 cuadros de H-OCM y 631.535 de T-CMO. De ellos, 442.719 y 430.101 respectivamente tenían Var[116] a 10. En ninguno de esos cuadros coincidieron control (1,1) y un actor 2 a 12 con clase 133 en la sala actual. En estas dos rutas se visita la carpa antes del patio, con el selector a cero. La ruta específica de R37 invierte ese orden y sí consigue la combinación, aunque Var[32] ya ha seleccionado LS 200. No apareció SC 10 en las veinte ranuras observadas. Se conserva la limitación para llamadas entre cuadros.

## R39 · Cola y SC 13

**Coincide la cola en partida.** [Órdenes tras comprar el barco](auditoria_ordenes_comercio.py) frente al [motor con historial continuo](contraste_comercio_ordenes.cpp). Mantener Q, A y Q 350 cuadros cada vez recorre las once ventanas de seis filas de la bolsa de 16 objetos, en diez saltos de una fila por tecla. En la primera pulsación de Q se completa la primera ventana desplazada en +7, la segunda en +43 y la última en +100. Se excluyen lecturas parciales mientras SC 9 reescribe las filas. Es una medida de la repetición de la copia, sin atribuir esa cadencia al teclado de cada plataforma.

Al usar dos veces los doblones con la pala y dos veces la pala con los doblones, los 18 despachos conservan los mismos valores de Var[102..104] en la copia y en el motor. Los rechazos corresponden a los pasos 12, 9, 9 y 12 desde el envío de cada orden. Se conserva el historial entre intentos pese a los 220 cuadros adicionales de espera. Se verifican el mensaje, la vuelta a «Ir a» y las seis filas del panel.

**Limitación.** [Activaciones](auditoria_comercio_activaciones.py) cubre los 14 sitios de llamada a 6BAE examinados, los 11 eventos de Var[27..36], 150 asignaciones literales y 38 restauraciones calculadas. Incluye los argumentos de SC 70 y la rama del catalejo con y sin selector. La precarga de SC 13 no demuestra su ejecución. [La traza del astillero](auditoria_astillero.py) no encontró SC 13 ni SC 10 durante la ruta de compra. Quedan fuera las combinaciones de valores previos que no se han observado.

**Corregidas las órdenes dirigidas a Herman.** [Partida en dos playas](auditoria_dar_herman.py) y [regresión de entrega](../tests/entregas_isla.hpp). En la playa oeste, SC 94 ya retiró la clase 133 cuando se devuelve el control. Dar el plátano 273 sobre Herman en marcha conserva la orden sin destino, sin mover a Guybrush de (273,120). Tras salir Herman, el siguiente plátano 274 se comporta igual. En la playa norte se llega por el poblado con el recogedor 321 sin haber activado la visita de playa. Al despedirse, SC 95 espera y Herman conserva la clase en (248,115). El destino se reconoce como actor 7. Desde la izquierda Guybrush queda en (212,115), y desde la derecha en (284,115). Los cuatro avances desde (296,123) son (293,121), (290,119), (287,117) y (284,115).

[La escena](../game/cinematics/playa.hpp) espera la llegada y conserva el lado de aproximación. Tras el gesto, SC 93 retira 321 antes de las tres frases de Herman. Tras dos ciclos de gesto entrega 277 en su puesto reservado antes de los memos 292 y se muestran las dos respuestas de Guybrush. La [sonda](auditoria_dar_herman.py) contrasta las cinco páginas con los textos del motor, el propietario y la lista. OC 312 interviene antes de SC 93 al ofrecer el collar. Al ofrecer la bala 846 o los doblones 497, el rechazo conserva el orden. Las mentas 409 se consumen al dárselas a Herman. `dar_herman.json` registra las posiciones, poses, guiones y frases. La aproximación se corrigió en las playas con la misma máscara y el mismo guion. No se midió la colocación para cada escala de las demás salas.

**Muestreo adicional de SC 13.** [La misma lectura](auditoria_activaciones_partida.py) tampoco detectó SC 13 en los 1.288.040 cuadros ni en las 6.360 marcas de los 24 perfiles con estados completos. Los perfiles cubren los dos finales, las seis permutaciones de reclutamiento y las dos variantes de recarga. Cada marca contrasta número de sala y tamaño de segmento antes de contar las ranuras. Las marcas no cubren los intervalos intermedios de los otros 22 recorridos.

**Coinciden los reenvíos con las actas de los piratas.** [Partida en la calle baja](auditoria_ordenes_actas.py) desde la marca `volver`. Tras obtener las actas 472 quedan dos doblones y la bolsa contiene 497, 331, 333, 378 y 472. La sonda utiliza 333 sobre 497 dos veces y 497 sobre 333 otras dos. Repite la serie introduciendo «Mirar» durante el reenvío. Los 18 despachos de cada serie coinciden con la [cola continua de Isla](contraste_comercio_ordenes.cpp) y los rechazos vuelven a llegar en los pasos 12, 9, 9 y 12. «Mirar» cambia Var[107] a 9 sin sustituir el reenvío. La respuesta vuelve a dejar Var[107] en 10 y Var[102] en 0. Se conservan las dos series en `ordenes_actas_medidas.json`.

## R47 · Limpieza de órdenes

**Corregido en los dos paneles de SC 22.** [Capturas, barridos y clics de la copia](auditoria_panel_comercio.py) frente al [dibujo y despacho de Coast](auditoria_panel_comercio.cpp). En el muelle, la cocina, la calle, la tienda, casa de Meathook y la sala de las setas se comparan 28 imágenes, con 25.487 píxeles de texto coincidentes a seis bits por canal. Las doce etiquetas ordinarias suman 777 píxeles. La elección de «Mirar», «Coger», «Usar» o «Tocar» solo cambia la frase. Los botones siguen en verde (2) salvo el señalado y la sugerencia (14). Al enviar «Mirar poster» los 128 píxeles de la frase pasan de tinta 3 a 11. En la sala 65, con Var[357] a 1, los 216 píxeles de «Mirar cabeza de mono» pasan de 4 a 12 y los 777 de los botones se quedan en 4. [El panel](../engine/inventory/actions.hpp) también admitía los huecos entre palabras y entre filas. Cada rótulo empieza en X 2, 48 o 100 y en Y 153, 162, 171 o 180. La caja activa mide ocho filas por el ancho del texto. En [el panel del loro](../game/rooms/meathook.hpp) «Molestar» llega hasta X 47 y «Tocar» prevalece en X 48. [Prueba nativa](../tests/ruta_comercio.hpp) y [resaltado en Web](../tests/sugerencias.py).

**Coincide la restauración observada.** Al pasar de la tienda a la calle, la sugerencia de cerrar (Var[182] = 2) vuelve de tinta 14 a 2. La variable se vacía, Var[101] conserva la procedencia 30 y Var[113] recibe el acceso 446. Al volver el control bajo la puerta 447 se sugiere abrir. La traza de estos cambios y de los 192 clics en los cuatro bordes de cada uno de los 24 botones queda en `panel_comercio.json`. Se cotejan la franja de orden Y 144 a 151 y los verbos hasta Y 188. La fila 152 a la derecha pertenece al inventario. La orden de impresión vacía de SC 7 no añade letras visibles. [La prueba de salidas](fidelidad/cierre-comercio.md#r47) mantiene su cobertura de memoria y primera zancada del bosque.

## R89 · Retirada de casa de Meathook

**Coincide en las salidas probadas.** [Retirada con la caja cerrada o abierta y persecución](auditoria_retirada.py). La cámara empieza en 160 y pasa a 152 a los 48 o 122 cuadros. LS 207 aparece a los 55 o 130 y se pierde el control a los 65 o 139. La puerta 477, cuyo extremo está en X 111, solo entra en el encuadre 29 cuadros después, a los 94 o 168. En ambas ramas se fija el bit 322 y se vuelve a (240,52) en la sala 48. Tras insultar al dueño, él avanza en +258 y Guybrush en +279. En +350 la captura conserva la última frase sobre la carrera y se recupera el control en +422. Falta contraste de la mezcla de voz. No se inyectó entrada entre instrucciones.

## R113 · Hurto, cobro y despedidas

**Corregido.** [Partida y comparación](auditoria_comercio_ventas.py) con [la tienda de Isla](auditoria_comercio_ventas.cpp). Al tomar la pala y la espada e intentar salir, LS 204 devuelve a Guybrush a (232,135). La compra de la pala deja 303 de 378 doblones y la espada deja 203. El pago se aplica tras la respuesta y reaparece el menú. Un clic durante el saludo se atiende al acabarlo. Se reproducen las cinco despedidas de LS 211 con el estado del generador justo antes de cada sorteo. [Tienda](../game/rooms/tienda.hpp) y [regresiones de comercio](../tests/ruta_comercio.hpp) comprueban también el cobro de las mentas. El recorrido físico midió pala y espada.

**Corregidas las opciones de la cárcel.** [Partida desde la primera incursión](auditoria_comercio_limas.py) frente a [la misma sonda nativa](auditoria_comercio_ventas.cpp) con `--temas`. LS 211 coloca la pregunta sobre el maestro antes de la menta, que rebaja el saldo de 173 a 172. Llevar 889 habilita «¿Vende limas?». Tras pedir ayuda a Otis y antes de hacer el intercambio aparece también «Me gustaría comprar insecticida». Las cuatro respuestas sobre el tipo de lima devuelven al menú sin consumir el objeto. Las dos preguntas iniciales desaparecen tras usarlas, incluso al cerrar y volver a iniciar la conversación. Coinciden 36 páginas de texto, 11 paneles con 8.967 píxeles a seis bits por canal, el saldo, los bits 312, 456 y 457 al volver al menú y la posesión de 889. La traza `temas_medidas.json` conserva los cambios de voz y control en la copia. No se igualaron las duraciones de cada frase. [La prueba de pueblo](../tests/pueblo.cpp) cubre los dos órdenes, la [recarga de los temas](../game/partida.hpp) mediante la etiqueta opcional `@STORETOPICS` y la desaparición de ambas preguntas al entregar 889.

**Corregido el paquete de Otis.** La [misma ruta](auditoria_comercio_limas.py) comprueba que LS 203 admite una segunda menta, repite cuatro páginas y deja el objeto 409 en la bolsa. Usar muestra la frase «¡Oooo!  ¡Qué refrescante!» y el clic derecho muestra la etiqueta. Se mantiene la secuencia 892, 890, 891, 889, 409. Al intercambiar el repelente termina en 892, 890, 891, 409, 893 tanto antes como después de abrir el pastel. [La cárcel](../game/rooms/carcel.hpp) y [el inventario](../game/rooms/costa.hpp) conservan la propiedad. [La prueba de pueblo](../tests/pueblo.cpp) comprueba el orden tras recargar.

**Corregido en pantalla.** Las opciones comienzan en Y 145 con separación de ocho píxeles. En el original, pulsar en (310,146) fuera del texto no elige una opción. Coinciden las máscaras de tres paneles y el resaltado en 1.280, 1.003, 692 y 639 píxeles fuera del cursor. [Siete paneles más](auditoria_comercio_menus.py) de Stan y Meathook suman 11.571 píxeles cotejados con [Isla](auditoria_comercio_menus.cpp). Se comparan los seis bits altos por canal. La expansión a RGB de ocho bits puede diferir en uno o dos niveles. Se comprueba que pulsar en el texto y elegir mediante teclado llevan a la misma opción. No se fuerza que partidas con distinta historia compartan toda la secuencia de azar.

**Corregidos los sorteos de la tienda.** [Lectura de los registros durante la partida](auditoria_azar_tienda.py) y [sonda nativa](auditoria_azar_tienda.cpp). Desde la puerta 446 se ensayaron 16 primeras visitas, retrasando la entrada de 0 a 225 cuadros en saltos de 15. En siete de ellas faltaba el tendero en la muestra de referencia. LS 205 determina primero los cuatro giros de la caja. EN 30 usa el quinto sorteo para decidir la presencia. Al volver se conserva la combinación y solo se sortea la presencia. Con los registros 3.615.332.534 y 2.366.430.277 se obtiene 2343 y la tienda vacía. Tras los cinco sorteos quedan 223.589.930 y 3.388.828.300.

Se midieron ocho comentarios de LS 212 con el tendero presente al entrar y siete tras llamarlo. Según la ranura de LS 212, el sorteo cae antes o después del de SC 156. La [tienda](../game/rooms/tienda.hpp) y [el reloj de costa](../game/rooms/costa.hpp) comparten los dos registros y [el guardado](../game/partida.hpp) conserva esta distinción con `@AFTERBELL`. `azar_tienda.json` registra palabras de entrada y salida, opciones y esperas. En las [pruebas nativas](../tests/ruta_comercio.hpp) se comprueban ambos órdenes. En Chromium se comprueban la [campanilla y recarga a mitad de frase](../tests/campanilla.py), [compra e intento de devolución](../tests/tienda.py), [hurto y reposición](../tests/salida_tienda.py) y [salida hacia la calle](../tests/tendero.py). Estas pruebas web usan partidas preparadas. El instante de la entrada y el resultado del sorteo pueden variar entre ejecuciones.

**Corregida la entrada en la tienda.** [Lectura de cinco marcas](auditoria_marcha_stan.py) en los 24 perfiles hasta los créditos. Al entrar para pedir el pagaré, Guybrush está en (80,126), mirando a la derecha, en los 24 casos. La [transición a la sala 30](../game/rooms/costa.hpp) conserva el acceso 401. Se eliminó el paseo adicional a (104,135), que no existe en EN 30. La [ruta nativa](../tests/ruta_stan.hpp) comprueba la posición inmediatamente antes de hablar o llamar al tendero.

## R123 · Crédito y tarjetas

**Corregido.** [Ruta de compra](ruta_vga_stan.py) con [seguimiento de clases, dueños y orden físico](auditoria_astillero.py). Tras la consulta, la bolsa termina en 683, 800. Al entregar el pagaré 411 queda una segunda tarjeta de Stan, con el orden final 683, 800, 683. La cantidad coincide con Var[277]. El pagaré pasa a dueño 15 y se conservan 172 doblones. El [inventario](../engine/inventory/order.hpp) y el [guardado](../game/partida.hpp) preservan ambas apariciones. [Prueba de negociación](../tests/ruta_stan.hpp) y [regresión de inventario](../tests/ruta_comercio.hpp).

**Coincide en esta negociación.** Al descartar cinco extras, el primero resta cero y los cuatro siguientes restan 450 cada uno. La base baja de 8.000 a 6.200. Tras ofrecer 4.000 baja a 5.200 y tras los primeros 5.000 a 4.700. La segunda oferta de 5.000 completa la compra. Var[208] se mantuvo en cero. El valor 137 de la [prueba aislada](fidelidad/comercio.md#precio-de-las-luces-de-stan) sigue sin testigo natural.

**Prueba funcional en Web.** [Compra en Chromium](../tests/astillero.py) desde una partida preparada con 172 doblones. Se reproducen la consulta, la carta de crédito, la demostración de la caja, su apertura y el regateo. Se comprueban 12 máscaras contra las letras y la paleta del motor, la carga después de ofrecer 4.000 con `683 800 411 683` y la carga tras la compra con `683 800 683`. Las máscaras directas con la copia corresponden al contraste de R113.

**Corregido el regreso tras la chimenea.** [Medida del directorio de objetos](auditoria_regalos_stan.py) en la copia, ampliando la primera visita hasta seis. El contador de Stan y la cantidad en pantalla se detienen en cinco. Al usar 683 en 329 en la sala 28, Guybrush pronuncia «Voy a echarlo todo.», adopta la pose 10, el propietario de 683 pasa de 1 a 0 y a 15 y Var[277] baja a cero. Todas desaparecen de la bolsa. Solo el primer 683 desaparece del directorio de 80 puestos, desde DS:34C4. Las copias restantes quedan tras la brújula. Regresar a Stan con una, dos o cinco tarjetas quemadas deja Var[277] a uno y muestra una, dos o cinco respectivamente. Tras quemar cinco, las seis visitas siguientes muestran 5, 6, 7, 8, 9 y 9. El límite de las réplicas se mantiene en cinco.

El [astillero](../game/rooms/astillero.hpp) guarda las referencias que no se ven con un sufijo opcional. [La regresión](../tests/ruta_comercio.hpp) comprueba su orden, la lectura de cantidades inválidas y la recarga en el barco y en la isla. No se provocó el agotamiento de los 80 puestos del directorio. La prueba alcanza nueve apariciones de 683.

**Coinciden los textos y los destinos observados.** La [misma sonda](auditoria_regalos_stan.py) prueba 683, 800, 859, 860 y 861 en cuatro marcas. Diez lecturas en el camarote y la playa reproducen las dos páginas de la tarjeta, la orientación de la brújula y los títulos de los tres folletos. En las cinco ofertas anteriores a la promesa se comprueba la primera réplica y la conservación del contenido en la sala 27. El folleto 860 provoca un rechazo propio, los otros cuatro usan el repertorio general. Después de la promesa, las tarjetas y los folletos 859 y 861 reciben una negativa, la brújula provoca tres frases y solo 860 desaparece, a cambio de 311 y 312. En esta ruta ya se visitó la sala 69, por lo que [SC 101](../game/cinematics/entrega.hpp) da 15 páginas sin las seis indicaciones opcionales. Se comparan las 15 y se recupera el control en la sala 25. `regalos_stan.json` conserva historial, dueño, cuenta, filas visibles y directorio físico. Se puede separar el ensayo con `--solo chimenea` o `--solo destinos`.

## R139 · Avisos del puente

**Corregido.** [Sonda de la copia](auditoria_comercio_puente.py) y [traza del motor](auditoria_comercio_puente.cpp) con el fondo de la sala 57. La boca avanza en ciclos de tres pasos. Se respeta la pausa de tres pasos al esperar el fin de mensaje y la demora adicional de 33 en SC 55:076C. Coinciden los intervalos y 65.802.240 índices de color de 29 tramos, 1.428 ciclos de 320 × 144. La prueba aislada compone el aviso y la boca sobre el fondo. Omite a Guybrush, el cursor y el panel.

**Coincide la composición de los cuadros completos.** [Captura continua desde el mapa](auditoria_avisos.py). Durante tres avisos seguidos, 1.065 de 1.070 cuadros tienen una imagen idéntica en la traza de Isla. Durante el saludo y su segunda frase coinciden otros 218 de 220. Los siete cuadros restantes contienen únicamente píxeles RGB completos del anterior o el siguiente, según la zona que ya se había actualizado. Se registran por separado en `puente_continuo.json`. La prueba excluye el panel y el rectángulo de Guybrush (X 55 a 104, Y 70 a 143), con el cursor fuera de escena. Se normalizan los seis bits de cada canal. Compara las composiciones, sin exigir que el refresco del monitor y los pasos del juego sean el mismo reloj.

## R141 y R143 · Seguimiento del tendero

**Corregido en R143.** [Seguimiento continuo](auditoria_seguimiento.py) desde la tienda hasta casa de Carla. En 209, la colocación bruta (111,125) se proyecta primero a (111,110) durante la carga desde 217. El primer avance es (116,111). [El motor](../game/rooms/seguimiento.hpp) conserva esta fase para el guardado y lee las partidas previas. [Pueblo](../tests/pueblo.cpp) y [la sonda aislada](comercio.py) usan la proyección observada. Tras agrupar posiciones consecutivas iguales y excluir la colocación inicial se cotejan 422 posiciones en doce tramos. En el barranco, SC 64, LS 203 y LS 205 ocupan las ranuras 1, 10 y 11. En la muestra de referencia, Var[163] toma 114 en el cuadro 114.413, se abre 502 en 114.571 y el tendero pasa por (154,124) en 114.607.

**Coinciden las cuatro poses de salida de R141.** [Captura continua](auditoria_salida_tendero.py) frente a [composición de Isla](contraste_comercio_seguimiento.cpp). La muestra abarca tres salidas de espaldas, en las salas 218, 215 y 217. Las cuatro poses duran respectivamente 7/8/7/7, 7/7/7/7 y 7/6/7/7 cuadros de vídeo en la copia. Isla usa tres pasos de guion por pose. Se comparan las cajas alrededor del tendero sobre el fondo final, excluyendo las dos columnas de las luciérnagas. En la sala 215 dos refrescos parciales muestran solo píxeles de los dos cuadros contiguos. El detalle se conserva en `salidas_bosque.json`. En el resto del recorrido la traza conserva pose, orientación y caja, y el cotejo automático se centra en posiciones estables.

**Corregida la pose al abrir el paso en R143.** [Lectura de la copia](auditoria_cartel_bosque.py) frente al [dibujo de Isla](auditoria_cartel_bosque.cpp). Al reanudar SC 64, los pasos 67 y 68 ya tenían una ruta asignada y mostraban una pose de marcha hacia la derecha con los pies quietos. En la copia el actor conserva la pose 3 hasta que gira y avanza. Se mantienen los tres pasos de espera antes de la primera zancada. La prueba falla sobre el código anterior por una imagen de más en el paso 67, con 811 píxeles distintos. [La prueba de pueblo](../tests/pueblo.cpp) comprueba el dibujo del tendero de 66 a 69 con y sin música previa.

Coinciden los 105.984 píxeles de nueve recortes completos de 184 × 64, con origen (128,64), en los pasos 0, 18, 66, 69, 72, 75, 78, 81 y 84. Cambian 278 píxeles en el giro del cartel y 1.276 en la apertura del puente. Los siete primeros recortes coinciden sin luces añadidas. Para los dos últimos se superponen las dos luces de cinco píxeles en las posiciones de los actores 3 y 4, comprobando sus colores. El resultado `cartel_barranco.json` registra los cuadros de vídeo y la tinta de cada luz admitida. Este contraste de poses y objetos no mide si la secuencia aleatoria de las luciérnagas coincide. Tampoco equipara el cuadro de escritura del estado lógico 502 con el de aparición del puente en vídeo. La lectura directa de 502 captó la apertura en 114.570, un cuadro antes que la traza de guiones, y la imagen del paso libre en 114.607.

**Corregidas las oclusiones de la marcha en R141.** [Lectura de los seis claros](auditoria_marcha_bosque.py) frente al [actor con los objetos de LF 58](auditoria_marcha_bosque.cpp). La clase 150 permite marchar fuera del mapa, pero el tendero conserva el plano 1. Al ignorarlo, se superponía a la vegetación y al extremo derecho del decorado. Frente a la versión anterior se corrigen 22 píxeles en 218, 537 en 203 y 632 en 202. La [regresión de pueblo](../tests/pueblo.cpp) comprueba el cruce en (145,88).

| Claro | Avances de SC 64 | Destino de los pies | Poses de marcha cotejadas | Píxeles en sus cajas |
|---|---:|---|---:|---:|
| 218 | 10 | 154,74 | 9 | 11.756 |
| 215 | 4 | 257,78 | 3 | 3.941 |
| 203 | 7 | 338,111 | 6 | 4.663 |
| 202 | 10 | 338,111 | 8 | 8.283 |
| 205 | 9 | −20,110 | 7 | 6.627 |
| 217 | 5 | 154,74 | 4 | 5.159 |

La [traza de marcha](auditoria_seguimiento.py) cubre los 45 avances, incluidas las coordenadas fuera del encuadre. El contraste de vídeo registra en `marcha_bosque.json` los cuadros con coincidencia íntegra de 37 recortes y 40.429 píxeles. La caja se calcula antes de aplicar la máscara, por lo que también se contrasta el fondo cuando llega a tapar al personaje entero. Las tres salidas de espaldas se comprueban por separado y las posiciones fuera de pantalla sin ningún píxel visible no se cuentan como imágenes. En 202 se aparta el cursor al inventario después de pulsar la salida, sin cambiar el tiempo de llegada.

## R149 · Cámara

**Coincide durante la marcha.** [Traza de la partida](auditoria_seguimiento.py) frente a [seguimiento de cámara de Isla](../tests/seguimiento.cpp). Coinciden borde y estado en 318 transiciones estables de seguimiento a Guybrush, 204 en la sala 33, 22 en la 34, 79 en la 35 y 13 en la 61. Se excluyen cuadros de escritura parcial, saltos de más de ocho píxeles y modos distintos del seguimiento. Las restricciones y cortes de otras salas conservan el [alcance anterior](fidelidad/cierre-comercio.md#r149).

**Corregidos los recorridos y la cámara de Stan.** [Medida de la copia](auditoria_marcha_stan.py) frente a [ambos personajes en Isla](auditoria_marcha_stan.cpp), con estados de H-CMO y H-OCM. La comparación comienza al terminar el saludo, con Guybrush en (61,122) y Stan en (98,122). Se ejecutan la visita, los tres barcos, la vuelta tras la oferta, dos omisiones por Escape y el cierre de la venta. En cada ejecución coinciden 266 posiciones estables de Guybrush, 334 de Stan y 80 valores del borde de cámara, contando el comienzo de cada tramo. Se agrupan las posiciones contiguas iguales y se excluyen escrituras parciales que duran un solo cuadro. La sonda nativa agota las páginas de diálogo sin adelantar los actores. El [recorrido completo](../tests/ruta_stan.hpp) comprueba también los estados finales esperando los diálogos.

| Momento | Guybrush | Stan | Borde izquierdo |
|---|---|---|---|
| Menú de visita | 370,104 → | 425,104 ← | 296 |
| Barco de lujo | 549,108 → | 574,109 ← | 296 |
| Vikingo | 370,65 ↑ | 377,58 ↓ | 296 |
| Sea Monkey en la visita | 428,42 ↑ | 435,40 ↓ | 296 |
| Volver directamente a negociar | 428,42 ↑ | 435,40 ↓ | 264 |
| Volver directamente usando Escape | 428,42 ↑ | 435,40 ↓ | 296 |
| Venta completa | 386,56 ↓ | Fuera de sala | 264 |

El [astillero](../game/rooms/astillero.hpp) ahora espera a los dos personajes antes de presentar la primera lista y distingue el barrido de SC 56 del seguimiento al regresar. El vendedor baja al barco vikingo, se acerca a la pasarela y recorre las últimas 21 zancadas hasta (218,99) antes de desaparecer. La [regresión de pueblo](../tests/pueblo.cpp) cubre los saltos y la conservación del plano al recargar. En los 24 perfiles coinciden las marcas de entrada en la tienda, primera visita, negociación, última oferta y venta de la copia. Las marcas de posición de Isla en la negociación y última oferta se tomaban una elección antes, con las mismas posiciones. El contraste puntual de menús usa las elecciones equivalentes. `marcha_stan.json` no mide la cadencia de la voz ni los gestos de cada frase.

## R151 · Ocupación de guiones

**Coincide en los seis órdenes.** [Reclutamiento](ruta_vga_tripulacion.py) tras la [ruta del tesoro](ruta_vga_tesoro.py). [La prueba de las seis permutaciones](auditoria_tripulacion.py) detecta LS 200 en la ranura 3 antes de SC 49 en la 7 al entrar en la sala 50. Coinciden en 373 o 374 cuadros por visita. Se alcanza una sola vez la escena de la sala 70, quedan activos los bits 76, 88, 89 y 447 y se vuelve al mapa con control y 172 doblones. No se observó la ocupación inversa de la prueba preparada. No se extrapola su frecuencia a otras partidas.

## R159 · Puerta, luces y banderines

**Limitación acotada con nueve visitas completas.** [Observación de la sala 59](auditoria_astillero.py) en las rutas OCM y OMC, tres visitas por ruta y 45.981 y 45.917 cuadros de sala respectivamente. Una repetición de OCM con otra cadencia recorrió 45.861 cuadros. En todas se ejecutan SC 56 y LS 205. La puerta 682 cambia, se detectan 260, 369 y 361 configuraciones de banderines y las seis luces 684 a 689 permanecen apagadas. No se observó LS 202 en ninguna ranura. La [sonda de activaciones](auditoria_comercio_activaciones.py) comprueba también los destinos calculados con un control positivo para 202. Falta una primera llamada ordinaria a LS 202 en esta sala. No se deduce su imposibilidad a partir de estas visitas.

**Muestreo de la sala 59 hasta el final.** La [sonda continua](auditoria_activaciones_partida.py) mide también la vuelta durante el desenlace. H-OCM suma 52.268 cuadros de sala, con 52.046 presencias de LS 205 y 46 de LS 201. T-CMO suma 52.239, con 52.066 de LS 205 y 127 de LS 201. En las 384 marcas de sala de los 24 perfiles se anotó LS 205. Ninguna de las dos lecturas detectó LS 202. Las presencias cuentan ranuras por cuadro, sin suponer exclusión entre guiones.

## Reproducción

Se necesitan los discos propios en `MONKEY`, el núcleo y las dependencias de [Partida](partida_vga.py), además de los encabezados generados de la compilación. Desde la raíz y una consola de desarrollo de Visual Studio, sustituir `build/win` por la carpeta de encabezados si se ha elegido otra. Los estados de partida, capturas y resultados quedan en `build/partidas`. El comando de partida guarda estados en cada marca y se detiene en la sala de las setas para incluir las tintas de SC 171. Para medir solo Mêlée se puede parar en `fin_inmersion` y omitir `--cueva`.

```powershell
python -B -X utf8 research/partida_completa_vga.py --ruta herman --orden OCM --estados --hasta isla_setas --salida build/partidas
foreach ($sonda in 'ventas','menus','puente') {
    cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /Od /I. /Ibuild/win "research/auditoria_comercio_$sonda.cpp" "/Fobuild/$sonda.obj" "/Febuild/$sonda.exe" /link /STACK:33554432
}
foreach ($prueba in 'pueblo','seguimiento') {
    cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /Od /I. /Ibuild/win "tests/$prueba.cpp" "/Fobuild/$prueba.obj" "/Febuild/$prueba.exe" /link /STACK:33554432
}
python -B -X utf8 research/auditoria_comercio_activaciones.py
python -B -X utf8 research/auditoria_activaciones_partida.py --ruta herman --orden OCM
python -B -X utf8 research/auditoria_activaciones_partida.py --ruta tripulacion --orden CMO
python -B -X utf8 research/partida_completa_vga.py --ruta tripulacion --orden CMO --estados --hasta isla_recoge --salida build/partidas_t
python -B -X utf8 research/auditoria_dar_herman.py
python -B -X utf8 research/auditoria_entrega.py
python -B -X utf8 research/auditoria_comercio_ventas.py build/ventas.exe
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /Od /I. /Ibuild/win research/auditoria_azar_tienda.cpp /Fobuild/azar_tienda.obj /Febuild/azar_tienda.exe /link /STACK:33554432
python -B -X utf8 research/auditoria_azar_tienda.py build/azar_tienda.exe
python -B -X utf8 research/auditoria_comercio_limas.py build/ventas.exe
python -B -X utf8 research/auditoria_seguimiento.py build/pueblo.exe build/seguimiento.exe
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /Od /I. /Ibuild/win research/contraste_comercio_seguimiento.cpp /Fobuild/poses.obj /Febuild/poses.exe /link /STACK:33554432
python -B -X utf8 research/auditoria_salida_tendero.py build/poses.exe
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /Od /I. /Ibuild/win research/auditoria_cartel_bosque.cpp /Fobuild/cartel.obj /Febuild/cartel.exe /link /STACK:33554432
python -B -X utf8 research/auditoria_cartel_bosque.py build/cartel.exe
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /Od /I. /Ibuild/win research/auditoria_marcha_bosque.cpp /Fobuild/marcha_bosque.obj /Febuild/marcha_bosque.exe /link /STACK:33554432
python -B -X utf8 research/auditoria_marcha_bosque.py build/marcha_bosque.exe
python -B -X utf8 research/auditoria_comercio_puente.py build/puente.exe
python -B -X utf8 research/auditoria_avisos.py build/puente.exe
python -B -X utf8 research/auditoria_tripulacion.py
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /Od /I. /Ibuild/win research/auditoria_panel_comercio.cpp /Fobuild/panel.obj /Febuild/panel.exe /link /STACK:33554432
python -B -X utf8 research/auditoria_panel_comercio.py build/panel.exe --cueva
python -B -X utf8 research/auditoria_retirada.py
python -B -X utf8 research/auditoria_astillero.py --desde ruta_OMC
python -B -X utf8 research/auditoria_astillero.py --desde ruta_OCM
python -B -X utf8 research/auditoria_regalos_stan.py
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /Od /I. /Ibuild/win research/auditoria_marcha_stan.cpp /Fobuild/marcha_stan.obj /Febuild/marcha_stan.exe /link /STACK:33554432
python -B -X utf8 research/auditoria_marcha_stan.py build/marcha_stan.exe
python -B -X utf8 research/auditoria_comercio_menus.py build/menus.exe
cl /nologo /std:c++20 /utf-8 /EHsc /I. research/contraste_comercio_ordenes.cpp /Fobuild/ordenes.obj /Febuild/ordenes.exe
python -B -X utf8 research/auditoria_ordenes_comercio.py build/ordenes.exe
python -B -X utf8 research/auditoria_ordenes_actas.py build/ordenes.exe
python -B -X utf8 research/contraste_comercio_ordenes.py build/ordenes.exe
```

Para contar marcas de partidas terminadas, ejecutar `python -B -X utf8 research/auditoria_activaciones_partida.py --partidas build/series`. Cada subcarpeta de `build/series` debe contener `original.json` y los segmentos `.ds` hasta `creditos.ds`. Una serie individual se obtiene con `python -B -X utf8 research/partida_completa_vga.py --ruta herman --orden OCM --estados --salida build/series/H-OCM-continua`. Repetir con cada orden y final, con y sin `--recargas`, cambiando el nombre de la carpeta. La duración varía al cambiar las esperas, los diálogos de carretera y las respuestas de los rivales.

Para comprobar también las cinco marcas de Stan y la tienda en todos esos perfiles, ejecutar `python -B -X utf8 research/auditoria_marcha_stan.py --partidas build/series`.

Las dos pasadas de astillero reutilizan el mismo nombre de informe. Guardar una copia de `astillero_medidas.json` entre ambas si se quieren conservar los dos. Las sondas de partida no modifican el contenido de los discos.
