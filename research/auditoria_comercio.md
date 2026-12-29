# Comercio, órdenes y caminos de Mêlée en VGA

Continuación del [registro de fidelidad](fidelidad/cierre-comercio.md). Las pruebas de partida usan entrada física, memoria y vídeo de la copia del jugador. Las pruebas aisladas ejecutan instrucciones del original con estados preparados. Los programas C++ miden Isla Engine. Los tiempos de vídeo se indican en cuadros del núcleo, los de los guiones en pasos de juego. Los cuadros absolutos dependen de la partida. Las sondas cotejan orden, estados e imágenes en los puntos indicados.

## R37 · Entregas

**Coincide en la carpa.** [Cuatro entregas desde la calle](auditoria_entrega.py) pasan por EX 36, que pone Var[116] a 10. En la carpa los hermanos 3 y 4 conservan la clase 133, a 31 y 40 píxeles de Guybrush. La selección de la sala ya es 200. Al dar carne (331) se rechaza el objeto y al dar la cacerola (333) se inicia la prueba con cualquiera de los dos. LS 200 atiende la orden y LS 203 cambia el dueño de la cacerola de 1 a 0. No se observó SC 10 en esos recorridos.

**Limitación.** [Análisis de activaciones](auditoria_comercio_activaciones.py) ejecuta los cinco destinos calculados con controles positivos 10, 13 y 202, las escrituras de selectores y las restauraciones sobre valores previos. El cuerpo de SC 10 sí se alcanza en la [prueba preparada](selector_entrega.py). Falta una partida que lo active de manera ordinaria. La muestra por cuadro puede omitir llamadas que empiezan y acaban en un solo cuadro.

## R39 · Cola y SC 13

**Coincide la cola en partida.** [Órdenes tras comprar el barco](auditoria_ordenes_comercio.py) frente al [motor con historial continuo](contraste_comercio_ordenes.cpp). Mantener Q, A y Q 350 cuadros cada vez recorre las once ventanas de seis filas de la bolsa de 16 objetos, en diez saltos de una fila por tecla. En la primera pulsación de Q se completa la primera ventana desplazada en +7, la segunda en +43 y la última en +100. Se excluyen lecturas parciales mientras SC 9 reescribe las filas. Es una medida de la repetición de la copia, sin atribuir esa cadencia al teclado de cada plataforma.

Al usar dos veces los doblones con la pala y dos veces la pala con los doblones, los 18 despachos conservan los mismos valores de Var[102..104] en la copia y en el motor. Los rechazos corresponden a los pasos 12, 9, 9 y 12 desde el envío de cada orden. Se conserva el historial entre intentos pese a los 220 cuadros adicionales de espera. Se verifican el mensaje, la vuelta a «Ir a» y las seis filas del panel.

**Limitación.** [Activaciones](auditoria_comercio_activaciones.py) cubre los 14 sitios de llamada a 6BAE examinados, los 11 eventos de Var[27..36], 150 asignaciones literales y 38 restauraciones calculadas. Incluye los argumentos de SC 70 y la rama del catalejo con y sin selector. La precarga de SC 13 no demuestra su ejecución. [La traza del astillero](auditoria_astillero.py) no encontró SC 13 ni SC 10 durante la ruta de compra. Quedan fuera las combinaciones de valores previos que no se han observado.

**Corregidas las órdenes dirigidas a Herman.** [Partida en dos playas](auditoria_dar_herman.py) y [regresión de entrega](../tests/entregas_isla.hpp). En la playa oeste, SC 94 ya retiró la clase 133 cuando se devuelve el control. Dar el plátano 273 sobre Herman en marcha conserva la orden sin destino, sin mover a Guybrush de (273,120). Tras salir Herman, el siguiente plátano 274 se comporta igual. En la playa norte se llega por el poblado con el recogedor 321 sin haber activado la visita de playa. Al despedirse, SC 95 espera y Herman conserva la clase en (248,115). El destino se reconoce como actor 7. Desde la izquierda Guybrush queda en (212,115), y desde la derecha en (284,115). Los cuatro avances desde (296,123) son (293,121), (290,119), (287,117) y (284,115).

