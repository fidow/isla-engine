# Auditoría VGA del pueblo de Mêlée

Las referencias R remiten a [la lista de contraste del pueblo](fidelidad/cierre-pueblo.md). Hay dos mediciones distintas. La partida continua usa el ratón y el teclado sobre la copia local. En la sonda de ciclos se ejecutan las rutinas originales pertinentes con el reparto de ranuras observado y un reloj controlado. Las pruebas nativas cubren las regresiones de Isla.

## R161

**Corregido y contrastado con el planificador original.** Al entrar en la sala 42, SC 62 coloca a Guybrush en (150,130). La caja de marcha lo ajusta a (150,128) antes de devolver el control. El motor conserva ahora esa proyección, reproduce la revelación de la sala y entrega la orden de recoger el ídolo después de la marcha hasta X=137. [Inmersión](../game/cinematics/muelle.hpp) y [regresión de la llegada](../tests/pueblo.cpp).

[La sonda](auditoria_pueblo.py) carga EN 42, los guiones de la sala y SC 2. Ejecuta las ranuras de 1 a 19 antes de resolver órdenes y mover actores. Con 24 pulsos por ciclo, cada ciclo equivale a tres pasos de Isla. Se dan seis órdenes en ciclos consecutivos y se compara con [la traza C++](auditoria_pueblo.cpp).

| Ciclo de la orden | Resultado del original y de Isla |
| --- | --- |
| 5.999 y 6.000 | Se recoge el ídolo antes del agotamiento. |
| 6.001 | X pasa por 146, 142, 138 y 137. En 6.005 la ranura 1 arranca LS 203, que detiene a LS 205 antes de la ranura 11. Guybrush vive. |
| 6.002 a 6.004 | LS 205 vence en el ciclo 6.005 antes de la siguiente marcha. Guybrush se queda en X=138, 142 o 146 respectivamente. |

El empate queda determinado por las dos ranuras activas en el mismo ciclo. La prueba también enfrenta 27 órdenes de Mirar, Ir a y Coger sobre los objetos 585, 586 y 944–950. Se comprueban posición y primer ciclo de la respuesta en cada caso. [La prueba web de la escalera](../tests/muelle.py) espera la llegada.

### Agotamiento en tres partidas reales

El caso `aire` de [la sonda de la partida](auditoria_vga_pueblo.py) prolonga las tres entradas de R163 hasta el ciclo 6.139. Compara 18.420 estados en total, incluidos los 18.018 que se usan para la trayectoria libre. Se miden los plazos sucesivos de LS 205 de 28.800, 3.600, 1.800, 900 y 900 unidades. Los contadores se actualizan con los intervalos reales, limitados a 15 unidades. Se comprueban también la voz, los índices 4 y 12 de la paleta del buceador y la elevación.

| Entrada de R163 | Aviso | Azul | Cian | Rojo | Ahogo | Flotación |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Primera | 4.792 | 5.392 | 5.693 | 5.844 | 5.995 | 6.032 |
| Segunda y tercera | 4.793 | 5.393 | 5.694 | 5.845 | 5.996 | 6.033 |

**Corregido y contrastado.** Al hablar y dejar de hablar se reinicia la animación del [buceador](../game/cinematics/muelle.hpp). En la primera entrada el aviso dura 39 ciclos, desde 4.792 hasta que A2CC retira la frase en 4.831. Al ahogarse, LS 205 reinicia el reposo. En 6.031 comienza la acción 5 y en 6.032 la acción 9 sustituye las capas 11 y 12. La capa 10 sigue un ciclo por delante. [La flotación](../game/cinematics/aire.hpp) sube de 1 a 23, baja hasta 13 y vuelve a 23, a un píxel cada dos ciclos. [La prueba nativa](../tests/pueblo.cpp) comprueba el reloj del aviso y los píxeles de la flotación.

Se comparan otros 362 cuadros de 320 × 144 por entrada, en los ciclos 4.700–4.859, 5.390–5.405, 5.691–5.705, 5.840–5.860 y 5.990–6.139. Son 1.086 cuadros y 50.042.880 píxeles adicionales. Se separan 1.071, 1.073 y 1.071 píxeles de la punta del cursor. Coinciden los demás, incluidos los 106, 184 y 16 del borde que antes discrepaban.

### Guardar durante la inmersión

**Contraste directo.** El caso `guardado_agua` de [la sonda](auditoria_vga_pueblo.py) usa F5, Salvar y Cargar en la copia temporal durante el primer comentario de Nick. Las tres partidas crean un archivo de 21.128 bytes. Se hace andar a Guybrush hasta X=175 y se espera a que ambos paseantes abandonen la zona visible. Tras la carga se vuelven a ver los tres personajes en X=150, 170 y 190. El primer turno completo después de guardar y después de cargar da la misma frase, las mismas posiciones de los cinco actores secundarios, los mismos dos registros de azar y 23.223 unidades pendientes en LS 205. En la primera entrada el píxel (0,19) vuelve de RGB (4,134,85) a (4,4,52) al redibujar el fondo.

La sonda vuelve a la entrada y ordena mirar el ídolo cuando quedan 110 unidades o menos para el aviso. La respuesta se interrumpe al agotarse el primer plazo, 69, 69 y 68 refrescos después de empezar a hablar. [El aviso](../game/cinematics/muelle.hpp) sustituye ahora la descripción al vencer el contador.

