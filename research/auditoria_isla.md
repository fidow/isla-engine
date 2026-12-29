# Isla Mono en VGA

Cada R conserva el alcance de [la ficha anterior](fidelidad/cierre-isla.md). Una comparación de guiones ejecuta las rutinas de la copia local en el [entorno de escenas](auditoria_escena_isla.py). Una comparación de imagen usa la memoria de vídeo de esas rutinas. Una prueba de guardado o del navegador acredita el comportamiento de Isla Engine. Son evidencias distintas.

## Comparación de la partida completa

[La ruta de la isla](ruta_vga_isla.py) se juega desde la llegada a la playa en LF 20 con teclado y ratón. En una rama se conserva el barco y en la otra se hunde antes de acertar a la palmera. Las dos llegan a LF 39 con la cabeza 311. El punto `isla_cabeza` está situado tras la entrega de 860 y antes de devolver 321 y recibir la llave 277. La [comprobación directa](auditoria_isla_directa.py) vuelve a esos puntos de la copia local. Los cuadros de esta herramienta corresponden a la salida del núcleo a unos 70 Hz. No son los pasos de 30 Hz del motor ni los ciclos de guion de tres pasos.

**Interacciones corregidas.** Al pulsar con el botón derecho en cuerda 842, pólvora 848, bala 846 o barca 271, el verbo sugerido es Mirar (9). La calavera 317 no sugiere verbo (0). Las cinco acciones mantienen al dueño 15. Para llevarse los objetos hay que elegir Recoger, y para embarcar, Usar. Usar la bala sola devuelve la negativa general. Usar la piedra 163 con la bala sí funciona. Se verifican [las acciones del motor](../tests/debug.cpp) y [las dos rutas](../tests/recorrido.cpp).

**Barcas.** [barcas](auditoria_isla_directa.py) repite en (100,111) el clic secundario de las otras tres playas. En ellas el objeto es 18, con sugerencia 0. Si está seleccionado Ir a, el viaje empieza directamente. En LF 130, 131 y 132 se entra respectivamente en LF 3 en (136,191), LF 5 en (137,137) y LF 6 en (291,141). Esta rama es distinta del objeto 271 de LF 20.

## R23 y R200 · marcha y seguimiento

**Corregido y comparado.** [Sonda](auditoria_mapa.py) y [motor de contraste](auditoria_mapa.cpp). A pie el protagonista daba un paso de mapa en cada actualización de 30 Hz. Un ciclo del original dura tres de estas actualizaciones. También se aplicaba la misma marcha al clic libre y al punto de aproximación de un objeto. En 80 recorridos se compararon 9.954 ciclos en los cinco mapas, siete sectores y los 14 bordes a pie de SC 34. La proyección respeta las cajas cerradas al entrar. Se cubren el río, las prioridades de selección y el caso de la zona 14, donde el intento de marcha sin camino consume dos ciclos antes de continuar con la salida en el tercero.

**Corregido y comparado.** En el claro se combinan SC 2 y SC 43. Tras las salidas 279 y 280 se ejecutan juntos SC 43, LS 202 y LS 200. Las 112 combinaciones cubren ambas puertas, uno a cuatro plátanos y dos órdenes de ranuras. Hay 64 casos desde (151,126) y 48 desde (149,125), con 2.072 ciclos en el claro y 14.560 en la selva. Se cotejan posición, orientación, continuidad de SC 43 y ambos registros de azar. En 50 casos el mono abandona el seguimiento y en 62 continúa. LS 200 puede sortear y esperar incluso cuando SC 43 sigue activo. El sorteo y el paso del actor no tienen por qué ocurrir a la vez. Al partir de (151,126), la fase inicial permite un paso extra del mono al salir por la izquierda. Hay 21 ciclos hasta esa salida frente a 16 hacia la derecha.

**Corregido y comparado.** En la grieta se cruzaron dos actores en reposo a ocho distancias, cuatro orientaciones del mono y dos estados de LS 200. Los 18.432 resultados de LS 203 usan las bandas de ocho píxeles de los dos trajes construidas por DOS. El actor 1 tiene prioridad y la distancia al mono ha de ser menor que cuatro. El control de LS 200 evita señalar al mono cuando no está de paseo.