[La escena](../game/cinematics/playa.hpp) espera la llegada y conserva el lado de aproximación. Tras el gesto, SC 93 retira 321 antes de las tres frases de Herman. Tras dos ciclos de gesto entrega 277 en su puesto reservado antes de los memos 292 y se muestran las dos respuestas de Guybrush. La [sonda](auditoria_dar_herman.py) contrasta las cinco páginas con los textos del motor, el propietario y la lista. OC 312 interviene antes de SC 93 al ofrecer el collar. Al ofrecer la bala 846 o los doblones 497, el rechazo conserva el orden. Las mentas 409 se consumen al dárselas a Herman. `dar_herman.json` registra las posiciones, poses, guiones y frases. La aproximación se corrigió en las playas con la misma máscara y el mismo guion. No se midió la colocación para cada escala de las demás salas.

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

## R123 · Crédito y tarjetas

**Corregido.** [Ruta de compra](ruta_vga_stan.py) con [seguimiento de clases, dueños y orden físico](auditoria_astillero.py). Tras la consulta, la bolsa termina en 683, 800. Al entregar el pagaré 411 queda una segunda tarjeta de Stan, con el orden final 683, 800, 683. La cantidad coincide con Var[277]. El pagaré pasa a dueño 15 y se conservan 172 doblones. El [inventario](../engine/inventory/order.hpp) y el [guardado](../game/partida.hpp) preservan ambas apariciones. [Prueba de negociación](../tests/ruta_stan.hpp) y [regresión de inventario](../tests/ruta_comercio.hpp).