**Prueba del motor.** La extensión [`@WATER`](../game/guardado_agua.hpp) conserva los actores de LF 42, los tramos en curso, las órdenes pendientes, las frases, la fase del aire y el borde. [La regresión nativa](../tests/guardado_agua.hpp) coteja una partida continua con otra que vuelve a cargar durante la espera, la marcha de los paseantes, la charla, una orden con dos objetos, la marcha del buceador, el aviso, cada color y la flotación. Comprueba la recogida del ídolo después de cargar. La recarga interna conserva los píxeles de la franja. El menú del jugador vuelve a dibujarla como en la copia. La copia admite guardar después del ahogo. La [interfaz de una sola ranura](../engine/platform/main.cpp) protege el guardado anterior en ese caso, mientras que la serialización interna admite recuperar ese estado.

**Barrido funcional.** La [sonda de guardado](auditoria_guardado_agua.cpp) encadena 707 órdenes en 18.900 pasos y contrasta una partida continua con otra que vuelve a cargar cada trece pasos. Coinciden los 1.453 pares de estados y los 320 × 144 píxeles de la escena en cada recarga. En 649 había una respuesta de Guybrush y en 800 estaba caminando. El mayor guardado ocupó 1.071 bytes. El segundo pez puede llegar a X=304 mientras Y sigue en 111 durante varios ciclos. Recuperar la primera aparición de esa pareja de enteros retrasaba el siguiente giro. La extensión `@WATER` conserva y verifica los dos restos en punto fijo 16.16. [La regresión](../tests/guardado_agua.hpp) comprueba los restos en el paso 5.829 y la continuación en el 5.842.

## R163

**Corregido y contrastado con las rutinas originales.** [Fauna](../game/cinematics/fauna.hpp) y [paseantes](../game/cinematics/paseantes.hpp) comparten el generador de la escena. Se corrigieron la salida de los peces, los sorteos que se adelantaban a una espera, los cambios de orientación y la primera marcha de los paseantes. La sonda compara los **6.006 estados** de 0 a 6.005, ambas palabras del generador, posiciones y orientaciones de los tres actores marinos, poses de los dos peces, posiciones y orientaciones de ambos paseantes y sus variantes de traje cuando están presentes.

- En este perfil Nick y su compañero entran en 901 ya en marcha. Alcanzan sus destinos en 925. La primera de quince páginas empieza en 926. La visita termina en 1.305.
- Al ordenar Mirar el ídolo en 932, el texto de Guybrush sustituye al del paseante en 936. Su reloj comienza en 186 unidades y llega a cero en 967. La siguiente frase del paseo se reanuda en 968 con 216 unidades. [El contraste](auditoria_pueblo.py) comprueba el emisor y las esperas con los guiones de ambas conversaciones en ejecución.
- Once intentos de recoger el ídolo entre 897 y 931 comprueban la cancelación y el movimiento que estaba en curso. [Prueba nativa del cruce](../tests/pueblo.cpp).

**Alcance de la medida.** El perfil controlado parte de las semillas de arranque, con los recursos residentes. Excluye la lectura de discos, el fundido y los consumos de azar de los guiones ajenos a la sala. El empate de aire y el cruce de voces se han reproducido directamente. La trayectoria de una partida libre depende del historial de sorteos y de los pulsos efectivos entre ciclos.

### Trayectoria libre con la semilla de la partida

El caso `agua` de [la ejecución completa](auditoria_vga_pueblo.py) lee la memoria al entrar en LF 42, antes de inicializar sus actores. Durante 44.000 cuadros se deja el ratón quieto y se hace **una sola lectura de memoria por cuadro**. Se agrupan las lecturas por VAR 11 y se toma siempre la penúltima, de modo que las ranuras hayan tenido tiempo de avanzar. Se miden 6.006 estados consecutivos por entrada. El contador de pulsos se obtiene de las diferencias entre valores de VAR 11, incluidos sus desbordamientos.

| Palabras iniciales | Primer intervalo | Primera discrepancia tras la entrada corregida | Posiciones de paseantes en pantalla | Ciclos de voz activa |
| --- | ---: | ---: | ---: | ---: |
| 319257268 y 3468851206 | 40 | 938 | 833 | 331 |
| 1122741477 y 3879858238 | 41 | 1.033 | 835 | 332 |
| 2238854925 y 2862031261 | 41 | 925 | 835 | 332 |

La primera entrada procede del recorrido continuo. La segunda procede de la misma ruta con pausas y reanudaciones intermedias. La tercera es la marca `entrada_42` del caso `recorrido`. Para cada partida se contrastan dos modalidades desde la semilla que se acaba de leer. El motor sortea la entrada de la fauna, la revelación de la sala y un valor de SC 156 por ciclo. En la modalidad `--pulsos` de [la sonda](auditoria_pueblo.cpp), solo las esperas y los contadores de lectura reciben los intervalos observados, limitados a quince unidades como en 0412. No se inyectan posiciones, orientaciones, poses, valores de retorno del generador ni órdenes de movimiento.