**Comparación directa de la partida.** [salida y rechazo](auditoria_isla_directa.py) arrancan de los cinco puntos de entrega y del primer encuentro de [la ruta de la isla](ruta_vga_isla.py). Al salir por cada puerta tras el primer plátano, LS 202 se ejecuta antes de SC 43 en el mapa. Entre el segundo y el cuarto ocurre al revés. Tras el quinto ya no hay LS 202. Volver al claro después de una entrega inicia LS 204. Dar otro plátano en esa visita reproduce el orden de la primera entrega y la siguiente vuelve a invertirlo. Esto se observa en las ranuras activas del intérprete original, sin alterar los guiones ni su estado.

**Corregido y comparado.** Al rechazar la calavera 317, LS 204 desencadena el gesto 8 del mono al inicio de la visita. Una vez iniciado el seguimiento se conserva la pose 3. En la copia completa, el mono retoma LS 200 en el primer caso y SC 43 en el segundo. La [sonda de los gestos](auditoria_gesto_mono.py) ejecuta LS 202 a 204 y la rutina de dibujo B8D1 con el diálogo y los cambios de dueño omitidos. En 40 variantes, con dos lados y cinco fases de la cola, coinciden [920 cuadros y 684.343 píxeles de los dos actores](auditoria_gesto_mono.cpp). Comprende el giro tras el rechazo, el gesto de entregar y los trajes 6, 74 y 1. Los registros de la [prueba de alimentación](alimentar.py) cubren 184 muestras.

**Corregido y comparado.** En [salidas_claro](auditoria_isla_directa.py) se prueban los doce verbos de 279 y 280. Solo Ir a sale a LF 2. Mirar, Usar, Coger y los demás verbos con respuesta de SC 3 llevan a (52,81) o (304,98). Hablar no selecciona estas puertas. Dar una de las salidas al mono intenta recogerla primero y obtiene la negativa de Coger. Elegir Dar con 273 y hacer clic en el suelo o la salida mantiene la selección con el protagonista inmóvil. El [motor](../game/cinematics/mono.hpp) ordenaba caminar al fallar el blanco y cambiaba de sala incluso al examinar las salidas. [checkGroveTargets](../tests/isla.cpp) comprueba las 24 órdenes, las dos posiciones de llegada y los clics sin destinatario.

**Solapamiento en la partida.** En la marca local del claro, al esperar 1.538 o 1.539 cuadros después de elegir el primer plátano, el mono se aleja hacia el árbol al señalar (119,97). LS 201 queda activo y se mantienen las variables 107, 108 y 144 en 3, 273 y 0. La ruta vuelve a señalar al mono cuando termina la trepa. En ambos ensayos la entrega tuvo éxito en (204,93) y el contador pasó una sola vez a 1. El instante depende del generador de esa partida.

**Regresión del motor.** [Marcha](../tests/mapa_mono.hpp), [depuración](../tests/debug.cpp), [entregas](../tests/isla.cpp) y [navegador](../tests/seguimiento.py). LS202 conserva la fase de seguimiento y la espera del paseo al cargar. FIRST43 guarda el orden de las ranuras al salir y la primera marcha tras una entrega. TURN8 conserva los pasos de giro del rechazo. Se recargan los 3 pasos del giro corto y los 9 del largo, y se comprueba la siguiente actualización en cada uno. Se rechazan duración cero y destino vertical. Una partida justo después de la entrega puede no haber ejecutado aún la primera marcha de SC 43. El seguimiento con contador inicial −1 es válido en ese instante. Se prueba el guardado y la primera actualización al recargar las cinco entregas. Comprobar la continuación de una partida del motor no demuestra que lea guardados del juego original.

