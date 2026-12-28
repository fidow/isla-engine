# Travesía, inventario del barco y acciones a distancia

[Tinta e inventario](cierre-mar.md#r65) · [postes y alcance](cierre-mar.md#r167) · [viaje a la isla](cierre-mar.md#r200).

Las referencias R indican las líneas de [ROADMAP.md](../../ROADMAP.md) en `729719a`. Los tiempos se expresan en pasos de 30 Hz. Un ciclo del guion ordinario ocupa tres pasos. Una demora de `n` unidades se reanuda en el primer ciclo que deja el contador **por debajo** de cero. Por eso `delay(120)` ocupa 63 pasos.

## Reproducción

Desde la raíz, sustituir las rutas de los ejecutables por las del equipo. Las sondas de Python leen la copia de estudio en `MONKEY`, los listados y los recursos. Para la ejecución x86 se requiere Unicorn. Los ejecutables de prueba del motor trabajan con los recursos compilados.

```powershell
$bin = 'build/isla-windows-x64/Release'
python -B research/ordenes_barco.py
python -B research/reloj_barco.py "$bin/prueba_sopa.exe"
python -B research/gestos_barco.py "$bin/prueba_sopa.exe"
python -B research/voz_barco.py "$bin/prueba_sopa.exe"
python -B research/camarote_vga.py "$bin/prueba_sopa.exe"
python -B research/pergamino.py --vga
python -B research/primer_plano_meathook.py "$bin/prueba_debug.exe"
python -B research/reloj_postes.py
python -B research/cable.py
& "$bin/prueba_sopa.exe"
& "$bin/prueba_pueblo.exe"
```

- **Comparación directa.** [Reloj del barco](../reloj_barco.py) carga los bloques de los discos en memoria y llama al planificador de la copia original, su rutina de marcha o el intérprete de trajes según el caso. Intercepta las operaciones indicadas en `skip`, por ejemplo el cambio de sala o la orden de dibujo. [Cartela VGA](../cartela_vga.py) usa las rutinas de texto y los glifos del original. El parámetro `--mar` de [prueba_sopa](../../tests/sopa.cpp) entrega la traza nativa que contrasta la sonda.
- **Decisiones del original.** [Órdenes](../ordenes_barco.py) despacha en 64FE–652A instrucciones de los bloques originales. Las pruebas fijan argumentos, propietarios y estado de entrada. Las comprobaciones de interfaz empiezan en SC 4, 03BE, después de seleccionar el objeto. Miden la composición de una orden, sin simular el controlador físico del ratón.
- **Inspección de datos.** [Secuencias](../secuencias_barco.py), [embarque](../zarpar.py), [receta](../sopa.py), [inventario](../inventario_seis.py), [preposiciones](../inventario_cocina.py), [cañón](../canon_barco.py), [vuelo](../vuelo_isla.py), [bodega](../bodega.py), [distancias](../distancia.py) y [postes](../meathook.py) se ejecutan individualmente con `python -B`. Contrastan los discos, los listados y los datos editables. Una coincidencia de recursos por sí sola no acredita una acción jugable.
- **Prueba funcional.** [Pueblo](../../tests/pueblo.cpp), [sopa](../../tests/sopa.cpp), [depuración](../../tests/debug.cpp) y [ruta de barco](../../tests/ruta_barco.hpp) ejercitan la aplicación. Con la web en `http://127.0.0.1:8138/` se pueden ejecutar [travesía](../../tests/travesia.py), [camisetas y mapa](../../tests/camisetas.py), [cocina](../../tests/fuego_cocina.py), [receta](../../tests/receta.py), [cañón](../../tests/canon.py), [vuelo](../../tests/vuelo_isla.py) y [postes](../../tests/postes.py) mediante `python -B`. Estas pruebas de Chromium observan solo Isla Engine.

## Frases habladas a bordo

**Comparación directa.** [Voz del barco](../voz_barco.py) lee las órdenes de EN 19, los textos y los códigos de espera. Ejecuta las rutinas A309–A36E y A422–A4F2 de la copia local con la fuente 2. Para las impresiones de posición fija utiliza el intérprete desde 64FE. Verifica la máscara y compara con `--voz` de [prueba_sopa](../../tests/sopa.cpp) cada posición, su índice de color y los pasos de lectura. Coinciden **45.508 píxeles** de tinta y contorno en 46 mensajes. La prueba nativa comprueba además cada uno sobre el fondo, con los actores presentes.

| Bloque | Medida y corrección |
|---|---|
| LS 200 de la cubierta | Las 22 páginas tienen anclas (110,30), (178,25), (208,30) y (143,27) para los actores 1, 4, 5 y 8. Los saltos automáticos descuentan del reloj el espacio sustituido. El primer texto empieza en el paso 9. Las pausas de los gestos y la salida ocupan 60, 36, 3 y 33 pasos. Sin intervención del jugador se llega al cambio de sala en el paso 1.953. El salto de la discusión converge en 03A7 y conserva la reacción final. |
| LS 202 de la cocina | Cada uno de los cinco ronquidos usa la posición fija (162,105) y el color 15. Duran 39, 39, 42, 39 y 42 pasos por orden de aparición en el guion. Se verifica cada variante por separado. |
| SC 105 y LS 201 | El texto de la nube se mide con pies en (197,126), el mareo y el despertar en (197,136). Se cotejan las tres páginas con la paleta normal, aislando los cuatro destellos del trazado de voz. |
| LS 206 y LS 204 | Con la cámara en 192 se centran las dos páginas del avistamiento en (134,41). El saludo a la tripulación se centra en (114,45). Tras el barrido hasta 104, el límite izquierdo desplaza el anuncio a (80,45) y la respuesta de dos páginas a (80,40). |
| OC 182 de la cocina | Al abrir desde el inventario los diez mensajes comienzan en 6, 12, 18, 24, 30, 36, 42, 48, 54 y 60. Se borran en 66 y el aviso del premio llega en 84. La recogida directa desde la despensa añade una cesión. Se sustituyeron desplazamientos fijos por dos sorteos en cada vuelta. |

El caso de OC 182 usa el estado inicial de `ScriptRandom` y los pies en (98,130) después de recoger la cacerola. El primer centro es (91,86) y el último (102,77). Otras partidas pueden llegar con semillas distintas. Se contrastan las instrucciones y el trazado por bloques, sin reproducir en el original la partida completa que precede a la cocina. Las cartelas de la travesía conservan su propio juego de caracteres y su medición independiente.

**Pruebas funcionales.** En Chromium con la web 1.3.0 se verificaron [el viaje](../../tests/viaje.py), [la tripulación](../../tests/motin.py), [el barrido](../../tests/motin_llegada.py), [los diez mensajes y el premio](../../tests/premio_barco.py), [la lectura del libro](../../tests/orden_barco.py), [la lista de la cocina](../../tests/lista_barco.py), [el estofado](../../tests/estofado.py) y [las cuatro páginas del olor](../../tests/olor_bodega.py). La prueba de [catalejo](../../tests/catalejo.py) cubre el fuerte, el río y la terraza. La de [la llave](../../tests/llave.py) coteja las respuestas sobre la oreja y la cabeza. Las capturas usan el lienzo de 320 × 200. Las etiquetas del inventario y los menús siguen en la fuente 1.

## R45 y R83. Travesía

| Pendiente | Resultado y control |
|---|---|
| Nube, marcha y mareo | **Corregido.** En SC 105 las ocho escalas empiezan en 0, 3, 6, 9, 12, 15, 18 y 21. El motor las cambiaba en pasos sucesivos. Se mantienen los cuatro destellos y la opción de suprimirlos. Desde (197,126) hasta (197,136) coinciden seis ciclos de posición, orientación y zona. Las pausas de 00D8, 00E4 y 0109 son 18, 63 y 63. Con el efecto 28 terminado en la consulta del paso 93, la música se pide en 111 y el mareo empieza en 174. La espera del sonido se reconstruye a partir del [reloj AD](../efectos_medidos.py). |
| Sueño, despertar y fuego | **Corregido.** LS 202 empieza después de 18 pasos. Después de cada mensaje las 16 demoras posibles son 63, 69, 78, 87, 93, 102, 111, 117, 126, 135, 141, 150, 159, 165, 174 y 183. LS 201 consume doce cesiones y 12 pasos adicionales, 48 en total hasta la frase. LS 200 de la cocina conserva cada pareja olla/fuego tres pasos. El motor mantiene el panel durante el sueño y recupera las órdenes al terminar el mensaje. La sonda mide las demoras, sin fijar qué interjección saldrá en una partida. |
| Avistamiento | **Corregido.** LS 206 cede tres pasos. Desde (164,79) hasta (326,121) se contrastaron los 34 ciclos originales de X, Y, orientación y zona. El motor abre las dos páginas en el paso 105 y comprueba su cierre y la cámara de 0 a 192 en incrementos de ocho. El recorrido de la cámara se verifica por separado del de los pies. |
| SC 18 y 19 | **Comparado con una limitación.** En los cuatro modos y las 16 parejas de dos niveles, la variable 351 y la profundidad de congelación se incrementan y decrementan juntas. El modo 2 conserva la orden. Los modos 1 y 3 guardan los verbos 1–128 en el grupo 2. Al salir solo 0 y 1 piden seguimiento. Al anidar 1 o 3 el grupo es compartido y la salida interior puede restaurar los verbos aunque continúe la congelación exterior. La sonda ejecuta esas entradas sintéticas y registra las llamadas de limpieza y cámara sin invocarlas. En estos tramos de Isla Engine las secuencias reales usan 1 y 2. No hay un par de escenas del barco que permita validar jugablemente los 16 anidamientos. |
| Bandera | **Coincidente.** CO 49, acción 9 hacia la izquierda, capa 2. Las imágenes 3, 4, 5, 6 y 1 se repiten cada cinco ciclos. Se muestrearon 31 ciclos. La segunda visita al mar, tras cocinar, no lleva bandera. |
| Cartelas y lectura | **Corregido.** SC 119 deja 93 pasos antes de la primera frase y 243 para la segunda. El ajuste de la fuente 4 usa los desplazamientos de cada glifo. La primera línea ahora termina en «por la». La primera cartela dura 177 pasos incluida la cesión tras el mensaje. En SC 105 se miden 33 antes de la primera página y 18 antes de «Días después», que se mantiene 123. La traza compara las cinco cartelas completas de texto, incluido el contorno. |
| Transiciones | **Corregido con prueba.** LS 200 de LF 83 y SC 105 piden 0101 antes de la sala 0. Se aplica el cierre por 13 anillos en cinco pasos y se respeta la pausa de SC 119 de 33 pasos antes del título. Las pruebas de pueblo y sopa distinguen el cierre, el negro y la nueva imagen. El efecto se mide por separado del planificador. La captura del fondo completo con audio y cursor simultáneos queda fuera de esta medición por bloques. |

Las posiciones de tinta y sus índices coinciden en los 28.226 píxeles escritos sobre una pantalla de prueba de 320 × 200. Las medidas del contador de texto son independientes de las pausas explícitas de cada guion.

| Clave | Caracteres por línea | Contador | Píxeles |
|---|---|---:|---:|
| sailing | 29, 20, 22, 24 | 345 | 6.960 |
| plan | 29, 25, 30, 16 | 360 | 7.151 |
| faint | 32, 18, 25 | 285 | 5.479 |
| courseSoup | 29, 24, 18, 24, 11 | 378 | 7.603 |
| days | 13 | 99 | 1.033 |

## R63. Primer plano, mapa y receta

**Corregido y probado para la ocupación de referencia.** [Primer plano](../primer_plano_meathook.py) compara SC 49 y LS 200 con `--primer-plano` durante 141 pasos. Las seis imágenes empiezan en 15, 21, 27, 33, 39 y 78. Coinciden las 47 peticiones de sonido 7 y se comprueba Escape. La [asignación de ranuras](comercio.md#ranuras-de-la-casa-y-espacio-final-de-la-máquina) pone LS 200 antes de SC 49 al partir de los guiones activos de la casa. También se ensayan estados con tres huecos en las primeras ranuras que invierten el orden, con 144 pasos. No se conoce la distribución real de ocupaciones de partidas enteras.

**Corregido.** SC 120 en 014A, 0161 y 023B mide una cesión de giro si corresponde, 60 pasos de despliegue y 15 de recogida. CO 68 da las mismas celdas mirando hacia ambos lados. En EN de 63 y 84 se comprueban las 256 entradas de paleta a cero, una cesión y la restauración de las 256. EX restituye las mismas entradas al salir. SC 63 delega el evento 4 de teclado y los eventos 1, 2 y 3 incrementan la variable 193. El mapa respeta el panel hasta abrirse, reproduce el traje del lector y conserva el contexto al volver. La receta comparte la pausa negra de tres pasos. Las pruebas nativas cubren la cámara, la paleta, el panel, la selección y la restauración. El clic de cierre y el retorno del inventario se comprueban también en la web. No se midió la transferencia física de la paleta a un monitor.

## R65 y R69. Tinta en tierra y pétalo en la cocina

**Corregido.** SC 104 deja la tinta 88 al desembarcar y retira el vino 108. OC 88, 0029, y OC 108, 0032, invierten los dos objetos en los 16 pares de prueba de cada uno. En los listados solo OC 176 compara el complemento explícitamente con 88 o 108. En tierra decide el otro objeto y también importa si se recoge primero.

- La tinta sobre las dos mitades de la presa termina en SC 3. La piedra 163 responde con el rechazo general o la pista sobre el metal, según se haya identificado. El recoge-plátanos llega a 00F3. El sol 194 activa el bit 542, conserva la posición del jugador y devuelve la orden. SC 2 corta el reenvío alterno en la quinta entrada. La sonda ejecuta las condiciones de cada uno.
- SC 2 pasa por 0258 antes de usar con los objetos 95, 321, 842, 582, 317, 738, 846 y 843 en el suelo. [checkForwarding](../../tests/sopa.cpp) prueba la recogida de cuerda al usar el vino, la combinación desde otra página de inventario, el sol, la presa, ambos estados de la piedra y el guardado de tinta y sol. Los casos con el cráneo, la bala, las dos cuerdas y el recoge-plátanos invocan la respuesta en C++. No simulan la llegada a esas salas.
- **Límite.** El conjunto de parejas con clase o propietario artificial mide la selección de rama en SC 2. Las respuestas específicas del resto del inventario dependen del guion de cada destino. La comparación dinámica se restringe a los destinos identificados arriba. No se ha reproducido una partida DOS para cada par de objetos y cada estado del mundo.

**Coincidente para el pétalo.** Al entrar y salir de LF 14 cambian las preposiciones de 409, 449, 721 y 729. Con los eventos 1 y 2, usar primero el fuego produce inmediatamente `(8,179,0)`. El pétalo primero espera complemento y luego OC 670 llega a SC 3 tanto con 179 como con 176. El caldero primero admite `(8,176,670)`. Al forzar 670 como argumento del fuego se alcanza 00D9, pero los caminos normales ensayados en SC 4 y 8 no componen esa orden. [checkPotPetal y checkForwarding](../../tests/sopa.cpp) comprueban el resultado y que la negativa no consuma el pétalo ni entregue fuego.

## R71 y R125. Mecha, lanzamiento y vuelo

**Corregido.** La combinación se resuelve en SC 4 y 8 antes de llegar al cañón. Los objetos 260 y 264 esperan un complemento, mientras que la boquilla 265 envía `(8,265,0)` inmediatamente. Al hacer clic solo en el cuerpo 264 el motor permitía encender una mecha sin aportar fuego. Ahora se mantiene la selección y se pide el complemento. OC 95 con 264 instala la cuerda y OC 264 con 95 la rechaza. OC 260 con 951 llega a la llamada a LS 251 en 0027. [Órdenes](../ordenes_barco.py) comprueba las condiciones de la copia original, [sopa](../../tests/sopa.cpp) verifica los clics en ambos órdenes y [cañón](../../tests/canon.py) enciende la mecha con la masa en llamas en ambos sentidos.

**Corregido.** En LS 251, 000B–002A, la mecha dura 135 pasos y no los 132 que resultaban de sumar demoras nominales. En cada uno de los 24 ciclos de la pose 6 y los 21 de la pose 7, la sonda ejecuta BB80 y BAF6 con el traje 81 precargado y compara las doce celdas siguientes. Coinciden 540 celdas. La pose 6 agota la tira y la 7 continúa su bucle. EX 19 corta el efecto 30 y la cuenta queda cancelada sin restar la carga. El motor conserva la imagen de continuación y su avance silencioso. La prueba nativa comprueba los 135 instantes de salida, la lectura de partidas anteriores y el rechazo de fases inválidas. El sufijo opcional `F` de los suministros solo se escribe si hay una pose interrumpida.

**Corregido.** Tras caminar y desplazar la cámara, SC 104 mantiene CO 80 durante 39 ciclos. El intérprete pide el sonido 29 en 8148 en el paso 99 desde la pose 6, mientras todavía se muestra la celda 23. La celda 24 se dibuja a los 102. En el paso 117 se carga el mar y CO 83 alterna dos celdas. Se han contrastado los 20 pares de altura y escala de [la tabla de vuelo](../vuelo_isla.md), de (95,4) a (14,251), repetidos cada uno tres pasos. En el paso 60 se abandona el bucle. La ruta de partida cubre el paso desde la cubierta, la continuidad del inventario y la llegada a la playa. **Límite acústico.** La sonda detecta la orden previa a la mezcla. La latencia de altavoces no puede deducirse de esa llamada. Ver [medidas de sonido](sonidos.md).

## R167. Postes, clase dinámica y Usar

**Corregido.** En el río, OC 194 gira a Guybrush con 246 y pide la pose 3 antes de la frase de Ir a. La ejecución de 0036–0043 y de la rutina de actores B81C en (164,137), zona 10, muestra el frente al primer ciclo si el actor comienza de frente o de perfil. De espaldas se ve la izquierda un ciclo antes del frente. La sonda del reloj del barco compara con el motor las cuatro orientaciones iniciales. La prueba nativa comprueba también que SC 2 deje pasar tres pasos antes de la respuesta remota y que Guybrush no camine.

**Coincidente.** [Postes](../postes.md) recoge los dos sentidos del cable. En LS 204 la subida comprende tres tramos de ocho ciclos, un ciclo a la derecha y una pausa de un ciclo antes de recuperar el control. LS 205 empieza con un ciclo y sigue con tres tramos de ocho. OC 599 ordena mirar a la derecha desde la zona 6. OC 598 conserva la orientación de llegada. Los cruces dan 35 y 40 ciclos de marcha y 51 y 56 con enganche y pausa. [Reloj de postes](../reloj_postes.py) y [cable](../cable.py) miden esas duraciones, capas y recorridos. [Pueblo](../../tests/pueblo.cpp) y [postes en web](../../tests/postes.py) verifican las orientaciones y el descenso.

**Comparado.** Al ejecutar LS 204, 00D8, la acción con 598 o 599 toma la salida 02BB a distancia. Tras LS 205, 00C8, pasa por 02D9 con marcha. Para Usar se probaron 512 combinaciones de los indicadores 7, 8 y 10 de ambos objetos, los propietarios 1 y 15 y la existencia del verbo. Se observaron once salidas, 018B, 01B3, 01D4, 01D9, 0230, 0258, 0272, 02BB, 02C8, 02D9 y 02E2. La prioridad es recoger primero el primer objeto si procede y después el segundo. La matriz empieza en 0171, fijando el resultado de la consulta del verbo. Aísla las decisiones de despacho. Los recorridos reales se prueban en los casos de poste, cocina, bodega y río.

## R169. Bodega y objetos sin imagen visible

**Limitación comprobada para la marca 321.** Con los datos iniciales de la imagen DOS, EN 8 salta desde 0038 a 00F0. Si se fuerza el bit en DS+4D6C se ejecuta 003D, se conserva el bit y se llega al comentario en dos entradas consecutivas. [Bodega](../bodega.md) documenta la búsqueda de escrituras literales y los límites de los índices calculados. La única escritura localizada exige previamente el propio bit. No se encontró una acción de partida que lo active. F8 permite ver la reacción, sin demostrar acceso normal.

**Coincidente.** LS 200 cambia de pareja cada tres pasos. [La comparación de sonido](sonidos.md) contrasta las veinte solicitudes con AdLib y la ausencia de solicitudes con tarjeta 4. **Corregido.** El reenvío del vino se mide en OC 108, 0032. Se comprueba la recogida automática de la cuerda antes de la negativa y el rechazo del fuego sin consumir vino. Para las 13 entradas de LF 8 de [respuestas.csv](../respuestas.csv), [checkForwarding](../../tests/sopa.cpp) comprueba por separado diez selecciones del escenario y sus textos, y tres acciones sobre el vino tras abrir el baúl y obtener la botella. Se comprueban también una segunda búsqueda en el baúl y el examen de la pólvora. Son pruebas de acceso y resultado en Isla Engine.

**Imágenes de inventario.** Los siete recursos 80, 91, 92, 904 de LF 7, 108 de LF 8 y 175 y 951 de LF 14 son de 8 × 8, tienen estado inicial cero y aproximación (0,0). [Órdenes](../ordenes_barco.py) prueba los 64 píxeles de cada rectángulo en `findObject`. Los cuatro de LF 7 devuelven 0. En (0,16) el de LF 8 devuelve 108 y los dos de LF 14 devuelven 951. Los cinco objetos restantes tienen la clase 24 de inicio. El rastreo de `setState` y `drawObject` omitía los estados que activa `pickupObject` por sí mismo. La [sonda de recogidas](sueltos.md#recogidas) comprueba cuáles persisten. Los objetos 80, 92 y 108 vuelven a cero. Las imágenes 175 y 951 se superponen al fondo sin modificarlo.

**Acceso corregido.** Antes de recogerlos, el buen vino y la masa en llamas responden incluso en el rectángulo sin dibujo de x 0–7, y 16–23. Se encadenan la selección de SC 23, la orden de SC 4 y el despacho de SC 2 hasta 039A, usando la entrada de verbo del bloque OC. Con el actor en el punto proyectado, el destino es (100,123) en bodega y (46,135) en cocina y la distancia es cero. Se prueban Mirar, Abrir y Cerrar para el vino y Mirar para la masa. Usar espera complemento y rechaza el segundo objeto del escenario en 0272 salvo si procede una recogida previa, como con la cuerda. Al ejecutar 7AB9–7AC8 de la recogida se activa la clase 24 y desaparece la selección en los 64 puntos. [checkForwarding](../../tests/sopa.cpp) reproduce los clics, la llegada y los textos sin anticipar la adquisición. La sonda aísla el despacho del objeto, sin medir el tiempo del camino en la copia original.

### Traslado del baúl y llegada en cubierta

**Corregido.** [Gestos del barco](../gestos_barco.py) ejecuta las esperas de OC 87, la carga de las capas del traje 67 y la marcha original de (268,130) a (156,123). En 003F se activa la pose 10. En el paso 6 se retira la imagen del baúl en el armario y en el 12 comienza el traslado. En el paso 51 Guybrush alcanza el destino. En el 54 mira al frente, en el 60 comienza la pose 11 y en el 84 reaparece el traje habitual. Se ha sustituido la marcha uniforme por el paso a través de los bordes de las zonas 0, 10 y 1. La última aproximación recorre (176,128), (168,126) y (160,124) antes del destino.

La traza `--baul` de [sopa](../../tests/sopa.cpp) coincide en las 28 muestras de posición, orientación y celda. La prueba verifica además la sustitución del hueco, la frase final y el bloqueo de guardado hasta que acaba el traslado. La sonda combina tres mediciones aisladas del original. No incluye una grabación continua desde el clic de aproximación al armario. La misma herramienta verifica [la cámara, los tres gestos de cubierta, las ramas de Usar y el sorteo al repetir la conversación](../motin.md#comparación-de-ls-204-y-oc-267).

**Coincidente.** [Pergamino](../pergamino.py) ejecuta las órdenes de impresión de EN 84 en la copia original. Coinciden los 4 082 píxeles de texto y los tres orígenes impares de la composición. Se cotejaron también las capturas `barco-receta` y `editor-receta`, con cero diferencias en 256 000 y 64 000 píxeles respectivamente.

### Camarote tras registrar el baúl

**Corregido y contrastado con VGA.** [Camarote](../camarote_vga.py) prepara 85, 86 y 87 con el armario abierto y el baúl fuera. Ejecuta las órdenes de OC 87 en 006D y OC 83 en 003F, 0043, 00AF y 00DF. La recogida del papel deja el estado de 91 en 1. La canela activa 904, y 4A5A compone 904, 91, 85, 86, 87 y 84 en ese orden. Las dos primeras capas reemplazan los mismos 64 puntos de (8,8) a (15,15). Los índices 126 y 92, presentes en 61 y 3 posiciones, pasan a 69 (RGB 19,7,0). El refresco de EE1E hasta A000 conserva el cambio tanto en la franja afectada como en la página completa. Ambos planos de profundidad quedan iguales.

Con `python -B research/camarote_vga.py build/isla-windows-x64/Release/prueba_sopa.exe` se cotejan las tres composiciones, antes de la recogida, solo con el papel y con ambos objetos, con la traza `--camarote` de [sopa](../../tests/sopa.cpp). Coinciden los 46 080 índices y los 11 520 bytes de planos en cada una. Se excluyen actor, texto y cursor. Al recargar el RO con las clases y estados observados, también tras ejecutar la quema del papel en OC 179, 00B7, se conserva la imagen. Esa recarga aísla el directorio de objetos del original. El guardado en disco y la navegación se prueban en Isla Engine mediante `checkCabinLoot` antes y después de registrar el baúl, al cerrarlo, guardar en cubierta y volver. [Viaje](../../tests/viaje.py) comprueba la esquina en Chromium.

**Espera corregida en OC 83.** La misma orden ejecuta `--botin`. En `pickup_timing()` el reloj de 03E8 y el despachador de 649C ejecutan la espera de mensaje de 00B7 y la demora de 00BD. Se inyectan los contadores obtenidos en A422 con fuente 2 en (156,43), de 144 y 129 unidades. La sonda registra las órdenes de recogida y animación. A velocidad inicial, coinciden 52 muestras de tres en tres pasos entre 0 y 153. La primera recogida se produce en 0. Al acabar la frase en 72, el siguiente ciclo, en 75, inicia el gesto 11. En 87 coinciden el reposo 3, la frase final y la segunda recogida. La [lista de seis filas](../inventario_seis.md) conserva el orden al recargar.

Se comparan el identificador de la última recogida, la orden de pose y el contador de texto. La primera orden de impresión fija el origen temporal. La aproximación al baúl y el adelanto manual se prueban en el motor. La medición de pose identifica la orden de guion y deja fuera el dibujo de cada celda del actor.

## Resultados en Chromium

Las siete pruebas de navegador pasaron en una primera compilación. La travesía dio 31 muestras consecutivas de bandera en orden, música activa y 3.099,5 ms entre la aparición del mar y el primer texto. En la receta hubo 34 muestras con paleta de destello en la opción normal y cero en la reducida. El recuento de muestras depende del equipo. Las dos parejas olla/fuego coincidieron, se obtuvieron las 20 posiciones de vuelo, las filas del panel se conservaron al cerrar los documentos y el cable se cruzó en ambos sentidos.

Después de corregir las preposiciones de 260 y 264 se repitió [canon.py](../../tests/canon.py) en la web recompilada. Se usaron 951 con 260 para la interrupción y 260 con 951 para el nuevo encendido. Se observó la pose conservada, el disparo en vacío tras 4,50 s y la llegada a la playa en la rama con pasajero. La esquina de 8 × 8 y el giro del sol se validaron en la prueba nativa.