**Coincide a igual reloj.** En los 18.018 estados coinciden las dos palabras del generador, posiciones, orientaciones y poses de los peces y posición y orientación del banco. También se comparan las dos marchas de los paseantes, incluida la salida. La tabla cuenta únicamente las posiciones cuya X está entre 0 y 319. La duración de cada mensaje se coteja desde 890 hasta 1.399, tanto con voz como sin ella.

**Presentación corregida.** La copia consume 40 o 41 unidades al presentar la sala. El programa limita esa espera a 15 en 0412. Al entrar desde SC 62, [el motor](../game/cinematics/muelle.hpp) aplica el mismo descuento a las dos esperas activas. Con el reloj de producción se obtienen las mismas dos palabras de azar y posiciones de los actores hasta la primera frase, sin imponer resultados de sorteos. Los paseantes empiezan su marcha en 899 y la charla en 924. La prueba controlada con recursos residentes prescinde de este intervalo y da 901 y 926.

**Diferencia de reloj restante.** Al imprimir la primera frase la copia tarda nueve unidades. En ciclos siguientes se observan entre seis y diez según la actividad. El reloj fijo de Isla continúa a seis. Esto adelanta algunas decisiones de LS 207 en el original y explica la primera diferencia de la fauna de cada fila de la tabla. El aviso en Isla sin operaciones de usuario se produce en 4.799 y el ahogo en 6.003, entre seis y ocho ciclos más tarde que en las tres partidas de la tabla de R161. La modalidad de pulsos medidos se limita a la investigación.

**Salida de los paseantes.** [La sonda](auditoria_vga_pueblo.py) separa las posiciones de los actores 6 y 7 de las de los peces. Con reloj libre coinciden la entrada, los 25 pasos de aproximación y la espera hasta el primer paso de salida de la copia. Los dos empiezan a retirarse en los ciclos 1.298, 1.299 y 1.299 del original. En las dos historias adicionales de abajo se retiran en 1.294 y 1.291. En Isla salen en 1.303. La sonda comprueba por separado cada posición y orientación desde la primera pisada de vuelta hasta X=355 y X=−25. Las rutas coinciden en los cinco casos. Al emplear el mismo VAR 11 coinciden también los instantes de cada paso.

### Cruce completo sobre el muelle y animación submarina

[La sonda de vídeo](auditoria_vga_pueblo.py) registra 639 cuadros de la escena de 320 × 144 en cada una de las tres partidas. Se miden los ciclos 0–178 y 889–1.348. El segundo intervalo contiene ambas marchas completas y las quince páginas. Para evitar barridos parciales se usa siempre el cuarto refresco del siguiente ciclo de VAR 11. [El ejecutable de contraste](auditoria_pueblo.cpp) dibuja los mismos ciclos desde la semilla inicial y aplica la salida del DAC de Isla. El resultado se conserva localmente en `video.npz` y `diferencias.json`.

- **Muelle.** El plano 1 tapa las piernas tras los postes y el canto de la madera. En el ciclo 910 de la primera entrada faltaba ocultar 187 píxeles. La [paleta individual](../game/rooms/vestuario.hpp) en 556A + 16 × actor usa 255 para conservar el color del traje, según BCF4–BD05. El índice 13 del actor 7 conserva el color 216 en X=254 y 255 de la primera fila. La [regresión](../tests/pueblo.cpp) comprueba las 25 posiciones de entrada y los dos colores que conserva la variante cero.
- **Buceador.** En el primer ciclo se veían nueve píxeles del nudo sobre el ídolo. EN 42 asigna clase 149 al actor 11. [La cuerda](../game/cinematics/muelle.hpp) respeta ahora la máscara. Las capas 10, 11 y 12 del traje 38 avanzan cada tres pasos. La prueba nativa cubre las 264 fases del periodo conjunto de 6, 8 y 11 cuadros.
- **Banco de peces.** LS 207 vuelve a lanzar la acción 2 en cada cruce. Las acciones 3 a 7 de [los compañeros del banco](../game/cinematics/fauna.hpp) conservan sus propios relojes. En la primera partida la capa de la acción 5 iniciada en cero sigue en marcha al empezar el segundo cruce en 103. La acción 3 se ejecuta también al llegar a la meta en 174. La capa de la acción 7, definida solo hacia la derecha, sigue visible al volver hacia la izquierda en 390. Se comprobaron los registros del actor 5 en 688C + 130 × actor y los píxeles de los cruces.
- **Peces grandes.** Los dos muestran el primer cuadro de reposo durante la espera inicial. En la segunda entrada, ciclos 140–145, el pez 3 nada hacia abajo. La orden vertical de la acción 2 reanuda el ciclo de la capa horizontal. En la tercera entrada, ciclo 144, ambos peces están en Y=97. El banco espera en (−50,67) y sigue contando en B83E. El orden medido es 5, 4, 3, 8, 1, 11. El pez 3 tapa al 4 en (204,93). Los paseantes también permanecen en la lista después de salir por los bordes.

| Entrada | Píxeles registrados | Punta del cursor | Diferencias en X=0 | Otras diferencias |
| --- | ---: | ---: | ---: | ---: |
| Primera | 29.445.120 | 1.911 | 0 | 0 |
| Segunda | 29.445.120 | 1.908 | 0 | 0 |
| Tercera | 29.445.120 | 1.906 | 0 | 0 |

