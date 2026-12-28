# Comprobaciones de la travesía, el equipaje y los postes

Las referencias R siguen las líneas de [ROADMAP en 3fa9686](https://github.com/fidow/isla-engine/blob/3fa9686/ROADMAP.md). La medición es para VGA y usa pasos de 30 Hz. Un ciclo ordinario del guion son tres pasos. **Corregido** incluye las correcciones anteriores que se han vuelto a probar. **Coincide** se refiere solo a la magnitud indicada. Cada **Limitación** delimita lo que la prueba deja sin demostrar.

- **Original** identifica ejecuciones de bloques o rutinas x86 de la copia local. Se fijan las condiciones de entrada indicadas en cada sonda.
- **Datos** identifica lecturas de discos, listados y recursos. **Motor** identifica pruebas de C++ o de la web. El recorrido completo en C++ permite comprobar la progresión, sin medir la fidelidad de cada escena.
- Se repitieron las [sondas del barco](mar.md#reproducción) y las pruebas web de la [travesía](mar.md#resultados-en-chromium) y de las [frases a bordo](mar.md#frases-habladas-a-bordo). Las incorporaciones de esta revisión se explican [al final](#reproducción-adicional).

## R45

- **Corregido** · Nube y mareo. [Reloj original](../reloj_barco.py#L71) y [motor](../../tests/sopa.cpp) dan ocho escalas entre los pasos 0 y 21, separadas por tres pasos, cuatro destellos y seis ciclos de marcha de (197,126) a (197,136). Las demoras de SC 105 son 18, 63 y 63. [Receta en Chromium](../../tests/receta.py) registró 33 muestras de destello y cero con reducción de movimiento. Las muestras dependen del equipo.
- **Limitación** · El final del efecto 28 se [reconstruye con el reloj AD](mar.md#r45-y-r83-travesía). Si termina en la consulta 93, la música se pide en 111 y el mareo empieza en 174. La sonda separa la marcha, la mezcla y el guion.
- **Corregido** · Sueño, despertar y avistamiento. El [original](../reloj_barco.py#L218) y [la traza nativa](../../tests/sopa.cpp#L144) dan 18 pasos antes del primer ronquido, 16 pausas posibles de 63 a 183 y 48 pasos de despertar. En cubierta hay tres pasos de espera y 34 ciclos coincidentes de posición, orientación y zona de (164,79) a (326,121). La primera página llega en 105. [Viaje](../../tests/viaje.py) comprueba el panel y el retorno del control. Los [cinco mensajes](../voz_barco.py) se cotejan por separado porque el sorteo depende de la partida previa.
- **Coincide** · [SC 18 y 19 en el original](../ordenes_barco.py#L212) verifican los modos 0 a 3 y las 16 parejas anidadas. La variable 351 y la congelación avanzan juntas. El modo 2 conserva la orden. Solo 0 y 1 piden seguimiento al salir. Los modos 1 y 3 comparten el grupo de verbos 2, que puede restaurarse en la salida interior.
- **Limitación** · Las [escenas de travesía](../travesia.md) usan 1 y 2. La matriz parte de estados preparados, registra las llamadas de limpieza y cámara y omite sus efectos físicos. Faltan rutas jugables que produzcan todos los anidamientos de 0 y 3.

## R63

- **Corregido** · Las [ranuras de la casa](comercio.md#ranuras-de-la-casa-y-espacio-final-de-la-máquina) y [el primer plano](../primer_plano_meathook.py) dan 141 pasos, seis imágenes en 15, 21, 27, 33, 39 y 78, y 47 peticiones del efecto 7 en la ocupación de referencia. Se contrastan con [depuración](../../tests/debug.cpp), incluido Escape. [Meathook en Chromium](../../tests/meathook.py) comprueba el panel de la jaula y el regreso.
- **Limitación** · En 240 asignaciones preparadas, LS 200 precedió a SC 49 en 180 y fue posterior en 60. El orden inverso puede durar 144 pasos. [La prueba de ranuras](../meathook.md#primer-plano-y-vuelta-a-la-escena) no mide la frecuencia de esos huecos en partidas completas.
- **Corregido** · [Mapa y receta](mar.md#r63-primer-plano-mapa-y-receta). En SC 120 el giro opcional dura tres pasos, el despliegue 60 y la recogida 15. CO 68 coincide en ambos sentidos. [EN y EX de 63 y 84](../ordenes_barco.py#L245) ponen 256 entradas a cero, ceden un ciclo y restauran las 256. SC 63 delega el teclado y cuenta los otros tres eventos. [Camisetas y mapa](../../tests/camisetas.py) comprueba el cierre por clic, la tecla Q y la conservación de la lista.
- **Coincide** · [Pergamino VGA](../pergamino.py) verifica 4.082 píxeles de texto y los orígenes (82,25), (81,41) y (72,49) de las líneas de ancho impar. El cotejo de paleta llega a la memoria de vídeo, sin medir la pantalla física.

## R65

- **Coincide** · [Inventario](../inventario_seis.md#el-equipaje-después-del-vuelo) y [SC 104](../vuelo_isla.py) conservan la tinta 88 al desembarcar y retiran el vino 108. [Pruebas del motor](../../tests/sopa.cpp#L492) y [lista en web](../../tests/lista_barco.py) cubren la cronología de altas, las seis filas, las teclas, la paginación y la restauración.
- **Corregido** · Al completar «Usar tinta con» en la bolsa, el motor daba la negativa genérica para la jarra, la llave y la manteca, y leía la descripción de la raíz y de la botella. En el camarote podía volver a pedir un complemento para la brújula. [La nueva sonda](../contraste_mar.py#L146) lee el verbo en SC 2, mide distancia cero en ambos órdenes e identifica las seis respuestas de OC 759, 762, 775, 783 y 800 en 004E, 00AF, 00FA, 00A5 o 00FA y 00FC. La segunda forma de 783 se obtiene ejecutando SC 103 en 058D. [checkForwarding](../../tests/sopa.cpp#L661) verifica nueve secuencias por clic, los objetos conservados y el regreso a Ir a.
- **Coincide** · En el [despacho del original](../contraste_mar.py#L118), OC 88 invierte la orden con los 37 destinos distintos de la bolsa. Nueve carecen de entrada, once devuelven la orden hasta el límite de la quinta entrada, tres llaman a otro guion y catorce llegan a una impresión. La botella se prueba además de la raíz.
- **Coincide** · En [el escenario](../ordenes_barco.py#L169) la presa 191 y 192 rechaza la tinta. La piedra 163 responde según su identificación, el recoge-plátanos llega a 00F3 y el sol 194 activa 542 antes de reenviar. Las ocho recogidas previas pasan por 0258. [El motor](../../tests/sopa.cpp#L771) comprueba los clics sobre presa y sol, el cambio de página y la carga. Las dos cuerdas, calavera, bala y recoge-plátanos se prueban llamando a la interacción.
- **Corregido** · [Seis destinos del escenario](../contraste_mar.py#L217) perdían su acción al reenviar desde la tinta. OC 18 permite embarcar en las playas 130, 131 y 132. Los plátanos 272 y el cuerpo 572 llaman a SC 3 con 79. Tras abrir el cauce, 584 da la respuesta de asco. La cabeza 300 conserva sus dos frases y 310 comenta la discusión de los nativos. [Ocho casos por clic](../../tests/sopa.cpp#L661) comprueban destino, texto y conservación de la tinta.
- **Limitación** · En la bolsa se cargan dos OC con propietario 1, variable 276 a 3 y posición fija. En el escenario se comprueba la entrada del verbo por separado y se coloca al actor en el punto de llegada obtenido del original. En los seis destinos la distancia fue cero en ambos órdenes. La prueba no sigue la marcha completa ni todas las variantes previas de catalejo, collar y navegante. Las variantes medidas se detallan en [las notas de tierra](mar.md#r65-y-r69-tinta-en-tierra-y-pétalo-en-la-cocina).

## R69

- **Coincide** · [Interfaz original](../contraste_mar.py#L58) en 48 combinaciones de modo de uno o dos botones, primer y segundo botón y seis filas. En (191,118) el fuego primero da Usar sin complemento o Mirar. El pétalo primero permite (8,670,179), que [OC 670](../ordenes_barco.py#L141) rechaza. En (196,94) el caldero primero admite (8,176,670). Los [cambios de preposición de 409, 449, 721 y 729](../inventario_cocina.py) al entrar y salir no alteran ese resultado.
- **Limitación** · Solo al inyectar el argumento 670 en OC 179 se observó 00D9. La sonda parte de eventos de panel y de selección, sin el controlador físico del ratón. [checkPotPetal](../../tests/sopa.cpp#L627) y [checkForwarding](../../tests/sopa.cpp#L661) comprueban negativa, consumo, ausencia de fuego indebido y recarga.

## R71

- **Corregido** · [Órdenes originales](../ordenes_barco.py#L157) y [motor](../../tests/sopa.cpp#L756) exigen complemento con 260 y 264. La boquilla 265 actúa de inmediato. Cuerda 95 sobre 264 instala la mecha y el orden inverso se rechaza. Los [dos órdenes de encendido con 951](../../tests/canon.py) funcionan en Chromium.
- **Corregido** · [Mecha interrumpida](../reloj_barco.py#L186). LS 251 dura 135 pasos. CO 81 pasa 24 ciclos en la pose 6 y 21 en la 7. Las 12 celdas posteriores a cada una de las 45 interrupciones coinciden en 540 muestras. [Salida de cubierta](../canon-barco.md#salir-de-la-cubierta) y [prueba nativa](../../tests/sopa.cpp) cubren cada paso, partidas anteriores y fases inválidas. EX 19 corta el 30 sin consumir carga. Chromium conservó la pose y midió 4,50 s hasta el disparo en vacío.
- **Coincide** · [SC 104 y CO 80](../reloj_barco.py#L145) piden el 29 en el paso 99 con la celda 23. La 24 llega en 102. El mar comienza en 117, tras 39 ciclos.
- **Limitación** · [Las peticiones al controlador](sonidos.md#otras-escenas) se miden antes de la mezcla. Esa marca no determina la latencia hasta los altavoces.

## R83

- **Coincide** · [Bandera del original](../reloj_barco.py#L145) y [travesía web](../../tests/travesia.py). Las celdas 3, 4, 5, 6 y 1 de CO 49 se repiten en 31 muestras consecutivas. La segunda visita al mar omite la bandera. En esta ejecución pasaron 3.098,4 ms entre el mar y la primera frase, con música activa.
- **Corregido** · [Texto y contornos](../reloj_barco.py#L169) coinciden en 28.226 píxeles de cinco cartelas. La [tabla de líneas y contadores](mar.md#r45-y-r83-travesía) separa las pausas de lectura. SC 119 espera 93 y 243 pasos. La primera cartela dura 177. SC 105 espera 33 antes de la primera página y 18 antes de la última, que dura 123.
- **Corregido** · [LS 200 de la sala 83 y SC 105](../travesia.md) solicitan el cierre 0101. [Pueblo](../../tests/pueblo.cpp) y [sopa](../../tests/sopa.cpp) distinguen los trece anillos en cinco pasos, el negro y el título tras la pausa de 33 pasos de SC 119. El cierre y el planificador se contrastaron por separado.

## R125

- **Corregido** · [La ruta de barco](../../tests/ruta_barco.hpp) une cubierta, disparo, mar, título musical de la sala 98 y playa 20. [SC 104 original](../reloj_barco.py#L257) y [tabla de vuelo](../vuelo_isla.md) dan veinte pares de altura y escala, de (95,4) a (14,251), a tres pasos por par. [Vuelo web](../../tests/vuelo_isla.py) observó los veinte cuadros y el salto a playa. [El control de objetos](../vuelo_isla.py) revisa los catorce identificadores al desembarcar.

## R149

- **Coincide** · [Movimiento de CO 36](../cable.py) en ambas direcciones. Son 35 y 40 ciclos de marcha, 51 y 56 con enganche y pausa. [Reloj de la sala 48](../reloj_postes.py) da 16 cambios de paleta en 32 ciclos, seis pasos por fase. [Las dos direcciones en web](../../tests/postes.py) terminan en (153,51) y (248,73).
- **Coincide** · [Capas](../capas_traje.py), [escalado x86](../escalado.py) y [motor](../../tests/escalado.cpp) cotejan 2.040 dibujos interiores, 1.600 recortes, 1.280 casos de luz y 840 dibujos de CO 36. Los [dos planos y el texto](../escalado.md#recorte-y-máscaras) se comprueban en el lienzo visible.
- **Limitación** · El [efecto 9](../postes.md#animación-y-sonidos) se pide en 6, 18, 30, 42, 54 y 66 al subir, sin marcas al bajar. Se detiene el 10 y solo en la ida se pide el 12. Se contrasta el orden de las solicitudes y en web se detecta señal. El [análisis de sonido](sonidos.md#otras-escenas) separa esa prueba de una grabación acústica. El seguimiento de otras salas pertenece a la [revisión de cámaras](comercio.md#149--cámara-de-las-salas-anchas).

## R167

- **Coincide** · [Subida y descenso](../postes.md#subida-y-descenso) en 78 y 75 pasos. OC 599 ordena mirar a la derecha desde la zona 6. OC 598 conserva la orientación de llegada. [LS 204 y 205 en el original](../ordenes_barco.py#L125) cambian la clase 8 y la salida de SC 2 pasa de 02BB arriba a 02D9 abajo. [Pueblo](../../tests/pueblo.cpp) comprueba cable, fachada, puerta y reanudación de la orden.
- **Coincide** · [LS 201, 202 y 206](../contraste_mar_postes.py) frente a [los detectores del motor](../contraste_mar_postes.cpp). Se compararon los 46.080 puntos de 320 × 144 por orilla, 92.160 en total. En la zona 6 hay 23.840 puntos que ordenan bajar y en la 9 hay 29.824. El fondo requiere y mayor que 109 y 55, respectivamente. El poste propio y los cables permanecen arriba. No hubo diferencias en objeto ni decisión.
- **Limitación** · La sonda ejecuta la búsqueda por píxel y reutiliza la decisión de LS 206 para cada par de objeto y altura, 592 y 240 pares. Se detiene en la petición de LS 205 o en el reenvío a SC 4. La ejecución posterior de la orden se prueba en [los casos jugables de costa](../../tests/postes.py).
- **Coincide** · [SC 2](../ordenes_barco.py#L95) dio once salidas al combinar las clases 7, 8 y 10 de ambos objetos, propietarios 1 y 15 y existencia del verbo en 512 entradas preparadas. Esta matriz fija la consulta de verbo. [R65](#r65) ejecuta la consulta real en el equipaje.
- **Corregido** · [Directorio inicial y excepciones](../distancia.md#sala-28-y-clase-8) registra once objetos, incluidos reloj, cortina, suelo, cables, cuadro, sol y pasos del laberinto. El [giro del sol](../reloj_barco.py#L235) coincide en las cuatro orientaciones iniciales. Desde atrás se ve un ciclo de perfil izquierdo antes del frente. [La prueba web de distancia](../../tests/distancia.py) usaba recortes de texto antiguos. Con la fuente 2 se comparan 1.997 píxeles del cuadro, 1.412 del sol y 1.186 del aviso de calor. Pasó dos veces, incluida la vuelta al río sin aviso. Esta corrección afecta a la prueba.

## R169

- **Limitación** · [EN 8](../ordenes_barco.py#L320) salta de 0038 a 00F0 con la imagen inicial. Al forzar 321 pasa por 003D, conserva el bit y alcanza 0042 en dos visitas. [Bodega](../bodega.py#L10) encuentra una sola escritura literal, condicionada por el propio bit. [La nueva sonda de índices](../contraste_mar_bodega.py) ejecutó 573 escrituras de menús en 384–392, cinco condiciones de duelos con los valores que apuntarían a 321, los bucles de 41 índices de SC 1 y 87 y los índices de SC 56, 68 y 163. Ninguna lo activó. Los intervalos se fijan en la sonda. No se halló un activador jugable ni se probaron todos los estados de memoria. [La vía F8](../../tests/olor_bodega.py) comprueba las cuatro páginas opcionales en la web.
- **Coincide** · [LS 200](../reloj_sonidos.py) alterna tres parejas de imágenes cada tres pasos. Con semilla fijada y tarjeta 3 se obtuvieron las [veinte solicitudes](sonidos.md#otras-escenas) de los efectos 63, 64 y 65 entre los pasos 0 y 57. Con tarjeta 4 no hubo solicitudes. [Depuración](../../tests/debug.cpp) y [olor de bodega](../../tests/olor_bodega.py) prueban el ambiente. La semilla y el contador ambientales no se guardan, por lo que la secuencia no se compara después de cargar.
- **Corregido** · [OC 108 en 0032](../ordenes_barco.py#L169) invierte 16 pares. [checkForwarding](../../tests/sopa.cpp#L661) comprueba la recogida previa de cuerda y el rechazo del fuego sin consumir vino. Se revisan las trece entradas de LF 8 del [índice](../respuestas.csv) comprobando acceso y respuesta por separado, diez en escena y tres tras obtener la botella. Se ejercitan también el segundo registro del baúl y el examen de la pólvora. [La prueba del índice](../../tests/respuestas.py) valida la extracción de siete entradas de bodega y excluye las que tienen acciones adicionales.
- **Corregido** · [Selección de objetos sin imagen](../ordenes_barco.py#L269). En los 64 puntos de cada uno de siete rectángulos de 8 × 8 se comprobó la selección inicial. En LF 7 no se elige ninguno. En x 0–7, y 16–23 se elige 108 en LF 8 y 951 en LF 14. Las llegadas son (100,123) y (46,135). La recogida activa la clase 24 y quita los 64 puntos en ambos casos. [Las recogidas](sueltos.md#recogidas) distinguen el cambio de estado de la aparición de píxeles. La [prueba de clic](../../tests/sopa.cpp#L678) cubre el acceso anterior a la adquisición.
- **Corregido** · [Traslado del baúl](../gestos_barco.py#L16) y [botín](../camarote_vga.py) coinciden con [la traza nativa](../../tests/sopa.cpp#L203) en 28 y 52 muestras. Tras el papel en 0, el gesto empieza en 75 y la canela se obtiene en 87. En cada uno de tres estados VGA coinciden 46.080 índices y 11.520 bytes de planos. Los objetos 91 y 904 alteran los mismos 64 puntos en (8,8). [checkCabinLoot](../../tests/sopa.cpp#L290) comprueba salir, guardar y volver.
- **Limitación** · El [contraste de camarote](mar.md#camarote-tras-registrar-el-baúl) separa las capas del actor, texto y cursor. La recarga del original reconstruye el directorio de objetos. La persistencia en archivo se comprueba en Isla Engine.

## R200

Este apartado cubre el embarque, el barco y su enlace con la isla. Las rutas posteriores se identifican aquí para verificar la continuidad.

- **Coincide** · [Embarque](../reloj_embarque.py) compara con [pueblo](../../tests/pueblo.cpp) 490 contadores de texto y sus saltos de línea, 49 páginas a diez velocidades. [Los datos de salida](../zarpar.py) cubren casco, despedidas y tripulación. [Las pruebas de salida](../../tests/zarpar.cpp) recorren 64 condiciones, 16 conversaciones y saltos. El [recorrido web](../../tests/travesia.py) comprueba la continuidad de Otis y Carla con y sin salto.
- **Corregido** · [Voces a bordo](../voz_barco.py) coinciden en 45.508 píxeles y 46 mensajes. El debate de 22 páginas va del paso 9 al cambio de sala en 1.953. El premio de OC 182 alterna diez mensajes hasta el paso 66 y avisa en 84. [Premio](../../tests/premio_barco.py), [orden](../../tests/orden_barco.py) y [viaje](../../tests/viaje.py) prueban el armario, cereal, llave, pergamino, cocina, equipaje y guardado.
- **Corregido** · [LS 204 y OC 267](../motin.md#comparación-de-ls-204-y-oc-267) dan 84 ciclos de [gestos y cámara](../gestos_barco.py#L36) y 128 repeticiones, 212 muestras coincidentes. Se probaron Usar sin complemento, con cuerda y con tinta. Con semilla fijada hubo 19 réplicas. [Motín](../../tests/motin.py) y [llegada](../../tests/motin_llegada.py) muestran el cambio de diálogo y el barrido 0–104–0 de ocho en ocho. [Pueblo](../../tests/pueblo.cpp) comprueba las dos salidas del submenú, la persistencia de los temas y el bloqueo de guardado hasta recobrar el control.
- **Coincide** · El [enlace de la cubierta](../../tests/ruta_barco.hpp) conserva los objetos previstos en SC 104 y da paso al capítulo siguiente. En las dos ramas del [recorrido nativo](../../tests/recorrido.cpp) se verificaron 769 guardados con Herman y 707 con la tripulación. [Catalejo](../../tests/catalejo.py), [llave](../../tests/llave.py) y [estofado](../../tests/estofado.py) cubren en Chromium las interacciones y recargas asociadas.
- **Limitación** · Los recorridos y capturas web pertenecen al motor propio. Las medidas del original se obtienen por bloques. No se sincronizaron dos partidas enteras con el mismo historial de entrada, semilla aleatoria, cursor y mezcla.

## Reproducción adicional

Desde la raíz, después de [compilar los recursos y las pruebas](mar.md#reproducción), usar las rutas locales del árbol fuente y del directorio de compilación. Para la pequeña sonda de postes se usó PowerShell de desarrollo de Visual Studio. Los ficheros de salida van al directorio de compilación.

```powershell
$win = 'build/isla-windows-x64'
python -B -X utf8 research/contraste_mar.py
python -B -X utf8 research/contraste_mar_bodega.py
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /permissive- /MD /DNDEBUG /Od /I "$win" /I "." research/contraste_mar_postes.cpp /Fo"$win/postes.obj" /Fe:"$win/postes.exe"
python -B -X utf8 research/contraste_mar_postes.py "$win/postes.exe"
python -B -X utf8 research/escalado.py "$win/Release/prueba_escalado.exe"
python -B -X utf8 research/reloj_embarque.py "$win/Release/prueba_pueblo.exe"
python -B -X utf8 research/reloj_sonidos.py
python -B -X utf8 research/respuestas.py --check
python -B -X utf8 tests/respuestas.py
& "$win/Release/prueba_recorrido.exe"
```

[Postes](../contraste_mar_postes.py) sin ejecutable da el recuento del original. Con él compara punto a punto los resultados del motor. Para [distancia](../../tests/distancia.py) y [Meathook](../../tests/meathook.py) se requiere la misma web local y Chromium que en las pruebas de travesía.