**Límite.** La sonda de 112 casos sustituye la carga de sala por sus cajas, proyección y fragmento de entrada. La cámara y el resto de guiones siguen activos en las diez salidas de la partida completa, que comprueban el orden de los guiones. Los dos registros se complementan. Sigue sin demostrarse una forma normal de recuperar el [pollo 391](fidelidad/cierre-isla.md#r200) consumido en la cocina.

## D148 · Cámara de la explanada, LF 12

**Comparación con la copia en ejecución.** Al entrar desde el este, la copia mostraba el borde izquierdo en 0 en las 24 marcas de partida. Isla Engine volvía a centrar la imagen en cada dibujo y terminaba la entrada en 64. Ahora fija la vista al pasar por la puerta, conserva las franjas de ocho píxeles mientras se camina y espera al centro 624 si LS 202 tiene que desplazar la cámara para mostrar la verja.

La [sonda de la copia](auditoria_explanada.py) toma la última observación de cada ciclo de Var[11]. La cámara se lee de las franjas visibles. Var[2] todavía puede contener el centro anterior. La [sonda de Isla](auditoria_explanada.cpp) entra desde el mapa este y recibe clics de pantalla, la tecla de Tirar y los intervalos entre órdenes efectivas. No se le asignan la cámara ni las posiciones esperadas. Las órdenes se sincronizan en el primer ciclo de movimiento de la copia. La medida excluye la latencia del ratón anterior a ese ciclo y el tiempo de carga de los discos.

| Tramo | Resultado directo |
|---|---|
| Entrada desde el este | Coinciden los siete ciclos desde (174,127) hasta (224,136), con la cámara en 0. |
| Ida al ídolo, nariz, balanceo, verja, santuario y vuelta a la jungla | En los [26 recorridos guardados](auditoria_explanada.json) coinciden sala, coordenadas, orientación y cámara en 10.723 ciclos. Se usan las entradas de ratón y teclado de las 24 partidas y dos variantes, una con pausas y otra con el clic en el borde de la nariz. |
| Nariz sujeta | En (676,111) se observaron desplazamientos de 464, 512, 520, 528, 536 y 544. En 464 hay que acercarse más para ver el punto (810,52) de la verja. |
| Cruce de la verja y regreso | Se conserva el último paso en (813,85). En el santuario se llega a (186,120) mirando a la derecha, con cámara 24. Al volver, el primer paso visible de la explanada está en (811,86), con cámara 640. Al salir por la izquierda se gira antes de pasar al mapa este. |

**D155 · Marcha y tiempos.** Al salir de la nariz, el motor daba dos pasos y reanudaba la marcha un ciclo tarde. En la copia la orden llega después de la consulta de LS 202. LS 203 detiene al personaje tras el tercer paso. Al devolver el control, un ciclo consume siete u ocho unidades de reloj. En diez ciclos transcurren 61 o 62 unidades y termina la espera de 60 de LS 205. El [cronómetro](reloj_isla.py) mantiene también la medición aislada con seis unidades constantes por ciclo, que da once ciclos. En el borde y=129 que comparten las zonas 8 y 13 se recupera la zona 13 para el regreso hacia la nariz. La prueba incluye el giro y la dirección de salida en ambas puertas.

**D156 · Objetos superpuestos.** En cuatro estados se compararon 396 lecturas de Var[180] con la selección del motor. En (652,55) se señala la nariz 149 antes de tirar y el tótem 143 mientras está sujeta. El mono 62 se activa al recibir la llave de Herman, según SC 93 en 00C3. Con la llave, (652,78) sigue señalando el tótem y (660,78) señala al mono. Sin ella, (660,78) está libre.

**Pruebas del motor.** [Guardado](../tests/plaza_mono.hpp) cubre el desplazamiento aún en curso, las partidas antiguas sin `@FOLLOW` en la entrada y la fase del balanceo. [Depuración](../tests/debug.cpp) comprueba que Herman espera al centro de cámara de LS 209. En [Chromium](../tests/explanada.py) se localiza el fondo en el lienzo, se observa la capa 147 con y sin el mono y se recarga antes de cruzar al santuario. Estas pruebas no comparan píxeles o audio con la copia original.

Compilar `auditoria_explanada.cpp` como `prueba_isla`. Sin opciones se reproducen las órdenes guardadas y se verifican las huellas SHA-256 de las secuencias. Con `--original` se necesitan las 24 partidas de `build/partidas` y la configuración de [Partida](partida_vga.py). Se comparan los valores de cada ciclo de la nueva captura. La fase de entrada puede variar al restaurar la máquina. En la segunda ejecución coincidieron 10.706 ciclos. Añadir `--guardar` solo para sustituir la referencia tras comprobarla.

```sh
python -B -X utf8 research/auditoria_explanada.py build/explanada.exe
python -B -X utf8 research/auditoria_explanada.py build/explanada.exe --original
```

## R77 · nariz del santuario

**Corregido y comparado.** [Sonda](auditoria_plaza.py) y [motor de contraste](auditoria_plaza.cpp). SC 43 sigue avanzando mientras LS 204 abre y LS 203 cierra. El protagonista conserva la pose 12, celda 44, mientras sostiene la nariz. El mono llega a (676,111) con LS 205 y continúa oscilando tras recuperar el control. La acción 9 del traje 74 recorre las celdas 14 a 20. Antes quedaba quieto en la 14 y desplazado a (677,109). Se cotejan 128 salidas desde ocho posiciones con cuatro orientaciones y cuatro órdenes de marcha, 10.020 ciclos y 5.952 celdas. La devolución del control llega de 45 a 99 ciclos después de soltar la nariz.

**Regresión del motor.** [Prueba de explanada](../tests/plaza_mono.hpp). Se verifica la pose sostenida, la salida de la espera y la reanudación tras guardar y cargar el balanceo en curso con `SWING`. La sonda parte con la cámara ya centrada en 624, omite la escritura de los objetos en vídeo y controla las celdas elegidas antes de dibujar.

## R99 · catalejo

**Coincide en la imagen del actor.** [SC 154 y dibujo VGA](auditoria_imagen_isla.py) frente al [dibujo del motor](auditoria_imagen_isla.cpp). Siete ángulos en la cima y otros siete en la terraza. Los 636 cuadros y 218.391 píxeles de actor coinciden por posición e índice de color en las fases de alzar, inclinar, enderezar y bajar. La cima emplea escala 140, la terraza 255. Ante las acciones inexistentes 10 y 11 del traje 100, se conserva la celda 9 de la acción 6. Se excluyen la aproximación y el intervalo de lectura en ambos lados. La ola y el brillo físico del monitor conservan el [límite de paleta](fidelidad/cierre-isla.md#r61).

## R101 · dos aves

**Corregido y comparado.** [SC 41, 38, 39 y 37](auditoria_imagen_isla.py) dibujan ambos trajes en una superficie de 320 × 200. La rutina B83E ordena por la altura de suelo común a 200. B8D1 dibuja los actores 3 y 4 con su elevación y escala. Se cotejaron las pasadas, la espiral y la órbita en cinco posiciones fijas, más tres ensayos del límite inferior. Los 1.878 ciclos, 3.113 estados de ave activa y 671.160 píxeles coinciden. En la sonda se omiten los nombres y la caché, y las consultas de cadenas leen los bytes de SC 96. Se usa el índice 254 como fondo vacío tras comprobar que no está en la paleta de los trajes. El ensayo no mide el borrado sobre el mapa ni el texto del puntero.

**Regresión del motor.** [Recorte](../engine/graphics/screen.hpp) y [checkVultures](../tests/isla.cpp). E1C1 descarta la celda entera si la suma de su primera fila y su altura de origen llega a 256. Con el ave de 62 filas en Y=229 quedan 31 píxeles y en 230 ninguno. En la primera entrada de cada ave, Y=234, se veían dos píxeles extra. Se comprueba también que la celda siguiente dibuja 30.


## R55 y R195 · salida del poblado

**Comparación directa.** [fuga](auditoria_isla_directa.py) registra todos los cuadros RGB entre el clic en el hueco y el primer control del mapa. La transición recorre 27 → 25 → 6. La cámara avanza en incrementos de ocho hasta 264, centro 424. Las dos primeras páginas están en el mismo mensaje. A velocidad normal los máximos de 5978 fueron 147, 168, 114, 132, 183 y 309. Al redondear a múltiplos de seis unidades de guion equivalen a 75, 84, 57, 66, 93 y 156 pasos si se leen enteras. La impresión comienza en X=355, 385, 418, 441, 468 y 509. La sexta queda interrumpida al llegar a la salida. El control vuelve en (126,64). La sonda guarda por separado el primer cuadro con control y la primera imagen no negra del mapa. En las repeticiones locales hubo cero o un cuadro de diferencia.

**Corregido y comparado.** Al finalizar las páginas 2 a 5, las filas 13 a 37 de la imagen vuelven al fondo sin texto durante un ciclo, en X=418, 441, 468 y 509. En ambas velocidades los recortes de los dos últimos pasos en X=558 y 559 son distintos antes de que LS 210 continúe desde 0043. El [motor](../game/cinematics/aldea.hpp) omitía las cuatro pausas y el último paso. La [regresión de la huida](../tests/entregas_isla.hpp) verifica las páginas, quién habla, los silencios, la dirección y el destino. La sexta página aparece en el paso 603 al terminar el movimiento a X=511. Se mantiene hasta el cambio de sala en 678. Son 75 pasos visibles frente a los 84 de la [reconstrucción anterior](fidelidad/isla.md#poblado).

**Comparación a velocidad máxima.** Pulsar tres veces `=` antes de entrar pone la variable de velocidad en cero. Las ocho páginas alcanzan un máximo de 60 unidades cada una. La última empieza tras tres ciclos sin texto. El segundo anfitrión pasa de izquierda a frente y derecha en X=443, 444 y 446 de Guybrush. La frase desaparece en X=459 y se conserva la orientación final. En velocidad normal la salida se produce antes del giro.

**Alcance.** Se guarda una huella de la salida completa y capturas del cambio de sala, de las páginas y de los huecos sin texto. El [reloj del texto](reloj_isla.py) coteja con el [motor](reloj_isla.cpp) 226 muestras de marcha, cámara y cola de páginas de la fuga a velocidad normal. Las [voces](voces_isla.py) se cotejan por separado. Un barrido de vídeo puede coincidir con una escritura parcial en memoria, por lo que las posiciones al iniciar el texto y al terminar el movimiento de ese ciclo pueden diferir. No se compara cada píxel de la secuencia completa con Isla Engine.

## R75 · opción cuarta y ofrenda

**Corregido y comparado.** En la [partida de referencia](auditoria_isla_directa.py), al elegir 4 por primera vez, Guybrush intenta escapar. Las X son 405, 397, 389, 381, 373, 365, 372, 380, 388, 396, 404 y 405. Los tres guardianes giran a la vez de izquierda a frente, derecha, frente e izquierda. Se recupera el menú. LS 207 trae al mono de tres cabezas desde (582,137) hasta (540,143), primero andando, después quieto y finalmente con el gesto 6. Al ofrecer el ídolo durante la visita vuelve a (610,138). Repetir 4 agota el truco. La [regresión de entrega](../tests/entregas_isla.hpp) verifica las siete posiciones de entrada, nueve de salida, pausas, retorno al menú y segunda elección.

**Corregido y comparado.** El bit 354 distingue el intento de despistar de la petición de regalo. Al pedir la ofrenda, el control vuelve mientras todavía se ve «¿Y bien?». Pulsar solo el ídolo 738 no lo entrega. Dar conserva la selección al señalar suelo vacío, con variables 107 a 110 iguales a 3, 738, 0 y 132. Hay que elegir a los habitantes en 972. Entonces se activa el bit 97 y el ídolo pasa al dueño 0. Esc durante la espera devuelve a LF 27 con el ídolo en la mochila. La [regresión](../tests/entregas_isla.hpp) comprueba esperas, bloqueo de salida, cancelación y entrega. Se mantienen los cinco bits de respuesta al [guardar y cargar](../game/partida.hpp).

**Límite.** La ruta sincroniza dos visitas, con las orientaciones que dejan esas elecciones. No genera todas las permutaciones de las orientaciones heredadas ni todos los sorteos ambientales.

## R127 · retirada de Herman

**Corregido y comparado.** [oeste](auditoria_isla_directa.py) sigue al actor 7 desde la lectura de la nota en LF 130 con el barco hundido. Se observan 32 posiciones de entrada de (241,73) a (243,120). Herman gira a derecha y pasa por las poses 4, 5 y 8 de conversación. SC 92 inicia la retirada SC 94 y devuelve el control con Guybrush en (273,120) y Herman en (243,118). Al ordenar caminar hacia (194,121), Guybrush camina hasta (194,114) mientras Herman sigue hasta (241,73). Antes, el control se retenía hasta que desaparecía.

**Regresión del motor.** [checkBeachVisit](../tests/isla.cpp) compara la secuencia de ida y las 30 posiciones de vuelta. Reconstruye cada posición de regreso desde el inicio de la retirada y el número de pasos. [La prueba de carga](../tests/debug.cpp) recarga en el primer paso libre, verifica la etiqueta opcional WALK94, rechaza una dirección inválida y compara la marcha con y sin una orden al protagonista. El ensayo de otras dos playas y ambos estados del barco es funcional. No mide cada réplica en esas otras ramas.

## R183 · giro y cancelación

**Corregido y comparado.** Tras mirar 962 y luego 963, la [captura de la choza](auditoria_isla_directa.py) sitúa al protagonista en (388,123). En la segunda frase continúa con la pose 4 y gira de espalda a izquierda y a frente, direcciones 3, 0 y 2. La izquierda ocupa un ciclo. [El motor](../game/cinematics/aldea.hpp) pasaba directamente a frente. Se ha añadido [una regresión de ambas fases](../tests/debug.cpp). La ofrenda se observa en R75 antes y después de elegir el ídolo y en la rama de Esc. No se pulsa Esc en cada cuadro del primer plano.

## R185 · libro y cabeza del navegante

**Comparación directa.** [favor](auditoria_isla_directa.py) vuelve a LF 25 después de hacer las paces. Los actores 5, 4 y 3 aparecen en las X 230, 205 y 180 y las direcciones iniciales 0, 0 y 2. En la primera frase ocupan (380,135), (355,138) y (330,140), mirando a derecha. Dar 860 recorre 25 → 86 → 25. Guybrush pasa de (437,136) con traje 1 a (405,140) con traje 92 y recupera el traje 1 al volver a LF 25. El dueño de 311 y 312 pasa a 1 y aún no tiene la llave 277.

**Límite.** Se guarda el máximo de los canales RGB de cada cuadro y una huella de toda la secuencia. En la reproducción de referencia hay dos intervalos negros, de 74 y 63 cuadros. La [prueba del motor](../tests/entregas_isla.hpp) verifica diálogos y entrega. El tiempo de carga de una sala en el núcleo de referencia no mide el fundido del motor.

## R79 · llave y oreja

**Comparación directa.** La [ruta de 277](auditoria_isla_directa.py) entra a LF 69 desde LF 12, usa la llave en (366,58) y devuelve el control en LF 12 con cámara 640 en (876,80). Se registra el vídeo y el máximo de los canales RGB. No se observó un cierre en esta ruta. El [ensayo de la oreja](oreja.md) y la ejecución del original no descartan que LS 201 se invoque por un número calculado. El cierre sigue reservado a depuración. La gestión de la precarga del original no tiene equivalente en el motor.

## R61 · costas y mapa

**Corregido y comparado.** [Recorridos](auditoria_litoral.py) y [motor de contraste](auditoria_litoral.cpp). En la barca se aplicaba una actualización a 30 Hz donde la marcha avanza por ciclos de tres pasos. La clase 10 permite que el actor vaya al punto pulsado en el borde. El objeto 40 conserva su coordenada y orientación de acceso. La ejecución de SC 33 espera un ciclo desde que el protagonista se detiene. Esa espera también se ve al entrar [en la grieta](grieta.md). Las entradas proyectan la coordenada del actor sobre las cajas activas. Al dinamitar la presa, por ejemplo, la coordenada dada por el guion es (148,151), pero la posición final en LF 4 es (147,151), comprobada en el punto `isla_presa`.

**Comparación directa.** 50 recorridos desde la partida, a pie y en la barca, con posición, orientación, ciclos y coordenadas estabilizadas después de cada transición. **Contraste con recursos y guiones.** 65 recorridos adicionales sobre siete sectores de mar con 2.306 ciclos y las 20 zonas de selección. Dos de los sectores de LF 4 se han ensayado por separado sin una ruta directa de entrada en la partida.

## R61 y R97 · límites de la medición

El [DAC](dac_vga.py) mide los valores escritos. La secuencia RGB anterior corresponde al núcleo local y no a la respuesta analógica de un monitor. En [sonidos](fidelidad/sonidos.md#otras-escenas) se cotejan órdenes del controlador. Esas órdenes no miden la ganancia de una tarjeta de sonido ni su salida acústica.

## R200 · lectura y roca de LF 15

**Corregido y comparado.** [memos](auditoria_isla_directa.py) recorre las notas del río, la terraza antes y después del disparo, la choza, las playas oeste y norte, la charca, la botella y la relectura de 292 desde el inventario. En la copia local, el traje 68 mira a izquierda en 293 y 297, y a derecha en el resto. La relectura empieza con el gesto 6. El habla alterna 4 y 5 y termina con el gesto 7. Los gestos 6 y 7 duran unos 78 cuadros de salida, equivalentes a once ciclos de guion. El motor solo dibujaba la pose 5 de frente en la terraza. Ahora se elige [el traje por página](../game/rooms/archipielago.hpp) y [se conserva durante el dibujo de la sala](../game/cinematics/playa.hpp), incluyendo la choza.

**Corregido y comparado.** En el río, Guybrush queda en (121,139) al recoger la piedra y el memo. La caja 10 tiene profundidad 1. Sin aplicar la máscara se dibujaban 87 píxeles de las piernas por delante de la roca en cada una de las poses 4 y 7. Aplicar solo el fondo eliminaba otros 50 que sí debían verse. Al combinar la profundidad de la caja con las máscaras actualizadas por 163 y 295 coinciden los 441 y 407 píxeles visibles de ambas poses. La [regresión de lectura](../tests/isla.cpp) compara la zona con el dibujo real de Landing, la roca y sus dos sustituciones. También comprueba los seis destinos de las notas y el gesto al releer. [La terraza](../tests/debug.cpp) cubre los dos avisos y la relectura después de cargar.

**Alcance de la imagen.** La [comparación de RGB](auditoria_lector.py) toma las capturas del núcleo y busca una fase del [lector del motor](auditoria_lector.cpp) compatible con todos los píxeles dibujados por el traje. Coinciden los seis bits altos de cada canal en 9.524 píxeles de 19 capturas. Las escalas son 252 en la botella y 255 en el resto. Se incluyen nueve fases posibles de habla y once de cada gesto. Este criterio no mide la fase exacta al cambiar de página, el fondo fuera del actor ni la duración de la carga. No se dispone de una segunda configuración de discos para contrastar la otra variante. El número de píxeles varía ligeramente con la fase de la boca.

## R200 · sacudida del platanero

**Comparación directa.** [cumbre](auditoria_isla_directa.py) restaura el mismo punto anterior al disparo en LF 11 y pulsa en (210,98) con ocho esperas de 0 a 49 cuadros. Se comparan las primeras 42 filas en una franja fija de 158 píxeles con cuatro recortes del fondo. La imagen se desplaza entre cero y tres filas hacia arriba. Cuando se desplaza, todos los píxeles de las filas que entran por abajo son negros, como en la [prueba del motor](../tests/temblor.hpp). Se comprueba también la vuelta al encuadre inicial y se guarda una captura de cada desplazamiento.

**Límite.** El contador 1574 estaba en las fases 1, 4 y 5 al detectar la tabla 4F3C activa. Se mantuvo activa durante 21 o 22 cuadros del núcleo, cerca de nueve pasos de 30 Hz. Las escrituras del controlador y las imágenes de salida no avanzan una por una. La [sonda del registro](temblor.py) prueba las ocho fases posibles y 72 pantallas del motor. El inicio de la sacudida depende del instante de pulsación. La medición de vídeo no establece una fase común para todos los equipos.

## Pruebas del motor en Chromium

Con la compilación VGA de depuración de la serie web42 pasaron [seguimiento](../tests/seguimiento.py), [aldea](../tests/aldea.py), [terraza](../tests/terraza.py), [cumbre](../tests/cumbre.py), [playa de Herman](../tests/herman_playa.py), [plaza](../tests/herman_plaza.py), [fuerte](../tests/herman_fuerte.py) y [recogida de objetos](../tests/recogida_isla.py). La prueba de la aldea espera los glifos del agradecimiento antes de saltarlo. La de la playa detecta el panel mientras Herman aún es visible y verifica la orden Mirar en el título. Estos ensayos usan el motor y sus propios guardados. La tanda es anterior al cambio de verbos en 279 y 280 y al de pausas de SC 99.

## Reproducción

Con la copia local, los recursos de la compilación VGA y las dependencias de las sondas disponibles, compilar cada pareja con los mismos directorios de inclusión de la prueba de isla. Ejemplo en la consola de desarrollo x64 de Windows, con la cabecera generada en `build/win`.

```powershell
foreach ($caso in 'mapa', 'plaza', 'imagen_isla', 'gesto_mono') {
    $base = "auditoria_$caso"
    cl /nologo /std:c++20 /utf-8 /EHsc /bigobj /Od /I. /Ibuild/win "research/$base.cpp" "/Fobuild/$base.obj" "/Febuild/$base.exe" /link /STACK:33554432
    python -B -X utf8 "research/$base.py" "build/$base.exe"
}
```


La comparación de la partida usa [Partida](partida_vga.py) y la copia local preparada para esa herramienta. En cada rama, registrar el punto de llegada, pasar `jugar(g, marca, alterna)` de [ruta_vga_isla](ruta_vga_isla.py) y hacer que `marca(nombre)` llame a `g.dump(nombre).snapshot(nombre)`. Con las dos carpetas de estados, ejecutar lo siguiente. El directorio `auditoria/` de cada carpeta contiene `isla.json` y los PNG. Los estados de memoria se mantienen locales.

```powershell
python -B -X utf8 research/auditoria_isla_directa.py build/normal
python -B -X utf8 research/auditoria_isla_directa.py build/herman --oeste
cl /nologo /std:c++20 /utf-8 /EHsc /bigobj /Od /I. /Ibuild/win research/auditoria_lector.cpp /Fobuild/lector.obj /Febuild/lector.exe /link /STACK:33554432
python -B -X utf8 research/auditoria_lector.py build/lector.exe build/normal
cl /nologo /std:c++20 /utf-8 /EHsc /bigobj /Od /I. /Ibuild/win research/reloj_isla.cpp /Fobuild/reloj.obj /Febuild/reloj.exe /link /STACK:33554432
python -B -X utf8 research/reloj_isla.py build/reloj.exe
```

## D149. Entrega del recoge-plátanos en LF 25

Se restauró isla_recoge en las 24 partidas. Tras caminar a la derecha, el objeto 321 se entrega en (521,110). [La sonda de la copia](auditoria_llave.py) registra cada cambio de posición, orientación o cámara y comprueba la presencia de la llave 277 en la mochila. La segunda tanda añadió 70 refrescos después de cada tramo previo para dejar que terminara el desplazamiento de la cámara.

Las [48 observaciones](auditoria_llave.json) abarcan tres inicios distintos. La primera tanda produjo doce entradas en (443,136) con cámara 280 y doce en (451,136) con cámara 288. La segunda produjo 24 en (475,136) con cámara 312. En este último caso el personaje llega mirando al frente y gira a la derecha antes de recibir la llave. La posición final es (477,140) en los tres casos.

Antes fallaban las 24 entregas de la primera tanda. El motor apuntaba a (480,139) y centraba de nuevo la cámara durante el diálogo. [La sonda nativa](auditoria_llave.cpp) inicializa los pies, la dirección y la cámara de cada inicio y pulsa sobre Herman con Dar y el objeto 321 seleccionados. Con la corrección coinciden los 204 cambios observados contando las repeticiones, el estado final de la cámara y la entrega. La [regresión](../tests/debug.cpp) también selecciona el objeto desde el inventario. Esta medición no compara el tiempo entre cambios ni la sincronía de las frases.

Compilar la sonda como prueba_isla. El primer comando solo usa la referencia guardada. Los otros dos miden la copia local. La fase de la cámara puede variar al repetir la aproximación.

```sh
python -B -X utf8 research/auditoria_llave.py build/key53b.exe --repetir research/auditoria_llave.json
python -B -X utf8 research/auditoria_llave.py build/key53b.exe --partidas build/partidas --salida build/privado/key53
python -B -X utf8 research/auditoria_llave.py build/key53b.exe --partidas build/partidas --pausa 70 --salida build/privado/key53p
```