**Borde corregido.** Cuando un traje reflejado empieza en X=320, el primer píxel cae en la columna cero de la línea siguiente del búfer de trabajo. E4C6 marca las franjas de ocho píxeles antes del recorte, E348 borra el rectángulo anterior y E474 aplaza el borrado si el actor ya está fuera. EE1E presenta solo las filas modificadas. El [estado de la primera columna](../game/cinematics/borde_agua.hpp) reproduce esa diferencia entre el búfer y la imagen visible. En la primera entrada, los píxeles de las filas 19, 20 y 24 aparecen en 903 y se conservan hasta 1.318 en los dos juegos. En los ciclos 110 y 1.259 se comprobó también la marca de actor 5 en 209A y la actualización de las franjas 40–69 y 40–75 en 3BA3 y 3BCB.

La sonda compara X=0 sin excepciones. En los 3.003 cuadros de R161 y R163 se cotejan 138.378.240 píxeles de escena. Se separan únicamente los tres grises de la punta del cursor en su posición leída en memoria. Al quedar en (75,148), el cursor alcanza las líneas 141–143. El número de píxeles de esa punta varía ligeramente con el refresco.

**Dos historias de juego adicionales.** Al pasar al caso `agua` la entrada de la ruta H-CMO continua (15.137.760 y 2.726.124.101) y la de T-OMC con recargas (2.579.555.117 y 1.558.654.581), se reproducen los ciclos 899 y 924 con el reloj de producción. Las primeras discrepancias de posición se miden en 1.035 y 963 respectivamente. A igual reloj coinciden otros 12.012 estados y 58.890.240 píxeles salvo 1.902 y 1.910 de cursor, sin diferencias en X=0.

**Comprobación funcional en Chromium.** [Fauna](../tests/fauna.py), [paseantes](../tests/paseantes.py), [muelle](../tests/muelle.py) y [salida del agua](../tests/salida_agua.py) comprueban la sucesión de las olas, los peces y las algas, la aparición de ambos caminantes y la retirada de los 169 píxeles del ídolo durante la charla. En la prueba de recarga se observaron 638 píxeles de texto de color 13 a los 91,42 segundos y 817 de color 11 a los 94,59. Tras guardar la segunda réplica se ordenó caminar a X=175, se recargó la página y se recuperó la partida. Se conservó la réplica y coincidieron todos los campos del nuevo guardado, incluidos los dos registros de azar y la fase de SC 156. Estas pruebas ejecutan el motor web con su reloj propio.

### Reloj de la regresión del muelle

[La prueba web](../tests/muelle.py) controla el tiempo que recibe SDL. Cada avance normal añade tres pasos y, durante la disolución final, los incrementos de 25 ms permiten muestrear sin perder un paso. Se conservan las comprobaciones del texto, el encuadre, los bloques, el inventario y la recarga. Esta prueba contrasta dos compilaciones de Isla.

La expectativa anterior partía de 94 sorteos por la presentación del sheriff y la salida, con un margen para el menú. Faltaban la revelación al caer al agua, el arranque de la fauna y sus decisiones durante la inmersión. Además, el tiempo de captura del navegador modificaba las esperas. Al fijar las mismas entradas y pasos, [la traza nativa](../tests/pueblo.cpp) distingue dos perfiles.

| Sorteos | Caída aislada | Partida con SC 156 |
| --- | ---: | ---: |
| Guion ambiental | 0 | 154 |
| Sheriff | 4 | 4 |
| Espera del menú | 15 | 14 |
| Entrada de los peces | 29 | 26 |
| Fauna durante 306 pasos | 62 | 82 |
| Dos disoluciones | 180 | 180 |
| Total | 290 | 460 |

SC 156 altera la semilla con la que se elige el apellido y las rutas de los peces. La prueba comprueba las dos palabras resultantes y la fase del reloj antes y después de recargar, sin tolerancia de sorteos.

## Recorrido del programa original

