# Composición del laberinto de la sala 39

[Resultados por prueba de marcha, guía, detalles, paletas y sorteos](fidelidad/finales.md#laberinto-y-guía). La revisión distingue las comparaciones directas de las pruebas de juego y actualiza las estimaciones históricas de esta nota.

La [sonda de entregas](entregas_isla.py) comprueba [las órdenes de OC 311, la restricción por traje y la devolución del collar](fidelidad/isla.md#entregas-y-respuestas-de-inventario).

Ejecuta `python research/laberinto.py` para regenerar `research/laberinto.json` a partir de los guiones ya extraídos. El fichero de investigación describe capas, posiciones en píxeles, zonas transitables y puntos de entrada. El juego utiliza las variantes editables de game/rooms/laberinto.json. La generación de recursos lee ese archivo y las imágenes sin necesitar las fuentes DOS.

## Entrada

OC732 de la sala 65 distingue el paso directo a la sala 70, con el bit 383 activo, del acceso a la sala 39. EN de la sala 39 elige un grupo distinto al anterior (variable 263) y reinicia las variables 163, 166, 167 y 169. LS200 compone el lado izquierdo y LS201 el derecho. Cada guion evita repetir su variante anterior.

| Grupo | Izquierda | Derecha | Pares | Pares sin cueva móvil |
| --- | --- | --- | --- | --- |
| 0 | 1–3 | 11–12 | 6 | 0 |
| 1 | 4–8 | 13–16 | 20 | 6 |
| 2 | 9–10 | 17–18 | 4 | 0 |

Las posiciones de las capas se convierten de unidades de 8 píxeles. LS200 bloquea inicialmente las cajas 4 a 35. LS201 bloquea la 2 y las 36 a 60. Cada variante habilita las cajas de su lista. El juego original recalcula las conexiones tras componer la sala. El extractor comprueba las dimensiones, los límites de cada mitad y los índices de caja. El motor recalcula las conexiones a partir de las cajas activas. tests/debug.cpp comprueba la accesibilidad de las entradas y simula recorridos guiados.

LS204 vuelve a generar la sala mediante SC106 si no aparece ningún objeto de 507 a 510. En las otras 24 combinaciones se sortea entre las cuevas móviles disponibles y la 538 fija. El campo starts contiene los puntos de llegada calculados a partir de la colocación de cada cueva y el desplazamiento del objeto. La selección de la entrada se guarda en la variable 265.

## Decisión de salida

LS206 elige la indicación de la cabeza del navegante (variable 163). Contempla las cuevas y las zonas de cruce 905 y 906. LS205 contrasta la salida con la indicación cuando está activo el bit 426. Un acierto incrementa la variable 264. El sexto conduce a la sala 70 por el objeto 745. Volver por la entrada sin acertar lleva al pasillo por el objeto 732. Una salida incorrecta distinta de la entrada reduce el progreso hasta un mínimo de cero y regenera el escenario. La selección del motor da prioridad a una cueva alcanzable del lado visible y, en su defecto, a un paso que conecte ambos lados. La dirección se calcula [simulando tres pasos](#dirección-en-las-curvas).

### Sorteos al llegar y al cambiar de mitad

En 0.62.95 el grupo, la pieza y la puerta se eligen con repetición. El verificador `python -B research/guia_cuevas.py` contrasta las ramas de EN 39, los rangos de LS 200 y LS 201, la posición de las puertas de las 18 piezas y el orden de LS 204 con los bloques físicos.

- EN 003E y 0043 reinician las piezas 166 y 167. En 004D se copia el grupo anterior y en 0052 se elige entre 0, 1 y 2 hasta obtener uno distinto. El [borrado del banco global](#comprobación-del-banco-de-variables) establece el valor inicial cero. EN conserva el grupo previo y vuelve a sortear si se repite. Un par sin cuevas móviles obliga a volver a generar la sala y puede dar entonces el grupo 0.
- Al cruzar se sortea entre todas las piezas del grupo y lado que se retiran. LS 200 en 023D y LS 201 en 026E rechazan la pieza anterior. El editor consume los mismos intentos al previsualizar la cámara.
- LS 204 en 001B elige entre 510, 509, 507, 508 y 538. Las cuatro primeras opciones repiten el sorteo si falta la puerta. La quinta coloca al protagonista en 538 y en 00D4 le ordena caminar a (585, 53). Su punto de aproximación (612, 53) se proyecta en (611, 53). El motor inicia la guía mientras camina, sin esperar al final del trayecto.

El ensayo con semilla local 22 obtiene primero las piezas 5 y 16 sin cueva móvil. Tras repetir el sorteo del grupo, elige 1 y 11 y descarta 507 antes de tomar 538. Estos valores prueban el consumo de números en el motor propio. La [comparación directa con registros controlados](#comprobación-del-banco-de-variables) incluye 878 sorteos. La [limitación para una partida completa](fidelidad/finales.md#laberinto-y-guía) es la ausencia de una traza desde el arranque con las esperas del jugador y los sorteos que consumieron las salas anteriores.

### Comprobación del banco de variables

`research/inicio_grupo.py` ejecuta fragmentos de la imagen DOS descomprimida con Unicorn en modo de 16 bits. Los desplazamientos de código se expresan en hexadecimal desde el comienzo de la imagen. Se comprueba la huella del ejecutable antes de usarlo.

- El arranque en 14B78 establece el segmento de datos 197B. La secuencia 14BF8–14C06 llena de ceros el intervalo de datos [1CBA, 7B40).
- La llamada de 00372 llega a 0088C. Dentro de esa rutina, 008EA–008F7 borra 0402 bytes a partir de DS:7730. Se prueban ambos borrados por separado sobre memoria no nula y se verifica que los bytes contiguos quedan intactos.
- La lectura en 06DBC y la escritura en 06EA1 multiplican el índice de una variable global por dos y añaden 7730. Para la variable 263, el desplazamiento es 793E. Ambos borrados lo incluyen. Los accesos directos a esa variable en los listados recuperados se localizan en EN 39, LS 200 y LS 201. Este estudio no excluye escrituras indirectas posteriores.
- El ensayo inicia el generador en 00E4A y utiliza el despachador de 064FE a 0652A para ejecutar el intervalo [0034, 0066) de EN 39 y las elecciones de LS 200 y LS 201. Se extraen los guiones directamente de los discos locales. Se detiene antes del dibujo y se ejecuta una sustitución de cada mitad por ronda.

En la primera ronda aislada, EN descarta el grupo 0 y acepta el 2. Las piezas iniciales son 10 y 17. El oeste repite cinco veces la 10 antes de aceptar la 9. El este rechaza la 17 y acepta la 18. El ensayo compara los cinco resultados y el estado de los dos registros al final de cada una de las 128 rondas con `prueba_debug --sorteos-cuevas`. El ejecutable de prueba usa los selectores de producción con `ScriptRandom` compartido. Desde 0.62.97 una partida nueva usa ese mismo algoritmo en el laberinto, con registros locales. Estas rondas no representan los sorteos intercalados de una partida DOS completa.

### Marcha de Guybrush en las catacumbas

Ejecutar `python -B research/marcha_cuevas.py build/isla-windows-x64/Release/prueba_debug.exe`. La [prueba de marcha](marcha_cuevas.py) usa las zonas activas de cada pareja y la tabla de escala original. Coloca al actor 1 en el punto proyectado, prepara la velocidad (8,2) sin las clases auxiliares de la sonda de salidas y entrega la orden a BD0C. Se registran las posiciones, orientaciones y zonas tras cada actualización de B81C. La prueba nativa usa el mismo mapa variable que el juego y avanza tres pasos a 30 Hz por ciclo.

En las 24 combinaciones de entrada, el objeto 538 se proyecta en (611,53). El paseo de LS 204 hasta (585,53) pasa por X 605, 599, 594, 588 y 585. Para las 58 entradas se ensayan además dos destinos en X 316 o 323 y en Y 53 o 117. En 54 de esas 116 órdenes no existe camino hasta el paso. DOS deja el indicador de movimiento en 8 el primer ciclo y vuelve a reposo en el segundo, sin cambiar de posición. El motor conserva la espera y evita animar una marcha inexistente. Los 140 ensayos suman 3.790 ciclos.

Estas órdenes aisladas mantienen el destino inicial hasta terminar. En una partida, LS 202 puede modificarlo al pasar por X 304 o 336. La [prueba del cruce](#segunda-orden-de-marcha) incorpora esa interrupción y el desplazamiento de la cámara. La orientación y el punto de partida están preparados, incluida la orientación frontal al comenzar en 538.

### Selección de la entrada fija

`python -B research/guia_cuevas.py` contrasta los desplazamientos con los bloques LS 205, 206 y 208 de los discos suministrados. En LS 206 las opciones 509, 510, 507 y 508 saltan a 012F. Allí se rechazan la puerta de entrada y los objetos con estado cero. La opción 538 salta desde 0129 a 0142 y omite ambos filtros. Todavía debe pasar la consulta de accesibilidad de LS 208. Los actores auxiliares 8 y 9 sirven para comprobar si la distancia final es inferior a ocho.

Al acertar con la cabeza equipada, LS 205 incrementa el progreso en 001B antes de evaluar el regreso al vestíbulo de 0035. Por eso una entrada señalada como destino cuenta como acierto. Aparte del caso especial de 538, LS 206 puede recurrir a la entrada en 004B cuando se agotan las alternativas.

Desde 0.62.93, `Catacombs::guide` y la vista previa del editor solo apartan la entrada inicial si su identificador está entre 507 y 510. En los pares (4, 14) y (8, 14) la pieza 14 activa la zona 57, una línea horizontal de X 512 a 611 en Y 53. Desde (585, 53) se alcanza (611, 53), a un píxel del destino de 538 en (612, 53). La puerta fija es válida y se elige antes del paso inferior 906. En otros pares puede competir con otra cueva visible. Una partida que ya tenga 906 seleccionado conserva su indicación al cargar.

### Alcance de las salidas

Desde 0.62.168 se aplica el límite estricto de LS 208 a las dos coordenadas. (7,7) está dentro del alcance y (8,0) fuera. Para 905 y 906 se evalúa el punto de uso original en X 320 antes de prolongar el camino de Guybrush a 304 o 336 para desplazar la cámara.

`python -B research/alcance_cuevas.py build/isla-windows-x64/Release/prueba_debug.exe` verifica LS 208 en el disco y ejecuta CAE2 en la sala 39 con las clases del actor 9. Usa el bloque BX original y activa las zonas indicadas en las piezas editables. Se comparan las coordenadas del objeto, el punto proyectado y el resultado del umbral para cada par y cada salida. La proyección identifica destinos posibles. No demuestra que exista un camino desde todas las entradas. El motor conserva las comprobaciones adicionales de visibilidad, continuidad de la unión y ruta. La [prueba de marcha posterior](#comparación-de-la-sonda-con-el-motor) contrastó los 2.636 ciclos, incluidas las 109 órdenes fuera del alcance en cada una de las cuatro orientaciones.

En CE06–D0FF se elige el eje de mayor recorrido (el vertical en caso de empate), se calcula la proyección mediante divisiones enteras intermedias y se limita el resultado al segmento. El recorrido de CAE2 empieza en la última zona, que gana los empates. Con el redondeo geométrico anterior, diez combinaciones de la puerta 507 diferían en un píxel. `scriptFloor` aplica el cálculo entero a los destinos de las salidas. Las demás consultas de `nearest` mantienen su comportamiento.

Para probar los segmentos por separado, compila `research/bordes_cuevas.cpp` como C++20 con la raíz del proyecto en la ruta de inclusión. Pasa el ejecutable como segundo argumento a `research/alcance_cuevas.py`. Se cotejan 49 posiciones por cada uno de los cuatro lados de las 61 zonas de BX con la ejecución aislada de CE06. La comprobación de los lados no abarca todas las reglas de activación de zonas del juego.

### Reconstrucción de rutas

LS 200 en 05FB y LS 201 en 05C4 ejecutan `createBoxMatrix`. El despachador 8E14 llama en 8E7C a 5AE2. El código de 5F90 excluye las zonas desactivadas y busca bordes compartidos. Dos esquinas próximas por sí solas no bastan. El motor usa el mismo criterio de borde horizontal o vertical que al planificar la marcha entre zonas.

La búsqueda de 5D47–5DA5 conserva el primer mínimo de la lista de zonas pendientes. Con costes unitarios, ordenar cada nivel por índice antes de expandirlo reproduce la prioridad. El orden de descubrimiento por sí solo cambia tres primeros pasos en el par (3,12). Desde la zona 18 hacia 50 o 57 se sale por 19. De 50 a 18 se sale por 49.

`python -B research/rutas_cuevas.py build/isla-windows-x64/Release/prueba_debug.exe` carga BX de la sala 39, activa las zonas de cada par y proporciona tres bloques de memoria a 5AE2 en lugar de invocar el gestor de memoria DOS. El tramo 5B2C–5F70 produce las filas comprimidas. La prueba expande los intervalos y compara la lista completa de orígenes, destinos distintos y primeros pasos con `--rutas-cuevas`. Una ruta adicional o ausente también hace fallar la comparación. La comprobación no mide el tiempo de marcha.

### Marcha aislada de la sonda de LS 208

`python -B research/sonda_cuevas.py 0 build/sonda-0.json` acepta una orientación inicial de 0 a 3 y una ruta opcional de salida. El ensayo usa el primer actor del banco de marcha con clases 22 y 148, velocidad (255,255), las dos escalas SA originales, la matriz dinámica y la orientación de destino del objeto. Cada intento empieza de cero. Se toman las entradas móviles proyectadas y (585,53) para 538 tras el paseo. Se ensayan los candidatos de cada combinación inicial salvo la propia entrada móvil, incluidos pasos que LS 206 podría no necesitar. Los cuadros registran X, Y, orientación, zona y estado de marcha.

En 228 órdenes por orientación se observaron 119 resultados a menos de ocho píxeles y 109 fuera del alcance. En 94 órdenes la posición final difiere del destino proyectado. La orientación de partida cambió la duración de 52 órdenes sin cambiar la posición final de ninguna. Las 912 ejecuciones suman 2.636 ciclos de marcha, de dos a cinco por orden. La prueba aísla las rutinas de movimiento. La inicialización general de 08D8 llama a 0A62 con el segundo parámetro a uno y asigna la orientación 2. La llamada de 98B0 la conserva al reiniciar los atributos del actor.

### Comparación de la sonda con el motor

`python -B research/comparar_sonda.py build/isla-windows-x64/Release/prueba_debug.exe` ejecuta las dos inicializaciones del actor 9 y compara los 2.636 ciclos anteriores con `--sonda-cuevas`. Opcionalmente acepta las cuatro trazas JSON como argumentos adicionales. Se comprueban posición, orientación, zona y estado de marcha en cada ciclo. En las fronteras coincidentes con el destino, el último tramo de longitud cero puede actualizar la zona sin mover al actor.

Desde 0.62.170, la búsqueda calcula por adelantado el recorrido de cada intento y acumula su duración. Mientras transcurre ese tiempo la cabeza en reposo mantiene la pose 12 y la flecha no se muestra. El bloque opcional PROBE guarda el tiempo restante y la orientación final para el intento siguiente. Las partidas anteriores empiezan sin espera y con orientación 2. En esa versión la respuesta hablada y la comprobación de la puerta aún tenían acceso al destino calculado. Las pruebas de entrada y de cruce que se detallan más adelante comparan los tiempos entre intentos. La prueba de salida durante la búsqueda cubre las interrupciones por la puerta de entrada.

### Primera explicación y consulta manual

`python -B research/reloj_navegante.py` ejecuta LS 212 en el planificador DOS con la variable 273 controlada. Se detiene antes de encolar la orden de Mirar o al final del guion. En el ciclo cero se inicia la demora de 30 unidades. Con el intervalo normal de seis, LS 212 reanuda en el ciclo seis, cede una vez y pregunta por primera vez en el siete. Si la variable sigue a cuatro, vuelve a preguntar cada ciclo. El motor lo traduce a 21 pasos de 30 Hz y reintentos cada tres. El contador pendiente de NAVIGATOR admite de cero a 21 y sigue leyendo los tiempos de partidas anteriores.

La prueba cubre trece instantes de disponibilidad con la cabeza equipada, guardada o ya explicada. También ejecuta OC 311 desde 00C6 hasta las cinco instrucciones de impresión y coteja sus textos en CP850 con el archivo UTF-8. La consulta manual con dirección 4 toma la rama 0194. El primer uso en SC 107 marca el bit 545 antes de solicitar Mirar. La explicación automática de LS 212 espera a tener rumbo antes de marcarlo.

Mientras la sonda está activa, la consulta devuelve la respuesta de confusión y la puerta todavía no cuenta para el progreso. LS 206 borra la variable 163 al comenzar y LS 205 comprueba esa variable antes de sumar el acierto. Los tiempos comparados aquí terminan al solicitar la orden. [La entrega y el giro](#entrega-de-la-salida-y-giro) miden la publicación de 163 y LS 207 en las ranuras ensayadas. La cola de entrada en una partida completa queda fuera de esa sonda, como se detalla en [las limitaciones](fidelidad/finales.md#laberinto-y-guía).

### Entrega de la salida y giro

`python -B research/entrega_cuevas.py` ejecuta el planificador de 649C con los bloques originales de la sala 39. La entrada de la sala lanza LS 207 antes de LS 206. El ensayo coloca esos dos guiones en los turnos 1 y 2 y permite que LS 206 arranque LS 208 en el siguiente libre. Inicia en 0142 con un candidato ya elegido. Fija la duración del movimiento del actor 9 entre dos y cinco ciclos y coloca a los actores 8 y 9 a siete u ocho píxeles de separación. Ejecuta las esperas, la medida de distancia, la consulta del guion activo y la escritura de 163. Para la orientación fija las posiciones de 10 y 11 y ejecuta las tres cesiones, la orden de giro, la actualización del actor y la lectura de 273. La variante de puerta cercana inyecta distancia 25 en la comparación de 008A.

Si el actor 9 termina en el ciclo N, LS 208 deja el resultado en N y LS 206 lo recoge en N+1. LS 207 ve el destino en N+2 si Guybrush está quieto. Para una puerta móvil cercana, indica el fondo en ese mismo ciclo. Para los demás destinos, ordena girar en N+5 y publica el rumbo entre N+6 y N+8 según la orientación inicial. Se verifican 64 combinaciones de giro, cuatro puertas cercanas y doce rechazos. Al colocar LS 206 en el turno 3 y dejar libre el primero, LS 208 termina antes de la consulta y el rechazo se detecta en N.

Desde 0.62.172, el motor usa el orden de entrada para calcular la espera por intento. PROBE termina al elegir la salida y BEARING conserva la espera y orientación de LS 207. Se puede acertar la puerta mientras la cabeza aún gira. La [prueba de intercalado](intercalado_cuevas.py) cubre los turnos de 422 intentos en 112 cruces. Se preparan las ranuras de los guiones activos. No hay un registro de qué otras ranuras ocuparon SC 109 y LS 207 durante una campaña completa. Las pruebas siguientes aíslan el cruce, el avance del actor 11 y la reorientación al caminar.

### Búsqueda durante el cruce

Desde 0.62.177 la misma prueba añade 60 cruces. Comienza en LS 202, 005E o 0091, con Guybrush detenido en X 304 o 336. Ejecuta las llamadas a LS 209 y LS 203, la espera de cámara y los arranques anidados de LS 200 o 201, LS 206 y LS 208. El ensayo suministra a la cámara las 40 franjas de ocho píxeles medidas por separado, omite el dibujo y la consulta de propiedad, y conserva las dos ramas que leen el bit 172. Fija como siguiente salida 509 o 510 en la mitad que se conserva, con tres ciclos de marcha para el actor 9. Se prueban las dos direcciones, tres pistas iniciales, cinco distribuciones de turnos y dos distancias.

| Pista antes del cruce | Inicio de LS 206 | Entrega en Var[163] | Lectura por LS 207 |
| --- | ---: | ---: | ---: |
| 905 o 906 | 0 | 4 | 4 o 5 |
| Puerta de la mitad retirada | 40 | 44 | 44 o 45 |

LS 202 ocupa el turno 1 y LS 207 el 2 más los huecos ensayados. Si hay al menos dos libres antes de LS 207 en el primer caso, o tres en el segundo, LS 207 ve el destino en el mismo ciclo de la entrega. Con menos huecos lo ve en el siguiente. Una puerta próxima da el rumbo al leerla. Para el giro de frente a izquierda del ensayo se añaden cinco ciclos.

El motor inicia la búsqueda al parar si la pista era 905 o 906. Al cambiar la pieza mantiene el resultado si sigue siendo accesible. Para las demás pistas espera al cambio de pieza. La prueba nativa de depuración comprueba que la salida elegida durante el desplazamiento sobrevive al cambio. El [ensayo de intercalado](#la-guía-durante-el-cambio-de-pieza) rastrea los sorteos que continúan después de cambiar de pieza. La [lectura del intento](#cuándo-se-recoge-cada-intento) se adelanta si el guion ocupa una ranura liberada anteriormente.

### Orden de los intentos

El verificador contrasta LS 206 desde la puesta a cero de las siete marcas hasta el final. En 0028 el guion revisa qué opciones ha intentado. En 0096 sortea entre 509, 510, 507, 508 y 538 en ese orden. Un resultado repetido cuenta como otro sorteo. Solo después de probar las cinco sin éxito pasa a 0052 para elegir entre 905 y 906. En 004B recupera la entrada si fallan los dos pasos.

Desde 0.62.94 el motor y la vista previa consumen también las repeticiones. Desde 0.62.170 el motor vuelve a ejecutar la sonda para una opción repetida que llega a LS 208. Con la semilla local 7193, la sucesión inicial es 510, 510, 509, 508, 507, 510, 509, 509, 508, 507 y 538. Si ninguna cueva sirve, siguen 906 y 905. La prueba `indicaciones` de `tests/debug.cpp` comprueba la semilla tras 1, 11, 12 y 13 intentos y la vuelta a la entrada. El editor devuelve `initialSeed` tras la primera indicación y `seed` después del cambio de mitad.

Las partidas con una única semilla conservan el generador local de 32 bits del laberinto. El intérprete DOS comparte dos registros entre guiones. Los valores concretos, las rutas de los actores auxiliares y la duración de la espera de LS 208 pueden diferir. Al entrar o cambiar de pieza, el motor puede conservar una puerta de la otra mitad. La ayuda de F8 señala primero el paso disponible.

## Integración y límites del hito 39

La entrega de 860 (folleto II) a los habitantes del poblado activa [SC 101](favor-aldea.md#entrega-del-navegante-en-0619) y añade el objeto 311 al final de la escena. Esta versión permite dar el folleto tras el intercambio con Herman. El encuentro se documenta en el [favor del poblado](favor-aldea.md) y la negociación posterior en [el collar](collar.md). El traje 92 aplica las poses de SC109. Las indicaciones de OC311 se consultan desde el inventario. La marca adicional de destino pertenece al menú de depuración.

El bloque MAZE guarda la posesión y uso del navegante, semilla, variantes, mitad visible, entrada, objetivo y aciertos. La cámara sigue al personaje cuando rebasa el límite de la zona de paso. Al llegar a la sala 70 se animan los objetos 908 a 919 y OC745 devuelve al pasillo. La visita al barco y la vuelta se describen en los informes posteriores. La lógica principal está en game/puzzles/laberinto.hpp.

El banco de pruebas recorre todas las parejas iniciales, comprueba los 58 puntos de entrada y ejecuta 48 trayectos con seis aciertos y regreso. tests/laberinto.py comprueba el intercambio, la entrada, el cambio de mitad y la carga desde el navegador.

## Pasos entre mitades

OC 905 y OC 906 cubren respectivamente las franjas superior e inferior del centro. Ir a usa las coordenadas del cursor en el mundo y los otros verbos terminan en 0023. No hay un acercamiento previo al centro del objeto. La referencia de cada zona se conserva para orientar al navegante.

En LS 202, desde la izquierda el personaje debe superar X 304. Desde la derecha tiene que bajar de X 336. Cuando se cumple la condición, la cámara se desplaza y el personaje camina hasta X 336 o X 304 conservando su altura en la medida en que lo permite el suelo. LS 203 espera al final de ambos movimientos antes de cambiar la pieza que queda fuera de pantalla. El motor calcula el cruce al caminar sobre los objetos 905 y 906.

La combinación de las piezas 9 y 17 muestra por qué la guía debe comprobar la altura de la unión. A Y 117, la zona 30 termina en X 262 y la zona 39 comienza en X 378. El borde central solo es transitable a Y 53 por las zonas 28 y 40. Proyectar el destino X 304 sobre X 262 permitía encontrar una ruta larga por la planta superior, aunque el clic en X 323 llevaba a X 378 sin cruzar. La guía comprueba ahora que la proyección en X 320 siga en X 320 y esté a un máximo de 14 píxeles de la altura indicada. El [cruce de vuelta](#cruce-de-vuelta) coteja los umbrales tras reajustar la posición. El filtro de 14 píxeles y los puntos forzados fuera de las dos zonas tienen el alcance indicado en [el informe](fidelidad/finales.md#laberinto-y-guía).

## Retirada de una mitad al terminar el cruce

[LS203](../src/salas/DISK_0006/LE/LF_0039/RO/LS_0203.sc) espera a la cámara y al protagonista. Si la cámara acaba en X 160 se sustituye el este mediante LS201. Si acaba en X 480 se sustituye el oeste mediante LS200.

| Mitad retirada | Entrada que se olvida (variable 265) | Llamadas a LS213 | Comprobación de la variable 169 |
| --- | --- | --- | --- |
| [Oeste, LS200](../src/salas/DISK_0006/LE/LF_0039/RO/LS_0200.sc) | 507 o 509 en 0024–003C | 0110–01A0 con lado 0 | 01A9–01AF |
| [Este, LS201](../src/salas/DISK_0006/LE/LF_0039/RO/LS_0201.sc) | 508, 510 o 538 en 0024–0048 | 013D–01CD con lado 1 | 01D6–01DC |

[LS213](../src/salas/DISK_0006/LE/LF_0039/RO/LS_0213.sc) comprueba la X del objeto. Con lado 0 solo retira los objetos con X menor que 320. Con lado 1 retira los de X mayor o igual que 320. Las órdenes 0028 y 002F desplazan el objeto fuera de la escena y ponen su estado a 0. Cada guion llama 17 veces a LS213 para 13 identificadores distintos. Son 501, 511, 521, 526, 532, 534, 539, 541, 547, 549, 551, 553 y 563. Los cuatro comprendidos entre 547 y 553 aparecen dos veces. Las demás capas de las piezas originales se retiran directamente en LS200 o LS201.

En [Catacombs](../game/puzzles/laberinto.hpp), `advanceCamera` elimina la referencia de entrada de la mitad sustituida antes del nuevo sorteo. Si el último detalle examinado estaba en esa mitad, borra su identidad (169) y conserva el contador de reacciones (290). Así, volver a encontrar el mismo objeto permite avanzar a la siguiente respuesta. La cueva fija 538 sigue disponible aunque deje de ser la entrada. `rebuild` recompone las zonas y los objetos seleccionables a partir de las dos piezas vigentes y `drawPieces` dibuja solo sus capas. El motor no reproduce el desplazamiento intermedio fuera del fondo.

El guardado admite una entrada 0 tras el cruce. Al leer una partida antigua en la sala 39, [partida.hpp](../game/partida.hpp) descarta una entrada de la mitad opuesta o ausente del par y un último detalle que ya no existe. Mantiene el destino válido del navegante y la semilla. Si un objeto retirado reapareció con el mismo identificador en la misma mitad antes de guardar, los campos antiguos no permiten distinguir las dos apariciones.

[La prueba del laberinto](../tests/mapas_laberinto.cpp) comprueba la retirada y la conservación de las manos 541 en los dos sentidos del cruce, las referencias a las entradas 509, 508 y 538, la recarga y el rechazo de 905 como entrada. Las 30 parejas originales no repiten un mismo identificador de capa en ambas mitades a la vez. En diseños personalizados que dupliquen un detalle, el guardado solo distingue el identificador.

## Colores y regreso

En la sala 65, EN 0064–006A inicia SC171, SC169 y LS204. El guion SC169 asigna los índices 3, 2 y 10 en tres fases de dos esperas cada una. LS204 arranca SC170 cuando el centro de cámara supera 304 y lo detiene por debajo de 304. Justo en 304 mantiene el estado anterior, salvo al entrar, cuando ya arranca el ciclo. SC170 cambia los índices 1, 9 y 11 tras cada espera. En 39, EN 0072–0078 inicia ambos ciclos sin consultar la cámara. EX de 39 y 65 detiene los dos y restablece los colores. La implementación conserva la paleta fuente, usa una copia durante el dibujo y la descarta al terminar cada fotograma.

Los PNG de fondos 0039 y 0065 no usan los índices de 1 a 15. El efecto de estos cambios sobre los fondos es nulo en los PNG actuales. Un ciclo equivale a tres pasos de simulación. SC 169 mantiene cada terna seis pasos y SC 170 tres. La fase visual se reinicia al cargar.

El [contraste de ciclos y paletas](fidelidad/finales.md#laberinto-y-guía) cubre las seis posiciones de color en 72 muestras. Las dos paletas de 256 colores y los 16 índices de cada uno de los trajes 1 y 92 coinciden con los bloques PA y CO de la copia VGA. De los seis índices modificados, ambos trajes usan el 1. [La prueba del motor](../tests/debug.cpp) cubre los centros de cámara 303, 304 y 305, la interfaz y la restauración de la paleta.

La [sonda de iluminación VGA](escalado.md#iluminación-vga) coteja por separado 65.536 bytes al copiar una franja. Para el traje 36 compara dos grupos de 40 dibujos con cada valor de luz entre 0 y 15. Solo se identificó el valor 11 en partida. Los dos grupos mantienen sus firmas al cambiar de luz. En el caso sintético de oscuridad con texto parcial, la rutina original llega a escribir fuera del área visible. El motor dibuja el texto sin reproducir esas escrituras. Las sondas aíslan estas rutinas y no ofrecen fotogramas completos sincronizados con el controlador VGA.

SC171 cambia los verbos y la frase a 4, el inventario a 4 y 12 y la paginación a 12 y 6. SC172 restaura los colores al subir por LS201. El juego recupera la interfaz habitual fuera de esas salas, que conserva su distribución y sus colores propios. El acantilado también llama a SC171 en EN 0044. Las pruebas web comprueban los colores de la interfaz en los fotogramas de la bajada, el cruce y la salida.

OC732 0021–0031 consulta el bit 383. En la sala 25, SC103 0572–0597 cambia el nombre del objeto 783 y pone ese bit al entregar la botella. En el motor esta condición es RootReturn::bottle. La prueba de tests/debug.cpp pulsa la misma cueva con y sin botella. La segunda variante del estado se prepara en memoria para aislar la condición y no demuestra un recorrido completo.

## Bob en el acantilado de la sala 70

[LS202 del acantilado](../src/salas/DISK_0006/LE/LF_0070/RO/LS_0202.sc) describe un bucle para el actor 6. Ordena la postura 3, espera 180 unidades de reloj (tres segundos), pasa a la postura 7 durante nueve cesiones y vuelve a empezar. Es un guion local distinto del LS202 que mueve la cámara de la sala 39.

No se ha identificado una llamada a ese bucle en la sala 70. [EN, 006B–00B7](../src/salas/DISK_0006/LE/LF_0070/RO/EN.sc) oculta el barco cuando está activo el bit 383 e inicia [LS201](../src/salas/DISK_0006/LE/LF_0070/RO/LS_0201.sc). Este coloca al actor 6 con el traje 54 en (158,99), espera a que terminen LS200 y SC108 e inicia LS204 en 003E. El objeto 923 también remite a LS204 en 0049. Las llamadas globales a `startScript(202,...)` en SC49, SC89, SC90, SC105 y SC149 corresponden a otras escenas. En SC75, 0084 detiene el guion 202 antes de entrar al acantilado en 0273.

Los gestos visibles sí tienen llamadas explícitas en [LS204](../src/salas/DISK_0006/LE/LF_0070/RO/LS_0204.sc). La secuencia 7 a 3 ocurre en 0048–0054, 020A–021B, 0258–0269, 0314–0320, 0930–0941 y 0A24–0A35. Las acciones 28 y 29 del [traje 54](../assets/animations/0054.json) contienen las celdas 39 a 47 sin repetición. [RootReturn](../game/cinematics/raiz.hpp) asocia estos gestos a las intervenciones y [la prueba de GhostTalk](../tests/debug.cpp) comprueba los nueve ciclos del saludo. Activar además LS202 produciría movimientos periódicos sin una llamada demostrada. La [medición de LS 202](fidelidad/finales.md#barco-fantasma-bob-y-herman) verifica el reloj del bucle de forma aislada. El rastreo de llamadas explícitas no puede excluir que otro guion le pase el número 202 como variable. La sonda no observa todas las llamadas dinámicas de una partida. Las seis activaciones visibles de LS 204 se detallan en [Bob](bob.md#animación-y-pruebas).

## Detalles examinables (0.59.0)

`python research/detalles_laberinto.py --check` comprueba [el inventario de reacciones](detalles-laberinto.json) a partir de los listados de 39 y las posiciones de LS200 y LS201. Son quince objetos en veintiuna posiciones. El motor utiliza las posiciones de las capas de game/rooms/laberinto.json y el texto de game/dialogues/playa.json. No carga los listados ni el inventario de investigación.

- El verbo preferido 90 asigna 9 (Mirar). El verbo 10 (Ir a) termina sin texto. Las setas 545 y 546 tienen respuestas propias. Los demás llaman a LS210 con su identidad. Se deben mantener separados los objetos que comparten nombre.
- LS210 0000–000C solo aumenta la variable 290 si cambia la identidad frente a la variable 169. EN 0034 borra la última identidad, pero no el contador. Al alternar dos objetos avanza la secuencia. Repetir el último conserva la respuesta. Las setas no intervienen en el contador.
- LS210 0214 y 0237 comprueban el valor 18. El salto de 0234 va al final, de modo que 023E es inaccesible. A partir de 26 se repite 038F. [La sonda de las 27 consultas](fidelidad/finales.md#mensajes-del-laberinto-y-del-barco) confirma el salto y la representación del glifo de puntos suspensivos en 0304.
- La clase 10 se activa con 138 en cuatro posiciones (526 en 7, 528 en 5, 529 en 16 y 531 en 11). SC2 de la sala de archivo 10, 02BF–02D3, usa la posición pulsada en esos casos. En los demás, 02D9–0314 camina al objeto y comprueba la distancia 16. SC33 0033–004F también distingue ambas formas de andar. La propiedad corresponde a la posición, no solo al identificador del objeto.
- Las puertas y estos detalles necesitan listas distintas. Los detalles no deben entrar en el sorteo de puertas ni en la indicación del navegante. El destino parte de la posición editada de la capa. El bloque opcional DETAILS guarda el contador y la identidad después de MAZE. El contador se limita a 26 porque todas las respuestas posteriores son iguales. SC 2 compara el mayor desplazamiento absoluto entre ambos ejes con 16. La rama de clase 10 salta directamente a 0316 y omite la comparación.

### Alcance de los detalles

En la imagen de 16 bits, 70A0 llama a ABF4 para resolver cada extremo. Para un objeto de la sala, AC42 pasa su punto de uso a CAE2 y devuelve la posición ajustada. En 7112–7135 se toma el máximo de las diferencias absolutas. Por eso un desplazamiento de (16,16) permite la acción y (17,0) la rechaza. El motor usa la proyección de su mapa transitable. Se cotejaron la proyección y la marcha en los 30 pares mediante [tiempos_cuevas.py](tiempos_cuevas.py).

Con Unicorn instalado, `python -B research/distancia_cuevas.py` ejecuta el cálculo de 7112–7135 sobre una cuadrícula de 65 × 65 puntos. De los 1.089 puntos aceptados, 292 quedaban fuera del círculo de radio 16. La misma prueba ejecuta la escritura de clases en 9A58–9AA8 y la bifurcación inicial de CAE2. LS 208 pasa 150 al actor 8 y 22 al 9. Ambas operaciones afectan al bit 0x20 del tercer byte de clases. Al colocar al actor 8 en la puerta, 81ED llama a AC42 y CAE2 toma la rama CB03 que conserva las coordenadas. Al ordenar la marcha al actor 9, 81B2 llama también a AC42 pero CAE2 toma CB16 para buscar suelo. LS 208 exige que la separación final sea estrictamente inferior a ocho. La comprobación no ejecuta la marcha completa ni mide la espera. El filtro de puertas del motor sigue siendo una aproximación.

## Lectura de las pistas en pantalla

En 0.62.27, [el recorrido](../tests/recorrido.cpp) consulta la cabeza equipada en la cuarta página del inventario. [La prueba visual](../tests/ruta_pistas.hpp) genera plantillas con las frases de mazeDirections y busca los píxeles de las letras y del contorno en las primeras 144 filas del fotograma. Desconoce la posición de la frase. Al cerrarse el mensaje desplaza el cursor desde el extremo indicado, en pasos horizontales de 16 píxeles y verticales de 24. Solo pulsa cuando las nueve filas de la barra de acciones coinciden con «Ir a cueva».

La selección deja de consultar la puerta objetivo, las zonas de interacción, el siguiente paso de la ruta y el contador de aciertos. El recorrido comprueba el identificador de sala después de pulsar. En la partida que regresa con Herman se prueba primero el extremo opuesto. La cueva de entrada lleva al vestíbulo y permite volver a empezar.

Como control negativo, en dos compilaciones locales de prueba se borraron los píxeles del mensaje y después solo los de la barra de acciones. Cada alteración impidió el primer cruce con el diagnóstico correspondiente.

Desde 0.62.170 la prueba visual espera cuatro lecturas consecutivas del mismo perfil a intervalos de cinco pasos. La acción de búsqueda 12 comparte las celdas iniciales 7, 53, 3, 49 y 11 con el giro de fondo. Identificar la salida con esas primeras celdas hacía que el recorrido automático volviera al vestíbulo.

La prueba lee el fotograma de 320 × 200 del motor antes de escalarlo. Utiliza el mismo dibujado de texto para la plantilla, así que no detecta por sí sola una fuente equivocada en ambas imágenes. La prueba cubre las cuatro indicaciones en las partidas actuales. No demuestra que todas las combinaciones de salas se puedan resolver con esa estrategia, ni comprueba por sí sola el dibujo de la cabeza.

En el tercer tramo del regreso con Herman, la cabeza señala hacia la derecha y el rótulo «Ir a cueva» se activa sobre dos puertas. El recorrido automático entraba por la más lejana. Ahora pulsa el suelo bajo la más próxima, espera a que la cabeza se estabilice y comprueba su vuelta de espaldas para entrar allí. Cuando el jugador llega desde la derecha se reconoce también la cabeza reflejada.

Cada línea `PISTA` registra el paso del motor, la dirección observada (0 izquierda, 1 derecha, 2 de frente, 3 de espaldas) y si se consultó el inventario (0 o 1). [La medición](../tests/cobertura_recorrido.py) la vincula con la sala 39 y el desenlace correspondiente. Los recuentos dependen del estado de los sorteos. En el ensayo del 23 de diciembre a las 23:13 UTC, el regreso con Herman incluyó 27 lecturas, tres de frente y dos de espaldas, sin pedir la explicación. Con la tripulación se observaron 14 consultas, una indicación de frente y una de espaldas. Los dos recorridos se completaron en VGA. [El contraste de OC 311](fidelidad/finales.md#mensajes-del-laberinto-y-del-barco) comprueba el dibujo de las cinco posibles explicaciones en (222,53).

## Giro del navegante

SC 107 en la sala de archivo 25 selecciona el traje 92 en 00FE y arranca SC 109 en 0128, 0135 o 0142. SC 109 muestra la acción 12 mientras la variable 273 no da una dirección. En 0013 espera al actor. En 0017–0027 inicia la acción 13 más la dirección. El bucle 002C–0047 termina si el actor empieza a caminar o cambia la dirección y activa la acción 17.

El motor antes seleccionaba la imagen a partir del tiempo transcurrido desde que Guybrush empezó a andar. Por ejemplo, al entrar por primera vez en la sala 39, el cuerpo llevaba 17 pasos. Eso adelantaba la cabeza hasta la cuarta imagen. Desde 0.62.28, la pista superpuesta del [actor](../engine/animation/actor.hpp) admite su propio reloj. [El laberinto](../game/puzzles/laberinto.hpp) reinicia el giro al terminar de caminar o cambiar la pose o la orientación corporal. El resto de pistas conserva el reloj del cuerpo. El tiempo del giro es visual y vuelve a empezar al cargar una partida.

Con Guybrush de frente, las acciones 13 y 14 del [traje 92](../assets/animations/0092.json) usan las pistas 54 y 58 de la capa 3. Ambas recorren las celdas 7, 52, 51, 50, 11, 49 y 3. La acción 14 termina ahí, mirando a la derecha. La 13 continúa por 53, 7, 52 y 51 hasta mirar a la izquierda.

La [prueba](../tests/ruta_pistas.hpp) busca los perfiles en las primeras 144 filas en el intervalo de las dos escalas de la sala. Prueba los desplazamientos de brazo de las celdas 6, 2 y 10 del traje 92 y los valores que cambian el [muestreo](escalado.md) de la cabeza. No consulta la pose ni la posición interna del actor. Reconoce el perfil final antes de buscar la cueva con el cursor. En el recorrido con la tripulación coteja la frase. En el recorrido con Herman se prioriza el perfil y solo se consulta el inventario si no se reconoce ninguna orientación. El propio juego conserva la primera explicación automática. Se comprueban trece entradas entre ambos recorridos, incluida la vuelta al vestíbulo.

En 0.62.177 la nueva secuencia de sorteos encadena cinco cruces inferiores antes de la primera cueva. Se amplió el límite de cuatro a doce y se mantiene la comprobación de «Ir a paso» con el cursor antes de cada cruce. La espera adicional de 120 pasos para una entrada parcialmente oculta se retiró en 0.62.178. Cerca del borde, en (315,118), la indicación de fondo puede apuntar al paso por el que se acaba de entrar. La prueba intenta regresar por la unión a la misma altura y exige que el rótulo sea visible. La elección se basa en los píxeles y la última pulsación. La comparación de máscaras explica la visibilidad parcial en la entrada 508.

### Perfiles ocultos por la roca

Ejecutar `python -B research/perfiles_cuevas.py build/isla-windows-x64/Release/prueba_debug.exe`. En las 58 entradas con puerta móvil o fija se coloca al actor quieto en cuatro orientaciones y se dibujan las ocho celdas del ciclo de búsqueda. Para 538 se usa el final del paseo en (585,53). La rutina VGA desde DDFC dibuja cada capa del traje 92 con los desplazamientos acumulados de cuerpo, cara y brazo. La [sonda](perfiles_cuevas.py) reconstruye el primer plano desde BM y OI y superpone las capas por índice de paleta. Compara las firmas de posición y color de los 1.856 dibujos del personaje contra las de C++. La prueba nativa de depuración guarda la firma conjunta `c2afbba6` para repetir la comprobación sin DOS.

En la combinación 1 y 11, la puerta 508 deja a Guybrush en (484,56) a escala 180. La celda frontal 7 pasa de 40 píxeles a 33 al aplicar el plano de la roca. En la pieza 8, junto a la puerta 507 en (293,55) a escala 179, se ven 27 píxeles. La prueba de recorrido crea las dos referencias parciales a partir de las máscaras de esas puertas y exige que coincidan todos los píxeles visibles. No lee la posición del personaje ni la puerta actual.

Hay recorte de alguna celda en 37 entradas mirando a la derecha y 31 de frente. Hacia la izquierda y de espaldas no lo hay. Son posiciones preparadas. La posición, la profundidad y la escala se pasan desde la prueba nativa y la disposición de objetos se toma de las piezas editables. El contraste cubre el dibujo del personaje en índices VGA antes de la iluminación. Quedan la selección de esas posiciones en una partida real y el fondo completo.

En el editor, la [vista previa](../editor/recorrido.js) calcula la antigüedad de la pose a partir de los fotogramas anteriores. Al arrastrar el control de tiempo se obtiene la misma imagen sin tener que reproducir todo el cruce. La [comparación de cámara](../tests/camara_laberinto.py) contrasta los píxeles con el [recorrido nativo](../tests/camara_laberinto.cpp) mediante una suma de comprobación por imagen. La comparación de 626 imágenes con las piezas 3 y 11 es anterior al cambio de cadencia de 0.62.179. No se ha actualizado la vista previa del editor.

### Cadencia del giro

Ejecutar `python -B research/ritmo_navegante.py build/isla-windows-x64/Release/prueba_debug.exe`. En 0505 el bucle principal llama a B83E. El recorrido de actores invoca DAA6 en B96C. La [sonda](ritmo_navegante.py) instala el traje 92 y envía a D80A las acciones 12 a 17 de SC 109 en las cuatro orientaciones. Ejecuta DAA6 una vez por ciclo y registra la selección de celdas en DE47 antes de pintar. Cuando el contador del actor en 7713 llega a cero la última imagen se mantiene. Las pruebas de máscaras verifican los píxeles por separado.

En 16 ciclos por combinación se observan 384 ciclos del original. Se comparan las cuatro capas al inicio y en los dos pasos intermedios de cada ciclo, en total 4.608 valores del motor. La firma de regresión es `95c66107`. Desde 0.62.179 la búsqueda y el giro avanzan cada tres pasos a 30 Hz. De frente, la búsqueda repite las celdas 7, 53, 3, 49, 11, 50, 51 y 52. La indicación hacia la izquierda llega a la última celda en el paso 30, a la derecha en el 18, al frente en el 24 y al fondo en el 12.

La comparación parte de un actor quieto al que se acaba de dar la orden. La [sonda de SC 107 y SC 108](tiempos_cuevas.py) compara el cambio de traje desde 00FE y 0055 respectivamente. Las partidas completas cubren entradas de frente e indicaciones laterales.

## Dirección en las curvas

[LS 207](../src/salas/DISK_0006/LE/LF_0039/RO/LS_0207.sc) coloca a los actores auxiliares 10 y 11 en la posición de Guybrush. Entre 0058 y 009C solo las cuevas 507 a 510 fuerzan la dirección 3 cuando la distancia es como máximo 25. La cueva fija 538 y los dos pasos 905 y 906 omiten esa rama. En 009F se ordena caminar al actor 11 con velocidad (8,2). Tras tres cesiones del guion, el actor 10 se orienta hacia el 11 y la variable 273 recibe el resultado.

### Marcha e interrupciones del giro

Ejecutar `python -B research/marcha_navegante.py build/isla-windows-x64/Release/prueba_debug.exe`. En el traje 92 la acción 2 dibuja a Guybrush con la cabeza integrada en el cuerpo. Suspende el dibujo de las capas 1, 2 y 3. La rutina de animación sigue avanzando por sus secuencias. La acción 3 vuelve a mostrarlas. Si la orientación cambia, D8F3 llama a DA48 para volver al inicio de las capas afectadas antes de escribir la nueva orientación en 4E25.

La [sonda](marcha_navegante.py) arranca la búsqueda 12, deja pasar dos ciclos, inicia la marcha y vuelve al reposo. Cruza las cuatro orientaciones iniciales con las cuatro finales y cinco duraciones. Para los doce cambios de orientación también prueba girar después de dos ciclos de marcha. Las 140 secuencias suman 1.744 ciclos de DOS y 5.232 pasos del motor con firma `be5f04d7`. Las órdenes se dan directamente a la rutina del traje. En el motor se mantiene la búsqueda activa para poder observar en qué celda reaparece la cabeza al parar.

Por separado se ejecutan 32 marchas de ida y vuelta con BD0C y B81C desde (484,56) en la zona 49. Se observa el giro real de las capas, incluso si hay dos cambios antes de pintar. En 504 ciclos se comprueban las capas visibles y la fase de la cabeza al llegar. Es un control del comportamiento original. La [marcha del protagonista](#marcha-de-guybrush-en-las-catacumbas) se mide por separado. El [informe de mediciones](fidelidad/finales.md#laberinto-y-guía) separa estos tiempos de la cola de entrada durante una partida completa.

### Comprobación en la copia DOS

Ejecuta `python research/rumbo.py` con Capstone y los archivos originales. La herramienta verifica las huellas, la tabla de despacho y las instrucciones relevantes sin ejecutar el programa. REA identificó como binario x86 la imagen descomprimida por [analizar.py](analizar.py), con SHA-256 `fffaeb90c2d36379f3303fa478532f70956adfcd1955b58db54c93f3d0ceeea5`. El proveedor de lectura de REA no admitió la imagen plana. Las direcciones siguientes son desplazamientos en esa imagen, desensamblada con Capstone en modo de 16 bits.

- El opcode 34h en 07F5A llama a 070A0 desde 07F79. Entre 07112 y 07136 se calcula el valor absoluto de la separación en cada eje y se devuelve el mayor. La consulta de posición de objeto pasa por 0AC42 y llama a 0CAE2 antes de devolver las coordenadas.
- El opcode 09h en 089A6 elige izquierda o derecha por X en 089EB–089FF. La inicialización en 00A95 fija el ancho en 24. En 08A0F–08A1A se divide el ancho por dos. Si la separación horizontal es inferior a 12, 08A1C–08A31 cambia la indicación a fondo cuando el destino está más arriba y a frente en el resto de casos. A 12 se mantiene la dirección lateral.

### Alcance de las pruebas

### Tres ciclos del actor 11

`python -B research/pasos_navegante.py build/isla-windows-x64/Release/prueba_debug.exe` compara las tres posiciones del actor 11 y el rumbo resultante en cada ensayo. Usa el banco de marcha con velocidad (8,2), las tablas de escala de la sala y la matriz generada por DOS. Ejecuta el tramo 89EB–8A30 para obtener el rumbo a partir de las posiciones inicial y final. Si una cueva móvil está a 25 píxeles o menos, se comprueba la excepción de LS 207. En ese caso el recorrido de prueba mide también el movimiento que se omite en la partida.

Las 228 combinaciones de entrada y candidato, más tres puntos de la pieza 12, dan 693 posiciones y 231 orientaciones. Hay 47 hacia la izquierda, 53 hacia la derecha, 126 hacia delante y cinco hacia el fondo. Son ensayos de movimiento aislados. Algunas parejas de entrada y destino no se eligen en una partida normal.

Desde 0.62.173, el motor cruza los bordes de las zonas y aplica la escala de cada tramo. Para 905 y 906 usa el punto de la unión, antes de prolongar la marcha del protagonista. Con las piezas 1 y 12, desde (422,53) hacia la cueva 510, las tres abscisas son 427, 433 y 438. La separación final de 16 indica derecha. El cálculo anterior terminaba en 432 e indicaba frente. La vista previa del editor opcional conserva el cálculo anterior.

La [prueba de cámara](../tests/camara_laberinto.cpp) comprueba las celdas 3, 11 y 7 del traje 92 tras completar el giro desde (422,53), (517,53) y (328,53) respectivamente. Los dos primeros casos apuntan a 510 y el tercero al paso 905. La [cadencia del giro](#cadencia-del-giro) se coteja aparte.

### Reorientación después de andar

En LS 207, 00B1–00CC comprueba si Guybrush camina o ha cambiado el destino. La vuelta a 0000 borra el rumbo disponible y 0010 espera al actor antes de volver a calcularlo. Si la marcha empieza mientras el actor 10 aún gira, el guion alcanza ese control al terminar el giro. Desde 0.62.174 se vuelve a consultar el estado de marcha cada ciclo y se mide desde la nueva posición al detenerse. La puerta elegida no cambia por esta espera.

`python -B research/reorientar_cuevas.py build/isla-windows-x64/Release/prueba_debug.exe` compara la indicación del motor con la variable 273 del intérprete original. Se inicia LS 207 con un rumbo establecido y se ejecuta SC 109 en el turno anterior o posterior. Se controla cuándo camina Guybrush, se fija la distancia en 25 para la alternativa cercana y se colocan los auxiliares mirando a la izquierda para la lejana. El motor usa las piezas 1 y 12, la puerta 510 y las posiciones (517,53) y (570,53). Las primeras 48 secuencias cubren seis duraciones de marcha, paradas cerca y lejos y seis momentos para volver a andar durante o después del giro. Desde 0.62.176 se añaden 60 secuencias en las que el segundo paseo comienza y termina durante los cinco ciclos del giro. Los dos órdenes suman 4.908 lecturas de rumbo y pose.

En esas 60 secuencias se comprueba que LS 207 solo llega una vez a 0014. En el motor Guybrush se detiene primero en (570,53) y acaba en (567,53). Una lectura nueva daría 3 por proximidad, pero los auxiliares conservan el destino anterior. El guion publica 0 (izquierda) en 00AD y en 00B1 ya encuentra al personaje parado. La orden de la cabeza y la respuesta a la consulta manual usan ese valor hasta que el guion detecta otra marcha o cambia la salida. FIXEDBEARING guarda que la dirección del actor 10 sigue vigente. En DOS se controla el estado de marcha y se fija la posición de los auxiliares, sin simular el desplazamiento físico de Guybrush.

El ensayo registra las órdenes de traje sin dibujarlas. Cuando LS 207 va antes, SC 109 puede encadenar la acción de marcha 17 y la de búsqueda 12 en el mismo ciclo. Si SC 109 va primero, se observa la 17 durante la marcha y la indicación final puede aparecer un ciclo después. Desde 0.62.175 se cotejan la variable de rumbo y la última acción vigente en cada ciclo. En 0013 la espera puede empezar con rumbo disponible y terminar cuando la variable ya vale 4. En tal caso 0027 solicita la acción 17 (13 + 4) y 0039 vigila el próximo cambio. La partida guarda la espera y el orden en HEADTURN.

El motor supone que SC 109 va primero si se entra con la cabeza equipada y después si se equipa dentro. Es una aproximación por orden de arranque. Se observa la reutilización de los turnos al cambiar de pieza [en ranuras preparadas](#cuándo-se-recoge-cada-intento). El orden de una campaña anterior dependería de sus guiones activos. La prueba parte de un rumbo establecido y deja fuera la entrada inicial y los píxeles del traje.

## Segunda orden de marcha

Desde 0.62.182, `python -B research/cruce_guybrush.py build/isla-windows-x64/Release/prueba_debug.exe` compara las dos órdenes en la misma instancia del intérprete. La primera se entrega a BD0C con el destino proyectado del clic. El planificador ejecuta LS 202 a partir de 0032 o 0065. Se omiten el bloqueo de la interfaz y la cancelación de la frase. Se mantienen la lectura de X, la orden de cámara, la lectura de Y, la marcha hacia X 304 o 336 y la espera del actor. La prueba detiene el guion antes de cerrar la escena y deja avanzar la cámara hasta la última franja.

En el bucle principal, 046C ejecuta los guiones, 04AE mueve al actor y 04B3 actualiza la cámara. Por eso al superar el umbral la primera franja todavía no se mueve. En las piezas 1 y 11, desde (484,56) hacia (323,117), el ciclo 50 termina en (328,116) con la cámara en X 320. En el ciclo 51 la nueva orden lleva a Guybrush a (320,116) y la cámara a X 312. En el 52 el personaje se detiene en (315,116) y la cámara continúa.

Se observan 38 cruces hacia la izquierda, 18 hacia la derecha y 60 órdenes sin cambio de mitad. En los 5.427 ciclos se comparan las dos coordenadas, la orientación, la zona, la posición de la cámara y si el actor sigue en marcha. Los 56 cruces completan 40 franjas cada uno. La sonda empieza en una entrada preparada y no ejecuta la sustitución de la pieza ni un segundo cruce desde el punto de llegada.

## Cruce de vuelta

Ejecutar `python -B research/vuelta_cuevas.py build/isla-windows-x64/Release/prueba_debug.exe` con los mismos datos que para el primer cruce. LS 202 escribe la X final del actor en Local[0] (DS:6262 en el contexto de la sonda). En seis de las 56 llegadas, el ajuste al suelo deja a Guybrush en X 315 o 326. La comparación estricta de la vuelta parte de esa coordenada. El campo opcional `EDGE` de la partida conserva el límite cuando difiere de 304 o 336. Si falta, se usa el valor inicial de la mitad correspondiente.

Con las piezas 1 y 11 y llegada en (315,116), tras sustituir la 11 por la 12 se pide caminar a (316,117). El primer ciclo acaba en ese punto con la cámara aún en X 0. En el siguiente Guybrush está en (323,117) y la cámara en X 8.

La sonda restaura cada llegada, fuerza por separado cada sustitución válida de la mitad oculta y recalcula la matriz de zonas. Repite la orden a la misma altura desde el otro lado. Compara 4.969 ciclos de 118 órdenes con las mismas seis medidas del primer cruce. Hay 45 cruces a la izquierda, 62 a la derecha y 11 intentos que terminan en la mitad de partida. Se controla la elección de pieza. La prueba no verifica el sorteo ni el redibujado de la sala en DOS.

## Sustitución y zona 29

Ejecutar `python -B research/relevo_cuevas.py build/isla-windows-x64/Release/prueba_debug.exe`. Para cada una de las 56 llegadas se ejecuta en otra ranura el intervalo [01B4,05F6) de LS 200 si cambia el oeste o [01E1,05BF) de LS 201 si cambia el este. Se omiten el dibujo de objetos, los cambios de clase y la llamada a LS 211. Se lee el estado de las 61 zonas directamente de BX y se reconstruye la matriz con 5AE2. La vuelta conserva Local[0] de LS 202. La variante exhaustiva de `vuelta_cuevas.py` salta sólo la elección de pieza en esos intervalos para ensayar cada sustitución posible.

LS 200 desactiva las zonas 4 a 35 antes de activar las de la pieza occidental. LS 201 desactiva las zonas 36 a 60 y la 2. Las piezas orientales 15 y 16 activan además la 29 en 0467 y 04C5. Por eso el orden de los cambios importa. Al pasar de 4 y 15 a 7 y 15 se cierra la 29 aunque la pieza 15 siga en pantalla. Al retirar la 15 para colocar la 13 puede seguir abierta si lo estaba antes. Las partidas guardan `ZONE29` únicamente cuando las dos piezas por sí solas no bastan para reconstruir el suelo.

El ensayo comparte el estado del generador entre las 56 sustituciones consecutivas, con 27 parejas resultantes. Se comparan ambas piezas, los dos registros, las 61 zonas y 2.429 ciclos de marcha y cámara. Antes de la corrección había tres diferencias en la zona 29, sin desviación en las trayectorias de vuelta muestreadas. Esta secuencia aísla los sorteos de LS 200 y LS 201. La siguiente prueba incorpora los de la guía durante el cruce.

## La primera pista al entrar

Ejecutar `python -B research/entrada_cuevas.py build/isla-windows-x64/Release/prueba_debug.exe`. Se encadenan 128 entradas sin el objeto 311 y otras 128 con él en el inventario, sin equiparlo. Cada serie conserva el grupo previo y ambos registros del generador. El cotejo cubre las 24 parejas con puerta móvil y las cinco entradas. Se comprueban las piezas, la puerta, el destino, el estado del generador y la duración de los 290 intentos.

El índice 0O de 000.LFL contiene 00 10 00 0F para el objeto 311. Su propietario inicial es 15. EN 007B consulta el propietario y en 0080 compara con VAR_EGO. Si es Guybrush, inicia LS 207 y LS 206. La selección de la primera pista consume números aunque no lleve la cabeza en la mano. Con el generador recién inicializado se entra por la 538 en las piezas 10 y 17. Sin el objeto quedan los registros 3157340827 y 784644786. Con él, LS 206 indica la 538 tras tres ciclos y los registros quedan en 825400200 y 2539019475.

LS 204 sitúa al protagonista en la puerta 538 y lo envía a (585,53). LS 208 consulta su posición cada vez que prueba un candidato. Si el primer intento apunta a la propia puerta, origen y destino coinciden en (611,53). La rutina BD0C termina en BE3E con una orden de giro. El actor 9 pasa de frente a derecha en el primer ciclo, termina en el segundo y LS 206 lee la respuesta en el tercero. Los intentos posteriores parten de la posición alcanzada durante el paseo.

La sonda ejecuta los intervalos de selección de EN, LS 200, LS 201 y LS 204. Simula las consultas de estado mediante las capas de las piezas y repite la entrada al faltar puertas móviles, sin hacer la transición de SC 106. Suministra el propietario para ejecutar la condición de EN y mide LS 206 y LS 208 con el mismo método que en los cruces. En estas dos series cada entrada comienza con el actor auxiliar de frente.

### Orientación entre entradas

El mismo comando ejecuta otras 128 entradas con el objeto 311. La inicialización general en 08D8 deja al actor 9 de frente. La operación de reinicio de LS 208 en 98B0 conserva la orientación en los cuatro casos medidos. EX de la sala 39 retira al actor 12 y detiene los efectos de paleta. SC 106 recarga la sala sin una orden explícita de giro para el actor 9.

La comparación pasa la orientación final de cada búsqueda al siguiente intento de entrada junto con el estado del generador y el grupo. El actor empieza 66 veces a la derecha, 38 de espaldas, 20 a la izquierda y cuatro de frente. Reiniciarlo de frente cambiaría la espera en 66 entradas. El motor ya conservaba la orientación. Se compara la secuencia de piezas, entradas, objetivos, registros y tiempos con `--serie-entradas` y con `--serie-guardados`. Esta última guarda y carga tras cada búsqueda. Las entradas son llamadas consecutivas a la rutina de sala con las búsquedas terminadas. No se simulan las acciones intermedias de una partida ni la interrupción de un intento en curso.

### Salir durante la búsqueda

Ejecutar `python -B research/interrupcion_cuevas.py build/isla-windows-x64/Release/prueba_debug.exe`. Para cada una de las 128 entradas encadenadas se registra el estado al terminar el turno de los guiones, antes de mover los actores. El ensayo lee los dos registros aleatorios de DOS y toma la orientación del actor 9 del último paso ejecutado en la instancia de marcha de LS 208. El motor recibe la orden de terminar en la puerta de entrada mientras la pista aún no se ha publicado. LS 205 en 0035 comprueba la entrada y en 003C lleva a la sala 65.

Se comparan 1.163 instantes de interrupción. En 697 de ellos los registros difieren de los que quedarán al terminar la búsqueda y en 749 cambia la orientación. Los dos conjuntos se solapan. En los 935 casos en que Guybrush ya estaba quieto se repite la salida con una copia guardada y recuperada.

El motor planifica la búsqueda por adelantado. Al cambiar de sala recupera el último estado que se habría alcanzado hasta ese momento. El bloque opcional `TRIALS` sigue a `PROBE`. Contiene el número de cambios y, por cada cambio, su tiempo relativo en pasos del motor, ambos registros, la semilla antigua y la orientación. El primer registro corresponde al momento del guardado y tiene tiempo cero. Al terminar la búsqueda se descarta la lista. Las partidas anteriores sin la lista mantienen el resultado precalculado si se interrumpe esa búsqueda.

La prueba llama directamente a la resolución de la puerta, incluso durante el paseo desde la entrada fija. No presupone que cada instante sea alcanzable mediante un clic. El caso de una nueva orden de marcha se estudia a continuación.

### Desviar la marcha durante la búsqueda

En 53 de las 128 entradas consecutivas, LS 206 necesita más de un intento. [desvio_cuevas.py](desvio_cuevas.py) da una orden en el primer ciclo hacia la parte alta o baja de la sala. En la mitad de los casos da otra en el cuarto ciclo hacia la altura opuesta. Las órdenes se inyectan directamente en la marcha, sin pasar por la interfaz.

La rutina de DOS en BE68 conserva el bit 2 del estado de marcha. Si la nueva orden carece de ruta, Guybrush espera un ciclo y termina el tramo que ya recorría. Por ejemplo, al entrar por 538 con las piezas 10 y 18 y pedir (336,117) desde (605,53), las siguientes abscisas son 605, 605, 599, 594, 588 y 585.

LS 208 mantiene el origen de la prueba en curso. El siguiente intento parte de la posición actualizada de Guybrush. Con las piezas 10 y 17 y la puerta 509, el desvío hacia (304,53) puede adelantar la pista 905 del ciclo 40 al 39.

Para repetir la comparación, ejecutar `python research/desvio_cuevas.py build/isla-windows-x64/Release/prueba_debug.exe`. Se cotejan 212 casos con y sin recarga en reposo. Se comprueban las piezas, la pista, el estado del generador, la orientación del actor auxiliar, el ciclo de entrega y las coordenadas del protagonista.

### Verbos de las puertas

La prueba `--verbos-cuevas` compara los doce verbos de SC 22 con las tablas de los cinco objetos en los discos. El punto de partida es la orden formada, con Guybrush al alcance de la puerta. Se comprueba cada respuesta y, para detectar cambios de progreso indebidos, se prepara el destino correcto tras cinco aciertos.

| Objeto | Mirar | Ir a | Otros verbos de la prueba |
| --- | --- | --- | --- |
| 507 y 508 | Respuesta general de SC 3 | LS 205 | SC 3 |
| 509 y 510 | Oscura y siniestra. | LS 205 | SC 3 |
| 538 | Oscura y siniestra. | LS 205 | LS 205 por la entrada 255 |

En 538 el verbo 90 tiene su propia entrada en 0023. No pertenece a los doce verbos de la prueba. Las respuestas generales no consumen sorteos ni alteran la sala, el progreso o el destino. La prueba no verifica la formación de órdenes con dos objetos en la interfaz.

## La guía durante el cambio de pieza

Ejecutar `python -B research/intercalado_cuevas.py build/isla-windows-x64/Release/prueba_debug.exe`. Se toman la entrada, la posición de llegada y las franjas restantes de los 56 cruces medidos con LS 202. La orden a la altura de 53 se prepara con la pista 905 y la de 117 con la 906. Se ejecuta cada caso desde los registros iniciales y también encadenando el estado del generador de un caso al siguiente. En total el planificador de DOS inicia 170 búsquedas y 422 intentos en 112 ensayos. La comparación con C++ comprueba las dos piezas finales, Var[163] y ambos registros del generador.

LS 206 actualiza Bit[172] cuando sortea una puerta, incluso si la rechaza. Los pasos no alteran ese bit. LS 200 y LS 201 lo consultan para saber si necesitan iniciar otra búsqueda. Si LS 203 sustituye una pieza durante las pruebas de LS 206 y la búsqueda continúa, las marcas de los candidatos descartados siguen vigentes. Con las piezas 8 y 16, entrada 507, llegada (336,117) y registros 1685046375 y 386847758, se sustituye la pieza 8 por la 6 en el ciclo 32. Se prueba el paso 906 en el 34 y se acepta en el 36. Reiniciar el sorteo de puertas en el 32 daba el mismo destino con registros distintos.

La pista puede estar fuera de pantalla o haber quedado aislada. El motor conserva el destino y F8 señala primero un paso alcanzable, dando prioridad al más próximo en altura. Si tampoco existe un paso accesible, el motor busca una pista local. Esta ayuda y el criterio de recuperación son decisiones del proyecto. Se probaron además 1.024 estados iniciales del generador en una ampliación local de la prueba de 48 recorridos con guardado y carga.

La sonda arranca al detenerse Guybrush y suministra las posiciones de cámara hasta el final. Sustituye el dibujo, la consulta del inventario y los estados de las puertas por los datos de las piezas. Para LS 208 mide la marcha en una instancia independiente y proporciona su duración y éxito al guion de espera. No incluye la entrada aleatoria en la sala ni el consumo de otros guiones de la aventura.

### Cuándo se recoge cada intento

Desde 0.62.186 el mismo comando compara el inicio de cada prueba, el candidato, la duración de la marcha, el éxito y el instante de lectura de Var[105] en LS 206, 0157. El ejecutable de prueba descuenta la espera antes de mover la cámara y después anima la cabeza, en el orden de `Landing`. La prueba anterior omitía el descuento y solo cotejaba las elecciones finales. Además de comparar el calendario que calcula el motor, ahora se comprueba cuándo el contador de la última búsqueda llega a cero.

Mientras LS 203 espera, LS 208 se ejecuta después de LS 206. Este recoge el resultado al ciclo siguiente. Si la sustitución inicia otra búsqueda, en su primer intento siguen activos LS 203 y LS 200 o LS 201. Cuando terminan, el siguiente LS 208 ocupa un turno libre anterior al de LS 206. La lectura se adelanta un ciclo. También ocurre al reanudar una búsqueda que seguía en curso.

Por ejemplo, con las piezas 5 y 13, llegada (304,116), entrada 538 y pista 906, LS 201 elige la pieza 15 en el ciclo 37. En ese mismo ciclo LS 206 ocupa la ranura 4 y LS 208 la 5. El actor tarda tres ciclos y la lectura ocurre en el 41. El siguiente intento usa la ranura 2, dura otros tres ciclos y se lee en el 44. El paso 906 se acepta en el ciclo 59.

En las 170 búsquedas hay 422 intentos. LS 206 recoge 287 resultados un ciclo después y 133 en el ciclo de llegada. Dos intentos quedan cancelados por otra búsqueda antes de la lectura. La espera anterior añadía entre uno y nueve ciclos en 33 cruces. La distribución de ranuras se ha medido con estos guiones activos. Otros guiones simultáneos podrían alterar el orden.

## Reloj de la cámara

Ejecutar `python -B research/camara_laberinto.py` con Unicorn y los datos de referencia. Se leen LS 202 y 203 de la sala 39, SC 1 y la tabla de despacho de la copia descomprimida. La prueba sitúa el centro en 160 o 480 en una sala de 80 franjas. Se desactivan el avance rápido y el guion opcional de desplazamiento.

Las órdenes 12 en 0045 y 0078 de LS 202 pasan por 85F8. El modo 3 escribe el centro de destino en DS:3950 y cancela el seguimiento. En el bucle principal, 04B3 llama a 1570 después de los guiones. En 1686–16A2 el centro avanza ocho píxeles y 172E guarda en 394A la primera franja visible. La instrucción AE 03 de LS 203 compara las franjas actual y de destino en 7374. Se observa si cede el turno en 7314 o sale por 73A1. La sonda comprueba la condición antes de cada avance, incluso si el personaje aún no habría iniciado LS 203.

En el sentido este, la primera franja toma los valores 1 a 40. Hacia el oeste recorre 39 a 0. SC 1 fija el intervalo habitual en 6 y la espera de 03E8 requiere 24 pulsos. Se dedican tres pasos de 30 Hz a cada franja, incluida la última antes de reanudar el guion. El editor y el motor esperan también a que el personaje se detenga. La posición del personaje y el instante de activación del cruce siguen siendo cálculos propios.

El argumento opcional es el binario de `tests/mapas_laberinto.cpp` compilado con los recursos de `tests/editor_laberinto.py --cxx`. Se cotejan sus cruces guiados con las dos trazas originales, incluidos los tres pasos de cada franja y el instante en que se sustituye la pieza. La comparación de fotogramas entre C++ y el editor se realiza aparte. No se han cotejado fotogramas completos del laberinto contra DOS.