**Coincide en esta negociación.** Al descartar cinco extras, el primero resta cero y los cuatro siguientes restan 450 cada uno. La base baja de 8.000 a 6.200. Tras ofrecer 4.000 baja a 5.200 y tras los primeros 5.000 a 4.700. La segunda oferta de 5.000 completa la compra. Var[208] se mantuvo en cero. El valor 137 de la [prueba aislada](fidelidad/comercio.md#precio-de-las-luces-de-stan) sigue sin testigo natural.

**Prueba funcional en Web.** [Compra en Chromium](../tests/astillero.py) desde una partida preparada con 172 doblones. Se reproducen la consulta, la carta de crédito, la demostración de la caja, su apertura y el regateo. Se comprueban 12 máscaras contra las letras y la paleta del motor, la carga después de ofrecer 4.000 con `683 800 411 683` y la carga tras la compra con `683 800 683`. Las máscaras directas con la copia corresponden al contraste de R113.

## R139 · Avisos del puente

**Corregido.** [Sonda de la copia](auditoria_comercio_puente.py) y [traza del motor](auditoria_comercio_puente.cpp) con el fondo de la sala 57. La boca avanza en ciclos de tres pasos. Se respeta la pausa de tres pasos al esperar el fin de mensaje y la demora adicional de 33 en SC 55:076C. Coinciden los intervalos y 65.802.240 índices de color de 29 tramos, 1.428 ciclos de 320 × 144. La prueba aislada compone el aviso y la boca sobre el fondo. Omite a Guybrush, el cursor y el panel.

**Coincide la composición de los cuadros completos.** [Captura continua desde el mapa](auditoria_avisos.py). Durante tres avisos seguidos, 1.065 de 1.070 cuadros tienen una imagen idéntica en la traza de Isla. Durante el saludo y su segunda frase coinciden otros 218 de 220. Los siete cuadros restantes contienen únicamente píxeles RGB completos del anterior o el siguiente, según la zona que ya se había actualizado. Se registran por separado en `puente_continuo.json`. La prueba excluye el panel y el rectángulo de Guybrush (X 55 a 104, Y 70 a 143), con el cursor fuera de escena. Se normalizan los seis bits de cada canal. Compara las composiciones, sin exigir que el refresco del monitor y los pasos del juego sean el mismo reloj.

## R141 y R143 · Seguimiento del tendero

**Corregido en R143.** [Seguimiento continuo](auditoria_seguimiento.py) desde la tienda hasta casa de Carla. En 209, la colocación bruta (111,125) se proyecta primero a (111,110) durante la carga desde 217. El primer avance es (116,111). [El motor](../game/rooms/seguimiento.hpp) conserva esta fase para el guardado y lee las partidas previas. [Pueblo](../tests/pueblo.cpp) y [la sonda aislada](comercio.py) usan la proyección observada. Tras agrupar posiciones consecutivas iguales y excluir la colocación inicial se cotejan 422 posiciones en doce tramos. En el barranco, SC 64, LS 203 y LS 205 ocupan las ranuras 1, 10 y 11. En la muestra de referencia, Var[163] toma 114 en el cuadro 114.413, se abre 502 en 114.571 y el tendero pasa por (154,124) en 114.607.

**Límite de R141 y R143.** La traza conserva pose, orientación y caja. La comparación continua mide posiciones estables. El [contraste de las poses de espaldas](fidelidad/cierre-comercio.md#r141) sigue siendo aislado. No se ha comparado la mezcla del tema del cartel con los efectos.

## R149 · Cámara

**Coincide durante la marcha.** [Traza de la partida](auditoria_seguimiento.py) frente a [seguimiento de cámara de Isla](../tests/seguimiento.cpp). Coinciden borde y estado en 318 transiciones estables de seguimiento a Guybrush, 204 en la sala 33, 22 en la 34, 79 en la 35 y 13 en la 61. Se excluyen cuadros de escritura parcial, saltos de más de ocho píxeles y modos distintos del seguimiento. Las restricciones y cortes de otras salas conservan el [alcance anterior](fidelidad/cierre-comercio.md#r149).

## R151 · Ocupación de guiones

**Coincide en los seis órdenes.** [Reclutamiento](ruta_vga_tripulacion.py) tras la [ruta del tesoro](ruta_vga_tesoro.py). [La prueba de las seis permutaciones](auditoria_tripulacion.py) detecta LS 200 en la ranura 3 antes de SC 49 en la 7 al entrar en la sala 50. Coinciden en 373 o 374 cuadros por visita. Se alcanza una sola vez la escena de la sala 70, quedan activos los bits 76, 88, 89 y 447 y se vuelve al mapa con control y 172 doblones. No se observó la ocupación inversa de la prueba preparada. No se extrapola su frecuencia a otras partidas.

## R159 · Puerta, luces y banderines

**Limitación acotada con nueve visitas completas.** [Observación de la sala 59](auditoria_astillero.py) en las rutas OCM y OMC, tres visitas por ruta y 45.981 y 45.917 cuadros de sala respectivamente. Una repetición de OCM con otra cadencia recorrió 45.861 cuadros. En todas se ejecutan SC 56 y LS 205. La puerta 682 cambia, se detectan 260, 369 y 361 configuraciones de banderines y las seis luces 684 a 689 permanecen apagadas. No se observó LS 202 en ninguna ranura. La [sonda de activaciones](auditoria_comercio_activaciones.py) comprueba también los destinos calculados con un control positivo para 202. Falta una primera llamada ordinaria a LS 202 en esta sala. No se deduce su imposibilidad a partir de estas visitas.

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
python -B -X utf8 research/partida_completa_vga.py --ruta tripulacion --orden CMO --estados --hasta isla_recoge --salida build/partidas_t
python -B -X utf8 research/auditoria_dar_herman.py
python -B -X utf8 research/auditoria_entrega.py
python -B -X utf8 research/auditoria_comercio_ventas.py build/ventas.exe
python -B -X utf8 research/auditoria_comercio_limas.py build/ventas.exe
python -B -X utf8 research/auditoria_seguimiento.py build/pueblo.exe build/seguimiento.exe
python -B -X utf8 research/auditoria_comercio_puente.py build/puente.exe
python -B -X utf8 research/auditoria_avisos.py build/puente.exe
python -B -X utf8 research/auditoria_tripulacion.py
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /Od /I. /Ibuild/win research/auditoria_panel_comercio.cpp /Fobuild/panel.obj /Febuild/panel.exe /link /STACK:33554432
python -B -X utf8 research/auditoria_panel_comercio.py build/panel.exe --cueva
python -B -X utf8 research/auditoria_retirada.py
python -B -X utf8 research/auditoria_astillero.py --desde ruta_OMC
python -B -X utf8 research/auditoria_astillero.py --desde ruta_OCM
python -B -X utf8 research/auditoria_comercio_menus.py build/menus.exe
cl /nologo /std:c++20 /utf-8 /EHsc /I. research/contraste_comercio_ordenes.cpp /Fobuild/ordenes.obj /Febuild/ordenes.exe
python -B -X utf8 research/auditoria_ordenes_comercio.py build/ordenes.exe
python -B -X utf8 research/contraste_comercio_ordenes.py build/ordenes.exe
```

Las dos pasadas de astillero reutilizan el mismo nombre de informe. Guardar una copia de `astillero_medidas.json` entre ambas si se quieren conservar los dos. Las sondas de partida no modifican el contenido de los discos.