[La ruta de la mansión y la cárcel](ruta_vga_otis.py) entra con los duelos y el tesoro resueltos, pero antes de dormir a los perros. La ejecución continua enlaza los dos asaltos, menta, pastel, lima, interrogatorio, inmersión, secuestro, carta, pollo y liberación de Otis. [El registro](auditoria_vga_pueblo.py) usa las entradas de ratón y teclado. Guarda localmente los estados, el reloj VAR 11, ranuras, poses, posiciones, frases, semilla y extremos PCM por cuadro. Las instantáneas de la máquina sirven para tomar rutas alternativas. [El guardado con F5](auditoria_sonido_rutas.md#r201) se comprobó por separado.

La repetición de referencia con el núcleo y la configuración de [Partida](partida_vga.py) produjo 125.785 cuadros de salida y 17.171 muestras de VAR 11. Una lectura durante la ejecución puede caer entre dos instrucciones y una repetición puede cambiar unos pocos cuadros. Los recuentos de muestras son observaciones de esa sesión. Las comparaciones de ciclos usan el planificador o la evolución completa de los contadores.

## R51

**Comparado en partida.** Al llevar la jarra 375 a Otis, se activan SC 67, LS 204 y las tres instancias de LS 207 de la cárcel. La [medición de la mezcla](auditoria_sonido.md#mezcla-en-partida) registra el efecto 47 junto a la voz y los movimientos. En la cocina se recogieron también la señal de LS 215 y la transición de 48 a 67. El audio medido procede de la salida digital del núcleo. El decaimiento de una tarjeta física sigue sin grabación.

El caso `jarra` repite la entrada de la cárcel con Usar en lugar de Dar. En la cerradura derecha se midieron 227 muestras de SC 67. La rata salió de la sala, Guybrush quedó en (194,120) y el bit 76 siguió a cero. La misma jarra sobre Otis produjo 203 muestras de SC 67 y 448 de LS 208. El bit 76 pasó a uno y Guybrush quedó en (125,136). En ambas ramas desapareció la jarra y el bit 532 siguió a cero.

## R53

**Verificado en partida.** La ruta entra en la tienda de la calle alta y en la tienda de vudú, recoge la menta y el pollo y regresa a la calle por ambas puertas. El orden de esas entradas está en [la ruta](ruta_vga_otis.py) y las posiciones y poses del motor en [la prueba interior](../tests/puerta_vudu.py). Las órdenes originales de apertura y cierre están contrastadas en [R53](fidelidad/cierre-pueblo.md#r53).

## R67

**Verificado en partida.** El caso `escalera` [registra la salida](auditoria_vga_pueblo.py) al recoger el ídolo. Se ven ocho ciclos con el traje 35 en (297,128) de espaldas en LF 42 y cuatro con el traje 66 en (242,152) hacia la izquierda en LF 83. En los doce ciclos se observa la pose 6, con SC 156 suspendido en estado 130. Se vuelve al traje 1 en (245,121).

**Limitación del soporte.** La copia montada localmente permite el trayecto con los recursos presentes. [El cotejo de las ramas](fidelidad/cierre-pueblo.md#r67) sigue siendo el contraste de la petición de cambio de disco. La ruta continua carece de unidad física y de retirada de disquete.

## R107

**Corregido.** En el retrato de Elaine, LF 23, LS 200 ocupa la ranura 1 y SC 116 la 3. En las siete activaciones de la conversación se reanuda el padre en cuanto termina el hijo. Las dos primeras se observaron durante el interrogatorio y las otras cinco tras la primera respuesta. El orden de ranuras y [el reloj del original](reloj_pueblo.py) dan diez ciclos por parpadeo. [La animación de Isla](../game/cinematics/gobernadora.hpp) esperaba 33 pasos y ahora espera 30. [La prueba](../tests/pueblo.cpp) verifica la vuelta a la réplica sin recortar la pausa de la sonrisa. El tiempo de lectura antes de elegir una opción depende del jugador.

**Las cinco defensas se han jugado en la copia VGA.** El caso [`elaine`](auditoria_vga_pueblo.py) recorre las cuatro filas de la pregunta de Fester y las cuatro de cada uno de los tres menús del retrato. En cada partida se pulsa siempre el mismo número. La cuarta defensa depende de la variable 199. Con la explicación de los jefes, su valor es 1. El caso `paseo` entra directamente en la cocina, recoge el casco, pasa por el circo y vuelve del bosque con la flor. Tras la entrega de las mentas y la lima se llega a la pregunta con la variable a cero y la cuarta fila cambia. Se compararon, por tanto, cinco defensas y las doce réplicas del retrato. Se observaron **35 activaciones** de LS 200 y cinco regresos a (365,131) con el control restituido.

En las cinco defensas SC 156 permanece activo durante la respuesta y la risa de Fester. En LS 212, 0508, ya figura en estado 130. Se reanuda al cargar el retrato. [La prueba de Chromium](../tests/gobernadora.py) observa en cada defensa las imágenes 954, 955, 956, 955 y 954. Con incrementos de 25 ms la primera presentación de la siguiente línea se detecta en 1.025 o 1.050 ms, tras diez ciclos y la orden inicial de pasar página.

## R137

**Comparado con ambas despedidas.** El recorrido continuo da la jarra sin pacto. La variante `pacto` visita antes la cárcel, anuncia el rapto y ofrece liberar a Otis a cambio de su incorporación. La entrada vuelve al mapa para realizar el mismo trayecto con las jarras y activar SC 67. En ambos casos se recogieron cinco jarras, se llenó 373 y se pasó el contenido a 374 y luego a 375.

| Ruta | Muestras de SC 67 | Mensajes independientes | Bits 76, 476, 477 y 532 al regreso |
| --- | ---: | ---: | --- |
| Sin promesa | 204 | 6 | 1, 1, 0, 1 |
| Con promesa | 347 | 11 | 1, 1, 1, 1 |

La primera rama continúa con LS 208 hasta sumar 653 muestras y 16 mensajes, con Guybrush en (125,136) al final. La segunda añade la burla, la protesta y la confianza en la palabra de Otis y termina en (128,127). Se mantiene la diferencia de [las ramas de Isla](../tests/grog.py) con Guybrush, la rata y Otis en ejecución. La prueba observa los valores del bit 532 antes y después de ambas fugas. No generaliza esa observación a escrituras indirectas de otros guiones.

**Suspensión de SC 156.** En 022F de SC 67 termina una secuencia y en 0238 o al encadenar LS 208 empieza la siguiente. Una lectura durante la transición puede encontrar el valor 2 en la ranura. La ejecución sigue sin una cesión entre esas órdenes. Una nueva medición a fin de ciclo confirmó la suspensión tanto en la huida de la rata como en la de Otis. [La regresión](../tests/otis.cpp) conserva la suspensión a ambos lados de la bifurcación, durante la primera charla con Otis y en las réplicas al anunciar el rapto. Los breves intervalos de SC 2 al preparar órdenes no se han medido por separado en todas las combinaciones.

## R147

**Corregido y contrastado.** En las consultas anteriores y posteriores a las tres pruebas, LS 210 se ejecuta en el hueco 3. La esfera y el verde toman el hueco 1. Los azules toman el 4 o el 5. Con ese orden, [la sonda de ranuras](reloj_pueblo.py) y la ejecución de [las tres consultas](auditoria_vga_pueblo.py) sitúan el ascenso en 24 ciclos, el descenso antes del verde en 25 y la espera hasta continuar después del verde en cuatro. Las pausas completas de primera desaparición, reaparición y cierre dan 29, 25 y 35 ciclos. Se conservan los dos destellos azules por movimiento en los ciclos 6 y 15.

- **Vídeo de la esfera.** Se midieron 439 cuadros con guiones de efecto activos en la primera lectura previa a las pruebas, 441 en la lectura completa y 472 en el regreso. En las tres se registraron las elevaciones de los actores 4 y 12, la visibilidad de la adivina y del objeto 400, una huella por imagen de la escena y los colores al cambiar de paleta. Los 20, 20 y 24 pares de colores completos siguen respectivamente las secuencias de [LS 207 y 208](vudu.py). En el barrido del índice cero también se observan imágenes parciales de tres colores. La comparación de pares excluye esos barridos intermedios.
- **Escape.** Se repitió la pulsación en 24 momentos distintos del ascenso. LS 204 espera a que acabe LS 203 y los destellos iniciados continúan. La variable 293 queda en 1 y el protagonista vuelve a (200,107). El [motor](../game/rooms/vudu.hpp) separa ahora la marcha de la esfera del reloj de la paleta. [La prueba de Isla](../tests/isla.cpp#L2560) recorre las 24 fases del salto y verifica posición, pose, máscara del objeto y color. El regreso posterior completa la lectura final.
- **Escape en el regreso.** El caso `retorno` pulsa Escape en 0DB9, 0DBC y 0DDD. En esos tres puntos, incluido el grito de socorro, se activa el descenso, 293 pasa a 2 y la adivina se retira. En 0E0A, 0EED, 0F51 y en 24 instantes del ascenso iniciado en 0EF6 se ve la despedida breve. La adivina permanece en la sala, 293 vuelve a cero y no se inicia el descenso. LS 203 termina el ascenso de los actores 4 y 12 con elevaciones 0 y 25 y pose 7 del agua. Las 30 interrupciones devuelven el control en (200,107). La prueba de Isla recorre también los 24 instantes del segundo ascenso.
- **Texto de regreso.** En 0E0C, la línea sobre la Gobernadora se sustituye por la réplica en 0E78 o 0EB0 dentro de la misma ejecución de LS 210. No hay WaitForMessage entre las dos impresiones. Las dos páginas que prolongaban la consulta en Isla se retiraron de la cola de presentación.
- **Trajes.** Se separaron el torso, la boca y los brazos de la adivina y se sincronizaron el agua y el resplandor con el reloj de guion. [La traza](auditoria_adivina.cpp) envía las órdenes de una lectura completa al [dibujante del original](auditoria_adivina.py). Coinciden los índices de capa en 1.234 ciclos del traje 15, 1.234 del 30 y 1.232 del 76, con 6.179, 2.468 y 3.696 celdas dibujadas, respectivamente. Esta prueba contrasta las celdas para las mismas órdenes. Las órdenes y su momento en la partida se revisan aparte.

No se atribuye al motor la fase eléctrica exacta del barrido de paleta. Las huellas continuas permiten localizar cada imagen de la copia en los tres recorridos y los 54 ensayos de interrupción.

## R153

**Verificado en partida.** El caso `sheriff` visita a Otis antes del primer robo y le lleva menta. Se llega al menú de cuatro respuestas con LS 209 activo. Desde esa misma elección, las cuatro respuestas completas dan 409, 444, 434 y 391 muestras del guion, respectivamente. LS 209 termina en la sala 31 y los bits 481, 478 y 93 quedan activos. La salida de Fester y el regreso al movimiento autónomo se registran con los actores de la cárcel activos. La [prueba de las respuestas](otis_respuestas.py) cubre el motor. Los tiempos de pulsación corresponden a esta ruta automática.

## R155

**Comparado en partida.** El patio tiene inicialmente cinco LS 202 en los huecos 5, 6, 7, 8 y 10. En la rama de la carne con pétalo se observan 110 muestras con los cinco y después quedan dormidos. La rama `perros` entrega la carne sin flor desde la misma entrada. Se midieron 46 muestras con los cinco guiones antes de la comida y 73 tras reanudarlos en las mismas ranuras. La transición de sus capas se contrasta en [la sonda de los retardos](contraste_pueblo.py). El instante del reinicio se puede medir en la sesión actual. Las partidas antiguas que carecen de ese dato siguen sin permitir reconstruirlo.

OC 475 mantiene a SC 156 suspendido mientras LS 201 alimenta a los perros. Se midieron 60 muestras con la carne sola y 89 con el pétalo. Al presentar el cartel ya se ha reanudado el guion.

## R157

**Acceso al vestíbulo corregido.** OC 473 en 0048 y OC 633 en 006E cargan la sala con destino (−1,−1). [La puerta](../game/rooms/costa.hpp) deja los pies en el acceso y evita la marcha añadida hasta (114,108) o (101,104). La [sonda de la copia](auditoria_vestibulo.py) y [el recorrido del motor](auditoria_vestibulo.cpp) cotejan el vestíbulo, el patio y la segunda entrada, antes y después de romper el muro. En las dos visitas Guybrush queda de frente en (91,97), mira a la izquierda en (108,104) al volver al patio y sigue en su sitio al dejarlo sin órdenes. Se ejecutó la prueba en cada una de las 24 rutas de la matriz. Por ruta coinciden las seis posiciones, la cámara y 276.480 píxeles de escena de 320 × 144. Las 144 capturas suman 6.635.520 píxeles. El puntero se deja en el panel inferior. [La prueba web de la mansión](../tests/mansion.py) comprueba ambas direcciones de paso.

**Medido de forma continua en el original.** Desde las marcas de entrada en el despacho hasta el retorno a control o elección, la [ruta sin saltos](ruta_vga_otis.py) registra acción, texto y señal de salida juntos. El primer robo abarca 11.796 cuadros y 8.078.692 muestras estéreo. El segundo, con lima, abarca 7.646 cuadros y 5.236.494 muestras estéreo. LS 208 se observa en las ranuras 5, 6 y 7 sin forzar la terminación de los efectos. [El contraste de poses y órdenes](fidelidad/despacho.md) mantiene aisladas las llamadas para comparar sus operandos con Isla. Una pose sustituida en el mismo ciclo sigue sin tener un fotograma independiente. Los extremos del PCM acreditan la actividad de la mezcla, sin distinguir por sí solos cada instrumento.

[La ruta completa de la web](../tests/despacho.py) parte con la puerta abierta. En la ejecución nativa de Isla la salida se produce en el paso 4.267. La prueba de Chromium comprueba que en 4.266 no se puede guardar, avanza un ciclo, deja terminar las dos páginas sin pulsar Escape ni hacer clic y comprueba la recuperación del control y el botín.

## R187

**Coincide con la partida.** El caso `iglesia` registra 1.810 cuadros en LF 78 con el tema 103, SC 156 en la ranura 2 y LS 200 en la 3. Desde las palabras 1754696327 y 3160664219 y la máscara 87, [la sonda de luces](auditoria_pueblo.cpp) adelanta un sorteo ambiental antes de los ocho de los objetos 829 a 836. Los 240 estados siguientes del generador y las 240 máscaras coinciden. Al invertir el orden de los guiones, 176 máscaras cambian.

**Limitación de audio.** La ejecución usa el perfil AdLib. Para los caminos de altavoz y puerto C0h se conserva [la medida del controlador](fidelidad/cierre-pueblo.md#r187). Esta captura carece de una salida separada de esos dispositivos.

## R189

**Medido durante el recorrido.** En `callejon`, antes de conocer al sheriff, el héroe se desplaza de derecha a izquierda en LF 34. LS 203 imprime los cinco prefijos del aviso con la cámara en 480. La última frase sigue presente cuando la cámara pasa a 472 y desaparece en 464. Al regresar se observan los cinco prefijos con la cámara en 368. Se conservan las posiciones y la cámara de cada muestra para comprobar [la prueba del callejón](../tests/callejon.py). Las dos apariciones se produjeron con el bit 481 a cero. [La revisión del bit 379](carcel.md#cuándo-aparece-fester) se limita a referencias directas.

## R200

**Verificado en partida.** Se han cruzado el muelle y las dos calles en ambos sentidos durante los dos robos y el traslado de grog. En la ruta del crédito, [el pagaré](ruta_vga_pagare.py) se obtiene observando los cambios de orientación del tendero con LS 201 activo. La secuencia de esta partida es de 4, 2, 3 y 3 movimientos alternos. Los giros de reinicio quedan fuera del recuento. El comprobante 411 y la vuelta a la sala 85 se verifican en la propia ruta.

**Recarga de la música.** En el muelle se guardó con F5 mientras sonaba 117. Se esperó a oír 118 antes de recuperar la partida. La copia reinició 117. [La prueba de sonido](auditoria_sonido_rutas.md#r201) contrasta esta misma operación en la interfaz de Isla. El método interno de restauración conserva el cursor para las pruebas que reproducen la ejecución paso a paso.

**Límites.** Los pasos anteriores no fuerzan la aparición natural del peatón de la sala 33. Se mantiene el [límite del muelle](fidelidad/cierre-pueblo.md#r200) sobre el orden histórico de la cocción y el pétalo en partidas que carecen del dato.

## Regresiones web de Isla

[El reloj de la prueba](../tests/reloj_vga.py) permite recuperar la partida y guardarla sin avanzar la simulación entre ambas operaciones. Se retira primero el registro anterior del navegador para que una lectura antigua no pueda pasar la prueba. Se compara el estado completo, incluidas las palabras del generador y la fase de SC 156, en [la cárcel](../tests/carcel.py), [la mansión](../tests/mansion.py), [el despacho](../tests/despacho.py) y [el retrato](../tests/gobernadora.py).

[La prueba de la calle alta](../tests/calle_alta.py) elige la vigésima salida de la secuencia de SC 47 con el callejón libre. Quedan doce pasos antes de que el actor 8 comience su recorrido de la tienda a la iglesia. El guardado confirma el trayecto 5 a 4. Se comprueban las dos aperturas y la restauración de la fachada. [La espalda en la salida de la iglesia](../tests/salida_iglesia.py) se localiza con los valores RGB resultantes del DAC VGA. [El inventario](../tests/pueblo.py) comprueba por separado la fase de las burbujas de cocina y el orden de los objetos.

## Reproducción del contraste de ciclos

Desde la raíz, en PowerShell para desarrolladores de Visual Studio, con Python, Unicorn, los discos locales en `MONKEY/`, las extracciones de `src/` y el directorio de compilación con `recursos.hpp`.

```powershell
$build = "build/isla-windows-x64"
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /Od /I. "/I$build" research/auditoria_pueblo.cpp "/Fo:$build/auditoria_pueblo.obj" "/Fe:$build/auditoria_pueblo.exe" /link /STACK:33554432
python -B -X utf8 research/auditoria_pueblo.py "$build/auditoria_pueblo.exe"
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /Od /I. "/I$build" research/auditoria_guardado_agua.cpp "/Fo:$build/auditoria_guardado_agua.obj" "/Fe:$build/auditoria_guardado_agua.exe" /link /STACK:33554432
& "$build/auditoria_guardado_agua.exe"
cmake --build $build --config Release --target prueba_pueblo prueba_isla
& "$build/Release/prueba_pueblo.exe"
& "$build/Release/prueba_isla.exe"
```

## Reproducción en el programa completo

El núcleo, los discos y las partidas de la copia local son los de [Partida](partida_vga.py). Las rutas de inicio provienen de los tramos del bosque, duelos y primera consulta de crédito. El argumento de entrada de los casos `agua`, `aire` y `guardado_agua` debe corresponder al primer cuadro de la sala, antes de inicializar la fauna.

```powershell
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /Od /I. "/I$build" research/auditoria_adivina.cpp "/Fo:$build/auditoria_adivina.obj" "/Fe:$build/auditoria_adivina.exe" /link /STACK:33554432
python -B -X utf8 research/auditoria_adivina.py "$build/auditoria_adivina.exe"
$sonda = "research/auditoria_vga_pueblo.py"
$ruta = "build/vga-pueblo/recorrido"
python -B -X utf8 $sonda recorrido build/partidas/fin_tesoro_mapa.estado
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /Od /I. "/I$build" research/auditoria_vestibulo.cpp "/Fo:$build/auditoria_vestibulo.obj" "/Fe:$build/auditoria_vestibulo.exe" /link /STACK:33554432
python -B -X utf8 research/auditoria_vestibulo.py "$ruta" "$build/auditoria_vestibulo.exe"
python -B -X utf8 $sonda perros "$ruta/perros.estado"
python -B -X utf8 $sonda esfera "$ruta/pollo.estado"
python -B -X utf8 $sonda retorno "build/vga-pueblo/esfera/tras_escapar.estado"
python -B -X utf8 $sonda elaine "$ruta/segundo_robo.estado"
python -B -X utf8 $sonda paseo build/partidas/bar.estado
python -B -X utf8 $sonda elaine build/vga-pueblo/paseo/segundo_robo.estado --salida build/alternativa
python -B -X utf8 $sonda agua "$ruta/entrada_42.estado" --sonda "$build/auditoria_pueblo.exe"
python -B -X utf8 $sonda aire "$ruta/entrada_42.estado" --sonda "$build/auditoria_pueblo.exe"
python -B -X utf8 $sonda guardado_agua "$ruta/entrada_42.estado"
python -B -X utf8 $sonda escalera "$ruta/agua.estado"
python -B -X utf8 $sonda iglesia build/partidas/continuo_alterna.estado --sonda "$build/auditoria_pueblo.exe"
python -B -X utf8 $sonda pacto "$ruta/fin_inmersion.estado"
python -B -X utf8 $sonda jarra "$ruta/otis_grog.estado"
python -B -X utf8 $sonda sheriff build/partidas/fin_tesoro_mapa.estado
python -B -X utf8 $sonda primera build/partidas/continuo_alterna.estado
python -B -X utf8 $sonda callejon build/partidas/continuo_alterna.estado
python -B -X utf8 $sonda credito build/partidas/fin_consulta.estado
```

Para repetir `agua` con otra historia de sorteos se puede pasar otra marca de entrada en la sala 42. Las mediciones se escriben en `build/vga-pueblo/<caso>/`. El argumento `--salida` permite conservar por separado dos recorridos.
